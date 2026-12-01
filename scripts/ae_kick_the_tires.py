#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

"""Fast ACM Artifact Evaluation v2.1 'Kick-the-Tires' smoke test (< 10 seconds).

Verifies:
1. Runtime imports and versions (Python >= 3.11, numpy, z3, sciverify, matplotlib, yaml).
2. Locked baseline integrity (corpus/baseline_py312_results.json SHA-256).
3. Committed CODECHECK / AE manifest files and EXPECTED_CHECKSUMS.json parity.
4. Machine-readable claims-to-artifact.csv integrity.
5. One real live Track A regression execution (HIST-01-SCIPY-SHIFTED-VAR) via
   SciVerify + Z3 SMT to prove the formal verification engine runs live without
   needing to execute the full 18-case corpus during the smoke phase.
"""

from __future__ import annotations

import csv
import hashlib
import json
import platform
import sys
import time
from pathlib import Path
from typing import Any, Dict

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

EXPECTED_BASELINE_FILE_SHA256 = (
    "c9cb55b51f2039d7a7afeabc60ad361fc7bcd0c9a0f1fbd7891ff726e2ef9128"
)
EXPECTED_BASELINE_REPRO_SHA256 = (
    "c3ca7195ca4d98cd3375e3e6542b59eae69d8b16cb2ef7701630bb96380e9f70"
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_kick_the_tires() -> Dict[str, Any]:
    t0 = time.perf_counter()

    if sys.version_info < (3, 11):
        raise SystemExit(
            f"Python >= 3.11 required, found {platform.python_version()}"
        )

    import matplotlib
    import numpy as np
    import sciverify
    import yaml
    import z3
    from corpus.historical_regressions_v1 import HISTORICAL_REGRESSIONS
    from sciverify.engine import audit_scientific_pair

    baseline_path = REPO_ROOT / "corpus" / "baseline_py312_results.json"
    baseline_sha = _sha256(baseline_path)
    if baseline_sha != EXPECTED_BASELINE_FILE_SHA256:
        raise SystemExit(
            f"Baseline file SHA-256 mismatch: expected {EXPECTED_BASELINE_FILE_SHA256}, got {baseline_sha}"
        )
    baseline_doc = json.loads(baseline_path.read_text(encoding="utf-8"))
    if baseline_doc.get("reproducibility_sha256") != EXPECTED_BASELINE_REPRO_SHA256:
        raise SystemExit(
            f"Baseline reproducibility_sha256 mismatch: expected {EXPECTED_BASELINE_REPRO_SHA256}, got {baseline_doc.get('reproducibility_sha256')}"
        )

    expected_checksums_path = REPO_ROOT / "outputs" / "EXPECTED_CHECKSUMS.json"
    expected_checksums = json.loads(
        expected_checksums_path.read_text(encoding="utf-8")
    )
    for fname, exp_sha in expected_checksums.items():
        target = REPO_ROOT / "outputs" / fname
        if not target.is_file():
            raise SystemExit(f"Missing committed output table: {target}")
        actual = _sha256(target)
        if actual != exp_sha:
            raise SystemExit(
                f"Committed checksum mismatch for {fname}: expected {exp_sha}, got {actual}"
            )

    claims_csv = REPO_ROOT / "claims-to-artifact.csv"
    if not claims_csv.is_file():
        raise SystemExit(f"Missing claims-to-artifact.csv: {claims_csv}")
    with claims_csv.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        raise SystemExit("claims-to-artifact.csv has no rows")
    for row in rows:
        rel = row["artifact_path"].strip()
        if rel.startswith("/") or ".." in Path(rel).parts:
            raise SystemExit(f"Unsafe artifact_path in claims-to-artifact.csv: {rel}")
        art = REPO_ROOT / rel
        if not art.is_file() or art.stat().st_size == 0:
            raise SystemExit(f"Referenced artifact missing or empty: {rel}")

    # Run 1 real live historical regression case (subset smoke test, not full corpus)
    case = HISTORICAL_REGRESSIONS[0]
    verdict = audit_scientific_pair(
        case_id=case["id"],
        impl_source=case["impl"],
        test_source=case["test"],
        entry_fn_name=case["entry"],
        contract=case["contract"],
        run_mutations=True,
    )
    caught = not bool(verdict.sciverify_passed)
    naive_caught = not bool(verdict.naive_pytest_passed)
    if not caught:
        raise SystemExit(
            f"Smoke regression {case['id']} was unexpectedly NOT caught by SciVerify"
        )

    elapsed = round(time.perf_counter() - t0, 3)
    return {
        "kick_the_tires_passed": True,
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "versions": {
            "numpy": getattr(np, "__version__", "unknown"),
            "matplotlib": getattr(matplotlib, "__version__", "unknown"),
            "pyyaml": getattr(yaml, "__version__", "unknown"),
            "z3": z3.get_version_string(),
            "sciverify": getattr(sciverify, "__version__", "unknown"),
        },
        "baseline_sha256_verified": True,
        "committed_csv_checksums_verified": len(expected_checksums),
        "claims_mapped": len(rows),
        "live_smoke_case": {
            "id": case["id"],
            "ecosystem": case["ecosystem"],
            "caught_by_sciverify": caught,
            "caught_by_naive_test": naive_caught,
            "sciverify_passed": bool(verdict.sciverify_passed),
        },
        "wall_clock_seconds": elapsed,
    }


def main() -> int:
    summary = run_kick_the_tires()
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if summary["kick_the_tires_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
