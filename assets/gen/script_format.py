"""AltUI scripts (internal design notes): the format. AltUI reads, checks, runs and writes them in
Blueprint (script.py generates that from the table here); this is the same reader, check, run and writer in Python, for the
tests and the docs.

    altui script 1
    # a comment
    mod Some_Pak "Shown name"
    clothSlotMove Piece Skirt worn      # the piece's shown name
    clothSlotReset OtherPiece

One line, one command; words are separated by blanks or tabs; "..." is one word (\\" and \\\\ inside it); # starts a comment.
Command names go from the general to the specific - area, thing, action (clothSlotMove) - and are compared without case, like
slots, pieces and paks. A script is run once: its result goes into AltUI's own settings, nothing of the script is kept."""
import re

HEADER = ("altui", "script"); VERSION = 1
WORN = "worn"       # third word of clothSlotMove: also worn in that slot
NO_MOD = "-"        # "mod -": the lines after it belong to no mod
MAX_ERR_LINES = 10  # error lines (and line numbers of unknown pieces) the check shows

# name, least and most arguments. The index + 1 is the command's number (0 = unknown).
COMMANDS = [("mod", 1, 2), ("clothSlotMove", 2, 3), ("clothSlotReset", 1, 1)]
CMD_UNKNOWN = 0; CMD_MOD = 1; CMD_MOVE = 2; CMD_RESET = 3

KIND_NONE = 0; KIND_OK = 1; KIND_NEWER = 2; KIND_BAD_HEADER = 3      # what a text is
ST_APPLY = 0; ST_SAME = 1; ST_ERROR = 2; ST_MISSING = 3; ST_SUPERSEDED = 4; ST_NOTE = 5   # a row after the check
EFF_NONE = 0; EFF_MOVE = 1; EFF_RESET = 2                             # what a row does
ERR_COMMAND = "Script_ErrCommand"; ERR_ARGS = "Script_ErrArgs"; ERR_SLOT = "Script_ErrSlot"

PH_BACKSLASH = "\u0001"; PH_QUOTE = "\u0002"   # stand in for \\ and \" while a line is cut at its quotes
NEEDS_QUOTES = (" ", "\t", "#", '"')


def split_line(line):
    """The words of one line (without its comment)."""
    parts = line.replace("\\\\", PH_BACKSLASH).replace('\\"', PH_QUOTE).split('"'); words = []
    for i, p in enumerate(parts):
        if i % 2:   # inside quotes: one word, as it is
            words.append(p.replace(PH_QUOTE, '"').replace(PH_BACKSLASH, "\\")); continue
        cut = "#" in p
        if cut: p = p[:p.index("#")]
        p = p.replace(PH_QUOTE, '\\"').replace(PH_BACKSLASH, "\\\\").replace("\t", " ")   # outside quotes nothing is an escape
        words += [w for w in p.split(" ") if w]
        if cut: break
    return words


def atoi(s):
    """A whole number at the start of s, 0 without one (as Blueprint's Conv_StringToInt)."""
    m = re.match(r"\s*-?\d+", s); return int(m.group()) if m else 0


class Row:
    def __init__(self, ln, cmd, args, mod):
        self.ln, self.cmd, self.args, self.mod = ln, cmd, args, mod   # line number (from 1), command number, arguments, the mod it belongs to
        self.state = ST_NOTE; self.eff = EFF_NONE; self.err = ""

    def arg(self, i): return self.args[i] if i < len(self.args) else ""


class Script:
    def __init__(self): self.kind = KIND_NONE; self.version = 0; self.rows = []; self.mod_names = {}


def command_number(word):
    for i, (name, _, _) in enumerate(COMMANDS):
        if name.lower() == word.lower(): return i + 1
    return CMD_UNKNOWN


def parse(text):
    """The text as rows. The first line that is neither empty nor a comment must be the header; otherwise the text is no script."""
    sc = Script(); head = False; cur = None
    for i, raw in enumerate(text.split("\n")):
        t = raw.strip()
        if not t or t.startswith("#"): continue
        if not head and t.startswith("{"): break   # JSON
        w = split_line(t)
        if not head:
            if len(w) < 2 or w[0].lower() != HEADER[0] or w[1].lower() != HEADER[1]: break
            head = True; sc.version = atoi(w[2]) if len(w) > 2 else 0
            sc.kind = KIND_BAD_HEADER if sc.version < 1 else (KIND_NEWER if sc.version > VERSION else KIND_OK)
            if sc.kind != KIND_OK: break
            continue
        if not w: continue
        row = Row(i + 1, command_number(w[0]), w[1:], cur)
        if row.cmd == CMD_MOD and COMMANDS[0][1] <= len(row.args) <= COMMANDS[0][2]:
            cur = None if row.args[0] == NO_MOD else row.args[0]; row.mod = cur
            if cur is not None and len(row.args) > 1: sc.mod_names[cur.lower()] = row.args[1]
        sc.rows.append(row)
    return sc


