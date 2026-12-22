"""Issue 463. Keep a populated ontology run on its verified history across a key change."""

import copy
import hashlib
import json

import pytest
from support.oq_run import Run, seed_text

from gnd import decisions, runrecord
from gnd.datafile import load_model_file
from gnd.discover.output import candidate_text
from gnd.evolve import consolidation, consolidation_history, rekey
from gnd.rmap import map_model
from gnd.verbalize_population import render_witness


def test_history_compatibility_aliases():
    from gnd.evolve import restructure, service

    assert consolidation.journal_entries is service.journal_entries
    assert consolidation.MUTATIONS is consolidation_history.MUTATIONS
    assert restructure.movement_id is consolidation_history.movement_id
    assert rekey.active_rekeys is consolidation_history.active_rekeys
    assert rekey.check_rekeyed_samples is consolidation_history.check_rekeyed_samples
    assert rekey._check_scope is consolidation_history._check_scope
    assert rekey._component_values is consolidation_history._component_values
    assert rekey._subject_unique is consolidation_history._subject_unique
    assert consolidation._check_movement is consolidation_history._check_movement
    assert consolidation._check_rekey_record is consolidation_history._check_rekey_record
    assert consolidation._digest is consolidation_history._digest


@pytest.fixture
def divisions(tmp_path):
    docs = []
    spans = []
    for owner, count in (("East", 5), ("West", 8)):
        doc = tmp_path / f"{owner}.md"
        text = f"{owner} has a Corporate division with {count} staff."
        doc.write_text(text)
        docs.append(doc)
        digest = hashlib.sha256(doc.read_bytes()).hexdigest()
        spans.append({"document_sha256": digest, "start": 0, "end": len(text), "excerpt_sha256": digest})
    model = json.loads(seed_text("urn:example:divisions", docs[0]))
    model["source"]["documents"].append({"sha256": spans[1]["document_sha256"], "label": docs[1].name})
    model["object_types"] = [
        {"id": "division", "name": "Division", "kind": "entity",
         "reference": {"mode": "popular", "value_type": "label"}},
        {"id": "label", "name": "Label", "kind": "value", "primitive": "String"},
        {"id": "organization", "name": "Organization", "kind": "value", "primitive": "String"},
        {"id": "count", "name": "Count", "kind": "value", "primitive": "Integer"},
    ]
    for item in model["object_types"]:
        item["provenance"] = {"spans": spans}
    for name, role, player, values in (("ownership", "owner", "organization", ["East", "West"]),
                                        ("staffing", "staff", "count", [5, 8])):
        model["fact_types"].append({
            "id": name, "reading": "{Division} has {" + player.title() + "}",
            "roles": [{"role_name": "unit", "object_type": "division"}, {"role_name": role, "object_type": player}],
            "sample_population": [{"unit": "Corporate", role: value} for value in values],
            "provenance": {"spans": spans, "sample_spans": [{"row": i, "span": spans[i]} for i in (1, 0)]},
            "constraints": [{"type": "uniqueness", "roles": ["unit"], "status": "proposed",
                             "source": "llm-inferred", "modality": "deontic", "rationale": "One per division.",
                             "provenance": {"spans": spans, "rationale_world_fact": "One per division."}}],
        })
    return Run(tmp_path / "run", docs, seed=json.dumps(model))


def _decision(made):
    info = consolidation.step(made.model, rekey="division")
    group = info["group"]
    return {"action": "rekey", "actor": "agent:review", "model_sha256": info["model_sha256"],
            "group_id": group["group_id"], "evidence_sha256": group["evidence_sha256"],
            "rekey": {"entity": "division", "name_fact": "has_label",
                      "identifier": [{"fact_type": "ownership", "role": "owner"},
                                     {"fact_type": "has_label", "role": "value"}],
                      "mapping": [{"old": "Corporate", "new": key,
                                   "at": [{"fact_type": name, "row": i, "role": "unit"}
                                          for name in ("ownership", "staffing")]}
                                  for i, key in enumerate(("east-1", "west-1"))],
                      "proposal_id": "split-divisions", "requested_at": "2026-12-20T10:00:00Z",
                      "rationale": "A division name is unique within an organization."}}


def _gaps(made):
    return [item["item"] for item in made.gap_report()[1]["kinds"]["name-keyed-entities"]["items"]]


