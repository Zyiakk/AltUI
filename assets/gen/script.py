"""AltUI scripts in Blueprint (internal design notes), generated from script_format.py.

A text whose first line is "altui script 1", pasted into the share window's import field: Sc Parse cuts it into lines once
and every line into words (the big text goes into one call only - a Blueprint call that takes it copies it), Sc Check rates
every row without changing anything, Sc Run applies the rows the check found to apply. Both walk the same lists, so the
preview cannot differ from what is done. The result goes into the slot overrides (slotmove.py: SmSlot / SmWorn / Sm Save);
nothing of the script is kept.

A new command: a row in script_format.COMMANDS and an entry in BUILDERS here (its validator, check and run function)."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from bpdsl import *
import script_format as sf
import slotmove as sm

S_ITEM = M + "/S_ClothesItem"   # gen_manager.S_ITEM (gen_manager imports this module: no import back)
INT_ROWS = ("ScLn", "ScCmd", "ScN", "ScState", "ScEff"); STR_ROWS = ("ScA", "ScB", "ScC")
COUNTERS = ("ScMoveN", "ScResetN", "ScSameN", "ScMissN", "ScErrN", "ScUnkN")
GRP_BASE = "-"; GRP_GONE = "?"   # export groups besides the paks: pieces of the base game, pieces that are not installed

VARS = [var("ScLines", "string", "array"), var("ScParts", "string", "array"), var("ScW", "string", "array"), var("ScTmpW", "string", "array"),
        var("ScKind", "int"), var("ScVersion", "int"), var("ScHead", "bool"), var("ScStop", "bool"), var("ScCut", "bool"),
        *[var(v, "int", "array") for v in INT_ROWS], *[var(v, "string", "array") for v in STR_ROWS], var("ScModOf", "name", "array"), var("ScCurMod", "name"),
        var("ScModNames", "name", "map", value_type="string"), var("ScLast", "name", "map", value_type="int"), *[var(v, "int") for v in COUNTERS],
        var("ScMissMods", "name", "array"), var("ScMissCount", "name", "map", value_type="int"), var("ScErrLines", "string", "array"), var("ScUnkLines", "string", "array"),
        var("ScOut", "string", "array"), var("ScTouched", "name", "array"), var("ScRowI", "int"), var("ScSlotRows", "name", "array"),
        var("ScPieces", "name", "array"), var("ScGrpKeys", "string", "array"), var("ScGrpNames", "string", "array"), var("ScGrpN", "int", "array"),
        var("ScGrpOf", "name", "map", value_type="string"), var("ScSel", "string", "array"), var("ScAnySel", "bool")]


# ---------------- small parts ----------------
def add(g, p, arr, item):
    """arr.Add(item); returns the exec id."""
    g.get(p + "_g", arr); g.call(p, K_ARR, "Array_Add", inp={"TargetArray": "@%s_g.%s" % (p, arr), "NewItem": item}); return p


def at(g, p, arr, index):
    """arr[index] as a pin."""
    g.get(p + "_g", arr); g.call(p, K_ARR, "Array_Get", inp={"TargetArray": "@%s_g.%s" % (p, arr), "Index": index}); return "@%s.Item" % p


def put(g, p, arr, index, item):
    g.get(p + "_g", arr); g.call(p, K_ARR, "Array_Set", inp={"TargetArray": "@%s_g.%s" % (p, arr), "Index": index, "Item": item, "bSizeToFit": "false"}); return p


def clear(g, p, v, is_map=False):
    g.get(p + "_g", v)
    if is_map: g.call(p, K_MAP, "Map_Clear", inp={"TargetMap": "@%s_g.%s" % (p, v)})
    else: g.call(p, K_ARR, "Array_Clear", inp={"TargetArray": "@%s_g.%s" % (p, v)})
    return p


def length(g, p, arr):
    g.get(p + "_g", arr); g.call(p, K_ARR, "Array_Length", inp={"TargetArray": "@%s_g.%s" % (p, arr)}); return "@%s.ReturnValue" % p


def inc(g, p, v):
    g.get(p + "_g", v); g.call(p + "_a", K_MATH, "Add_IntInt", inp={"A": "@%s_g.%s" % (p, v), "B": "1"}); g.set(p, v, inp={v: "@%s_a.ReturnValue" % p}); return p


def name_of(g, p, str_pin):
    g.call(p, K_STR, "Conv_StringToName", inp={"InString": str_pin}); return "@%s.ReturnValue" % p


def int_eq(g, p, a, b):
    g.call(p, K_MATH, "EqualEqual_IntInt", inp={"A": a, "B": str(b)}); return "@%s.ReturnValue" % p


def replace(g, p, src, pairs):
    """src with every (from, to) replaced in turn; a string pin."""
    for i, (a, b) in enumerate(pairs):
        g.call("%s%d" % (p, i), K_STR, "Replace", inp={"SourceString": src, "From": a, "To": b, "SearchCase": "CaseSensitive"}); src = "@%s%d.ReturnValue" % (p, i)
    return src


def int_str(g, p, pin):
    g.call(p, K_STR, "Conv_IntToString", inp={"InInt": pin}); return "@%s.ReturnValue" % p


def noop(g, id):
    g.n(id, "call_self", function="Sh Noop"); return id   # a join point for exec chains (share_bp.py)


def row_loop(g, p):
    """ForLoop over the rows; the index pin."""
    g.call(p + "_m", K_MATH, "Subtract_IntInt", inp={"A": length(g, p + "_n", "ScLn"), "B": "1"})
    g.n(p, "macro", name="ForLoop", inp={"First Index": "0", "Last Index": "@%s_m.ReturnValue" % p}); return "@%s.Index" % p


def dispatch(g, p, cmd_pin, index_pin, kind, tail):
    """Per command with a function of this kind: cmd == its number -> that function(index). Chains from `tail`; returns the join id."""
    j = noop(g, p + "j")
    for i, (name, _, _) in enumerate(sf.COMMANDS):
        f = BUILDERS[name].get(kind)
        if not f: continue
        g.branch("%sb%d" % (p, i), int_eq(g, "%se%d" % (p, i), cmd_pin, i + 1)); g.n("%sc%d" % (p, i), "call_self", function=f, inp={"index": index_pin})
        g.chain(tail, "%sb%d" % (p, i), "%sc%d" % (p, i), j); tail = "%sb%d:else" % (p, i)
    g.chain(tail, j); return j


# ---------------- reading ----------------
def f_split_line():
    """ScW = the words of one line. \\\\ and \\" give way to placeholders, then the line is cut at its quotes: the parts alternate
    between outside and inside. Outside: # ends the line, tabs count as blanks, words are what stands between blanks. Inside: one
    word, as it is."""
    g = G(); g.set("c0", "ScCut", inp={"ScCut": "false"})
    esc = replace(g, "es", "@entry.line", (("\\\\", sf.PH_BACKSLASH), ('\\"', sf.PH_QUOTE)))
    g.call("sp", K_STR, "ParseIntoArray", inp={"SourceString": esc, "Delimiter": '"', "CullEmptyStrings": "false"}); g.set("ss", "ScParts", inp={"ScParts": "@sp.ReturnValue"})
    g.get("gp", "ScParts"); g.foreach("fe", "@gp.ScParts"); g.get("gc", "ScCut"); g.branch("bc", "@gc.ScCut")
    g.call("md", K_MATH, "Percent_IntInt", inp={"A": "@fe.Array Index", "B": "2"}); g.branch("bin", int_eq(g, "odd", "@md.ReturnValue", 1))
    inner = replace(g, "in", "@fe.Array Element", ((sf.PH_QUOTE, '"'), (sf.PH_BACKSLASH, "\\")))
    g.call("fh", K_STR, "FindSubstring", inp={"SearchIn": "@fe.Array Element", "Substring": "#", "bUseCase": "true", "bSearchFromEnd": "false", "StartPosition": "-1"})
    g.call("has", K_MATH, "GreaterEqual_IntInt", inp={"A": "@fh.ReturnValue", "B": "0"}); g.call("lf", K_STR, "Left", inp={"SourceString": "@fe.Array Element", "Count": "@fh.ReturnValue"})
    g.call("sel", K_MATH, "SelectString", inp={"A": "@lf.ReturnValue", "B": "@fe.Array Element", "bPickA": "@has.ReturnValue"})
    outer = replace(g, "ou", "@sel.ReturnValue", ((sf.PH_QUOTE, '\\"'), (sf.PH_BACKSLASH, "\\\\"), ("\t", " ")))
    g.call("ws", K_STR, "ParseIntoArray", inp={"SourceString": outer, "Delimiter": " ", "CullEmptyStrings": "true"}); g.set("sw", "ScTmpW", inp={"ScTmpW": "@ws.ReturnValue"})
    g.get("gt", "ScTmpW"); g.foreach("fw", "@gt.ScTmpW"); g.branch("bh", "@has.ReturnValue"); g.set("c1", "ScCut", inp={"ScCut": "true"})
    g.chain("entry", clear(g, "cw", "ScW"), "c0", "ss", "fe"); g.chain("fe", "bc"); g.chain("bc:else", "bin", add(g, "ai", "ScW", inner))
    g.chain("bin:else", "sw", "fw"); g.chain("fw", add(g, "ao", "ScW", "@fw.Array Element")); g.chain("fw:Completed", "bh", "c1")
    return fn("Sc Split Line", [param("line", "string")], graph=g)


def f_read_header():
    """ScW is the first line that says something: "altui script <version>" makes the text a script (ScKind: fine, newer than this
    AltUI, or without a version); anything else is no script. Reading stops unless all is fine."""
    g = G(); n = length(g, "n", "ScW"); g.call("ge2", K_MATH, "GreaterEqual_IntInt", inp={"A": n, "B": "2"}); g.branch("b2", "@ge2.ReturnValue"); g.set("stop", "ScStop", inp={"ScStop": "true"})
    g.call("e0", K_STR, "EqualEqual_StriStri", inp={"A": at(g, "w0", "ScW", "0"), "B": sf.HEADER[0]}); g.call("e1", K_STR, "EqualEqual_StriStri", inp={"A": at(g, "w1", "ScW", "1"), "B": sf.HEADER[1]})
    g.call("ok", K_MATH, "BooleanAND", inp={"A": "@e0.ReturnValue", "B": "@e1.ReturnValue"}); g.branch("bok", "@ok.ReturnValue"); g.set("hd", "ScHead", inp={"ScHead": "true"})
    g.call("ge3", K_MATH, "GreaterEqual_IntInt", inp={"A": n, "B": "3"}); g.branch("b3", "@ge3.ReturnValue"); g.call("vi", K_STR, "Conv_StringToInt", inp={"InString": at(g, "w2", "ScW", "2")})
    g.set("sv", "ScVersion", inp={"ScVersion": "@vi.ReturnValue"}); noop(g, "j"); g.get("gv", "ScVersion")
    g.call("lo", K_MATH, "Less_IntInt", inp={"A": "@gv.ScVersion", "B": "1"}); g.call("hi", K_MATH, "Greater_IntInt", inp={"A": "@gv.ScVersion", "B": str(sf.VERSION)})
    g.call("k1", K_MATH, "SelectInt", inp={"A": str(sf.KIND_NEWER), "B": str(sf.KIND_OK), "bPickA": "@hi.ReturnValue"})
    g.call("k2", K_MATH, "SelectInt", inp={"A": str(sf.KIND_BAD_HEADER), "B": "@k1.ReturnValue", "bPickA": "@lo.ReturnValue"}); g.set("sk", "ScKind", inp={"ScKind": "@k2.ReturnValue"})
    g.get("gk", "ScKind"); g.branch("bfine", int_eq(g, "fine", "@gk.ScKind", sf.KIND_OK)); g.set("stop2", "ScStop", inp={"ScStop": "true"})
    g.chain("entry", "b2", "bok", "hd", "b3", "sv", "j"); g.chain("b3:else", "j"); g.chain("j", "sk", "bfine"); g.chain("bfine:else", "stop2")
    g.chain("b2:else", "stop"); g.chain("bok:else", "stop")
    return fn("Sc Read Header", graph=g)


def f_add_row():
    """ScW is a command line: a row in the lists (line number, command number - 0 for an unknown one -, up to three arguments and
    their count). A well-formed "mod" line sets the mod the rows after it belong to ("-": none) and remembers its shown name."""
    g = G(); g.call("n1", K_MATH, "Subtract_IntInt", inp={"A": length(g, "n", "ScW"), "B": "1"}); g.set("sn", "ScRowI", inp={"ScRowI": "@n1.ReturnValue"})
    pads = [add(g, "pad%d" % i, "ScW", g.lit_str("ps%d" % i, "")) for i in range(3)]   # so the arguments can be read without looking at the count
    w0 = at(g, "w0", "ScW", "0"); cmd = "0"
    for i, (name, _, _) in enumerate(sf.COMMANDS):
        g.call("ce%d" % i, K_STR, "EqualEqual_StriStri", inp={"A": w0, "B": name})
        g.call("cs%d" % i, K_MATH, "SelectInt", inp={"A": str(i + 1), "B": cmd, "bPickA": "@ce%d.ReturnValue" % i}); cmd = "@cs%d.ReturnValue" % i
    g.get("gn", "ScRowI")
    rows = [add(g, "aln", "ScLn", "@entry.ln"), add(g, "acm", "ScCmd", cmd), add(g, "an", "ScN", "@gn.ScRowI"), add(g, "ast", "ScState", g.lit_int("l5", str(sf.ST_NOTE))),
            add(g, "aef", "ScEff", g.lit_int("l0", str(sf.EFF_NONE)))] + [add(g, "a" + v, v, at(g, "w" + v, "ScW", str(i + 1))) for i, v in enumerate(STR_ROWS)]
    _, lo, hi = sf.COMMANDS[sf.CMD_MOD - 1]
    g.call("im", K_MATH, "EqualEqual_IntInt", inp={"A": cmd, "B": str(sf.CMD_MOD)}); g.call("ilo", K_MATH, "GreaterEqual_IntInt", inp={"A": "@gn.ScRowI", "B": str(lo)})
    g.call("ihi", K_MATH, "LessEqual_IntInt", inp={"A": "@gn.ScRowI", "B": str(hi)}); g.call("i1", K_MATH, "BooleanAND", inp={"A": "@im.ReturnValue", "B": "@ilo.ReturnValue"})
    g.call("i2", K_MATH, "BooleanAND", inp={"A": "@i1.ReturnValue", "B": "@ihi.ReturnValue"}); g.branch("bm", "@i2.ReturnValue")
    a = at(g, "ma", "ScW", "1"); g.call("dash", K_STR, "EqualEqual_StrStr", inp={"A": a, "B": sf.NO_MOD}); g.branch("bd", "@dash.ReturnValue")
    g.set("m0", "ScCurMod", inp={"ScCurMod": "None"}); g.set("m1", "ScCurMod", inp={"ScCurMod": name_of(g, "mn", a)})
    g.branch("bcap", int_eq(g, "two", "@gn.ScRowI", 2)); g.get("gmn", "ScModNames"); g.get("gcm", "ScCurMod")
    g.call("mad", K_MAP, "Map_Add", inp={"TargetMap": "@gmn.ScModNames", "Key": "@gcm.ScCurMod", "Value": at(g, "mc", "ScW", "2")})
    noop(g, "j"); g.get("gcm2", "ScCurMod")
    g.chain("entry", "sn", *pads, *rows, "bm", "bd", "m0", "j"); g.chain("bd:else", "m1", "bcap", "mad", "j"); g.chain("bcap:else", "j"); g.chain("bm:else", "j")
    g.chain("j", add(g, "amo", "ScModOf", "@gcm2.ScCurMod"))
    return fn("Sc Add Row", [param("ln", "int")], graph=g)


def f_parse():
    """The text into rows. It is cut into lines once and not touched again. Empty lines and comment lines are passed over; the
    first other line must be the header (Sc Read Header), every later one is a row. kind = script_format.KIND_*: 0 = no script."""
    g = G(); clears = [clear(g, "c" + v, v) for v in INT_ROWS + STR_ROWS + ("ScModOf",)] + [clear(g, "cmn", "ScModNames", True)]
    sets = []
    for v, d in (("ScKind", str(sf.KIND_NONE)), ("ScVersion", "0"), ("ScHead", "false"), ("ScStop", "false"), ("ScCurMod", "None")): g.set("z" + v, v, inp={v: d}); sets.append("z" + v)
    g.call("sp", K_STR, "ParseIntoArray", inp={"SourceString": "@entry.text", "Delimiter": "\n", "CullEmptyStrings": "false"}); g.set("sl", "ScLines", inp={"ScLines": "@sp.ReturnValue"})
    g.get("gl", "ScLines"); g.foreach("fe", "@gl.ScLines"); g.get("gs", "ScStop"); g.branch("bs", "@gs.ScStop")
    g.call("t1", K_STR, "Trim", inp={"SourceString": "@fe.Array Element"}); g.call("t2", K_STR, "TrimTrailing", inp={"SourceString": "@t1.ReturnValue"})
    g.call("em", K_STR, "IsEmpty", inp={"InString": "@t2.ReturnValue"}); g.call("co", K_STR, "StartsWith", inp={"SourceString": "@t2.ReturnValue", "InPrefix": "#", "SearchCase": "CaseSensitive"})
    g.call("skip", K_MATH, "BooleanOR", inp={"A": "@em.ReturnValue", "B": "@co.ReturnValue"}); g.branch("bk", "@skip.ReturnValue")
    g.n("spl", "call_self", function="Sc Split Line", inp={"line": "@t2.ReturnValue"}); g.get("gh", "ScHead"); g.branch("bh", "@gh.ScHead"); g.n("rh", "call_self", function="Sc Read Header")
    # the first line of a JSON export may be the whole export: "{" settles it without cutting that line into words
    g.call("js", K_STR, "StartsWith", inp={"SourceString": "@t2.ReturnValue", "InPrefix": "{", "SearchCase": "CaseSensitive"}); g.branch("bj", "@js.ReturnValue"); g.set("stj", "ScStop", inp={"ScStop": "true"})
    g.n("splh", "call_self", function="Sc Split Line", inp={"line": "@t2.ReturnValue"})
    g.call("any", K_MATH, "Greater_IntInt", inp={"A": length(g, "nw", "ScW"), "B": "0"}); g.branch("bany", "@any.ReturnValue")
    g.call("ln", K_MATH, "Add_IntInt", inp={"A": "@fe.Array Index", "B": "1"}); g.n("ar", "call_self", function="Sc Add Row", inp={"ln": "@ln.ReturnValue"})
    g.chain("entry", *clears, *sets, "sl", "fe"); g.chain("fe", "bs"); g.chain("bs:else", "bk"); g.chain("bk:else", "bh", "spl", "bany", "ar"); g.chain("bh:else", "bj", "stj"); g.chain("bj:else", "splh", "rh")
    g.chain("fe:Completed", "return"); g.get("rk", "ScKind"); g.link("rk.ScKind", "return.kind")
    return fn("Sc Parse", [param("text", "string")], [param("kind", "int")], graph=g)


# ---------------- checking ----------------
def f_fail_row(ui):
    """Row `index` is faulty: its state, the count, and - for the first MAX_ERR_LINES - a line "Line n: <reason>"."""
    g = G(); g.call("few", K_MATH, "Less_IntInt", inp={"A": length(g, "ne", "ScErrLines"), "B": str(sf.MAX_ERR_LINES)}); g.branch("bf", "@few.ReturnValue")
    g.call("ms", K_TXT, "Conv_TextToString", inp={"InText": ui.tt(g, "mt", name_of(g, "kn", "@entry.key"))})
    line = replace(g, "r", ui.ts(g, "tl", "Script_ErrLine"), (("%n", int_str(g, "ls", at(g, "ln", "ScLn", "@entry.index"))), ("%s", "@ms.ReturnValue")))
    g.chain("entry", put(g, "st", "ScState", "@entry.index", g.lit_int("l2", str(sf.ST_ERROR))), inc(g, "ie", "ScErrN"), "bf", add(g, "al", "ScErrLines", line))
    return fn("Sc Fail Row", [param("index", "int"), param("key", "string")], graph=g)


def fail(g, id, index_pin, key):
    g.n(id, "call_self", function="Sc Fail Row", inp={"index": index_pin, "key": key}); return id


def f_valid_row():
    """Is row `index` well-formed? An unknown command, a count of arguments outside the command's range, or what the command's
    own validator finds makes it faulty. A valid row on a piece is remembered as that piece's last one (ScLast)."""
    g = G(); cmd = at(g, "cm", "ScCmd", "@entry.index"); n = at(g, "n", "ScN", "@entry.index")
    g.branch("bu", int_eq(g, "unk", cmd, sf.CMD_UNKNOWN)); fail(g, "fu", "@entry.index", sf.ERR_COMMAND); noop(g, "j"); tail = "bu:else"; g.chain("entry", "bu", "fu")
    for i, (name, lo, hi) in enumerate(sf.COMMANDS):
        p = "c%d" % i; g.branch(p + "b", int_eq(g, p + "e", cmd, i + 1))
        g.call(p + "lo", K_MATH, "GreaterEqual_IntInt", inp={"A": n, "B": str(lo)}); g.call(p + "hi", K_MATH, "LessEqual_IntInt", inp={"A": n, "B": str(hi)})
        g.call(p + "in", K_MATH, "BooleanAND", inp={"A": "@%slo.ReturnValue" % p, "B": "@%shi.ReturnValue" % p}); g.branch(p + "bn", "@%sin.ReturnValue" % p)
        fail(g, p + "f", "@entry.index", sf.ERR_ARGS); g.chain(tail, p + "b", p + "bn"); g.chain(p + "bn:else", p + "f"); tail = p + "b:else"; last = p + "bn"
        if BUILDERS[name].get("valid"): g.n(p + "v", "call_self", function=BUILDERS[name]["valid"], inp={"index": "@entry.index"}); g.chain(last, p + "v"); last = p + "v"
        if BUILDERS[name].get("piece"): g.chain(last, "j")
    g.branch("bok", int_eq(g, "ok", at(g, "st", "ScState", "@entry.index"), sf.ST_NOTE))   # read after the validator ran
    g.get("gl", "ScLast"); g.call("ml", K_MAP, "Map_Add", inp={"TargetMap": "@gl.ScLast", "Key": name_of(g, "pn", at(g, "a", "ScA", "@entry.index")), "Value": "@entry.index"})
    g.chain("j", "bok", "ml")
    return fn("Sc Valid Row", [param("index", "int")], graph=g)


