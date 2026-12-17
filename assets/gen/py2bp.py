# From BenenG47's look-at test chip v0.3; spec internal design notes
"""py2bp - compiles RESTRICTED-STYLE Python functions (ride_model.py) into bpdsl Blueprint functions, so the game runs exactly what the
offline tests check (Task 7, 2026-11-26).

Mapping
- function params `s, inp, w, P` are the world: `s.attr` -> actor float var S_attr, `P["Key"]` -> actor var Key (the page values),
  `inp.get("k", d)` -> actor var In_k (written by the input reader each tick); any other param -> a BP function input (float).
- locals -> actor vars L_<function>_<name> (type from the first assignment); returns -> L_<function>__ret[i] read by the return node.
- one Python statement = one exec node (set / call / branch) IN ORDER, so a later statement sees the earlier values (as in Python).
  if / elif / else -> branch nodes; `return` -> straight to the function's return.
- expressions -> pure KismetMathLibrary nodes: + - * / (floats), comparisons, and / or / not, `a if c else b` (SelectFloat),
  clamp / min / max / abs / sqrt / exp / dcos / dsin / datan2 / copysign_ / smooth (expanded).
- calls of other compiled functions -> call_self Ride_<name>; ENGINE helpers -> call_self Eng_<name> (hand-written trace functions)
  with declared output types; tuple results are unpacked from outputs R0, R1, ...
- v0.65: `for k in range_(N)` (N a number literal) -> the ForLoop macro 0..N-1, k a float local set first in the loop body;
  `s.<name>[i]` -> Array_Get / Array_Set (bSizeToFit) on the float ARRAY var S_<name> (index FTrunc(i)); `trunc_(x)` -> FTrunc as float.
Unsupported syntax raises at compile time (while, break / continue, attribute writes on other objects, etc.).
"""
import ast, inspect, textwrap
from bpdsl import G, fn, param, var, K_MATH, K_ARR

END = "__end__"                     # the continuation of a loop body's last statement (removed: the chain ends there)

WORLD = {"s", "inp", "w", "P"}
MATH = {"clamp": ("FClamp", ("Value", "Min", "Max")), "min": ("FMin", ("A", "B")), "max": ("FMax", ("A", "B")),
        "abs": ("Abs", ("A",)), "sqrt": ("Sqrt", ("A",)), "exp": ("Exp", ("A",)), "dcos": ("DegCos", ("A",)),
        "dsin": ("DegSin", ("A",)), "datan2": ("DegAtan2", ("Y", "X"))}
BIN = {ast.Add: "Add_FloatFloat", ast.Sub: "Subtract_FloatFloat", ast.Mult: "Multiply_FloatFloat", ast.Div: "Divide_FloatFloat"}
CMP = {ast.Lt: "Less_FloatFloat", ast.LtE: "LessEqual_FloatFloat", ast.Gt: "Greater_FloatFloat", ast.GtE: "GreaterEqual_FloatFloat",
       ast.Eq: "EqualEqual_FloatFloat", ast.NotEq: "NotEqual_FloatFloat"}


