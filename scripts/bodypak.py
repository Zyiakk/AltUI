#!/usr/bin/env python3
"""Body mod converter: original body pak (replaces Project/Character/Jodi/Body/Female) -> BodyAltUI_<Name>.pak
(TKA mod: /Game/Mod/BodyAltUI_<Name>/Female + TKA_Mod_Table), selectable in AltUI (Body Shape tab).

  bodypak.py <Original.pak> [--name Slim] [--title "Display name"] [--out DIR] [--force] [--skins Skins.pak] [--no-face]
  bodypak.py --add-face <BodyAltUI_X.pak>      (face shape morphs and gaze angles for a chip that is already converted)

Writes a pak v11 (format of the kit's UnrealPak). v11 sources: compressed blocks are copied byte-identically (no Oodle needed);
v3–v8 sources (zlib/none): extracted and stored uncompressed. Standard library only at runtime.
Format reference: Engine/Source/Runtime/PakFile (FPakInfo::Serialize, FPakFile::EncodePakEntry, AddEntryToIndex, HashPath).
"""
import os, sys, re, json, struct, hashlib, zlib, argparse
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from pak11_extract import Pak
from pakio import open_pak, norm_key
from uasset_datatable import make_mod_table, make_body_scale_table, make_skin_table, make_face_morphs_table
from uasset_pkg import Package
import bodypak_abp
import bodyscale_groups as bg
import bodyskins as bs
import facemorph
import gazemeasure

MAGIC = 0x5A6F12E1; VERSION = 11
MOUNT_PREFIX = "../../../TheKillingAntidote/Content/Mod/"
CONTENT = "TheKillingAntidote/Content/"
MESH_SUFFIX = "project/character/jodi/body/female.uasset"
GAME_OWN = {"/Game/Project/Character/Jodi/Body/Female_Skeleton", "/Game/Project/Character/Jodi/Body/Female_PhysicsAsset"}


def fstr(s):
    """FString, ASCII (length incl. null byte)."""
    b = s.encode("ascii") + b"\0"; return struct.pack("<i", len(b)) + b


def path_hash(rel, seed):
    """FPakFile::HashPath (v11): FFnv::MemFnv64 over the lower-cased relative path as UTF-16LE."""
    h = (0xcbf29ce484222325 + seed) & 0xFFFFFFFFFFFFFFFF
    for b in rel.lower().encode("utf-16-le"):
        h ^= b; h = (h * 0x00000100000001b3) & 0xFFFFFFFFFFFFFFFF
    return h


def encode_entry(off, e):
    """FPakFile::EncodePakEntry: e = dict(usz, sz, comp, bs, blocks[(start, end) relative to the entry])."""
    if max(off, e["sz"], e["usz"]) > 0xFFFFFFFF:
        raise SystemExit("pak > 4 GB is not supported")
    nblk = len(e["blocks"]) if e["comp"] else 0
    bs_packed = (e["bs"] >> 11) & 0x3F
    if (bs_packed << 11) != e["bs"]:
        bs_packed = 0x3F
    flags = (1 << 31) | (1 << 30) | (1 << 29) | (e["comp"] << 23) | (nblk << 6) | bs_packed
    out = struct.pack("<I", flags)
    if bs_packed == 0x3F:
        out += struct.pack("<I", e["bs"])
    out += struct.pack("<II", off, e["usz"])
    if e["comp"]:
        out += struct.pack("<I", e["sz"])
        if nblk > 1:
            out += b"".join(struct.pack("<I", b - a) for a, b in e["blocks"])
    return out


def dir_index(locs):
    """FullDirectoryIndex: {dir: {file: encoded offset}}; root '/', subdirs 'A/B/', parents as empty entries (FPakFile::AddEntryToIndex)."""
    dirs = {"/": {}}
    for rel, loc in locs:
        d, _, f = rel.rpartition("/")
        d = d + "/" if d else "/"
        dirs.setdefault(d, {})[f] = loc
        while d != "/":
            d = d[:-1].rpartition("/")[0]; d = d + "/" if d else "/"
            dirs.setdefault(d, {})
    out = struct.pack("<i", len(dirs))
    for d, files in dirs.items():
        out += fstr(d) + struct.pack("<i", len(files)) + b"".join(fstr(f) + struct.pack("<i", loc) for f, loc in files.items())
    return out


def plain_entry(data):
    """Uncompressed entry: FPakEntry header (offset 0, SHA1 of the data, flags 0, block size 0) + data."""
    hdr = struct.pack("<qqqI", 0, len(data), len(data), 0) + hashlib.sha1(data).digest() + b"\0" + struct.pack("<I", 0)
    return hdr + data, dict(usz=len(data), sz=len(data), comp=0, bs=0, blocks=[])


