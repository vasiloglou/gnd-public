"""One terminal decision per group, with restart through an interrupted publication."""

import json
from copy import deepcopy
from hashlib import sha256

import pytest
import test_evolve_additive_policy as policy
from ruamel.yaml import YAML

from gnd.evolve import EvolutionService
from gnd.evolve.consolidation import step


def workspace(tmp_path):
    value = {"id": "code", "kind": "value", "primitive": "Integer", "name": "Code"}
    facts = []
    for identifier, text, number in (("listed", "code 2", 2), ("archived", "code 3", 3)):
        digest = sha256(text.encode()).hexdigest()
        (tmp_path / (identifier + ".txt")).write_text(text)
        span = {"document_sha256": digest, "start": 0, "end": len(text), "excerpt_sha256": digest}
        facts.append({"id": identifier, "reading": "{Code} is listed",
            "roles": [{"role_name": "code", "object_type": "code"}],
            "sample_population": [{"code": number}],
            "provenance": {"spans": [span], "sample_spans": [{"row": 0, "span": span}]}})
    doc = {"version": 1, "source": {"kind": "fixture"}, "object_types": [value], "fact_types": facts}
    path = tmp_path / "model.orm.json"
    path.write_text(json.dumps(doc))
    (tmp_path / "model.verbalization.txt").write_text("initial\n")
    return path, doc


def decision(info, action, **more):
    group = info["group"]
    return {"model_sha256": info["model_sha256"], "group_id": group["group_id"],
            "evidence_sha256": group["evidence_sha256"], "actor": "owner:fixture", "action": action, **more}


def next_reference_group(path):
    """Leave advisory reading groups before exercising reference-type mutation."""
    info = step(path)
    while info["group"]["signal"] == "reading-substitution":
        assert step(path, decision=decision(info, "leave"))["reason"] == "completed"
        info = step(path)
    return info


def merge(path, doc, *, preserve=True, extra=()):
    source, target = doc["fact_types"]
    after = deepcopy(target)
    if preserve:
        after["sample_population"].extend(deepcopy(source["sample_population"]))
        after["provenance"]["sample_spans"].append({"row": 1, "span": source["provenance"]["spans"][0]})
    ops = (policy._op("modify", policy._element("fact_types", target["id"]), before=target, after=after),
           policy._op("delete", policy._element("fact_types", source["id"]), before=source, operation_id="remove"))
    proposal = policy._proposal(path.read_text(), ops + extra)
    service = EvolutionService(model_path=path, evidence_root=path.parent, allowed_project_root=path.parent)
    reviewed = service.preview(proposal)
    approved = service.preview(proposal, accepted_blast_radius_sha256=reviewed.blast_radius.report_sha256)
    return {"preview": approved.model_dump(mode="json"), "moves": [{"source": source["id"], "target": target["id"],
                "roles": {"code": "code"}}]}


@pytest.mark.parametrize("interrupt", [False, True])
def test_leave_merge_and_recover(tmp_path, monkeypatch, interrupt):
    path, doc = workspace(tmp_path)
    first = step(path)
    leave = decision(first, "leave")
    left = step(path, decision=leave)
    assert left["reason"] == "completed"
    assert step(path, decision=leave)["reason"] == "already-completed"
    second = step(path)
    assert second["group"]["group_id"] != first["group"]["group_id"]
    accept = decision(second, "merge", **merge(path, doc))
    if interrupt:
        def stop_after_publication(self, pending):
            raise RuntimeError("fixture interruption after apply")
        with monkeypatch.context() as m:
            m.setattr(EvolutionService, "finalize", stop_after_publication)
            with pytest.raises(RuntimeError, match="interruption"):
                step(path, decision=accept)
        result = step(path)
    else:
        result = step(path, decision=accept)
    assert result["reason"] == "completed"
    assert result["decision"]["after"] == sha256(path.read_bytes()).hexdigest()
    assert step(path, decision=accept)["reason"] == "already-completed"
    assert step(path)["reason"] == "no-eligible-group"
    final = json.loads(path.read_text())["fact_types"]
    assert len(final) == 1 and len(final[0]["sample_population"]) == 2
    assert {s["span"]["document_sha256"] for s in final[0]["provenance"]["sample_spans"]} == {
        f["provenance"]["spans"][0]["document_sha256"] for f in doc["fact_types"]}


