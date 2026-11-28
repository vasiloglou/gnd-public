"""Supplementary native boundaries on the exact-numeric integration model."""
import json
from dataclasses import asdict
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

from ruamel.yaml import YAML

from gnd import api, checker
from gnd.model import load_model
from gnd.population import load_population
from gnd.terms import evaluate_term

fixture = Path("tests/fixtures/exact-numeric")
model_path = fixture / "integrated.orm.yaml"
model = load_model(model_path)
doc = json.loads((fixture / "integrated.json").read_bytes())
report = {}
with TemporaryDirectory() as tmp:
    pop = Path(tmp) / "facts.json"
    for count in (10_000, 10_001):
        doc["facts"]["catalogue"] = [{"id": "1/2"}] * count
        doc["facts"]["reading_count"] = [{"id": "1/2", "n": 2}]
        pop.write_text(json.dumps(doc))
        population = load_population(pop, model=model)
        item = api.check_with_extensions(model, population, fact_types=["reading_count"])["extensions"][0]
        work = checker.structured_extension_view(model, population).work
        report[str(count)] = {"status": item["status"], "work": asdict(work)}
        assert item.get("rows") == (doc["facts"]["reading_count"] if count == 10_000 else None)
    raw = YAML(typ="safe").load(model_path.read_text())
    raw["fact_types"][2]["derivation_rule"]["aggregate"]["fn"] = "sum"
    invalid_model = Path(tmp) / "invalid.orm.json"
    invalid_model.write_text(json.dumps(raw))
    invalid = api.validate(invalid_model)
    report["domain_on_sum"] = sorted({i["rule_id"] for i in invalid["issues"]})
    assert invalid["exit_code"] == 3 and "semantic:aggregate-shape" in report["domain_on_sum"]

for n in (1024, 1025):
    result = evaluate_term({"decimal": "1" * n}, {})
    report[f"decimal_chars_{n}"] = result.available
    assert result.available == (n == 1024)
number = evaluate_term({"fn": "to_binary64", "args": [{"rational": "1/3"}]}, {})
assert number.available and number.value.hex() == float(Fraction(1, 3)).hex()
report["binary64_third"] = number.value.hex()
print(json.dumps(report, indent=2))
