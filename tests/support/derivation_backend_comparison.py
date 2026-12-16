"""Strict typed relation comparison and admission accounting for C1."""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from decimal import Decimal
from fractions import Fraction


class ComparisonError(ValueError):
    """A bounded, non-sensitive comparison failure."""


_NUMERIC = {"Integer", "Float", "Number", "Decimal", "Rational"}
_TEXT = {"String", "Date", "DateTime", "Binary"}


def _fail(reason):
    raise ComparisonError(reason)


def scalar_token(value, primitive):
    """Independent canonical scalar identity for the comparison contract."""
    if primitive == "Boolean":
        if type(value) is not bool:
            _fail("invalid Boolean")
        label = ["boolean", value]
    elif primitive in _NUMERIC:
        if type(value) is bool:
            _fail("Boolean is not numeric")
        if isinstance(value, str) and primitive == "Rational":
            if re.fullmatch(r"-?(?:0|[1-9][0-9]*)/[1-9][0-9]*", value) is None:
                _fail("invalid Rational")
            numerator, denominator = map(int, value.split("/"))
            number = Fraction(numerator, denominator)
        elif isinstance(value, (int, float, Decimal, Fraction)):
            if isinstance(value, float) and not math.isfinite(value):
                _fail("non-finite number")
            if isinstance(value, Decimal) and not value.is_finite():
                _fail("non-finite number")
            number = Fraction(value)
        else:
            _fail("invalid numeric scalar")
        if primitive == "Integer" and number.denominator != 1:
            _fail("non-integral Integer")
        label = ["number", [number.numerator, number.denominator]]
    elif primitive in _TEXT:
        if type(value) is not str:
            _fail("invalid text scalar")
        label = ["string", value]
    else:
        _fail("unknown primitive")
    return json.dumps(label, ensure_ascii=False, separators=(",", ":"))


def _row_set(rows, roles):
    if type(rows) is not list:
        _fail("rows are not a list")
    if len(rows) > 10000:
        _fail("relation limit")
    tokens = set()
    for row in rows:
        if type(row) is not list or len(row) != len(roles):
            _fail("row arity")
        token = tuple(scalar_token(value, primitive)
                      for value, (_name, primitive) in zip(row, roles, strict=True))
        if token in tokens:
            _fail("duplicate row")
        tokens.add(token)
    return tokens


def compare_case(expected, observed, *, identity):
    """Check identity and roster before statuses and complete typed relations."""
    if type(expected) is not dict or set(expected) != {
        "head", "roles", "status", "answer", "private_source", "private_reason", "raw",
    }:
        _fail("invalid expected case")
    if expected["status"] not in {"complete", "unavailable", "intake-refusal"}:
        _fail("invalid expected status")
    if type(expected["raw"]) is not dict or set(expected["raw"]) != {
        "full-dispatch-v1", "selective-v1",
    }:
        _fail("invalid raw oracle")
    identity_keys = {"case_id", "backend", "version", "evaluator",
                     "model_digest", "population_digest"}
    if type(identity) is not dict or set(identity) not in (
        identity_keys, identity_keys | {"simulated"},
    ) or any(type(identity[key]) is not str for key in identity_keys):
        _fail("invalid identity")
    if type(observed) is not dict:
        _fail("invalid observation")
    intake = expected["status"] == "intake-refusal"
    required = {"case_id", "backend", "version", "evaluator", "model_digest",
                "population_digest", "heads"}
    if intake:
        required.add("intake_reason")
    if set(observed) != required:
        _fail("observation shape")
    for key in ("case_id", "backend", "version", "evaluator",
                "model_digest", "population_digest"):
        if observed[key] != identity[key]:
            _fail("stale " + key)
    if identity["backend"] != "python":
        _fail("unqualified backend")
    if identity.get("simulated", False):
        _fail("simulated execution")
    if identity["evaluator"] not in (
        "full-dispatch-v1", "selective-v1", "model-validation-v1",
    ):
        _fail("unknown evaluator")
    if intake != (identity["evaluator"] == "model-validation-v1"):
        _fail("evaluator route")
    heads = observed["heads"]
    if type(heads) is not list or len(heads) != (0 if intake else 1):
        _fail("head roster")
    if intake:
        if observed["intake_reason"] != expected["answer"]:
            _fail("intake reason")
        return
    head = heads[0]
    if type(head) is not dict or set(head) != {
        "id", "declared_roles", "status", "reason", "roles", "rows", "private_reason",
        "public_rows", "private_source",
    }:
        _fail("head shape")
    if head["id"] != expected["head"]:
        _fail("head identity")
    if head["declared_roles"] != expected["roles"]:
        _fail("declared role metadata")
    if head["private_source"] != expected["private_source"]:
        _fail("private source relation")
    if head["status"] != expected["status"]:
        _fail("head status")
    if head["status"] == "unavailable":
        if head["reason"] != expected["answer"]:
            _fail("unavailable reason")
        if head["public_rows"] is not None:
            _fail("unavailable leaked rows")
        if head["private_reason"] != expected["private_reason"]:
            _fail("private failure reason")
        raw = expected["raw"][identity["evaluator"]]
        if raw is None:
            if head["roles"] is not None or head["rows"] is not None:
                _fail("unavailable raw relation")
        else:
            if head["roles"] != expected["roles"]:
                _fail("unavailable raw roles")
            if _row_set(head["rows"], expected["roles"]) != _row_set(raw, expected["roles"]):
                _fail("unavailable raw rows")
        return
    if head["status"] != "complete" or head["reason"] is not None:
        _fail("unexpected result state")
    if head["private_reason"] is not None:
        _fail("complete result has private failure")
    roles = expected["roles"]
    if head["roles"] != roles:
        _fail("ordered role metadata")
    raw = _row_set(head["rows"], roles)
    public = _row_set(head["public_rows"], roles)
    golden = _row_set(expected["answer"], roles)
    route_golden = _row_set(expected["raw"][identity["evaluator"]], roles)
    if raw != route_golden or route_golden != golden:
        _fail("typed relation mismatch")
    if public != golden:
        _fail("public projection mismatch")


