"""`gnd export pyrel` never exports a model that `gnd validate` rejects (issue 489)."""
from __future__ import annotations

import copy
import json
import shutil
from pathlib import Path

import pytest
from pyrel_export_support import REPO, cli

from gnd import api
from gnd.export.emit import render_pyrel
from gnd.export.pyrel_runtime import ExportInputError
from gnd.model import load_model

EXPENSE = REPO / "tests/fixtures/public-transition-trace/expense/v2_expense.orm.yaml"
REFERENCE = REPO / "tests/fixtures/rof4-accept-identities/models/reference"


def unknown_top_level_key(model):
    model["trace_rules"] = [{"id": "read_before_cancel"}]


def unknown_operation_key(model):
    model["operations"][0]["trace_rules"] = [{"id": "read_before_cancel"}]


def unknown_object_type_key(model):
    model["object_types"][0]["no_such_key"] = True


def dangling_object_type(model):
    model["fact_types"][0]["roles"][0]["object_type"] = "no_such_object_type"


def dangling_operation_fact_type(model):
    effect = next(e for op in model["operations"] for e in op["effects"] if "assert" in e)
    effect["assert"]["fact_type"] = "no_such_fact_type"


def missing_version(model):
    del model["version"]


def reading_without_its_roles(model):
    model["fact_types"][0]["reading"] = "nothing happens"


MUTATIONS = [unknown_top_level_key, unknown_operation_key, unknown_object_type_key,
             dangling_object_type, dangling_operation_fact_type, missing_version,
             reading_without_its_roles]


@pytest.mark.parametrize("mutate", MUTATIONS, ids=lambda m: m.__name__)
def test_a_model_validate_rejects_is_not_exported(tmp_path: Path, mutate) -> None:
    valid = json.loads(EXPENSE.read_text())
    model = copy.deepcopy(valid)
    mutate(model)
    path = tmp_path / "model.orm.json"
    path.write_text(json.dumps(valid))
    assert api._run_validate(str(path)).exit_code == 0, "the unmutated model must be valid"
    render_pyrel(path)
    path.write_text(json.dumps(model))
    refused = api._run_validate(str(path))
    assert refused.exit_code == 3

    result = cli(str(path), "--out", str(tmp_path / "program.py"), cwd=tmp_path)

    assert result.returncode == 3, result.stdout + result.stderr
    assert str(refused.error) in result.stderr
    assert "Traceback" not in result.stderr
    assert sorted(p.name for p in tmp_path.iterdir()) == ["model.orm.json"]


@pytest.mark.parametrize("damage", ["changed", "missing"])
def test_an_unbindable_reference_population_is_not_exported(tmp_path: Path, damage: str) -> None:
    root = tmp_path / "model"
    shutil.copytree(REFERENCE, root)
    path = root / "model.orm.yaml"
    render_pyrel(path)
    for declared in load_model(path).reference_populations:
        population = root / declared["path"]
        if damage == "missing":
            population.unlink()
        else:
            population.write_bytes(population.read_bytes() + b"\n")
    refused = api._run_validate(str(path))
    assert refused.exit_code == 3
    with pytest.raises(ExportInputError) as error:
        render_pyrel(path)
    assert str(refused.error) in str(error.value)
