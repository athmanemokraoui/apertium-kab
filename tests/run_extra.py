#!/usr/bin/env python3
"""Extra regression checks for analysis-only, gold, and forbidden forms."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent

def read_pairs(name):
    rows = []
    path = ROOT / "tests" / name
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line or line.startswith("#"):
            continue
        cols = line.split("\t")
        if len(cols) != 2:
            raise SystemExit(f"{path.name}:{line_no}: expected surface<TAB>analysis")
        rows.append((cols[0], cols[1]))
    return rows

def lookup(binary, items):
    proc = subprocess.run(
        ["hfst-lookup", "-q", str(ROOT / binary)],
        input="\n".join(sorted(set(items))) + "\n",
        capture_output=True, text=True, check=True,
    )
    found = {}
    for line in proc.stdout.splitlines():
        cols = line.split("\t")
        if len(cols) < 2:
            continue
        surface, result = cols[0], cols[1]
        if result and not result.startswith(("+?", "*")):
            found.setdefault(surface, set()).add(result)
    return found

gold = read_pairs("gold.tsv")
analysis_only = read_pairs("analyze_only.tsv")
forbidden = read_pairs("forbidden.tsv")

analyzed = lookup("kab.automorf.hfst", [s for s, _ in gold + analysis_only])
generated = lookup("kab.autogen.hfst", [a for _, a in analysis_only + forbidden])

gold_fail = [(s, a) for s, a in gold if a not in analyzed.get(s, set())]
analysis_fail = [(s, a) for s, a in analysis_only if a not in analyzed.get(s, set())]
generation_fail = [(s, a) for s, a in analysis_only + forbidden if s in generated.get(a, set())]

print(
    f"gold: {len(gold)}, failures: {len(gold_fail)}; "
    f"analysis-only: {len(analysis_only)}, analysis failures: {len(analysis_fail)}, "
    f"unexpected generations: {len(generation_fail)}; forbidden: {len(forbidden)}"
)
for item in (gold_fail + analysis_fail + generation_fail)[:30]:
    print("FAIL", *item)
sys.exit(1 if gold_fail or analysis_fail or generation_fail else 0)