def f_valid_move():
    """clothSlotMove: the slot must be one of the game's (ScSlotRows), a third word must be "worn"."""
    g = G(); g.get("gr", "ScSlotRows"); g.call("ok", K_ARR, "Array_Contains", inp={"TargetArray": "@gr.ScSlotRows", "ItemToFind": name_of(g, "sn", at(g, "b", "ScB", "@entry.index"))})
    g.branch("bok", "@ok.ReturnValue"); fail(g, "fs", "@entry.index", sf.ERR_SLOT)
    g.branch("b3", int_eq(g, "three", at(g, "n", "ScN", "@entry.index"), 3)); g.call("w", K_STR, "EqualEqual_StriStri", inp={"A": at(g, "c", "ScC", "@entry.index"), "B": sf.WORN})
    g.branch("bw", "@w.ReturnValue"); fail(g, "fw", "@entry.index", sf.ERR_ARGS)
    g.chain("entry", "bok", "b3", "bw"); g.chain("bok:else", "fs"); g.chain("bw:else", "fw")
    return fn("Sc Valid clothSlotMove", [param("index", "int")], graph=g)


def piece_pins(g, index_pin, worn=True):
    """Of the row's piece: its name, whether the catalog knows it, its entry in the slot overrides (found, slot) and - with worn -
    whether it is worn there."""
    piece = name_of(g, "pc", at(g, "pa", "ScA", index_pin)); g.get("gib", "ItemByName"); g.call("kn", K_MAP, "Map_Contains", inp={"TargetMap": "@gib.ItemByName", "Key": piece})
    g.get("gsm", "SmSlot"); g.call("cur", K_MAP, "Map_Find", inp={"TargetMap": "@gsm.SmSlot", "Key": piece})
    if worn: g.get("gsw", "SmWorn"); g.call("wn", K_MAP, "Map_Contains", inp={"TargetMap": "@gsw.SmWorn", "Key": piece})
    return piece, "@kn.ReturnValue", "@cur.ReturnValue", "@cur.Value", "@wn.ReturnValue" if worn else None


