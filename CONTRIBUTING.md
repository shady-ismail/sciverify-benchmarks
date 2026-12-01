# Contributing to SciVerify-Benchmarks

Thank you for helping grow an open, reproducible regression corpus for scientific Python verification.

## Ways to Contribute

- **New Historical Regression Cases:** Submit documented upstream bugs from scientific Python packages (with minimal buggy implementation, naive passing test, `ScientificContract`, and expected defect behavior).
- **Independent CODECHECK Runs:** Follow [CODECHECK.md](CODECHECK.md) to verify outputs on new OS/architecture targets and report discrepancies via Issues.
- **Documentation & Tests:** Improve test coverage, schema checks, or reproduction scripts while preserving deterministic offline execution.

## Pull Request Guidelines

1. Keep the reproduction workflow strictly offline and deterministic (fixed RNG seeds, deterministic CSV/JSON ordering).
2. Run `pytest -v` and `python3 reproduce.py --out outputs --check outputs/EXPECTED_CHECKSUMS.json` locally before opening a pull request.
3. Preserve dual SPDX licensing compliance (`CC0-1.0` for benchmark corpus data/metadata; `MIT` for Python scripts, tests, and CI workflows; verify with `reuse lint`).
4. Disclose any AI tool assistance transparently in pull request notes.
