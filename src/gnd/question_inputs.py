"""Bounded v1 question declarations and independent cases. Model checks follow binding."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from gnd.datafile import DataFileError, read_data_file
from gnd.json_input import validate_json_value
from gnd.question_binding import MAX_INTEGER_BITS, MAX_TEXT, _mapping, _sequence, _text
from gnd.question_binding import ShapeError as RulesError

RULES_FORMAT = "gnd-question-rules-v1"
CASES_FORMAT = "gnd-question-cases-v1"
MAX_BYTES = 4 * 1024 * 1024
MAX_QUESTIONS = 500
MAX_CASES = 5000
MAX_DECLARATIONS = 2000
MAX_ROWS = 10_000
MAX_SET = 1000
MAX_FIELDS = 64
MAX_TOTAL_ROWS = 100_000


def _document(value: Any, version: str, keys: tuple, required: tuple) -> dict:
    try:
        validate_json_value(value)
    except ValueError as error:
        raise RulesError("$", "invalid or oversized JSON value") from error
    doc = _mapping(value, "$", keys, required)
    if doc["format"] != version:
        raise RulesError("$.format", f"expected {version}")
    return doc


def _id(value, path, seen=None):
    name = _text(value, path)
    if not name.strip():
        raise RulesError(path, "expected a nonblank name")
    if seen is not None:
        if name in seen:
            raise RulesError(path, "name appears twice")
        seen.add(name)
    return name


def _fields(value, path, *, least=0):
    if not isinstance(value, dict) or not least <= len(value) <= MAX_FIELDS:
        raise RulesError(path, f"expected at least {least} and at most {MAX_FIELDS} entries")
    for name in value:
        _id(name, path)
    return value


def _declarations(doc, key, seen):
    path = f"$.{key}"
    items = _sequence(doc.get(key, []), path, MAX_DECLARATIONS, 0)
    for pos, item in enumerate(items):
        if not isinstance(item, dict):
            raise RulesError(f"{path}[{pos}]", "expected a declaration")
        _id(item.get("id"), f"{path}[{pos}].id", seen)
    return items


def _question(item, path, declared, seen):
    _mapping(item, path, ("id", "answer", "needs", "sets", "results", "inexpressible"), ("id",))
    q = {"id": _id(item["id"], path + ".id", seen)}
    linked = set()
    q["needs"] = [_id(need, path + ".needs", linked)
                  for need in _sequence(item.get("needs", []), path + ".needs", 128, 0)]
    if "inexpressible" in item:
        if set(item) - {"id", "needs", "inexpressible"}:
            raise RulesError(path, "an inexpressible question has its reason and no rule")
        return {**q, "inexpressible": _id(item["inexpressible"], path + ".inexpressible")}
    if item.get("answer") not in ("reported", "computed"):
        raise RulesError(path + ".answer", "expected reported or computed")
    sets = _fields(item.get("sets", {}), path + ".sets")
    targets = set()
    for place in sets.values():
        _mapping(place, path + ".sets", ("fact_type", "role"), ("fact_type", "role"))
        name = _id(place["fact_type"], path + ".sets", targets)
        _id(place["role"], path + ".sets")
        if name not in declared or declared[name].get("derivation_rule") is not None:
            raise RulesError(path + ".sets", "expected an asserted fact type declared here")
    results = []
    for pos, result in enumerate(_sequence(item.get("results"), path + ".results", 20)):
        at = f"{path}.results[{pos}]"
        _mapping(result, at, ("fact_type", "parameters", "returns"), ("fact_type", "returns"))
        name = _id(result["fact_type"], at + ".fact_type")
        if not isinstance(declared.get(name, {}).get("derivation_rule"), dict):
            raise RulesError(at, "expected a structured derived fact type declared here")
        params = _fields(result.get("parameters", {}), at + ".parameters")
        returns = _fields(result["returns"], at + ".returns", least=1)
        for role in (*params.values(), *returns.values()):
            _id(role, at)
        if len(set(params.values())) != len(params) or sets.keys() & params.keys():
            raise RulesError(at, "duplicate parameter name or role")
        if results and params.keys() != results[0]["parameters"].keys():
            raise RulesError(at, "every projection must take the same parameters")
        results.append({"fact_type": name, "parameters": params, "returns": returns})
    return {**q, "answer": item["answer"], "sets": sets, "results": results}


def parse_rules(document: Any) -> dict:
    doc = _document(document, RULES_FORMAT, ("format", "object_types", "fact_types", "questions"),
                    ("format", "fact_types", "questions"))
    ids = set()
    objects = _declarations(doc, "object_types", ids)
    facts = _declarations(doc, "fact_types", ids)
    declared = {fact["id"]: fact for fact in facts}
    seen = set()
    questions = [_question(q, f"$.questions[{i}]", declared, seen)
                 for i, q in enumerate(_sequence(doc["questions"], "$.questions", MAX_QUESTIONS))]
    return {"object_types": objects, "fact_types": facts, "questions": questions}


def case_value(value, path):
    """Apply the same limits to case values and numeric text after decoding."""
    if isinstance(value, dict):
        for field in _fields(value, path, least=1).values():
            case_value(field, path)
    elif not isinstance(value, (str, int, float)) or (isinstance(value, str) and len(value) > MAX_TEXT) or (
            isinstance(value, int) and value.bit_length() > MAX_INTEGER_BITS):
        raise RulesError(path, "expected a bounded value")
    return value


def parse_cases(document: Any) -> dict:
    doc = _document(document, CASES_FORMAT, ("format", "cases"), ("format", "cases"))
    cases = []
    seen = set()
    remaining = MAX_TOTAL_ROWS
    for index, item in enumerate(_sequence(doc["cases"], "$.cases", MAX_CASES, 0)):
        path = f"$.cases[{index}]"
        _mapping(item, path, ("id", "question", "parameters", "expect"), ("id", "question", "expect"))
        identifier = _id(item["id"], path + ".id", seen)
        question = _id(item["question"], path + ".question")
        given = _fields(item.get("parameters", {}), path + ".parameters")
        for value in given.values():
            for member in _sequence(value, path, MAX_SET, 0) if isinstance(value, list) else [value]:
                case_value(member, path + ".parameters")
        rows = _sequence(item["expect"], path + ".expect", MAX_ROWS, 0)
        remaining -= len(rows)
        if remaining < 0:
            raise RulesError(path, "more than 100000 expected rows")
        for row in rows:
            for value in _fields(row, path + ".expect", least=1).values():
                case_value(value, path + ".expect")
        cases.append({"id": identifier, "question": question, "parameters": given, "expect": rows})
    return {"cases": cases}


def _load(path: str | Path, parse) -> dict:
    try:
        return parse(read_data_file(path, max_bytes=MAX_BYTES, explicit_strings=True))
    except DataFileError as error:
        raise RulesError("$", str(error)) from error


def load_rules(path: str | Path) -> dict:
    return _load(path, parse_rules)


def load_cases(path: str | Path) -> dict:
    return _load(path, parse_cases)
