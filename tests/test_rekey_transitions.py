"""Issue 463. Exercise the same reviewed key across independent writers and recovery."""

import copy
import errno
import hashlib
import json
import os
from datetime import datetime

import pytest
import test_evolve_additive_policy as policy
import test_oq3c_restructure as restructure
from support.oq_run import ACTOR, AT, Run, run, seed_text
from test_consolidation_rekey import _apply, _confirm, _decide, _decision, _postcode_reply, _undo
from test_consolidation_rekey import divisions as divisions  # noqa: PLC0414 - pytest fixture
from test_oq2c_decisions import _interrupt

from gnd import decisions, runrecord
from gnd.datafile import load_model_file
from gnd.discover import from_reply, output
from gnd.evolve import consolidation, rekey
from gnd.evolve.models import CommittedText
from gnd.rmap import map_model


def _confirm_all(made, *, reject=None):
    choices = [{"proposal": row["proposal"], **({"decision": "reject"} if row["host"] == reject else
                                               {"decision": "confirm", "modality": "alethic"})}
               for row in decisions.pending_rules(made.model)]
    return _decide(made, *choices)


@pytest.mark.parametrize("rekeyed, reviewed", [(False, False), (True, False), (True, True)])
def test_pre_confirmation_backup_requires_decide_retry(divisions, rekeyed, reviewed):
    if rekeyed:
        _apply(divisions, _decision(divisions))
    original = divisions.model.read_bytes()
    choice = _confirm("model" if rekeyed else "staffing")
    assert _decide(divisions, choice)[0] == 0
    confirmed = divisions.model.read_bytes()
    if reviewed:
        assert divisions.checkpoint("--record-review")[0] == 0
    record = divisions.record.read_bytes()
    divisions.model.write_bytes(original)
    status = divisions.status()
    assert status["next"] == "reconcile" and "Retry decide" in status["journal_issue"]
    with pytest.raises(runrecord.RunError, match="reconcile"):
        runrecord.checkpoint(divisions.record, record_review=True)
    with pytest.raises(runrecord.RunError, match="reconcile"):
        runrecord.readiness(divisions.record)
    with pytest.raises(ValueError, match="reconcile"):
        consolidation.step(divisions.model, rekey="division")
    assert divisions.record.read_bytes() == record
    assert _decide(divisions, choice)[0] == 0
    assert divisions.model.read_bytes() == confirmed
    assert divisions.status()["next"] == "grow"
    assert len(decisions.root_changes(divisions.model)) == 1


@pytest.mark.parametrize("stage", ["before-log", "after-root"])
def test_pending_decision_backup_prevents_growth_until_cleanup(divisions, stage):
    _apply(divisions, _decision(divisions))
    root = divisions.model
    request = divisions.write("confirm.json", {"format": "gnd-decisions-v1",
                                              "root_sha256": hashlib.sha256(root.read_bytes()).hexdigest(),
                                              "decisions": [_confirm("model")]})
    if stage == "before-log":
        _interrupt(root, request, decisions.reviewed_paths(root)[1], "before")
    else:
        _interrupt(root, request, root, "after")
    assert divisions.status()["next"] == "reconcile"
    assert decisions.decide(root, request)["checkpoint"] == 1
    assert divisions.status()["next"] == "grow"


@pytest.mark.parametrize("options", [(), ("--policy", "additive")], ids=["default", "additive"])
def test_growth_cannot_strand_an_unfinished_decision(tmp_path, options):
    made, reply = _postcode_reply(tmp_path, "east-1", owner="East")
    assert made.from_reply(reply, "prior").returncode == 0
    proposal = made.folder / "prior.proposal.json"
    preview = made.folder / "prior.preview.json"
    args = [made.model, proposal, "--workspace", made.folder, "--records", made.folder / "records", *options]
    assert run("evolve", "preview", *args, "--out", preview, cwd=made.folder).returncode == 0
    original = made.model.read_bytes()
    assert _decide(made, _confirm("model"))[0] == 0
    made.model.write_bytes(original)
    record = made.record.read_bytes()
    for result in (made.from_reply(reply, "later"),
                   run("evolve", "preview", *args, "--out", made.folder / "later.preview.json", cwd=made.folder),
                   run("evolve", "apply", *args, "--preview", preview, cwd=made.folder)):
        assert result.returncode == 3 and "reconcile" in result.stderr
    assert not list(made.folder.glob("later.*"))
    assert made.model.read_bytes() == original
    # Even if an earlier client wrote the candidate, refuse to record its round.
    made.model.write_text(json.loads(proposal.read_bytes())["candidate_model"]["text"])
    result = made.record_round(reply, "prior")
    assert result.returncode == 3 and "reconcile" in result.stderr
    assert made.record.read_bytes() == record
    made.model.write_bytes(original)
    assert _decide(made, _confirm("model"))[0] == 0
    assert made.grow(reply, "recovered")["outcome"] == "applied"
    assert made.status()["documents_completed"] == 3


