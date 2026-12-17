@echo off
rem Builds AltUI on Windows: the same build.sh as on Linux, in Git Bash. Never copies into the game. Setup: config.windows.example.sh
rem   buildwin.cmd [build.sh options]    result: build\AltUI.pak + build\AltUI_Hook_P.pak
rem   buildwin.cmd --plugin              compiles the BPGen plugin into the kit (once, and after changes in bpgen\)
setlocal
set "GITBASH=%ProgramFiles%\Git\bin\bash.exe"
if not exist "%GITBASH%" set "GITBASH=%LocalAppData%\Programs\Git\bin\bash.exe"
if not exist "%GITBASH%" (echo Git for Windows not found: https://git-scm.com/download/win & exit /b 1)
cd /d "%~dp0"
"%GITBASH%" scripts/win/buildwin.sh %*
exit /b %errorlevel%