def test_yaml_merge_preserves_sample_row_citations(tmp_path):
    json_path, doc = workspace(tmp_path)
    path = json_path.with_suffix(".yaml")
    writer = YAML()
    writer.representer.ignore_aliases = lambda data: True
    writer.dump(doc, path)
    info = step(path)
    step(path, decision=decision(info, "leave"))
    proposal = decision(step(path), "merge", **merge(path, doc))
    assert step(path, decision=proposal)["reason"] == "completed"
    merged, = YAML(typ="safe").load(path)["fact_types"]
    source, target = doc["fact_types"]
    assert merged["provenance"]["sample_spans"] == [
        {"row": i, "span": fact["provenance"]["sample_spans"][0]["span"]}
        for i, fact in enumerate((target, source))
    ]


def test_stale_or_incomplete_transfer_leaves_both_facts(tmp_path):
    path, doc = workspace(tmp_path)
    info = step(path)
    before = path.read_bytes()
    with pytest.raises(ValueError, match="lost a required|lost its source span"):
        step(path, decision=decision(info, "merge", **merge(path, doc, preserve=False)))
    with pytest.raises(ValueError, match="differs"):
        step(path, decision={**decision(info, "leave"), "model_sha256": "a" * 64})
    assert path.read_bytes() == before
    assert step(path, max_items=0)["reason"] == "items-limit"
    assert step(path, max_decisions=0)["reason"] == "decision-limit"


@pytest.mark.parametrize("target,accepted", [("customercodes", True), ("unrelated", False)])
def test_object_merge_redirects_roles_to_selected_survivor(tmp_path, target, accepted):
    path = tmp_path / "model.orm.json"
    types = [{"id": key, "name": key, "kind": "value", "primitive": "Integer"}
             for key in ("customercode", "customercodes", "unrelated")]
    fact = {"id": "listed", "reading": "{customercode} is listed",
            "roles": [{"role_name": "n", "object_type": "customercode"}], "sample_population": [{"n": 5}]}
    path.write_text(json.dumps({"version": 1, "object_types": types, "fact_types": [fact]}))
    (tmp_path / "model.verbalization.txt").write_text("original")
    info = step(path)
    assert set(info["group"]["members"]) == {"customercode", "customercodes"}
    new = deepcopy(fact)
    new.update(reading="{" + target + "} is listed")
    new["roles"][0]["object_type"] = target
    ops = (policy._op("modify", policy._element("fact_types", "listed"), before=fact, after=new),
           policy._op("delete", policy._element("object_types", "customercode"), before=types[0], operation_id="del"))
    service = EvolutionService(model_path=path, evidence_root=tmp_path)
    proposal = policy._proposal(path.read_text(), ops)
    preview = service.preview(proposal)
    review = service.preview(proposal, accepted_blast_radius_sha256=preview.blast_radius.report_sha256)
    choice = decision(info, "merge", preview=review.model_dump(mode="json"))
    if accepted:
        assert step(path, decision=choice)["reason"] == "completed"
        assert json.loads(path.read_text())["fact_types"][0]["roles"][0]["object_type"] == target
    else:
        before = path.read_bytes()
        with pytest.raises(ValueError, match="surviving group member"):
            step(path, decision=choice)
        assert path.read_bytes() == before


def test_recovery_matches_uninterrupted_history(tmp_path, monkeypatch):
    outcomes = []
    for interrupted in (False, True):
        folder = tmp_path / ("interrupted" if interrupted else "uninterrupted")
        folder.mkdir()
        path, doc = workspace(folder)
        first = step(path)
        step(path, decision=decision(first, "leave"))
        choice = decision(step(path), "merge", **merge(path, doc))
        if interrupted:
            def crash(self, state):
                raise RuntimeError("restart")
            with monkeypatch.context() as m:
                m.setattr(EvolutionService, "finalize", crash)
                with pytest.raises(RuntimeError, match="restart"):
                    step(path, decision=choice)
            step(path)
        else:
            step(path, decision=choice)
        journal = next((folder / ".gnd-consolidation").glob("*/decisions.json"))
        outcomes.append((path.read_bytes(), json.loads(journal.read_text()), step(path)))
    assert outcomes[0] == outcomes[1]


