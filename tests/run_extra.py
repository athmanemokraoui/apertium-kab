
#!/usr/bin/env python3
"""Extra regression checks for analysis-only, gold, and forbidden forms."""

from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent


def read_pairs(name):
    rows = []
    path = ROOT / "tests" / name

    for line_no, line in enumerate(
        path.read_text(encoding="utf-8").splitlines(), 1
    ):
        if not line or line.startswith("#"):
            continue

        cols = line.split("\t")

        if len(cols) != 2:
            raise SystemExit(
                f"{path.name}:{line_no}: expected surface<TAB>analysis"
            )

        rows.append((cols[0], cols[1]))

    return rows


def lookup(binary, items):
    items = sorted(set(items))

    if not items:
        return {}

    proc = subprocess.run(
        ["hfst-lookup", "-q", str(ROOT / binary)],
        input="\n".join(items) + "\n",
        capture_output=True,
        text=True,
        check=True,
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


# Read regression datasets.
gold = read_pairs("gold.tsv")
analysis_only = read_pairs("analyze_only.tsv")
forbidden = read_pairs("forbidden.tsv")


# Run morphological analysis.
analyzed = lookup(
    "kab.automorf.hfst",
    [s for s, _ in gold + analysis_only + forbidden],
)


# Run morphological generation.
generated = lookup(
    "kab.autogen.hfst",
    [a for _, a in analysis_only + forbidden],
)


# Gold forms must be recognized by the analyzer.
gold_fail = [
    (s, a)
    for s, a in gold
    if a not in analyzed.get(s, set())
]


# Analysis-only forms must be recognized by the analyzer.
analysis_fail = [
    (s, a)
    for s, a in analysis_only
    if a not in analyzed.get(s, set())
]


# Analysis-only forms must not be generated.
analysis_generation_fail = [
    (s, a)
    for s, a in analysis_only
    if s in generated.get(a, set())
]


# Forbidden forms must not be generated.
forbidden_generation_fail = [
    (s, a)
    for s, a in forbidden
    if s in generated.get(a, set())
]


# Forbidden forms must not be accepted by the analyzer.
forbidden_analysis_fail = [
    (s, a)
    for s, a in forbidden
    if a in analyzed.get(s, set())
]


# Report results.
print(
    f"gold: {len(gold)}, failures: {len(gold_fail)}; "
    f"analysis-only: {len(analysis_only)}, "
    f"analysis failures: {len(analysis_fail)}, "
    f"unexpected generations: {len(analysis_generation_fail)}; "
    f"forbidden: {len(forbidden)}, "
    f"forbidden generations: {len(forbidden_generation_fail)}, "
    f"forbidden analyses: {len(forbidden_analysis_fail)}"
)


# Display failures.
all_failures = (
    gold_fail
    + analysis_fail
    + analysis_generation_fail
    + forbidden_generation_fail
    + forbidden_analysis_fail
)

for surface, analysis in all_failures[:30]:
    print("FAIL", surface, analysis)


# Exit with an error if any regression check fails.
sys.exit(1 if all_failures else 0)