def test_split_shared_name_across_documents(divisions):
    made = divisions
    assert _gaps(made) == ["division"]
    before = json.loads(made.model.read_text())
    decision = _decision(made)
    preview = consolidation.step(made.model, decision=decision, preview_only=True)["rekey"]
    with pytest.raises(ValueError, match="acceptance"):
        consolidation.step(made.model, decision=decision)
    assert not (made.folder / ".gnd-consolidation").exists()
    assert json.loads(made.model.read_text()) == before
    decision["rekey"]["accepted_blast_radius_sha256"] = preview["blast_radius_sha256"]
    completed = consolidation.step(made.model, decision=decision)["decision"]
    assert completed["after"] == preview["candidate_model_sha256"]
    assert consolidation.journal_entries(made.model) == [completed]
    assert consolidation.step(made.model, decision=decision)["reason"] == "already-completed"
    assert made.status()["next"] == "grow"
    assert _gaps(made) == []
    assert runrecord.readiness(made.record)[0]["model_sha256"] == completed["after"]
    assert len(runrecord.checkpoint(made.record)[0]["pending_rules"]) == 4
    after = json.loads(made.model.read_text())
    assert after["object_types"][0]["reference"] == {"mode": "external"}
    assert after["constraints"][0]["preferred"] is True
    assert after["constraints"][0]["status"] == "proposed"
    for original, fact in zip(before["fact_types"], after["fact_types"]):
        assert fact["provenance"] == original["provenance"]
        assert fact["constraints"] == original["constraints"]
        assert fact["sample_population"] == [
            {**row, "unit": key} for row, key in zip(original["sample_population"], ("east-1", "west-1"))]
    names = after["fact_types"][-1]
    assert names["sample_population"] == [{"subject": key, "value": "Corporate"} for key in ("east-1", "west-1")]
    assert names["provenance"]["sample_spans"] == list(reversed(before["fact_types"][0]["provenance"]["sample_spans"]))
    made.model.write_bytes(made.model.read_bytes() + b"\n")
    assert made.status()["next"] == "reconcile"


@pytest.mark.parametrize("damage,reason", [
    (lambda body: body["mapping"][0]["at"].pop(), "cover every occurrence"),
    (lambda body: body["mapping"][0].update(old="Wrong"), "current name"),
    (lambda body: body["mapping"].append(body["mapping"][0]), "duplicate occurrence"),
    (lambda body: body["mapping"][0]["at"].append({"fact_type": "unknown", "row": 0, "role": "unit"}),
     "unused name or occurrence"),
    (lambda body: body["mapping"][0]["at"][0].update(row=False), "integer"),
    (lambda body: body["mapping"][0].pop("at"), "explicit occurrences"),
    (lambda body: body.update(mapping=[{"old": "Corporate", "new": "one"}]), "conflicting identifier"),
    (lambda body: body["identifier"][0].update(role="unit"), "partner role"),
    (lambda body: body["identifier"][0].update(fact_type="missing"), "distinct binary"),
    (lambda body: body.update(name_fact="staffing"), "unused id"),
    (lambda body: body.update(requested_at="2026-12-20T10:00:00"), "UTC offset"),
])
def test_bad_mapping_or_key_is_atomic(divisions, damage, reason):
    decision = _decision(divisions)
    damage(decision["rekey"])
    before = divisions.model.read_bytes()
    with pytest.raises(ValueError, match=reason):
        consolidation.step(divisions.model, decision=decision, preview_only=True)
    assert divisions.model.read_bytes() == before
    assert not (divisions.folder / ".gnd-consolidation").exists()


def test_joint_uniqueness_is_checked(divisions):
    model = json.loads(divisions.model.read_text())
    model["fact_types"][0]["sample_population"][1]["owner"] = "East"
    divisions.model.write_text(json.dumps(model))
    decision = _decision(divisions)
    with pytest.raises(ValueError, match="duplicate compound identifier"):
        consolidation.step(divisions.model, decision=decision, preview_only=True)


def test_existing_identifier_and_multiple_roles(divisions):
    model = json.loads(divisions.model.read_text())
    for fact in model["fact_types"]:
        fact["sample_population"][1]["unit"] = "Research"
    model["fact_types"].append({
        "id": "supports", "reading": "{Division} supports {Division}",
        "roles": [{"role_name": role, "object_type": "division"} for role in ("left", "right")],
        "sample_population": [{"left": "Research", "right": "Corporate"}],
        "provenance": {"spans": model["object_types"][0]["provenance"]["spans"],
                       "sample_spans": [model["fact_types"][0]["provenance"]["sample_spans"][1]]},
    })
    divisions.model.write_text(json.dumps(model))
    decision = _decision(divisions)
    body = decision["rekey"]
    del body["name_fact"]
    body["identifier"][1] = {"fact_type": "staffing", "role": "staff"}
    body["mapping"] = [{"old": "Research", "new": "Corporate"}, {"old": "Corporate", "new": "Research"}]
    preview = consolidation.step(divisions.model, decision=decision, preview_only=True)
    body["accepted_blast_radius_sha256"] = preview["rekey"]["blast_radius_sha256"]
    consolidation.step(divisions.model, decision=decision)
    facts = json.loads(divisions.model.read_text())["fact_types"]
    assert facts[-1]["sample_population"] == [{"left": "Corporate", "right": "Research"}]