def test_changed_evidence_reopens_a_declined_group(tmp_path):
    path, doc = workspace(tmp_path)
    first = step(path)
    step(path, decision=decision(first, "leave"))
    changed = deepcopy(doc)
    changed["fact_types"][0]["provenance"]["spans"].append(doc["fact_types"][1]["provenance"]["spans"][0])
    path.write_text(json.dumps(changed))
    next_group = step(path)["group"]
    assert next_group["group_id"] == first["group"]["group_id"]
    assert next_group["evidence_sha256"] != first["group"]["evidence_sha256"]


def test_conflicting_transferred_values_refuse_publication(tmp_path):
    path, doc = workspace(tmp_path)
    for i, fact in enumerate(doc["fact_types"]):
        fact["roles"].append({"role_name": "value", "object_type": "code"})
        fact["reading"] = "{Code:code} denotes {Code:value}"
        fact["sample_population"][0] = {"code": 2, "value": i+1}
    doc["fact_types"][1]["constraints"] = [{"type": "uniqueness", "roles": ["code"],
        "modality": "deontic", "source": "user-supplied", "status": "confirmed",
        "provenance": {"rationale_world_fact": "Only one value per code."}}]
    path.write_text(json.dumps(doc))
    info = step(path)
    kwargs = merge(path, doc)
    kwargs["moves"][0]["roles"]["value"] = "value"
    before = path.read_bytes()
    with pytest.raises(ValueError, match="affected constraint"):
        step(path, decision=decision(info, "merge", **kwargs))
    assert path.read_bytes() == before


def located_growth_replay(tmp_path, monkeypatch, interrupted):
    from pathlib import Path

    from support.cli_runner import run_main

    from gnd.evolve import SourceDocumentLocator

    base = Path(__file__).parent / "fixtures/unattended/conforming.orm.yaml"
    doc = policy._doc(base.read_text())
    primary = doc["fact_types"][0]
    another = deepcopy(primary)
    another["id"] = "other_order"
    another.pop("constraints", None)
    another["sample_population"] = []
    another["provenance"]["sample_spans"] = []
    doc["fact_types"].append(another)
    text = json.dumps(doc)
    line = b"Order 10 belongs to customer 1."
    digest = sha256(line).hexdigest()
    span = {"document_sha256": digest, "start": 0, "end": len(line), "excerpt_sha256": digest}
    appended = deepcopy(another)
    appended["sample_population"] = [primary["sample_population"][0]]
    appended["provenance"]["sample_spans"] = [{"row": 0, "span": span}]
    operations = (policy._op("add", SourceDocumentLocator(sha256=digest),
                             after={"sha256": digest, "label": "second"}, operation_id="declare"),
                  policy._op("modify", policy._element("fact_types", another["id"]), before=another, after=appended))
    paths = policy._cli_workspace(tmp_path, operations, before_text=text)
    source = tmp_path / "second.txt"
    source.write_bytes(line)
    args = ("--policy", "additive", "--sample-document", str(source))
    assert run_main(policy._preview_argv(paths, *args)).returncode == 0
    assert run_main(policy._apply_argv(paths, *args)).returncode == 0
    path = paths["model"]
    desired = {another["id"], primary["id"]}
    info = step(path)
    declined = info["group"]["group_id"]
    step(path, decision=decision(info, "leave"))
    info = step(path)
    assert info["group"]["group_id"] != declined
    while set(info["group"]["members"]) != desired:
        step(path, decision=decision(info, "leave"))
        info = step(path)
    target = deepcopy(primary)
    target["provenance"]["sample_spans"].append({"row": len(target["sample_population"]), "span": span})
    target["sample_population"].append(primary["sample_population"][0])
    ops = (policy._op("modify", policy._element("fact_types", primary["id"]), before=primary, after=target),
           policy._op("delete", policy._element("fact_types", another["id"]), before=appended, operation_id="remove"))
    service = EvolutionService(model_path=path, evidence_root=paths["records"])
    proposal = policy._proposal(path.read_text(), ops, proposal_id="merge-orders")
    preview = service.preview(proposal)
    approved = service.preview(proposal, accepted_blast_radius_sha256=preview.blast_radius.report_sha256)
    roles = {r["role_name"]: r["role_name"] for r in primary["roles"]}
    chosen = decision(info, "merge", preview=approved.model_dump(mode="json"),
                      moves=[{"source": another["id"], "target": primary["id"], "roles": roles}])
    if interrupted:
        def crash(service, state):
            raise RuntimeError("after model publication")
        with monkeypatch.context() as patch:
            patch.setattr(EvolutionService, "finalize", crash)
            with pytest.raises(RuntimeError, match="after model publication"):
                step(path, decision=chosen)
        completed = step(path)
    else:
        completed = step(path, decision=chosen)
    assert completed["decision"]["conformance_exit"] == 0
    result = policy._doc(path.read_text())["fact_types"][0]
    assert result["sample_population"][0] == result["sample_population"][-1]
    assert result["provenance"]["sample_spans"][0]["span"] != result["provenance"]["sample_spans"][-1]["span"]

    journal = next((path.parent / ".gnd-consolidation").glob("*/decisions.json"))
    return path.read_bytes(), json.loads(journal.read_text()), step(path)


