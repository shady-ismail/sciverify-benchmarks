# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

# Digest-pinned Python 3.12 clean-room environment for independent CODECHECK execution.
# Zero apt-get calls and 100% SHA-256 hash-pinned Python and SciVerify artifacts.
FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MPLBACKEND=Agg \
    MPLCONFIGDIR=/tmp/matplotlib \
    SOURCE_DATE_EPOCH=1796083200

WORKDIR /workspace

COPY .github/requirements-codecheck.txt /workspace/.github/requirements-codecheck.txt
RUN python3 -m pip install --no-cache-dir --only-binary :all: --require-hashes --no-deps -r /workspace/.github/requirements-codecheck.txt

# Fetch exact SciVerify commit archive, verify its SHA-256 digest, and install offline without git
RUN python3 - <<'PY'
import hashlib, pathlib, tarfile, urllib.request

url = "https://github.com/shady-ismail/sciverify/archive/f169a6742cec00b26b046a4c4b9b9419388f6b75.tar.gz"
expected = "a8f0df2becc64d5cc0c41179e59951404486e360bc686ca1988ab802cb4d81c4"
tar_path = pathlib.Path("/tmp/sciverify.tar.gz")
urllib.request.urlretrieve(url, tar_path)
actual = hashlib.sha256(tar_path.read_bytes()).hexdigest()
if actual != expected:
    raise SystemExit(f"SciVerify tarball SHA-256 mismatch: expected {expected}, got {actual}")
with tarfile.open(tar_path, "r:gz") as tf:
    tf.extractall("/tmp/sciverify_src", filter="data")
tar_path.unlink()
PY
RUN python3 -m pip install --no-cache-dir --only-binary :all: --no-deps --no-build-isolation /tmp/sciverify_src/sciverify-f169a6742cec00b26b046a4c4b9b9419388f6b75 \
    && rm -rf /tmp/sciverify_src

COPY pyproject.toml README.md LICENSE REUSE.toml codecheck.yml claims-to-artifact.csv ARTIFACT_EVALUATION.md CODECHECK.md Makefile flake.nix flake.lock guix.scm reproduce.py /workspace/
COPY corpus/ /workspace/corpus/
COPY outputs/ /workspace/outputs/
COPY scripts/ /workspace/scripts/
COPY tests/ /workspace/tests/
RUN python3 -m pip install --no-cache-dir --only-binary :all: --no-deps --no-build-isolation -e .

RUN useradd --create-home --shell /bin/bash codechecker \
    && chown -R codechecker:codechecker /workspace
USER codechecker

CMD ["python3", "reproduce.py", "--out", "/tmp/ae_outputs", "--check", "outputs/EXPECTED_CHECKSUMS.json"]
