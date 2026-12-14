"""Unit U1 (phase OQ1c): ``min`` and ``max`` over Date and DateTime roles.

The gates are measured on the regression case of phase OQ0. The bindings
below are authored here, since OQ0 authored none for them; every name they
use is in OQ0's roster.
"""

from __future__ import annotations

import copy
import json
from datetime import date, datetime
from pathlib import Path
from typing import Any

import pytest
from support import oq_regression as case
from support.oq_regression import (
    planning_guard,  # noqa: F401 -- autouse for every test of this module
)

POPULATION = case.POPULATIONS / "repaired.pop.json"
REFERENCE = "representation-format.md#exact-aggregates-in-derivation-bodies"
SKILLS = case.REPO_ROOT / "src" / "gnd" / "skills"
HOME = SKILLS / "gnd-orm-core" / "references" / "representation-format.md"
REFUSAL = "semantic:aggregate-input-type"


def _text(result: Any) -> str:
    return result.stdout.decode("utf-8") + result.stderr.decode("utf-8")


def _gold() -> dict[str, Any]:
    return case.load_yaml(case.EXPECTED / "facts.yaml")


def _asked(question: str) -> dict[str, dict[str, Any]]:
    """The parameters of each instance of QUESTION, by instance."""
    (found,) = [item for item in case.load_yaml(case.CASE / "questions.yaml")["questions"] if item["id"] == question]
    return {instance["id"]: instance["parameters"] for instance in found["instances"]}


def _answers() -> dict[str, list[dict[str, Any]]]:
    return case.load_yaml(case.EXPECTED / "answers.yaml")["answers"]


def _end_of_firm(function: str) -> dict[str, Any]:
    """The earliest or latest quarter-end Date each firm reported."""
    return {
        "body": [{"fact_type": "firm_reported_period_ending",
                  "bind": {"firm": "$firm", "period": "$p", "period_end": "$end"}}],
        "aggregate": {"fn": function, "of": "$end", "over": ["$p"], "as": "$chosen"},
        "head": {"firm": "$firm", "period_end": "$chosen"},
        "head_types": {"period_end": "period_end"},
    }


QUARTER_OF_END = {
    "body": [{"fact_type": "need_end", "bind": {"firm": "$firm", "period_end": "$end"}},
             {"fact_type": "firm_reported_period_ending",
              "bind": {"firm": "$firm", "period": "$period", "period_end": "$end"}}],
    "head": {"firm": "$firm", "period": "$period"},
}


def _publication(function: str) -> dict[str, Any]:
    """The earliest or latest publication time over all documents."""
    return {
        "body": [{"fact_type": "document_published_at", "bind": {"document": "$d", "published_at": "$at"}}],
        "aggregate": {"fn": function, "of": "$at", "over": ["$d"], "as": "$chosen"},
        "head": {"published_at": "$chosen"},
        "head_types": {"published_at": "published_at"},
    }


def _check(workspace: Path, bindings: dict[str, dict[str, Any]], claims: dict[str, list[dict[str, Any]]],
           population: Path = POPULATION) -> Any:
    """``gnd check`` of POPULATION with CLAIMS over the repaired model extended by BINDINGS."""
    model = case.write_bound_model(case.REPAIRED, workspace, bindings)
    valid = case.gnd("validate", model)
    assert valid.returncode == 0, _text(valid)
    return case.gnd("check", model, case.write_claim(population, workspace, claims))


def _quarter_claims(workspace: Path, function: str, quarters: dict[str, str]) -> Any:
    ends = _gold()["period_ends"]
    return _check(workspace, {"need_end": _end_of_firm(function), "need_quarter": QUARTER_OF_END}, {
        "need_end": [{"firm": firm, "period_end": ends[quarter]} for firm, quarter in quarters.items()],
        "need_quarter": [{"firm": firm, "period": quarter} for firm, quarter in quarters.items()]})


def _reported(function: Any) -> dict[str, str]:
    """Each firm's first or last reported quarter, read from the gold observations by calendar date."""
    quarters: dict[str, dict[str, date]] = {}
    for row in _gold()["observations"]:
        quarters.setdefault(row["firm"], {})[row["period"]] = date.fromisoformat(row["period_end"])
    return {firm: function(found, key=found.__getitem__) for firm, found in quarters.items()}


