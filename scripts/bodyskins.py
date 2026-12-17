#!/usr/bin/env python3
"""Skin textures of Jodi's body (Project/Character/Jodi/Body/Skin/) in a mod pak, and where they go.

The game has five skins: rows Skin_0..Skin_4 of its SkinTable, each a diffuse, a normal and an icon (VANILLA, read from the
game's SkinTable 2026-09-26). The normals are shared - skin_2_n serves grace, adeline and hye. skin_files() finds them in a pak
(skinpak and bodypak), assign() is the rule for a body chip's own skins (bodypak --skins):
  * a diffuse named like a game skin replaces that row on the chip; its normal is the mod's when the mod brings the normal that
    row uses, else the game's;
  * a diffuse with another name is an extra entry only (normal: the mod's "<name>_n" if there, else the game's skin_2_n);
  * a normal no own diffuse uses is reported and left out.
Names are compared without regard to case (the game's files are lower case; mods write Skin_Tan as well). Standard library only."""
import os
from pakio import norm_key

SKIN_DIR = "Project/Character/Jodi/Body/Skin/"
ICON_DIR = "/Game/Project/Character/Makeup/Icon/"
VANILLA_SKIN = "/Game/Project/Character/Jodi/Body/Skin/"
# diffuse -> (row, icon, normal). There is no <diffuse>_n convention.
VANILLA = {"skin_gudrun": ("Skin_0", "Skin_0", "skin_gudrun_n"),
           "skin_grace":  ("Skin_1", "Skin_1", "skin_2_n"),
           "skin_sky":    ("Skin_2", "Skin_2", "skin_sky_n"),
           "skin_adeline": ("Skin_3", "Skin_3", "skin_2_n"),
           "skin_hye":    ("Skin_4", "Skin_4", "skin_2_n")}
NORMALS = {}
for _d, (_r, _i, _n) in VANILLA.items():
    NORMALS.setdefault(_n, []).append(_d)
ROWS = sorted(r for r, _, _ in VANILLA.values())
EXTS = (".uasset", ".uexp", ".ubulk")
EXTRA_ICON, EXTRA_NORMAL = "Skin_0", "skin_2_n"   # an extra entry (unknown name): icon and normal of the game
TABLE_SUFFIX = "_Skins"                          # a chip's replacement table: /Game/Mod/<chip>/<chip>_Skins


def skin_files(pk):
    """base name -> {ext: pak key} for everything the pak has under the game's skin folder.

    A pak's keys are relative to its mount point, and where that mount sits differs from mod to mod - one mounts the skin
    folder itself and carries "/skin_adeline.uasset", another mounts Body/ and carries "Skin/skin_adeline.uasset". So the full
    path is rebuilt from mount + key before anything is matched."""
    out = {}
    for key in pk.files:
        k = norm_key(pk.mount, key); i = k.lower().find(SKIN_DIR.lower())
        if i < 0:
            continue
        base, ext = os.path.splitext(k[i + len(SKIN_DIR):])
        if "/" in base or ext.lower() not in EXTS:
            continue
        out.setdefault(base, {})[ext.lower()] = key
    return out


def gather(sources):
    """sources = [(label, pak)], the body pak first, then each --skins pak in the order given. -> (found, notes):
    found = {base: (label, pak, {ext: key})}; a later source wins a name (any case), with a note."""
    found, by_low, notes = {}, {}, []
    for label, pk in sources:
        for base, exts in sorted(skin_files(pk).items()):
            old = by_low.get(base.lower())
            if old is not None:
                notes.append("%s from %s replaces the one from %s" % (base, label, found[old][0])); del found[old]
            by_low[base.lower()] = base; found[base] = (label, pk, exts)
    return found, notes


def assign(bases):
    """Where each skin texture goes (module docstring). -> {"rows": [(row, diffuse, own normal or None, icon)] in row order,
    "extra": [(diffuse, own normal or None)], "unused": [base]}."""
    low = {b.lower(): b for b in bases}
    rows, extra, used = [], [], set()
    for d in sorted((x for x in low if x in VANILLA), key=lambda x: VANILLA[x][0]):
        row, icon, n = VANILLA[d]
        own = low.get(n)
        rows.append((row, low[d], own, icon)); used.update(x for x in (low[d], own) if x)
    for b in sorted(bases):
        bl = b.lower()
        if bl in VANILLA or bl in NORMALS or bl.endswith("_n"):
            continue
        n = low.get(bl + "_n")
        extra.append((b, n)); used.update(x for x in (b, n) if x)
    return {"rows": rows, "extra": extra, "unused": sorted(b for b in bases if b not in used)}


def texture_object(pk, key, base):
    """Name of the texture object in the package at `key` (the import a table needs); the file name when the header is unreadable."""
    try:
        from uasset_props import read_summary_bytes
        return read_summary_bytes(pk.read(key))[3][0][0]
    except Exception:
        return base