def test_cli_binds_model_and_recovers_after_interruption(divisions, capsys, monkeypatch):
    path = str(divisions.model)
    assert consolidation.main([path, "--rekey", "division"]) == 0
    group = json.loads(capsys.readouterr().out)["group"]
    assert group["members"] == ["division"] and group["allowed_actions"] == ["rekey"]
    decision = _decision(divisions)
    file = divisions.folder / "rekey.json"
    file.write_text(json.dumps(decision))
    args = [path, "--decision", str(file)]
    assert consolidation.main([*args, "--preview-only"]) == 0
    preview = json.loads(capsys.readouterr().out)["rekey"]
    decision["rekey"]["accepted_blast_radius_sha256"] = preview["blast_radius_sha256"]
    before = divisions.model.read_bytes()
    divisions.model.write_bytes(before + b"\n")
    file.write_text(json.dumps(decision))
    assert consolidation.main(args) == 3
    assert "current model" in capsys.readouterr().err
    divisions.model.write_bytes(before)

    def interrupt(*args):
        raise OSError("interrupted")

    with monkeypatch.context() as patch:
        patch.setattr(consolidation.EvolutionService, "finalize", interrupt)
        assert consolidation.main(args) == 3
        assert "interrupted" in capsys.readouterr().err
    assert not consolidation.journal_entries(divisions.model)
    assert consolidation.main([path]) == 0
    completed = json.loads(capsys.readouterr().out)["decision"]
    assert completed["rekey"] == preview
    assert consolidation.journal_entries(divisions.model) == [completed]
    assert divisions.status()["next"] == "grow"


def _grow_divisions(tmp_path, *later):
    owners = tmp_path / "owners.md"
    staff = tmp_path / "staff.md"
    owners.write_text("East has Corporate. West has Corporate.")
    staff.write_text("East Corporate reports 5 staff. West Corporate reports 8 staff.")
    made = Run(tmp_path / "grown", [owners, staff, *later], seed=seed_text("urn:example:grown", owners))
    first = {
        "document": owners.name,
        "object_types": [
            {"id": "division", "name": "Division", "kind": "entity",
             "reference": {"mode": "popular", "value_type": "label"}, "quote": owners.read_text()},
            {"id": "label", "name": "Label", "kind": "value", "primitive": "String", "quote": owners.read_text()},
            {"id": "org", "name": "Org", "kind": "entity",
             "reference": {"mode": "popular", "value_type": "label"}, "quote": owners.read_text()},
        ],
        "fact_types": [{
            "id": "ownership", "reading": "{Division} belongs to {Org}", "quote": owners.read_text(),
            "roles": [{"role_name": "unit", "object_type": "division"}, {"role_name": "owner", "object_type": "org"}],
            "rows": [{"values": {"unit": "Corporate", "owner": org}, "quote": f"{org} has Corporate."}
                     for org in ("East", "West")],
        }],
    }
    second = {
        "document": staff.name,
        "object_types": [{"id": "count", "kind": "value", "primitive": "Integer", "quote": staff.read_text()}],
        "fact_types": [{
            "id": "staffing", "reading": "{Division} reports {Count} staff", "quote": staff.read_text(),
            "roles": [{"role_name": "unit", "object_type": "division"}, {"role_name": "staff", "object_type": "count"}],
            "rows": [{"values": {"unit": "Corporate", "staff": number},
                      "quote": f"{org} Corporate reports {number} staff."} for org, number in (("East", 5), ("West", 8))],
        }],
    }
    for i, reply in enumerate((first, second)):
        path = tmp_path / f"reply-{i}.json"
        path.write_text(json.dumps(reply))
        made.grow(path, f"round-{i}")
    return made


def test_grown_run_stays_at_review_without_replaying_rounds(tmp_path):
    made = _grow_divisions(tmp_path)
    record = made.record.read_bytes()
    assert made.status()["next"] == "review" and "division" in _gaps(made)
    decision = _decision(made)
    preview = consolidation.step(made.model, decision=decision, preview_only=True)
    decision["rekey"]["accepted_blast_radius_sha256"] = preview["rekey"]["blast_radius_sha256"]
    completed = consolidation.step(made.model, decision=decision)["decision"]
    assert made.record.read_bytes() == record
    status = made.status()
    assert status["next"] == "review" and status["documents_completed"] == 2
    assert status["model"]["recorded_sha256"] == completed["after"]
    assert "division" not in _gaps(made)
    assert "org" in _gaps(made)
    assert runrecord.checkpoint(made.record)[0]["model_sha256"] == completed["after"]


