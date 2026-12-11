# Apertium Kabyle (`apertium-kab`)

Apertium Kabyle is an open-source finite-state morphological processing project for the Kabyle language (Taqbaylit).

It provides morphological analysis and generation resources, including lexical entries, morphological paradigms, phonological rules, and regression tests.

## Project structure

| File or directory | Description |
|---|---|
| `apertium-kab.kab.lexd` | Lexical entries and morphological paradigms |
| `apertium-kab.kab.twol` | Two-level morphological and phonological rules |
| `apertium-kab.post-kab.dix` | Post-generation rules |
| `apertium-kab.kab.rlx` | Constraint Grammar rules |
| `modes.xml` | Apertium processing modes |
| `dev/` | Development resources and lexical data |
| `tests/` | Morphological regression tests |

## Requirements

The build requires the following tools:

- Apertium (version 3.6.1 or later)
- HFST (version 3.15.1 or later)
- CG3 (version 1.3.1 or later)
- lexd (version 0.0.1 or later)
- GNU Autotools
- Python 3

Make sure these dependencies are installed before building the project.

## Building

Clone the repository:

```bash
git clone https://github.com/athmanemokraoui/apertium-kab.git
cd apertium-kab
```

Generate the configuration scripts:

```bash
autoreconf -fvi
```

Configure the project:

```bash
./configure
```

Compile the morphological transducers and related resources:

```bash
make
```

The build produces resources including:

- `kab.automorf.bin` — morphological analyzer
- `kab.autogen.bin` — morphological generator
- `kab.autopgen.bin` — post-generation transducer
- `kab.rlx.bin` — Constraint Grammar transducer

## Testing

Run the complete test suite:

```bash
make test
```

The test target executes two Python test runners.

### 1. Main regression tests

```bash
python3 tests/run.py
```

The main regression tests check surface-form and lexical-form correspondences in `tests/pairs.tsv`.

### 2. Additional morphological tests

```bash
python3 tests/run_extra.py
```

The additional tests use three datasets:

| Dataset | Purpose |
|---|---|
| `tests/gold.tsv` | Expected morphological analyses |
| `tests/analyze_only.tsv` | Forms accepted for analysis but excluded from generation |
| `tests/forbidden.tsv` | Analyses and surface forms that must not be generated |

The test suite is integrated into `make test`.

### Current validation results

The current development branch has passed the following tests:

| Test | Result |
|---|---:|
| Main regression pairs | 13,566 passed |
| Gold examples | 27 passed |
| Analysis-only forms | 9,748 passed |
| Forbidden forms | 11 passed |

These figures describe the current test fixtures and may change as the lexicon and test coverage evolve.

## Morphological conventions

### Analysis and generation

The project distinguishes between forms that can be analyzed and forms that can be generated.

In the lexd source, directionality comments are used to control this behavior.

For example:

```text
argaz<n><m><sg><px><p1><sg>:argaz-iw
argaz<n><m><sg><px><p1><sg>:argaziw # Dir/LR
```

The `# Dir/LR` marker keeps the corresponding form available in the analysis direction while excluding it from generation.

This is useful for recognizing existing orthographic variants without introducing unwanted generated forms.

### Kinship possessives

The lexicon includes dedicated possessive paradigms for:

- `baba` — father
- `yemma` — mother

The implemented paradigm includes the following suffixes:

| Person | Suffix | Example with `yemma` |
|---|---|---|
| First person singular | Zero suffix | `yemma` |
| Second person singular masculine | `-k` | `yemma-k` |
| Second person singular feminine | `-m` | `yemma-m` |
| Third person singular | `-s` | `yemma-s` |
| First person plural | `-tneɣ` | `yemma-tneɣ` |
| Second person plural masculine | `-twen` | `yemma-twen` |
| Second person plural feminine | `-tkent` | `yemma-tkent` |
| Third person plural | `-tsen` | `yemma-tsen` |

The same person and number distinctions are implemented for `baba`.

The first-person singular uses a zero suffix, meaning that the unpossessed form and the first-person singular possessive form share the same surface form but have distinct lexical analyses.

## Development

When modifying the lexicon or morphological rules, follow these practices:

1. Preserve the existing lexical-tag conventions.
2. Add or update regression examples when introducing morphological changes.
3. Check both analysis and generation behavior.
4. Use directionality markers when a form should be recognized but not generated.
5. Run the complete test suite before submitting changes.

A typical development cycle is:

```bash
make
make test
git diff --check
git status
```

## Contributing

Contributions are welcome, especially those improving:

- Kabyle lexical coverage.
- Morphological paradigms.
- Nominal and verbal inflection.
- Orthographic variant recognition.
- Morphological analysis and generation.
- Regression-test coverage.
- Documentation and linguistic accuracy.

For substantial morphological changes, include examples demonstrating both the expected analysis and generation behavior.

## Repository

GitHub: https://github.com/athmanemokraoui/apertium-kab

## License

Please refer to the repository's license file for the applicable licensing terms.