class Py2BP:
    def __init__(self, engine, bool_vars=(), prefix="Ride_"):
        """engine: {helper name: ([param names], [output types])} (hand-written Eng_<name> functions); bool_vars: P keys / inputs
        that are bools."""
        self.engine = engine; self.bools = set(bool_vars); self.prefix = prefix
        self.vars = {}                     # actor var name -> type (declared on the BP)
        self.funcs = {}                    # compiled python name -> {"params": [...], "outs": [types]}

    # ---------------------------------------------------------------- per function
    def compile(self, pyfunc):
        src = textwrap.dedent(inspect.getsource(pyfunc)); fd = ast.parse(src).body[0]
        self.fname = fd.name; self.g = G(); self.n = 0
        self.params = [a.arg for a in fd.args.args if a.arg not in WORLD]
        self.locals = {}
        body = [s for s in fd.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))]   # docstrings
        self.ltypes = self._infer_locals(body)
        self.outs = self._returns(body)
        self.funcs[self.fname] = {"params": self.params, "outs": self.outs}
        first = self.block(body, "return")
        self.g.chain("entry", first)
        self.g.exec = [[x for x in ch if x != END] for ch in self.g.exec]      # a loop body's last statement: its chain just ends
        self.g.exec = [ch for ch in self.g.exec if len(ch) >= 2]
        if not self.outs:                         # bpdsl makes a return node only for functions WITH outputs: chains just end (BPGen:
            ex = []                               # "unknown node ... or return", first full BPGen run, Task 7)
            for ch in self.g.exec:
                ch = [x for x in ch if x != "return"]
                if len(ch) >= 2: ex.append(ch)
            self.g.exec = ex
        outs = []
        for i, t in enumerate(self.outs):
            nm = "ReturnValue" if len(self.outs) == 1 else "R%d" % i
            v = self._ret_var(i, t); gid = self.id("rg"); self.g.get(gid, v); self.g.link("%s.%s" % (gid, v), "return." + nm)
            outs.append(param(nm, t))
        return fn(self.prefix + self.fname, [param(p, "float") for p in self.params], outs, graph=self.g)

    def declared(self):
        return [var(k, "float", container="array") if t == "float[]" else var(k, t, default=("false" if t == "bool" else None))
                for k, t in sorted(self.vars.items())]

    # ---------------------------------------------------------------- helpers
    def id(self, tag): self.n += 1; return "%s%d" % (tag, self.n)

    def _ret_var(self, i, t):
        v = "L_%s__ret%d" % (self.fname, i); self.vars[v] = t; return v

    def _returns(self, body):
        """Output types of the function from its return statements (bool for comparisons / flags, else float)."""
        outs = None
        for node in ast.walk(ast.Module(body=body, type_ignores=[])):
            if isinstance(node, ast.Return) and node.value is not None:
                vals = node.value.elts if isinstance(node.value, ast.Tuple) else [node.value]
                ts = [self._guess(v) for v in vals]
                outs = ts if outs is None else outs
        return outs or []

    def _infer_locals(self, body):
        """Local types in assignment order (flags from helpers / comparisons are bool, everything else float)."""
        lt = {}
        for node in ast.walk(ast.Module(body=body, type_ignores=[])):
            if isinstance(node, ast.Assign):
                tgt = node.targets[0]
                if isinstance(tgt, ast.Tuple) and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name):
                    nm = node.value.func.id
                    outs = self.engine[nm][1] if nm in self.engine else self.funcs.get(nm, {}).get("outs", [])
                    for el, t in zip(tgt.elts, outs):
                        if isinstance(el, ast.Name): lt.setdefault(el.id, t)
                elif isinstance(tgt, ast.Name):
                    v = node.value
                    if isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id in self.funcs:
                        lt.setdefault(tgt.id, (self.funcs[v.func.id]["outs"] or ["float"])[0])
                    else:
                        self.locals = lt; lt.setdefault(tgt.id, self._guess(v))
        self.locals = {}
        return lt

    def _guess(self, e):
        if isinstance(e, (ast.Compare, ast.BoolOp)) or (isinstance(e, ast.UnaryOp) and isinstance(e.op, ast.Not)): return "bool"
        if isinstance(e, ast.Constant) and isinstance(e.value, bool): return "bool"
        if isinstance(e, ast.Name) and e.id in getattr(self, "ltypes", {}): return self.ltypes[e.id]
        if isinstance(e, ast.Name) and e.id in getattr(self, "locals", {}): return self.locals[e.id]
        return "float"

    def local_var(self, name, t):
        v = "L_%s_%s" % (self.fname, name)
        if name not in self.locals: self.locals[name] = self.ltypes.get(name, t) or "float"; self.vars[v] = self.locals[name]
        return v, self.locals[name]

    def target_var(self, t_node, t_type):
        if isinstance(t_node, ast.Attribute) and isinstance(t_node.value, ast.Name) and t_node.value.id == "s":
            v = "S_" + t_node.attr; self.vars.setdefault(v, "float"); return v
        if isinstance(t_node, ast.Name):
            return self.local_var(t_node.id, t_type)[0]
        if self._arr(t_node): raise SyntaxError("py2bp: array element as a tuple target in %s" % self.fname)
        raise SyntaxError("py2bp: cannot assign to %s in %s" % (ast.dump(t_node), self.fname))

    # ---------------------------------------------------------------- statements (built backwards: each returns its entry node)
    def block(self, stmts, cont):
        entry = cont
        for st in reversed(stmts):
            entry = self.stmt(st, entry)
        return entry

    def stmt(self, st, cont):
        g = self.g
        if isinstance(st, ast.Pass): return cont
        if isinstance(st, ast.AugAssign):
            st = ast.Assign(targets=[st.target], value=ast.BinOp(left=_load(st.target), op=st.op, right=st.value))
        if isinstance(st, ast.Assign) and self._arr(st.targets[0]):              # s.tk_x[i] = v
            arr, idx = self._arr(st.targets[0])
            pin, _ = self.expr(st.value); ix = self.mcall("FTrunc", {"A": self.expr(idx)[0]}); gid = self.id("g"); g.get(gid, arr)
            if not str(pin).startswith("@"): pin = g.lit_float(self.id("lf"), pin)          # a pin default on Array_Set's wildcard Item is dropped when it resolves (test_wildcard_literals)
            sid = self.id("as")
            g.call(sid, K_ARR, "Array_Set", inp={"TargetArray": "@%s.%s" % (gid, arr), "Index": ix, "Item": pin, "bSizeToFit": "true"})
            g.chain(sid, cont); return sid
        if isinstance(st, ast.For):
            it = st.iter
            if not (isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == "range_" and isinstance(it.args[0], ast.Constant)
                    and isinstance(st.target, ast.Name) and not st.orelse):
                raise SyntaxError("py2bp: only `for k in range_(N)` loops (N a literal) in %s" % self.fname)
            n = int(it.args[0].value)                    # StandardMacros ForLoop (as Jodi's Sky's gen_drips; in game since v3.x)
            fid = self.id("fl"); g.n(fid, "macro", name="ForLoop", inp={"First Index": "0", "Last Index": str(n - 1)})
            v, _ = self.local_var(st.target.id, "float"); sid = self.id("st")
            g.set(sid, v, inp={v: self.mcall("Conv_IntToFloat", {"InInt": "@%s.Index" % fid})})
            body = self.block(st.body, END)
            g.chain(fid, sid, body); g.chain(fid + ":Completed", cont)
            return fid
        if isinstance(st, ast.Assign):
            tgt = st.targets[0]
            if isinstance(tgt, ast.Tuple):                                       # a, b = helper(...)
                call = st.value
                cid, outs = self.call_stmt(call)
                ids = [cid]
                for i, el in enumerate(tgt.elts):
                    t = outs[i]; v = self.target_var(el, t); sid = self.id("st")
                    g.set(sid, v, inp={v: "@%s.R%d" % (cid, i)}); ids.append(sid)
                g.chain(*ids, cont); return cid
            if isinstance(st.value, ast.Call) and self._is_call_stmt(st.value):  # x = drive(...)
                cid, outs = self.call_stmt(st.value)
                v = self.target_var(tgt, outs[0]); sid = self.id("st")
                g.set(sid, v, inp={v: "@%s.ReturnValue" % cid}); g.chain(cid, sid, cont); return cid
            pin, t = self.expr(st.value)
            v = self.target_var(tgt, t); sid = self.id("st")
            g.set(sid, v, inp={v: pin}); g.chain(sid, cont); return sid
        if isinstance(st, ast.Expr) and isinstance(st.value, ast.Call):
            cid, _ = self.call_stmt(st.value); g.chain(cid, cont); return cid
        if isinstance(st, ast.If):
            cond, _ = self.expr(st.test); bid = self.id("br"); g.branch(bid, cond)
            then_e = self.block(st.body, cont); else_e = self.block(st.orelse, cont) if st.orelse else cont
            g.chain(bid, then_e); g.chain(bid + ":else", else_e); return bid
        if isinstance(st, ast.Return):
            if st.value is None: return "return"
            vals = st.value.elts if isinstance(st.value, ast.Tuple) else [st.value]
            ids = []
            for i, e in enumerate(vals):
                pin, t = self.expr(e); v = self._ret_var(i, self.outs[i]); sid = self.id("rs")
                g.set(sid, v, inp={v: pin}); ids.append(sid)
            g.chain(*ids, "return"); return ids[0]
        raise SyntaxError("py2bp: unsupported statement %s in %s" % (type(st).__name__, self.fname))

    def _is_call_stmt(self, call):
        return isinstance(call.func, ast.Name) and (call.func.id in self.engine or call.func.id in self.funcs)

    def call_stmt(self, call):
        """An impure call: a compiled function or an engine helper. Returns (node id, output types)."""
        name = call.func.id if isinstance(call.func, ast.Name) else None
        args = [a for a in call.args if not (isinstance(a, ast.Name) and a.id in WORLD)]
        if name in self.engine:
            bp, (pnames, outs) = "Eng_" + name, self.engine[name]
        elif name in self.funcs:
            bp, outs, pnames = self.prefix + name, self.funcs[name]["outs"], self.funcs[name]["params"]
        else:
            raise SyntaxError("py2bp: unknown call %s in %s (compile callees first)" % (name, self.fname))
        inp = {}
        for pn, a in zip(pnames, args):
            inp[pn], _ = self.expr(a)
        cid = self.id("c"); self.g.n(cid, "call_self", function=bp, inp=inp)
        return cid, outs

    # ---------------------------------------------------------------- expressions -> (pin ref or literal, type)
    def expr(self, e):
        g = self.g
        if isinstance(e, ast.Constant):
            if isinstance(e.value, bool): return ("true" if e.value else "false"), "bool"
            return repr(float(e.value)), "float"
        if isinstance(e, ast.Name):
            if e.id in self.params: return "@entry." + e.id, "float"
            if e.id in self.ltypes or e.id in self.locals:          # (statements compile last-to-first: use the inferred locals)
                v, t = self.local_var(e.id, None); gid = self.id("g"); g.get(gid, v); return "@%s.%s" % (gid, v), t
            raise NameError("py2bp: %s used before assignment in %s" % (e.id, self.fname))
        if self._arr(e):                                                # s.tk_x[i]
            arr, idx = self._arr(e)
            ix = self.mcall("FTrunc", {"A": self.expr(idx)[0]}); gid = self.id("g"); g.get(gid, arr)
            cid = self.id("m"); g.call(cid, K_ARR, "Array_Get", inp={"TargetArray": "@%s.%s" % (gid, arr), "Index": ix})
            return "@%s.Item" % cid, "float"
        if isinstance(e, ast.Attribute) and isinstance(e.value, ast.Name) and e.value.id == "s":
            v = "S_" + e.attr; self.vars.setdefault(v, "float"); gid = self.id("g"); g.get(gid, v); return "@%s.%s" % (gid, v), "float"
        if isinstance(e, ast.Subscript) and isinstance(e.value, ast.Name) and e.value.id == "P":
            k = e.slice.value; t = "bool" if k in self.bools else "float"; self.vars.setdefault(k, t)
            gid = self.id("g"); g.get(gid, k); return "@%s.%s" % (gid, k), t
        if isinstance(e, ast.Call) and isinstance(e.func, ast.Attribute) and isinstance(e.func.value, ast.Name) and e.func.value.id == "inp":
            k = "In_" + e.args[0].value; t = "bool" if e.args[0].value in self.bools else "float"; self.vars.setdefault(k, t)
            gid = self.id("g"); g.get(gid, k); return "@%s.%s" % (gid, k), t
        if isinstance(e, ast.UnaryOp):
            if isinstance(e.op, ast.USub):
                if isinstance(e.operand, ast.Constant): return repr(-float(e.operand.value)), "float"
                a, _ = self.expr(e.operand); return self.mcall("Multiply_FloatFloat", {"A": a, "B": "-1.0"}), "float"
            if isinstance(e.op, ast.Not):
                a, _ = self.expr(e.operand); return self.mcall("Not_PreBool", {"A": a}), "bool"
        if isinstance(e, ast.BinOp) and type(e.op) in BIN:
            a, _ = self.expr(e.left); b, _ = self.expr(e.right); return self.mcall(BIN[type(e.op)], {"A": a, "B": b}), "float"
        if isinstance(e, ast.Compare) and len(e.ops) == 1 and type(e.ops[0]) in CMP:
            a, _ = self.expr(e.left); b, _ = self.expr(e.comparators[0]); return self.mcall(CMP[type(e.ops[0])], {"A": a, "B": b}), "bool"
        if isinstance(e, ast.BoolOp):
            fnm = "BooleanAND" if isinstance(e.op, ast.And) else "BooleanOR"
            cur, _ = self.expr(e.values[0])
            for v in e.values[1:]:
                b, _ = self.expr(v); cur = self.mcall(fnm, {"A": cur, "B": b})
            return cur, "bool"
        if isinstance(e, ast.IfExp):
            c, _ = self.expr(e.test); a, ta = self.expr(e.body); b, _ = self.expr(e.orelse)
            return self.mcall("SelectFloat", {"A": a, "B": b, "bPickA": c}), ta
        if isinstance(e, ast.Call) and isinstance(e.func, ast.Name):
            nm = e.func.id
            if nm == "smooth":                                      # target + (cur - target) * exp(-dt / tau)
                cur, tgt, tau, dt = e.args
                ex = ast.BinOp(tgt, ast.Add(), ast.BinOp(ast.BinOp(cur, ast.Sub(), tgt), ast.Mult(),
                               ast.Call(ast.Name("exp", ast.Load()), [ast.BinOp(ast.UnaryOp(ast.USub(), dt), ast.Div(), tau)], [])))
                return self.expr(ex)
            if nm == "trunc_":                                      # float(int(x))
                a, _ = self.expr(e.args[0]); return self.mcall("Conv_IntToFloat", {"InInt": self.mcall("FTrunc", {"A": a})}), "float"
            if nm == "copysign_":                                   # a if b >= 0 else -a
                a, b = e.args
                return self.expr(ast.IfExp(ast.Compare(b, [ast.GtE()], [ast.Constant(0.0)]), a, ast.UnaryOp(ast.USub(), a)))
            if nm in MATH:
                f, pins = MATH[nm]
                inp = {}
                for p, a in zip(pins, e.args):
                    inp[p], _ = self.expr(a)
                return self.mcall(f, inp), "float"
        raise SyntaxError("py2bp: unsupported expression %s in %s" % (ast.dump(e)[:120], self.fname))

    def _arr(self, e):
        """s.<name>[i] -> (array var S_<name>, index expr) (declared as a float array), else None."""
        if (isinstance(e, ast.Subscript) and isinstance(e.value, ast.Attribute) and isinstance(e.value.value, ast.Name)
                and e.value.value.id == "s"):
            v = "S_" + e.value.attr; self.vars[v] = "float[]"; return v, e.slice
        return None

    def mcall(self, f, inp):
        cid = self.id("m"); self.g.call(cid, K_MATH, f, inp=inp); return "@%s.ReturnValue" % cid


def _load(t):
    t2 = ast.parse(ast.unparse(t), mode="eval").body; return t2
