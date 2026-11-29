"""Observable RI1 release packet controls."""

import importlib
import json
from unittest.mock import Mock

import pytest
from reconcile import HERE, HISTORICAL, canonical, rows, summarize

from gnd import checker
from gnd.checker import _core
from gnd.model import load_model
from gnd.population import load_population


def test_live_audit_against_history():
    observed = summarize(rows(HISTORICAL), rows(HERE / "live-imports.tsv"))
    assert observed == json.loads((HERE / "observations.json").read_bytes())
    for old, (intermediate, current) in observed["changed_targets"].items():

        def lookup(name):
            module, _, symbol = name.rpartition(".")
            return getattr(importlib.import_module(module), symbol)

        assert lookup(old) is lookup(intermediate) is lookup(current)


@pytest.mark.parametrize("target", ["", "another.home"])
def test_missing_or_conflicting_target_is_rejected(target):
    with pytest.raises(ValueError, match="missing or conflicting"):
        canonical(
            [
                {"historical": "a", "migration_target": "b"},
                {"historical": "a", "migration_target": target},
            ]
        )


def test_actual_dispatch_and_ineffective_facade_patch(monkeypatch):
    model = load_model("tests/fixtures/checker/setfam.orm.yaml")
    population = load_population("tests/fixtures/checker/population.empty.yaml", model=model)
    before = checker.check(model, population)
    wrong = Mock(side_effect=AssertionError("facade patch was called"))
    monkeypatch.setattr(checker, "_check_dispatch", wrong)
    assert checker.check(model, population) == before
    wrong.assert_not_called()
    sentinel = object()
    actual = Mock(return_value=sentinel)
    monkeypatch.setattr(_core, "_check_dispatch", actual)
    assert checker.check(model, population) is sentinel
    actual.assert_called_once_with(model, population)
