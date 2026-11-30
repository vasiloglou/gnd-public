"""0.7.0 retires checker façade spellings while preserving their actual objects."""
import csv
import json
from pathlib import Path
from pkgutil import resolve_name

import pytest

from gnd import checker
from gnd.checker import _core

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / ".gnd-planning/milestones/public-import-retirement/evidence"
EXPORTS = json.loads((EVIDENCE / "RI2/checker-exports.json").read_text())


@pytest.mark.parametrize("name,target", EXPORTS.items())
def test_only_the_facade_export_is_retired(name, target):
    assert not hasattr(checker, name)
    assert name.isidentifier()
    with pytest.raises(ImportError):
        exec(f"from gnd.checker import {name}", {})  # noqa: S102 -- exercise Python's from-import opcode
    assert getattr(_core, name) is resolve_name(target)


def test_release_table_preserves_every_historical_move():
    def read(path):
        with path.open(encoding="utf-8", newline="") as stream:
            return list(csv.DictReader(stream, delimiter="\t"))

    before = read(EVIDENCE / "RI1/live-imports.tsv")
    after = read(ROOT / "docs/assets/refactoring-import-migration-0.7.0.tsv")
    assert len(before) == len(after) == 1373
    removals = {f"gnd.checker.{name}" for name in EXPORTS}
    assert len(removals) == 17
    changed = set()
    for old, row in zip(before, after, strict=True):
        for field in ("historical", "historical_move_target", "phase", "migration_target"):
            assert old[field] == row[field]
        name = row["historical"]
        if name in removals:
            changed.add(name)
            assert row["migration_target"] == EXPORTS[name.rsplit(".", 1)[1]]
            assert (row["identity"], row["disposition"], row["release"]) == (
                "absent from facade", "retired (RI2, #297)", "0.7.0"
            )
        else:
            assert row["identity"] == old["identity"]
            assert row["disposition"] == old["disposition"]
    assert changed == removals
