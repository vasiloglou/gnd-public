"""Issue 463. Keep a populated ontology run on its verified history across a key change."""

import hashlib
import json

import pytest
from support.oq_run import Run, seed_text

from gnd import runrecord
from gnd.evolve import consolidation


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
    assert len(runrecord.checkpoint(made.record)[0]["pending_rules"]) == 3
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
    with pytest.raises(ValueError, match="affected constraint"):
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


def test_grown_run_stays_at_review_without_replaying_rounds(tmp_path):
    owners = tmp_path / "owners.md"
    staff = tmp_path / "staff.md"
    owners.write_text("East has Corporate. West has Corporate.")
    staff.write_text("East Corporate reports 5 staff. West Corporate reports 8 staff.")
    made = Run(tmp_path / "grown", [owners, staff], seed=seed_text("urn:example:grown", owners))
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
