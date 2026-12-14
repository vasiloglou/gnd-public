"""Check the two-row issue fixture under the original and current emission policies."""

import argparse
import json
from dataclasses import replace
from pathlib import Path

from ruamel.yaml import YAML

from gnd.export import souffle
from gnd.export.souffle_types import DEFAULT_LIMITS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-src", type=Path, help="src from commit 91edba82")
    original = parser.parse_args().original_src
    source = original or Path("src")
    assert Path(souffle.__file__).samefile(source / "gnd/export/souffle.py")
    fixtures = Path("tests/fixtures/souffle_integer")
    model = YAML(typ="safe").load(fixtures / "model.orm.yaml")
    population = (fixtures / "base.pop.json").read_bytes()
    rule = model["fact_types"][1]["derivation_rule"]

    def check(filters, cap, expected):
        rule["where"] = filters
        result = souffle.render_souffle(
            json.dumps(model).encode(),
            population,
            model_format="json",
            limits=replace(DEFAULT_LIMITS, emission_visits=cap),
        )
        assert (result.exit_code, result.reason, result.files) == (*expected, {}), (
            cap, result.exit_code, result.reason, list(result.files)
        )

    unsupported = (2, "fragment-unsupported")
    exhausted = (4, "work-limit")
    string_equal = {"left": "$i", "operator": "=", "right": "a"}
    membership = {"left": "$b", "operator": "in", "right": [1000, 5000]}
    malformed = {"left": {"fn": "neg", "args": []}, "operator": "=", "right": 0}
    for cap in (1, 18, 23, 35, 36, DEFAULT_LIMITS.emission_visits):
        check([string_equal], cap, unsupported if original or cap >= 36 else exhausted)
        check([membership], cap, (2, "membership-unsupported"))
        check([malformed], cap, (3, "input-invalid"))

    # At the default ceiling, a costly earlier predicate can also consume
    # the budget before the compiler even reaches a non-Integer operand.
    term = "$a"
    for _ in range(24):
        term = {"fn": "add", "args": [term, 1]}
    costly = {"left": term, "operator": ">", "right": 0}
    default = DEFAULT_LIMITS.emission_visits
    check([costly, string_equal], default, unsupported if original else exhausted)
    check([string_equal, costly], default, unsupported)
    print("20 refusal checks passed with empty file sets")


if __name__ == "__main__":
    main()