def _times(tmp_path: Path, times: list[str], name: str = "times.pop.json") -> Path:
    """A copy of the repaired population whose documents are published at TIMES, in that order."""
    document = case.load_json(POPULATION)
    rows = document["facts"]["document_published_at"]
    assert len(rows) == len(times)
    document["facts"]["document_published_at"] = [
        {**row, "published_at": time} for row, time in zip(rows, times, strict=True)]
    tmp_path.mkdir(parents=True, exist_ok=True)
    target = tmp_path / name
    target.write_text(json.dumps(document), encoding="utf-8")
    return target


def _extreme_exit(workspace: Path, function: str, claim: str, population: Path = POPULATION) -> Any:
    return _check(workspace, {"need_time": _publication(function)}, {"need_time": [{"published_at": claim}]},
                  population)


# --- Gate 1: the latest reported quarter is a max over the quarter-end Date ---

def test_g1_latest_quarter_is_a_max_over_the_quarter_end(tmp_path: Path) -> None:
    answers = _answers()
    wanted = {parameters["firm"]: answers[instance][0]["quarter"] for instance, parameters in _asked("Q09").items()}
    assert len(wanted) == 3 and wanted == _reported(max) and len(set(wanted.values())) == 2
    right = _quarter_claims(tmp_path / "right", "max", wanted)
    assert right.returncode == 0, _text(right)
    (behind,) = [firm for firm, quarter in wanted.items() if quarter != max(wanted.values())]
    wrong = _quarter_claims(tmp_path / "wrong", "max", {**wanted, behind: max(wanted.values())})
    assert wrong.returncode == 1 and "need_end" in _text(wrong)


# --- Gate 2: the comparison-and-negation form stays as it is ---

def test_g2_comparison_and_negation_form_is_pinned(tmp_path: Path) -> None:
    rules = {item["id"]: item.get("derivation_rule", {}) for item in case.load_yaml(case.REPAIRED)["fact_types"]}
    later, latest = rules["firm_has_later_reported_period"], rules["firm_latest_reported_period"]
    assert [row["operator"] for row in later["where"]] == ["<"] and "aggregate" not in later
    assert [atom["fact_type"] for atom in latest["negate"]] == ["firm_has_later_reported_period"]
    assert "aggregate" not in latest
    held = case.load_json(POPULATION)
    wanted = _reported(max)
    assert {row["firm"]: row["period"] for row in held["facts"]["firm_latest_reported_period"]} == wanted
    assert "firm_latest_reported_period" in held["population"]["covers"]
    assert case.gnd("check", case.REPAIRED, POPULATION).returncode == 0
    workspace = tmp_path / "wrong"
    model = case.write_bound_model(case.REPAIRED, workspace, {})
    last = max(wanted.values())
    held["facts"]["firm_latest_reported_period"] = [{"firm": firm, "period": last} for firm in wanted]
    (workspace / "wrong.pop.json").write_text(json.dumps(held), encoding="utf-8")
    assert case.gnd("check", model, workspace / "wrong.pop.json").returncode == 1


# --- Gate 3: the first reported quarter is a min over the same role ---

def test_g3_first_quarter_is_a_min_over_the_quarter_end(tmp_path: Path) -> None:
    wanted = _reported(min)
    assert set(wanted.values()) == {"2026-Q1"} and len(wanted) == 3
    right = _quarter_claims(tmp_path / "right", "min", wanted)
    assert right.returncode == 0, _text(right)
    wrong = _quarter_claims(tmp_path / "wrong", "min", _reported(max))
    assert wrong.returncode == 1


# --- Gate 4: publication times are compared as instants ---

def test_g4_publication_times_are_compared_as_instants(tmp_path: Path) -> None:
    (datum,) = [row for row in case.load_yaml(case.EXPECTED / "ledger.yaml")["inputs"] if row["id"] == "publication-times"]
    reports = _gold()["reports"].values()
    instants = {row["published_at"]: datetime.fromisoformat(row["published_instant_utc"]) for row in reports}
    held = [row["published_at"] for row in case.load_json(POPULATION)["facts"]["document_published_at"]]
    assert sorted(held) == sorted(instants) and len(instants) == 3
    latest, earliest = max(instants, key=instants.__getitem__), min(instants, key=instants.__getitem__)
    assert max(instants) != latest, "string order and instant order differ"
    assert len({datetime.fromisoformat(text).utcoffset() for text in held}) == 3
    assert sum("." in text for text in held) == 2
    for text in (latest, earliest, max(instants)):
        assert text in datum["expected"]
    for function, right, wrong in (("max", latest, max(instants)), ("min", earliest, latest)):
        found = _extreme_exit(tmp_path / function, function, right)
        assert found.returncode == 0, _text(found)
        assert _extreme_exit(tmp_path / f"{function}-wrong", function, wrong).returncode == 1


