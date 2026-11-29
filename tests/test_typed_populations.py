import hashlib
import json
import runpy
from pathlib import Path

import pytest

from gnd import api
from gnd.codegen.service import _cmd_codegen
from gnd.population import PopulationLoadError

MODEL = Path(__file__).parent / "fixtures/typed-populations/events.orm.yaml"


def test_generated_typed_population(tmp_path):
    project = tmp_path / "events-project"
    assert _cmd_codegen(str(MODEL), str(project), typed_rows=True) == 0
    typed_path = next(project.glob("*/typed_rows.py"))
    typed = runpy.run_path(str(typed_path))
    legacy = runpy.run_path(str(typed_path.with_name("tools.py")))
    row = typed["Row_event"](key="region:7", seq=1)
    bundle = typed["make_population"]([row], covers=["event", "import"])
    assert bundle.rows == (row,)
    assert typed["Row_import_"](from_="abc").from_ == "abc"
    raw = bundle.to_document()
    raw["facts"]["import"] = []
    path = tmp_path / "input.json"
    path.write_text(json.dumps(raw))
    read = typed["read_population"](path)
    assert read.rows == bundle.rows and read.to_document() == raw
    assert read.to_document()["population"]["covers"] == ["event", "import"]
    assert "pending" not in read.to_document()["facts"]
    assert api.check(MODEL, path)["exit_code"] == 0
    for kwargs in ({"key": {}, "seq": 1}, {"key": "foo", "seq": True}, {"key": "foo"},
                   {"key": "foo", "seq": 1, "extra": 2}):
        with pytest.raises((ValueError, TypeError)):
            typed["Row_event"](**kwargs)
    assert legacy["event"]({}, 1) == {"key": {}, "seq": 1}
    for roles in ({"key": "a"}, {"key": {}, "seq": 1}, {"key": "b", "seq": 1, "extra": 2}):
        path.write_text(json.dumps({**raw, "facts": {"event": [roles]}}))
        with pytest.raises(PopulationLoadError):
            typed["read_population"](path)
    del raw["population"]["covers"]
    path.write_text(json.dumps(raw))
    with pytest.raises(ValueError, match="explicit covers"):
        typed["read_population"](path)
    other = tmp_path / "other.yaml"
    other.write_text(MODEL.read_text().replace("account-events", "other-events"))
    with pytest.raises(ValueError, match="regeneration"):
        typed["make_population"]([], covers=[], model_path=other)
    extension = next(project.glob("references/*md"))
    extension.write_text("Owner-authored extension.\n")
    def hashes():
        return tuple(hashlib.sha256(p.read_bytes()).hexdigest() for p in (extension, typed_path))
    before = hashes()
    assert _cmd_codegen(str(MODEL), str(project), typed_rows=True) == 0
    assert hashes() == before


def test_portable_calls_and_opaque_values(tmp_path, monkeypatch):
    import os

    here = Path.cwd()
    project = tmp_path / "typed-project"
    relative = os.path.relpath(MODEL, here)
    assert _cmd_codegen(relative, str(project), typed_rows=True) == 0
    monkeypatch.chdir(tmp_path)
    typed = runpy.run_path(str(next(project.glob("*/typed_rows.py"))))
    marker = typed["OpaqueValue"]("unobserved")
    row = typed["Row_event"](key=marker, seq=2)
    pop = typed["make_population"]([row], covers=["event"], model_id="account-events",
                                   instances={"n": [2]}, label="boundary")
    document = pop.to_document()
    assert document["format_version"] == 2
    assert document["facts"]["event"][0]["key"] == {"$opaque": "unobserved"}
    assert document["instances"] == {"n": [2]}
    path = tmp_path / "opaque.json"
    path.write_text(json.dumps(document))
    loaded = typed["read_population"](path)
    assert loaded.rows == (row,) and loaded.to_document() == document


def test_builtin_type_names_as_roles(tmp_path):
    model = tmp_path / "symbols.orm.yaml"
    model.write_text(MODEL.read_text().replace("role_name: key", "role_name: str")
                     .replace("role_name: seq", "role_name: int"))
    project = tmp_path / "symbols-project"
    assert _cmd_codegen(str(model), str(project), typed_rows=True) == 0
    path = next(project.glob("*/typed_rows.py"))
    typed = runpy.run_path(str(path))
    assert typed["Row_event"](str="k", int=2).int == 2