def f_check_move():
    """clothSlotMove: to the table's own slot it is a reset (there is no entry on a piece's own slot); the same as now when the piece
    is in that slot already and "worn there" is as the line says."""
    g = G(); piece, known, has, cur, worn = piece_pins(g, "@entry.index"); slot = name_of(g, "sl", at(g, "b", "ScB", "@entry.index"))
    g.get("go", "SmOrig"); g.call("fo", K_MAP, "Map_Find", inp={"TargetMap": "@go.SmOrig", "Key": piece}); g.get("gi", "ItemSlot"); g.call("fi", K_MAP, "Map_Find", inp={"TargetMap": "@gi.ItemSlot", "Key": piece})
    orig = sm.name_select(g, "os", "@fo.Value", "@fi.Value", "@fo.ReturnValue")   # a moved piece: the table's slot is in SmOrig, its list slot in ItemSlot
    g.call("eo", K_MATH, "EqualEqual_NameName", inp={"A": orig, "B": slot}); g.call("own", K_MATH, "BooleanAND", inp={"A": known, "B": "@eo.ReturnValue"})
    g.call("eff", K_MATH, "SelectInt", inp={"A": str(sf.EFF_RESET), "B": str(sf.EFF_MOVE), "bPickA": "@own.ReturnValue"})
    g.call("es", K_MATH, "EqualEqual_NameName", inp={"A": cur, "B": slot}); g.call("want", K_MATH, "EqualEqual_IntInt", inp={"A": at(g, "n", "ScN", "@entry.index"), "B": "3"})
    g.call("ew", K_MATH, "EqualEqual_BoolBool", inp={"A": worn, "B": "@want.ReturnValue"}); g.call("s1", K_MATH, "BooleanAND", inp={"A": has, "B": "@es.ReturnValue"})
    g.call("sm_", K_MATH, "BooleanAND", inp={"A": "@s1.ReturnValue", "B": "@ew.ReturnValue"}); g.call("nh", K_MATH, "Not_PreBool", inp={"A": has})
    g.call("o1", K_MATH, "BooleanAND", inp={"A": "@own.ReturnValue", "B": "@nh.ReturnValue"}); g.call("no", K_MATH, "Not_PreBool", inp={"A": "@own.ReturnValue"})
    g.call("o2", K_MATH, "BooleanAND", inp={"A": "@no.ReturnValue", "B": "@sm_.ReturnValue"}); g.call("same", K_MATH, "BooleanOR", inp={"A": "@o1.ReturnValue", "B": "@o2.ReturnValue"})
    g.n("rt", "call_self", function="Sc Rate Row", inp={"index": "@entry.index", "eff": "@eff.ReturnValue", "same": "@same.ReturnValue", "known": known}); g.chain("entry", "rt")
    return fn("Sc Check clothSlotMove", [param("index", "int")], graph=g)


