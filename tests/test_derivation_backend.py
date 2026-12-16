"""Frozen C1 Python derivation backend comparison controls."""

from __future__ import annotations

import hashlib
import json
import platform
import time
from copy import deepcopy
from decimal import Decimal
from pathlib import Path

import pytest

import tests.support.derivation_backend_cases as case_helpers
from gnd import api
from gnd.errors import ModelValidationError, ValidationIssue
from gnd.prepared_derivations import PreparedDerivations
from tests.support.derivation_backend_cases import (
    encoded,
    materialize,
    observe,
    observe_intake_refusal,
)
from tests.support.derivation_backend_comparison import (
    ComparisonError,
    compare_case,
    compare_roster,
    scalar_token,
    summarize,
)
from tests.support.derivation_backend_models import documents

FIXTURE = Path(__file__).parent / "fixtures" / "derivation_backends"
MANIFEST = json.loads((FIXTURE / "manifest.json").read_text(encoding="utf-8"))
ANSWERS = json.loads((FIXTURE / "expected.json").read_text(encoding="utf-8"))
PRIVATE = json.loads((FIXTURE / "private.json").read_text(encoding="utf-8"))
INPUT_DIGEST = "9d0d38e7375203ab2cbfa754a84ec42025857a0bdc1e81789feec1e32cf5cd63"


def _expected(case_id):
    model, _population, head = documents(case_id)
    fact = next(fact for fact in model["fact_types"] if fact["id"] == head)
    primitives = {item["id"]: item["primitive"] for item in model["object_types"]}
    return {
        "head": head,
        "roles": [[role["role_name"], primitives[role["object_type"]]]
                  for role in fact["roles"]],
        "status": MANIFEST["cases"][case_id],
        "answer": ANSWERS[case_id],
        "private_source": PRIVATE[case_id]["source"] if case_id in PRIVATE else None,
        "private_reason": PRIVATE[case_id]["reason"] if case_id in PRIVATE else None,
        "raw": ({
            "full-dispatch-v1": PRIVATE[case_id]["full"],
            "selective-v1": PRIVATE[case_id]["selective"],
        } if case_id in PRIVATE else {
            "full-dispatch-v1": ANSWERS[case_id] if isinstance(ANSWERS[case_id], list) else None,
            "selective-v1": ANSWERS[case_id] if isinstance(ANSWERS[case_id], list) else None,
        }),
    }


def _planned_identity(case_id, evaluator, *, version=None):
    model, population, _head = documents(case_id)
    return {
        "case_id": case_id, "backend": "python",
        "version": platform.python_version() if version is None else version,
        "evaluator": evaluator,
        "model_digest": hashlib.sha256(encoded(model)).hexdigest(),
        "population_digest": hashlib.sha256(encoded(population)).hexdigest(),
    }


def _identity(observation):
    return {key: observation[key] for key in (
        "case_id", "backend", "version", "evaluator",
        "model_digest", "population_digest",
    )}


def _run(case_id, tmp_path):
    case = materialize(case_id, tmp_path / case_id)
    expected = _expected(case_id)
    if expected["status"] == "intake-refusal":
        observation = observe_intake_refusal(case)
        compare_case(expected, observation,
                     identity=_planned_identity(case_id, "model-validation-v1"))
        return [observation]
    observations = []
    for selective in (False, True):
        observation = observe(case, selective=selective)
        compare_case(expected, observation,
                     identity=_planned_identity(case_id, observation["evaluator"]))
        observations.append(observation)
    return observations


def test_two_sample_count(tmp_path):
    observations = _run("two-sample", tmp_path)
    assert len(observations) == 2
    for observation in observations:
        head = observation["heads"][0]
        assert head["status"] == "complete"
        assert head["rows"] == [["a", 2]]
        for wrong in (1, 3):
            changed = deepcopy(observation)
            changed["heads"][0]["rows"] = [["a", wrong]]
            with pytest.raises(ComparisonError, match="typed relation mismatch"):
                compare_case(_expected("two-sample"), changed,
                             identity=_identity(observation))


def test_frozen_corpus_integrity():
    assert MANIFEST["schema"] == 1
    assert MANIFEST["revision"] == "python-v1"
    assert len(MANIFEST["cases"]) == 18
    assert len(MANIFEST["cases"]) == len(ANSWERS)
    assert set(MANIFEST["cases"]) == set(ANSWERS)
    assert hashlib.sha256((FIXTURE / "expected.json").read_bytes()).hexdigest() == (
        MANIFEST["expected_sha256"]
    )
    assert hashlib.sha256((FIXTURE / "private.json").read_bytes()).hexdigest() == (
        "c760a410e0b45332e1a2e2363411d314741fb165316e17e986b766db353bfab1"
    )
    assert set(PRIVATE) == {
        case_id for case_id, status in MANIFEST["cases"].items()
        if status == "unavailable"
    }
    digests = {
        case_id: [hashlib.sha256(encoded(documents(case_id)[index])).hexdigest()
                  for index in (0, 1)]
        for case_id in MANIFEST["cases"]
    }
    assert hashlib.sha256(encoded(digests)).hexdigest() == INPUT_DIGEST


