#!/usr/bin/env python3
# Gathers every calculator file into one folder, copy-to-calculator, because the calculator needs them all side by side.
# Run it after changing a game, then copy what's in that folder to the calculator. Don't edit the copies: they get replaced.
import os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, "copy-to-calculator")
files = {}
for d, _, names in os.walk(os.path.join(ROOT, "calculator")):
    for n in names:
        if not n.endswith(".py") or n == "module.py": continue  # (module.py: every calculator has its own, so leave that alone)
        if n in files: raise SystemExit("Two files are called %s: rename one" % n)
        files[n] = os.path.join(d, n)
os.makedirs(OUT, exist_ok=True)
for n in files: shutil.copy2(files[n], os.path.join(OUT, n))
print("%d files are in %s" % (len(files), OUT))
extra = sorted(n for n in os.listdir(OUT) if n not in files)
if extra: print("Also there, but not in the calculator folder: " + " ".join(extra))
