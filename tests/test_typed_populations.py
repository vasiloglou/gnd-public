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