def _apply(made, decision):
    preview = consolidation.step(made.model, decision=decision, preview_only=True)["rekey"]
    decision["rekey"]["accepted_blast_radius_sha256"] = preview["blast_radius_sha256"]
    return consolidation.step(made.model, decision=decision)["decision"]


def _decide(made, *entries):
    path = made.folder / "decisions.json"
    path.write_text(json.dumps({"format": "gnd-decisions-v1",
                                "root_sha256": hashlib.sha256(made.model.read_bytes()).hexdigest(),
                                "decisions": list(entries)}))
    return decisions.run(made.model, path)


def _confirm(host):
    return {"rule": {"host": host, "type": "uniqueness"}, "decision": "confirm", "modality": "alethic"}


def test_rekey_precedes_confirmation(divisions):
    assert _decide(divisions, _confirm("staffing"))[0] == 0
    pin = decisions.reviewed_paths(divisions.model)[0]
    before = pin.read_bytes()
    with pytest.raises(ValueError, match="before confirming"):
        consolidation.step(divisions.model, rekey="division")
    assert pin.read_bytes() == before


def test_joint_review_maps_the_selected_key(divisions):
    model = json.loads(divisions.model.read_text())
    del model["fact_types"][0]["constraints"]
    divisions.model.write_text(json.dumps(model))
    _apply(divisions, _decision(divisions))
    rules = decisions.pending_rules(divisions.model)
    assert len(rules) == 4
    code, _, reason = _decide(divisions, *[{"proposal": rule["proposal"], "decision": "confirm",
                                          "modality": "alethic"} for rule in rules])
    assert code == 0, reason
    tables = map_model(load_model_file(divisions.model)).tables
    assert {table.name: table.primary_key for table in tables}["division"] == ("owner", "value")


def _undo(made):
    info = consolidation.step(made.model, rekey="division")
    return {"action": "rekey", "actor": "agent:review", "model_sha256": info["model_sha256"],
            "group_id": info["group"]["group_id"], "evidence_sha256": info["group"]["evidence_sha256"],
            "rekey": {"entity": "division", "undo_proposal_id": "split-divisions",
                      "proposal_id": "restore-divisions", "requested_at": "2026-12-21T10:00:00Z",
                      "rationale": "Review the original evidence again."}}


def test_reject_dependency_and_undo_preserve_unrelated_review(divisions):
    model = json.loads(divisions.model.read_text())
    other = copy.deepcopy(model["fact_types"][0])
    other.update(id="count_at_org", reading="{Count} at {Organization}")
    other["roles"][0]["object_type"] = "count"
    for number, row in enumerate(other["sample_population"], 5):
        row["unit"] = number
    model["fact_types"].append(other)
    made = Run(divisions.folder.parent / "other", list((divisions.folder / "spec").iterdir()), seed=json.dumps(model))
    _apply(made, _decision(made))
    before_confirmation = made.model.read_bytes()
    assert _decide(made, _confirm("count_at_org"))[0] == 0
    pin = decisions.reviewed_paths(made.model)[0]
    before, reviewed = made.model.read_bytes(), pin.read_bytes()
    key = {"host": "model", "type": "uniqueness", "scope": "external"}
    for entries in ([{"rule": key, "decision": "reject"}],
                    [_confirm("staffing"), {"rule": key, "decision": "keep", "reason": "Check the evidence."}]):
        code, _, reason = _decide(made, *entries)
        assert code == 3 and "undo_proposal_id" in reason
        assert made.model.read_bytes() == before
    undo = _undo(made)
    with pytest.raises(ValueError, match="acceptance"):
        consolidation.step(made.model, decision=undo)
    completed = _apply(made, undo)
    assert completed["rekey"]["undo_proposal_id"] == "split-divisions"
    assert pin.read_bytes() == reviewed
    restored = json.loads(made.model.read_text())
    assert restored["fact_types"] == model["fact_types"][:2]
    assert restored["object_types"][0] == model["object_types"][0]
    assert not restored.get("constraints")
    assert made.status()["next"] != "reconcile"
    assert [entry["proposal_id"] for entry in consolidation.journal_entries(made.model)] == [
        "split-divisions", "restore-divisions"]
    corrected = _decision(made)
    corrected["rekey"]["proposal_id"] = "corrected"
    corrected["rekey"]["mapping"][0]["new"] = "corrected-east"
    _apply(made, corrected)
    current = made.model.read_bytes()
    # Restoring the root without its include makes the intervening decision
    # look unfinished. The later correction still rules out this prefix.
    for reviewed in (False, True):
        if reviewed:
            assert made.checkpoint("--record-review")[0] == 0
        made.model.write_bytes(before_confirmation)
        assert made.status()["next"] == "reconcile"
        with pytest.raises(runrecord.RunError, match="reconcile"):
            runrecord.checkpoint(made.record)
        made.model.write_bytes(current)
        assert made.status()["next"] == "grow"


