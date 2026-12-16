"""Keep inherited reference validation outside the added-layer timing gate."""
import pytest
from support import public_v71_witness_corpus as corpus

from gnd import model


def test_defining_reference_intake_is_counted(tmp_path, monkeypatch):
    ticks = [0.0]
    original = model.validate_declarations

    def counted_validation(*args, **kwargs):
        ticks[0] += 1.0
        return original(*args, **kwargs)

    monkeypatch.setattr(model, 'validate_declarations', counted_validation)
    monkeypatch.setattr(corpus.time, 'monotonic', lambda: ticks[0])
    measurement = {}
    row = next(row for row in corpus.INPUTS['cases'] if row['id'] == 'dispatch-B01-direct')
    result = corpus.execute(row, tmp_path, monkeypatch, measurement=measurement)
    corpus.assert_answer(result, corpus.ANSWERS[row['id']])
    assert measurement['inherited_intake_seconds'] > 0
    assert ticks[0] == sum(measurement.values()), (
        'defining-module validation escaped the inherited timing accounting', measurement)


def test_plain_snapshot_keeps_types_order_and_container_identity():
    def fallback(document):
        raise AssertionError("ordinary JSON should not need the YAML writer")

    def capture(document):
        return corpus.fixture_snapshot(document, fallback)

    original = {"first": [1, None], "second": ["x"]}
    assert capture(original) == capture({"first": [1, None], "second": ["x"]})
    assert capture(original) != capture({"second": ["x"], "first": [1, None]})
    for change in [True, "1", 2]:
        assert capture(original) != capture({"first": [change, None], "second": ["x"]})


def test_snapshot_preserves_yaml_and_alias_checks():
    from ruamel.yaml import YAML

    from gnd.model._parsing import _snapshot

    shared = ["value"]
    for document in ({"pair": [shared, shared]}, {"nested": YAML().load("a: b # note")},
                     {1: "numeric key"}, {"pair": (1, 2)}, {"float": 1.0}):
        assert corpus.fixture_snapshot(document, _snapshot) == _snapshot(document)
    assert corpus.fixture_snapshot({"pair": [shared, shared]}, _snapshot) != (
        corpus.fixture_snapshot({"pair": [["value"], ["value"]]}, _snapshot)
    )


def test_witness_harness_detects_a_write_after_validation(tmp_path, monkeypatch):
    from gnd.model import _parsing

    row = next(row for row in corpus.INPUTS["cases"] if row["lane"] == "default")
    corpus.execute(row, tmp_path, monkeypatch, measurement={})
    with pytest.raises(AssertionError, match="written to"), _parsing.parse_scope():
        document = _parsing.parse_model_document(b'{"values":[1]}', source="model.orm.json")
        document["values"][0] = True


def test_baseline_checks_plain_writes_without_yaml(tmp_path, monkeypatch):
    from gnd.model import _parsing

    def unexpected_yaml(document):
        pytest.fail("plain baseline document went through the YAML writer")

    def write_during_baseline(bundle):
        with _parsing.parse_scope():
            doc = _parsing.parse_model_document(b'{"items":[1]}', source="model.orm.json")
            doc["items"][0] = True

    monkeypatch.setattr(_parsing, "_snapshot", unexpected_yaml)
    monkeypatch.setattr(corpus, "baseline", write_during_baseline)
    row = next(row for row in corpus.INPUTS["cases"] if row["lane"] == "default")
    with pytest.raises(AssertionError, match="written to"):
        corpus.execute(row, tmp_path, monkeypatch, measurement={})