def raw_entry(pk, key):
    """Data region (header + blocks) of a v11 entry, byte-identical; block offsets are relative and stay valid."""
    en = pk.entry(pk.files[key])
    if en["encr"]:
        raise SystemExit("encrypted entries are not supported: " + key)
    length = en["blocks"][-1][1] if en["comp"] else en["hdr"] + en["sz"]
    pk.f.seek(en["off"]); region = pk.f.read(length)
    if len(region) != length:
        raise SystemExit("pak truncated at " + key)
    return region, dict(usz=en["usz"], sz=en["sz"], comp=en["comp"], bs=en["bs"], blocks=en["blocks"])


def write_pak(out_path, mount, comps, entries, seed):
    """Pak v11, unencrypted: data, primary index, path hash index, directory index, footer. entries = [(relpath, region, e)]."""
    data = b""; encoded = b""; locs = []
    for rel, region, e in entries:
        locs.append((rel, len(encoded))); encoded += encode_entry(len(data), e); data += region
    ph = struct.pack("<i", len(locs)) + b"".join(struct.pack("<Qi", path_hash(rel, seed), loc) for rel, loc in locs)
    fd = dir_index(locs)
    idx_off = len(data)
    head = fstr(mount) + struct.pack("<iQ", len(locs), seed)
    primary_len = len(head) + (4 + 8 + 8 + 20) * 2 + 4 + len(encoded) + 4
    ph_off = idx_off + primary_len; fd_off = ph_off + len(ph)
    primary = head + struct.pack("<iQQ", 1, ph_off, len(ph)) + hashlib.sha1(ph).digest() \
        + struct.pack("<iQQ", 1, fd_off, len(fd)) + hashlib.sha1(fd).digest() \
        + struct.pack("<i", len(encoded)) + encoded + struct.pack("<i", 0)   # FilesNum = 0 (all entries encoded)
    assert len(primary) == primary_len
    names = (list(comps) + [""] * 5)[:5]
    footer = b"\0" * 16 + b"\0" + struct.pack("<Ii", MAGIC, VERSION) + struct.pack("<qq", idx_off, len(primary)) \
        + hashlib.sha1(primary).digest() + b"".join(n.encode("ascii").ljust(32, b"\0") for n in names)
    assert len(footer) == 221
    with open(out_path, "wb") as f:
        f.write(data); f.write(primary); f.write(ph); f.write(fd); f.write(footer)


def derive_name(src):
    base = os.path.basename(src)
    if base.lower().endswith(".pak"):
        base = base[:-4]
    base = re.sub(r"[^A-Za-z0-9_]", "_", base)
    return base if base.startswith(bg.MOD_PREFIXES) else bg.MOD_PREFIX + base


def find_mesh(pk):
    """Key of the file whose full path ends in Project/Character/Jodi/Body/Female.uasset."""
    for key in pk.files:
        if norm_key(pk.mount, key).lower().endswith(MESH_SUFFIX):
            return key
    raise SystemExit("no body mesh (…/Project/Character/Jodi/Body/Female.uasset) in this pak")


def pkg_path(pk, key):
    """Entry key -> package path ("/Game/Project/.../TESTABP") for .uasset entries under Content/, else None."""
    p = norm_key(pk.mount, key)
    if p.lower().startswith(CONTENT.lower()) and p.lower().endswith(".uasset"):
        return "/Game/" + p[len(CONTENT):-len(".uasset")]


def load_pkg(pk, key):
    ux_key = key[:-len(".uasset")] + ".uexp"
    return Package.from_bytes(pk.read(key), pk.read(ux_key) if ux_key in pk.files else b"")


def fname_split(name):
    """(name, number) as UE stores a name: a trailing _<digits> (no leading zero, below 2^31-1) becomes the number + 1.
    A package path written as one string with number 0 is a different FName than the one UE makes from the same text -
    the import then does not find its package (a relocated material instance came up without its parent, 2026-10-20)."""
    base, _, tail = name.rpartition("_")
    if base and tail.isdigit() and (tail == "0" or tail[0] != "0") and int(tail) < 0x7FFFFFFF:
        return base, int(tail) + 1
    return name, 0


def import_name(im):
    """Full package name of an import. UE keeps a trailing number out of the name: "Foo_1" is stored as the name "Foo"
    with number 2. Comparing only the name makes every numbered package look like its unnumbered sibling - and a mod
    that names its materials MI_X_1 / MI_X_2 then loses them."""
    n = getattr(im, "object_number", 0)
    return "%s_%d" % (im.object_name, n - 1) if n else im.object_name