def f_check_reset():
    """clothSlotReset: the same as now when the piece has no entry."""
    g = G(); piece, known, has, cur, _ = piece_pins(g, "@entry.index", worn=False); g.call("nh", K_MATH, "Not_PreBool", inp={"A": has})
    g.n("rt", "call_self", function="Sc Rate Row", inp={"index": "@entry.index", "eff": str(sf.EFF_RESET), "same": "@nh.ReturnValue", "known": known}); g.chain("entry", "rt")
    return fn("Sc Check clothSlotReset", [param("index", "int")], graph=g)


def f_rate_row():
    """A valid row on a piece gets its state: superseded by a later row on the same piece; nothing to change; to apply (counted as
    a move or a reset); or on a piece that is not here - counted for its mod when the row belongs to one that is not installed
    (ModList), else as an unknown piece with its line number."""
    g = G(); g.get("gl", "ScLast"); g.call("fl", K_MAP, "Map_Find", inp={"TargetMap": "@gl.ScLast", "Key": name_of(g, "pn", at(g, "a", "ScA", "@entry.index"))})
    g.call("isl", K_MATH, "EqualEqual_IntInt", inp={"A": "@fl.Value", "B": "@entry.index"}); g.branch("bl", "@isl.ReturnValue")
    sup = put(g, "sup", "ScState", "@entry.index", g.lit_int("l4", str(sf.ST_SUPERSEDED))); eff = put(g, "ef", "ScEff", "@entry.index", "@entry.eff")
    g.branch("bs", "@entry.same"); same = put(g, "ss", "ScState", "@entry.index", g.lit_int("l1", str(sf.ST_SAME)))
    g.branch("bk", "@entry.known"); app = put(g, "sa", "ScState", "@entry.index", g.lit_int("l0", str(sf.ST_APPLY))); g.branch("bm", int_eq(g, "ism", "@entry.eff", sf.EFF_MOVE))
    mis = put(g, "sm", "ScState", "@entry.index", g.lit_int("l3", str(sf.ST_MISSING))); mod = at(g, "mo", "ScModOf", "@entry.index")
    g.call("hm", K_MATH, "NotEqual_NameName", inp={"A": mod, "B": "None"}); g.get("gml", "ModList"); g.call("ins", K_ARR, "Array_Contains", inp={"TargetArray": "@gml.ModList", "ItemToFind": mod})
    g.call("ni", K_MATH, "Not_PreBool", inp={"A": "@ins.ReturnValue"}); g.call("mm", K_MATH, "BooleanAND", inp={"A": "@hm.ReturnValue", "B": "@ni.ReturnValue"}); g.branch("bmm", "@mm.ReturnValue")
    g.get("gmm", "ScMissMods"); g.call("au", K_ARR, "Array_AddUnique", inp={"TargetArray": "@gmm.ScMissMods", "NewItem": mod})
    g.get("gmc", "ScMissCount"); g.call("fc", K_MAP, "Map_Find", inp={"TargetMap": "@gmc.ScMissCount", "Key": mod}); g.call("c1", K_MATH, "Add_IntInt", inp={"A": "@fc.Value", "B": "1"})
    g.get("gmc2", "ScMissCount"); g.call("ac", K_MAP, "Map_Add", inp={"TargetMap": "@gmc2.ScMissCount", "Key": mod, "Value": "@c1.ReturnValue"})
    g.call("few", K_MATH, "Less_IntInt", inp={"A": length(g, "nu", "ScUnkLines"), "B": str(sf.MAX_ERR_LINES)}); g.branch("bfew", "@few.ReturnValue")
    g.chain("entry", "bl", eff, "bs", same, inc(g, "isn", "ScSameN")); g.chain("bl:else", sup)
    g.chain("bs:else", "bk", app, "bm", inc(g, "imv", "ScMoveN")); g.chain("bm:else", inc(g, "irs", "ScResetN"))
    g.chain("bk:else", mis, inc(g, "ims", "ScMissN"), "bmm", "au", "ac"); g.chain("bmm:else", inc(g, "iun", "ScUnkN"), "bfew", add(g, "aul", "ScUnkLines", int_str(g, "uls", at(g, "uln", "ScLn", "@entry.index"))))
    return fn("Sc Rate Row", [param("index", "int"), param("eff", "int"), param("same", "bool"), param("known", "bool")], graph=g)


def f_check_row():
    """Pass 2: a row that is not faulty goes to its command's check."""
    g = G(); g.branch("be", int_eq(g, "err", at(g, "st", "ScState", "@entry.index"), sf.ST_ERROR)); g.chain("entry", "be")
    dispatch(g, "d", at(g, "cm", "ScCmd", "@entry.index"), "@entry.index", "check", "be:else")
    return fn("Sc Check Row", [param("index", "int")], graph=g)


def f_check(ui):
    """Rates every row of the parsed script (nothing is changed) and words the preview: what would be moved and put back, the lines
    that change nothing, the mods that are not installed with their number of lines, unknown pieces, the faulty lines.
    apply = the rows to apply on pieces that are here, missing = those on pieces that are not."""
    g = G(); ids = [clear(g, "c" + v, v, m) for v, m in (("ScErrLines", False), ("ScUnkLines", False), ("ScMissMods", False), ("ScMissCount", True), ("ScLast", True), ("ScOut", False))]
    for v in COUNTERS: g.set("z" + v, v, inp={v: "0"}); ids.append("z" + v)
    g.n("ld", "call_self", function="Sm Load"); g.call("rn", K_DT, "GetDataTableRowNames", inp={"Table": P_CTT}); g.set("sr", "ScSlotRows", inp={"ScSlotRows": "@rn.OutRowNames"})
    i1 = row_loop(g, "f1"); g.n("vr", "call_self", function="Sc Valid Row", inp={"index": i1}); i2 = row_loop(g, "f2"); g.n("cr", "call_self", function="Sc Check Row", inp={"index": i2})
    g.chain("entry", *ids, "ld", "rn", "sr", "f1"); g.chain("f1", "vr"); g.chain("f1:Completed", "f2"); g.chain("f2", "cr"); tail = "f2:Completed"

    def line_if(p, cond, text, tail):
        g.branch(p + "b", cond); a = add(g, p + "a", "ScOut", text); j = noop(g, p + "j"); g.chain(tail, p + "b", a, j); g.chain(p + "b:else", j); return j

    def count(p, v):
        g.get(p + "g", v); g.call(p + "gt", K_MATH, "Greater_IntInt", inp={"A": "@%sg.%s" % (p, v), "B": "0"}); return "@%sg.%s" % (p, v), "@%sgt.ReturnValue" % p
    mv, has_mv = count("mv", "ScMoveN"); rs, has_rs = count("rs", "ScResetN"); sa, has_sa = count("sa", "ScSameN"); un, has_un = count("un", "ScUnkN"); g.get("msg", "ScMissN"); ms = "@msg.ScMissN"
    g.call("t1", K_MATH, "Add_IntInt", inp={"A": mv, "B": rs}); g.call("t2", K_MATH, "Add_IntInt", inp={"A": "@t1.ReturnValue", "B": ms})
    tail = line_if("l0", int_eq(g, "none", "@t2.ReturnValue", 0), ui.ts(g, "tn", "Script_Nothing"), tail)
    for p, key, pin, cond in (("l1", "Script_Moves", mv, has_mv), ("l2", "Script_Resets", rs, has_rs), ("l3", "Script_Same", sa, has_sa)):
        tail = line_if(p, cond, replace(g, p + "r", ui.ts(g, p + "t", key), (("%n", int_str(g, p + "s", pin)),)), tail)
    # a line per mod that is not installed: its shown name from the script, else the pak
    g.get("gmm", "ScMissMods"); g.foreach("fm", "@gmm.ScMissMods"); g.call("ps", K_STR, "Conv_NameToString", inp={"InName": "@fm.Array Element"})
    g.get("gmn", "ScModNames"); g.call("fn_", K_MAP, "Map_Find", inp={"TargetMap": "@gmn.ScModNames", "Key": "@fm.Array Element"}); g.call("ne", K_STR, "IsEmpty", inp={"InString": "@fn_.Value"})
    g.call("cap", K_MATH, "SelectString", inp={"A": "@ps.ReturnValue", "B": "@fn_.Value", "bPickA": "@ne.ReturnValue"})
    g.get("gmc", "ScMissCount"); g.call("fc", K_MAP, "Map_Find", inp={"TargetMap": "@gmc.ScMissCount", "Key": "@fm.Array Element"})
    ml = replace(g, "mr", ui.ts(g, "tm", "Script_MissMod"), (("%mod", "@cap.ReturnValue"), ("%n", int_str(g, "mcs", "@fc.Value"))))
    g.chain(tail, "fm"); g.chain("fm", add(g, "am", "ScOut", ml)); tail = "fm:Completed"
    # unknown pieces with the first line numbers
    g.get("gul", "ScUnkLines"); g.call("ju", K_STR, "JoinStringArray", inp={"SourceArray": "@gul.ScUnkLines", "Separator": ", "})
    g.call("more", K_MATH, "Greater_IntInt", inp={"A": un, "B": str(sf.MAX_ERR_LINES)}); g.call("jm", K_STR, "Concat_StrStr", inp={"A": "@ju.ReturnValue", "B": ", …"})
    g.call("jl", K_MATH, "SelectString", inp={"A": "@jm.ReturnValue", "B": "@ju.ReturnValue", "bPickA": "@more.ReturnValue"})
    tail = line_if("l4", has_un, replace(g, "ur", ui.ts(g, "tu", "Script_Unknown"), (("%n", int_str(g, "us", un)), ("%lines", "@jl.ReturnValue"))), tail)
    # the faulty lines, and how many more there are
    g.get("gel", "ScErrLines"); g.foreach("fe", "@gel.ScErrLines"); g.chain(tail, "fe"); g.chain("fe", add(g, "ae", "ScOut", "@fe.Array Element")); tail = "fe:Completed"
    g.get("gen", "ScErrN"); g.call("rest", K_MATH, "Subtract_IntInt", inp={"A": "@gen.ScErrN", "B": str(sf.MAX_ERR_LINES)}); g.call("hr", K_MATH, "Greater_IntInt", inp={"A": "@rest.ReturnValue", "B": "0"})
    tail = line_if("l5", "@hr.ReturnValue", replace(g, "er", ui.ts(g, "te", "Script_ErrMore"), (("%n", int_str(g, "ers", "@rest.ReturnValue")),)), tail)
    g.get("go", "ScOut"); g.call("jn", K_STR, "JoinStringArray", inp={"SourceArray": "@go.ScOut", "Separator": "\n"}); g.call("jt", K_TXT, "Conv_StringToText", inp={"InString": "@jn.ReturnValue"})
    g.chain(tail, "return"); g.link("jt.ReturnValue", "return.summary"); g.link("t1.ReturnValue", "return.apply"); g.link("msg.ScMissN", "return.missing")
    return fn("Sc Check", [], [param("summary", "text"), param("apply", "int"), param("missing", "int")], graph=g)


