# CODECHECK Guide (`SciVerify-Benchmarks v0.3.1`)

This repository is structured as a self-contained [CODECHECK v2.0](https://codecheck.org.uk/spec/config/2.0/) reproducibility bundle (`codecheck.yml` at repository root) so an independent human codechecker can verify every Track A regression verdict, table, and figure in under 15 seconds on commodity hardware.

## Provenance Transparency: Live Track A vs. Archived Track B

- **Track A (Live Execution by Default):** Running `reproduce.py` dynamically executes all **18 historical scientific Python regressions** (`HIST-01` through `HIST-18`) through the pinned `SciVerify` engine (`numpy` + `z3-solver`) and confirms exact case-by-case parity (`14/18` SciVerify vs. `1/18` naive unit tests) against `corpus/baseline_py312_results.json`.
- **Track B (Explicitly Labeled Archival Snapshot by Default; Optional `--run-wild` Live Rerun):** By default, `table3_track_b_wild_summary.csv` and `fig2_track_b_wild_audit.pdf` are rendered from the archived Python 3.12 wild-library audit snapshot (`corpus/baseline_py312_results.json`, `SHA-256: c3ca7195ca4d98cd...`, recorded explicitly in `outputs/reproduction_report.json` as `"track_b_source": "archived_py312_baseline"`). Codecheckers who wish to re-execute Track B dynamically against all 160 unmodified wild callables can install `scipy`, `pandas`, `astropy`, `lifelines`, `emcee`, and `pyod` and pass `--run-wild`.
- **Paper Reference Scope:** `codecheck.yml` currently references the overarching Octopus methodology publication (`https://doi.org/10.57874/a74b-mt57`) alongside the Zenodo software (`10.5281/zenodo.24563654`) and corpus (`10.5281/zenodo.24563658`) DOIs. Before opening a public `codecheckers/register` issue, `paper.reference` will be updated to the dedicated full `SciVerify` preprint DOI so figures and tables map 1-to-1 to the checked manuscript.

## Quick Reproduction (Option A: Hash-Pinned Python 3.12 Virtual Environment)

```bash
python3.12 -m venv .codecheck-venv
source .codecheck-venv/bin/activate

# Install 100% SHA-256 hash-pinned Python 3.12 dependencies
python -m pip install --no-cache-dir --require-hashes --no-deps -r .github/requirements-codecheck.txt

# Clone exact pinned SciVerify commit and install locally without network builds
git clone https://github.com/shady-ismail/sciverify.git _deps/sciverify
git -C _deps/sciverify checkout f169a6742cec00b26b046a4c4b9b9419388f6b75
python -m pip install --no-cache-dir --no-deps --no-build-isolation -e _deps/sciverify -e .

# 1. Regenerate all tables, PDF figures, and verify bit-for-bit SHA-256 parity
python3 reproduce.py --out outputs --check outputs/EXPECTED_CHECKSUMS.json

# 2. Run the full corpus & CODECHECK v2.0 schema test suite
pytest -v
```

Expected stdout from step 1 (`< 5 seconds`):

```json
{
  "identical_to_recorded_baseline": true,
  "track_a_caught": "14/18",
  "track_a_naive": "1/18",
  "checksum_verification_passed": true
}
```

## Quick Reproduction (Option B: Digest-Pinned Clean-Room Container)

```bash
docker build -t sciverify-benchmarks-codecheck .
docker run --rm -v "$(pwd)/outputs:/workspace/outputs" sciverify-benchmarks-codecheck
```

The `Dockerfile` pins `python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64`, uses zero `apt-get` calls, verifies the exact SHA-256 digest of the pinned `SciVerify` commit tarball (`a8f0df2becc64d5c...`), installs all PyPI wheels with `--require-hashes --no-deps`, runs as an unprivileged `codechecker` user, and exits `0` only on full Track A parity and exact CSV checksum match.

## Manifest & Recorded Checksums (`outputs/EXPECTED_CHECKSUMS.json`)

| Output file | Execution Mode | Description | Verification |
| --- | --- | --- | --- |
| `outputs/table1_track_a_regressions.csv` | Live Track A | 18 historical bugs (`14/18` vs `1/18`) | Exact SHA-256 (`309ee4d4...`) |
| `outputs/table2_track_a_by_family.csv` | Live Track A | Detection aggregated across 8 ecosystems | Exact SHA-256 (`24f896dc...`) |
| `outputs/table3_track_b_wild_summary.csv` | Archival baseline (optional `--run-wild`) | 160 wild callables scope & FP reduction | Exact SHA-256 (`6c51e50f...`) |
| `outputs/fig1_track_a_detection.pdf` | Live Track A | Vector bar chart by ecosystem | Visual inspection + PDF |
| `outputs/fig2_track_b_wild_audit.pdf` | Archival baseline (optional `--run-wild`) | Two-panel scope & FP reduction chart | Visual inspection + PDF |
| `outputs/reproduction_report.json` | Live + provenance | Full parity, versions, runtime & hashes | `identical_to_recorded_baseline: true` |

## AI Assistance Transparency (Aligned with `codecheckers/register#253`)

- **Empirical data & execution:** Zero generative AI models were used to synthesize or alter any benchmark verdict, numerical measurement, or checksum; every Track A result is produced deterministically offline by `sciverify` (`numpy` + `z3-solver`).
- **Scaffolding & review:** Generative AI developer tools (Google Gemini via Antigravity IDE, plus automated multi-model engineering red-team review) assisted with structuring `reproduce.py`, hash-pinning `Dockerfile` and CI workflows, and documentation drafting. The author reviewed, executed, and verified all code, figures, checksums, and `codecheck.yml` fields locally and in clean-room CI.