def companions(pk, mesh_key, name):
    """Packages of the source pak that the mesh imports, transitively (a body's own PostProcessAnimBlueprint, materials …).
    They move into the mod folder: /Game/X/Y -> /Game/Mod/<name>/X/Y. Returns {old package path: (entry key, new package path)}.
    Not the game's skeleton and physics asset (GAME_OWN): a mod that ships them carries a copy from its own editor project,
    and a moved skeleton is another USkeleton - the game's animation blueprint no longer runs on the mesh. The mesh keeps the
    game's, as every other converted body does."""
    by_pkg = {}
    for k in pk.files:
        p = pkg_path(pk, k)
        if p and k != mesh_key and p not in GAME_OWN:
            by_pkg[p] = k
    found = {}; todo = [mesh_key]
    while todo:
        for im in load_pkg(pk, todo.pop()).imports:
            n = import_name(im)   # the number belongs to the name, see import_name
            if im.class_name == "Package" and n in by_pkg and n not in found:
                found[n] = (by_pkg[n], "/Game/Mod/" + name + n[len("/Game"):])
                todo.append(by_pkg[n])
    return found


def package_entries(pk, key, rel, relocate):
    """Entries (rel + .uasset/.uexp/.ubulk) for one package. Imports of relocated packages are rewritten (new name appended to the
    name table, so the export data's name indices stay valid); untouched packages are copied byte-identically."""
    out = []
    pkg = load_pkg(pk, key)
    hits = [im for im in pkg.imports if im.class_name == "Package" and import_name(im) in relocate]
    if hits:
        for im in hits:
            im.object_name, im.object_number = fname_split(relocate[import_name(im)][1])   # stored the way UE splits it
        ua, ux = pkg.write()
        if ux != pk.read(key[:-len(".uasset")] + ".uexp"):
            raise SystemExit("rewriting %s changed its export data" % key)
        out.append((rel + ".uasset",) + plain_entry(ua))
    else:
        out.append((rel + ".uasset",) + (raw_entry(pk, key) if isinstance(pk, Pak) else plain_entry(pk.read(key))))
    for ext in (".uexp", ".ubulk"):
        k = key[:-len(".uasset")] + ext
        if k in pk.files:
            out.append((rel + ext,) + (raw_entry(pk, k) if isinstance(pk, Pak) else plain_entry(pk.read(k))))
    return out


def verify(out_pak, name, entries):
    errs = []
    with Pak(out_pak) as pk:   # closed again: the caller may replace the file (Windows refuses that while it is open)
        if pk.mount != MOUNT_PREFIX + name + "/":
            errs.append("mount point: " + pk.mount)
        for rel, region, e in entries:
            key = rel if "/" in rel else "/" + rel     # Pak keys: root files "/X", subdirectory files "A/B/X"
            if key not in pk.files:
                errs.append("missing: " + rel); continue
            en = pk.entry(pk.files[key]); pk.f.seek(en["off"])
            if pk.f.read(len(region)) != region:
                errs.append("data differs: " + rel)
            if (en["usz"], en["sz"], en["comp"]) != (e["usz"], e["sz"], e["comp"]):
                errs.append("entry differs: " + rel)
        if len(pk.files) != len(entries):
            errs.append("file count %d != %d" % (len(pk.files), len(entries)))
    return errs


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def copy_entry(pk, key, comps):
    """An entry of a source pak for an output pak with the compression methods `comps`: byte-identical when the source is a v11
    pak with the same list (an entry names its method by index into its pak's list), else unpacked and stored uncompressed."""
    if isinstance(pk, Pak) and list(pk.comps) == list(comps):
        return raw_entry(pk, key)
    return plain_entry(pk.read(key))


def skin_parts(name, sources, comps):
    """The chip's own skins (bodyskins.assign): the texture entries under Skin/, the tables <name>_Skins (rows Skin_0..4 that the
    chip replaces) and Mod_SkinTable (one extra entry per own diffuse), the keys taken from the first source (the body pak) and
    the log. sources = [(label, pak)], body pak first. None when no source has a skin texture."""
    found, notes = bs.gather(sources)
    if not found:
        return None
    plan = bs.assign(list(found))
    mod_dir = "/Game/Mod/" + name
    own = lambda b: "%s/Skin/%s" % (mod_dir, b)
    entries, objs, taken = [], {}, []
    for b in sorted(found):
        label, pk, exts = found[b]
        if b in plan["unused"]:   # left out, but reported by its own line: not again as "not used by the mesh"
            if pk is sources[0][1]:
                taken.extend(exts.values())
            continue
        for ext, key in sorted(exts.items()):
            entries.append(("Skin/%s%s" % (b, ext),) + copy_entry(pk, key, comps))
            if pk is sources[0][1]:
                taken.append(key)
        objs[b] = bs.texture_object(pk, exts[".uasset"], b) if ".uasset" in exts else b
    skins_rows, mod_rows, log = [], [], []
    for row, d, n, icon in plan["rows"]:
        normal = own(n) if n else bs.VANILLA_SKIN + bs.VANILLA[d.lower()][2]
        objs_dn = (objs[d], objs[n] if n else None)
        skins_rows.append((row, bs.ICON_DIR + icon, icon, own(d), normal) + objs_dn)
        mod_rows.append(("%s_%s" % (name, d), bs.ICON_DIR + icon, icon, own(d), normal) + objs_dn)
        log.append({"file": d, "row": row, "normal": "own" if n else "game", "source": found[d][0]})
    for d, n in plan["extra"]:
        normal = own(n) if n else bs.VANILLA_SKIN + bs.EXTRA_NORMAL
        mod_rows.append(("%s_%s" % (name, d), bs.ICON_DIR + bs.EXTRA_ICON, bs.EXTRA_ICON, own(d), normal, objs[d], objs[n] if n else None))
        log.append({"file": d, "row": None, "normal": "own" if n else "game", "source": found[d][0]})
    tname = name + bs.TABLE_SUFFIX
    sa, sx = make_skin_table(mod_dir, skins_rows, table_name=tname).write()
    ma, mx = make_skin_table(mod_dir, mod_rows).write()
    entries += [(tname + ".uasset",) + plain_entry(sa), (tname + ".uexp",) + plain_entry(sx),
                ("Mod_SkinTable.uasset",) + plain_entry(ma), ("Mod_SkinTable.uexp",) + plain_entry(mx)]
    return {"entries": entries, "tables": [(tname, skins_rows), ("Mod_SkinTable", mod_rows)], "taken": taken,
            "skins": log, "notes": notes, "unused": plan["unused"]}