# ---------------- running ----------------
def reset_nodes(g, p, piece):
    """The piece out of SmSlot, SmWorn and the file's Slots (Sm Save only adds to the file); counted. Returns the exec ids."""
    g.get(p + "g1", "SmSlot"); g.call(p + "r1", K_MAP, "Map_Remove", inp={"TargetMap": "@%sg1.SmSlot" % p, "Key": piece})
    g.get(p + "g2", "SmWorn"); g.call(p + "r2", K_MAP, "Map_Remove", inp={"TargetMap": "@%sg2.SmWorn" % p, "Key": piece})
    g.call(p + "r3", K_MAP, "Map_Remove", inp={"TargetMap": sm.sg(g, p + "sl", "Slots"), "Key": piece})
    return [p + "r1", p + "r2", p + "r3", inc(g, p + "n", "ScResetN"), add(g, p + "t", "ScTouched", piece)]


def f_run_move():
    """clothSlotMove as the check rated it: the piece into the slot, "worn there" on or off - or, to its own slot, back out.
    Piece and slot go in as the game spells them (the catalog's name, the slot table's row), not as the script does: a Name
    compares without case, but its text is what a file keeps and what other places put into keys."""
    g = G(); typed = at(g, "a", "ScA", "@entry.index"); g.get("gib", "ItemByName"); g.call("fi", K_MAP, "Map_Find", inp={"TargetMap": "@gib.ItemByName", "Key": name_of(g, "tn", typed)})
    g.brk("bi", S_ITEM, "@fi.Value"); g.call("cs", K_STR, "Conv_NameToString", inp={"InName": "@bi.Name"})
    g.call("ps", K_MATH, "SelectString", inp={"A": "@cs.ReturnValue", "B": typed, "bPickA": "@fi.ReturnValue"}); piece = name_of(g, "pc", "@ps.ReturnValue")
    g.get("gr", "ScSlotRows"); g.call("si", K_ARR, "Array_Find", inp={"TargetArray": "@gr.ScSlotRows", "ItemToFind": name_of(g, "sl", at(g, "b", "ScB", "@entry.index"))})
    g.get("gr2", "ScSlotRows"); g.call("slot", K_ARR, "Array_Get", inp={"TargetArray": "@gr2.ScSlotRows", "Index": "@si.ReturnValue"})
    g.branch("bm", int_eq(g, "ism", at(g, "ef", "ScEff", "@entry.index"), sf.EFF_MOVE))
    g.get("g1", "SmSlot"); g.call("ad", K_MAP, "Map_Add", inp={"TargetMap": "@g1.SmSlot", "Key": piece, "Value": "@slot.Item"})
    g.branch("bw", int_eq(g, "three", at(g, "n", "ScN", "@entry.index"), 3)); g.get("g2", "SmWorn")
    g.call("aw", K_MAP, "Map_Add", inp={"TargetMap": "@g2.SmWorn", "Key": piece, "Value": g.lit_bool("lt", "true")}); g.get("g3", "SmWorn"); g.call("rw", K_MAP, "Map_Remove", inp={"TargetMap": "@g3.SmWorn", "Key": piece})
    noop(g, "j"); g.chain("entry", "bm", "ad", "bw", "aw", "j"); g.chain("bw:else", "rw", "j"); g.chain("j", inc(g, "im", "ScMoveN"), add(g, "at", "ScTouched", piece))
    g.chain("bm:else", *reset_nodes(g, "x", piece))
    return fn("Sc Run clothSlotMove", [param("index", "int")], graph=g)


def f_run_reset():
    g = G(); g.chain("entry", *reset_nodes(g, "x", name_of(g, "pc", at(g, "a", "ScA", "@entry.index"))))
    return fn("Sc Run clothSlotReset", [param("index", "int")], graph=g)


def f_run():
    """After Sc Check: every row to apply - and, unless clean, every row on a piece that is not here (its entry waits for the mod) -
    is run. Then once what Sm Changed does per piece: saved, the catalog built anew, worn pieces re-worn, the pages follow.
    ScMoveN / ScResetN count what was done."""
    g = G(); g.set("z1", "ScMoveN", inp={"ScMoveN": "0"}); g.set("z2", "ScResetN", inp={"ScResetN": "0"}); i = row_loop(g, "fl"); st = at(g, "st", "ScState", i)
    g.call("nc", K_MATH, "Not_PreBool", inp={"A": "@entry.clean"}); g.call("mi", K_MATH, "BooleanAND", inp={"A": int_eq(g, "ism", st, sf.ST_MISSING), "B": "@nc.ReturnValue"})
    g.call("go", K_MATH, "BooleanOR", inp={"A": int_eq(g, "isa", st, sf.ST_APPLY), "B": "@mi.ReturnValue"}); g.branch("bgo", "@go.ReturnValue")
    g.chain("entry", "z1", "z2", clear(g, "ct", "ScTouched"), "fl"); g.chain("fl", "bgo"); dispatch(g, "d", at(g, "cm", "ScCmd", i), i, "run", "bgo")
    g.n("sv", "call_self", function="Sm Save"); g.n("bc", "call_self", function="Build Catalog"); g.get("gt", "ScTouched"); g.foreach("ft", "@gt.ScTouched")
    g.n("rw", "call_self", function="Sm Rewear", inp={"name": "@ft.Array Element"}); g.n("rs", "call_self", function="Refresh State"); g.n("df", "call_self", function="Drawer Refresh")
    g.n("rc", "call_self", function="Drawer Rebuild Clothes"); g.chain("fl:Completed", "sv", "bc", "ft"); g.chain("ft", "rw"); g.chain("ft:Completed", "rs", "df", "rc")
    return fn("Sc Run", [param("clean", "bool")], graph=g)


# ---------------- the import window ----------------
def f_check_click(ui):
    """"Check" found a script (Sc Parse ran): a header that is newer or has no version -> that message. Else the preview and the
    choices: "Run everything", "Without missing pieces" only when some rows are on pieces that are here and some are not; nothing
    to do -> only "Close"."""
    g = G(); g.get("gk", "ScKind"); g.branch("bok", int_eq(g, "fine", "@gk.ScKind", sf.KIND_OK))
    g.call("es", K_MATH, "SelectString", inp={"A": ui.ts(g, "tv", "Script_ErrVersion"), "B": ui.ts(g, "th", "Script_ErrHeader"), "bPickA": int_eq(g, "newer", "@gk.ScKind", sf.KIND_NEWER)})
    g.call("et", K_TXT, "Conv_StringToText", inp={"InString": "@es.ReturnValue"}); g.get("gp", "Panel"); g.call("se", ui.W_PANEL, "Share Set Status", inp={"self": "@gp.Panel", "text": "@et.ReturnValue"})
    g.n("ck", "call_self", function="Sc Check"); g.get("gp2", "Panel"); g.call("ss", ui.W_PANEL, "Share Set Status", inp={"self": "@gp2.Panel", "text": "@ck.summary"})
    g.call("ha", K_MATH, "Greater_IntInt", inp={"A": "@ck.apply", "B": "0"}); g.call("hm", K_MATH, "Greater_IntInt", inp={"A": "@ck.missing", "B": "0"})
    g.call("any", K_MATH, "BooleanOR", inp={"A": "@ha.ReturnValue", "B": "@hm.ReturnValue"}); g.call("both", K_MATH, "BooleanAND", inp={"A": "@ha.ReturnValue", "B": "@hm.ReturnValue"})
    g.branch("bany", "@any.ReturnValue"); g.branch("bboth", "@both.ReturnValue")
    l1 = ui.share_links(g, "la", [("ScriptAll", "Script_RunAll"), ("ScriptClean", "Share_ImportClean"), ("ShareClose", "Share_Cancel")])
    l2 = ui.share_links(g, "lb", [("ScriptAll", "Script_RunAll"), ("ShareClose", "Share_Cancel")]); l3 = ui.share_links(g, "lc", [("ShareClose", "Share_Close")])
    g.chain("entry", "bok", "ck", "ss", "bany", "bboth", *l1); g.chain("bboth:else", *l2); g.chain("bany:else", *l3); g.chain("bok:else", "se")
    return fn("Sc Check Click", graph=g)


