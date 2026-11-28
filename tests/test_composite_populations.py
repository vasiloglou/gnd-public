import json
import runpy
from copy import deepcopy
from pathlib import Path

import pytest
from ruamel.yaml import YAML

from gnd import api
from gnd.codegen.service import _cmd_codegen
from gnd.model import ModelValidationError, load_model
from gnd.population import PopulationLoadError, load_population

MODEL = Path(__file__).parent / "fixtures/typed-populations/structured.orm.yaml"


def document():
    return {"population": {"model": MODEL.name, "source": "fixture", "model_id": "structured-events",
                           "covers": ["event", "observed_region"]},
            "instances": {"key": [{"id": 3, "region": "eu"}]},
            "facts": {"event": [{"key": {"id": 3, "region": "eu"}}], "observed_region": [{"region": "eu"}]}}


def write(tmp_path, data, name="input.json"):
    path = tmp_path / name
    path.write_text(json.dumps(data))
    return path


def test_component_derivation_and_typed_round_trip(tmp_path):
    raw = document()
    path = write(tmp_path, raw)
    result = api.check(MODEL, path)
    assert result["exit_code"] == 0 and result["derivations"][0]["verdict"] == "pass"
    project = tmp_path / "structured-project"
    assert _cmd_codegen(str(MODEL), str(project), typed_rows=True) == 0
    typed = runpy.run_path(str(next(project.glob("*/typed_rows.py"))))
    value = typed["Value_key"](region="eu", id=3)
    rows = (typed["Row_event"](value), typed["Row_observed_region"]("eu"))
    assert typed["read_population"](path).rows == rows
    built = typed["make_population"](rows, covers=raw["population"]["covers"],
                                     instances=raw["instances"], model_id="structured-events")
    assert built.to_document()["facts"] == raw["facts"]
    assert api.check(MODEL, write(tmp_path, built.to_document()))["exit_code"] == 0
    with pytest.raises(ValueError):
        typed["Row_event"]({"region": "eu", "id": 3})
    with pytest.raises(ValueError):
        typed["Value_key"](region="eu", id=True)
    raw["facts"]["observed_region"][0]["region"] = "us"
    assert api.check(MODEL, write(tmp_path, raw))["exit_code"] == 1


@pytest.mark.parametrize("value, field", [({"region": "eu"}, "id"), ({"region": "eu", "id": True}, "id"),
                                          ({"region": "eu", "id": 1, "count": 0}, "count"),
                                          ("eu", "key"), ({"region": [], "id": 1}, "region")])
def test_invalid_fields(tmp_path, value, field):
    raw = document()
    raw["facts"]["event"][0]["key"] = value
    with pytest.raises(PopulationLoadError) as caught:
        load_population(write(tmp_path, raw), model=load_model(MODEL))
    assert any(issue.path.endswith("." + field) for issue in caught.value.issues)


def test_native_identity_and_unknown_component(tmp_path):
    model = YAML(typ="safe").load(MODEL.read_text())
    mirror = deepcopy(model["fact_types"][-1])
    mirror.update(id="mirror", reading="{Key} is mirrored", roles=[{"object_type":"key","role_name":"key"}])
    mirror["derivation_rule"]["head"] = {"key": "$k"}
    model["fact_types"].append(mirror)
    path = write(tmp_path, model, "mirror.json")
    raw = document()
    raw["population"]["covers"].append("mirror")
    raw["facts"]["mirror"] = [{"key": {"region": "eu", "id": 3}}]
    assert api.check(path, write(tmp_path, raw))["exit_code"] == 0
    raw["facts"]["mirror"][0]["key"]["id"] = 4
    assert api.check(path, write(tmp_path, raw))["exit_code"] == 1
    model["fact_types"][1]["derivation_rule"]["head"]["region"]["component"] = "unknown"
    with pytest.raises(ModelValidationError):
        load_model(write(tmp_path, model, "invalid.json"))


def test_scalar_constraints_and_unsupported_export_routes(tmp_path):
    from support.cli_runner import run_main

    model = YAML(typ="safe").load(MODEL.read_text())
    model["constraints"] = [{"type": "value", "object_type": "key", "allowed": ["eu"],
                             "modality": "alethic", "source":"user-supplied", "status":"confirmed",
                             "provenance":{"user_quote":"Only Europe."}}]
    with pytest.raises(ModelValidationError, match="scalar target"):
        load_model(write(tmp_path, model, "invalid.json"))
    for backend in ("ossie", "pyrel"):
        result = run_main(["export", backend, str(MODEL), "--out", str(tmp_path / backend)])
        assert result.returncode == 3 and b"composite" in result.stderr
    result = run_main(["verbalize", "population", str(MODEL), str(write(tmp_path, document()))])
    assert result.returncode == 3 and b"record" in result.stderr + result.stdout
