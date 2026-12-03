"""GF4 public exit and provenance regressions for #401 and #404."""
import hashlib
import json
import shutil
from pathlib import Path

import pytest
from support.cli_runner import run_main
from test_evolve_shape_matches import _cli_workspace, _op, _preview_argv

FIX = Path(__file__).parent / "fixtures/extraction-feedback"


def four_types():
    objects = [
        {"id": "benchmark", "name": "Benchmark", "kind": "entity",
         "reference": {"mode": "popular", "value_type": "name"}},
        {"id": "coffee_bench", "name": "CoffeeBench", "kind": "entity",
         "subtype_of": ["benchmark"], "inherits_reference": True, "derivation": "asserted"},
        {"id": "name", "name": "Name", "kind": "value", "primitive": "String"},
        {"id": "coffee_name", "name": "CoffeeName", "kind": "value", "primitive": "String"},
    ]
    facts = [{"id": "observed_" + obj["id"], "reading": "{" + obj["name"] + "} is observed",
              "roles": [{"role_name": "subject", "object_type": obj["id"]}]} for obj in objects[:2]]
    return {"version": 1, "object_types": objects, "fact_types": facts}


@pytest.mark.parametrize("flags", [[], ["--policy", "additive"], ["--kind-report"]])
@pytest.mark.parametrize("kind", ["identical", "formatting", "cancelling"])
def test_no_change(tmp_path, flags, kind):
    doc = four_types()
    coffee = doc["object_types"][1]
    other = dict(doc["object_types"][2], id="new_name", name="NewName")
    ops = (_op("modify", "object_types", coffee["id"], before=coffee, after=coffee),)
    if kind == "cancelling":
        ops = (_op("add", "object_types", "new_name", after=other, operation_id="add"),
               _op("delete", "object_types", "new_name", before=other, operation_id="remove"))
    paths = _cli_workspace(tmp_path, ops, before_text=json.dumps(doc))
    if kind == "identical":
        from gnd.discover.output import candidate_text
        paths = _cli_workspace(tmp_path, ops, before_text=candidate_text(doc))
        proposal = json.loads(paths["proposal"].read_bytes())
        assert proposal["candidate_model"]["sha256"] == hashlib.sha256(paths["model"].read_bytes()).hexdigest()
    result = run_main(_preview_argv(paths, *flags))
    assert result.returncode == 3 and b"evolve:no-change" in result.stderr, result.stderr
    assert not paths["preview"].exists() and not list(paths["records"].iterdir())


def test_no_change_leaves_validation_precedence(tmp_path):
    doc = four_types()
    coffee = doc["object_types"][1]
    before = dict(coffee, name="SomeOtherName")
    op = _op("modify", "object_types", coffee["id"], before=before, after=coffee)
    # Build a legal proposal, then provide the mismatched before declaration.
    from gnd.evolve import EvolutionProposal
    paths = _cli_workspace(tmp_path, (_op("modify", "object_types", coffee["id"], before=coffee, after=coffee),),
                           before_text=json.dumps(doc))
    original = json.loads(paths["proposal"].read_bytes())
    original["operations"] = [op.model_dump(mode="json")]
    paths["proposal"].write_text(EvolutionProposal.model_validate(original).model_dump_json())
    r = run_main(_preview_argv(paths))
    assert r.returncode == 3 and b"before" in r.stderr and b"evolve:no-change" not in r.stderr


@pytest.fixture
def handoff(tmp_path, monkeypatch):
    shutil.copytree(FIX, tmp_path, dirs_exist_ok=True)
    monkeypatch.chdir(tmp_path)
    assert run_main(["extract", "model.orm.yaml", "--out", "bundle"]).returncode == 0
    return tmp_path


def verify(model, code=0):
    result = run_main(["verify", str(model), "extracted.population.json", "--artifacts", "bundle", "--format", "json"])
    assert result.returncode == code, (result.stderr, result.stdout)
    return json.loads(result.stdout)


def test_verify_spelling_and_renamed_copy(handoff):
    base = verify("model.orm.yaml")
    renamed = handoff / "renamed.orm.yaml"
    shutil.copyfile("model.orm.yaml", renamed)
    link = handoff / "alias.yaml"
    link.symlink_to(renamed)
    for name in (handoff / "model.orm.yaml", "./model.orm.yaml", renamed, link):
        result = verify(name)
        assert result["extraction"] == base["extraction"]
        assert result["verdicts"] == base["verdicts"]
    renamed.write_bytes(renamed.read_bytes() + b" ")
    assert verify(renamed, 3)["issues"][0]["rule_id"] == "extraction:binding-mismatch"


@pytest.mark.parametrize("mutation", ["ambiguous", "artifact-link", "index-link", "escape", "header"])
def test_refuse_invalid_bindings(handoff, mutation):
    bundle = Path("bundle")
    index = next(bundle.glob("*.artifacts.json"))
    if mutation == "ambiguous":
        shutil.copyfile(index, bundle / "duplicate.artifacts.json")
    elif mutation in ("artifact-link", "index-link"):
        target = index if mutation == "index-link" else next(bundle.glob("*.projection.schema.json"))
        outside = handoff / "outside"
        target.rename(outside)
        target.symlink_to(outside)
    elif mutation == "escape":
        data = json.loads(index.read_bytes())
        data["artifacts"]["../outside"] = {"sha256": "0"*64}
        index.write_text(json.dumps(data))
    else:
        pop = Path("extracted.population.json")
        data = json.loads(pop.read_bytes())
        data["population"]["model"] = str(handoff / "model.orm.yaml")
        pop.write_text(json.dumps(data))
        side = pop.with_suffix(".extraction.json")
        data = json.loads(side.read_bytes())
        data["population_sha256"] = hashlib.sha256(pop.read_bytes()).hexdigest()
        side.write_text(json.dumps(data))
    result = verify("model.orm.yaml", 3)
    assert result["extraction"]["state"] == "failed"
    if mutation == "ambiguous":
        assert "ambiguous" in result["extraction"]["reason"]


def test_no_change_emits_requested_outcomes(tmp_path):
    doc = four_types()
    coffee = doc["object_types"][1]
    paths = _cli_workspace(tmp_path, (_op("modify", "object_types", coffee["id"], before=coffee, after=coffee),),
                           before_text=json.dumps(doc))
    report = paths["workspace"] / "outcomes.json"
    result = run_main(_preview_argv(paths, "--operation-outcomes", "--outcome-report", str(report)))
    assert result.returncode == 3 and not paths["preview"].exists()
    payload = json.loads(report.read_bytes())
    assert payload["refusal"]["gate"] == "no-change"
    assert payload["refusal"]["exit"] == 3 and "evolve:no-change" in payload["refusal"]["message"]
    assert [row["verdict"] for row in payload["operation_outcomes"]] == ["admitted"]


def test_unrelated_sibling_entries(handoff):
    Path("bundle/other.artifacts.json").write_text("[]")
    Path("bundle/directory.artifacts.json").mkdir()
    assert verify("model.orm.yaml")["extraction"]["state"] == "ran"


def test_named_bundle_allows_contained_artifact_link(handoff):
    from gnd.extract.service import _artifact_index_issue

    leaf = next(Path("bundle").glob("*.applicable.json"))
    target = leaf.with_name("saved-applicable.json")
    leaf.rename(target)
    leaf.symlink_to(target.name)
    assert _artifact_index_issue("model.orm.yaml", "bundle", (leaf.name,)) is None
