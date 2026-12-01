;; SPDX-FileCopyrightText: 2026 Shady Ismail
;;
;; SPDX-License-Identifier: MIT

;; Experimental declarative GNU Guix manifest for SciVerify-Benchmarks.
;;
;; Status notice (honest disclosure):
;;   This manifest is provided as an experimental reference environment for
;;   GNU Guix users and is NOT executed in GitHub Actions CI. The two
;;   CI-verified clean-room environments tested on every commit are:
;;     1. Digest-pinned OCI Docker container (Dockerfile)
;;     2. Locked Nix flake (flake.nix + flake.lock)
;;
;; Usage (with GNU Guix installed):
;;   guix shell -m guix.scm -- python3 --version
;;   # Install pinned sciverify@f169a6742cec00b26b046a4c4b9b9419388f6b75 into a local venv, then run:
;;   #   make kick-the-tires && make reproduce

(specifications->manifest
  '("python@3.12"
    "python-numpy"
    "python-matplotlib"
    "python-pytest"
    "python-pyyaml"
    "z3"
    "gnu-make"
    "coreutils"))