def check_skin_refs(name, entries, tables):
    """Every icon, diffuse and normal the skin tables name is a file of this pak or one of the game's skin textures / skin icons."""
    have = {rel[:-len(".uasset")] for rel, _, _ in entries if rel.endswith(".uasset")}
    mod = "/Game/Mod/%s/" % name
    game = {bs.VANILLA_SKIN + x for x in list(bs.VANILLA) + list(bs.NORMALS)} | {bs.ICON_DIR + r for r in bs.ROWS}
    errs = []
    for tname, rows in tables:
        for row in rows:
            for p in (row[1], row[3], row[4]):
                if not (p[len(mod):] in have if p.startswith(mod) else p in game):
                    errs.append("%s/%s: %s is neither in the pak nor a skin file of the game" % (tname, row[0], p))
    return errs


def skins_line(log):
    """The output line for the own skins (also shown by the AltUI Mod Converter), None without any."""
    s = log.get("skins") or []
    if not s:
        return None
    return "own skins: " + ", ".join("%s -> %s (%s normal)" % (x["file"], x["row"] or "extra entry", x["normal"]) for x in s)


def face_parts(mesh, name, face=True, face_dir=None, progress=None):
    """Face shape morphs on the mesh (facemorph.build) and, when they are fine, the table Face_Morphs as pak entries.
    Returns (report, entries). The mesh stays as it was unless the report says "ok".
    Version rule: the table's Default row carries Version = FACE_VERSION only when morphs were made; with 0 morphs (no field
    files) it carries 0, so AltUI greys the face sliders and add_face sees "no face" and rebuilds once fields exist."""
    if not face:
        return facemorph.report(status="skipped", reason="--no-face"), []
    before = mesh.write()
    if progress:
        progress("face shape: building morphs (about a minute) ...")
    try:
        rep = facemorph.build(mesh, face_dir)
    except Exception as e:   # a mesh layout the reader does not know in full: the body is still usable without face shape
        mesh.__dict__.update(Package.from_bytes(*before).__dict__)
        return facemorph.report(status="failed", reason="%s: %s" % (type(e).__name__, e)), []
    if rep["status"] != "ok":
        return rep, []
    fa, fx = make_face_morphs_table("/Game/Mod/" + name, rep["version"] if rep["morphs"] > 0 else 0, rep["lid_rows"]).write()
    return rep, [(facemorph.TABLE_NAME + ".uasset",) + plain_entry(fa), (facemorph.TABLE_NAME + ".uexp",) + plain_entry(fx)]


def face_line(rep):
    """The output line for the face shape morphs (also shown by the AltUI Mod Converter)."""
    if rep["status"] == "ok":
        line = "face shape morphs: %d sliders (version %d)" % (rep["sliders"], rep["version"])
        idle = no_effect_sliders(rep)
        line += (", no effect on this head: " + ", ".join(idle)) if idle else ""
        bad = no_effect_sliders(rep, "failed")
        return line + ("; warning: left out, self-check failed on this head: " + ", ".join(bad) if bad else "")
    return "face shape morphs: %s (%s)" % (rep["status"], rep["reason"])


def gaze_angles(mesh):
    """(angles | None, detail | reason): how far the gaze morphs turn this body's eyes (gazemeasure), for Body_Scale and the
    look-at driver. A mesh the measurement cannot read leaves the angles out (0 in the table), the body stays usable."""
    try:
        return gazemeasure.measure_why(mesh)
    except Exception as e:
        return None, "%s: %s" % (type(e).__name__, e)


