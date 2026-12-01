# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

"""Corpus integrity, CODECHECK v2.0 compliance, and clean-room reproduction tests."""

from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
BASELINE_PATH = REPO_ROOT / "corpus" / "baseline_py312_results.json"
CODECHECK_YML = REPO_ROOT / "codecheck.yml"
OUTPUTS_DIR = REPO_ROOT / "outputs"
EXPECTED_CHECKSUMS = OUTPUTS_DIR / "EXPECTED_CHECKSUMS.json"


def _valid_orcid_checksum(orcid: str) -> bool:
    digits = orcid.replace("-", "")
    if not re.fullmatch(r"\d{15}[\dX]", digits):
        return False
    total = 0
    for ch in digits[:-1]:
        total = (total + int(ch)) * 2
    rem = total % 11
    check = (12 - rem) % 11
    expected = "X" if check == 10 else str(check)
    return digits[-1] == expected


def test_baseline_results_schema_and_counts() -> None:
    data = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))
    ta = data["track_a_historical_regressions"]
    tb = data["track_b_unmodified_wild_libraries"]

    assert ta["total_historical_cases"] == 18
    assert len(ta["cases"]) == 18
    assert ta["naive_unit_test_caught"] == 1
    assert ta["sciverify_caught"] == 14
    assert ta["sciverify_missed"] == 4
    assert len({c["id"] for c in ta["cases"]}) == 18

    assert tb["total_wild_callables_inspected"] == 160
    assert tb["supported_single_array_callables"] == 55
    assert tb["unsupported_skipped_callables"] == 105
    assert tb["uncalibrated_false_positives"] == 7
    assert tb["contract_declared_false_positives"] == 1
    assert len(data["reproducibility_sha256"]) == 64


def test_codecheck_v2_yml_rules_and_manifest_exist() -> None:
    raw = CODECHECK_YML.read_text(encoding="utf-8")
    # CC-CFG-002: explicit document marker ---
    assert "\n---\n" in raw or raw.startswith("---\n")
    assert "version: https://codecheck.org.uk/spec/config/2.0/" in raw
    assert "0009-0005-3920-2333" in raw
    assert _valid_orcid_checksum("0009-0005-3920-2333")

    # Parse manifest file paths cleanly (works even without PyYAML in minimal CI)
    manifest_files = re.findall(r"^\s*-\s+file:\s+(\S+)\s*$", raw, flags=re.M)
    assert len(manifest_files) == 6
    for rel in manifest_files:
        # CC-CFG-006: relative path staying inside bundle
        assert not rel.startswith("/") and ".." not in rel and not rel.startswith("~")
        target = REPO_ROOT / rel
        # CC-BUN-001: every manifest file exists and is non-empty
        assert target.exists(), f"Missing CODECHECK manifest file: {rel}"
        assert target.stat().st_size > 0, f"Empty CODECHECK manifest file: {rel}"

    # Verify with PyYAML when installed
    yaml = pytest.importorskip("yaml")
    doc = yaml.safe_load(raw)
    assert doc["version"] == "https://codecheck.org.uk/spec/config/2.0/"
    assert len(doc["manifest"]) == 6
    assert doc["paper"]["reference"].startswith("https://doi.org/")
    assert doc["paper"]["authors"][0]["ORCID"] == "0009-0005-3920-2333"


def test_expected_checksums_match_committed_outputs() -> None:
    expected = json.loads(EXPECTED_CHECKSUMS.read_text(encoding="utf-8"))
    assert set(expected.keys()) == {
        "table1_track_a_regressions.csv",
        "table2_track_a_by_family.csv",
        "table3_track_b_wild_summary.csv",
    }
    for fname, exp_sha in expected.items():
        actual = hashlib.sha256((OUTPUTS_DIR / fname).read_bytes()).hexdigest()
        assert actual == exp_sha, f"Checksum mismatch on committed {fname}"