@pytest.mark.parametrize("function", ["min", "max"])
def test_g4_one_instant_in_several_texts_gives_the_text_that_sorts_first(tmp_path: Path, function: str) -> None:
    same = ["2026-10-21T09:45:00+02:00", "2026-10-21T07:45:00.000+00:00", "2026-10-21T03:45:00-04:00"]
    assert len({datetime.fromisoformat(text) for text in same}) == 1
    first = min(same)
    for order, times in (("held", same), ("reversed", same[::-1])):
        population = _times(tmp_path / order, times)
        found = _extreme_exit(tmp_path / order / "first", function, first, population)
        assert found.returncode == 0, (order, _text(found))
        for other in set(same) - {first}:
            assert _extreme_exit(tmp_path / order / str(same.index(other)), function, other, population).returncode == 1


def test_g4_the_earliest_instant_is_not_the_least_text(tmp_path: Path) -> None:
    times = ["2026-10-21T07:45:00+00:00", "2026-10-21T08:30:00+01:00", "2026-10-21T09:00:00+00:00"]
    earliest = min(times, key=datetime.fromisoformat)
    assert earliest != min(times) and max(times, key=datetime.fromisoformat) == max(times)
    population = _times(tmp_path, times)
    assert _extreme_exit(tmp_path / "instant", "min", earliest, population).returncode == 0
    assert _extreme_exit(tmp_path / "text", "min", min(times), population).returncode == 1


def test_g4_times_without_an_offset_are_ordered_among_themselves(tmp_path: Path) -> None:
    naive = ["2026-10-21T08:30:00.250", "2026-10-21T07:45:00", "2026-07-30T18:00:00.5"]
    population = _times(tmp_path, naive)
    assert _extreme_exit(tmp_path / "max", "max", naive[0], population).returncode == 0
    assert _extreme_exit(tmp_path / "min", "min", naive[2], population).returncode == 0


@pytest.mark.parametrize("function", ["min", "max"])
@pytest.mark.parametrize("position", [0, 1, 2])
def test_g4_a_set_mixing_offset_and_no_offset_has_no_result(tmp_path: Path, function: str, position: int) -> None:
    """Spec decision D3: the relation is unavailable and the check is unchecked, exit 4."""
    times = [row["published_at"] for row in case.load_json(POPULATION)["facts"]["document_published_at"]]
    aware = datetime.fromisoformat(times[position])
    assert aware.utcoffset() is not None
    times[position] = aware.replace(tzinfo=None).isoformat()
    population = _times(tmp_path, times)
    found = _extreme_exit(tmp_path / "mixed", function, times[(position + 1) % 3], population)
    assert found.returncode == 4, _text(found)
    assert "aggregate:mixed-offset" in _text(found) and "[unchecked] derivation:need_time" in _text(found)


# --- Gate 5: sum and avg over a Date and over a DateTime stay refused ---

@pytest.mark.parametrize("function", ["sum", "avg"])
@pytest.mark.parametrize("kind", ["Date", "DateTime"])
def test_g5_sum_and_avg_over_dates_and_times_stay_refused(tmp_path: Path, function: str, kind: str) -> None:
    binding = _end_of_firm(function) if kind == "Date" else _publication(function)
    model = case.load_yaml(case.REPAIRED)
    role = binding["body"][0]["bind"]
    (name,) = [name for name, term in role.items() if term == binding["aggregate"]["of"]]
    assert {item["id"]: item["primitive"] for item in model["object_types"] if "primitive" in item}[name] == kind
    refused = case.gnd("validate", case.write_bound_model(case.REPAIRED, tmp_path, {"need_total": binding}))
    assert refused.returncode == 3 and REFUSAL in _text(refused)
    binding["aggregate"]["fn"] = "max"
    assert case.gnd("validate", case.write_bound_model(case.REPAIRED, tmp_path / "max", {"need_total": binding})
                    ).returncode == 0


@pytest.mark.parametrize(("kind", "role"), [("DateTime", "period_end"), ("Date", "published_at"),
                                            ("Date", "period"), ("DateTime", "period")])