def test_located_additive_growth_then_consolidation(tmp_path, monkeypatch):
    assert located_growth_replay(tmp_path / "normal", monkeypatch, False) == located_growth_replay(
        tmp_path / "restarted", monkeypatch, True)


def test_demote_singleton_into_located_row(tmp_path):
    path, doc = workspace(tmp_path)
    entity = {"id": "onlycode", "kind": "entity", "reference": {"mode": "popular", "value_type": "code"}}
    doc["object_types"].append(entity)
    source = doc["fact_types"][0]
    source.update(reading="{onlycode} is listed")
    source["roles"][0]["object_type"] = "onlycode"
    path.write_text(json.dumps(doc))
    group = step(path)
    assert group["group"]["members"] == ["onlycode"]
    survivor = doc["fact_types"][1]
    after = deepcopy(survivor)
    after["sample_population"] += deepcopy(source["sample_population"])
    after["provenance"]["sample_spans"].append({"row": 1, "span": source["provenance"]["spans"][0]})
    ops = (policy._op("modify", policy._element("fact_types", survivor["id"]), before=survivor, after=after),
           policy._op("delete", policy._element("fact_types", source["id"]), before=source, operation_id="delete-fact"),
           policy._op("delete", policy._element("object_types", "onlycode"), before=entity, operation_id="delete-type"))
    service = EvolutionService(model_path=path, evidence_root=tmp_path)
    proposal = policy._proposal(path.read_text(), ops)
    radius = service.preview(proposal).blast_radius.report_sha256
    preview = service.preview(proposal, accepted_blast_radius_sha256=radius)
    choice = decision(group, "demote-to-row", preview=preview.model_dump(mode="json"),
                      moves=[{"source": source["id"], "target": survivor["id"], "roles": {"code": "code"}}])
    assert step(path, decision=choice)["decision"]["action"] == "demote-to-row"


def test_add_subtype_between_reviewed_members(tmp_path):
    path, doc = workspace(tmp_path)
    ref = {"mode": "popular", "value_type": "code"}
    objects = [{"id": key, "kind": "entity", "reference": ref} for key in ("customername", "customernames")]
    doc["object_types"] += objects
    doc["fact_types"] = []
    path.write_text(json.dumps(doc))
    before = objects[0]
    after = {**before, "subtype_of": ["customernames"], "inherits_reference": False}
    proposal = policy._proposal(path.read_text(), (
        policy._op("modify", policy._element("object_types", before["id"]), before=before, after=after),))
    service = EvolutionService(model_path=path, evidence_root=tmp_path)
    preview = service.preview(proposal)
    info = step(path)
    assert step(path, decision=decision(info, "link-subtype", preview=preview.model_dump(mode="json")))["reason"] == "completed"


def test_merge_cannot_silently_drop_source_rule(tmp_path):
    path, doc = workspace(tmp_path)
    doc["fact_types"][0]["constraints"] = [{"type": "uniqueness", "roles": ["code"],
        "modality": "deontic", "source": "user-supplied", "status": "confirmed",
        "provenance": {"rationale_world_fact": "One observation per code."}}]
    path.write_text(json.dumps(doc))
    before = path.read_bytes()
    with pytest.raises(ValueError, match="constraint"):
        step(path, decision=decision(step(path), "merge", **merge(path, doc)))
    assert path.read_bytes() == before


