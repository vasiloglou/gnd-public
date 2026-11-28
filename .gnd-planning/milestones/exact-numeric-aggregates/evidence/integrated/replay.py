"""Replay all three numeric phases from repository root with a separate arithmetic oracle."""
import hashlib
import json
import platform
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

from gnd import api

root = Path("tests/fixtures/exact-numeric")
model, population = root / "integrated.orm.yaml", root / "integrated.json"
heads = ["reading_count", "reading_sum"]
doc = json.loads(population.read_bytes())
groups = {Fraction(row["id"]) for row in doc["facts"]["catalogue"]}
contributions = defaultdict(set)
for row in doc["facts"]["sample"]:
    contributions[Fraction(row["id"])].add(Decimal(row["value"]))

legacy = api.check(root / "legacy-decimal.orm.yaml", root / "legacy-tokens.json")
assert legacy["exit_code"] == 1
result = api.check_with_extensions(model, population, fact_types=heads)
assert result["report"]["exit_code"] == 0, result["report"]
assert all(row["status"] == "complete" for row in result["extensions"])
counts, sums = [row["rows"] for row in result["extensions"]]
assert {Fraction(row["id"]): row["n"] for row in counts} == {key: len(contributions.get(key, set())) for key in groups}
assert {Fraction(row["id"]): Decimal(row["total"]) for row in sums} == {
    key: sum(values, Decimal(0)) for key, values in contributions.items()}
assert {item["verdict"] for item in result["report"]["verdicts"]} == {"pass"}
with TemporaryDirectory() as tmp:
    path = Path(tmp) / "facts.json"
    for rows in doc["facts"].values():
        rows.reverse()
    path.write_text(json.dumps(doc))
    reverse = api.check_with_extensions(model, path, fact_types=heads)
    assert reverse["extensions"] == result["extensions"]
    doc["facts"]["reading_count"][0]["n"] += 1
    path.write_text(json.dumps(doc))
    assert api.check(model, path)["exit_code"] == 1
    doc["population"]["covers"].remove("catalogue")
    del doc["facts"]["catalogue"]
    path.write_text(json.dumps(doc))
    missing = api.check_with_extensions(model, path, fact_types=heads)["extensions"]
    assert [item["status"] for item in missing] == ["unavailable", "complete"]

print(json.dumps({"python": platform.python_version(), "gnd": version("get-nick-done"),
                  "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (model, population)},
                  "extensions": result["extensions"], "guarded_tenths": "pass", "legacy_number_distinct_tokens_exit": legacy["exit_code"],
                  "reversed_order": "identical", "changed_claim_exit": 1,
                  "without_catalog": [item["status"] for item in missing]}, indent=2))
