
#!/usr/bin/env python3
# Check that each form is analysed as expected and that each analysis generates it.

import subprocess
import sys


def lookup(binary, items):
    """Look up forms or analyses using an HFST transducer."""
    out = subprocess.run(
        ["hfst-lookup", "-q", binary],
        input="\n".join(items) + "\n",
        capture_output=True,
        text=True,
        check=True
    ).stdout

    found = {}

    for line in out.splitlines():
        parts = line.split("\t")

        if len(parts) > 1:
            found.setdefault(parts[0], set()).add(parts[1])

    return found


def print_failures(title, failures, limit=30):
    """Print a limited number of failures."""
    print(f"\n{title}: {len(failures)}")

    if not failures:
        print("  None")
        return

    for form, analysis in failures[:limit]:
        print(f"  {form}\t{analysis}")

    if len(failures) > limit:
        print(f"  ... and {len(failures) - limit} more")


# Read test pairs.
try:
    with open("tests/pairs.tsv", encoding="utf-8") as file:
        pairs = [
            line.rstrip("\n").split("\t")
            for line in file
            if line.strip()
        ]

except OSError as error:
    print(f"ERROR: Cannot read tests/pairs.tsv: {error}")
    sys.exit(1)


# Validate test data.
invalid_pairs = [
    (index, pair)
    for index, pair in enumerate(pairs, start=1)
    if len(pair) != 2
]

if invalid_pairs:
    print("ERROR: Invalid entries in tests/pairs.tsv:")

    for index, pair in invalid_pairs[:30]:
        print(f"  Line {index}: {pair}")

    sys.exit(1)


# Run morphological analysis.
try:
    analyses = lookup(
        "kab.automorf.hfst",
        sorted({form for form, _ in pairs})
    )

except subprocess.CalledProcessError as error:
    print("ERROR: Analysis transducer failed.")
    print(error.stderr or error)
    sys.exit(1)


# Run morphological generation.
try:
    forms = lookup(
        "kab.autogen.hfst",
        sorted({analysis for _, analysis in pairs})
    )

except subprocess.CalledProcessError as error:
    print("ERROR: Generation transducer failed.")
    print(error.stderr or error)
    sys.exit(1)


# Find analysis failures.
bad_analysis = [
    (form, analysis)
    for form, analysis in pairs
    if analysis not in analyses.get(form, set())
]


# Find generation failures.
bad_generation = [
    (form, analysis)
    for form, analysis in pairs
    if form not in forms.get(analysis, set())
]


# Print summary.
print("=" * 60)
print("KABYLE MORPHOLOGY REGRESSION TESTS")
print("=" * 60)

print(f"Total test pairs:       {len(pairs)}")
print(f"Analysis failures:      {len(bad_analysis)}")
print(f"Generation failures:    {len(bad_generation)}")

passed_analysis = len(pairs) - len(bad_analysis)
passed_generation = len(pairs) - len(bad_generation)

print(f"Analysis passed:        {passed_analysis}")
print(f"Generation passed:      {passed_generation}")


# Print failures separately.
print_failures(
    "ANALYSIS FAILURES (surface form -> lexical analysis)",
    bad_analysis,
    limit=30
)

print_failures(
    "GENERATION FAILURES (lexical analysis -> surface form)",
    bad_generation,
    limit=30
)


# Final result.
print("\n" + "=" * 60)

if bad_analysis or bad_generation:
    print("RESULT: FAILED")
    sys.exit(1)

print("RESULT: PASSED")
sys.exit(0)
