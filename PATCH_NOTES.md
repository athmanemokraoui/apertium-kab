# Patch notes

This patch applies the Kabyle morphology and regression-test changes discussed:

- Removes the four `ini<vblex>` analyses whose surface form is `nni`; keeps other `ini` forms such as `nenni` and `nini`.
- Marks `nni` as excluded in `dev/verbs_forms.tsv`.
- Replaces the generic singular possessive forms of `baba` and `yemma` with a dedicated kinship paradigm: zero suffix for first-person singular, then `-k`, `-m`, `-s`, `-tneɣ`, `-twen`, `-tkent`, and `-tsen`.
- Retains plural kinship forms and non-possessive demonstratives.
- Marks unhyphenated variants that share an analysis with a hyphenated form as `# Dir/LR` (analysis-only, not generated).
- Splits the regression data into bidirectional pairs, analysis-only pairs, gold examples, and forbidden-generation cases. `make test` runs both test runners.
- Updates README claims and includes the test assets in `make dist`.

## Validation

- Python syntax compilation of `tests/run.py` and `tests/run_extra.py`: passed.
- Source-level consistency checks for lexicon entries, directionality markers, test fixtures, kinship forms, and the `nni` exclusion: passed.
- HFST regression execution: **not run**. This environment does not have `hfst-lookup`, `lexd`, or the Apertium/HFST build tools installed. Running `python3 tests/run.py` stops with `FileNotFoundError: hfst-lookup`; the compiled transducers are not present in the archive either.