def test_undo_refuses_later_edits(divisions):
    _apply(divisions, _decision(divisions))
    model = json.loads(divisions.model.read_text())
    model["fact_types"][1]["sample_population"][0]["staff"] = 42
    divisions.model.write_text(json.dumps(model))
    before = divisions.model.read_bytes()
    with pytest.raises(ValueError, match="changed"):
        consolidation.step(divisions.model, decision=_undo(divisions), preview_only=True)
    assert divisions.model.read_bytes() == before


@pytest.mark.parametrize("nested", [False, True])
def test_resolver_must_select_the_reviewed_identifier(divisions, nested):
    model = json.loads(divisions.model.read_text())
    rule = {k: v for k, v in model["fact_types"][0]["constraints"][0].items() if k != "roles"}
    refs = [{"fact_type": "ownership", "role": "owner"}, {"fact_type": "staffing", "role": "staff"}]
    if nested:
        org = model["object_types"][2]
        del org["primitive"]
        org.update(kind="entity", reference={"mode": "external"})
        refs = []
        for partner, values in (("country", ["US", "CA"]), ("code", ["A", "B"])):
            item = copy.deepcopy(model["fact_types"][0])
            item.update(id="org_" + partner, reading="{Organization} has {Label}",
                        roles=[{"role_name": "company", "object_type": "organization"},
                               {"role_name": partner, "object_type": "label"}],
                        sample_population=[{"company": x, partner: y} for x, y in zip(("East", "West"), values)])
            item["constraints"][0]["roles"] = ["company"]
            model["fact_types"].append(item)
            refs.append({"fact_type": item["id"], "role": partner})
    model["constraints"] = [dict(rule, scope="external", preferred=nested, role_refs=refs)]
    divisions.model.write_text(json.dumps(model))
    before = divisions.model.read_bytes()
    with pytest.raises(ValueError, match="reviewed identifier"):
        consolidation.step(divisions.model, decision=_decision(divisions), preview_only=True)
    assert divisions.model.read_bytes() == before


@pytest.mark.parametrize("redaction", ["role", "fact", "one-source", "none"])
def test_projected_name_keeps_redaction(divisions, redaction):
    model = json.loads(divisions.model.read_text())
    for fact in model["fact_types"]:
        if redaction == "fact":
            fact["redact"] = True
        if redaction == "role" or (redaction == "one-source" and fact["id"] == "staffing"):
            fact["roles"][0]["redact"] = True
    divisions.model.write_text(json.dumps(model))
    _apply(divisions, _decision(divisions))
    after = load_model_file(divisions.model)
    row = after.fact_types[-1]["sample_population"][0]
    witness = render_witness(after, "has_label", row)
    for value in row.values():
        assert (value in witness) == (redaction == "none")


def test_unplayed_currency_restriction_does_not_block_rekey(divisions):
    model = json.loads(divisions.model.read_text())
    model["object_types"].append(dict(model["object_types"][1], id="currency", name="Currency"))
    rule = {k: v for k, v in model["fact_types"][0]["constraints"][0].items() if k != "roles"}
    rule.update(type="value", object_type="currency", allowed=["EUR", "USD"], rationale="Allowed currencies.")
    model["constraints"] = [rule]
    divisions.model.write_text(json.dumps(model))
    _apply(divisions, _decision(divisions))
    assert json.loads(divisions.model.read_text())["constraints"][0] == rule


def test_undo_before_first_confirmation_is_bound_to_evidence(divisions):
    before = json.loads(divisions.model.read_text())
    _apply(divisions, _decision(divisions))
    code, _, reason = _decide(divisions, {"rule": {"host": "model", "type": "uniqueness"}, "decision": "reject"})
    assert code == 3 and "undo_proposal_id" in reason
    undo = _undo(divisions)
    undo["rekey"]["undo_proposal_id"] = "unrelated"
    with pytest.raises(ValueError, match="most recent recorded"):
        consolidation.step(divisions.model, decision=undo, preview_only=True)
    _apply(divisions, _undo(divisions))
    restored = json.loads(divisions.model.read_text())
    assert restored["fact_types"] == before["fact_types"]
    assert restored["object_types"] == before["object_types"]
    assert _gaps(divisions) == ["division"]
    assert divisions.status()["next"] == "grow"