@pytest.mark.parametrize("kind", ["declaration", "sample"])
def test_removing_a_member_keeps_every_source_occurrence(tmp_path, kind):
    path, doc = workspace(tmp_path)
    witness = deepcopy(doc["fact_types"][0]["provenance"]["spans"][0])
    witness["document_sha256"] = "c" * 64
    if kind == "declaration":
        doc["fact_types"][0]["provenance"]["spans"].append(witness)
    else:
        doc["fact_types"][0]["provenance"]["sample_spans"].insert(0, {"row": 0, "span": witness})
    path.write_text(json.dumps(doc))
    before = path.read_bytes()
    with pytest.raises(ValueError, match="source span"):
        step(path, decision=decision(step(path), "merge", **merge(path, doc)))
    assert path.read_bytes() == before


def test_stale_unstaged_intent_can_be_superseded(tmp_path, monkeypatch):
    path, doc = workspace(tmp_path)
    choice = decision(step(path), "merge", **merge(path, doc))
    def interrupt(service, preview):
        raise RuntimeError("before staging")
    with monkeypatch.context() as m:
        m.setattr(EvolutionService, "apply", interrupt)
        with pytest.raises(RuntimeError, match="before staging"):
            step(path, decision=choice)
    with path.open("a") as file:
        file.write("\n")
    assert step(path)["reason"] == "superseded-before-publication"
    assert step(path)["reason"] == "needs-decision"


def test_named_parent_alias_uses_same_ledger(tmp_path):
    real = tmp_path / "real"
    real.mkdir()
    path, _ = workspace(real)
    alias = tmp_path / "alias"
    alias.symlink_to(real, target_is_directory=True)
    mapped = alias / path.name
    first = step(mapped)
    step(path, decision=decision(first, "leave"))
    assert step(mapped) == step(path)


def test_reviewed_fact_merge_refuses_unrelated_object_edit(tmp_path):
    path, doc = workspace(tmp_path)
    obj = doc["object_types"][0]
    unrelated = policy._op("modify", policy._element("object_types", obj["id"]),
                           before=obj, after={**obj, "name": "Renamed"}, operation_id="rename")
    choice = decision(step(path), "merge", **merge(path, doc, extra=(unrelated,)))
    before = path.read_bytes()
    with pytest.raises(ValueError, match="outside the reviewed group"):
        step(path, decision=choice)
    assert path.read_bytes() == before


def test_score_and_positive_decision_boundaries(tmp_path):
    path, _ = workspace(tmp_path)
    first = step(path)
    score = first["group"]["score"]
    assert step(path, minimum_score=score)["group"] == first["group"]
    assert score == 100
    with pytest.raises(ValueError, match="invalid consolidation limits"):
        step(path, minimum_score=score + 1)
    step(path, decision=decision(first, "leave"), max_decisions=1)
    assert step(path, max_decisions=1) == {"reason": "decision-limit", "completed": 1}
    assert step(path, max_decisions=2)["reason"] == "needs-decision"


def test_cumulative_search_limit_exit_and_retry(tmp_path, capsys):
    from gnd.evolve.consolidation import main

    path, _ = workspace(tmp_path)
    first = step(path)
    original = path.read_bytes()
    bound = str(first["work"]["items"])
    args = [str(path), "--max-items", bound]
    request = tmp_path / "leave.json"
    request.write_text(json.dumps(decision(first, "leave")))
    assert main([*args, "--decision", str(request)]) == 0
    assert json.loads(capsys.readouterr().out)["reason"] == "completed"
    assert main(args) == 19
    out = capsys.readouterr()
    partial = json.loads(out.out)
    assert partial["reason"] == "items-limit" and partial["work"] == {"items": 0, "pairs": 0}
    assert partial["budget"]["completed"] == first["work"]
    assert partial["budget"]["limit"]["items"] == int(bound)
    assert partial["budget"]["available_at_start"]["items"] == 0
    assert f"Completed decisions used {bound} items" in out.err
    assert "This scan used 0 items" in out.err
    assert main([*args, "--decision", str(request)]) == 0
    assert json.loads(capsys.readouterr().out)["reason"] == "already-completed"
    assert main([*args, "--max-decisions", "1"]) == 0
    assert json.loads(capsys.readouterr().out)["reason"] == "decision-limit"
    assert main([str(path), "--max-items", str(2 * int(bound))]) == 0
    assert json.loads(capsys.readouterr().out)["reason"] == "needs-decision"
    assert path.read_bytes() == original


