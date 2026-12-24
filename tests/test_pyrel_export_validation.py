"""`gnd export pyrel` never exports a model that `gnd validate` rejects (issue 489)."""
from __future__ import annotations

import copy
import json
import shutil
import sys
from pathlib import Path

import pytest
from pyrel_export_support import REPO, cli
from test_mc1_model_includes import save, write_case

from gnd import api
from gnd.export.emit import render_pyrel
from gnd.export.pyrel_runtime import ExportInputError
from gnd.model import load_model

EXPENSE = REPO / "tests/fixtures/public-transition-trace/expense/v2_expense.orm.yaml"
REFERENCE = REPO / "tests/fixtures/rof4-accept-identities/models/reference"


def unknown_top_level_key(model):
    model["no_such_section"] = [{"id": "read_before_cancel"}]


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


@pytest.mark.parametrize("missing", ["file", "folder"])
def test_a_model_moved_away_from_its_reference_files_names_what_is_missing(tmp_path: Path, missing: str) -> None:
    path = tmp_path / "model.orm.yaml"
    shutil.copy(REFERENCE / "model.orm.yaml", path)
    if missing == "file":
        (tmp_path / "references").mkdir()
    refused = api._run_validate(str(path))
    result = cli(str(path), "--out", str(tmp_path / "program.py"), cwd=tmp_path)
    assert (refused.exit_code, result.returncode) == (3, 3)
    assert str(refused.error) in result.stderr
    assert ("catalog.pop.json" if missing == "file" else "references") in result.stderr
    assert not (tmp_path / "program.py").exists()
    shutil.copytree(REFERENCE / "references", tmp_path / "references", dirs_exist_ok=True)
    assert cli(str(path), "--out", str(tmp_path / "program.py"), cwd=tmp_path).returncode == 0


def test_an_include_root_validate_rejects_is_not_exported(tmp_path: Path) -> None:
    path, own, _ = write_case(tmp_path)
    render_pyrel(path)
    own["trace_rules"] = []
    save(path, own)
    refused = api._run_validate(str(path))
    assert refused.exit_code == 3
    with pytest.raises(ExportInputError, match="trace_rules"):
        render_pyrel(path)


def test_an_unattended_model_validate_rejects_is_not_exported(tmp_path: Path) -> None:
    model = json.loads(EXPENSE.read_text())
    model["source"] = {"mode": "unattended"}
    path = tmp_path / "model.orm.json"
    path.write_text(json.dumps(model))
    refused = api._run_validate(str(path))
    assert refused.exit_code == 3
    with pytest.raises(ExportInputError) as error:
        render_pyrel(path)
    assert str(refused.error) in str(error.value)


def test_a_private_copy_finds_the_reference_files_beside_its_original(tmp_path: Path) -> None:
    # The application runner renders a captured copy in a temporary directory.
    original = tmp_path / "original"
    shutil.copytree(REFERENCE, original)
    copied = tmp_path / "copy" / "model.orm.yaml"
    copied.parent.mkdir()
    shutil.copy(original / "model.orm.yaml", copied)
    with pytest.raises(ExportInputError, match="references"):
        render_pyrel(copied)
    render_pyrel(copied, source_path=original / "model.orm.yaml")
    with (original / "model.orm.yaml").open("ab") as handle:
        handle.write(b"\n# edited\n")
    with pytest.raises(ExportInputError, match="changed while it was read"):
        render_pyrel(copied, source_path=original / "model.orm.yaml")


@pytest.mark.parametrize("route", ["proposal", "query"])
def test_the_application_runner_binds_references_at_the_original(tmp_path: Path, monkeypatch, route) -> None:
    from gnd.export import applications

    original = tmp_path / "original"
    shutil.copytree(REFERENCE, original)
    model, population = original / "model.orm.yaml", tmp_path / "input.json"
    population.write_text(json.dumps({"population": {"covers": []}, "facts": {}}))
    rendered = []

    def render(path, **options):
        rendered.append(render_pyrel(path, **options))
        raise ValueError("stop after rendering")

    monkeypatch.setattr(applications, "render_pyrel", render)
    monkeypatch.setattr(applications, "_preserve_source", lambda *args: None)
    if route == "proposal":
        def run():
            return applications.check_proposal(model, population, population, tmp_path / "out.json",
                                               native_python=sys.executable)
    else:
        def run():
            return applications.execute_application(model, population, tmp_path / "out.json",
                                                    native_python=sys.executable, query_script=population)
    assert run()["reason"] == "stop after rendering" and len(rendered) == 1
    shutil.rmtree(original / "references")
    result = run()
    assert result["exit_code"] == 3 and "references" in result["reason"] and len(rendered) == 1
