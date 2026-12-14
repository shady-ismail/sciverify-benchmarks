# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

"""Deterministic CODECHECK v2.0 reproduction runner for SciVerify-Benchmarks."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import platform
import sys
import tempfile
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import sciverify
from corpus.historical_regressions_v1 import (
    evaluate_track_a,
    evaluate_track_b_wild_functions,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
BASELINE_PATH = REPO_ROOT / "corpus" / "baseline_py312_results.json"


def _validate_cli_path(raw_path: str | Path, *, label: str = "path") -> Path:
    raw_str = str(raw_path)
    if "\x00" in raw_str:
        raise ValueError(f"Invalid {label}: null byte is not allowed.")
    candidate = Path(raw_str)
    if ".." in candidate.parts:
        raise ValueError(f"Invalid {label}: parent traversal '..' is not allowed.")
    resolved = candidate.resolve(strict=False)
    cwd_base = Path.cwd().resolve()
    repo_base = REPO_ROOT.resolve()
    tmp_base = Path(tempfile.gettempdir()).resolve()
    sys_tmp_base = Path("/tmp").resolve()
    if not (
        resolved.is_relative_to(cwd_base)
        or resolved.is_relative_to(repo_base)
        or resolved.is_relative_to(tmp_base)
        or resolved.is_relative_to(sys_tmp_base)
    ):
        raise ValueError(
            f"Invalid {label}: {resolved} must be within the working directory, repository, or temp directory."
        )
    return resolved


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_csv(path: Path, fieldnames: List[str], rows: List[Dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _check_track_a_parity(
    live: Dict[str, Any], baseline: Dict[str, Any]
) -> Dict[str, Any]:
    base_cases = {c["id"]: c for c in baseline["cases"]}
    mismatches: List[Dict[str, Any]] = []
    for c in live["cases"]:
        b = base_cases.get(c["id"])
        if b is None:
            mismatches.append({"id": c["id"], "reason": "missing_in_baseline"})
            continue
        for key in ("naive_unit_test_caught", "sciverify_caught", "defect_code"):
            if c[key] != b[key]:
                mismatches.append(
                    {"id": c["id"], "field": key, "live": c[key], "baseline": b[key]}
                )
    return {
        "total_cases": live["total_historical_cases"],
        "matched_cases": live["total_historical_cases"] - len({m["id"] for m in mismatches}),
        "identical_to_recorded_baseline": len(mismatches) == 0
        and live["sciverify_caught"] == baseline["sciverify_caught"]
        and live["naive_unit_test_caught"] == baseline["naive_unit_test_caught"],
        "mismatches": mismatches,
    }


def _render_fig1_track_a(
    family_rows: List[Dict[str, Any]],
    live_track_a: Dict[str, Any],
    out_pdf: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(8.6, 4.4), dpi=300)
    labels = [r["ecosystem"] for r in family_rows]
    totals = [int(r["total_cases"]) for r in family_rows]
    naive = [int(r["naive_caught"]) for r in family_rows]
    sv = [int(r["sciverify_caught"]) for r in family_rows]

    y = np.arange(len(labels))
    h = 0.27

    ax.barh(y + h, totals, height=h, color="#CBD5E1", edgecolor="#64748B", label="Total historical bugs")
    ax.barh(y, sv, height=h, color="#0F766E", label=f"SciVerify caught ({live_track_a['sciverify_caught']}/{live_track_a['total_historical_cases']}, {live_track_a['sciverify_caught_pct']}%)")
    ax.barh(y - h, naive, height=h, color="#B45309", label=f"Naive unit tests ({live_track_a['naive_unit_test_caught']}/{live_track_a['total_historical_cases']}, {live_track_a['naive_unit_test_caught_pct']}%)")

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.5, family="DejaVu Sans")
    ax.invert_yaxis()
    ax.set_xlabel("Historical Regression Cases (Count)", fontsize=9.2, family="DejaVu Sans", color="#0F172A")
    ax.set_title(
        "Track A: Detection Across 18 Historical Scientific Python Regressions",
        fontsize=10.8,
        fontweight="bold",
        color="#1B365D",
        pad=10,
        family="DejaVu Sans",
    )
    ax.set_xlim(0, max(totals) + 1.2)
    ax.xaxis.set_major_locator(plt.MaxNLocator(integer=True))
    ax.grid(axis="x", linestyle="--", alpha=0.45, color="#94A3B8")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.0)

    plt.tight_layout()
    fig.savefig(
        out_pdf,
        format="pdf",
        bbox_inches="tight",
        metadata={"CreationDate": None, "Title": "Track A Historical Regression Detection"},
    )
    plt.close(fig)


def _render_fig2_track_b(track_b: Dict[str, Any], out_pdf: Path) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 4.1), dpi=300)

    # Panel A: Scope transparency across 160 unmodified wild callables
    ub = track_b["unsupported_breakdown"]
    cats = [
        "Supported\n(single-array)",
        "Skipped:\nmulti-arg / stateful",
        "Skipped:\ndomain constraint",
    ]
    vals = [
        int(track_b["supported_single_array_callables"]),
        int(ub["multi_arg_stateful_or_non_array_signature"]),
        int(ub["domain_value_constraint"]),
    ]
    colors = ["#0F766E", "#94A3B8", "#CBD5E1"]
    bars1 = ax1.bar(cats, vals, color=colors, edgecolor="#334155", linewidth=0.8, width=0.58)
    for b, v in zip(bars1, vals):
        ax1.text(b.get_x() + b.get_width() / 2, v + 2.0, f"{v}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#0F172A")
    ax1.set_ylim(0, max(vals) + 16)
    ax1.set_ylabel("Unmodified Callables (n = 160)", fontsize=8.8, family="DejaVu Sans")
    ax1.set_title("A. Explicit Scope Boundaries", fontsize=9.8, fontweight="bold", color="#1B365D", family="DejaVu Sans")
    ax1.tick_params(axis="x", labelsize=7.6)
    ax1.grid(axis="y", linestyle="--", alpha=0.4, color="#94A3B8")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel B: False-positive rate reduction on 55 supported callables
    modes = ["Uncalibrated\nHeuristic", "Declared\nScientificContract"]
    fprs = [
        float(track_b["uncalibrated_false_positive_rate_pct"]),
        float(track_b["contract_declared_false_positive_rate_pct"]),
    ]
    counts = [
        f"{track_b['uncalibrated_false_positives']}/{track_b['supported_single_array_callables']}\n({fprs[0]:.2f}%)",
        f"{track_b['contract_declared_false_positives']}/{track_b['supported_single_array_callables']}\n({fprs[1]:.2f}%)",
    ]
    bars2 = ax2.bar(modes, fprs, color=["#B45309", "#1B365D"], edgecolor="#0F172A", linewidth=0.8, width=0.48)
    for b, lbl, v in zip(bars2, counts, fprs):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.55, lbl, ha="center", va="bottom", fontsize=8.3, fontweight="bold", color="#0F172A")
    ax2.set_ylim(0, max(fprs) + 4.2)
    ax2.set_ylabel("False-Positive Rate (%)", fontsize=8.8, family="DejaVu Sans")
    ax2.set_title("B. Wild Audit False-Positive Reduction", fontsize=9.8, fontweight="bold", color="#1B365D", family="DejaVu Sans")
    ax2.tick_params(axis="x", labelsize=8.2)
    ax2.grid(axis="y", linestyle="--", alpha=0.4, color="#94A3B8")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.suptitle(
        f"Track B: Unmodified Wild Scientific Libraries (160 callables; median latency {track_b['median_audit_latency_ms']} ms)",
        fontsize=10.5,
        fontweight="bold",
        color="#1B365D",
        y=1.01,
        family="DejaVu Sans",
    )
    plt.tight_layout()
    fig.savefig(
        out_pdf,
        format="pdf",
        bbox_inches="tight",
        metadata={"CreationDate": None, "Title": "Track B Wild Library Audit"},
    )
    plt.close(fig)


def reproduce(
    out_dir: Path,
    run_wild: bool = False,
    check_path: Path | None = None,
    write_checksums: Path | None = None,
) -> Dict[str, Any]:
    os.environ.setdefault("SOURCE_DATE_EPOCH", "1796083200")
    out_dir = _validate_cli_path(out_dir, label="out_dir")
    if check_path is not None:
        check_path = _validate_cli_path(check_path, label="check_path")
    if write_checksums is not None:
        write_checksums = _validate_cli_path(write_checksums, label="write_checksums")
    out_dir.mkdir(parents=True, exist_ok=True)
    t_start = time.perf_counter()

    baseline_full = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))
    baseline_a = baseline_full["track_a_historical_regressions"]

    # 1. Execute Track A dynamically via live SciVerify engine
    live_a = evaluate_track_a()
    parity = _check_track_a_parity(live_a, baseline_a)

    # 2. Track B: archived Python 3.12 baseline by default, or live rerun if --run-wild
    if run_wild:
        track_b = evaluate_track_b_wild_functions()
        track_b_source = "live_execution"
    else:
        track_b = baseline_full["track_b_unmodified_wild_libraries"]
        track_b_source = "archived_py312_baseline"

    # 3. Write deterministic Table 1: all 18 Track A historical cases (without wall-clock latency jitter)
    t1_rows: List[Dict[str, Any]] = []
    base_map = {c["id"]: c for c in baseline_a["cases"]}
    for c in live_a["cases"]:
        b = base_map[c["id"]]
        t1_rows.append(
            {
                "id": c["id"],
                "ecosystem": c["ecosystem"],
                "bug_class": c["bug_class"],
                "naive_unit_test_caught": str(c["naive_unit_test_caught"]),
                "sciverify_caught": str(c["sciverify_caught"]),
                "defect_code": c["defect_code"],
                "matches_archived_baseline": str(
                    c["naive_unit_test_caught"] == b["naive_unit_test_caught"]
                    and c["sciverify_caught"] == b["sciverify_caught"]
                    and c["defect_code"] == b["defect_code"]
                ),
            }
        )
    t1_path = out_dir / "table1_track_a_regressions.csv"
    _write_csv(
        t1_path,
        [
            "id",
            "ecosystem",
            "bug_class",
            "naive_unit_test_caught",
            "sciverify_caught",
            "defect_code",
            "matches_archived_baseline",
        ],
        t1_rows,
    )

    # 4. Write deterministic Table 2: Track A grouped by ecosystem
    grouped: Dict[str, Dict[str, int]] = defaultdict(lambda: {"total": 0, "naive": 0, "sv": 0})
    for c in live_a["cases"]:
        eco = c["ecosystem"].split(".")[0].split(" /")[0].strip()
        grouped[eco]["total"] += 1
        if c["naive_unit_test_caught"]:
            grouped[eco]["naive"] += 1
        if c["sciverify_caught"]:
            grouped[eco]["sv"] += 1

    t2_rows: List[Dict[str, Any]] = []
    for eco in sorted(grouped.keys()):
        g = grouped[eco]
        t2_rows.append(
            {
                "ecosystem": eco,
                "total_cases": g["total"],
                "naive_caught": g["naive"],
                "sciverify_caught": g["sv"],
                "sciverify_missed": g["total"] - g["sv"],
                "sciverify_catch_pct": f"{100.0 * g['sv'] / g['total']:.1f}",
            }
        )
    t2_path = out_dir / "table2_track_a_by_family.csv"
    _write_csv(
        t2_path,
        [
            "ecosystem",
            "total_cases",
            "naive_caught",
            "sciverify_caught",
            "sciverify_missed",
            "sciverify_catch_pct",
        ],
        t2_rows,
    )

    # 5. Write deterministic Table 3: Track B wild library summary
    ub = track_b["unsupported_breakdown"]
    t3_rows = [
        {"metric": "total_wild_callables_inspected", "value": str(track_b["total_wild_callables_inspected"])},
        {"metric": "supported_single_array_callables", "value": str(track_b["supported_single_array_callables"])},
        {"metric": "supported_pct", "value": f"{track_b['supported_pct']:.1f}"},
        {"metric": "unsupported_skipped_callables", "value": str(track_b["unsupported_skipped_callables"])},
        {"metric": "unsupported_multi_arg_or_stateful", "value": str(ub["multi_arg_stateful_or_non_array_signature"])},
        {"metric": "unsupported_domain_constraint", "value": str(ub["domain_value_constraint"])},
        {"metric": "uncalibrated_false_positives", "value": str(track_b["uncalibrated_false_positives"])},
        {"metric": "uncalibrated_false_positive_rate_pct", "value": f"{track_b['uncalibrated_false_positive_rate_pct']:.2f}"},
        {"metric": "contract_declared_false_positives", "value": str(track_b["contract_declared_false_positives"])},
        {"metric": "contract_declared_false_positive_rate_pct", "value": f"{track_b['contract_declared_false_positive_rate_pct']:.2f}"},
        {"metric": "median_audit_latency_ms", "value": f"{track_b['median_audit_latency_ms']:.2f}"},
        {"metric": "p95_audit_latency_ms", "value": f"{track_b['p95_audit_latency_ms']:.2f}"},
        {"metric": "track_b_source", "value": track_b_source},
    ]
    t3_path = out_dir / "table3_track_b_wild_summary.csv"
    _write_csv(t3_path, ["metric", "value"], t3_rows)

    # 6. Render publication-ready vector PDF figures
    fig1_path = out_dir / "fig1_track_a_detection.pdf"
    fig2_path = out_dir / "fig2_track_b_wild_audit.pdf"
    _render_fig1_track_a(t2_rows, live_a, fig1_path)
    _render_fig2_track_b(track_b, fig2_path)

    # 7. Deterministic SHA-256 verification of CSV tables & report generation
    deterministic_checksums = {
        "table1_track_a_regressions.csv": _sha256_file(t1_path),
        "table2_track_a_by_family.csv": _sha256_file(t2_path),
        "table3_track_b_wild_summary.csv": _sha256_file(t3_path),
    }

    checksum_match = True
    checksum_diffs: Dict[str, Any] = {}
    if write_checksums is not None:
        write_checksums.write_text(
            json.dumps(deterministic_checksums, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    if check_path is not None:
        expected = json.loads(check_path.read_text(encoding="utf-8"))
        for fname, exp_hash in expected.items():
            got_hash = deterministic_checksums.get(fname)
            if got_hash != exp_hash:
                checksum_match = False
                checksum_diffs[fname] = {"expected": exp_hash, "actual": got_hash}

    elapsed_s = round(time.perf_counter() - t_start, 3)
    report = {
        "codecheck_spec_version": "https://codecheck.org.uk/spec/config/2.0/",
        "corpus_version": "0.3.1",
        "sciverify_version": getattr(sciverify, "__version__", "unknown"),
        "python_runtime": sys.version.split()[0],
        "numpy_version": np.__version__,
        "platform": platform.platform(),
        "wall_clock_seconds": elapsed_s,
        "track_a_summary": {
            "total_historical_cases": live_a["total_historical_cases"],
            "naive_unit_test_caught": live_a["naive_unit_test_caught"],
            "naive_unit_test_caught_pct": live_a["naive_unit_test_caught_pct"],
            "sciverify_caught": live_a["sciverify_caught"],
            "sciverify_caught_pct": live_a["sciverify_caught_pct"],
            "sciverify_missed": live_a["sciverify_missed"],
        },
        "track_a_baseline_parity": parity,
        "track_b_source": track_b_source,
        "archived_baseline_sha256": baseline_full["reproducibility_sha256"],
        "deterministic_table_sha256": deterministic_checksums,
        "checksum_verification_passed": checksum_match,
        "checksum_diffs": checksum_diffs,
        "identical_to_recorded_baseline": bool(
            parity["identical_to_recorded_baseline"] and checksum_match
        ),
        "figures_generated": [
            {"file": "fig1_track_a_detection.pdf", "bytes": fig1_path.stat().st_size},
            {"file": "fig2_track_b_wild_audit.pdf", "bytes": fig2_path.stat().st_size},
        ],
    }

    rep_path = out_dir / "reproduction_report.json"
    rep_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="reproduce",
        description="Reproduce SciVerify-Benchmarks Track A tables, figures, and SHA-256 verification.",
    )
    parser.add_argument("--out", type=Path, default=REPO_ROOT / "outputs", help="Output directory.")
    parser.add_argument(
        "--run-wild",
        action="store_true",
        help="Also rerun Track B live against installed scipy/astropy/lifelines/emcee/pyod.",
    )
    parser.add_argument(
        "--check",
        type=Path,
        default=None,
        help="Compare regenerated table SHA-256 checksums against an EXPECTED_CHECKSUMS.json file.",
    )
    parser.add_argument(
        "--write-checksums",
        type=Path,
        default=None,
        help="Write regenerated table SHA-256 checksums to the given JSON path.",
    )
    args = parser.parse_args(argv)
    out_dir = _validate_cli_path(args.out, label="out")
    check_path = _validate_cli_path(args.check, label="check") if args.check is not None else None
    write_checksums = (
        _validate_cli_path(args.write_checksums, label="write_checksums")
        if args.write_checksums is not None
        else None
    )
    report = reproduce(
        out_dir=out_dir,
        run_wild=args.run_wild,
        check_path=check_path,
        write_checksums=write_checksums,
    )
    print(json.dumps({
        "identical_to_recorded_baseline": report["identical_to_recorded_baseline"],
        "track_a_caught": f"{report['track_a_summary']['sciverify_caught']}/{report['track_a_summary']['total_historical_cases']}",
        "track_a_naive": f"{report['track_a_summary']['naive_unit_test_caught']}/{report['track_a_summary']['total_historical_cases']}",
        "checksum_verification_passed": report["checksum_verification_passed"],
        "wall_clock_seconds": report["wall_clock_seconds"],
    }, indent=2))
    return 0 if report["identical_to_recorded_baseline"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