@pytest.mark.parametrize("options", [(), ("--policy", "additive")], ids=["default", "additive"])
def test_reproposing_rejected_rule_cannot_recreate_pre_decision_root(tmp_path, divisions, options):
    seed = json.loads(divisions.model.read_bytes())
    ownership = next(fact for fact in seed["fact_types"] if fact["id"] == "ownership")
    # Adding a rule to an unpopulated fact type is valid under either policy.
    del ownership["constraints"], ownership["sample_population"], ownership["provenance"]["sample_spans"]
    east = tmp_path / "East.md"
    made = Run(tmp_path / "review", [east, tmp_path / "West.md"], seed=json.dumps(seed))
    assert _decide(made, _confirm("staffing"))[0] == 0
    original = made.model.read_bytes()
    rule = {"host": "ownership", "basis": "text-cue", "cue": "East has a Corporate division",
            "constraint": {"type": "uniqueness", "roles": ["unit"]}, "quote": east.read_text(),
            "rationale": "One organization per division."}
    reply = made.write("rule.json", {"document": east.name, "constraints": [rule]})
    # Save a second preview while both proposals are still valid.
    assert made.from_reply(reply, "saved").returncode == 0
    args = [made.model, made.folder / "saved.proposal.json", "--workspace", made.folder,
            "--records", made.folder / "records", *options]
    preview = made.folder / "saved.preview.json"
    assert run("evolve", "preview", *args, "--out", preview, cwd=made.folder).returncode == 0
    assert made.from_reply(reply, "first").returncode == 0
    made.apply("first")
    assert _decide(made, {"rule": {"host": "ownership", "type": "uniqueness"}, "decision": "reject"})[0] == 0
    assert made.model.read_bytes() == original
    record = made.record.read_bytes()
    for result in (made.from_reply(reply, "again"),
                   run("evolve", "preview", *args, "--out", made.folder / "again.preview.json", cwd=made.folder),
                   run("evolve", "apply", *args, "--preview", preview, cwd=made.folder)):
        assert result.returncode == 3 and "checkpoint 2" in result.stderr and "candidate" in result.stderr
    assert not list(made.folder.glob("again.*"))
    assert made.model.read_bytes() == original and made.record.read_bytes() == record
    assert made.status()["next"] == "grow"
    alternative = {**rule, "constraint": {"type": "mandatory", "role": "unit"},
                   "rationale": "Every division has an owner."}
    revised = made.write("revised.json", {"document": east.name, "constraints": [alternative]})
    assert made.grow(revised, "revised")["outcome"] == "applied"


@pytest.mark.parametrize("host", ["ownership", "has_label"])
@pytest.mark.parametrize("pinned", [False, True])
def test_identifier_cannot_lose_a_functional_component(divisions, host, pinned):
    _apply(divisions, _decision(divisions))
    if pinned:
        assert _decide(divisions, _confirm("model"))[0] == 0
    paths = [divisions.model, *decisions.reviewed_paths(divisions.model)]
    before = {path: path.read_bytes() for path in paths if path.exists()}
    code, _, reason = _confirm_all(divisions, reject=host)
    assert code == 3 and "requires uniqueness" in reason and host in reason
    assert {path: path.read_bytes() for path in paths if path.exists()} == before
    assert _confirm_all(divisions)[0] == 0
    tables = map_model(load_model_file(divisions.model)).tables
    assert {table.name: table.primary_key for table in tables}["division"] == ("owner", "value")