def test_decision_driver_never_selects_from_partial_pair_results(tmp_path, capsys):
    from gnd.evolve.consolidation import main

    path, doc = workspace(tmp_path)
    proto = doc["object_types"][0]
    for suffix in ("alpha", "alphb"):
        doc["object_types"].append(dict(proto, id="transit_" + suffix,
                                        name="SynchronizedTransitProcessingTime" + suffix))
    original = json.dumps(doc).encode()
    path.write_bytes(original)
    assert main([str(path), "--max-pairs", "0"]) == 19
    output = capsys.readouterr()
    result = json.loads(output.out)
    assert result["reason"] == "pairs-limit" and "group" not in result
    assert "pairs-limit" in output.err and path.read_bytes() == original
    assert main([str(path)]) == 0
    assert json.loads(capsys.readouterr().out)["reason"] == "needs-decision"


@pytest.mark.parametrize("change", ["redirect", "outside-survivors", "edit-entity", "edit-reference", "incompatible-samples"])
def test_merge_reference_value_types(tmp_path, change):
    path = tmp_path / "model.orm.json"
    values = [
        {"id": name.lower(), "name": name, "kind": "value", "primitive": "String"}
        for name in ("MethodNameB", "MethodNameC", "Code")
    ]
    removed, survivor, other = values
    if change == "incompatible-samples":
        survivor["primitive"] = "Integer"
    objects = list(values)
    operations = []
    facts = []
    for name, subtype, mode in (("Method", "Algorithm", "popular"), ("Procedure", "Protocol", "general")):
        entity = {"kind": "entity", "id": name.lower(), "name": name,
                  "reference": {"mode": mode, "value_type": removed["id"]}}
        objects.append(entity)
        objects.append({"id": subtype.lower(), "name": subtype, "kind": "entity",
                        "subtype_of": [entity["id"]], "inherits_reference": True})
        facts.append({"id": subtype.lower() + "_seen", "reading": "{" + subtype + "} is seen",
                      "roles": [{"role_name": "subject", "object_type": subtype.lower()}],
                      "sample_population": [{"subject": "first"}, {"subject": "second"}]})
        after = deepcopy(entity)
        after["reference"]["value_type"] = other["id"] if change == "outside-survivors" else survivor["id"]
        if change == "edit-entity":
            after["description"] = {"summary": "An additional edit"}
        if change == "edit-reference":
            after["reference"]["mode"] = "general"
        operations.append(policy._op("modify", policy._element("object_types", entity["id"]),
                                     before=entity, after=after, operation_id=entity["id"]))
    operations.append(policy._op("delete", policy._element("object_types", removed["id"]),
                                 before=removed, operation_id="remove"))
    original = json.dumps({"version": 1, "object_types": objects, "fact_types": facts})
    path.write_text(original)
    (tmp_path / "model.verbalization.txt").write_text("original")
    info = next_reference_group(path)
    assert set(info["group"]["members"]) == {removed["id"], survivor["id"]}
    service = EvolutionService(model_path=path, evidence_root=tmp_path)
    proposal = policy._proposal(original, tuple(operations))
    review = service.preview(proposal)
    approved = service.preview(proposal, accepted_blast_radius_sha256=review.blast_radius.report_sha256)
    choice = decision(info, "merge", preview=approved.model_dump(mode="json"))
    if change == "incompatible-samples":
        from gnd.errors import PopulationLoadError

        with pytest.raises(PopulationLoadError):
            step(path, decision=choice)
        assert path.read_text() == original
        return
    if change != "redirect":
        with pytest.raises(ValueError, match="outside the reviewed group"):
            step(path, decision=choice)
        assert path.read_text() == original
        return
    assert step(path, decision=choice)["reason"] == "completed"
    final = json.loads(path.read_text())["object_types"]
    assert removed["id"] not in {obj["id"] for obj in final}
    assert [obj["reference"]["value_type"] for obj in final if "reference" in obj] == [survivor["id"]] * 2
    assert json.loads(path.read_text())["fact_types"] == facts
    assert step(path, decision=choice)["reason"] == "already-completed"