def f_run_click(ui, clean):
    """Run everything / without missing pieces: the window closes, a notice says what was done, Manage follows when it is shown."""
    g = G(); g.n("rn", "call_self", function="Sc Run", inp={"clean": "true" if clean else "false"}); g.get("gp", "Panel"); g.call("hd", ui.W_PANEL, "Share Hide", inp={"self": "@gp.Panel"})
    g.get("gm", "ScMoveN"); g.get("gr", "ScResetN")
    msg = replace(g, "r", ui.ts(g, "td", "Script_Done"), (("%a", int_str(g, "ms", "@gm.ScMoveN")), ("%b", int_str(g, "rs", "@gr.ScResetN"))))
    g.call("mt", K_TXT, "Conv_StringToText", inp={"InString": msg}); ui.pop(g, "pn", "@mt.ReturnValue"); g.n("fp", "call_self", function="Focus Panel")
    g.get("gpg", "Page"); g.call("im", K_MATH, "EqualEqual_NameName", inp={"A": "@gpg.Page", "B": "Manage"}); g.branch("bm", "@im.ReturnValue"); g.n("rm", "call_self", function="Rebuild Manage")
    g.chain("entry", "rn", "hd", "pn", "fp", "bm", "rm")
    return fn("Sc Run Clean" if clean else "Sc Run All", graph=g)


# ---------------- export ----------------
def f_word():
    """A word as the writer puts it: in quotes (with \\\\ and \\") when it is empty or holds a blank, a tab, # or a quote."""
    g = G(); g.call("em", K_STR, "IsEmpty", inp={"InString": "@entry.s"}); need = "@em.ReturnValue"
    for i, c in enumerate(sf.NEEDS_QUOTES):
        g.call("c%d" % i, K_STR, "Contains", inp={"SearchIn": "@entry.s", "Substring": c, "bUseCase": "true", "bSearchFromEnd": "false"})
        g.call("o%d" % i, K_MATH, "BooleanOR", inp={"A": need, "B": "@c%d.ReturnValue" % i}); need = "@o%d.ReturnValue" % i
    g.call("q1", K_STR, "Concat_StrStr", inp={"A": '"', "B": replace(g, "e", "@entry.s", (("\\", "\\\\"), ('"', '\\"')))}); g.call("q2", K_STR, "Concat_StrStr", inp={"A": "@q1.ReturnValue", "B": '"'})
    g.call("sel", K_MATH, "SelectString", inp={"A": "@q2.ReturnValue", "B": "@entry.s", "bPickA": need}); g.link("sel.ReturnValue", "return.out")
    return fn("Sc Word", [param("s", "string")], [param("out", "string")], graph=g, pure=True)


def f_groups(ui):
    """The moved pieces (SmSlot) by where they come from: a group per mod (key = its pak, named as Manage > Usage names it), then
    "-" for pieces of the base game, then "?" for pieces that are not installed. ScPieces, ScGrpOf (piece -> key), ScGrpKeys /
    ScGrpNames / ScGrpN (pieces per group)."""
    g = G(); ids = [clear(g, "c" + v, v, m) for v, m in (("ScGrpKeys", False), ("ScGrpNames", False), ("ScGrpN", False), ("ScGrpOf", True))]
    g.n("ld", "call_self", function="Sm Load"); g.get("gs", "SmSlot"); g.call("ks", K_MAP, "Map_Keys", inp={"TargetMap": "@gs.SmSlot"}); g.set("sp", "ScPieces", inp={"ScPieces": "@ks.Keys"})
    g.chain("entry", *ids, "ld", "ks", "sp"); tail = "sp"
    for k, what in enumerate(("mod", "base", "gone")):
        p = "p%d" % k; g.get(p + "gp", "ScPieces"); g.foreach(p + "fe", "@%sgp.ScPieces" % p); E = "@%sfe.Array Element" % p
        g.get(p + "gib", "ItemByName"); g.call(p + "kn", K_MAP, "Map_Contains", inp={"TargetMap": "@%sgib.ItemByName" % p, "Key": E})
        if what != "gone": g.n(p + "im", "call_self", function="Item Mod", inp={"row": E})
        if what == "mod":
            g.call(p + "is", K_MATH, "BooleanAND", inp={"A": "@%skn.ReturnValue" % p, "B": "@%sim.found" % p}); g.call(p + "ms", K_STR, "Conv_NameToString", inp={"InName": "@%sim.mod" % p}); key = "@%sms.ReturnValue" % p
            g.n(p + "cp", "call_self", function="Usage Mod Caption", inp={"mod": "@%sim.mod" % p}); cap = "@%scp.s" % p
        elif what == "base":
            g.call(p + "nf", K_MATH, "Not_PreBool", inp={"A": "@%sim.found" % p}); g.call(p + "is", K_MATH, "BooleanAND", inp={"A": "@%skn.ReturnValue" % p, "B": "@%snf.ReturnValue" % p})
            key = g.lit_str(p + "lk", GRP_BASE); cap = ui.ts(g, p + "tc", "Script_BaseGame")
        else:
            g.call(p + "is", K_MATH, "Not_PreBool", inp={"A": "@%skn.ReturnValue" % p}); key = g.lit_str(p + "lk", GRP_GONE); cap = ui.ts(g, p + "tc", "Script_NotInstalled")
        g.branch(p + "b", "@%sis.ReturnValue" % p); g.get(p + "go", "ScGrpOf"); g.call(p + "ao", K_MAP, "Map_Add", inp={"TargetMap": "@%sgo.ScGrpOf" % p, "Key": E, "Value": key})
        g.get(p + "gk", "ScGrpKeys"); g.call(p + "fi", K_ARR, "Array_Find", inp={"TargetArray": "@%sgk.ScGrpKeys" % p, "ItemToFind": key})
        g.call(p + "new", K_MATH, "Less_IntInt", inp={"A": "@%sfi.ReturnValue" % p, "B": "0"}); g.branch(p + "bn", "@%snew.ReturnValue" % p)
        g.call(p + "n1", K_MATH, "Add_IntInt", inp={"A": at(g, p + "cn", "ScGrpN", "@%sfi.ReturnValue" % p), "B": "1"})
        g.chain(tail, p + "fe"); g.chain(p + "fe", p + "b", p + "ao", p + "bn", add(g, p + "ak", "ScGrpKeys", key), add(g, p + "an", "ScGrpNames", cap), add(g, p + "a1", "ScGrpN", g.lit_int(p + "l1", "1")))
        g.chain(p + "bn:else", put(g, p + "pn", "ScGrpN", "@%sfi.ReturnValue" % p, "@%sn1.ReturnValue" % p)); tail = p + "fe:Completed"
    return fn("Sc Groups", graph=g)


