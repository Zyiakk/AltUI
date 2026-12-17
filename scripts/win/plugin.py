"""buildwin.cmd --plugin: compiles bpgen/ (TKA_BPGen) with the engine from the Epic launcher and puts it into the kit, then runs its self-test.
Paths from config.sh (environment): W, BUILD, ENGINE, KIT, UPROJECT, UE_CMD. An older plugin in the kit is replaced only after the new one compiled."""
import os, re, shutil, subprocess, sys
W, BUILD, ENGINE, KIT = (os.environ[k] for k in ("W", "BUILD", "ENGINE", "KIT"))
src, pkg = os.path.join(BUILD, "bpgen_src"), os.path.join(BUILD, "bpgen_package")
LIMIT = 20 * 60   # seconds; about 2 minutes expected


def run(cmd, log, limit):
    # cmd.exe does not find AutomationTool.exe in the current folder when this variable is set (some shells set it)
    env = {k: v for k, v in os.environ.items() if k.upper() not in ("NODEFAULTCURRENTDIRECTORYINEXEPATH", "MSYS2_ARG_CONV_EXCL")}
    with open(log, "w", encoding="utf-8") as f:
        p = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT, env=env, stdin=subprocess.DEVNULL)
        try:
            p.wait(limit)
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True); sys.exit("PLUGIN: stopped after %d s, see %s" % (limit, log))
    with open(log, encoding="utf-8", errors="replace") as f:
        return f.read()


for d in (src, pkg):
    shutil.rmtree(d, ignore_errors=True)
shutil.copytree(os.path.join(W, "bpgen"), src, ignore=shutil.ignore_patterns("Binaries", "Intermediate"))
# BuildPlugin compiles as an engine plugin: there every BlueprintCallable / BlueprintReadWrite member needs a Category
for root, _, files in os.walk(src):
    for n in files:
        if n.endswith(".h"):
            p = os.path.join(root, n)
            with open(p, encoding="utf-8", newline="") as f: s = f.read()
            t = re.sub(r"(UPROPERTY|UFUNCTION)\((?![^)]*Category)([^)]*Blueprint(?:Callable|Pure|ReadWrite|ReadOnly|Assignable)[^)]*)\)", r'\1(\2, Category="TKA")', s)
            if t != s:
                with open(p, "w", encoding="utf-8", newline="") as f: f.write(t)
log = os.path.join(BUILD, "bpgen_compile.log")
print("PLUGIN: compiling (about 2 minutes), log", log, flush=True)
text = run([os.path.join(ENGINE, "Engine", "Build", "BatchFiles", "RunUAT.bat"), "BuildPlugin", "-Plugin=" + os.path.join(src, "TKA_BPGen.uplugin"),
            "-Package=" + pkg, "-TargetPlatforms=Win64"], log, LIMIT)
# the editor DLLs come first; the game target after them needs other Visual Studio parts and may fail, it is not used
new = os.path.join(pkg, "HostProject", "Plugins", "TKA_BPGen")
if not os.path.isfile(os.path.join(new, "Binaries", "Win64", "UE4Editor-TKA_BPGen.dll")):
    print("\n".join([l for l in text.splitlines() if re.search(r"error|erreur|fehler", l, re.I)][:15])); sys.exit("PLUGIN: not compiled")
dst = os.path.join(KIT, "Plugins", "TKA_BPGen")
shutil.rmtree(dst, ignore_errors=True)
shutil.copytree(new, dst, ignore=shutil.ignore_patterns("Intermediate", "*.pdb"))
print("PLUGIN: in the kit, self-test ...", flush=True)
text = run([os.environ["UE_CMD"], os.environ["UPROJECT"], "-run=TKA_BPGen.BPGen", "-selftest", "-fastexit", "-unattended", "-nullrhi", "-nosplash", "-stdout"],
           os.path.join(BUILD, "bpgen_selftest.log"), LIMIT)
lines = [l for l in text.splitlines() if "BPGEN" in l]
print("\n".join(l[:200] for l in lines[-6:]))
if not lines or any(re.search(r"fail|error", l, re.I) and not re.search(r"errors=0", l) for l in lines):
    sys.exit("PLUGIN: self-test failed, see build/bpgen_selftest.log")
for d in (src, pkg):
    shutil.rmtree(d, ignore_errors=True)
print("PLUGIN OK")
