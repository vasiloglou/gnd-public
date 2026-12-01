"""GF3 public growth and single-model consolidation acceptance cases."""
import hashlib
import json
from copy import deepcopy
from pathlib import Path

import pytest
from support.cli_runner import run_main
from test_evolve_shape_matches import _apply_argv, _cli_workspace, _op, _preview_argv

FIX = Path(__file__).parent / "fixtures/kind-growth-feedback"
EXPECTED = json.loads((FIX / "expected.json").read_bytes())


def fixture(name):
    return json.loads((FIX / (name + ".orm.json")).read_bytes())


def discover(tmp, doc, *flags, code=0):
    path = tmp / "grown.json"
    raw = json.dumps(doc).encode()
    path.write_bytes(raw)
    r = run_main(["consolidate", "candidates", str(path), *flags])
    assert r.returncode == code, r.stderr
    assert path.read_bytes() == raw
    return json.loads(r.stdout)


def suggestions(report):
    return [g for g in report["groups"] if g["signal"] == "reading-substitution"]


def test_rank_distinct_templates(tmp_path):
    doc = fixture("grown")
    expected = EXPECTED["substitution"]
    groups = suggestions(discover(tmp_path, doc))
    assert [g["members"] for g in groups] == [e["members"] for e in expected]
    for group, exp in zip(groups, expected, strict=True):
        assert group["distinct_templates"] == len(exp["fact_pairs"])
        assert [[w["left_fact"], w["right_fact"]] for w in group["witnesses"]] == exp["fact_pairs"]
        assert [w["slot"] for w in group["witnesses"]] == exp["slots"]
    original = next(f for f in doc["fact_types"] if f["id"] == "fd")
    for i in range(10):
        doc["fact_types"].append(dict(original, id=f"repeat_{i}"))
    doc["fact_types"].reverse()
    assert suggestions(discover(tmp_path, doc)) == groups
    doc["fact_types"].append(dict(original, id="aaa"))
    revised = suggestions(discover(tmp_path, doc))
    assert revised[1]["distinct_templates"] == 1
    assert revised[1]["evidence_sha256"] != groups[1]["evidence_sha256"]


def test_partial(tmp_path):
    doc = fixture("grown")
    full = discover(tmp_path, doc)
    for field in ("items", "pairs"):
        flags = (f"--max-{field}", str(full["work"][field] - 1))
        part = discover(tmp_path, doc, *flags, code=19)
        assert not part["complete"] and part["reason"] == field + "-limit"
        assert part == discover(tmp_path, doc, *flags, code=19)


@pytest.fixture
def workspace(tmp_path):
    before = fixture("grown")
    added = next(f for f in before["fact_types"] if f["id"] == "reports")
    before["fact_types"].remove(added)
    paths = _cli_workspace(tmp_path, (_op("add", "fact_types", "reports", after=added),),
                           before_text=json.dumps(before))
    (tmp_path / "seed.json").write_bytes((FIX / "seed.orm.json").read_bytes())
    return paths


def args(paths):
    digest = hashlib.sha256((paths["workspace"] / "seed.json").read_bytes()).hexdigest()
    return ["--kind-report", "--seed-model", "seed.json", "--seed-sha256", digest]


def preview(paths, flags, code=0):
    r = run_main(_preview_argv(paths, *flags))
    assert r.returncode == code, (r.stderr, r.stdout)
    if code == 0:
        result = json.loads(r.stdout)
        return result["kind_report"]["seed_reuse"]


def test_seed_and_replay(workspace):
    report = preview(workspace, args(workspace))
    assert report["status"] == "complete"
    finding, = report["findings"]
    for k, value in EXPECTED["seed_reuse"][0].items():
        assert finding[k] == value
    assert (finding["seed_uses"], finding["grown_uses"]) == (1, 4)
    assert finding["seed_declaration"]["snapshot_sha256"] == report["seed"]["sha256"]
    claim = json.loads(workspace["preview"].read_bytes())
    assert finding["grown_declaration"]["snapshot_sha256"] == claim["candidate_model"]["sha256"]
    path = workspace["workspace"] / "seed.json"
    raw = path.read_bytes()
    path.write_bytes(raw + b" ")
    assert run_main(_apply_argv(workspace)).returncode == 3
    path.write_bytes(raw)
    result = run_main(_apply_argv(workspace))
    assert result.returncode == 0, result.stderr


def test_seed_states(workspace):
    assert preview(workspace, ["--kind-report"])["reason"] == "seed-not-supplied"
    workspace["preview"].unlink()
    flags = args(workspace)
    preview(workspace, flags[1:], 64)
    preview(workspace, flags[:3], 64)
    preview(workspace, [*flags[:-1], "0"*64], 3)
    preview(workspace, [*flags[:2], "missing", *flags[3:]], 66)
    preview(workspace, [*flags[:2], "../seed.json", *flags[3:]], 74)
    path = workspace["workspace"] / "seed.json"
    seed = fixture("seed")
    seed["object_types"].append(dict(deepcopy(seed["object_types"][1]), id="missing", name="Missing"))
    path.write_text(json.dumps(seed))
    assert preview(workspace, args(workspace))["reason"] == "seed-lineage-mismatch"
    path.write_text("this is invalid")
    preview(workspace, args(workspace), 3)