def f_export_text():
    """The slot overrides as a script: the header, then per group ("mod <pak> "<name>"", or "mod -") its pieces in the order of
    the game's slots, each with its shown name as a comment. Only the ticked groups (ScSel) - all of them when none is ticked.
    undo: the same pieces as clothSlotReset lines."""
    g = G(); g.n("gr", "call_self", function="Sc Groups"); g.call("rn", K_DT, "GetDataTableRowNames", inp={"Table": P_CTT}); g.set("sr", "ScSlotRows", inp={"ScSlotRows": "@rn.OutRowNames"})
    head = add(g, "hd", "ScOut", g.lit_str("lh", "%s %s %d" % (sf.HEADER[0], sf.HEADER[1], sf.VERSION)))
    # is any group ticked that still exists?
    g.set("as0", "ScAnySel", inp={"ScAnySel": "false"}); g.get("gk0", "ScGrpKeys"); g.foreach("f0", "@gk0.ScGrpKeys"); g.get("gs0", "ScSel")
    g.call("in0", K_ARR, "Array_Contains", inp={"TargetArray": "@gs0.ScSel", "ItemToFind": "@f0.Array Element"}); g.branch("b0", "@in0.ReturnValue"); g.set("as1", "ScAnySel", inp={"ScAnySel": "true"})
    g.get("gk", "ScGrpKeys"); g.foreach("fg", "@gk.ScGrpKeys"); K = "@fg.Array Element"; g.get("gs", "ScSel"); g.call("in", K_ARR, "Array_Contains", inp={"TargetArray": "@gs.ScSel", "ItemToFind": K})
    g.get("ga", "ScAnySel"); g.call("na", K_MATH, "Not_PreBool", inp={"A": "@ga.ScAnySel"}); g.call("take", K_MATH, "BooleanOR", inp={"A": "@na.ReturnValue", "B": "@in.ReturnValue"}); g.branch("bt", "@take.ReturnValue")
    g.call("ib", K_STR, "EqualEqual_StrStr", inp={"A": K, "B": GRP_BASE}); g.call("ig", K_STR, "EqualEqual_StrStr", inp={"A": K, "B": GRP_GONE}); g.call("nomod", K_MATH, "BooleanOR", inp={"A": "@ib.ReturnValue", "B": "@ig.ReturnValue"})
    g.n("wk", "call_self", function="Sc Word", inp={"s": K}); cap = replace(g, "ce", at(g, "gn", "ScGrpNames", "@fg.Array Index"), (("\\", "\\\\"), ('"', '\\"')))
    g.call("m1", K_STR, "Concat_StrStr", inp={"A": "mod ", "B": "@wk.out"}); g.call("m2", K_STR, "Concat_StrStr", inp={"A": "@m1.ReturnValue", "B": ' "'}); g.call("m3", K_STR, "Concat_StrStr", inp={"A": "@m2.ReturnValue", "B": cap})
    g.call("m4", K_STR, "Concat_StrStr", inp={"A": "@m3.ReturnValue", "B": '"'}); g.call("ml", K_MATH, "SelectString", inp={"A": "mod " + sf.NO_MOD, "B": "@m4.ReturnValue", "bPickA": "@nomod.ReturnValue"})
    g.get("grs", "ScSlotRows"); g.foreach("fs", "@grs.ScSlotRows"); g.get("gpc", "ScPieces"); g.foreach("fp", "@gpc.ScPieces"); P = "@fp.Array Element"
    g.get("ggo", "ScGrpOf"); g.call("fo", K_MAP, "Map_Find", inp={"TargetMap": "@ggo.ScGrpOf", "Key": P}); g.call("eg", K_STR, "EqualEqual_StrStr", inp={"A": "@fo.Value", "B": K})
    g.get("gsm", "SmSlot"); g.call("fsl", K_MAP, "Map_Find", inp={"TargetMap": "@gsm.SmSlot", "Key": P}); g.call("es", K_MATH, "EqualEqual_NameName", inp={"A": "@fsl.Value", "B": "@fs.Array Element"})
    g.call("mine", K_MATH, "BooleanAND", inp={"A": "@eg.ReturnValue", "B": "@es.ReturnValue"}); g.branch("bp", "@mine.ReturnValue")
    g.call("pstr", K_STR, "Conv_NameToString", inp={"InName": P}); g.n("wp", "call_self", function="Sc Word", inp={"s": "@pstr.ReturnValue"})
    g.call("sstr", K_STR, "Conv_NameToString", inp={"InName": "@fs.Array Element"}); g.n("wsl", "call_self", function="Sc Word", inp={"s": "@sstr.ReturnValue"})
    g.get("gsw", "SmWorn"); g.call("wn", K_MAP, "Map_Contains", inp={"TargetMap": "@gsw.SmWorn", "Key": P}); g.call("wsfx", K_MATH, "SelectString", inp={"A": " " + sf.WORN, "B": "", "bPickA": "@wn.ReturnValue"})
    name = sf.COMMANDS[sf.CMD_MOVE - 1][0]; rname = sf.COMMANDS[sf.CMD_RESET - 1][0]
    g.call("v1", K_STR, "Concat_StrStr", inp={"A": name + " ", "B": "@wp.out"}); g.call("v2", K_STR, "Concat_StrStr", inp={"A": "@v1.ReturnValue", "B": " "}); g.call("v3", K_STR, "Concat_StrStr", inp={"A": "@v2.ReturnValue", "B": "@wsl.out"})
    g.call("v4", K_STR, "Concat_StrStr", inp={"A": "@v3.ReturnValue", "B": "@wsfx.ReturnValue"}); g.call("u1", K_STR, "Concat_StrStr", inp={"A": rname + " ", "B": "@wp.out"})
    g.call("ln", K_MATH, "SelectString", inp={"A": "@u1.ReturnValue", "B": "@v4.ReturnValue", "bPickA": "@entry.undo"})
    g.get("gib", "ItemByName"); g.call("fi", K_MAP, "Map_Find", inp={"TargetMap": "@gib.ItemByName", "Key": P}); g.brk("bi", S_ITEM, "@fi.Value")
    lbl = replace(g, "lb", "@bi.DisplayName", (("\n", " "), ("\r", ""))); g.call("le", K_STR, "IsEmpty", inp={"InString": lbl})
    g.call("c1", K_STR, "Concat_StrStr", inp={"A": "@ln.ReturnValue", "B": "   # "}); g.call("c2", K_STR, "Concat_StrStr", inp={"A": "@c1.ReturnValue", "B": lbl})
    g.call("full", K_MATH, "SelectString", inp={"A": "@ln.ReturnValue", "B": "@c2.ReturnValue", "bPickA": "@le.ReturnValue"})
    g.chain("entry", "gr", "rn", "sr", clear(g, "co", "ScOut"), head, "as0", "f0"); g.chain("f0", "b0", "as1"); g.chain("f0:Completed", "fg")
    g.chain("fg", "bt", add(g, "ab", "ScOut", g.lit_str("lblank", "")), add(g, "am", "ScOut", "@ml.ReturnValue"), "fs"); g.chain("fs", "fp"); g.chain("fp", "bp", add(g, "al", "ScOut", "@full.ReturnValue"))
    g.get("go", "ScOut"); g.call("jn", K_STR, "JoinStringArray", inp={"SourceArray": "@go.ScOut", "Separator": "\n"}); g.call("nl", K_STR, "Concat_StrStr", inp={"A": "@jn.ReturnValue", "B": "\n"})
    g.chain("fg:Completed", "return"); g.link("nl.ReturnValue", "return.text")
    return fn("Sc Export Text", [param("undo", "bool")], [param("text", "string")], graph=g)


def f_export(undo):
    g = G(); g.n("t", "call_self", function="Sc Export Text", inp={"undo": "true" if undo else "false"}); g.n("o", "call_self", function="Open Share Export", inp={"text": "@t.text"}); g.chain("entry", "t", "o")
    return fn("Sc Export Undo" if undo else "Sc Export", graph=g)


def row_check(g, p, ui, key_pin):
    """The page row of group key_pin (ShPageRows["slots:<key>"]) shows whether ScSel has it. Returns (head, tail)."""
    g.call(p + "rk", K_STR, "Concat_StrStr", inp={"A": "slots:", "B": key_pin}); g.get(p + "gr", "ShPageRows"); g.call(p + "f", K_MAP, "Map_Find", inp={"TargetMap": "@%sgr.ShPageRows" % p, "Key": "@%srk.ReturnValue" % p})
    g.call(p + "v", K_SYS, "IsValid", inp={"Object": "@%sf.Value" % p}); g.branch(p + "b", "@%sv.ReturnValue" % p)
    g.call(p + "a", K_STR, "Concat_StrStr", inp={"A": "ScTick:", "B": key_pin}); g.get(p + "gs", "ScSel"); g.call(p + "c", K_ARR, "Array_Contains", inp={"TargetArray": "@%sgs.ScSel" % p, "ItemToFind": key_pin})
    g.cast(p + "cv", ui.W_VALROW, "@%sf.Value" % p)
    g.call(p + "sc", ui.W_VALROW, "Set Check", inp={"self": "@%scv.AsW_ValueRow" % p, "action": name_of(g, p + "an", "@%sa.ReturnValue" % p), "checked": "@%sc.ReturnValue" % p, "shown": "true"})
    j = noop(g, p + "j"); g.chain(p + "b", p + "sc", j); g.chain(p + "b:else", j); return p + "b", j


def f_tick(ui):
    """A group's check box. The key comes back from the row's action - a Name, whose spelling may differ in case - so the group
    is looked up without case and its own key goes in / out of ScSel."""
    g = G(); g.get("gk", "ScGrpKeys"); g.foreach("fe", "@gk.ScGrpKeys"); K = "@fe.Array Element"; g.call("eq", K_STR, "EqualEqual_StriStri", inp={"A": K, "B": "@entry.key"}); g.branch("be", "@eq.ReturnValue")
    g.get("gs", "ScSel"); g.call("has", K_ARR, "Array_Contains", inp={"TargetArray": "@gs.ScSel", "ItemToFind": K}); g.branch("bh", "@has.ReturnValue")
    g.get("gs2", "ScSel"); g.call("rm", K_ARR, "Array_RemoveItem", inp={"TargetArray": "@gs2.ScSel", "Item": K}); h, t = row_check(g, "rc_", ui, K)
    g.chain("entry", "fe"); g.chain("fe", "be", "bh", "rm", h); g.chain("bh:else", add(g, "ad", "ScSel", K), h)
    return fn("Sc Tick", [param("key", "string")], graph=g)