def test_a_date_or_time_result_needs_a_head_role_of_its_own_primitive(tmp_path: Path, kind: str, role: str) -> None:
    binding = _end_of_firm("max") if kind == "Date" else _publication("max")
    (name,) = binding["head_types"]
    primitives = {item["id"]: item["primitive"] for item in case.load_yaml(case.REPAIRED)["object_types"]
                  if "primitive" in item}
    assert primitives[name] == kind != primitives[role]
    binding["head_types"] = {name: role}
    refused = case.gnd("validate", case.write_bound_model(case.REPAIRED, tmp_path, {"need_other": binding}))
    assert refused.returncode == 3 and "semantic:derivation-head-term-type" in _text(refused)


@pytest.mark.parametrize("function", ["min", "max"])
@pytest.mark.parametrize("kind", ["Date", "DateTime"])
def test_a_date_or_time_result_cannot_fill_a_role_without_a_primitive(tmp_path: Path, kind: str, function: str) -> None:
    """Joint review of U1 and U2, finding 3: an externally identified entity has no primitive."""
    binding = _end_of_firm(function) if kind == "Date" else _publication(function)
    (name,) = binding["head_types"]
    binding["head_types"] = {name: "observation"}
    refused = case.gnd("validate", case.write_bound_model(case.REPAIRED, tmp_path, {"need_other": binding}))
    assert refused.returncode == 3 and "semantic:derivation-head-term-type" in _text(refused)


# --- Gate 6: Q11's combined operating profit is one exact Decimal sum ---

def test_g6_combined_profit_across_three_scales_is_one_exact_sum(tmp_path: Path) -> None:
    ((instance, parameters),) = _asked("Q11").items()
    ((wanted,),) = [[row["amount"] for row in _answers()[instance]]]
    assert wanted == "37850000"
    (need,) = [item for item in case.load_yaml(case.CASE / "needs.v0.yaml")["needs"] if item["question"] == "Q11"]
    body = copy.deepcopy(need["repaired"]["body"])
    (period,) = [atom for atom in body if atom["fact_type"] == "observation_for_period"]
    period["bind"]["period"] = parameters["quarter"]
    binding = {"body": body, "head": {"amount": "$total"}, "head_types": {"amount": "amount"},
               "aggregate": {"fn": "sum", "of": {"fn": "mul", "args": ["$amount", "$power"]}, "over": ["$firm"],
                             "as": "$total"}}
    gold = _gold()
    summed = [row for row in gold["observations"] if row["measure"] == "operating_profit"
              and row["scope"] == "company" and row["period"] == parameters["quarter"]]
    assert sorted(row["firm"] for row in summed) == sorted(parameters["firms"])
    assert len({gold["reports"][row["report"]]["scale"] for row in summed}) == 3
    right = _check(tmp_path / "right", {"need_combined": binding}, {"need_combined": [{"amount": wanted}]})
    assert right.returncode == 0, _text(right)
    wrong = _check(tmp_path / "wrong", {"need_combined": binding}, {"need_combined": [{"amount": "37850001"}]})
    assert wrong.returncode == 1
    # One more than 2**53: a sum carried through binary64 would lose the last unit.
    printed = {"millions": "9007199254.740992", "thousands": "0.001", "units": "0"}
    by_observation = {row["id"]: printed[gold["reports"][row["report"]]["scale"]] for row in summed}
    document = case.load_json(POPULATION)
    document["facts"]["observation_has_amount"] = [
        {**row, "amount": by_observation.get(row["observation"], row["amount"])}
        for row in document["facts"]["observation_has_amount"]]
    wide = tmp_path / "wide.pop.json"
    wide.write_text(json.dumps(document), encoding="utf-8")
    exact, rounded = str(2**53 + 1), str(2**53)
    assert float(exact) == float(rounded)
    assert _check(tmp_path / "exact", {"need_combined": binding}, {"need_combined": [{"amount": exact}]},
                  wide).returncode == 0
    assert _check(tmp_path / "rounded", {"need_combined": binding}, {"need_combined": [{"amount": rounded}]},
                  wide).returncode == 1


# --- The ledger, the normative home and the skill ---

def test_finding_10_is_met_in_the_ledger() -> None:
    (row,) = [row for row in case.load_yaml(case.EXPECTED / "ledger.yaml")["findings"] if row["finding"] == 10]
    assert row["target"]["kind"] == "met" and row["target"]["met_by"] == "OQ1c"
    assert row["reproduction"] and row["expected"]["in_covers"] == "firm_latest_reported_period"


