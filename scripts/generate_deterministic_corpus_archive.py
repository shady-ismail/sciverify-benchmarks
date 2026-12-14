# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT
"""Deterministic benchmark corpus tarball and CycloneDX 1.5 SBOM builder."""

from __future__ import annotations

import datetime as dt
import gzip
import hashlib
import io
import json
import os
import sys
import tarfile
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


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


def _validate_version(raw_version: str) -> str:
    if not raw_version or "\x00" in raw_version or "/" in raw_version or "\\" in raw_version or ".." in raw_version:
        raise ValueError(f"Invalid version string: {raw_version!r}")
    return raw_version


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_deterministic_corpus(repo_root: Path, out_dir: Path, version: str, epoch: int) -> None:
    repo_root = _validate_cli_path(repo_root, label="repo_root")
    out_dir = _validate_cli_path(out_dir, label="out_dir")
    version = _validate_version(version)
    out_dir.mkdir(parents=True, exist_ok=True)
    corpus_files = sorted(
        p for p in repo_root.rglob("*")
        if p.is_file()
        and p.resolve().is_relative_to(repo_root)
        and ".git" not in p.parts
        and "dist" not in p.parts
        and "__pycache__" not in p.parts
        and p.suffix in {".csv", ".json", ".yml", ".yaml", ".toml", ".py", ".md"}
    )

    tar_buf = io.BytesIO()
    with tarfile.open(fileobj=tar_buf, mode="w", format=tarfile.PAX_FORMAT) as tf:
        for path in corpus_files:
            rel = path.relative_to(repo_root).as_posix()
            raw = path.read_bytes()
            ti = tarfile.TarInfo(name=f"sciverify-benchmarks-{version}/{rel}")
            ti.size = len(raw)
            ti.mtime = epoch
            ti.uid = 0
            ti.gid = 0
            ti.uname = "root"
            ti.gname = "root"
            ti.mode = 0o644
            tf.addfile(ti, io.BytesIO(raw))

    gz_path = (out_dir / f"sciverify-benchmarks-corpus-{version}.tar.gz").resolve(strict=False)
    if not gz_path.is_relative_to(out_dir):
        raise ValueError(f"Invalid archive path: {gz_path}")
    with gz_path.open("wb") as raw_fh:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw_fh, mtime=0) as gz:
            gz.write(tar_buf.getvalue())

    gz_digest = sha256_bytes(gz_path.read_bytes())
    ts = dt.datetime.fromtimestamp(epoch, tz=dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    serial_seed = sha256_bytes(f"sciverify-benchmarks:{version}:{epoch}:{gz_digest}".encode("utf-8"))
    uuid_det = f"{serial_seed[0:8]}-{serial_seed[8:12]}-5{serial_seed[13:16]}-8{serial_seed[17:20]}-{serial_seed[20:32]}"

    components = [
        {
            "type": "file",
            "bom-ref": f"archive:{gz_path.name}",
            "name": gz_path.name,
            "version": version,
            "hashes": [{"alg": "SHA-256", "content": gz_digest}],
            "licenses": [{"license": {"id": "MIT"}}],
        }
    ]
    for path in corpus_files:
        rel = path.relative_to(repo_root).as_posix()
        components.append({
            "type": "file",
            "bom-ref": f"corpus:{rel}",
            "name": rel,
            "hashes": [{"alg": "SHA-256", "content": sha256_bytes(path.read_bytes())}],
        })

    sbom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "serialNumber": f"urn:uuid:{uuid_det}",
        "version": 1,
        "metadata": {
            "timestamp": ts,
            "component": {
                "type": "data",
                "bom-ref": "root:sciverify-benchmarks",
                "name": "sciverify-benchmarks",
                "version": version,
                "licenses": [{"license": {"id": "MIT"}}],
                "externalReferences": [{"type": "vcs", "url": "https://github.com/shady-ismail/sciverify-benchmarks"}],
            },
        },
        "components": components,
    }
    sbom_path = (out_dir / "sbom.cdx.json").resolve(strict=False)
    if not sbom_path.is_relative_to(out_dir):
        raise ValueError(f"Invalid SBOM path: {sbom_path}")
    sbom_path.write_text(
        json.dumps(sbom, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
    )


def main(argv: list[str]) -> int:
    if len(argv) != 4:
        sys.stderr.write("Usage: generate_deterministic_corpus_archive.py <repo_root> <out_dir> <version>\n")
        return 2
    epoch = int(os.environ.get("SOURCE_DATE_EPOCH", "0"))
    if epoch <= 0:
        sys.stderr.write("SOURCE_DATE_EPOCH must be set to a positive integer commit timestamp.\n")
        return 2
    try:
        repo_root = _validate_cli_path(argv[1], label="repo_root")
        out_dir = _validate_cli_path(argv[2], label="out_dir")
        version = _validate_version(argv[3])
    except ValueError as exc:
        sys.stderr.write(f"{exc}\n")
        return 2
    build_deterministic_corpus(repo_root, out_dir, version, epoch)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