@pytest.mark.parametrize("case_id", list(MANIFEST["cases"]))
def test_case_against_full_and_selective_dispatch(case_id, tmp_path):
    observations = _run(case_id, tmp_path)
    assert len(observations) == (1 if case_id == "unstratified" else 2)


def test_typed_identity_and_role_order():
    assert scalar_token(True, "Boolean") != scalar_token(1, "Integer")
    assert scalar_token(1, "Integer") == scalar_token(1.0, "Float")
    assert scalar_token(1, "Integer") == scalar_token(Decimal("1.00"), "Integer")
    assert scalar_token("3/1", "Rational") == scalar_token(3, "Rational")
    assert scalar_token(1 / 3, "Float") != scalar_token("1/3", "Rational")
    assert scalar_token("1", "String") != scalar_token(1, "Integer")
    assert scalar_token(Decimal("0.100"), "Decimal") == scalar_token(
        Decimal("0.1"), "Decimal")
    assert scalar_token("2/6", "Rational") == scalar_token("1/3", "Rational")
    assert scalar_token("1/3", "Rational") != scalar_token(
        Decimal("0.3333333333333333"), "Decimal")
    for value, primitive in ((float("inf"), "Float"), (Decimal("NaN"), "Decimal"),
                             (True, "Integer")):
        with pytest.raises(ComparisonError):
            scalar_token(value, primitive)


def test_observation_mutations_are_red(tmp_path):
    original = _run("two-sample", tmp_path)[0]
    expected = _expected("two-sample")
    for field, replacement in (
        ("case_id", "another"), ("backend", "duckdb"),
        ("version", "older"), ("evaluator", "selective-v1"),
        ("model_digest", "0" * 64), ("population_digest", "0" * 64),
    ):
        changed = deepcopy(original)
        changed[field] = replacement
        with pytest.raises(ComparisonError):
            compare_case(expected, changed, identity=_identity(original))
    for field, replacement in (
        ("id", "other"), ("status", "unavailable"),
        ("roles", [["result", "Integer"], ["subject", "String"]]),
        ("declared_roles", [["subject", "String"], ["result", "Boolean"]]),
        ("roles", [["subject", "String"], ["result", "Boolean"]]),
        ("rows", [["a", 1]]), ("rows", [["a", 2], ["a", 2]]),
        ("public_rows", [["a", 1]]),
    ):
        changed = deepcopy(original)
        changed["heads"][0][field] = replacement
        with pytest.raises(ComparisonError):
            compare_case(expected, changed, identity=_identity(original))
    for heads in ([], original["heads"] * 2):
        changed = deepcopy(original)
        changed["heads"] = heads
        with pytest.raises(ComparisonError, match="head roster"):
            compare_case(expected, changed, identity=_identity(original))
    for extra in ({"qualified": True, "backend": "duckdb"},
                  {"simulated": True}):
        changed = deepcopy(original)
        identity = {**_identity(original), **extra}
        changed["backend"] = identity["backend"]
        with pytest.raises(ComparisonError):
            compare_case(expected, changed, identity=identity)
    print("mutation control: 18 changed observations rejected")


def test_unavailable_reason_and_no_leak(tmp_path):
    for case_id in PRIVATE:
        for original in _run(case_id, tmp_path):
            head = original["heads"][0]
            assert head["status"] == "unavailable"
            assert head["public_rows"] is None
            canary = ["canary" if primitive == "String" else 2
                      for _role, primitive in head["declared_roles"]]
            for field, value, message in (
                ("reason", "wrong-category", "unavailable reason"),
                ("private_source", "secret-source", "private source relation"),
                ("public_rows", [], "leaked rows"),
                ("rows", [canary], "raw relation|raw rows"),
                ("roles", [["wrong", "String"]], "raw relation|raw roles"),
            ):
                changed = deepcopy(original)
                changed["heads"][0][field] = value
                with pytest.raises(ComparisonError, match=message):
                    compare_case(_expected(case_id), changed,
                                 identity=_planned_identity(case_id, original["evaluator"]))