def compare_roster(expected_ids, observations):
    if type(expected_ids) is not list or any(type(item) is not str for item in expected_ids):
        _fail("invalid expected roster")
    if type(observations) is not list:
        _fail("invalid observation roster")
    if len(expected_ids) > 64 or len(observations) > 64 * 2:
        _fail("case limit")
    if len(set(expected_ids)) != len(expected_ids):
        _fail("duplicate expected case")
    ids = [item.get("case_id") if type(item) is dict else None
           for item in observations]
    if any(type(item) is not str for item in ids):
        _fail("invalid observation case")
    counts = Counter(ids)
    if any(count != 1 for count in counts.values()):
        _fail("duplicate observation case")
    if set(ids) != set(expected_ids):
        _fail("missing or extra case")


def summarize(expected_cases, observations, *, identities, reference_version,
              backend, version, evaluator):
    """Count actual comparison verdicts for one backend, version and route."""
    if type(expected_cases) is not dict or type(identities) is not dict:
        _fail("invalid summary inputs")
    expected_ids = list(expected_cases)
    if set(identities) != set(expected_ids):
        _fail("summary identity roster")
    if type(observations) is not list or len(observations) > 64:
        _fail("invalid observation roster")
    ids = [item.get("case_id") if type(item) is dict else None
           for item in observations]
    if any(type(item) is not str for item in ids):
        _fail("invalid observation case")
    if len(set(ids)) != len(ids):
        _fail("duplicate observation case")
    if set(ids) - set(expected_ids):
        _fail("extra observation case")
    by_id = dict(zip(ids, observations, strict=True))
    if len(expected_cases) > 64 or any(type(case_id) is not str
                                    for case_id in expected_cases):
        _fail("invalid expected roster")
    totals = Counter()
    features = {}
    for case_id, expected in expected_cases.items():
        item = by_id.get(case_id)
        if item is None:
            outcome = "missing"
        elif "error" in item:
            outcome = "errored"
        else:
            try:
                compare_case(expected, item, identity=identities[case_id])
                if item["backend"] != backend or item["version"] != version or (
                    expected["status"] != "intake-refusal" and item["evaluator"] != evaluator
                ):
                    _fail("summary route identity")
            except ComparisonError:
                outcome = "mismatched"
            except (KeyError, IndexError, TypeError):
                outcome = "errored"
            else:
                outcome = "matched" if expected["status"] == "complete" else "refused"
        totals[outcome] += 1
        features[case_id] = {
            "planned": 1, "executed": int(outcome != "missing"),
            **{name: int(name == outcome) for name in (
                "matched", "refused", "missing", "errored", "mismatched")},
        }
    qualified = (
        backend == "python" and version == reference_version
        and totals["matched"] > 0
        and totals["matched"] + totals["refused"] == len(expected_ids)
    )
    return {
        "backend": backend, "version": version, "evaluator": evaluator,
        "qualified": qualified,
        "planned": len(expected_ids), "executed": len(observations),
        "matched": totals["matched"], "refused": totals["refused"],
        "missing": totals["missing"], "errored": totals["errored"],
        "mismatched": totals["mismatched"], "features": features,
    }
