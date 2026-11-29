"""Build the 0.7.0 public migration table from RI1 and the RI2 owner decision.

Run from the repository root. Use the tagged v0.6.0 tree for its published table.
The archived F7 generator belongs to the historical revision it measured.
"""
import csv
import importlib
import json
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
F7 = HERE.parents[2] / "refactoring-followups/evidence/F7/audit.py"
OUTPUT = Path("docs/assets/refactoring-import-migration-0.7.0.tsv")


def require_absent(path):
    module, _, member = path.rpartition(".")
    assert not hasattr(importlib.import_module(module), member), path


def main():
    audit = runpy.run_path(str(F7))
    resolve = audit["resolve"]
    exports = json.loads((HERE / "checker-exports.json").read_bytes())
    retired = {f"gnd.checker.{member}": target for member, target in exports.items()}
    with (HERE.parent / "RI1/live-imports.tsv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    keys = {row[key] for row in rows for key in ("historical", "migration_target")}
    uses, patches = audit["usage"](keys)
    seen = set()
    for row in rows:
        old, target = row["historical"], row["migration_target"]
        if old in retired:
            assert retired[old] == target, old
            require_absent(old)
            assert resolve(row["historical_move_target"]) is resolve(target), old
            row.update(identity="absent from facade", disposition="retired (RI2, #297)", release="0.7.0")
            seen.add(old)
        elif row["identity"] == "absent":
            require_absent(old)
            require_absent(row["historical_move_target"])
        elif row["identity"].startswith("bound "):
            audit["bound_rule"](old, target, f"({row['identity']})")
        else:
            assert row["identity"] == "same object"
            assert resolve(old) is resolve(row["historical_move_target"]) is resolve(target), old
        if row["disposition"] == "retain":
            row["release"] = "retained in 0.7.0"
        row["old_import_or_use"] = " ".join(sorted(uses[old])) or "—"
        row["patch_old"] = " ".join(sorted(patches[old])) or "—"
        row["patch_target"] = " ".join(sorted(patches[target])) or "—"
    assert seen == retired.keys()
    with OUTPUT.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, rows[0].keys(), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
