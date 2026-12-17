#!/bin/bash
# Started by buildwin.cmd. Windows test builds: build.sh with --no-deploy always on (installing a test pak is a step of its own).
set -e; cd "$(dirname "$0")/../.."
[ -f config.sh ] || { echo "BUILDWIN: no config.sh - copy config.windows.example.sh to config.sh and adjust the paths" >&2; exit 1; }
source ./config.sh; mkdir -p "$BUILD"
[ -n "$WINBUILD" ] || { echo "BUILDWIN: config.sh is not the Windows one (WINBUILD is not set)" >&2; exit 1; }
for a in "$@"; do case "$a" in
  --plugin|--no-bpgen|--no-cook|--no-deploy|--full) ;;
  *) echo "BUILDWIN: unknown option $a (--plugin, --no-bpgen, --no-cook, --full)" >&2; exit 1;; esac; done
for f in "$UE_CMD" "$UNREALPAK" "$UPROJECT"; do [ -f "$f" ] || { echo "BUILDWIN: not found: $f (config.sh)" >&2; exit 1; }; done
if tasklist | grep -qi "TheKillingAntid"; then echo "BUILDWIN: game is running - close it first" >&2; exit 1; fi
PLUG="$KIT/Plugins/TKA_BPGen"
if [[ " $* " == *" --plugin "* ]]; then exec python3 scripts/win/plugin.py; fi
[ -f "$PLUG/Binaries/Win64/UE4Editor-TKA_BPGen.dll" ] || { echo "BUILDWIN: the kit has no compiled BPGen plugin - run buildwin.cmd --plugin first" >&2; exit 1; }
echo "BUILDWIN: about 10 minutes and 16 GB of memory for everything (close big programs)"
./build.sh "$@" --no-deploy
echo "BUILDWIN: done, nothing installed - test paks: $BUILD/AltUI.pak, $BUILD/AltUI_Hook_P.pak"
