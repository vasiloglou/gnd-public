"""Replay all three numeric phases from repository root with a separate arithmetic oracle."""
import hashlib
import json
import platform
import subprocess
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

from ruamel.yaml import YAML

from gnd import api, exact_numbers

runtime_commit = "bc0bb3459f1b83150c9dff5e4a289e6e69e2e8e9"
package_root = Path(exact_numbers.__file__).parent
modules = ["exact_numbers.py", "terms.py", "extensions.py", "semantic_adapter.py",
           "semantic_spec.py", "population.py", "model/_validation.py", "schema/orm-meta.schema.json"]
digests = {}
for module in modules:
    committed = subprocess.check_output(["git", "show", f"{runtime_commit}:src/gnd/{module}"])
    installed = (package_root / module).read_bytes()
    assert committed == installed, module
    digests[module] = hashlib.sha256(installed).hexdigest()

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
assert len(counts) == len(groups) and len(sums) == len(contributions)
assert {Fraction(row["id"]): row["n"] for row in counts} == {key: len(contributions.get(key, set())) for key in groups}
assert {Fraction(row["id"]): Decimal(row["total"]) for row in sums} == {
    key: sum(values, Decimal(0)) for key, values in contributions.items()}
verdicts = result["report"]["verdicts"]
assert len(verdicts) == 1
guard = verdicts[0]
assert (guard["constraint_ref"], guard["constraint_type"], guard["verdict"]) == ("constraints[0]", "guarded", "pass")
with TemporaryDirectory() as tmp:
    path = Path(tmp) / "facts.json"
    # Change every fact-type identifier and reverse declaration order. The schema
    # names each fact reference explicitly, so unrelated textual values are preserved.
    variant = YAML(typ="safe").load(model.read_text())
    names = {fact["id"]: "renamed_" + fact["id"] for fact in variant["fact_types"]}

    def rename_refs(value):
        if isinstance(value, list):
            return [rename_refs(item) for item in value]
        if isinstance(value, dict):
            return {key: names[item] if key == "fact_type" else rename_refs(item)
                    for key, item in value.items()}
        return value

    variant = rename_refs(variant)
    for fact in variant["fact_types"]:
        fact["id"] = names[fact["id"]]
    variant["fact_types"].reverse()
    variant["object_types"].reverse()
    renamed_model = Path(tmp) / "renamed.orm.json"
    renamed_model.write_text(json.dumps(variant))
    renamed = {"population": {**doc["population"], "model": renamed_model.name,
                              "covers": [names[key] for key in doc["population"]["covers"]]},
               "facts": {names[key]: rows for key, rows in doc["facts"].items()}}
    path.write_text(json.dumps(renamed))
    alternate = api.check_with_extensions(renamed_model, path, fact_types=[names[key] for key in heads])
    assert alternate["report"]["exit_code"] == 0
    assert [entry["rows"] for entry in alternate["extensions"]] == [counts, sums]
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

print(json.dumps({"runtime_commit": runtime_commit, "module_sha256": digests,
                  "platform": platform.platform(), "dependencies": {name: version(name) for name in
                      ("pydantic", "ruamel.yaml", "jsonschema")}, "python": platform.python_version(), "gnd": version("get-nick-done"),
                  "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (model, population)},
                  "extensions": result["extensions"], "guarded_tenths": guard["verdict"], "guard_ref": guard["constraint_ref"],
                  "renamed_schema_replay_exit": alternate["report"]["exit_code"], "legacy_number_distinct_tokens_exit": legacy["exit_code"],
                  "reversed_order": "identical", "changed_claim_exit": 1,
                  "without_catalog": [item["status"] for item in missing]}, indent=2))
