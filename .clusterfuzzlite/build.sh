#!/bin/bash -eu
# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

export PYTHONPATH="$SRC/sciverify-benchmarks"
compile_python_fuzzer "$SRC/sciverify-benchmarks/.clusterfuzzlite/fuzz_corpus.py"

if [ -d "$SRC/sciverify-benchmarks/.clusterfuzzlite/corpus" ]; then
  zip -j "$OUT/fuzz_corpus_seed_corpus.zip" "$SRC/sciverify-benchmarks/.clusterfuzzlite/corpus"/*
fi