def gaze_line(log):
    """The output line for the gaze angles (None for a log without them, e.g. --keep-abp)."""
    g = log.get("gaze")
    if not g:
        return None
    return gazemeasure.line(None, g["skipped"]) if "skipped" in g else gazemeasure.line(g, log.get("gaze_note"))


def no_effect_sliders(rep, key="no_effect"):
    """Sliders with a morph left out because it moves nothing on this head (key "failed": because it failed the
    self-check there): "Area_Kind", or "Area_Kind (+)" / "(-)" when only that side is left out."""
    idle = set(rep.get(key) or [])
    out = []
    for n in sorted(idle):
        base = n[len(facemorph.MORPH_PREFIX):].rsplit("_", 1)[0]
        both = all(facemorph.MORPH_PREFIX + base + s in idle for s in ("_Pos", "_Neg"))
        label = base if both else base + (" (+)" if n.endswith("_Pos") else " (-)")
        if label not in out:
            out.append(label)
    return out


def convert(src, name=None, title=None, out_dir=None, force=False, keep_abp=False, skins=(), face=True, face_dir=None, progress=None):
    pk = open_pak(src)
    name = name or derive_name(src)
    if not re.fullmatch(r"(?:%s)[A-Za-z0-9_]+" % "|".join(bg.MOD_PREFIXES), name):
        raise SystemExit("invalid name (allowed: %s[A-Za-z0-9_]+): %s" % ("|".join(bg.MOD_PREFIXES), name))
    title = title or name[len(next(p for p in bg.MOD_PREFIXES if name.startswith(p))):]
    out_dir = out_dir or os.path.dirname(os.path.abspath(src))
    out_pak = os.path.join(out_dir, name + ".pak")
    if os.path.exists(out_pak) and not force:
        raise SystemExit("target already exists (--force to overwrite): " + out_pak)
    mesh_key = find_mesh(pk)
    warnings = []; defaults = None; abp = "kept"; face_entries = []
    face_rep = facemorph.report(status="skipped", reason="--keep-abp")   # the lid bone nodes live in AltUI's ABP_BodyScale
    gaze, gaze_why = None, "--keep-abp"                                   # stored in Body_Scale, which only the AltUI ABP path writes
    relocate = companions(pk, mesh_key, name)          # before attach_abp: the mod's own ABP package is still referenced under its old path
    if keep_abp:
        entries = package_entries(pk, mesh_key, "Female", relocate)
        for old, (key, new) in sorted(relocate.items()):
            entries += package_entries(pk, key, new[len("/Game/Mod/" + name + "/"):], relocate)
        taken_keys = [mesh_key] + [k for k, _ in relocate.values()]
    else:
        abp = "AltUI"
        mesh = load_pkg(pk, mesh_key)
        had_abp, old_pkg = bodypak_abp.attach_abp(mesh)
        defaults = {v: [1.0, 1.0, 1.0] for v, _, _ in bg.GROUPS}
        if had_abp:
            if old_pkg in relocate:
                k = relocate[old_pkg][0]; defaults, warnings = bodypak_abp.read_abp_defaults(pk.read(k), pk.read(k[:-len(".uasset")] + ".uexp"))
            else:
                warnings.append("the mesh's animation blueprint %s is not in this pak - defaults 1.0" % old_pkg)
        other = {k: v for k, v in relocate.items() if k != old_pkg}   # materials etc. still travel along; the replaced ABP does not
        for im in mesh.imports:
            if im.class_name == "Package" and im.object_name in other:
                im.object_name = other[im.object_name][1]
        face_rep, face_entries = face_parts(mesh, name, face, face_dir, progress)
        gaze, gaze_why = gaze_angles(mesh)
        morphed = face_rep["status"] == "ok" and face_rep["morphs"] > 0
        ua, ux = mesh.write()
        ux_key = mesh_key[:-len(".uasset")] + ".uexp"
        if had_abp and not morphed and ux != pk.read(ux_key):
            raise SystemExit("rewriting the ABP import changed the mesh's export data")
        entries = [("Female.uasset",) + plain_entry(ua)]
        if had_abp and not morphed:
            entries.append(("Female.uexp",) + (raw_entry(pk, ux_key) if isinstance(pk, Pak) else plain_entry(ux)))
        else:
            entries.append(("Female.uexp",) + plain_entry(ux))        # tag inserted or morphs added -> export data changed, stored uncompressed
        bk = mesh_key[:-len(".uasset")] + ".ubulk"
        if bk in pk.files:
            entries.append(("Female.ubulk",) + (raw_entry(pk, bk) if isinstance(pk, Pak) else plain_entry(pk.read(bk))))
        for old, (key, new) in sorted(other.items()):
            entries += package_entries(pk, key, new[len("/Game/Mod/" + name + "/"):], other)
        sa, sx = make_body_scale_table("/Game/Mod/" + name, defaults, gaze).write()
        entries.append(("Body_Scale.uasset",) + plain_entry(sa)); entries.append(("Body_Scale.uexp",) + plain_entry(sx))
        entries += face_entries
        taken_keys = [mesh_key] + [k for k, _ in other.values()] + ([relocate[old_pkg][0]] if had_abp and old_pkg in relocate else [])
        relocate = other
    comps = list(pk.comps) if isinstance(pk, Pak) else []
    skin_srcs = [(os.path.basename(src), pk)]
    for s_ in skins:   # --skins: paks that hold skin textures for this body
        spk = open_pak(s_)
        if not bs.skin_files(spk):
            raise SystemExit("no skin textures in %s (expected …/%s…)" % (os.path.basename(s_), bs.SKIN_DIR))
        skin_srcs.append((os.path.basename(s_), spk))
    sk = skin_parts(name, skin_srcs, comps)
    if sk:
        entries += sk["entries"]
    taken = {key[:-len(".uasset")] + ext for key in taken_keys for ext in (".uasset", ".uexp", ".ubulk")} | set(sk["taken"] if sk else [])
    dropped = sorted(k.lstrip("/") for k in pk.files if k not in taken)
    ua, ux = make_mod_table("/Game/Mod/" + name, title, "Body mod, converted from " + os.path.basename(src), ["Skin"] if sk else []).write()
    entries.append(("TKA_Mod_Table.uasset",) + plain_entry(ua)); entries.append(("TKA_Mod_Table.uexp",) + plain_entry(ux))
    os.makedirs(out_dir, exist_ok=True)
    write_pak(out_pak, MOUNT_PREFIX + name + "/", comps, entries, zlib.crc32(name.lower().encode()))
    errs = verify(out_pak, name, entries)
    if sk:
        errs += check_skin_refs(name, entries, sk["tables"])
    # bones of the game's mesh the body lacks (bodies built against an older skeleton: Cam, Prop_R2 - left hand off the gun)
    bones_added = None
    if not errs:
        try:
            import bodybones
            bones_added = bodybones.patch_pak(out_pak, backup=False)   # built-in bone values: no game install needed
        except Exception as e:   # a mesh layout bodybones does not handle: the body is still usable
            warnings.append("missing bones not checked: %s" % e)
    log = {"name": name, "title": title, "source": os.path.abspath(src), "source_sha256": sha256_file(src), "source_pak_version": pk.ver,
           "pak": out_pak, "size": os.path.getsize(out_pak), "files": [rel for rel, _, _ in entries],
           "companions": {old: new for old, (_, new) in relocate.items()}, "dropped": dropped, "abp": abp, "warnings": warnings,
           "skins": sk["skins"] if sk else [], "skin_sources": [l for l, _ in skin_srcs], "skin_notes": sk["notes"] if sk else [],
           "skins_unused": sk["unused"] if sk else [], "verify": errs, "status": "ok" if not errs else "verify-failed", "bones_added": bones_added,
           "face": face_rep, "gaze": gaze or {"skipped": gaze_why}}
    if gaze:
        log["gaze_eyes"] = gaze_why["eyes"]; log["gaze_vertices"] = gaze_why["vertices"]
        if gaze_why.get("note"):
            log["gaze_note"] = gaze_why["note"]
    if defaults is not None:
        log["scale_defaults"] = defaults
    json.dump(log, open(os.path.join(out_dir, name + "_convert.json"), "w"), indent=1, ensure_ascii=False)
    if errs:
        raise SystemExit("verify failed: " + "; ".join(errs))
    return out_pak, log