@pytest.mark.parametrize("change,match", [
    ("different-fixed", False), ("shifted", False), ("literal-case", False),
    ("punctuation", False), ("whitespace", False), ("qualified", False),
    ("nfc", True), ("value", False), ("inverse-only", False),
])
def test_forward_slot_identity(tmp_path, change, match):
    doc = fixture("grown")
    left, right = [deepcopy(f) for f in doc["fact_types"] if f["id"] in ("pf", "pm")]
    doc["fact_types"] = [left, right]
    if change in ("different-fixed", "value"):
        pos, player = (0, "Archive") if change == "different-fixed" else (1, "PublicationId")
        right["reading"] = right["reading"].replace("{Paper}" if pos == 0 else "{Method}", "{"+player+"}")
        right["roles"][pos]["object_type"] = "archive" if pos == 0 else "publication_id"
    elif change == "shifted":
        right["roles"].reverse()
        right["reading"] = "{Method} implements {Paper}"
    elif change == "nfc":
        left["reading"] = left["reading"].replace("implements", "é")
        right["reading"] = right["reading"].replace("implements", "e\u0301")
    elif change == "qualified":
        right["reading"] = right["reading"].replace("{Method}", "{Method:target}")
    else:
        right["reading"] = right["reading"].replace("implements", {
            "literal-case": "Implements", "punctuation": "implements:", "whitespace": "implements ",
            "inverse-only": "tests",
        }[change])
        if change == "inverse-only":
            left["inverse_reading"] = right["inverse_reading"] = "is implemented by"
    assert bool(suggestions(discover(tmp_path, doc))) == match


@pytest.mark.parametrize("change,expected", [
    ("seed-zero", True), ("seed-two", False), ("grown-one", False), ("grown-two", True),
    ("missing-row", False), ("different-wording", False), ("changed-reference", False),
])
def test_seed_thresholds_and_purpose(tmp_path, change, expected):
    grown = fixture("grown")
    paper = next(o for o in grown["object_types"] if o["id"] == "researchpaper")
    if change == "seed-zero":
        grown["fact_types"] = [f for f in grown["fact_types"] if f["id"] != "work_title"]
    elif change == "seed-two":
        grown["fact_types"].append(dict(grown["fact_types"][0], id="also_work"))
    elif change.startswith("grown-"):
        drop = {"introduces", "evaluates"} | ({"cites"} if change == "grown-one" else set())
        grown["fact_types"] = [f for f in grown["fact_types"] if f["id"] not in drop]
    elif change == "missing-row":
        del paper["description"]["row"]
    elif change == "different-wording":
        paper["description"]["row"] = "One research index."
    else:
        grown["object_types"].append(dict(grown["object_types"][0], id="other_id", name="OtherId"))
        paper["reference"]["value_type"] = "other_id"
    fact = next(f for f in grown["fact_types"] if f["id"] == "reports")
    grown["fact_types"].remove(fact)
    paths = _cli_workspace(tmp_path, (_op("add", "fact_types", "reports", after=fact),),
                           before_text=json.dumps(grown))
    (tmp_path / "seed.json").write_bytes((FIX / "seed.orm.json").read_bytes())
    reuse = preview(paths, args(paths))
    assert reuse["status"] == "complete" and bool(reuse["findings"]) == expected


def test_seed_include_change_refuses_replay(workspace):
    from test_mc1_model_includes import write_case

    root = workspace["workspace"]
    original = fixture("seed")
    _, declaration, child = write_case(root, original)
    (root / "seed.json").write_text(json.dumps(declaration))
    reuse = preview(workspace, args(workspace))
    finding, = reuse["findings"]
    assert finding["seed_declaration"]["origin"] == "includes[vocab]"
    before = workspace["model"].read_bytes()
    child.write_bytes(child.read_bytes() + b" ")
    assert run_main(_apply_argv(workspace)).returncode == 3
    assert workspace["model"].read_bytes() == before


def test_seed_budget_is_incomplete(workspace):
    from gnd.evolve.kinds import kind_evidence
    from gnd.evolve.models import SeedLocator
    from gnd.model import load_model

    grown = load_model(FIX / "grown.orm.json")
    seed_path = FIX / "seed.orm.json"
    locator = SeedLocator(path=seed_path.name, sha256=hashlib.sha256(seed_path.read_bytes()).hexdigest())
    seed = locator, load_model(seed_path)
    from gnd.evolve import EvolutionProposal

    proposal = EvolutionProposal.model_validate_json(workspace["proposal"].read_bytes())
    evidence = kind_evidence(grown, grown, proposal, limit=1, seed=seed)
    assert not evidence["complete"]
    assert evidence["seed_reuse"]["reason"] == "kind-limit" and evidence["seed_reuse"]["findings"] == []


