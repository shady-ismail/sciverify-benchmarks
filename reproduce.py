#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

"""Top-level CODECHECK reproduction entry point for SciVerify-Benchmarks."""

import sys

from corpus.reproduce import main

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
