# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

PYTHON ?= python3
DOCKER ?= docker
NIX ?= nix
IMAGE_TAG ?= sciverify-benchmarks:ae-v2.1
OUT_DIR ?= ae_outputs

export PYTHONDONTWRITEBYTECODE := 1
export PYTHONUNBUFFERED := 1
export MPLBACKEND := Agg
export MPLCONFIGDIR ?= /tmp/sciverify-mpl
export SOURCE_DATE_EPOCH ?= 1796083200

.PHONY: help kick-the-tires reproduce verify-checksums test \
        docker-build docker-kick-the-tires docker-reproduce docker-test \
        nix-check nix-kick-the-tires nix-reproduce nix-test clean

help:
	@echo "SciVerify-Benchmarks — ACM Artifact Evaluation v2.1 Targets"
	@echo "  make kick-the-tires        Fast smoke check (< 10s, 1 live regression + integrity)"
	@echo "  make reproduce             Full Track A reproduction + exact CSV SHA-256 check"
	@echo "  make verify-checksums      Verify committed outputs/ against EXPECTED_CHECKSUMS.json"
	@echo "  make test                  Run pytest integrity & reproduction test suite"
	@echo "  make docker-build          Build digest-pinned OCI clean-room image"
	@echo "  make docker-kick-the-tires Run kick-the-tires inside read-only Docker container"
	@echo "  make docker-reproduce      Run full reproduction inside read-only Docker container"
	@echo "  make docker-test           Run pytest suite inside read-only Docker container"
	@echo "  make nix-check             Run deterministic Nix flake checks"
	@echo "  make nix-kick-the-tires    Run kick-the-tires via locked Nix flake"
	@echo "  make nix-reproduce         Run full reproduction via locked Nix flake"
	@echo "  make nix-test              Run pytest suite via locked Nix flake"
	@echo "  make clean                 Remove generated $(OUT_DIR) directory"

kick-the-tires:
	$(PYTHON) scripts/ae_kick_the_tires.py

reproduce:
	$(PYTHON) reproduce.py --out "$(OUT_DIR)" --check outputs/EXPECTED_CHECKSUMS.json

verify-checksums:
	$(PYTHON) -c "import hashlib, json, pathlib, sys; exp=json.loads(pathlib.Path('outputs/EXPECTED_CHECKSUMS.json').read_text(encoding='utf-8')); bad=[k for k,v in exp.items() if hashlib.sha256((pathlib.Path('outputs')/k).read_bytes()).hexdigest()!=v]; sys.exit(f'Checksum mismatch: {bad}') if bad else print(f'OK: {len(exp)} committed CSV checksums verified')"

test:
	$(PYTHON) -m pytest -v

docker-build:
	$(DOCKER) build --no-cache -t "$(IMAGE_TAG)" .

docker-kick-the-tires:
	$(DOCKER) run --rm --read-only --tmpfs /tmp:rw,size=256m "$(IMAGE_TAG)" \
		python3 scripts/ae_kick_the_tires.py

docker-reproduce:
	$(DOCKER) run --rm --read-only --tmpfs /tmp:rw,size=256m "$(IMAGE_TAG)" \
		python3 reproduce.py --out /tmp/ae_outputs --check outputs/EXPECTED_CHECKSUMS.json

docker-test:
	$(DOCKER) run --rm --read-only --tmpfs /tmp:rw,size=256m "$(IMAGE_TAG)" \
		python3 -m pytest -v -o cache_dir=/tmp/pytest_cache

nix-check:
	$(NIX) flake check --no-update-lock-file

nix-kick-the-tires:
	$(NIX) run --no-update-lock-file .#kick-the-tires

nix-reproduce:
	$(NIX) run --no-update-lock-file .#reproduce

nix-test:
	$(NIX) run --no-update-lock-file .#test

clean:
	rm -rf "$(OUT_DIR)"
