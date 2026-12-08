#!/bin/bash
# AltUI's own ring mesh (rotation rings, assets/gen/rings.py): created in the kit by editor Python (ringmesh.py) and cooked
# for Windows under Wine, like the materials (material.sh). The cooked files live in the repo
# (assets/cooked_win/Mod/AltUI/Mesh, stamp = sha256 of ringmesh.py) and replace the Linux-cooked copy in AltUI.pak (pak.sh),
# so a build needs Wine only after ringmesh.py changed. A kit without the asset (fresh checkout) gets it without Wine.
set -eo pipefail; source "$(dirname "$0")/../../config.sh"
S="$W/scripts/quickmenu/ringmesh.py"; D="$W/assets/cooked_win/Mod/AltUI/Mesh"; mkdir -p "$D"
HASH=$(sha256sum "$S" | cut -d' ' -f1)
if [ "$(cat "$D/stamp.sha256" 2>/dev/null)" = "$HASH" ] && [ -f "$D/SM_Ring.uasset" ] && [ -f "$D/SM_Ring.uexp" ]; then
  [ -f "$KIT/Content/Mod/AltUI/Mesh/SM_Ring.uasset" ] || "$W/scripts/edtest.sh" "$S"
  echo "RING MESH up to date"; exit 0; fi
"$W/scripts/edtest.sh" "$S"
rm -rf "$COOKED_WIN/Mod/AltUI/Mesh"
"$W/scripts/wincook.sh" -cookdir=Mod/AltUI/Mesh
cp -v "$COOKED_WIN/Mod/AltUI/Mesh/SM_Ring.uasset" "$COOKED_WIN/Mod/AltUI/Mesh/SM_Ring.uexp" "$D/"
[ ! -f "$COOKED_WIN/Mod/AltUI/Mesh/SM_Ring.ubulk" ] || { echo "RING MESH: unexpected .ubulk (pak.sh takes only .uasset / .uexp from cooked_win)"; exit 1; }
echo "$HASH" > "$D/stamp.sha256"; echo "RING MESH cooked"