def read_scale_row(ua, ux):
    """{member: [x, y, z] | float} of the row Default of a Body_Scale table (members by their short name, {} without the row)."""
    import uasset_props
    tbl = next((v for v in uasset_props.dump_bytes(ua, ux).values() if "rows" in v), {"rows": {}})
    return {k.split("_")[0]: [v["x"], v["y"], v["z"]] if isinstance(v, dict) else v for k, v in tbl["rows"].get(bg.ROW_NAME, {}).items()}


def add_gaze(path):
    """The gaze angles for a converted chip whose Body_Scale has none (converted before they were measured; the look-at driver
    then takes the game body's), in place: <pak>.tmp, verify, os.replace. The chip's own bone scales and every other file stay.
    No .bak: that name is the chip before its face morphs (add_face rebuilds from it).
    Returns (angles | None, detail | reason): None with the reason when the chip is left as it is."""
    with open_pak(path) as pk:   # closed before os.replace: Windows refuses to replace a file that is still open
        keys = {k.lstrip("/"): k for k in pk.files}
        t = bg.TABLE_NAME + ".uasset", bg.TABLE_NAME + ".uexp"
        if t[0] not in keys:
            return None, "no %s table in the chip" % bg.TABLE_NAME
        row = read_scale_row(pk.read(keys[t[0]]), pk.read(keys[t[1]]))
        if any(row.get(n) for n in bg.GAZE_MEMBERS):
            return None, "already there"
        gaze, why = gaze_angles(Package.from_bytes(pk.read(keys["Female.uasset"]), pk.read(keys["Female.uexp"])))
        if not gaze:
            return None, why
        mount, comps = pk.mount, list(pk.comps) if isinstance(pk, Pak) else []
        name = mount.rstrip("/").rsplit("/", 1)[-1]
        new = dict(zip(t, make_body_scale_table("/Game/Mod/" + name, {v: row.get(v, [1.0, 1.0, 1.0]) for v, _, _ in bg.GROUPS}, gaze).write()))
        entries = [(rel,) + (plain_entry(new[rel]) if rel in new else copy_entry(pk, keys[rel], comps)) for rel in sorted(keys)]
    tmp = path + ".tmp"
    write_pak(tmp, mount, comps, entries, zlib.crc32(name.lower().encode()))
    errs = verify(tmp, name, entries)
    if errs:
        os.remove(tmp); raise SystemExit("verify failed: " + "; ".join(errs))
    os.replace(tmp, path)
    return gaze, why


