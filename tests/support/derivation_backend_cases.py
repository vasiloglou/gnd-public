"""Fresh reference and selective observations for C1."""

from __future__ import annotations

import hashlib
import json
import platform
from pathlib import Path

from gnd import api, extensions
from gnd.model import ModelValidationError, load_model
from gnd.population import load_population
from tests.support.derivation_backend_comparison import ComparisonError
from tests.support.derivation_backend_models import documents


def encoded(document):
    return (json.dumps(document, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":")) + "\n").encode("utf-8")


def materialize(case_id, folder):
    """Write deterministic inputs under a pytest temporary directory."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    model, population, head = documents(case_id)
    model_path = folder / "model.orm.json"
    population_path = folder / "population.json"
    model_bytes, population_bytes = encoded(model), encoded(population)
    model_path.write_bytes(model_bytes)
    population_path.write_bytes(population_bytes)
    return {
        "case_id": case_id,
        "model": model_path,
        "population": population_path,
        "head": head,
        "model_digest": hashlib.sha256(model_bytes).hexdigest(),
        "population_digest": hashlib.sha256(population_bytes).hexdigest(),
    }


def _declared_roles(model, head):
    object_types = {item["id"]: item["primitive"] for item in model.object_types
                    if item.get("primitive") is not None}
    fact = next(item for item in model.fact_types if item["id"] == head)
    return [[role["role_name"], object_types[role["object_type"]]]
            for role in fact["roles"]]


def _relation(relation):
    if relation is None:
        return None
    return {
        "roles": [list(role) for role in relation.roles],
        "rows": [list(row) for row in relation.rows],
    }


def _check_input_bytes(case):
    for kind in ("model", "population"):
        actual = hashlib.sha256(Path(case[kind]).read_bytes()).hexdigest()
        if actual != case[kind + "_digest"]:
            raise ComparisonError("stale " + kind + " bytes")


def _public_head(public, head, roles):
    if type(public) is not list or len(public) != 1 or type(public[0]) is not dict:
        raise ComparisonError("public head roster")
    item = public[0]
    if item.get("fact_type") != head:
        raise ComparisonError("public head identity")
    if item.get("status") == "complete":
        if set(item) != {"fact_type", "status", "rows"} or type(item["rows"]) is not list:
            raise ComparisonError("public complete shape")
        names = [name for name, _primitive in roles]
        rows = []
        for row in item["rows"]:
            if type(row) is not dict or set(row) != set(names):
                raise ComparisonError("public role keys")
            rows.append([row[name] for name in names])
        return item["status"], None, rows
    if item.get("status") == "unavailable":
        if set(item) != {"fact_type", "status", "reason"} or type(item["reason"]) is not str:
            raise ComparisonError("public unavailable shape")
        return item["status"], item["reason"], None
    raise ComparisonError("unexpected public status")


def observe(case, *, selective):
    """Capture typed rows before public projection, and the public outcome.

    The reference invokes the full dispatch. The selective path invokes the
    prepared snapshot and captures the private relation before evaluate drops
    primitive tags. Each observation is a real run over freshly loaded paths.
    """
    _check_input_bytes(case)
    model = load_model(case["model"])
    population = load_population(case["population"], model=model)
    head = case["head"]
    declared_roles = _declared_roles(model, head)
    with api.prepare_derivations(case["model"], case["population"]) as snapshot:
        if selective:
            heads, base = snapshot._selection((head,))
            relations = extensions._calculate_prepared_relations(
                snapshot._model, base, heads=heads
            )
        else:
            relations, _verdicts = extensions._evaluate_derivations_dispatch(
                model, population
            )
        public = snapshot.evaluate(fact_types=[head], max_rows=10000)
    _check_input_bytes(case)
    status, reason, public_rows = _public_head(public, head, declared_roles)
    failure = getattr(relations, "unavailable", {}).get(head)
    return {
        "case_id": case["case_id"],
        "backend": "python",
        "version": platform.python_version(),
        "evaluator": "selective-v1" if selective else "full-dispatch-v1",
        "model_digest": case["model_digest"],
        "population_digest": case["population_digest"],
        "heads": [{
            "id": head,
            "declared_roles": declared_roles,
            "status": status,
            "reason": reason,
            "roles": _relation(relations.get(head))["roles"]
            if relations.get(head) is not None else None,
            "rows": _relation(relations.get(head))["rows"]
            if relations.get(head) is not None else None,
            "private_reason": failure.reason if failure is not None else None,
            "private_source": failure.source_relation if failure is not None else None,
            "public_rows": public_rows,
        }],
    }


def observe_intake_refusal(case):
    """Validation refusal is an executed, separately counted observation."""
    _check_input_bytes(case)
    try:
        load_model(case["model"])
    except ModelValidationError as error:
        issues = [issue.rule_id for issue in error.issues]
        if issues != ["semantic:derivation-unstratified"] or error.warnings:
            raise ComparisonError("intake issue inventory") from error
    else:
        raise AssertionError("unstratified input unexpectedly validated")
    _check_input_bytes(case)
    return {
        "case_id": case["case_id"],
        "backend": "python",
        "version": platform.python_version(),
        "evaluator": "model-validation-v1",
        "model_digest": case["model_digest"],
        "population_digest": case["population_digest"],
        "heads": [],
        "intake_reason": issues[0],
    }
