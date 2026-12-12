
#!/usr/bin/env python3
# Check that each form is analysed as expected and that each analysis generates it.

import subprocess
import sys


def lookup(binary, items):
    """Look up forms or analyses using an HFST transducer."""

    if not items:
        return {}

    result = subprocess.run(
        ["hfst-lookup", "-q", binary],
        input="\n".join(items) + "\n",
        capture_output=True,
        text=True,
        check=True
    )

    found = {}

    for line in result.stdout.splitlines():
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


def main():

    # ---------------------------------------------------------
    # 1. Read test pairs
    # ---------------------------------------------------------

    try:
        with open("tests/pairs.tsv", encoding="utf-8") as file:
            pairs = []

            for line_number, line in enumerate(file, start=1):

                line = line.rstrip("\r\n")

                if not line.strip():
                    continue

                parts = line.split("\t")

                if len(parts) != 2:
                    print(
                        f"ERROR: Invalid entry in tests/pairs.tsv "
                        f"at line {line_number}: {line!r}"
                    )
                    return 1

                pairs.append((parts[0], parts[1]))

    except OSError as error:
        print(f"ERROR: Cannot read tests/pairs.tsv: {error}")
        return 1

    if not pairs:
        print("ERROR: No test pairs found.")
        return 1

    # ---------------------------------------------------------
    # 2. Run morphological analysis
    # ---------------------------------------------------------

    try:
        analyses = lookup(
            "kab.automorf.hfst",
            sorted({form for form, _ in pairs})
        )

    except FileNotFoundError:
        print("ERROR: hfst-lookup was not found.")
        return 1

    except subprocess.CalledProcessError as error:
        print("ERROR: Analysis transducer failed.")
        print(error.stderr or error)
        return 1

    # ---------------------------------------------------------
    # 3. Run morphological generation
    # ---------------------------------------------------------

    try:
        forms = lookup(
            "kab.autogen.hfst",
            sorted({analysis for _, analysis in pairs})
        )

    except FileNotFoundError:
        print("ERROR: hfst-lookup was not found.")
        return 1

    except subprocess.CalledProcessError as error:
        print("ERROR: Generation transducer failed.")
        print(error.stderr or error)
        return 1

    # ---------------------------------------------------------
    # 4. Find analysis failures
    # ---------------------------------------------------------

    bad_analysis = [
        (form, analysis)
        for form, analysis in pairs
        if analysis not in analyses.get(form, set())
    ]

    # ---------------------------------------------------------
    # 5. Find generation failures
    # ---------------------------------------------------------

    bad_generation = [
        (form, analysis)
        for form, analysis in pairs
        if form not in forms.get(analysis, set())
    ]

    # ---------------------------------------------------------
    # 6. Compare failures
    # ---------------------------------------------------------

    analysis_set = set(bad_analysis)
    generation_set = set(bad_generation)

    common_failures = analysis_set & generation_set
    analysis_only = analysis_set - generation_set
    generation_only = generation_set - analysis_set

    # ---------------------------------------------------------
    # 7. Print summary
    # ---------------------------------------------------------

    print("=" * 65)
    print("KABYLE MORPHOLOGY REGRESSION TESTS")
    print("=" * 65)

    total = len(pairs)

    print(f"Total test pairs:          {total}")
    print(f"Analysis failures:         {len(bad_analysis)}")
    print(f"Generation failures:       {len(bad_generation)}")

    print(
        f"Analysis passed:           "
        f"{total - len(bad_analysis)}"
    )

    print(
        f"Generation passed:         "
        f"{total - len(bad_generation)}"
    )

    # ---------------------------------------------------------
    # 8. Print analysis failures
    # ---------------------------------------------------------

    print_failures(
        "ANALYSIS FAILURES (surface form -> lexical analysis)",
        bad_analysis,
        limit=30
    )

    # ---------------------------------------------------------
    # 9. Print generation failures
    # ---------------------------------------------------------

    print_failures(
        "GENERATION FAILURES (lexical analysis -> surface form)",
        bad_generation,
        limit=30
    )

    # ---------------------------------------------------------
    # 10. Compare the two failure groups
    # ---------------------------------------------------------

    print("\n" + "=" * 65)
    print("FAILURE COMPARISON")
    print("=" * 65)

    print(f"Failures in both directions: {len(common_failures)}")
    print(f"Analysis-only failures:      {len(analysis_only)}")
    print(f"Generation-only failures:    {len(generation_only)}")

    print_failures(
        "ANALYSIS-ONLY FAILURES",
        sorted(analysis_only),
        limit=30
    )

    print_failures(
        "GENERATION-ONLY FAILURES",
        sorted(generation_only),
        limit=30
    )

    # ---------------------------------------------------------
    # 11. Final result
    # ---------------------------------------------------------

    print("\n" + "=" * 65)

    if bad_analysis or bad_generation:
        print("RESULT: FAILED")
        print("Some expected morphological pairs are missing.")
        return 1

    print("RESULT: PASSED")
    print("All morphological analysis and generation tests passed.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
