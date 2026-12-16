"""Exact scope and fallback boundaries for structural validation."""
from contextvars import copy_context

import pytest
from ruamel.yaml import YAML

from gnd.model import _parsing, _validation


@pytest.fixture
def validation(monkeypatch):
    calls = []
    schema = {"type": "object", "properties": {"value": {"type": "integer"}}}
    real = _validation.Draft202012Validator

    def counted(current):
        calls.append(current)
        return real(current)

    monkeypatch.setattr(_validation, "_load_meta_schema", lambda: schema)
    monkeypatch.setattr(_validation, "Draft202012Validator", counted)
    return _validation._layer1_structural, calls, schema


def test_success_reused_only_within_one_scope(validation):
    check, calls, _ = validation
    with _parsing.parse_scope():
        assert check({"value": 1}) == []
        with _parsing.parse_scope():
            assert check({"value": 1}) == []
        copied = copy_context()
        assert len(calls) == 1
    assert copied.run(check, {"value": 1}) == []
    assert check({"value": 1}) == []
    with _parsing.parse_scope():
        assert check({"value": 1}) == []
    assert len(calls) == 4


def test_must_recheck_edits_and_errors(validation):
    check, calls, schema = validation
    doc = {"value": 1, "other": ["x"]}
    with _parsing.parse_scope():
        assert check(doc) == []
        doc["value"] = True
        issues = check(doc)
        assert issues and issues[0].path == "$.value"
        assert check(doc) == issues
        doc["value"] = 1
        doc["other"].append(2)
        assert check(doc) == []
        assert check(dict(reversed(doc.items()))) == []
        schema["properties"]["value"]["type"] = "string"
        assert check(doc)
        assert len(calls) == 6


def test_yaml_and_shared_containers_are_not_reused(validation):
    check, calls, _ = validation
    child = ["x"]
    with _parsing.parse_scope():
        for doc in [YAML().load("value: 1 # metadata"), {"pair": [child, child]}]:
            assert check(doc) == check(doc) == []
    assert len(calls) == 4
