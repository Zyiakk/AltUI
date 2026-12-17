#!/bin/bash
# Note: the engine build has no Windows target platform; a LinuxNoEditor cook is byte-identical for BP/DataTable assets (confirmed by smoke test).
# pipefail: ue.sh refuses to start while the game runs (exit 1, message on stderr); without it the grep/tee pipe swallowed that and the
# old cooked files passed the checks below - build 2026-12-13 19:47 shipped a stale BP_AltUIFlight as "COOK OK".
set -e -o pipefail; source "$(dirname "$0")/../config.sh"; mkdir -p "$BUILD"
if pgrep -x TheKillingAntid >/dev/null; then echo "COOK: game is running - close it first" >&2; exit 1; fi
if [ -n "$WINBUILD" ] && tasklist 2>/dev/null | grep -qi "TheKillingAntid"; then echo "COOK: game is running - close it first" >&2; exit 1; fi
"$(dirname "$0")/ue.sh" "$UPROJECT" -run=cook -targetplatform="${COOK_PLATFORM:-LinuxNoEditor}" -iterate -unattended -nullrhi -nosplash -stdout \
  -cookdir="$KIT/Content/Mod/AltUI" -map=/Game/Project/Classes/TKA_PlayerCameraManager 2>&1 | { grep -E "LogCook|Error|Success|Failure|AltUI|TKA_PlayerCameraManager" || true; } | { grep -vE "LogCook: Display: (Cooking|Updating|Warning)|LogDerivedDataCache" || true; } | tail -40 | tee "$BUILD/cook.log"
if [ ! -f "$COOKED/Project/Classes/TKA_PlayerCameraManager.uasset" ]; then echo "COOK: hook missing - fallback -cookdir Project/Classes";
  "$(dirname "$0")/ue.sh" "$UPROJECT" -run=cook -targetplatform="${COOK_PLATFORM:-LinuxNoEditor}" -iterate -unattended -nullrhi -nosplash -stdout -cookdir="$KIT/Content/Project/Classes" 2>&1 | { grep -E "LogCook|Error" || true; } | tail -20; fi
test -f "$COOKED/Project/Classes/TKA_PlayerCameraManager.uasset"
test -f "$COOKED/Mod/AltUI/BP_AltUIManager.uasset"
# every source package must have a cooked copy at least as new (an iterative cook that silently skipped one ships the old one)
STALE=$(cd "$KIT/Content/Mod/AltUI" && for f in *.uasset; do c="$COOKED/Mod/AltUI/$f"; [ -f "$c" ] && [ "$f" -nt "$c" ] && echo "$f"; done || true)
if [ -n "$STALE" ]; then echo "COOK: cooked copy older than the source:" >&2; echo "$STALE" | head -10 >&2; exit 1; fi
echo "COOK OK"