def test_seed_with_inherited_reference(tmp_path):
    seed, grown = fixture("seed"), fixture("grown")
    child = {"id": "archival_work", "kind": "entity", "name": "ArchivalWork",
             "subtype_of": ["work"], "derivation": "asserted", "inherits_reference": True}
    seed["object_types"].append(child)
    grown["object_types"].append(child)
    added = grown["fact_types"].pop()
    paths = _cli_workspace(tmp_path, (_op("add", "fact_types", added["id"], after=added),),
                           before_text=json.dumps(grown))
    (tmp_path / "seed.json").write_text(json.dumps(seed))
    reuse = preview(paths, args(paths))
    assert [(r["seed_kind"], r["grown_kind"]) for r in reuse["findings"]] == [("work", "researchpaper")]


@pytest.mark.parametrize("limit", [0, 10, 10**6])
def test_seed_without_candidate_snapshot(limit):
    from gnd.evolve.kinds import kind_evidence
    from gnd.evolve.models import SeedLocator
    from gnd.model import load_model

    grown = load_model(FIX / "grown.orm.json")
    seed_path = FIX / "seed.orm.json"
    locator = SeedLocator(path=seed_path.name, sha256=hashlib.sha256(seed_path.read_bytes()).hexdigest())
    with pytest.raises(ValueError, match="candidate snapshot"):
        kind_evidence(grown, grown, limit=limit, seed=(locator, load_model(seed_path)))


@pytest.mark.parametrize("included", [{"method"}, {"method", "framework"}])
def test_substitution_pinned_ownership(tmp_path, included):
    from test_mc1_model_includes import write_case

    doc = fixture("grown")
    ids = included | {"publication_id"}
    path, root, _ = write_case(tmp_path, {
        "version": 1, "object_types": [o for o in doc["object_types"] if o["id"] in ids],
        "fact_types": [],
    })
    root.update(object_types=[o for o in doc["object_types"] if o["id"] not in ids], fact_types=doc["fact_types"])
    path.write_text(json.dumps(root))
    result = run_main(["consolidate", "candidates", str(path)])
    assert result.returncode == 0, result.stderr
    group = suggestions(json.loads(result.stdout))[0]
    assert group["members"] == ["framework", "method"]
    assert group["allowed_actions"] == (["leave", "merge"] if len(included) == 1 else ["leave"])


def test_seed_text_cites_reference(workspace):
    argv = _preview_argv(workspace, *args(workspace))
    argv[argv.index("--format") + 1] = "text"
    result = run_main(argv)
    assert result.returncode == 0, result.stderr
    line, = (line for line in result.stdout.decode().splitlines() if "researchpaper (4 facts)" in line)
    assert "(popular reference to publication_id)" in line


def test_equal_support_and_stale_decision(tmp_path):
    from test_consolidation_loop import decision

    from gnd.evolve.consolidation import step

    doc = fixture("grown")
    doc["fact_types"] = [f for f in doc["fact_types"] if f["id"] not in {"pf", "pm"}]
    groups = suggestions(discover(tmp_path, doc))
    assert [g["members"] for g in groups] == [["benchmark", "dataset"], ["framework", "method"]]
    path = tmp_path / "grown.json"
    current = step(path)
    while current["group"]["signal"] != "reading-substitution":
        step(path, decision=decision(current, "leave"))
        current = step(path)
    stale = decision(current, "leave", evidence_sha256="0" * 64)
    with pytest.raises(ValueError, match="decision differs from the current model or selected group"):
        step(path, decision=stale)


def test_repurposed_seed_and_citation_fields(workspace):
    seed_path = workspace["workspace"] / "seed.json"
    seed = json.loads(seed_path.read_bytes())
    finding, = preview(workspace, args(workspace))["findings"]
    for citation, document in [(finding["seed_declaration"], seed), (finding["grown_declaration"], fixture("grown"))]:
        obj = next(o for o in document["object_types"] if o["id"] == citation["object_id"])
        assert citation["fields"] == ["description.row", "reference.mode", "reference.value_type"]
        assert obj["description"]["row"].casefold() == finding["basis"]["row_meaning"]
        assert obj["reference"]["value_type"] == finding["basis"]["value_type"]
        assert obj["reference"]["mode"] == finding["basis"]["reference_mode"]
    workspace["preview"].unlink()
    next(o for o in seed["object_types"] if o["id"] == "work")["description"]["row"] = "One registered patent."
    seed_path.write_text(json.dumps(seed))
    assert preview(workspace, args(workspace))["reason"] == "seed-lineage-mismatch"