def add_face(path, face_dir=None, progress=None):
    """What a newly converted body has and an older converted chip may lack, in place: the face shape morphs (add_face_morphs)
    and the gaze angles (add_gaze), each only when missing. Returns the report of add_face_morphs plus "gaze" ({angles} or
    {"skipped": reason}), "gaze_added" and, when one eye alone gave the angles, "gaze_note"."""
    rep = add_face_morphs(path, face_dir, progress)
    if rep["status"] == "failed":
        return rep
    gaze, why = add_gaze(path)
    rep = dict(rep, gaze=gaze or {"skipped": why}, gaze_added=bool(gaze))
    if gaze and why.get("note"):
        rep["gaze_note"] = why["note"]
    return rep


def add_face_morphs(path, face_dir=None, progress=None):
    """Face shape morphs and the table Face_Morphs for a converted chip (BodyAltUI_X / Body_X), in place: <pak>.tmp, verify,
    os.replace; the chip as it was goes to <pak>.bak once. "skipped" when the chip has Face_Morphs of this version and the
    morphs the field files give now. A chip whose face morphs are older or another set is rebuilt from its .bak (morph
    exports are not removed from a mesh). Returns the facemorph report plus "pak" and "from_backup"."""
    import shutil
    import bodybones
    bak = path + ".bak"

    def load(p):
        pk = open_pak(p)
        keys = {k.lstrip("/"): k for k in pk.files}
        if "Female.uasset" not in keys:
            raise SystemExit("not a converted body chip (no Female.uasset at the top): " + p)
        mesh = Package.from_bytes(pk.read(keys["Female.uasset"]), pk.read(keys["Female.uexp"]))
        tbl = None
        if facemorph.TABLE_NAME + ".uasset" in keys:
            tbl = facemorph.table_version(pk.read(keys[facemorph.TABLE_NAME + ".uasset"]), pk.read(keys[facemorph.TABLE_NAME + ".uexp"]))
        return pk, keys, mesh, tbl

    pk, keys, mesh, version = load(path)
    have = facemorph.face_morph_names(mesh)
    try:
        want = facemorph.expected_names(face_dir)
    except (OSError, ValueError, KeyError) as e:
        pk.close()
        return facemorph.report(status="failed", reason="face shape files not readable: %s" % e, pak=path, from_backup=False)
    from_backup = False
    # table version 0 (chip made without field files) is "no face": up to date only while there are still no fields
    if have == want and (version == facemorph.FACE_VERSION or (version == 0 and not want)):
        pk.close()
        return facemorph.report(status="skipped", reason="face morphs of version %d already there" % version, pak=path, from_backup=False)
    if have:
        pk.close()
        # morphs that move nothing on this head or fail its self-check are left out (build "no_effect", "failed"): a chip of this version whose morphs are an
        # ordered part of `want` may be up to date. With a .bak that is checked below by building again; without one it
        # counts as up to date (a changed field set within one version is not seen then: FACE_VERSION is raised for it)
        part = set(have) < set(want) and have == [n for n in want if n in set(have)]
        if part and version == facemorph.FACE_VERSION and not os.path.exists(bak):
            return facemorph.report(status="skipped", reason="face morphs of version %d already there" % version, pak=path, from_backup=False)
        if not os.path.exists(bak):
            return facemorph.report(status="failed", pak=path, from_backup=False,
                                     reason="the chip has face morphs of another version and no .bak to rebuild from - convert the original body again")
        pk, keys, mesh, _ = load(bak)
        if facemorph.face_morph_names(mesh):
            pk.close()
            return facemorph.report(status="failed", pak=path, from_backup=True, reason="the .bak has face morphs too - convert the original body again")
        bodybones.fill(mesh)   # the .bak may predate the bones patch
        from_backup = True
    name = pk.mount.rstrip("/").rsplit("/", 1)[-1]
    rep, face_entries = face_parts(mesh, name, True, face_dir, progress)
    rep = dict(rep, pak=path, from_backup=from_backup)
    if rep["status"] != "ok":
        pk.close(); return rep
    idle = set(rep["no_effect"]) | set(rep.get("failed") or [])
    if from_backup and version == facemorph.FACE_VERSION and have == [n for n in want if n not in idle]:
        pk.close()   # the chip lacks only morphs that move nothing on this head: it is up to date, not rewritten
        return dict(rep, status="skipped", reason="face morphs of version %d already there" % version)
    ua, ux = mesh.write()
    comps = list(pk.comps) if isinstance(pk, Pak) else []
    table = {e[0] for e in face_entries}
    entries = []
    for rel in sorted(keys):
        if rel in table: continue
        if rel == "Female.uasset": entries.append((rel,) + plain_entry(ua))
        elif rel == "Female.uexp": entries.append((rel,) + plain_entry(ux))
        else: entries.append((rel,) + copy_entry(pk, keys[rel], comps))
    entries += face_entries
    mount = pk.mount
    pk.close()   # before os.replace: Windows refuses to replace a file that is still open
    if not os.path.exists(bak):
        shutil.copy2(path, bak)
    tmp = path + ".tmp"
    write_pak(tmp, mount, comps, entries, zlib.crc32(name.lower().encode()))
    errs = verify(tmp, name, entries)
    if errs:
        os.remove(tmp); raise SystemExit("verify failed: " + "; ".join(errs))
    os.replace(tmp, path)
    return rep


