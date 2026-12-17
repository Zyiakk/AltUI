#!/bin/bash
# Full chain: gen (assets/gen/*.py -> assets/*.json) -> bpgen -> cook -> pak -> verify -> deploy.  Options: --no-bpgen --no-cook --no-deploy --hook (force the hook deploy, see deploy.sh) --full (bpgen from scratch instead of only the changed assets)
set -e; cd "$(dirname "$0")"; source ./config.sh; mkdir -p "$BUILD"
[[ " $* " == *" --full "* ]] && export FULL=1
[[ " $* " == *" --no-bpgen "* ]] || scripts/quickmenu/material.sh   # sector material (Wine only after material.py changed)
[[ " $* " == *" --no-bpgen "* ]] || scripts/quickmenu/ringmesh.sh   # the rotation rings' mesh (Wine only after ringmesh.py changed)
[[ " $* " == *" --no-bpgen "* ]] || { for g in assets/gen/gen_*.py; do python3 "$g"; done; [ -z "$WINBUILD" ] || sed -i 's/\r$//' assets/*.json; scripts/bpgen.sh; }
[[ " $* " == *" --no-cook "* ]]  || scripts/cook.sh
scripts/pak.sh
python3 scripts/verify_stubs.py
python3 scripts/verify_supers.py   # overrides / call_parent: the game class must define the function itself
python3 scripts/verify_styles.py
python3 scripts/verify_anims.py
python3 scripts/verify_pak.py "$BUILD/AltUI.pak" "$BUILD/AltUI_Hook_P.pak"
[[ " $* " == *" --no-deploy "* ]] || scripts/deploy.sh "$@"
echo "BUILD OK"
