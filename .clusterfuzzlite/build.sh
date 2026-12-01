#!/bin/bash -eu
# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

export PYTHONPATH="$SRC/sciverify-benchmarks"
compile_python_fuzzer "$SRC/sciverify-benchmarks/.clusterfuzzlite/fuzz_corpus.py"