@pytest.mark.parametrize("resolution", ["value-type", "primitive"])
def test_merge_rechecks_newly_resolved_inherited_reference(tmp_path, resolution):
    from gnd.errors import PopulationValidationError

    path = tmp_path / "model.json"
    left, right = [
        {"id": name.lower(), "name": name, "kind": "value", "primitive": "String"}
        for name in ("MethodNameB", "MethodNameC")
    ]
    other = {"id": "code", "name": "Code", "kind": "value", "primitive": "Integer"}
    if resolution == "primitive":
        right["primitive"] = "Integer"
    second_parent_key = other if resolution == "primitive" else right
    parents = [
        {"id": name.lower(), "name": name, "kind": "entity",
         "reference": {"mode": "popular", "value_type": value["id"]}}
        for name, value in (("Method", left), ("Procedure", second_parent_key))
    ]
    child = {"id": "hybrid", "name": "Hybrid", "kind": "entity", "inherits_reference": True,
             "subtype_of": [p["id"] for p in parents]}
    facts = [
        {"id": obj["id"] + "_seen", "reading": "{" + obj["name"] + "} is seen",
         "roles": [{"role_name": "subject", "object_type": obj["id"]}],
         "sample_population": [{"subject": value} for value in samples]}
        for obj, samples in ((child, ("a", "b")), (parents[1], ("a", "c")))
    ]
    rule = {"type": "value", "object_type": right["id"], "allowed": ["a", "c"],
            "source": "user-supplied", "status": "confirmed", "modality": "alethic",
            "provenance": {"user_quote": "Only a or c is allowed."}}
    if resolution == "primitive":
        # The child keeps two distinct reference IDs but now both identify integers.
        facts = [facts[0]]
    original = json.dumps({"version": 1, "object_types": [left, right, other, *parents, child],
                           "fact_types": facts, "constraints": [rule] if resolution == "value-type" else []})
    path.write_text(original)
    (tmp_path / "model.verbalization.txt").write_text("original")
    info = next_reference_group(path)
    assert set(info["group"]["members"]) == {left["id"], right["id"]}
    after = deepcopy(parents[0])
    after["reference"]["value_type"] = right["id"]
    operations = (
        policy._op("modify", policy._element("object_types", "method"), before=parents[0], after=after),
        policy._op("delete", policy._element("object_types", left["id"]), before=left, operation_id="drop"),
    )
    service = EvolutionService(model_path=path, evidence_root=tmp_path)
    proposal = policy._proposal(original, operations)
    preview = service.preview(proposal)
    reviewed = service.preview(proposal, accepted_blast_radius_sha256=preview.blast_radius.report_sha256)
    choice = decision(info, "merge", preview=reviewed.model_dump(mode="json"))
    if resolution == "value-type":
        refused = pytest.raises(ValueError, match="candidate samples do not establish an affected constraint")
    else:
        refused = pytest.raises(PopulationValidationError)
    with refused:
        step(path, decision=choice)
    assert path.read_text() == original

def test_threshold_above_loose_match(tmp_path):
    path, doc = workspace(tmp_path)
    doc["fact_types"][1]["reading"] = "{Code} was archived"
    path.write_text(json.dumps(doc))
    score = step(path)["group"]["score"]
    assert score < 100
    assert step(path, minimum_score=score + 1)["reason"] == "no-eligible-group"


def test_merge_root_fact_into_pinned_fact(tmp_path):
    from test_mc1_model_includes import write_case

    value = {"id": "code", "kind": "value", "primitive": "Integer", "name": "Code"}
    pinned = {"id": "listed", "reading": "{Code} is listed", "roles": [{"role_name": "code", "object_type": "code"}]}
    path, root, child = write_case(tmp_path, {"version": 1, "object_types": [value], "fact_types": [pinned]})
    original_child = child.read_bytes()
    root_fact = dict(pinned, id="archived")
    root.update(object_types=[], fact_types=[root_fact])
    path.write_text(json.dumps(root))
    path.with_suffix("").with_suffix(".verbalization.txt").write_text("initial\n")
    group = step(path)
    assert group["group"]["kind"] == "fact" and group["group"]["signal"] == "identical"
    op = policy._op("delete", policy._element("fact_types", "archived"), before=root_fact)
    proposal = policy._proposal(path.read_text(), (op,))
    service = EvolutionService(model_path=path, evidence_root=tmp_path, allowed_project_root=tmp_path)
    preview = service.preview(proposal)
    approved = service.preview(proposal, accepted_blast_radius_sha256=preview.blast_radius.report_sha256)
    result = step(path, decision=decision(group, "merge", preview=approved.model_dump(mode="json"), moves=[]))
    assert result["reason"] == "completed" and child.read_bytes() == original_child