def test_reused_proposal_cannot_strand_pending_decision(divisions):
    _apply(divisions, _decision(divisions))
    _apply(divisions, _undo(divisions))
    journal, = divisions.folder.glob(".gnd-consolidation/*/decisions.json")
    before = journal.read_bytes(), divisions.model.read_bytes()
    change = _decision(divisions)
    change["rekey"]["mapping"][0]["new"] = "corrected"
    for preview in (True, False):
        with pytest.raises(ValueError, match="fresh proposal id"):
            consolidation.step(divisions.model, decision=change, preview_only=preview)
        assert (journal.read_bytes(), divisions.model.read_bytes()) == before
    change["rekey"]["proposal_id"] = "correction"
    _apply(divisions, change)
    assert divisions.status()["next"] == "grow"


def test_selection_is_bounded_without_spending_pairs(divisions):
    selected = consolidation.step(divisions.model, rekey="division", max_pairs=0)
    assert selected["reason"] == "needs-decision" and selected["work"]["pairs"] == 0
    count = selected["work"]["items"]
    assert count > 1
    partial = consolidation.step(divisions.model, rekey="division", max_items=count - 1)
    assert partial["reason"] == "items-limit"
    decision = _decision(divisions)
    preview = consolidation.step(divisions.model, decision=decision, max_pairs=0, max_items=count, preview_only=True)
    decision["rekey"]["accepted_blast_radius_sha256"] = preview["rekey"]["blast_radius_sha256"]
    done = consolidation.step(divisions.model, decision=decision, max_pairs=0, max_items=count)
    assert done["decision"]["work"] == selected["work"]