def f_tick_all(ui, on):
    g = G(); g.get("gk", "ScGrpKeys"); g.foreach("fe", "@gk.ScGrpKeys"); K = "@fe.Array Element"; h, t = row_check(g, "rc_", ui, K)
    if on: g.get("gs", "ScSel"); g.call("ch", K_ARR, "Array_AddUnique", inp={"TargetArray": "@gs.ScSel", "NewItem": K})
    else: g.get("gs", "ScSel"); g.call("ch", K_ARR, "Array_RemoveItem", inp={"TargetArray": "@gs.ScSel", "Item": K})
    g.chain("entry", "fe"); g.chain("fe", "ch", h)
    return fn("Sc Tick All" if on else "Sc Tick None", graph=g)


def f_page_section(ui):
    """Manage > Share, below the kinds: when pieces are moved, a heading "Slot assignments (n)" with "all" / "none" / "Export as
    script…" / "Reverse script…" and a table with a row per group (check box, name, number of pieces)."""
    g = G(); cw, sm_, tt, ts = ui.create_widget, ui.set_manager, ui.tt, ui.ts
    g.n("gr", "call_self", function="Sc Groups"); n = length(g, "n", "ScPieces"); g.call("gt", K_MATH, "Greater_IntInt", inp={"A": n, "B": "0"}); g.branch("b", "@gt.ReturnValue")
    g.call("c1", K_STR, "Concat_StrStr", inp={"A": ts(g, "th", "Script_H_Slots"), "B": " ("}); g.call("c2", K_STR, "Concat_StrStr", inp={"A": "@c1.ReturnValue", "B": int_str(g, "ns", n)})
    g.call("c3", K_STR, "Concat_StrStr", inp={"A": "@c2.ReturnValue", "B": ")"}); g.call("ct", K_TXT, "Conv_StringToText", inp={"InString": "@c3.ReturnValue"})
    hw = cw(g, "hw", ui.W_LINKROW); sm_(g, "hsm", ui.W_LINKROW, hw); g.call("hi", ui.W_LINKROW, "Init", inp={"self": hw, "caption": "@ct.ReturnValue", "indent": "0", "header": "true"})
    g.call("hg", ui.W_LINKROW, "Set Gap", inp={"self": hw, "top": "18", "bottom": "2"}); links = []
    for p, act, key in (("la", "ScAll", "Share_SelAll"), ("ln", "ScNone", "Share_SelNone"), ("lx", "ScExport", "Script_Export"), ("lu", "ScExportUndo", "Script_ExportUndo")):
        links += ui.rag_link(g, p, g.lit_name(p + "n", act), tt(g, p + "t", key), None, target=hw)
    g.get("gph", "Panel"); g.call("ah", ui.W_PANEL, "Add Manage Row", inp={"self": "@gph.Panel", "widget": hw})
    sw = cw(g, "sw", ui.W_SECTION); sm_(g, "ssm", ui.W_SECTION, sw); g.call("si", ui.W_SECTION, "Init", inp={"self": sw, "caption": tt(g, "st", "Script_H_Slots")}); g.call("shm", ui.W_SECTION, "Set Head Mode", inp={"self": sw, "mode": "3"})
    g.set("sts", "TmpSection", inp={"TmpSection": sw}); g.get("gps", "Panel"); g.get("gts", "TmpSection"); g.call("as", ui.W_PANEL, "Add Manage Row", inp={"self": "@gps.Panel", "widget": "@gts.TmpSection"})
    g.get("gk", "ScGrpKeys"); g.foreach("fe", "@gk.ScGrpKeys"); K = "@fe.Array Element"
    g.call("nmt", K_TXT, "Conv_StringToText", inp={"InString": at(g, "nm", "ScGrpNames", "@fe.Array Index")})
    g.call("cnt", K_TXT, "Conv_StringToText", inp={"InString": replace(g, "cr", ts(g, "tp", "Script_Pieces"), (("%n", int_str(g, "cs", at(g, "cn", "ScGrpN", "@fe.Array Index"))),))})
    rw = cw(g, "rw", ui.W_VALROW); sm_(g, "rsm", ui.W_VALROW, rw); g.call("ri", ui.W_VALROW, "Init", inp={"self": rw, "label": "@nmt.ReturnValue", "value": "@cnt.ReturnValue", "header": "false"})
    g.call("rwd", ui.W_VALROW, "Set Wide", inp={"self": rw}); g.call("ra", K_STR, "Concat_StrStr", inp={"A": "ScTick:", "B": K}); g.get("gss", "ScSel")
    g.call("on", K_ARR, "Array_Contains", inp={"TargetArray": "@gss.ScSel", "ItemToFind": K})
    g.call("rc", ui.W_VALROW, "Set Check", inp={"self": rw, "action": name_of(g, "ran", "@ra.ReturnValue"), "checked": "@on.ReturnValue", "shown": "true"})
    g.get("gts2", "TmpSection"); g.call("rad", ui.W_SECTION, "Add Row", inp={"self": "@gts2.TmpSection", "row": rw}); g.call("rk", K_STR, "Concat_StrStr", inp={"A": "slots:", "B": K})
    g.get("gpr", "ShPageRows"); g.call("rm", K_MAP, "Map_Add", inp={"TargetMap": "@gpr.ShPageRows", "Key": "@rk.ReturnValue", "Value": rw})
    g.chain("entry", "gr", "b", "hw_cr", "hsm", "hi", "hg", *links, "ah", "sw_cr", "ssm", "si", "shm", "sts", "as", "fe")
    g.chain("fe", "rw_cr", "rsm", "ri", "rwd", "rc", "rad", "rm")
    return fn("Sc Page Section", graph=g)


# name -> its functions: "valid" (beyond the count of arguments), "check" and "run" take the row's index; "piece": the first
# argument is a piece, and its last valid row wins. A command without functions only informs ("mod" is read by Sc Add Row).
BUILDERS = {"mod": {},
            "clothSlotMove": {"valid": "Sc Valid clothSlotMove", "check": "Sc Check clothSlotMove", "run": "Sc Run clothSlotMove", "piece": True},
            "clothSlotReset": {"check": "Sc Check clothSlotReset", "run": "Sc Run clothSlotReset", "piece": True}}
assert set(BUILDERS) == {n for n, _, _ in sf.COMMANDS}

ACTIONS = [("ScriptAll", "Sc Run All"), ("ScriptClean", "Sc Run Clean"), ("ScExport", "Sc Export"), ("ScExportUndo", "Sc Export Undo"), ("ScAll", "Sc Tick All"), ("ScNone", "Sc Tick None")]
TICK_PREFIX = "ScTick:"   # + the group's key: Sc Tick


def functions(ui):
    """For gen_manager_ui (50_manager_ui.json). ui = that module (its helpers and widget classes) - passed in, it imports this one."""
    return [f_split_line(), f_read_header(), f_add_row(), f_parse(), f_fail_row(ui), f_valid_row(), f_valid_move(), f_check_move(), f_check_reset(), f_rate_row(), f_check_row(), f_check(ui),
            f_run_move(), f_run_reset(), f_run(), f_check_click(ui), f_run_click(ui, False), f_run_click(ui, True),
            f_word(), f_groups(ui), f_export_text(), f_export(False), f_export(True), f_tick(ui), f_tick_all(ui, True), f_tick_all(ui, False), f_page_section(ui)]


def test_hooks(g):
    """Custom events for tests/editor/test_script.py (in the manager's event graph)."""
    g.custom("tsc0", "Test Sc Parse", [param("text", "string")]); g.n("tsc0_c", "call_self", function="Sc Parse", inp={"text": "@tsc0.text"}); g.chain("tsc0", "tsc0_c")
    g.custom("tsc1", "Test Sc Check"); g.n("tsc1_c", "call_self", function="Sc Check"); g.call("tsc1_s", K_TXT, "Conv_TextToString", inp={"InText": "@tsc1_c.summary"})
    g.set("tsc1_t", "TmpStr", inp={"TmpStr": "@tsc1_s.ReturnValue"}); g.chain("tsc1", "tsc1_c", "tsc1_t")
    g.custom("tsc2", "Test Sc Run", [param("clean", "bool")]); g.n("tsc2_c", "call_self", function="Sc Run", inp={"clean": "@tsc2.clean"}); g.chain("tsc2", "tsc2_c")
    g.custom("tsc3", "Test Sc Export", [param("undo", "bool")]); g.n("tsc3_c", "call_self", function="Sc Export Text", inp={"undo": "@tsc3.undo"})
    g.set("tsc3_t", "TmpStr", inp={"TmpStr": "@tsc3_c.text"}); g.chain("tsc3", "tsc3_c", "tsc3_t")
    g.custom("tsc4", "Test Sc Split", [param("line", "string")]); g.n("tsc4_c", "call_self", function="Sc Split Line", inp={"line": "@tsc4.line"}); g.chain("tsc4", "tsc4_c")
    g.custom("tsc5", "Test Sc Tick", [param("key", "string")]); g.n("tsc5_c", "call_self", function="Sc Tick", inp={"key": "@tsc5.key"}); g.chain("tsc5", "tsc5_c")
