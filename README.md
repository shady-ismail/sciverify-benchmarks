# SciVerify-Benchmarks (`v0.3.1`)

[![Corpus Sanity CI](https://github.com/shady-ismail/sciverify-benchmarks/actions/workflows/benchmark.yml/badge.svg)](https://github.com/shady-ismail/sciverify-benchmarks/actions/workflows/benchmark.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/shady-ismail/sciverify-benchmarks/badge)](https://scorecard.dev/viewer/?uri=github.com/shady-ismail/sciverify-benchmarks)
[![REUSE status](https://api.reuse.software/badge/github.com/shady-ismail/sciverify-benchmarks)](https://api.reuse.software/info/github.com/shady-ismail/sciverify-benchmarks)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24563658.svg)](https://doi.org/10.5281/zenodo.24563658)
[![CODECHECK v2.0](https://img.shields.io/badge/CODECHECK-spec%20v2.0%20ready-0F766E.svg)](codecheck.yml)

Reproducible historical scientific Python bug regression corpus (`18` documented upstream bug classes across `scipy`, `astropy`, `lifelines`, `emcee`, `pyod`, `statsmodels`, `numpy`, and `xarray`) paired with locked `Python 3.12` empirical evaluation baselines and a self-contained [CODECHECK v2.0](https://codecheck.org.uk/spec/config/2.0/) verification bundle for [`shady-ismail/sciverify`](https://github.com/shady-ismail/sciverify).

**Author:** Shady Fouad Saber Ismail (`ORCID: 0009-0005-3920-2333`) | **License:** `CC0-1.0` (data/metadata) & `MIT` (harness/scripts) | **EU Mirror:** [codeberg.org/shady-ismail/sciverify-benchmarks](https://codeberg.org/shady-ismail/sciverify-benchmarks)

## One-Command CODECHECK Reproduction (`< 5 seconds`)

See [CODECHECK.md](CODECHECK.md) for full local and digest-pinned Docker instructions.

```bash
python3 reproduce.py --out outputs --check outputs/EXPECTED_CHECKSUMS.json
```

Expected verification output:

```json
{
  "identical_to_recorded_baseline": true,
  "track_a_caught": "14/18",
  "track_a_naive": "1/18",
  "checksum_verification_passed": true
}
```

## Summary of Reproducible Results

| Evaluation Track | Scope | Baseline / Naive | SciVerify (`v0.3.1`) | Output Artifact |
| --- | --- | --- | --- | --- |
| **Track A: Historical Regressions** | 18 bugs across 8 scientific Python ecosystems | `1/18` (`5.6%`) | **`14/18` (`77.8%`)**; `4/18` documented misses | [`outputs/table1_track_a_regressions.csv`](outputs/table1_track_a_regressions.csv), [`outputs/fig1_track_a_detection.pdf`](outputs/fig1_track_a_detection.pdf) |
| **Track B: Unmodified Wild Libraries** | 160 callables (`55` supported, `105` skipped) | Uncalibrated: `7/55` FP (`12.73%`) | Declared contract: **`1/55` FP (`1.82%`)**, `0.41 ms` median | [`outputs/table3_track_b_wild_summary.csv`](outputs/table3_track_b_wild_summary.csv), [`outputs/fig2_track_b_wild_audit.pdf`](outputs/fig2_track_b_wild_audit.pdf) |

## Repository Layout

- `codecheck.yml` — Author-prepared [CODECHECK v2.0](https://codecheck.org.uk/spec/config/2.0/) manifest referencing the live Octopus publication DOI (`10.57874/a74b-mt57`) and Zenodo archives (`10.5281/zenodo.24563654`, `10.5281/zenodo.24563658`).
- `reproduce.py` & `corpus/reproduce.py` — Deterministic generator for all CSV tables, vector PDF figures, and SHA-256 baseline verification.
- `Dockerfile` — Digest-pinned `python:3.12-slim-bookworm` clean-room execution image.
- `corpus/historical_regressions_v1.py` & `corpus/baseline_py312_results.json` — 18 historical regression definitions and locked Python 3.12 baseline (`SHA-256: c3ca7195ca4d98cd...`).
- `outputs/` — Verified CODECHECK manifest artifacts and `EXPECTED_CHECKSUMS.json`.
- `docs/RESCIENCE_C_REPLICATION_PLAN.md` — Scope assessment explaining why this corpus targets CODECHECK rather than ReScience C (`[Re]`), plus standalone replication plan for Chan, Golub & LeVeque (1983).
- `tests/test_corpus_integrity.py` — Automated baseline schema, CODECHECK v2.0 compliance, and reproduction parity tests.

## Community & Archival Metadata

- **CODECHECK Runbook:** [CODECHECK.md](CODECHECK.md)
- **Contributing:** [CONTRIBUTING.md](CONTRIBUTING.md)
- **Code of Conduct:** [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- **Security Policy:** [SECURITY.md](SECURITY.md)
- **Changelog:** [CHANGELOG.md](CHANGELOG.md)
- **Software Heritage (`ISO/IEC 18670`):** `swh:1:snp:897bbc517c89790f2256f54d95a4c1c6f1d1fa51`
- **Citation:** See [`CITATION.cff`](CITATION.cff) or Zenodo Concept DOI [`10.5281/zenodo.24563658`](https://doi.org/10.5281/zenodo.24563658).
