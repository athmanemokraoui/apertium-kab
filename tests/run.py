#!/usr/bin/env python3
# Check that each form is analysed as expected and that each analysis generates it.
import subprocess
import sys

def lookup(binary, items):
    out = subprocess.run(["hfst-lookup", "-q", binary], input="\n".join(items) + "\n",
                         capture_output=True, text=True, check=True).stdout
    found = {}
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) > 1:
            found.setdefault(parts[0], set()).add(parts[1])
    return found

pairs = [line.rstrip("\n").split("\t") for line in open("tests/pairs.tsv", encoding="utf-8")]
analyses = lookup("kab.automorf.hfst", sorted({f for f, _ in pairs}))
forms = lookup("kab.autogen.hfst", sorted({a for _, a in pairs}))
bad_analysis = [(f, a) for f, a in pairs if a not in analyses.get(f, set())]
bad_generation = [(f, a) for f, a in pairs if f not in forms.get(a, set())]
print(f"pairs: {len(pairs)}, analysis failures: {len(bad_analysis)}, generation failures: {len(bad_generation)}")
for item in (bad_analysis + bad_generation)[:15]:
    print("  FAIL", *item)
sys.exit(1 if bad_analysis or bad_generation else 0)