def _postcode_reply(tmp_path, unit, *, owner="North", seed=None):
    doc = tmp_path / "location.md"
    text = f"{owner}'s Corporate division has one postcode, 30303. West's Corporate division has one postcode, 40404."
    doc.write_text(text)
    made = (_grow_divisions(tmp_path, doc) if seed is None else
            Run(tmp_path / "continued", [doc], seed=seed))
    _apply(made, _decision(made))
    reply = {"document": doc.name,
             "constraints": [{"host": "location", "basis": "text-cue", "cue": "one postcode",
                              "constraint": {"type": "uniqueness", "roles": ["branch"]},
                              "quote": text, "rationale": "One postcode per division."}],
             "object_types": [{"id": "postcode", "kind": "value", "name": "Postcode", "primitive": "String",
                               "quote": text}],
             "fact_types": [{"id": "location", "reading": "{Division} has {Postcode}", "quote": text,
                             "roles": [{"role_name": "branch", "object_type": "division"},
                                       {"role_name": "code", "object_type": "postcode"}],
                             "rows": [{"values": {"branch": unit, "code": "30303"}, "quote": text},
                                      {"values": {"branch": "west-1", "code": "40404"}, "quote": text}]}]}
    return made, made.write("location.reply.json", reply)


@pytest.mark.parametrize("unit", ["Corporate", "north-1"])
def test_growth_requires_all_rekey_components_before_publication(tmp_path, unit):
    made, reply = _postcode_reply(tmp_path, unit)
    before = made.model.read_bytes(), made.record.read_bytes()
    result = made.from_reply(reply, "location")
    assert result.returncode == 3 and "incomplete identifier" in result.stderr
    assert "division" in result.stderr and "location" in result.stderr and unit not in result.stderr
    assert not (made.folder / "location.proposal.json").exists()
    assert not (made.folder / "location.round.json").exists()
    assert (made.model.read_bytes(), made.record.read_bytes()) == before


def test_growth_can_reuse_reviewed_instance_from_pinned_facts(tmp_path):
    made, reply = _postcode_reply(tmp_path, "east-1", owner="East")
    rules = decisions.pending_rules(made.model)
    code, _, reason = _decide(made, *[{"proposal": rule["proposal"], "decision": "confirm",
                                      "modality": "alethic"} for rule in rules])
    assert code == 0, reason
    made.grow(reply, "location")
    assert made.status()["documents_completed"] == 3
    assert made.status()["next"] == "review"
    runrecord.checkpoint(made.record)


def _inherit_division(reply):
    payload = json.loads(reply.read_text())
    fact, = payload["fact_types"]
    quote = fact["quote"]
    payload["object_types"].append({"id": "regional", "name": "Regional", "kind": "entity", "quote": quote})
    payload["subtype_links"] = [{"subtype": "regional", "supertype": "division",
                                 "inherits_reference": True, "quote": quote}]
    fact["roles"][0]["object_type"] = "regional"
    fact["reading"] = "{Regional} has {Postcode}"
    reply.write_text(json.dumps(payload))


@pytest.mark.parametrize("unit", ["Corporate", "east-1"])
def test_growth_refuses_unsupported_subtype_identity(tmp_path, divisions, unit):
    made, reply = _postcode_reply(tmp_path, unit, seed=divisions.model)
    _inherit_division(reply)
    before = made.model.read_bytes(), made.record.read_bytes()
    result = made.from_reply(reply, "location")
    assert result.returncode == 3 and "subtype identities" in result.stderr and unit not in result.stderr
    assert not (made.folder / "location.proposal.json").exists()
    assert not (made.folder / "location.round.json").exists()
    assert (made.model.read_bytes(), made.record.read_bytes()) == before


@pytest.mark.parametrize("inherited", [False, True])
def test_checkpoint_rechecks_earlier_growth_with_an_unknown_instance(tmp_path, divisions, monkeypatch, inherited):
    made, reply = _postcode_reply(tmp_path, "Corporate", seed=divisions.model)
    if inherited:
        _inherit_division(reply)
    # Replay an earlier run that had already cleared review without the coverage check.
    with monkeypatch.context() as patch:
        patch.setattr(consolidation_history, "check_rekeyed_samples", lambda *args: None)
        made.grow(reply, "location")
        rules = decisions.pending_rules(made.model)
        code, _, reason = _decide(made, *[{"proposal": rule["proposal"], "decision": "confirm",
                                          "modality": "alethic"} for rule in rules])
        assert code == 0, reason
        assert made.checkpoint("--record-review")[0] == 0
        assert made.status()["next"] == "verify"
    before = made.record.read_bytes()
    status = made.status()
    assert status["next"] == "review" and "incomplete-identifier" in status["due"]
    code, summary, packet = made.checkpoint()
    assert code == 1 and summary["held"] and packet["held"]
    expected = "subtype identities" if inherited else "incomplete identifier for division in location.branch"
    assert expected in packet["due"]["identifier_issue"]
    assert "Corporate" not in packet["due"]["identifier_issue"]
    with pytest.raises(runrecord.RunError, match=expected):
        runrecord.checkpoint(made.record, record_review=True)
    assert not runrecord.readiness(made.record)[1]
    assert made.record.read_bytes() == before


