"""Check the public NI3 record against answers derived from the four authored files."""
import hashlib
import json
from pathlib import Path
import sys


def check(record_file, model_file):
    expected = json.loads(Path(__file__).with_name("expected.json").read_bytes())
    record = json.loads(record_file.read_bytes())
    assert record["format"] == expected["format"]
    assert record["root_sha256"] == expected["root_sha256"]
    assert record["flat_model_sha256"] == hashlib.sha256(model_file.read_bytes()).hexdigest()
    assert len(record["includes"]) == len(expected["includes"])
    for actual, edge in zip(record["includes"], expected["includes"], strict=True):
        assert {key: actual[key] for key in edge} == edge
    origins = {row["element_id"]: row for row in record["origins"]}
    for identifier, fields in expected["attachment_origins"].items():
        assert {key: origins[identifier][key] for key in fields} == fields
    print("3 edge identities and 3 attachment owners verified")


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))