def print_face(rep):
    print(face_line(rep))
    for morph, msgs in rep.get("checks", {}).items():
        for m in msgs:
            print("warning: face self-check, %s: %s" % (morph, m))


def _progress(line):
    print(line, flush=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Body mod pak -> BodyAltUI_<Name>.pak for AltUI")
    ap.add_argument("pak"); ap.add_argument("--name"); ap.add_argument("--title"); ap.add_argument("--out"); ap.add_argument("--force", action="store_true")
    ap.add_argument("--keep-abp", action="store_true", help="keep the mod's own post-process animation blueprint (no Body Shape sliders, works without AltUI)")
    ap.add_argument("--skins", action="append", default=[], metavar="SKIN.pak",
                    help="a pak with skin textures for this body (Project/Character/Jodi/Body/Skin/); may be given more than once, a later one wins a name")
    ap.add_argument("--no-face", action="store_true", help="no face shape morphs (the Face tab's face shape sliders stay greyed out for this body)")
    ap.add_argument("--add-face", action="store_true",
                    help="the pak is a body that is already converted (BodyAltUI_X.pak): add the face shape morphs (keeps a .bak) and the "
                         "gaze angles to it in place, each only when missing")
    a = ap.parse_args(argv)
    if a.add_face:
        rep = add_face(a.pak, progress=_progress)
        print_face(rep)
        gl = gaze_line(rep)
        if gl:
            print(gl)
        if rep["status"] == "ok":
            print("%s updated%s (the chip as it was: %s.bak)" % (a.pak, " from its .bak" if rep["from_backup"] else "", a.pak))
        elif rep.get("gaze_added"):
            print("%s updated (gaze angles only, no .bak)" % a.pak)
        if rep["status"] == "failed":
            raise SystemExit(1)
        return
    out, log = convert(a.pak, a.name, a.title, a.out, a.force, a.keep_abp, a.skins, face=not a.no_face, progress=_progress)
    print("%s (%d bytes, %s) -> copy to <game>/TheKillingAntidote/Mods/" % (out, log["size"], ", ".join(log["files"])))
    if log["abp"] == "AltUI":
        custom = ", ".join("%s=%s" % (k, "/".join("%.2f" % x for x in v)) for k, v in log["scale_defaults"].items() if v != [1.0, 1.0, 1.0])
        print("post-process blueprint: AltUI ABP_BodyScale (Body Shape sliders); defaults: " + (custom or "all 1.0"))
    if log.get("bones_added"):
        print("bones of the game's mesh added (the body was built against an older skeleton): " + ", ".join(log["bones_added"]))
    print_face(log["face"])
    gl = gaze_line(log)
    if gl:
        print(gl)
    for w_ in log["warnings"]:
        print("warning: " + w_)
    for old, new in sorted(log["companions"].items()):
        print("companion asset used by the mesh: %s -> %s" % (old, new))
    line = skins_line(log)
    if line:
        print(line)
    for n in log["skin_notes"]:
        print("note: " + n)
    for u in log["skins_unused"]:
        print("skin texture no own diffuse uses, left out: " + u)
    if log["dropped"]:
        print("not used by the mesh, left out: " + ", ".join(log["dropped"]))


if __name__ == "__main__":
    main()