@pytest.mark.parametrize("damage", ["missing", "corrupt", "mismatch", "direction", "journal", "truncated", "directory"])
def test_later_round_cannot_hide_missing_rekey_evidence(tmp_path, divisions, damage):
    made, reply = _postcode_reply(tmp_path, "east-1", owner="East", seed=divisions.model)
    made.grow(reply, "location")
    assert made.checkpoint("--record-review")[0] == 0
    assert made.status()["next"] == "verify"
    journal, = made.folder.glob(".gnd-consolidation/*/decisions.json")
    record = journal.parent / "split-divisions" / "record.json"
    quote = "North's Corporate division is based in Vienna."
    made.document("city.md").write_text(quote)
    city = made.write("city.json", {
        "document": "city.md",
        "object_types": [{"id": "city", "name": "City", "kind": "value", "primitive": "String", "quote": quote}],
        "fact_types": [{"id": "base", "reading": "{Division} is based in {City}", "quote": quote,
                        "roles": [{"object_type": "division", "role_name": "unit"},
                                  {"object_type": "city", "role_name": "place"}],
                        "rows": [{"values": {"unit": "Corporate", "place": "Vienna"}, "quote": quote}]}]})
    assert "incomplete identifier" in made.from_reply(city, "retry").stderr
    # A run from before history pins must also detect a lost evolution record.
    if damage == "missing":
        legacy = json.loads(made.record.read_text())
        assert len(legacy["model"].pop("rekey_history")) == 1
        made.record.write_text(json.dumps(legacy))
    before = made.model.read_bytes(), made.record.read_bytes()
    target = record if damage in ("missing", "corrupt") else journal
    if damage == "directory":
        target = journal.parent
    backup = target.with_name("saved")
    target.rename(backup)
    if damage == "corrupt":
        target.write_text("{")
    elif damage in ("truncated", "mismatch", "direction"):
        state = json.loads(backup.read_text())
        if damage == "truncated":
            state["completed"].clear()
        elif damage == "direction":
            state["completed"][0]["rekey"]["undo_proposal_id"] = "unrelated"
        else:
            state["completed"][0]["proposal_sha256"] = "0" * 64
        target.write_text(json.dumps(state))
    status = made.status()
    assert status["next"] == "reconcile" and "restore" in status["journal_issue"]
    with pytest.raises(runrecord.RunError, match="restore"):
        runrecord.checkpoint(made.record, record_review=True)
    with pytest.raises(runrecord.RunError, match="restore"):
        runrecord.readiness(made.record)
    if damage not in ("truncated", "directory"):
        result = made.from_reply(city, "retry")
        assert result.returncode == 3 and "restore" in result.stderr
        assert not (made.folder / "retry.proposal.json").exists()
        assert not (made.folder / "retry.round.json").exists()
    assert (made.model.read_bytes(), made.record.read_bytes()) == before
    backup.replace(target)
    assert made.status()["next"] == "verify"


def test_history_accepts_an_undo_and_correction(divisions):
    _apply(divisions, _decision(divisions))
    assert divisions.checkpoint("--record-review")[0] == 0
    first = json.loads(divisions.record.read_text())["model"]["rekey_history"]
    _apply(divisions, _undo(divisions))
    corrected = _decision(divisions)
    corrected["rekey"]["proposal_id"] = "new-key"
    _apply(divisions, corrected)
    assert divisions.checkpoint("--record-review")[0] == 0
    history = json.loads(divisions.record.read_text())["model"]["rekey_history"]
    assert len(history) == 3 and history[:1] == first
    assert divisions.status()["next"] == "grow"


@pytest.mark.parametrize("cycles", [1, 2])
def test_corrected_rekey_after_byte_exact_undo(divisions, cycles):
    model = json.loads(divisions.model.read_text())
    model["constraints"] = []
    seed = candidate_text(json.loads(json.dumps(model, sort_keys=True)))
    made = Run(divisions.folder.parent / "sorted", sorted((divisions.folder / "spec").glob("*.md")), seed=seed)
    for i in range(cycles):
        change = _decision(made)
        change["rekey"].update(proposal_id=f"split-{i}")
        change["rekey"]["mapping"][0]["new"] = f"east-{i}"
        _apply(made, change)
        inverse = _undo(made)
        inverse["rekey"].update(undo_proposal_id=f"split-{i}", proposal_id=f"restore-{i}")
        _apply(made, inverse)
        assert made.model.read_text() == seed
    corrected = _decision(made)
    corrected["rekey"].update(proposal_id="corrected")
    corrected["rekey"]["mapping"][0]["new"] = "east-corrected"
    completed = _apply(made, corrected)
    assert len(consolidation.journal_entries(made.model)) == 2 * cycles + 1
    assert made.status()["next"] == "grow"
    assert runrecord.checkpoint(made.record)[0]["model_sha256"] == completed["after"]
    assert runrecord.readiness(made.record)[0]["model_sha256"] == completed["after"]
    assert _decide(made, _confirm("model"))[0] == 0
    assert made.status()["next"] == "grow"
    made.model.write_bytes(made.model.read_bytes() + b"\n")
    assert made.status()["next"] == "reconcile"