def test_live_cleanroom_reproduction_matches_baseline(tmp_path: Path) -> None:
    pytest.importorskip("sciverify")
    pytest.importorskip("matplotlib")
    from corpus.reproduce import reproduce

    report = reproduce(out_dir=tmp_path, run_wild=False, check_path=EXPECTED_CHECKSUMS)
    assert report["identical_to_recorded_baseline"] is True
    assert report["checksum_verification_passed"] is True
    assert report["track_a_summary"]["sciverify_caught"] == 14
    assert report["track_a_summary"]["naive_unit_test_caught"] == 1
    assert report["track_a_baseline_parity"]["matched_cases"] == 18
    assert (tmp_path / "fig1_track_a_detection.pdf").stat().st_size > 5000
    assert (tmp_path / "fig2_track_b_wild_audit.pdf").stat().st_size > 5000


def test_acm_ae_v21_appendix_and_claims_traceability() -> None:
    ae_md = REPO_ROOT / "ARTIFACT_EVALUATION.md"
    assert ae_md.is_file()
    text = ae_md.read_text(encoding="utf-8")
    assert "No ACM artifact badges have been claimed or awarded yet" in text
    assert "acm.org/publications/policies/artifact-review" not in text or "awarded" in text
    assert "kick-the-tires" in text
    assert "reproduce" in text

    claims_csv = REPO_ROOT / "claims-to-artifact.csv"
    assert claims_csv.is_file()
    with claims_csv.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) >= 7
    for row in rows:
        rel = row["artifact_path"].strip()
        assert not rel.startswith("/") and ".." not in Path(rel).parts
        target = REPO_ROOT / rel
        assert target.is_file() and target.stat().st_size > 0
        rule = row["sha256_or_verification"].strip()
        if re.fullmatch(r"[0-9a-f]{64}", rule):
            actual = hashlib.sha256(target.read_bytes()).hexdigest()
            assert actual == rule, f"Claim {row['claim_id']} SHA-256 mismatch on {rel}"


def test_makefile_and_flake_packaging_contracts() -> None:
    mk = (REPO_ROOT / "Makefile").read_text(encoding="utf-8")
    for target in (
        "kick-the-tires:",
        "reproduce:",
        "verify-checksums:",
        "test:",
        "docker-build:",
        "docker-kick-the-tires:",
        "docker-reproduce:",
        "nix-check:",
        "nix-kick-the-tires:",
        "nix-reproduce:",
    ):
        assert target in mk, f"Missing Makefile target: {target}"

    flake = (REPO_ROOT / "flake.nix").read_text(encoding="utf-8")
    assert re.search(r"github:NixOS/nixpkgs/[0-9a-f]{40}", flake), "nixpkgs rev must be 40-hex pinned"
    assert re.search(
        r"github:shady-ismail/sciverify/f169a6742cec00b26b046a4c4b9b9419388f6b75",
        flake,
    ), "sciverify-src rev must match Dockerfile pinned commit"
    assert (REPO_ROOT / "guix.scm").is_file()
    lock_path = REPO_ROOT / "flake.lock"
    assert lock_path.is_file(), "flake.lock must be committed for hermetic Nix reproduction"
    lock_doc = json.loads(lock_path.read_text(encoding="utf-8"))
    assert lock_doc.get("version") == 7
    assert lock_doc["nodes"]["nixpkgs"]["locked"]["narHash"].startswith("sha256-")
    assert lock_doc["nodes"]["sciverify-src"]["locked"]["narHash"].startswith("sha256-")


def test_live_acm_ae_kick_the_tires_smoke() -> None:
    pytest.importorskip("sciverify")
    pytest.importorskip("matplotlib")
    pytest.importorskip("yaml")
    import importlib.util

    script_path = REPO_ROOT / "scripts" / "ae_kick_the_tires.py"
    spec = importlib.util.spec_from_file_location("ae_kick_the_tires", script_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    summary = mod.run_kick_the_tires()
    assert summary["kick_the_tires_passed"] is True
    assert summary["baseline_sha256_verified"] is True
    assert summary["committed_csv_checksums_verified"] == 3
    assert summary["live_smoke_case"]["caught_by_sciverify"] is True

