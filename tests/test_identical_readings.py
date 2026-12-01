import json
from copy import deepcopy
from pathlib import Path

from support.cli_runner import run_main
from test_evolve_shape_matches import _apply_argv, _cli_workspace, _doc, _fact, _op, _preview_argv

from gnd.documents import Model
from gnd.model import load_model
from gnd.vocabulary import reading_collisions

MODEL = Path(__file__).parent / "fixtures/models/identical_readings.orm.yaml"


def test_validate_and_rank_distinct_ids():
    ids = [fact["id"] for fact in load_model(MODEL).fact_types]
    for flags in ([], ["--format", "json"]):
        result = run_main(["validate", str(MODEL), *flags])
        assert result.returncode == 0 and b"fact:identical-reading" in result.stdout
        assert all(identifier.encode() in result.stdout for identifier in ids)
    scan = run_main(["consolidate", "candidates", str(MODEL)])
    assert scan.returncode == 0
    facts = [g for g in json.loads(scan.stdout)["groups"] if g["kind"] == "fact"]
    assert facts[0]["signal"] == "identical" and facts[0]["members"] == ids
    assert all(g["score"] < facts[0]["score"] for g in facts[1:])
    limited = run_main(["consolidate", "candidates", str(MODEL), "--max-items", "0"])
    assert limited.returncode == 19 and not json.loads(limited.stdout)["complete"]


def test_groups_use_ordered_roles_and_partition_prior_keys():
    doc = load_model(MODEL).model_dump()
    base = deepcopy(doc["fact_types"][0])
    second = dict(deepcopy(base), id="b", reading=base["reading"] + ".")
    twin = dict(deepcopy(second), id="c")
    doc["fact_types"] += [second, twin]
    before = Model.model_validate(doc)
    assert reading_collisions(before, before=before) == []
    for fact in doc["fact_types"]:
        fact["reading"] = base["reading"]
    doc["fact_types"].extend([
        dict(base, id="new"), dict(base, id="reordered", roles=list(reversed(base["roles"]))),
        dict(base, id="repeat", roles=[base["roles"][0], base["roles"][0]]),
        dict(base, id="near", reading=base["reading"].upper()),
    ])
    group, = reading_collisions(Model.model_validate(doc), before=before)
    assert group["added"] == ("new",)
    assert ("b", "c") in group["prior_groups"] and len(group["prior_groups"]) == 2
    assert set(group["members"]) == {"b", "c", "new", *(f["id"] for f in before.fact_types)}


def test_preview_and_apply_new_collision(tmp_path):
    fact = _fact(_doc(), "order_has_memo")
    twin = dict(deepcopy(fact), id="other_memo")
    paths = _cli_workspace(tmp_path, (_op("add", "fact_types", twin["id"], after=twin),))
    result = run_main(_preview_argv(paths))
    assert result.returncode == 0, result.stdout + result.stderr
    collision, = json.loads(paths["preview"].read_bytes())["reading_collisions"]
    assert collision["added"] == ["other_memo"] and collision["prior_groups"] == [["order_has_memo"]]
    assert run_main(_apply_argv(paths)).returncode == 0


def test_edit_joins_existing_pair_without_quadratic_pairs(tmp_path):
    doc = _doc()
    fact = _fact(doc, "order_has_memo")
    doc["fact_types"].extend(dict(deepcopy(fact), id=f"memo_{i}") for i in range(30))
    before = dict(deepcopy(fact), id="changed", reading="{Order} received {Memo}")
    doc["fact_types"].append(before)
    operation = _op("modify", "fact_types", "changed", before=before, after=dict(before, reading=fact["reading"]))
    paths = _cli_workspace(tmp_path, (operation,), before_text=json.dumps(doc))
    result = run_main(_preview_argv(paths))
    assert result.returncode == 0, result.stdout + result.stderr
    group, = json.loads(paths["preview"].read_bytes())["reading_collisions"]
    assert len(group["members"]) == 32
    assert sorted(map(len, group["prior_groups"])) == [1, 31] and not group["added"]


def test_historical_preview_without_advisory_applies(tmp_path):
    from test_evolve_shape_matches import _rewrite

    fact = _fact(_doc(), "order_has_memo")
    twin = dict(deepcopy(fact), id="other_memo")
    paths = _cli_workspace(tmp_path, (_op("add", "fact_types", twin["id"], after=twin),))
    assert run_main(_preview_argv(paths)).returncode == 0
    _rewrite(paths, lambda payload: payload.pop("reading_collisions"))
    assert run_main(_apply_argv(paths)).returncode == 0


def test_frozen_legacy_preview_refuses_new_field():
    import pytest
    from pydantic import ValidationError
    from test_public_evolution_legacy_readers import _ROOT

    from gnd.evolve.models import EvolutionPreview, canonical_sha256

    document = json.loads((_ROOT / "legacy-preview.json").read_bytes())
    document["reading_collisions"] = []
    document["preview_sha256"] = canonical_sha256({k: v for k, v in document.items() if k != "preview_sha256"})
    with pytest.raises(ValidationError, match="reading_collisions"):
        EvolutionPreview.model_validate(document)

def test_identity_and_customer_validate():
    identity = run_main(["validate", str(MODEL), "--identity"])
    assert identity.returncode == 0
    header, document = identity.stdout.splitlines()
    assert header.startswith(b"MODEL IDENTITY sha256:")
    assert "warnings" not in json.loads(document)
    result = run_main(["--disclosure", "customer", "validate", str(MODEL), "--format", "json"])
    assert result.returncode == 0
    assert [w["rule_id"] for w in json.loads(result.stdout)["warnings"]] == ["fact:identical-reading"]


def test_rename_preserves_existing_collision(tmp_path):
    doc = _doc()
    fact = _fact(doc, "order_has_memo")
    twin = dict(deepcopy(fact), id="existing_twin")
    doc["fact_types"].append(twin)
    operation = _op("rename", "fact_types", twin["id"], before=twin, after=dict(twin, id="renamed_twin"))
    paths = _cli_workspace(tmp_path, (operation,), before_text=json.dumps(doc))
    result = run_main(_preview_argv(paths))
    assert result.returncode == 0, result.stdout + result.stderr
    assert "reading_collisions" not in json.loads(paths["preview"].read_bytes())


def test_large_loose_group_does_not_hide_exact_members(tmp_path):
    doc = load_model(MODEL).model_dump(exclude_none=True)
    exact_ids = sorted(f["id"] for f in doc["fact_types"])
    seed = doc["fact_types"][0]
    for i in range(40):
        doc["fact_types"].append(dict(deepcopy(seed), id=f"additional_{i}", reading=seed["reading"] + f" in study {i}"))
    from gnd.evolve.candidates import discover_candidates

    model = Model.model_validate(doc)
    all_groups = discover_candidates(model)
    facts = [g for g in all_groups["groups"] if g["kind"] == "fact"]
    assert facts[0]["signal"] == "identical" and facts[0]["members"] == exact_ids
    assert any(g["signal"] == "role-players" and len(g["members"]) == 42 for g in facts)
    partial = discover_candidates(model, max_items=1)
    assert not partial["complete"] and not partial["groups"]