def test_growth_reply_appends_owner_rows_before_rekey(tmp_path):
    """Two ordinary growth rounds supply all components for a later reviewed identifier."""
    first, second = tmp_path / "one.txt", tmp_path / "two.txt"
    first.write_text("Corporate belongs to East.")
    second.write_text("Research belongs to West. Corporate belongs to West. Research belongs to West.")
    made = Run(tmp_path / "growth", [first, second], seed=seed_text("urn:example:owners", first))
    quote = first.read_text()
    reply = tmp_path / "reply.json"
    reply.write_text(json.dumps({
        "document": first.name,
        "object_types": [
            {"id": "division", "name": "Division", "kind": "entity", "quote": quote,
             "reference": {"mode": "popular", "value_type": "label"}},
            {"id": "label", "name": "Label", "kind": "value", "primitive": "String", "quote": quote},
            {"id": "organization", "name": "Organization", "kind": "value", "primitive": "String", "quote": quote},
        ],
        "fact_types": [{"id": "ownership", "reading": "{Division} belongs to {Organization}", "quote": quote,
                        "roles": [{"role_name": "unit", "object_type": "division"},
                                  {"role_name": "owner", "object_type": "organization"}],
                        "rows": [{"values": {"unit": "Corporate", "owner": "East"}, "quote": quote}]}],
        "constraints": [{"host": "ownership", "basis": "text-cue", "quote": quote,
                         "cue": "One owner", "rationale": "One organization per division.",
                         "constraint": {"type": "uniqueness", "roles": ["unit"]}}],
    }))
    made.grow(reply, "one")
    prior = json.loads(made.model.read_text())["fact_types"][0]
    row = {"fact_type": "ownership", "values": {"unit": "Research", "owner": "West"},
           "quote": "Research belongs to West.", "quote_occurrence": 1}
    reply.write_text(json.dumps({"document": second.name, "appended_rows": [
        dict(row, quote="missing"), row,
        {"fact_type": "ownership", "values": {"unit": "Corporate", "owner": "West"},
         "quote": "Corporate belongs to West."},
        dict(row, quote_occurrence=0),
    ]}))
    made.grow(reply, "two")
    grown = json.loads(made.model.read_text())["fact_types"][0]
    assert grown["sample_population"] == [*prior["sample_population"], row["values"], row["values"]]
    spans = grown["provenance"]["sample_spans"]
    assert spans[:1] == prior["provenance"]["sample_spans"]
    assert [entry["row"] for entry in spans] == [0, 1, 2]
    assert [entry["span"]["document_sha256"] for entry in spans] == [
        hashlib.sha256(path.read_bytes()).hexdigest() for path in (first, second, second)]
    assert spans[1]["span"]["start"] > spans[2]["span"]["start"] == 0
    proposal = json.loads((made.folder / "two.proposal.json").read_text())
    assert [op["kind"] for op in proposal["operations"]] == ["add", "modify"]
    record = json.loads(made.record.read_text())["rounds"][-1]
    assert record["reused"]["fact_types"] == ["ownership"]
    assert record["model_sha256"] == proposal["candidate_model"]["sha256"]
    drops = json.loads((made.folder / "two.round.json").read_text())["host_drops"]
    assert record["host_drops"] == drops
    assert [(d["kind"], d["id"]) for d in drops] == [("appended_rows", "ownership#0"), ("appended_rows", "ownership#2")]
    assert "does not locate" in drops[0]["reason"]
    assert "uniqueness" in drops[1]["reason"]
    decision = _decision(made)
    decision["rekey"]["mapping"] = [{"old": "Corporate", "new": "east-1"}, {"old": "Research", "new": "west-1"}]
    preview = consolidation.step(made.model, decision=decision, preview_only=True)["rekey"]
    decision["rekey"]["accepted_blast_radius_sha256"] = preview["blast_radius_sha256"]
    assert consolidation.step(made.model, decision=decision)["decision"]["after"] == preview["candidate_model_sha256"]
