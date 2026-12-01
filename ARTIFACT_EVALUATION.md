<!--
SPDX-FileCopyrightText: 2026 Shady Ismail

SPDX-License-Identifier: MIT
-->

# Artifact Evaluation Appendix (ACM Artifact Evaluation v2.1)

> **Honest Pre-Evaluation Status Disclosure:**
> This artifact is **prepared for ACM Artifact Evaluation v2.1 review** alongside an accompanying scientific manuscript. **No ACM artifact badges have been claimed or awarded yet.** ACM badges (`Artifacts Available`, `Artifacts Evaluated — Functional`, `Artifacts Evaluated — Reusable`, and `Results Reproduced`) are conferred exclusively by an independent Artifact Evaluation Committee (AEC) after peer review.

---

## 1. Abstract & Scope

`sciverify-benchmarks` packages the reproducible historical scientific Python bug regression corpus (`18` documented upstream bug classes across `scipy`, `astropy`, `lifelines`, `emcee`, `pyod`, `statsmodels`, `numpy`, and `xarray`) together with locked `Python 3.12` empirical evaluation baselines, a [CODECHECK v2.0](https://codecheck.org.uk/spec/config/2.0/) manifest (`codecheck.yml`), a digest-pinned OCI container (`Dockerfile`), and a pinned Nix flake (`flake.nix` + `flake.lock`) for evaluating [`shady-ismail/sciverify`](https://github.com/shady-ismail/sciverify).

---

## 2. Artifact Identification & Provenance

| Field | Verified Value |
| --- | --- |
| **Canonical Git Repository** | `https://github.com/shady-ismail/sciverify-benchmarks` |
| **Independent EU Mirror** | `https://codeberg.org/shady-ismail/sciverify-benchmarks` |
| **Archival Zenodo DOI (Corpus)** | `https://doi.org/10.5281/zenodo.24563658` |
| **Archival Zenodo DOI (SciVerify Engine)** | `https://doi.org/10.5281/zenodo.24563654` |
| **Pinned SciVerify Engine Commit** | `f169a6742cec00b26b046a4c4b9b9419388f6b75` (`v0.3.1`) |
| **Software Heritage Archival Snapshot (`ISO/IEC 18670`)** | `swh:1:snp:897bbc517c89790f2256f54d95a4c1c6f1d1fa51` |
| **Overarching Methodology DOI (Octopus)** | `https://doi.org/10.57874/a74b-mt57` |
| **Author** | Shady Fouad Saber Ismail (`ORCID: 0009-0005-3920-2333`) |
| **Licenses (FSFE REUSE 3.3)** | `CC0-1.0` (corpus data, manifests, checksums) and `MIT` (harness, scripts, packaging) |

---

## 3. ACM AE v2.1 Pre-Evaluation Readiness Matrix

| ACM v2.1 Criterion | Pre-Evaluation Readiness | Supporting Evidence in Repository | Independent Verification Command |
| --- | --- | --- | --- |
| **Artifacts Available** | Prepared (archived on Zenodo + Software Heritage + GitHub + Codeberg) | `.zenodo.json`, `CITATION.cff`, `codecheck.yml`, Zenodo DOI `10.5281/zenodo.24563658`, SWHID | `curl -fsSLI https://doi.org/10.5281/zenodo.24563658` |
| **Artifacts Evaluated — Functional** | Prepared (CI-verified in Docker and Nix on `x86_64-linux`) | `Makefile`, `scripts/ae_kick_the_tires.py`, `reproduce.py`, `tests/test_corpus_integrity.py` | `make kick-the-tires && make test` |
| **Artifacts Evaluated — Reusable** | Prepared (modular Python corpus, hash-pinned `Dockerfile`, locked `flake.nix`, SPDX REUSE 3.3, extension guide) | `Dockerfile`, `flake.nix`, `flake.lock`, `guix.scm` (experimental), `REUSE.toml`, Section 8 below | `make docker-build && nix flake check` |
| **Results Reproduced** | Prepared (Track A `18/18` live parity + exact CSV SHA-256 verification; Track B renders from locked Python 3.12 baseline by default, with live `--run-wild` optional) | `claims-to-artifact.csv`, `outputs/EXPECTED_CHECKSUMS.json`, `.github/workflows/acm-ae-cleanroom.yml` | `make reproduce` (or `make docker-reproduce` / `nix run .#reproduce`) |

---

## 4. Hardware, Software & Runtime Requirements

- **Primary CI-Verified Architecture:** `x86_64-linux` (Ubuntu Linux runners executing both Docker and Nix clean-room workflows on every push and pull request).
- **Secondary Architectures:** `aarch64-linux`, `aarch64-darwin`, and `x86_64-darwin` are declared in `flake.nix` and supported locally with Python `>= 3.11`, but `x86_64-linux` is the primary CI-verified reference platform.
- **Hardware Footprint:** Commodity laptop or VM — `>= 2` CPU cores, `>= 2 GB` RAM, `<= 1.5 GB` disk (including Docker image layers or Nix store closure). No GPU or privileged root access at runtime is required.
- **Expected Execution Time:**
  - **Kick-the-Tires Smoke Test:** `< 10 seconds` (after container build or Nix cache pull).
  - **Full Track A Reproduction + Checksum Verification:** `< 10 seconds`.
  - **Full Pytest Suite:** `< 10 seconds`.
  - **Fresh Docker Image Build (`--no-cache`):** `~45–90 seconds` depending on network bandwidth.

---

## 5. Getting Started ("Kick-the-Tires" Phase — `< 10 seconds`)

The `kick-the-tires` target runs a **minimal subset smoke check** (not the full 18-case corpus): it validates Python and Z3/SciVerify imports, verifies the SHA-256 of `corpus/baseline_py312_results.json`, checks all committed output table checksums and `claims-to-artifact.csv` references, and executes **one live historical regression (`HIST-01-SCIPY-SHIFTED-VAR`)** through SciVerify + Z3 SMT.

Choose any of the three reproducible environments below:

### Option A — Digest-Pinned Docker Container (Recommended for AEC)

```bash
make docker-build
make docker-kick-the-tires
```

### Option B — Deterministic Nix Flake

```bash
nix run --no-update-lock-file .#kick-the-tires
```

### Option C — Local Python `>= 3.11` Environment

```bash
make kick-the-tires
```

### Expected Output (`exit code 0`)

```json
{
  "baseline_sha256_verified": true,
  "claims_mapped": 7,
  "committed_csv_checksums_verified": 3,
  "kick_the_tires_passed": true,
  "live_smoke_case": {
    "caught_by_naive_test": false,
    "caught_by_sciverify": true,
    "ecosystem": "scipy.stats / numpy",
    "id": "HIST-01-SCIPY-SHIFTED-VAR",
    "sciverify_passed": false
  }
}
```

---

## 6. Step-by-Step Full Evaluation ("Full Reproduction" Phase)

### Option A — Digest-Pinned Docker (`--read-only` root filesystem)

```bash
make docker-reproduce
```

Under the hood, this runs the container with a read-only root filesystem (`--read-only --tmpfs /tmp:rw,size=256m`), preventing any writes to `/workspace` inside the container image:

```bash
docker run --rm --read-only --tmpfs /tmp:rw,size=256m \
  sciverify-benchmarks:ae-v2.1
```

### Option B — Deterministic Nix Flake

```bash
nix run --no-update-lock-file .#reproduce
# Or keep generated CSV/PDF artifacts in a local directory:
# nix run --no-update-lock-file .#reproduce -- ./ae_outputs
nix run --no-update-lock-file .#test
```

### Option C — Local `Makefile`

```bash
make reproduce
make test
```

All three options must print `"identical_to_recorded_baseline": true`, `"track_a_caught": "14/18"`, `"track_a_naive": "1/18"`, `"checksum_verification_passed": true`, and exit with code `0`.

### Optional Live Track B Execution (`--run-wild`)

By default, Track B tables (`table3_track_b_wild_summary.csv`, `fig2_track_b_wild_audit.pdf`) render deterministically from the locked Python 3.12 wild-library audit snapshot (`corpus/baseline_py312_results.json`, `SHA-256: c3ca7195ca4d98cd3375e3e6542b59eae69d8b16cb2ef7701630bb96380e9f70`). To re-execute Track B live against the 160 upstream production callables, install the optional upstream scientific stack (`scipy`, `pandas`, `astropy`, `lifelines`, `emcee`, `pyod`) in a Python 3.12 environment and run:

```bash
python3 reproduce.py --out ae_outputs_wild --run-wild
```

---

## 7. Claims-to-Artifact Traceability

The machine-readable companion table lives in [`claims-to-artifact.csv`](claims-to-artifact.csv) and is checked automatically by `pytest`.

| Claim ID | Empirical Claim | Execution Mode | Primary Artifact | Verification Rule |
| --- | --- | --- | --- | --- |
| `C1` | Track A catches `14/18` (`77.8%`) historical regressions vs `1/18` (`5.6%`) naive tests (`4/18` documented misses) | Live Track A | `outputs/table1_track_a_regressions.csv` | Exact SHA-256 `309ee4d4...4f6a748c` |
| `C2` | Track A ecosystem breakdown across 8 scientific Python libraries | Live Track A | `outputs/table2_track_a_by_family.csv` | Exact SHA-256 `24f896dc...57016c8f3` |
| `C3` | Track A ecosystem detection figure | Live Track A | `outputs/fig1_track_a_detection.pdf` | Valid non-empty PDF (`> 5 KB`) |
| `C4` | Track B audits `160` callables (`55` supported, `105` skipped), cutting FPR from `12.73%` (`7/55`) to `1.82%` (`1/55`) | Archived Py3.12 default (optional `--run-wild`) | `outputs/table3_track_b_wild_summary.csv` | Exact SHA-256 `6c51e50f...2becdf6` |
| `C5` | Track B scope and FPR reduction figure | Archived Py3.12 default (optional `--run-wild`) | `outputs/fig2_track_b_wild_audit.pdf` | Valid non-empty PDF (`> 5 KB`) |
| `C6` | Machine-readable parity and provenance report | Live Track A | `outputs/reproduction_report.json` | `"identical_to_recorded_baseline": true` |
| `C7` | Reference Python 3.12 evaluation baseline snapshot | Archived reference | `corpus/baseline_py312_results.json` | Exact file SHA-256 `c9cb55b5...2ef9128` (`reproducibility_sha256`: `c3ca7195...80e9f70`) |

---

## 8. Reusability & Extension Guide

To extend the corpus with a new scientific Python regression (for example, `HIST-19-...`):

1. Add a new dictionary entry to `HISTORICAL_REGRESSIONS` in [`corpus/historical_regressions_v1.py`](corpus/historical_regressions_v1.py) specifying `id`, `ecosystem`, `bug_class`, `contract` (`ScientificContract`), `entry`, `impl`, and `test`.
2. Run `python3 reproduce.py --out /tmp/custom_run` to regenerate tables, figures, and `reproduction_report.json` without overwriting committed baseline files.
3. Inspect `/tmp/custom_run/table1_track_a_regressions.csv` to verify SciVerify's counterexample detection and timing on the new entry.

---

## 9. Known Limitations & Determinism Boundaries

1. **CSV vs. PDF Determinism:** All three empirical CSV tables (`table1`, `table2`, `table3`) are **bit-for-bit SHA-256 identical** across Debian Bookworm Docker and Nix (`nixos-25.05`, Python 3.12). Vector PDF outputs (`fig1`, `fig2`) use `SOURCE_DATE_EPOCH=1796083200` and `MPLBACKEND=Agg`, yet FreeType/Matplotlib font-stream bytes can still differ across OS font stacks; therefore PDFs are verified structurally (valid `%PDF-` header, non-empty size `> 5 KB`) rather than by raw byte SHA-256.
2. **Track B Default Snapshot Scope:** Default reproduction executes all 18 Track A regressions live while rendering Track B from the SHA-256-locked Python 3.12 baseline (`corpus/baseline_py312_results.json`), because installing 7 upstream scientific stacks simultaneously increases image size by `> 1.5 GB` and introduces upstream release drift. Full live Track B execution remains supported via `--run-wild`.
3. **GNU Guix Manifest Status:** [`guix.scm`](guix.scm) is provided as an **experimental declarative reference manifest** and is **not executed in GitHub Actions CI**. Docker (`Dockerfile`) and Nix (`flake.nix` + `flake.lock`) are the two CI-verified clean-room environments tested on every commit.
4. **Repository Structure & Maintainer Scope:** This artifact is maintained by an independent researcher (`bus_factor = 1`). All releases are signed via Sigstore Cosign and SLSA Level 3 provenance in `.github/workflows/sign-release.yml`.
5. **Double-Blind AEC Packaging Note:** This public archival repository includes author identity, ORCID, and Zenodo/Codeberg provenance for open-review venues (CODECHECK, JOSS, single-blind AE). For double-blind conference AE tracks, generate a stripped tarball snapshot removing author/ORCID/URL identifiers before uploading to the conference review portal.
