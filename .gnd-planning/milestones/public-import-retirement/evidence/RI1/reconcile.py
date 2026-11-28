"""Compare F7's historical move multiset and canonical targets to a fresh audit."""

import csv
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
HISTORICAL = Path("docs/assets/refactoring-import-migration.tsv")


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def canonical(table):
    result = {}
    for row in table:
        old, target = row["historical"], row["migration_target"]
        if not old or not target or result.setdefault(old, target) != target:
            raise ValueError(f"missing or conflicting canonical target for {old}")
    return result


def summarize(before, after):
    def contracts(table):
        return Counter(
            (
                r["historical"],
                r["historical_move_target"],
                r["phase"],
                r["identity"],
                r["disposition"],
                r["release"],
            )
            for r in table
        )

    if contracts(before) != contracts(after):
        raise ValueError("historical moves or compatibility contracts differ")
    previous, current = canonical(before), canonical(after)
    return {
        "rows": len(after),
        "distinct_spellings": len(current),
        "identities": dict(Counter(r["identity"] for r in after)),
        "dispositions": dict(Counter(r["disposition"] for r in after)),
        "changed_targets": {
            old: [previous[old], new] for old, new in current.items() if new != previous[old]
        },
        "static_observations": {
            field: sum(r[field] != "—" for r in after)
            for field in ("old_import_or_use", "patch_old", "patch_target")
        },
    }


if __name__ == "__main__":
    print(json.dumps(summarize(rows(HISTORICAL), rows(HERE / "live-imports.tsv")), indent=2))
