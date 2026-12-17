"""Release 3.3.0 (2026-12-17): bodypak.py gained imports (bodyskins, facemorph, gazemeasure) and weaponpak / idlepak / walkpak, which
carry bodypak.py along, crashed at start - their *_dist.sh did not copy the new modules. Every own module a converter's files import
(at any depth, also inside functions) must be in the files its dist script copies."""
import ast, os, re, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SCRIPTS = os.path.join(ROOT, "scripts")
DISTS = ["bodypak", "weaponpak", "idlepak", "walkpak", "altui_names"]
OPTIONAL = {"oodle_native"}   # pak11_extract tries it (dev repo: native ooz) and falls back to the pure-Python decoder


def copied(dist):
    """The scripts/<x>.py a dist script copies into its app folder."""
    txt = open(os.path.join(SCRIPTS, dist + "_dist.sh")).read()
    return {m for m in re.findall(r"scripts/([A-Za-z0-9_]+)\.py", txt)}


def imports(mod):
    tree = ast.parse(open(os.path.join(SCRIPTS, mod + ".py")).read())
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import): out |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module and not n.level: out.add(n.module.split(".")[0])
    return out


class DistImports(unittest.TestCase):
    def test_every_own_import_is_copied(self):
        own = {f[:-3] for f in os.listdir(SCRIPTS) if f.endswith(".py")}
        for d in DISTS:
            have = copied(d)
            for m in sorted(have):
                if not os.path.exists(os.path.join(SCRIPTS, m + ".py")): continue
                missing = (imports(m) & own) - have - OPTIONAL
                self.assertFalse(missing, "%s_dist.sh: %s.py imports %s, not copied" % (d, m, sorted(missing)))


if __name__ == "__main__":
    unittest.main()
