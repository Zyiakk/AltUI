#!/usr/bin/env python3
"""survivor_skins.py – AltUI's own /Game/Mod/AltUI/Mod_SkinTable: the three survivor skins of the built-in body chip Survivor
(assets/gen/survivor.py, spec internal design notes).

Written like bodypak / skinpak write theirs (uasset_datatable.make_skin_table), not by BPGen: the rows reference the game's own
textures, which the editor kit does not have - a BPGen table cooked with empty fields (no icon, every skin the same; play test
2026-12-18). Only references to the game's files, nothing of them is copied.

  python3 scripts/survivor_skins.py <outdir>   -> <outdir>/Mod/AltUI/Mod_SkinTable.uasset + .uexp (layout of the cooked folder)"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "..", "assets", "gen"))
from uasset_datatable import make_skin_table  # noqa: E402
from bodyskins import ICON_DIR, EXTRA_ICON  # noqa: E402
import survivor as sv  # noqa: E402

PACKAGE_DIR = "/Game/Mod/AltUI"


def rows():
    """(row, icon package, icon object, diffuse package, normal package) per survivor skin."""
    normal_pkg = sv.NORMAL.split(".")[0]
    return [(sv.CHIP + "_" + caption, ICON_DIR + EXTRA_ICON, EXTRA_ICON, sv.SKIN_DIR + tex, normal_pkg) for caption, tex in sv.SKINS]


def build():
    """(uasset bytes, uexp bytes) of the table."""
    return make_skin_table(PACKAGE_DIR, rows()).write()


def main(outdir):
    ua, ux = build(); d = os.path.join(outdir, "Mod", "AltUI"); os.makedirs(d, exist_ok=True)
    for ext, data in ((".uasset", ua), (".uexp", ux)):
        with open(os.path.join(d, "Mod_SkinTable" + ext), "wb") as f:
            f.write(data)
    print("survivor skins:", ", ".join(r[0] for r in rows()))


if __name__ == "__main__":
    main(sys.argv[1])