def test_complete_roster_and_measured_summary(tmp_path):
    runs = {case_id: _run(case_id, tmp_path) for case_id in MANIFEST["cases"]}
    expected = {case_id: _expected(case_id) for case_id in MANIFEST["cases"]}
    version = platform.python_version()
    for position, route in enumerate(("full-dispatch-v1", "selective-v1")):
        observations = [
            runs[case_id][0 if case_id == "unstratified" else position]
            for case_id in MANIFEST["cases"]
        ]
        identities = {
            case_id: _planned_identity(
                case_id, "model-validation-v1" if case_id == "unstratified" else route)
            for case_id in MANIFEST["cases"]
        }
        summary = summarize(expected, observations, identities=identities,
                            reference_version=MANIFEST["reference"].removeprefix("CPython "),
                            backend="python", version=version, evaluator=route)
        assert {key: summary[key] for key in (
            "planned", "executed", "matched", "refused", "missing", "errored",
            "mismatched",
        )} == {
            "planned": 18, "executed": 18, "matched": 12,
            "refused": 6, "missing": 0, "errored": 0, "mismatched": 0,
        }
        assert summary["qualified"] == (
            version == MANIFEST["reference"].removeprefix("CPython "))
        assert set(summary["features"]) == set(MANIFEST["cases"])
        assert summary["features"]["two-sample"]["matched"] == 1
        assert summary["features"]["missing"]["refused"] == 1
        assert all(item["planned"] == item["matched"] + item["refused"]
                   + item["missing"] + item["errored"] + item["mismatched"]
                   for item in summary["features"].values())
        print("C1 route", summary)
        print("C1 features", [(item["case_id"], item["heads"][0]["status"]
                               if item["heads"] else "intake-refusal")
                              for item in observations])
        changed = deepcopy(observations)
        changed[0]["heads"][0]["rows"] = [["a", 1]]
        result = summarize(expected, changed, identities=identities,
                           reference_version=version, backend="python",
                           version=version, evaluator=route)
        assert result["mismatched"] == 1 and result["matched"] == 11
        assert result["features"]["two-sample"]["mismatched"] == 1
        assert not result["qualified"]
        assert summarize(expected, observations[:-1], identities=identities,
                         reference_version=version, backend="python",
                         version=version, evaluator=route)["missing"] == 1
        errored = [*observations[:-1], {"case_id": observations[-1]["case_id"],
                                        "error": "execution-failed"}]
        assert summarize(expected, errored, identities=identities,
                         reference_version=version, backend="python",
                         version=version, evaluator=route)["errored"] == 1
        assert not summarize(expected, observations, identities=identities,
                             reference_version="other-version", backend="python",
                             version=version, evaluator=route)["qualified"]
        for invalid in ([*observations[:-1], observations[0]],
                        [*observations, observations[0]]):
            with pytest.raises(ComparisonError):
                compare_roster(list(MANIFEST["cases"]), invalid)
            with pytest.raises(ComparisonError):
                summarize(expected, invalid, identities=identities,
                          reference_version=version, backend="python",
                          version=version, evaluator=route)


@pytest.mark.parametrize("size", [5000, 10000])
def test_comparator_bound_and_last_row(size):
    roles = [["subject", "String"], ["result", "Integer"]]
    rows = [["wide-" + str(index).zfill(9) + "-λ" * 32, index]
            for index in range(size)]
    expected = {"head": "result", "roles": roles, "status": "complete",
                "answer": rows, "private_source": None, "private_reason": None,
                "raw": {"full-dispatch-v1": rows, "selective-v1": rows}}
    observation = {
        "case_id": "load", "backend": "python", "version": "measured",
        "evaluator": "full-dispatch-v1", "model_digest": "a" * 64,
        "population_digest": "b" * 64,
        "heads": [{
            "id": "result", "declared_roles": roles, "status": "complete",
            "reason": None, "roles": roles,
            "rows": rows[::-1], "private_reason": None,
            "private_source": None, "public_rows": rows,
        }],
    }
    started = time.monotonic()
    compare_case(expected, observation, identity=_identity(observation))
    elapsed = time.monotonic() - started
    assert elapsed < 30
    print("comparator", size, "rows", round(elapsed, 3), "seconds")
    changed = deepcopy(observation)
    changed["heads"][0]["rows"].append(["last-extra", size + 1])
    with pytest.raises(ComparisonError, match="typed relation mismatch|relation limit"):
        compare_case(expected, changed, identity=_identity(observation))