class Model:
    """What a script meets: the installed pieces with their slot of the game's table, the slots, the installed mods, and the
    moved pieces (piece -> slot, the set of those worn there). Names are compared without case."""
    def __init__(self, pieces=None, slots=(), mods=(), moved=None, worn=()):
        self.pieces = {k.lower(): v for k, v in (pieces or {}).items()}; self.slots = {s.lower(): s for s in slots}
        self.mods = {m.lower() for m in mods}; self.moved = {k.lower(): v for k, v in (moved or {}).items()}; self.worn = {w.lower() for w in worn}

    def state(self): return dict(self.moved), set(self.worn)


class Report:
    def __init__(self):
        self.move_n = self.reset_n = self.same_n = self.miss_n = self.unk_n = 0
        self.miss_mods = {}; self.unk_lines = []; self.errors = []   # pak -> lines; line numbers of unknown pieces; (line, key)

    @property
    def apply(self): return self.move_n + self.reset_n


def _validate(row, model):
    """ST_ERROR and the reason, or what the row is to do."""
    if row.cmd == CMD_UNKNOWN: return ERR_COMMAND
    _, lo, hi = COMMANDS[row.cmd - 1]
    if not lo <= len(row.args) <= hi: return ERR_ARGS
    if row.cmd == CMD_MOVE:
        if row.arg(1).lower() not in model.slots: return ERR_SLOT
        if len(row.args) == 3 and row.arg(2).lower() != WORN: return ERR_ARGS
    return ""


def check(sc, model):
    """Every row gets its state and effect; nothing is changed. Two passes: what is valid (and which row is a piece's last),
    then what each valid row would do here."""
    rep = Report(); last = {}
    for i, r in enumerate(sc.rows):
        r.err = _validate(r, model); r.eff = EFF_NONE
        if r.err: r.state = ST_ERROR; rep.errors.append((r.ln, r.err)); continue
        r.state = ST_NOTE
        if r.cmd in (CMD_MOVE, CMD_RESET): last[r.arg(0).lower()] = i
    for i, r in enumerate(sc.rows):
        if r.state == ST_ERROR or r.cmd not in (CMD_MOVE, CMD_RESET): continue
        piece = r.arg(0).lower()
        if last[piece] != i: r.state = ST_SUPERSEDED; continue
        known = piece in model.pieces
        if r.cmd == CMD_MOVE:
            slot = model.slots[r.arg(1).lower()]; want = len(r.args) == 3
            r.eff = EFF_RESET if known and model.pieces[piece].lower() == slot.lower() else EFF_MOVE   # the table's own slot = no entry
        else: r.eff = EFF_RESET
        if r.eff == EFF_MOVE: same = model.moved.get(piece, "").lower() == slot.lower() and (piece in model.worn) == want
        else: same = piece not in model.moved
        if same: r.state = ST_SAME; rep.same_n += 1
        elif not known:
            r.state = ST_MISSING; rep.miss_n += 1
            if r.mod is not None and r.mod.lower() not in model.mods: rep.miss_mods[r.mod.lower()] = rep.miss_mods.get(r.mod.lower(), 0) + 1
            else: rep.unk_n += 1; rep.unk_lines.append(r.ln)
        else:
            r.state = ST_APPLY
            if r.eff == EFF_MOVE: rep.move_n += 1
            else: rep.reset_n += 1
    return rep


def run(sc, model, clean=False):
    """After check(): the rows to apply - and, unless clean, those on missing pieces - change the model. Returns (moved, reset)."""
    n = [0, 0]
    for r in sc.rows:
        if r.state != ST_APPLY and not (r.state == ST_MISSING and not clean): continue
        piece = r.arg(0).lower()
        if r.eff == EFF_MOVE:
            model.moved[piece] = model.slots[r.arg(1).lower()]
            if len(r.args) == 3: model.worn.add(piece)
            else: model.worn.discard(piece)
            n[0] += 1
        elif r.eff == EFF_RESET:
            model.moved.pop(piece, None); model.worn.discard(piece); n[1] += 1
    return tuple(n)


def word(s):
    """A word as the writer puts it: in quotes when it is empty or holds a blank, a tab, # or a quote."""
    if s and not any(c in s for c in NEEDS_QUOTES): return s
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def write(groups, undo=False):
    """groups: [(pak or None, shown name, [(piece, slot, worn, label)])]. undo: the same pieces as clothSlotReset lines."""
    out = ["%s %s %d" % (HEADER[0], HEADER[1], VERSION)]
    for pak, caption, pieces in groups:
        out.append("")
        out.append("mod " + NO_MOD if pak is None else "mod %s %s" % (word(pak), '"' + caption.replace("\\", "\\\\").replace('"', '\\"') + '"'))
        for piece, slot, worn, label in pieces:
            line = "clothSlotReset " + word(piece) if undo else "clothSlotMove %s %s" % (word(piece), word(slot)) + (" " + WORN if worn else "")
            out.append(line + ("   # " + label if label else ""))
    return "\n".join(out) + "\n"