def _tables(path: Path) -> list[list[list[str]]]:
    """The Markdown tables of PATH: each a list of rows, each row its cells, without the rule under the header."""
    tables: list[list[list[str]]] = []
    inside = False
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not (stripped.startswith("|") and stripped.endswith("|") and len(stripped) > 1):
            inside = False
            continue
        cells = [cell.strip() for cell in stripped[1:-1].split("|")]
        if not inside:
            tables.append([])
            inside = True
        if not all(cell and set(cell) <= set("-: ") for cell in cells):
            tables[-1].append(cells)
    return tables


def _names(text: str) -> set[str]:
    """The words of TEXT, so that ``Date`` is not found inside ``DateTime``; an underscore is part of a word."""
    return set("".join(character if character.isalnum() or character == "_" else " " for character in text).split())


def _paragraphs(path: Path) -> list[str]:
    """The prose paragraphs and the table cells of PATH, each on one line."""
    units: list[str] = []
    for block in path.read_text(encoding="utf-8").split("\n\n"):
        lines = [line.strip() for line in block.splitlines()]
        prose = [line for line in lines if not line.startswith("|")]
        units.append(" ".join(prose))
        units.extend(cell.strip() for line in lines if line.startswith("|") for cell in line.split("|"))
    return [unit for unit in units if unit]


def test_normative_home_states_what_the_code_does() -> None:
    tables = _tables(HOME)
    (kinds,) = [table for table in tables if table[0][0] == "Input kind of `of`"]
    assert kinds[0][1:] == ["`sum`", "`min`, `max`", "`avg`"]
    cells = {tuple(sorted(_names(row[0]))): row[1:] for row in kinds[1:]}
    assert set(cells) == {("Integer",), ("Decimal", "Rational"), ("Float", "Number"), ("Date", "DateTime")}
    assert cells["Date", "DateTime"] == ["refused", "the input kind", "refused"]
    assert cells["Decimal", "Rational"] == ["the input kind", "the input kind", "Rational"]
    assert cells["Integer",][:2] == ["Integer", "Integer"]
    assert cells["Float", "Number"] == ["the input kind", "the input kind", "Float for Float, otherwise Number"]
    refusals = [row for table in tables for row in table if row[0] == f"`{REFUSAL}`"]
    assert len(refusals) == 2
    for row in refusals:
        assert {"Integer", "Decimal", "Rational", "Float", "Number", "Date", "DateTime"} <= _names(row[-1])
    rounding = [row for table in tables for row in table if row[0] == "`semantic:aggregate-head-needs-round`"]
    assert len(rounding) == 2 and all("Integer" in _names(row[-1]) for row in rounding)
    (primitive,) = [line for line in HOME.read_text(encoding="utf-8").splitlines()
                    if line.startswith("- **`primitive`**")]
    assert {"Decimal", "Rational", "Date", "DateTime"} <= _names(primitive)
    grouped = [unit for unit in _paragraphs(HOME) if "non-empty body groups" in unit]
    assert grouped and all("domain" in unit for unit in grouped)
    assert any("aggregate:mixed-offset" in unit for unit in _paragraphs(HOME))
    formats = _paragraphs(case.REPO_ROOT / "docs" / "reference" / "formats.md")
    assert [unit for unit in formats if REFERENCE in unit and {"Date", "DateTime"} <= _names(unit)]


@pytest.mark.parametrize("relative", ["SKILL.md", "references/csdp-workflow.md", "references/unattended-growth.md"])
def test_model_from_text_points_at_the_aggregate_grammar(relative: str) -> None:
    about = [unit for unit in _paragraphs(SKILLS / "gnd-model-from-text" / relative) if "aggregation" in unit.lower()]
    assert about and any(REFERENCE in unit for unit in about)
    for unit in about:
        assert not {"open_questions", "outside", "opaque"} & _names(unit) or REFERENCE in unit, unit
        assert "not expressible" not in unit, unit


def test_money_guidance_names_decimal() -> None:
    units = _paragraphs(SKILLS / "gnd-model-from-text" / "references" / "unattended-growth.md")
    (guidance,) = [unit for unit in units if "an amount of money is " in unit]
    assert guidance.partition("an amount of money is ")[2].split("`")[1] == "Decimal"
