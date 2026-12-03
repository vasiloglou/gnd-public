"""Entity correspondence admission, interpretation and restart on the public reader."""

import hashlib
import json
from copy import deepcopy

import pytest
from support.cli_runner import run_main

from gnd.evolve.consolidation import step


def workspace(tmp_path):
    names = ["Parcel", "Consignment", "Shipment"]
    objects = [{"id": "code", "kind": "value", "primitive": "String"}]
    objects += [{"id": n.lower(), "kind": "entity", "name": n,
                 "reference": {"mode": "popular", "value_type": "code"}} for n in names]
    model = {"version": 1, "object_types": objects, "fact_types": [
        {"id": "travels", "reading": "{Parcel} travels",
         "roles": [{"role_name": "cargo", "object_type": "parcel"}]}]}
    path = tmp_path / "model.json"
    path.write_text(json.dumps(model))
    members = [n.lower() for n in names]
    group = {"members": members, "relation": "equivalent", "rationale": "One physical package.",
             "evidence": [{"member": m, "declaration": m, "bearing": "supports"} for m in members]}
    manifest = {"version": 1, "model_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "groups": [group]}
    return path, manifest


def submit(path, manifest, *options):
    sidecar = path.with_name("nominations.json")
    sidecar.write_text(json.dumps(manifest))
    return run_main(["consolidate", "candidates", str(path), "--nominations", str(sidecar), *options])


def test_inventory_replay_and_empty_compatibility(tmp_path):
    path, manifest = workspace(tmp_path)
    legacy = run_main(["consolidate", "candidates", str(path)])
    empty = submit(path, {**manifest, "groups": []})
    assert empty.returncode == legacy.returncode == 0
    assert empty.stdout == legacy.stdout
    result = submit(path, manifest, "--inventory")
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert {row["id"] for row in report["inventory"]} == {
        "parcel", "consignment", "shipment", "code", "travels"
    }
    group, = report["groups"]
    assert group["signal"] == "nominated"
    sidecar = path.with_name("nominations.json")
    current = step(path, nominations_path=sidecar)
    assert current["group"] == group
    decision = {"actor": "tester", "action": "leave", "model_sha256": manifest["model_sha256"],
                "group_id": group["group_id"], "evidence_sha256": group["evidence_sha256"]}
    outcome = step(path, decision=decision, nominations_path=sidecar)
    assert outcome["decision"]["assessment"] == group["assessment"]
    manifest["groups"][0]["rationale"] = "The same individually shipped item."
    manifest["groups"][0]["members"].reverse()
    manifest["groups"][0]["evidence"].reverse()
    assert submit(path, manifest).returncode == 0
    assert step(path, nominations_path=sidecar)["reason"] == "no-eligible-group"
    next(e for e in manifest["groups"][0]["evidence"] if e["member"] == "parcel")["declaration"] = "travels"
    assert submit(path, manifest).returncode == 0
    assert step(path, nominations_path=sidecar)["reason"] == "needs-decision"


@pytest.mark.parametrize("change", ["unknown", "value", "repeat", "conflict", "span", "digest", "version"])
def test_invalid_file_refuses_without_changes(tmp_path, change):
    path, manifest = workspace(tmp_path)
    before = path.read_bytes()
    g = manifest["groups"][0]
    if change == "unknown":
        g["members"][0] = "unknown"
    elif change == "value":
        g["members"][0] = "code"
    elif change == "repeat":
        manifest["groups"].append(deepcopy(g))
    elif change == "conflict":
        distinct = {**g, "relation": "distinct", "members": g["members"][:2], "evidence": g["evidence"][:2]}
        manifest["groups"].append(distinct)
    elif change == "span":
        g["evidence"][0]["span"] = {"document_sha256": "a"*64, "start": 0, "end": 1}
    elif change == "digest":
        manifest["model_sha256"] = "0"*64
    elif change == "version":
        manifest["version"] = True
    assert submit(path, manifest).returncode == 3
    assert path.read_bytes() == before
    assert not (tmp_path/".gnd-consolidation").exists()


@pytest.mark.parametrize("limit", ["items", "pairs"])
def test_nominated_budget_exact_and_one_less(tmp_path, limit):
    path, manifest = workspace(tmp_path)
    full = submit(path, manifest)
    work = json.loads(full.stdout)["work"][limit]
    assert work > 0
    assert submit(path, manifest, "--max-"+limit, str(work)).stdout == full.stdout
    partial = submit(path, manifest, "--max-"+limit, str(work-1))
    assert partial.returncode == 19
    assert step(path, nominations_path=path.with_name("nominations.json"),
                **{"max_"+limit: work-1})["reason"] == limit+"-limit"


def test_physical_locator_checks_documents_and_only_attached_bindings(tmp_path):
    from pathlib import Path

    corpus = (Path(__file__).resolve().parents[1] /
              ".gnd-planning/milestones/cross-model-consolidation/evidence/CC1/freshness")
    path = tmp_path / "model.json"
    path.write_bytes((corpus / path.name).read_bytes())
    manifest = json.loads((corpus / "nominations.json").read_bytes())
    source = tmp_path / "source.txt"
    source.write_bytes((corpus / source.name).read_bytes())
    sidecar = tmp_path / "nominations.json"

    def report():
        manifest["model_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        response = submit(path, manifest, "--document", str(source))
        assert response.returncode == 0, response.stderr
        return next(g for g in json.loads(response.stdout)["groups"] if g["signal"] == "nominated")

    first = report()
    cited = next(e for e in first["assessment"]["evidence"] if "span" in e)
    assert len(cited["binding_digests"]) == 2
    doc = json.loads(path.read_bytes())
    fact = doc["fact_types"][0]
    fact["sample_population"].append({"cycle": "9"})
    path.write_text(json.dumps(doc))
    assert report()["evidence_sha256"] == first["evidence_sha256"]
    fact["sample_population"][1] = {"cycle": "10"}
    path.write_text(json.dumps(doc))
    assert report()["evidence_sha256"] != first["evidence_sha256"]
    source.write_text("changed")
    assert submit(path, manifest, "--document", str(source), "--max-pairs", "0").returncode == 3
    source.unlink()
    assert submit(path, manifest, "--document", str(source)).returncode == 66
    with pytest.raises(FileNotFoundError):
        step(path, nominations_path=sidecar, document_paths=[source])
    assert not (tmp_path / ".gnd-consolidation").exists()
    response = submit(path, {**manifest, "model_sha256": "0"*64}, "--document", str(source))
    assert response.returncode == 3 and b"stale" in response.stderr
    manifest["groups"][0]["evidence"][0]["declaration"] = "trains"
    response = submit(path, manifest, "--document", str(source))
    assert response.returncode == 3 and b"structural connection" in response.stderr


def test_seed_direction_and_root_inventory(tmp_path):
    path, manifest = workspace(tmp_path)
    model = json.loads(path.read_bytes())
    seed = tmp_path / "library.json"
    pinned = model["object_types"].pop()
    seed.write_text(json.dumps({"version": 1, "object_types": [model["object_types"].pop(0), pinned],
                                "fact_types": []}))
    model.update(version=5, source={"kind": "fixture"}, includes=[
        {"id": "library", "path": seed.name, "sha256": hashlib.sha256(seed.read_bytes()).hexdigest()}])
    path.write_text(json.dumps(model))
    manifest["model_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    g = manifest["groups"][0]
    g.update(relation="subtype", members=["parcel", "shipment"])
    g["evidence"] = [e for e in g["evidence"] if e["member"] in g["members"]]
    response = submit(path, manifest, "--inventory")
    assert response.returncode == 0, response.stderr
    report = json.loads(response.stdout)
    assert {r["id"] for r in report["inventory"] if not r["root_owned"]} == {"code", "shipment"}
    assert report["groups"][0]["allowed_actions"] == ["leave", "link-subtype"]
    g["members"].reverse()
    response = submit(path, manifest)
    assert json.loads(response.stdout)["groups"][0]["allowed_actions"] == ["leave"]


def test_reviewed_leave_restricts_merge_without_nominations(tmp_path):
    import test_consolidation_loop as loop
    import test_evolve_additive_policy as policy

    from gnd.evolve import EvolutionService

    path, manifest = workspace(tmp_path)
    model = json.loads(path.read_bytes())
    one, two = model["object_types"][1:3]
    # Make a legacy signal eligible, but below the nomination's score at first.
    one["name"] = "CountrysideMigrations"
    two["name"] = "CountrysideMigration"
    model["fact_types"] = []
    path.write_text(json.dumps(model))
    (tmp_path / "model.verbalization.txt").write_text("original")
    manifest["model_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    group = manifest["groups"][0]
    group.update(members=[one["id"], two["id"]], relation="distinct", evidence=group["evidence"][:2])
    # If the legacy score is higher, submit the leave before introducing the similar names.
    one["name"] = "Parcel"
    path.write_text(json.dumps(model))
    manifest["model_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    assert submit(path, manifest).returncode == 0
    sidecar = path.with_name("nominations.json")
    offered = step(path, nominations_path=sidecar)
    leave = step(path, nominations_path=sidecar, decision=loop.decision(offered, "leave"))["decision"]
    sidecar.unlink()
    one["name"] = "CountrysideMigrations"
    path.write_text(json.dumps(model))
    offered = step(path)
    assert offered["group"]["signal"] == "near-name"
    contrary, = offered["contrary_evidence"]
    assert contrary["id"] == leave["id"] and contrary["verified"] is False
    service = EvolutionService(model_path=path, evidence_root=tmp_path)
    op = policy._op("delete", policy._element("object_types", one["id"]), before=one)
    proposal = policy._proposal(path.read_text(), (op,))
    preview = service.preview(proposal)
    preview = service.preview(proposal, accepted_blast_radius_sha256=preview.blast_radius.report_sha256)
    choice = loop.decision(offered, "merge", preview=preview.model_dump(mode="json"))
    with pytest.raises(ValueError, match="explicit supersession"):
        step(path, decision=choice)
    choice.update(supersedes=[leave["id"]], supersession_reason="The catalog owner confirmed one identity.")
    completed = step(path, decision=choice)["decision"]
    assert completed["superseded_evidence"][0]["assessment"] == leave["assessment"]
    assert completed["supersession_reason"] == choice["supersession_reason"]


def test_pinned_merge_survives_pending_recovery(tmp_path, monkeypatch):
    import test_consolidation_loop as loop
    import test_evolve_additive_policy as policy

    from gnd.evolve import EvolutionService

    path, manifest = workspace(tmp_path)
    model = json.loads(path.read_bytes())
    seed = tmp_path / "seed.json"
    code, local, _, pinned = model["object_types"]
    seed_bytes = json.dumps({"version": 1, "object_types": [code, pinned], "fact_types": []}).encode()
    seed.write_bytes(seed_bytes)
    model.update(version=5, source={"kind": "fixture"}, object_types=[local], fact_types=[], includes=[
        {"id": "seed", "path": seed.name, "sha256": hashlib.sha256(seed_bytes).hexdigest()}])
    path.write_text(json.dumps(model))
    manifest["model_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    group = manifest["groups"][0]
    group.update(members=[local["id"], pinned["id"]], evidence=[group["evidence"][i] for i in (0, 2)])
    sidecar = path.with_name("nominations.json")
    (tmp_path / "model.verbalization.txt").write_text("original")
    assert submit(path, manifest).returncode == 0
    first = step(path, nominations_path=sidecar)
    service = EvolutionService(model_path=path, evidence_root=tmp_path)
    op = policy._op("delete", policy._element("object_types", local["id"]), before=local)
    proposal = policy._proposal(path.read_text(), (op,))
    preview = service.preview(proposal)
    preview = service.preview(proposal, accepted_blast_radius_sha256=preview.blast_radius.report_sha256)
    choice = loop.decision(first, "merge", preview=preview.model_dump(mode="json"))

    def interrupt(*_args):
        raise RuntimeError("interrupted after publication")

    with monkeypatch.context() as patch:
        patch.setattr(EvolutionService, "finalize", interrupt)
        with pytest.raises(RuntimeError, match="after publication"):
            step(path, decision=choice, nominations_path=sidecar)
    assert step(path, nominations_path=sidecar)["reason"] == "completed"
    assert step(path, nominations_path=sidecar, decision=choice)["reason"] == "already-completed"
    with pytest.raises(ValueError, match="stale nomination"):
        step(path, nominations_path=sidecar)
    assert seed.read_bytes() == seed_bytes


def test_large_equivalence_stops_before_expanding_all_pairs(tmp_path):
    import time

    from gnd.evolve.candidates import discover_candidates
    from gnd.model import load_model

    path, _ = workspace(tmp_path)
    doc = json.loads(path.read_bytes())
    base = doc["object_types"][1]
    members = [f"concept{i}" for i in range(2000)]
    doc["object_types"] = [doc["object_types"][0], *[{**base, "id": ident, "name": chr(0x4e00 + i)}
                                              for i, ident in enumerate(members)]]
    doc["fact_types"] = []
    path.write_text(json.dumps(doc))
    model = load_model(path)
    group = {"relation": "equivalent", "members": members, "rationale": "One comparable type.",
             "evidence": [{"member": m, "declaration": m, "bearing": "supports"} for m in members]}
    assert discover_candidates(model, max_pairs=1)["work"]["pairs"] == 0
    start = time.monotonic()
    report = discover_candidates(model, nominations=[group], max_pairs=1)
    assert report["reason"] == "pairs-limit" and report["work"]["pairs"] == 1
    assert time.monotonic() - start < 8


@pytest.mark.parametrize("relation", ["subtype", "overlap", "distinct", "uncertain"])
def test_non_equivalence_refuses_object_merge_before_journal(tmp_path, relation):
    import test_consolidation_loop as loop
    import test_evolve_additive_policy as policy

    from gnd.evolve import EvolutionService

    path, manifest = workspace(tmp_path)
    doc = json.loads(path.read_bytes())
    removed = doc["object_types"][2]
    sidecar = path.with_name("nominations.json")
    g = manifest["groups"][0]
    g.update(members=g["members"][:2], evidence=g["evidence"][:2], relation=relation)
    assert submit(path, manifest).returncode == 0
    before = path.read_bytes()
    current = step(path, nominations_path=sidecar)
    (tmp_path / "model.verbalization.txt").write_text("original")
    service = EvolutionService(model_path=path, evidence_root=tmp_path)
    op = policy._op("delete", policy._element("object_types", removed["id"]), before=removed)
    proposal = policy._proposal(path.read_text(), (op,))
    review = service.preview(proposal)
    accepted = service.preview(proposal, accepted_blast_radius_sha256=review.blast_radius.report_sha256)
    decision = loop.decision(current, "merge", preview=accepted.model_dump(mode="json"))
    with pytest.raises(ValueError, match="action conflicts"):
        step(path, nominations_path=sidecar, decision=decision)
    assert before == path.read_bytes()
    assert not (tmp_path / ".gnd-consolidation").exists()


def test_schema_roundtrip_uses_eligible_ids_and_closed_locator(tmp_path):
    from jsonschema import Draft202012Validator

    from gnd.evolve.nominations import nomination_schema

    path, manifest = workspace(tmp_path)
    result = submit(path, manifest, "--inventory")
    report = json.loads(result.stdout)
    declaration = next(row for row in report["inventory"] if row["id"] == manifest["groups"][0]["members"][0])
    declaration["spans"].append({"document_sha256": "a"*64, "start": 0, "end": 1, "excerpt_sha256": "1"*64})
    schema = nomination_schema(report)
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    assert validator.is_valid(manifest)
    group = manifest["groups"][0]
    group["evidence"][0]["span"] = {"document_sha256": "a"*64, "start": 0, "end": 1}
    assert validator.is_valid(manifest)
    original = group["evidence"][0]["declaration"]
    group["evidence"][0]["declaration"] = "travels"
    assert not validator.is_valid(manifest)
    group["evidence"][0]["declaration"] = original
    group["evidence"][0]["span"]["excerpt_sha256"] = "1"*64
    assert not validator.is_valid(manifest)
    del group["evidence"][0]["span"]
    group["members"][0] = "code"
    assert not validator.is_valid(manifest)


def test_unrelated_merge_preserves_rebound_leave(tmp_path):
    import test_consolidation_loop as loop
    import test_evolve_additive_policy as policy

    from gnd.evolve import EvolutionService

    path, manifest = workspace(tmp_path)
    doc = json.loads(path.read_bytes())
    spare = {"id": "spare", "kind": "entity", "reference": {"mode": "popular", "value_type": "code"}}
    doc["object_types"].append(spare)
    path.write_text(json.dumps(doc))
    (tmp_path / "model.verbalization.txt").write_text("initial")
    manifest["model_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    captured = deepcopy(manifest["groups"][0])
    captured.update(members=["shipment", "consignment"], evidence=captured["evidence"][1:])
    manifest["groups"] = [captured]
    sidecar = path.with_name("nominations.json")
    assert submit(path, manifest).returncode == 0
    current = step(path, nominations_path=sidecar)
    reviewed = loop.decision(current, "leave")
    assert step(path, nominations_path=sidecar, decision=reviewed)["reason"] == "completed"
    unrelated = {"members": ["parcel", "spare"], "relation": "equivalent", "rationale": "Reviewed aliases.",
                 "evidence": [{"member": m, "declaration": m, "bearing": "supports"} for m in ("parcel", "spare")]}
    manifest["groups"].append(unrelated)
    assert submit(path, manifest).returncode == 0
    current = step(path, nominations_path=sidecar)
    assert set(current["group"]["members"]) == {"parcel", "spare"}
    service = EvolutionService(model_path=path, evidence_root=tmp_path)
    op = policy._op("delete", policy._element("object_types", "spare"), before=spare)
    proposal = policy._proposal(path.read_text(), (op,))
    review = service.preview(proposal)
    accepted = service.preview(proposal, accepted_blast_radius_sha256=review.blast_radius.report_sha256)
    result = step(path, nominations_path=sidecar, decision=loop.decision(
        current, "merge", preview=accepted.model_dump(mode="json")))
    assert result["reason"] == "completed"
    manifest.update(groups=[captured], model_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    assert submit(path, manifest).returncode == 0
    assert step(path, nominations_path=sidecar)["reason"] == "no-eligible-group"
    captured["relation"] = "distinct"
    assert submit(path, manifest).returncode == 0
    assert step(path, nominations_path=sidecar)["reason"] == "needs-decision"
    journal, = (tmp_path / ".gnd-consolidation").rglob("decisions.json")
    assert [r["action"] for r in json.loads(journal.read_bytes())["completed"]] == ["leave", "merge"]


def test_reviewed_leave_follows_a_removed_member_to_its_survivor(tmp_path):
    import test_consolidation_loop as loop
    import test_evolve_additive_policy as policy

    from gnd.evolve import EvolutionService

    path, manifest = workspace(tmp_path)
    model = json.loads(path.read_bytes())
    model["fact_types"] = []
    path.write_text(json.dumps(model))
    (tmp_path / "model.verbalization.txt").write_text("initial")
    sidecar = path.with_name("nominations.json")

    def offer(members, relation):
        manifest.update(model_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), groups=[{
            "members": members, "relation": relation, "rationale": "Identity was assessed by the cataloguer.",
            "evidence": [{"member": m, "declaration": m, "bearing": "supports"} for m in members]}])
        assert submit(path, manifest).returncode == 0
        return step(path, nominations_path=sidecar)

    first = offer(["parcel", "consignment"], "distinct")
    left = step(path, nominations_path=sidecar, decision=loop.decision(first, "leave"))["decision"]
    second = offer(["parcel", "shipment"], "equivalent")
    assert "contrary_evidence" not in second
    removed = model["object_types"][1]
    service = EvolutionService(model_path=path, evidence_root=tmp_path)
    op = policy._op("delete", policy._element("object_types", "parcel"), before=removed)
    proposal = policy._proposal(path.read_text(), (op,))
    review = service.preview(proposal)
    accepted = service.preview(proposal, accepted_blast_radius_sha256=review.blast_radius.report_sha256)
    step(path, nominations_path=sidecar, decision=loop.decision(
        second, "merge", preview=accepted.model_dump(mode="json")))
    third = offer(["consignment", "shipment"], "equivalent")
    contrary, = third["contrary_evidence"]
    assert contrary["id"] == left["id"]
    assert {m for options in contrary["current_endpoints"] for m in options} == {"consignment", "shipment"}


def test_global_constraint_and_reference_type_change_reopen_review(tmp_path):
    path, manifest = workspace(tmp_path)
    model = json.loads(path.read_bytes())
    model["fact_types"].append({"id": "moves", "reading": "{Consignment} moves",
                                "roles": [{"role_name": "cargo", "object_type": "consignment"}]})
    group = manifest["groups"][0]
    group.update(members=["parcel", "consignment"], relation="uncertain", evidence=group["evidence"][:2])
    for e, fact in zip(group["evidence"], ("travels", "moves"), strict=True):
        e["declaration"] = fact

    def digest():
        path.write_text(json.dumps(model))
        manifest["model_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        result = submit(path, manifest)
        assert result.returncode == 0, result.stderr
        return next(g["evidence_sha256"] for g in json.loads(result.stdout)["groups"] if g["signal"] == "nominated")

    original = digest()
    # A global cardinality on an object affects every fact played by it.
    model["constraints"] = [{"type": "cardinality", "scope": "object", "object_type": "parcel", "bound": {"min": 1},
                             "source": "user-supplied", "status": "confirmed", "modality": "alethic",
                             "provenance": {"user_note": "At least one parcel is registered."}}]
    constrained = digest()
    assert constrained != original
    model["object_types"][0]["primitive"] = "Integer"
    assert digest() != constrained


@pytest.mark.parametrize("case, expected", [
    ("missing", 66), ("oversized", 3), ("malformed", 3), ("nonfinite", 3), ("nonarray", 3),
])
def test_invalid_nomination_input_exit_bands(tmp_path, case, expected):
    from gnd import input_policy
    from gnd.evolve.consolidation import main

    path, manifest = workspace(tmp_path)
    sidecar = tmp_path / "input.json"
    before = path.read_bytes()
    if case == "oversized":
        with sidecar.open("wb") as output:
            output.truncate(input_policy.MAX_BYTES + 1)
    elif case == "nonarray":
        manifest["groups"][0]["members"] = "parcel"
        sidecar.write_text(json.dumps(manifest))
    elif case == "nonfinite":
        sidecar.write_text(json.dumps(manifest).replace('"version": 1', '"version": NaN'))
    elif case == "malformed":
        sidecar.write_text('{"groups":')
    result = run_main(["consolidate", "candidates", str(path), "--nominations", str(sidecar)])
    assert result.returncode == expected
    assert main([str(path), "--nominations", str(sidecar)]) == 3
    assert path.read_bytes() == before
    assert not (tmp_path / ".gnd-consolidation").exists()


def test_bad_pin_refuses_before_budget_and_all_seed_group_refuses(tmp_path):
    path, manifest = workspace(tmp_path)
    seed = tmp_path / "seed.json"
    original = json.loads(path.read_bytes())
    seed.write_text(json.dumps(original))
    root = {"version": 5, "source": {"kind": "fixture"}, "object_types": [], "fact_types": [],
            "includes": [{"id": "verified", "path": seed.name, "sha256": hashlib.sha256(seed.read_bytes()).hexdigest()}]}
    path.write_text(json.dumps(root))
    manifest["model_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    refused = submit(path, manifest)
    assert refused.returncode == 3 and b"root-owned" in refused.stderr
    seed.write_bytes(seed.read_bytes() + b" ")
    refused = submit(path, manifest, "--max-items", "0")
    assert refused.returncode == 3 and b"hash-mismatch" in refused.stderr


def test_each_document_may_use_its_full_limit(tmp_path):
    from gnd.evolve.nominations import _verify_documents

    raw = b"a" * (6 * 1024 * 1024)
    first = tmp_path / "first.txt"
    second = tmp_path / "second.txt"
    first.write_bytes(raw)
    second.write_bytes(b"b" + raw[1:])
    required = [(hashlib.sha256(path.read_bytes()).hexdigest(), 0, 1, hashlib.sha256(letter).hexdigest())
                for path, letter in ((first, b"a"), (second, b"b"))]
    _verify_documents(required, [first, second])
    _verify_documents(required, [second, first])


def test_unreviewed_contrary_claim_on_a_near_name_merge(tmp_path):
    import test_consolidation_loop as loop
    import test_evolve_additive_policy as policy

    from gnd.evolve import EvolutionService

    path, manifest = workspace(tmp_path)
    model = json.loads(path.read_bytes())
    removed, survivor = model["object_types"][2:]
    removed["name"], survivor["name"] = "RegisteredShipment", "RegisteredShipments"
    path.write_text(json.dumps(model))
    (tmp_path / "model.verbalization.txt").write_text("initial")
    manifest["model_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    g = manifest["groups"][0]
    g.update(members=g["members"][1:], evidence=g["evidence"][1:], relation="distinct")
    assert submit(path, manifest).returncode == 0
    sidecar = path.with_name("nominations.json")
    current = step(path, nominations_path=sidecar)
    assert current["group"]["signal"] == "near-name"
    refusal, = current["contrary_evidence"]
    assert not refusal["reviewed_leave"] and refusal["verified"]
    service = EvolutionService(model_path=path, evidence_root=tmp_path)
    op = policy._op("delete", policy._element("object_types", removed["id"]), before=removed)
    proposal = policy._proposal(path.read_text(), (op,))
    preview = service.preview(proposal)
    preview = service.preview(proposal, accepted_blast_radius_sha256=preview.blast_radius.report_sha256)
    decision = loop.decision(current, "merge", preview=preview.model_dump(mode="json"))
    with pytest.raises(ValueError, match="explicit supersession"):
        step(path, nominations_path=sidecar, decision=decision)
    decision.update(supersedes=[refusal["id"]], supersession_reason="Cataloguer verified the common identity.")
    result = step(path, nominations_path=sidecar, decision=decision)
    assert result["decision"]["superseded_evidence"] == [refusal]


def test_reversed_subtype_proposal_refused(tmp_path):
    import test_consolidation_loop as loop
    import test_evolve_additive_policy as policy

    from gnd.evolve import EvolutionService

    path, manifest = workspace(tmp_path)
    model = json.loads(path.read_bytes())
    narrow, broad = model["object_types"][1:3]
    (tmp_path / "model.verbalization.txt").write_text("initial")
    g = manifest["groups"][0]
    g.update(members=g["members"][:2], evidence=g["evidence"][:2], relation="subtype")
    assert submit(path, manifest).returncode == 0
    sidecar = path.with_name("nominations.json")
    current = step(path, nominations_path=sidecar)
    service = EvolutionService(model_path=path, evidence_root=tmp_path)
    op = policy._op("modify", policy._element("object_types", broad["id"]), before=broad,
                    after={**broad, "subtype_of": [narrow["id"]], "inherits_reference": False})
    proposal = policy._proposal(path.read_text(), (op,))
    preview = service.preview(proposal)
    decision = loop.decision(current, "link-subtype", preview=preview.model_dump(mode="json"))
    with pytest.raises(ValueError, match="subtype direction"):
        step(path, nominations_path=sidecar, decision=decision)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == manifest["model_sha256"]
    assert not (tmp_path / ".gnd-consolidation").exists()
