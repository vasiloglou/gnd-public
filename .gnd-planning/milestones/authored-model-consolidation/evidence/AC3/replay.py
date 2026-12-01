"""Run from repository root with the project interpreter."""
import json
from pathlib import Path

from gnd.checker import band, check, exact_extension_envelope
from gnd.model import load_model
from gnd.population import load_population_bytes

model_path = Path(__file__).with_name("rate.orm.yaml")
model = load_model(model_path)
for case, parts in [("positive", [2]), ("empty_group", []), ("zero_divisor", [0])]:
    facts = {
        "numerator": [{"group": "A", "n": 6}],
        "part": [{"group": "A", "sample": "first", "value": x} for x in parts],
    }
    facts["denominator"] = [{"group": "A", "d": x} for x in parts]
    facts["rate"] = [{"group": "A", "rate": 3.0}] if case == "positive" else []
    document = {
        "population": {"model": model_path.name, "source": "fixture", "covers": list(facts)},
        "facts": facts,
    }
    pop = load_population_bytes(json.dumps(document).encode(), source="case.json", model=model)
    envelope = exact_extension_envelope(model, pop)
    report = check(model, pop)
    print(json.dumps({"case": case, "band": band(report), "extension": envelope,
                      "verdicts": {r.fact_type: [r.verdict, r.reason_code] for r in report.derivations}}, sort_keys=True))
