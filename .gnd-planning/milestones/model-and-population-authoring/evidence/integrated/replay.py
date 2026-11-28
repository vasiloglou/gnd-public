"""Run with the repository interpreter from the checkout root."""
import hashlib
import json
import runpy
import subprocess
import sys
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from ruamel.yaml import YAML

from gnd import api
from gnd.model import load_model

FIXTURE = Path("tests/fixtures/typed-populations/structured.orm.yaml")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replay():
    with TemporaryDirectory() as directory:
        root = Path(directory)
        path = root / "authoring.orm.json"
        doc = YAML(typ="safe").load(FIXTURE.read_text())
        facts = doc["fact_types"]
        metadata = {"source": "user-supplied", "modality": "alethic", "status": "confirmed",
                    "provenance": {"user_quote":"Each event key occurs at most once."}}
        doc["defaults"] = {"constraints": metadata}
        facts[0]["constraints"] = [{"type":"uniqueness","roles":["key"]}]
        facts[0].pop("reading")
        facts[0]["generate_reading"] = True
        facts[1]["derivation_rule"] = [facts[1]["derivation_rule"]]
        path.write_text(json.dumps(doc))
        original = digest(path)
        explicit = deepcopy(doc)
        del explicit["defaults"]
        event, region = explicit["fact_types"]
        event["constraints"][0].update(metadata)
        del event["generate_reading"]
        event["reading"] = "event {key:key}"
        region["derivation_rule"] = {"clauses": region["derivation_rule"]}
        other = root / "explicit.json"
        other.write_text(json.dumps(explicit))
        assert load_model(path).model_dump() == load_model(other).model_dump()
        origin = load_model(path).constraint_default_origins[0]
        project = root / "authored-project"
        command = [str(Path(sys.executable).with_name("gnd")), "codegen", str(path),
                   "--out", str(project), "--typed-rows"]
        subprocess.run(command, capture_output=True, check=True)
        source = next(project.glob("*/typed_rows.py"))
        typed = runpy.run_path(str(source))
        key = typed["Value_key"](id=7, region="eu")
        rows = [typed["Row_event"](key), typed["Row_observed_region"]("eu")]
        pop = typed["make_population"](rows, covers=["event", "observed_region"])
        data = pop.to_document()
        pp = root / "claims.json"
        pp.write_text(json.dumps(data))
        assert typed["read_population"](pp).rows == tuple(rows)
        results = {}
        for name in ("original","reordered","wrong-claim","duplicate"):
            if name == "reordered":
                data["facts"]["event"][0]["key"] = {"region":"eu", "id":7}
            elif name == "wrong-claim":
                data["facts"]["observed_region"][0]["region"] = "us"
            elif name == "duplicate":
                data["facts"]["observed_region"][0]["region"] = "eu"
                data["facts"]["event"].append({"key":{"id":7,"region":"eu"}})
            pp.write_text(json.dumps(data))
            report = api.check(path, pp)
            results[name] = [report["exit_code"], report["verdicts"][0]["verdict"],
                             report["derivations"][0]["verdict"]]
            baseline = api.check(other, pp)
            for field in ("exit_code", "verdicts", "derivations"):
                assert baseline[field] == report[field]
        assert results == {"original":[0,"pass","pass"],"reordered":[0,"pass","pass"],
                           "wrong-claim":[1,"pass","fail"],"duplicate":[1,"fail","pass"]}
        extension = next(project.glob("references/*.md"))
        extension.write_text("Keep this project-specific explanation.\n")
        before = digest(extension), digest(source)
        subprocess.run(command, check=True, capture_output=True)
        assert before == (digest(extension), digest(source)) and digest(path) == original
        return {"source_sha256":original,"fixture_sha256":digest(FIXTURE), "origin_fields":sorted(origin.fields),
                "explicit_source_sha256":digest(other), "full_native_verdicts_equal":True,
                "generated_before":before[1], "generated_after":digest(source),
                "equivalent_explicit_model":True,"typed_roundtrip":True,"results":results,
                "authored_extension_sha256":before[0],"generated_bytes_stable_on_regeneration":True}


if __name__ == "__main__":
    print(json.dumps(replay(), sort_keys=True, indent=2))