def test_row_limits_and_shuffled_declarations(tmp_path):
    model, population, _head = documents("two-sample")
    model["fact_types"].reverse()
    population["facts"] = {
        key: list(reversed(rows)) for key, rows in reversed(list(population["facts"].items()))
    }
    model_path = tmp_path / "model.orm.json"
    population_path = tmp_path / "population.json"
    model_path.write_bytes(encoded(model))
    population_path.write_bytes(encoded(population))
    with api.prepare_derivations(model_path, population_path) as snapshot:
        assert snapshot.evaluate(fact_types=["result"], max_rows=0) == [
            {"fact_type": "result", "status": "output-limit"}
        ]
        assert snapshot.evaluate(fact_types=["result"], max_rows=1) == [
            {"fact_type": "result", "status": "complete",
             "rows": [{"subject": "a", "result": 2}]}
        ]
    case = {
        "case_id": "two-sample", "model": model_path, "population": population_path,
        "head": "result",
        "model_digest": hashlib.sha256(encoded(model)).hexdigest(),
        "population_digest": hashlib.sha256(encoded(population)).hexdigest(),
    }
    for selective in (False, True):
        observation = observe(case, selective=selective)
        compare_case(_expected("two-sample"), observation,
                     identity={**_identity(observation),
                               "model_digest": case["model_digest"],
                               "population_digest": case["population_digest"]})
    domain_model, domain_population, _head = documents("domain-zero")
    model_path.write_bytes(encoded(domain_model))
    population_path.write_bytes(encoded(domain_population))
    with api.prepare_derivations(model_path, population_path) as snapshot:
        assert snapshot.evaluate(fact_types=["result"], max_rows=1)[0]["status"] == (
            "output-limit"
        )
        assert len(snapshot.evaluate(fact_types=["result"], max_rows=2)[0]["rows"]) == 2


def test_materialized_bytes_and_malformed_identity(tmp_path):
    case = materialize("two-sample", tmp_path / "case")
    for kind in ("model", "population"):
        path = case[kind]
        original = path.read_bytes()
        path.write_bytes(original + b" ")
        with pytest.raises(ComparisonError, match="stale " + kind + " bytes"):
            observe(case, selective=True)
        path.write_bytes(original)
    observation = observe(case, selective=True)
    with pytest.raises(ComparisonError, match="invalid identity"):
        compare_case(_expected("two-sample"), observation, identity={})
    with pytest.raises(ComparisonError, match="stale model_digest"):
        compare_case(_expected("two-sample"), observation,
                     identity={**_planned_identity("two-sample", "selective-v1"),
                               "model_digest": "0" * 64})


def test_public_response_validation_on_real_evaluate(tmp_path, monkeypatch):
    complete = materialize("two-sample", tmp_path / "complete")
    unavailable = materialize("missing", tmp_path / "unavailable")
    original_evaluate = PreparedDerivations.evaluate
    for change, case, message in (
        (lambda item: item.update(fact_type="wrong"), complete, "public head identity"),
        (lambda item: item["rows"][0].update(extra="canary"), complete, "public role keys"),
        (lambda item: item.update(rows=[{"canary": "leak"}]),
         unavailable, "public unavailable shape"),
    ):
        def patched(snapshot, *, change=change, **kwargs):
            response = deepcopy(original_evaluate(snapshot, **kwargs))
            change(response[0])
            return response

        with monkeypatch.context() as patcher:
            patcher.setattr(PreparedDerivations, "evaluate", patched)
            with pytest.raises(ComparisonError, match=message):
                observe(case, selective=True)


def test_exact_intake_inventory(tmp_path, monkeypatch):
    case = materialize("unstratified", tmp_path / "intake")
    original_load = case_helpers.load_model

    def extra_issue(path):
        try:
            return original_load(path)
        except ModelValidationError as error:
            issue = ValidationIssue(path="fact_types", message="extra",
                                    rule_id="semantic:extra")
            raise ModelValidationError([*error.issues, issue]) from error

    with monkeypatch.context() as patcher:
        patcher.setattr(case_helpers, "load_model", extra_issue)
        with pytest.raises(ComparisonError, match="intake issue inventory"):
            observe_intake_refusal(case)


def test_distinguishing_control_inputs():
    _semi_model, semi_population, _ = documents("semi")
    assert semi_population["facts"]["seed"] == [{"subject": "a"}]
    assert semi_population["facts"]["result"] == [{"subject": "b"}]
    union_model, union_population, _ = documents("union-repeat")
    clauses = union_model["fact_types"][-1]["derivation_rule"]["clauses"]
    assert clauses[0] != clauses[1]
    assert union_population["facts"]["pair"] == [{"left": "b", "right": "a"}]
    negative_model, negative_population, _ = documents("join-negative")
    assert {row["subject"] for row in negative_population["facts"]["proof_base"]} == {
        "a", "b"}
    assert negative_population["facts"]["excluded_base"] == [{"subject": "b"}]
    assert negative_model["fact_types"][-1]["derivation_rule"]["negate"]
