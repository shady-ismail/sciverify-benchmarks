# Changelog

All notable changes to `SciVerify-Benchmarks` are recorded here following [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- Full [CODECHECK v2.0](https://codecheck.org.uk/spec/config/2.0/) reproducibility bundle: `codecheck.yml`, deterministic `reproduce.py` / `corpus/reproduce.py`, `outputs/EXPECTED_CHECKSUMS.json`, regenerated CSV tables (`table1`, `table2`, `table3`), vector PDF figures (`fig1_track_a_detection.pdf`, `fig2_track_b_wild_audit.pdf`), and `outputs/reproduction_report.json`.
- Digest-pinned Python 3.12 clean-room `Dockerfile` and automated `.github/workflows/codecheck-cleanroom.yml` CI workflow verifying bit-for-bit Track A (`18/18` parity, `14/18` caught vs. `1/18` naive) and SHA-256 table checksums on every push and PR.
- `CODECHECK.md` runbook (including AI transparency statement aligned with `codecheckers/register#253`), `docs/RESCIENCE_C_REPLICATION_PLAN.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, and `CHANGELOG.md`.
- Comprehensive corpus integrity and CODECHECK v2.0 schema validation test suite in `tests/test_corpus_integrity.py`.

### Changed
- Deferred optional Track B scientific library imports (`astropy`, `emcee`, `lifelines`, `pandas`, `pyod`, `scipy`) lazily inside `evaluate_track_b_wild_functions()` so Track A reproduces cleanly in `< 5` seconds with minimal dependencies.
- Updated `CITATION.cff` and `.zenodo.json` with latest live Software Heritage snapshot SWHID (`swh:1:snp:897bbc517c89790f2256f54d95a4c1c6f1d1fa51`).

## [0.3.1] - 2026-11-15

### Added
- Initial 18-case historical scientific Python regression corpus (`corpus/historical_regressions_v1.py`) and locked Python 3.12 baseline (`corpus/baseline_py312_results.json`).
- OpenSSF Scorecard (`7.8/10`), FSFE REUSE 3.3 SPDX compliance, CodeQL, ClusterFuzzLite, and Cosign/SLSA L3 release signing.
