"""Repair hints for aggregate comparisons and fact readings (issue #440)."""

from time import monotonic

import pytest
from support.v62_phase4_corpus import document

from gnd.model import _layer1_structural, semantic_validate
from gnd.model._validation import _rule_reading_placeholders


@pytest.mark.parametrize("explicit_clause", [False, True])
def test_aggregate_where_explains_scope_and_input_filter(explicit_clause):
    doc = document()
    rule = doc["fact_types"][2]["derivation_rule"]
    where = [{"operator": ">=", "left": "$sum", "right": {"fn": "abs", "args": ["$rb"]}}]
    if explicit_clause:
        rule["clauses"] = [{"body": rule.pop("body"), "where": where}]
    else:
        rule["where"] = where
    assert not _layer1_structural(doc)
    issues = semantic_validate(doc)
    assert [issue.rule_id for issue in issues] == [
        "semantic:aggregate-where-scope",
        "semantic:derivation-term-unbound",
    ]
    assert issues[0].path.endswith(".aggregate")
    assert issues[1].path.endswith(".where[0].right")
    for issue in issues:
        assert "where runs after the aggregate" in issue.message
        assert "group variables and the aggregate result" in issue.message
        assert "filter in a lower derived fact type, then aggregate over it" in issue.message
        assert "Exact aggregates in derivation bodies" in issue.message


def test_unbound_without_aggregate_has_no_grouping_advice():
    doc = document()
    rule = doc["fact_types"][2]["derivation_rule"]
    del rule["aggregate"]
    rule["head"]["sum"] = "$rb"
    rule["where"] = [{"operator": ">=", "left": "$missing", "right": 1}]
    (issue,) = semantic_validate(doc)
    assert issue.rule_id == "semantic:derivation-term-unbound"
    assert "aggregate" not in issue.message


def test_malformed_where_is_not_an_input_filter():
    doc = document()
    doc["fact_types"][2]["derivation_rule"]["where"] = [False]
    issues = semantic_validate(doc)
    (scope,) = [item for item in issues if item.rule_id == "semantic:aggregate-where-scope"]
    assert "lower derived" not in scope.message


def _reading_issue(reading, roles):
    doc = {
        "object_types": [
            {"id": "integer_value", "name": "Integer"},
            {"id": "day", "name": "Calendar Date"},
            {"id": "calendar_date", "name": "Reporting Date"},
        ],
        "fact_types": [
            {
                "id": "window_total",
                "reading": reading,
                "roles": [{"object_type": kind, "role_name": name} for kind, name in roles],
            }
        ],
    }
    (issue,) = _rule_reading_placeholders(doc)
    assert issue.rule_id == "semantic:reading-placeholders"
    assert issue.path == "$.fact_types[id=window_total].reading"
    return issue.message


_ROLES = [("integer_value", "total"), ("day", "start"), ("day", "end")]


@pytest.mark.parametrize(
    ("reading", "order"),
    [
        ("{CalendarDate:start} to {Day:end} totals {Integer:total}", "start, end, total"),
        ("{DAY} to {Calendar_Date:start} totals {IntegerValue}", "end, start, total"),
        ("{CalendarDate} to {day} totals {Integer}", "start, end, total"),
    ],
)
def test_reading_permutation_suggests_role_names_in_placeholder_order(reading, order):
    message = _reading_issue(reading, _ROLES)
    assert "position 0" in message
    assert "out of order" in message
    assert f"role order: {order}" in message


@pytest.mark.parametrize(
    "reading",
    [
        "{Day} to {Day} totals {Unknown}",
        "{Day} to {Day} totals {Day}",
        "{Day} to {Integer}",
        "{Day:start} to {Day:start} totals {Integer}",
    ],
)
def test_reading_does_not_suggest_an_unverified_order(reading):
    assert "role order" not in _reading_issue(reading, _ROLES)


def test_shared_spelling_is_resolved_only_when_the_other_labels_disambiguate():
    roles = [*_ROLES[:2], ("calendar_date", "reported")]
    message = _reading_issue("{CalendarDate} after {Day} totals {Integer}", roles)
    assert "role order: reported, start, total" in message
    ambiguous = _reading_issue("{CalendarDate} after {CalendarDate} totals {Integer}", roles)
    assert "role order" not in ambiguous


@pytest.mark.parametrize("extra", [("missing", "end"), ("day", "start"), ("day", [])])
def test_invalid_role_does_not_produce_a_suggestion(extra):
    message = _reading_issue("{Day} to {Day} totals {Integer}", [*_ROLES[:2], extra])
    assert "role order" not in message


def test_many_repeated_roles_do_not_require_permutation_search():
    roles = [("day", f"d{i}") for i in range(10_000)]
    start = monotonic()
    message = _reading_issue("{Day}" * len(roles) + "{Integer}", [_ROLES[0], *roles])
    assert "d9999, total" in message
    assert monotonic() - start < 2