def test_first_restructure_can_retry_after_failed_journal_link(tmp_path, monkeypatch):
    path, info = restructure._dispatch(tmp_path)
    decision = restructure._accepted(path, info, restructure.DISPATCH)
    original = path.read_bytes()
    link = os.link

    def no_space(source, destination, **kwargs):
        if destination == "decisions.json":
            raise OSError(errno.ENOSPC, "disk full")
        return link(source, destination, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(os, "link", no_space)
        with pytest.raises(OSError, match="disk full"):
            consolidation.step(path, decision=decision, group_id=info["group"]["group_id"])
    assert path.read_bytes() == original
    assert consolidation.journal_entries(path) == []
    assert consolidation.step(path, decision=decision, group_id=info["group"]["group_id"])["reason"] == "completed"
    assert len(consolidation.journal_entries(path)) == 1


@pytest.mark.parametrize("staged", [False, True])
def test_first_write_residue_does_not_hide_lost_journal(divisions, staged):
    folder = divisions.folder / ".gnd-consolidation" / hashlib.sha256(divisions.model.name.encode()).hexdigest()
    folder.mkdir(parents=True)
    if staged:
        (folder / ".gnd-staging-decisions.json-0123456789abcdef").write_bytes(b"{")
    assert divisions.status()["next"] == "grow"
    runrecord.checkpoint(divisions.record)
    runrecord.readiness(divisions.record)
    _apply(divisions, _decision(divisions))
    # There is no run history pin yet. The evolution directory alone proves
    # we got past first publication, even with a stale staging file present.
    (folder / "decisions.json").unlink()
    assert divisions.status()["next"] == "reconcile"
    with pytest.raises(ValueError, match="missing consolidation journal"):
        consolidation.step(divisions.model, rekey="division")


def test_held_round_inside_exact_undo_cycle(divisions):
    model = json.loads(divisions.model.read_text())
    model["constraints"] = []
    seed = output.candidate_text(json.loads(json.dumps(model, sort_keys=True)))
    docs = sorted((divisions.folder / "spec").glob("*.md"))
    made = Run(divisions.folder.parent / "held", docs, seed=seed)
    _apply(made, _decision(made))
    old = made.model.read_bytes()
    gap = made.write("gap.json", {"document": docs[0].name,
                                 "specification_gap": {"note": "Check staffing.", "quote": docs[0].read_text()}})
    assert runrecord.add_round(made.record, reply=gap, round_id="waiting")["outcome"] == "held"
    _apply(made, _undo(made))
    assert made.model.read_text() == seed
    assert made.status()["next"] == "held"
    correction = _decision(made)
    correction["rekey"]["proposal_id"] = "corrected"
    correction["rekey"]["mapping"][0]["new"] = "east-corrected"
    completed = _apply(made, correction)
    assert made.status()["model"]["recorded_sha256"] == completed["after"]
    made.model.write_bytes(old)
    assert made.status()["next"] == "reconcile"
    reply = made.write("reply.json", {"document": docs[1].name})
    stale = hashlib.sha256(old).hexdigest()
    proposal = made.write("proposal.json", {"proposal_id": "later", "expected_model_sha256": stale,
                                            "candidate_model": {"sha256": stale}})
    with pytest.raises(runrecord.RunError, match="does not start"):
        runrecord.add_round(made.record, reply=reply, proposal=proposal, round_id="later")


def _start_corpus(tmp_path, extra, *, swapped=False):
    owners = tmp_path / "owners.md"
    owners.write_text("East has a Corporate division. West has a Corporate division.")
    reports = tmp_path / "reports.md"
    reports.write_text("East Corporate reports Sales of 51 for 2025. West Corporate reports Sales of 82 for 2025.")
    docs = [owners, reports]
    for number in range(extra):
        doc = tmp_path / f"org-{number}.md"
        doc.write_text(f"Org {number} has a Corporate division. Its Corporate division reports Sales of {100+number} for 2025.")
        docs.append(doc)
    made = Run(tmp_path / "corpus", docs, seed=seed_text("urn:example:reports", owners))

    def value(name, doc, primitive="String"):
        return {"id": name, "name": name.title(), "kind": "value", "primitive": primitive, "quote": doc.read_text()}

    def fact(name, doc, reading, roles, rows, key):
        return {
            "document": doc.name,
            "fact_types": [{"id": name, "reading": reading, "quote": doc.read_text(),
                            "roles": [{"role_name": role, "object_type": player} for role, player in roles.items()],
                            "rows": [{"values": row, "quote": quote} for row, quote in rows]}],
            "constraints": [{"host": name, "basis": "rows", "cue": doc.read_text(),
                             "constraint": {"type": "uniqueness", "roles": key},
                             "quote": doc.read_text(), "rationale": "One observation per key."}],
        }

    first = fact("ownership", owners, "{Division} belongs to {Organization}",
                 {"unit": "division", "owner": "organization"},
                 [({"unit": "Corporate", "owner": org}, f"{org} has a Corporate division.") for org in ("East", "West")],
                 ["unit"])
    first["object_types"] = [{"id": "division", "name": "Division", "kind": "entity", "quote": owners.read_text(),
                              "reference": {"mode": "popular", "value_type": "label"}},
                             value("label", owners), value("organization", owners)]
    second = fact("report", reports, "{Division} reports {Line} of {Amount} for {Period}",
                  {"unit": "division", "line": "line", "amount": "amount", "period": "period"},
                  [({"unit": "Corporate", "line": "Sales", "amount": amount, "period": 2025},
                    f"{org} Corporate reports Sales of {amount} for 2025.") for org, amount in (("East", 51), ("West", 82))],
                  ["unit", "line", "period"])
    second["object_types"] = [value("line", reports), value("amount", reports, "Integer"), value("period", reports, "Integer")]
    for i, reply in enumerate((first, second)):
        made.grow(made.write(f"reply-{i}.json", reply), f"round-{i}")
    assert "division" in [row["item"] for row in made.gap_report()[1]["kinds"]["name-keyed-entities"]["items"]]
    before = made.record.read_bytes()
    decision = _decision(made)
    for entry in decision["rekey"]["mapping"]:
        entry["at"][1]["fact_type"] = "report"
        if swapped:
            entry["at"][1]["row"] = 1 - entry["at"][1]["row"]
    _apply(made, decision)
    assert made.record.read_bytes() == before
    return made, docs[2:]


@pytest.mark.parametrize("confirm", [False, True])
def test_restoring_reversed_assignment_requires_reconciliation(tmp_path, confirm):
    made, _ = _start_corpus(tmp_path, 0, swapped=True)
    swapped = made.model.read_bytes()
    _apply(made, _undo(made))
    undone = made.model.read_bytes()
    correction = _decision(made)
    correction["rekey"]["proposal_id"] = "corrected"
    for item in correction["rekey"]["mapping"]:
        item["at"][1]["fact_type"] = "report"
    _apply(made, correction)
    if confirm:
        assert _confirm_all(made)[0] == 0
    assert made.checkpoint("--record-review")[0] == 0
    current = made.model.read_bytes()
    record = made.record.read_bytes()
    assert made.status()["next"] == "verify"
    for stale in (swapped, undone):
        made.model.write_bytes(stale)
        status = made.status()
        assert status["next"] == "reconcile"
        assert status["model"]["recorded_sha256"] != status["model"]["sha256"]
        with pytest.raises(runrecord.RunError, match="reconcile"):
            runrecord.checkpoint(made.record, record_review=True)
        with pytest.raises(runrecord.RunError, match="reconcile"):
            runrecord.readiness(made.record)
        assert made.record.read_bytes() == record
    made.model.write_bytes(current)
    assert made.status()["next"] == "verify"


def _append(made, doc, number, *, damage=None):
    """One source-backed additive proposal extends the existing component and report facts together."""
    rid = f"add-{number}"
    reply = made.write(f"{rid}.reply.json", {"document": doc.name})
    raw = made.model.read_text()
    model = json.loads(raw)
    proposal, _ = from_reply.build(raw, model, from_reply.read_reply(reply)[0], doc.read_bytes(),
                                   proposal_id=rid, actor=ACTOR, origin=from_reply.DEFAULT_ORIGIN,
                                   requested_at=datetime.fromisoformat(AT))
    digest = hashlib.sha256(doc.read_bytes()).hexdigest()
    span = {"document_sha256": digest, "start": 0, "end": len(doc.read_text()), "excerpt_sha256": digest}
    unit = f"org-{number}-corporate"
    additions = {"ownership": {"unit": unit, "owner": f"Org {number}"},
                 "has_label": {"subject": unit, "value": "Corporate"},
                 "report": {"unit": unit, "line": "Sales", "period": 2025, "amount": 100 + number}}
    if damage == "duplicate":
        additions["ownership"]["owner"] = "East"
    elif damage == "untracked":
        del additions["ownership"]
    elif damage in ("ownership", "has_label"):
        del additions[damage]
    operations = list(proposal.operations)
    for original in model["fact_types"]:
        name = original["id"]
        if name in additions:
            after = copy.deepcopy(original)
            after["provenance"]["sample_spans"].append({"row": len(after["sample_population"]), "span": span})
            after["sample_population"].append(additions[name])
            operations.append(policy._op("modify", policy._element("fact_types", name), operation_id=f"append-{name}",
                                         before=original, after=after))
    candidate = output.candidate_text(output.candidate_document(model, operations))
    built = proposal.model_copy(update={"candidate_model": CommittedText.from_text(candidate, media_type="application/yaml"),
                                        "operations": tuple(operations)})
    path = made.folder / f"{rid}.proposal.json"
    path.write_text(from_reply.proposal_text(built))
    preview = made.folder / f"{rid}.preview.json"
    common = ["--workspace", made.folder, "--records", made.folder / "records", "--policy", "additive",
              "--sample-document", made.document(doc.name)]
    if damage == "untracked":
        common = ["--workspace", made.folder, "--records", made.folder / "records"]
    before = made.model.read_bytes(), made.record.read_bytes()
    result = run("evolve", "preview", made.model, path, *common, "--out", preview, cwd=made.folder)
    if damage in ("ownership", "has_label", "duplicate"):
        assert result.returncode == 3 and "identifier" in result.stderr and unit not in result.stderr
        assert not preview.exists() and (made.model.read_bytes(), made.record.read_bytes()) == before
        return
    assert result.returncode == 0, result.stderr
    if damage == "lost":
        record, = made.folder.glob(".gnd-consolidation/*/split-divisions/record.json")
        backup = record.with_name("backup.json")
        record.rename(backup)
        result = run("evolve", "apply", made.model, path, *common, "--preview", preview, cwd=made.folder)
        assert result.returncode == 3 and "restore" in result.stderr
        assert (made.model.read_bytes(), made.record.read_bytes()) == before
        backup.rename(record)
    result = run("evolve", "apply", made.model, path, *common, "--preview", preview, cwd=made.folder)
    assert result.returncode == 0, result.stderr
    result = made.record_round(reply, rid, round_file=False)
    if damage == "untracked":
        assert result.returncode == 3 and "incomplete identifier" in result.stderr
        assert made.record.read_bytes() == before[1] and made.status()["next"] == "reconcile"
    else:
        assert result.returncode == 0, result.stderr


def test_nine_document_corpus(tmp_path):
    made, docs = _start_corpus(tmp_path, 7)
    for number, doc in enumerate(docs):
        _append(made, doc, number)
        assert made.status()["documents_completed"] == number + 3
    model = json.loads(made.model.read_text())
    facts = {fact["id"]: fact for fact in model["fact_types"]}
    expected = {"east-1": ("East", 51), "west-1": ("West", 82)}
    expected.update({f"org-{i}-corporate": (f"Org {i}", 100 + i) for i in range(7)})
    assert {row["unit"]: row["owner"] for row in facts["ownership"]["sample_population"]} == {
        key: owner for key, (owner, _) in expected.items()}
    assert {row["unit"]: row["amount"] for row in facts["report"]["sample_population"]} == {
        key: amount for key, (_, amount) in expected.items()}
    for fact in model["fact_types"]:
        spans = fact["provenance"]["sample_spans"]
        assert len(fact["sample_population"]) == len(spans) == 9
        assert [s["span"]["document_sha256"] for s in spans[2:]] == [
            hashlib.sha256(doc.read_bytes()).hexdigest() for doc in docs]
    assert _confirm_all(made)[0] == 0
    assert made.checkpoint("--record-review")[0] == 0
    assert made.status()["next"] == "verify"
    assert len(json.loads(made.record.read_text())["rounds"]) == 9
    assert {t.name: t.primary_key for t in map_model(load_model_file(made.model)).tables}["division"] == ("owner", "value")


@pytest.mark.parametrize("damage", ["ownership", "has_label", "duplicate", "lost", "untracked"])
def test_append_transition_guards(tmp_path, damage):
    made, docs = _start_corpus(tmp_path, 1)
    _append(made, docs[0], 0, damage=damage)


def _with_dispatch(divisions):
    """An independent unsampled family can still be consolidated after the split."""
    model = json.loads(divisions.model.read_text())
    extra = restructure._dispatch_model()
    model.pop("source")
    model["object_types"].extend(extra["object_types"])
    model["fact_types"].extend(extra["fact_types"])
    divisions.model.write_text(json.dumps(model))
    _apply(divisions, _decision(divisions))
    path = divisions.model
    groups = consolidation.discover_candidates(load_model_file(path))["groups"]
    group = next(g for g in groups if {"parcel_sent_by", "parcel_billed_to"} <= set(g["members"]))
    return consolidation.step(path, group_id=group["group_id"])


@pytest.mark.parametrize("inherited", [False, True])
def test_restructure_preserves_existing_keys(divisions, inherited):
    info = _with_dispatch(divisions)
    path = divisions.model
    body = copy.deepcopy(restructure.DISPATCH)
    if inherited:
        body["entity"].pop("reference")
        body["entity"].update(subtype_of=["division"], inherits_reference=True)
        before = path.read_bytes()
        with pytest.raises(ValueError, match="subtype identities"):
            restructure._accepted(path, info, body)
        assert path.read_bytes() == before
    else:
        decision = restructure._accepted(path, info, body)
        result = consolidation.step(path, decision=decision, group_id=info["group"]["group_id"])
        assert result["reason"] == "completed"
        rekey.check_rekeyed_samples(load_model_file(path), consolidation.journal_entries(path))


@pytest.mark.parametrize("unit", ["east-1", "Corporate"])
def test_merge_cannot_insert_an_unidentified_instance(divisions, unit):
    model = json.loads(divisions.model.read_text())
    model.pop("source")
    for name in ("listed", "archived"):
        model["fact_types"].append({"id": name, "reading": "{Division} is listed",
                                    "roles": [{"role_name": "unit", "object_type": "division"}]})
    path = divisions.model
    path.write_text(json.dumps(model))
    _apply(divisions, _decision(divisions))
    groups = consolidation.discover_candidates(load_model_file(path))["groups"]
    group = next(g for g in groups if {"listed", "archived"} <= set(g["members"]))
    info = consolidation.step(path, group_id=group["group_id"])
    facts = {f["id"]: f for f in json.loads(path.read_text())["fact_types"]}
    ops = (policy._op("delete", policy._element("fact_types", "archived"), before=facts["archived"]),
           policy._op("modify", policy._element("fact_types", "listed"), before=facts["listed"],
                      after=dict(facts["listed"], sample_population=[{"unit": unit}]), operation_id="retain"))
    proposal = policy._proposal(path.read_text(), ops)
    service = consolidation.EvolutionService(model_path=path, evidence_root=path.parent, allowed_project_root=path.parent)
    preview = service.preview(proposal)
    approved = service.preview(proposal, accepted_blast_radius_sha256=preview.blast_radius.report_sha256)
    decision = restructure._decision(info, None, action="merge", preview=approved.model_dump(mode="json"))
    decision["actor"] = proposal.audit.actor_id
    before = path.read_bytes()
    if unit == "Corporate":
        with pytest.raises(ValueError, match="incomplete identifier"):
            consolidation.step(path, decision=decision, group_id=group["group_id"])
        assert path.read_bytes() == before and len(consolidation.journal_entries(path)) == 1
    else:
        assert consolidation.step(path, decision=decision, group_id=group["group_id"])["reason"] == "completed"
        rekey.check_rekeyed_samples(load_model_file(path), consolidation.journal_entries(path))


@pytest.mark.parametrize("damage", ["different-key", "orphan-undo"])
def test_history_must_match_the_evolution_operations(divisions, damage):
    _apply(divisions, _decision(divisions))
    if damage == "orphan-undo":
        _apply(divisions, _undo(divisions))
    journal, = divisions.folder.glob(".gnd-consolidation/*/decisions.json")
    state = json.loads(journal.read_text())
    if damage == "orphan-undo":
        state["completed"].pop(0)
    else:
        state["completed"][0]["rekey"]["identifier"].reverse()
    journal.write_text(json.dumps(state))
    assert divisions.status()["next"] == "reconcile"
    with pytest.raises(runrecord.RunError, match="restore"):
        runrecord.checkpoint(divisions.record, record_review=True)


def test_changed_resolver_choice_cannot_replace_the_reviewed_key(divisions):
    _apply(divisions, _decision(divisions))
    model = json.loads(divisions.model.read_text())
    other = copy.deepcopy(model["constraints"][0])
    other.update(preferred=False, role_refs=[{"fact_type": "staffing", "role": "staff"},
                                             {"fact_type": "ownership", "role": "owner"}])
    model["constraints"].insert(0, other)
    divisions.model.write_text(json.dumps(model))
    with pytest.raises(ValueError, match="reviewed identifier"):
        rekey.check_rekeyed_samples(load_model_file(divisions.model), consolidation.journal_entries(divisions.model))


@pytest.mark.parametrize("first", ["division", "team"])
def test_undo_preserves_another_active_key(divisions, first):
    model = json.loads(divisions.model.read_text())
    team = copy.deepcopy(model["object_types"][0])
    team.update(id="team", name="Team")
    model["object_types"].append(team)
    membership = copy.deepcopy(model["fact_types"][0])
    membership.update(id="membership", reading="{Team} belongs to {Organization}")
    membership["roles"][0]["object_type"] = "team"
    model["fact_types"].append(membership)
    made = Run(divisions.folder.parent / "two-keys", sorted((divisions.folder / "spec").glob("*.md")),
               seed=json.dumps(model))

    for entity in (first, "team" if first == "division" else "division"):
        decision = _decision(made)
        if entity == "team":
            info = consolidation.step(made.model, rekey=entity)
            decision.update(group_id=info["group"]["group_id"], evidence_sha256=info["group"]["evidence_sha256"])
            body = decision["rekey"]
            body.update(entity=entity, proposal_id="split-teams", name_fact="team_name")
            body["identifier"][0]["fact_type"] = "membership"
            body["identifier"][1]["fact_type"] = "team_name"
            for row, entry in enumerate(body["mapping"]):
                entry["at"] = [{"fact_type": "membership", "row": row, "role": "unit"}]
        _apply(made, decision)
    assert made.status()["next"] == "grow"
    _apply(made, _undo(made))
    journal = consolidation.journal_entries(made.model)
    assert set(rekey.active_rekeys(journal)) == {"team"}
    assert made.status()["next"] == "grow"
    current = json.loads(made.model.read_text())
    declarations = {obj["id"]: obj for obj in current["object_types"]}
    assert declarations["team"]["reference"]["mode"] == "external"
    assert declarations["division"]["reference"]["mode"] == "popular"
    rekey.check_rekeyed_samples(load_model_file(made.model), journal)
