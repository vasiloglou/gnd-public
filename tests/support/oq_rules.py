"""Independent inputs for question-rule and claim tests."""
from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from support.oq_regression import CASE, EXPECTED, load_yaml

RULES = CASE / "rules" / "questions.rules.json"


def question_cases(key: dict[str, list[dict[str, Any]]] | None = None) -> dict[str, Any]:
    """One case for each instance of the regression questions, expecting the rows of KEY (the answer key)."""
    key = load_yaml(EXPECTED / "answers.yaml")["answers"] if key is None else key
    return {"format": "gnd-question-cases-v1", "cases": [
        {"id": instance["id"], "question": question["id"], "parameters": instance["parameters"],
         "expect": key[instance["id"]]}
        for question in load_yaml(CASE / "questions.yaml")["questions"] for instance in question["instances"]]}


def rule_closure(rules: dict[str, Any], fact_type: str) -> list[str]:
    """FACT_TYPE and the fact types of the rules file RULES it reads, however far down, in the file's order."""
    from gnd.model_queries import named_fact_types

    declared = {fact["id"]: fact for fact in rules["fact_types"]}
    found, waiting = {fact_type}, [fact_type]
    while waiting:
        for name in named_fact_types(declared[waiting.pop()].get("derivation_rule")) & set(declared) - found:
            found.add(name)
            waiting.append(name)
    return [name for name in declared if name in found]


def write_rules_model(source: Path, workspace: Path, rules: dict[str, Any], only: list[str] | None = None) -> Path:
    """A copy of the model at SOURCE under WORKSPACE that declares what the rules file RULES declares.

    With ONLY, it declares just those fact types of the file.
    """
    workspace.mkdir(parents=True, exist_ok=True)
    model = load_yaml(source)
    model["object_types"].extend(rules.get("object_types", []))
    model["fact_types"].extend(fact for fact in rules["fact_types"] if only is None or fact["id"] in only)
    references = source.parent / "references"
    if references.is_dir():
        shutil.copytree(references, workspace / "references", dirs_exist_ok=True)
    target = workspace / "model.orm.yaml"
    target.write_text(json.dumps(model, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return target
