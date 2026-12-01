# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

import csv
import io
import json
import sys
import atheris

_EXPECTED_ERRORS = (ValueError, TypeError, KeyError, csv.Error, UnicodeError)


def _validate_manifest_payload(raw_json: str) -> None:
    obj = json.loads(raw_json)
    if not isinstance(obj, dict):
        return
    sha = obj.get("reproducibility_sha256")
    if isinstance(sha, str) and len(sha) == 64:
        int(sha, 16)
    records = obj.get("cases") or obj.get("results")
    if isinstance(records, list):
        for item in records[:32]:
            if isinstance(item, dict):
                _ = str(item.get("case_id", ""))[:64]


def _validate_claims_csv(raw_csv: str) -> None:
    reader = csv.DictReader(io.StringIO(raw_csv))
    for i, row in enumerate(reader):
        if i >= 32:
            break
        if isinstance(row, dict):
            _ = (row.get("claim_id") or "")[:32]
            _ = (row.get("artifact_path") or "")[:128]


def TestOneInput(data: bytes) -> None:
    fdp = atheris.FuzzedDataProvider(data)
    raw_json = fdp.ConsumeUnicodeNoSurrogates(1024)
    raw_csv = fdp.ConsumeUnicodeNoSurrogates(1024)
    try:
        _validate_manifest_payload(raw_json)
    except _EXPECTED_ERRORS:
        pass
    try:
        _validate_claims_csv(raw_csv)
    except _EXPECTED_ERRORS:
        pass


def main() -> None:
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
