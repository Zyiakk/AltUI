# Windows: copy to config.sh and adjust (config.sh is not in git). Build with buildwin.cmd: it runs the same build.sh as on
# Linux, in Git Bash (Git for Windows). Needs: UE 4.27 from the Epic launcher, the Ani_And_Hair kit (best an own copy, builds
# write into it) with Plugins/TKA_BPGen (compiled by buildwin.cmd --plugin, needs Visual Studio's C++ tools), Python 3.
# All paths as C:/... with forward slashes.
export WINBUILD=1 COOK_PLATFORM=WindowsNoEditor PYTHONUTF8=1
export MSYS2_ARG_CONV_EXCL="*"                                                # Git Bash must not turn /Game/... into a Windows path
export W="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -W)"                   # this checkout
export PATH="$(cygpath -u "$W")/scripts/win:$PATH"                            # python3 for the scripts
export KIT="$(cygpath -m "$USERPROFILE")/Documents/Unreal Projects/AltUI_BuildKit"
export UPROJECT="$KIT/TheKillingAntidote.uproject"
export ENGINE="C:/Program Files/Epic Games/UE_4.27"
export UE_CMD="$ENGINE/Engine/Binaries/Win64/UE4Editor-Cmd.exe"
export UNREALPAK="$ENGINE/Engine/Binaries/Win64/UnrealPak.exe"
export GAME="C:/Program Files (x86)/Steam/steamapps/common/TheKillingAntidote/TheKillingAntidote"   # read for checks; buildwin.cmd never writes here
export COOKED="$KIT/Saved/Cooked/$COOK_PLATFORM/TheKillingAntidote/Content"
export BUILD="$W/build"
export EXTRACTED="$BUILD/extracted"
# optional checks, as in config.example.sh (unset = skipped): GAME_API_DIR, GAME_PAK_FILELIST
