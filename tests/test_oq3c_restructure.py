"""Phase OQ3c: the consolidation driver previews and applies a fact-level restructuring.

The regression case replaces eight fact types that hold an acquisition in
parts with an ``acquisition`` entity type. The rule itself is tested on a
made-up dispatch model that has no nomination and is not unattended.
"""

from __future__ import annotations

import copy
import json
import time
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
from support import oq_regression as case

from gnd.evolve import consolidation
from gnd.evolve.consolidation import step

BODY = case.CASE / "decisions" / "restructuring.body.json"
FULL = case.CASE / "nominations" / "transaction-family-full.json"
DOCUMENT = case.SPEC / "03-transactions.md"
ACTOR = "owner:fixture"


def _ledger(identifier: str) -> dict[str, Any]:
    ledger = case.load_yaml(case.EXPECTED / "ledger.yaml")
    (entry,) = [row for rows in ledger.values() if isinstance(rows, list)
                for row in rows if isinstance(row, dict) and row.get("id") == identifier]
    return entry


def _main(capsys, *arguments: Any) -> tuple[int, dict[str, Any] | None, str]:
    code = consolidation.main([str(argument) for argument in arguments])
    streams = capsys.readouterr()
    return code, json.loads(streams.out) if streams.out.strip() else None, streams.err


def _decision(info: dict[str, Any], body: dict[str, Any] | None, action: str = "restructure", **more: Any) -> dict[str, Any]:
    group = info["group"]
    return {"action": action, "actor": ACTOR, "model_sha256": info["model_sha256"], "group_id": group["group_id"],
            "evidence_sha256": group["evidence_sha256"], **({"restructure": body} if body is not None else {}), **more}


def _files(folder: Path) -> dict[str, bytes]:
    return {str(path.relative_to(folder)): path.read_bytes() for path in sorted(folder.rglob("*")) if path.is_file()}


# --- the regression case ---

@pytest.fixture
def grown(tmp_path: Path) -> Path:
    folder = tmp_path.resolve() / "grown"
    folder.mkdir()
    (folder / "model.orm.yaml").write_bytes(case.GROWN.read_bytes())
    return folder / "model.orm.yaml"


def _nominated(model: Path) -> dict[str, Any]:
    """The driver's report of the nominated group, selected by its id."""
    options = {"nominations_path": FULL, "document_paths": [DOCUMENT]}
    finder = json.loads(case.gnd("consolidate", "candidates", model, "--nominations", FULL, "--document", DOCUMENT).stdout)
    (group,) = [group for group in finder["groups"] if group["signal"] == "nominated"]
    info = step(model, group_id=group["group_id"], **options)
    assert info["reason"] == "needs-decision" and info["group"]["group_id"] == group["group_id"]
    return info


def _write(folder: Path, name: str, document: Any) -> Path:
    path = folder / name
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


def test_c1_the_preview_names_the_ledgers_added_removed_and_rewired_fact_types(grown: Path, capsys) -> None:
    info = _nominated(grown)
    decision = _write(grown.parent.parent, "decision.json", _decision(info, json.loads(BODY.read_text())))
    before = _files(grown.parent)
    code, result, _ = _main(capsys, grown, "--nominations", FULL, "--document", DOCUMENT,
                            "--group-id", info["group"]["group_id"], "--decision", decision, "--preview-only")
    wanted = _ledger("restructuring-decision")["content"]
    preview = result["restructure"]
    assert (code, result["reason"]) == (0, "preview")
    assert (preview["introduced"][0], preview["added"], preview["removed"], preview["rewired"]) == (
        wanted["introduce"], wanted["added"], wanted["removed"], wanted["rewired"])
    assert preview["dropped_proposed_rules"] == [
        {"fact_type": "firm_acquired_stake_in_business_on", "type": "uniqueness", "roles": ["business"]}]
    assert preview["breaking"] is True
    # A preview writes nothing: no journal, no evidence, no model.
    assert _files(grown.parent) == before


def test_c4_the_preview_of_the_restructuring_is_time_bound(grown: Path) -> None:
    info = _nominated(grown)
    started = time.monotonic()
    result = step(grown, decision=_decision(info, json.loads(BODY.read_text())), preview_only=True,
                  group_id=info["group"]["group_id"], nominations_path=FULL, document_paths=[DOCUMENT])
    assert result["reason"] == "preview" and time.monotonic() - started < 30


def _applied(grown: Path, capsys) -> dict[str, Any]:
    info = _nominated(grown)
    options = ("--nominations", FULL, "--document", DOCUMENT, "--group-id", info["group"]["group_id"])
    body = json.loads(BODY.read_text())
    folder = grown.parent.parent
    first = _write(folder, "decision.json", _decision(info, body))
    _, previewed, _ = _main(capsys, grown, *options, "--decision", first, "--preview-only")
    # Without the reviewer's acceptance of the blast radius the breaking change is refused.
    code, _, error = _main(capsys, grown, *options, "--decision", first)
    assert code == 3 and "acceptance of the reviewed blast radius" in error
    body["accepted_blast_radius_sha256"] = previewed["restructure"]["blast_radius_sha256"]
    accepted = _write(folder, "accepted.json", _decision(info, body))
    code, result, error = _main(capsys, grown, *options, "--decision", accepted)
    assert code == 0, error
    return {"result": result, "decision": accepted, "options": options, "preview": previewed["restructure"]}


def test_c2_the_restructuring_applies_and_is_journalled(grown: Path, capsys) -> None:
    done = _applied(grown, capsys)
    completed = done["result"]["decision"]
    assert done["result"]["reason"] == "completed" and completed["action"] == "restructure"
    assert completed["after"] == case.sha256_file(grown) == done["preview"]["candidate_model_sha256"]
    for key in ("introduced", "added", "removed", "rewired", "dropped_proposed_rules"):
        assert completed["restructure"][key] == done["preview"][key]
    assert case.gnd("validate", grown).returncode == 0
    model = case.load_yaml(grown)
    facts = {fact["id"]: fact for fact in model["fact_types"]}
    assert not set(done["preview"]["removed"]) & set(facts) and set(done["preview"]["added"]) <= set(facts)
    assert [role["object_type"] for role in facts["acquisition_completed_on"]["roles"]] == ["acquisition", "transaction_date"]
    # Every span of a removed fact type is kept on the introduced entity type.
    (entity,) = [item for item in model["object_types"] if item["id"] == "acquisition"]
    kept = {json.dumps(span, sort_keys=True) for span in entity["provenance"]["spans"]}
    before = {fact["id"]: fact for fact in case.load_yaml(case.GROWN)["fact_types"]}
    for name in done["preview"]["removed"]:
        assert {json.dumps(span, sort_keys=True) for span in before[name]["provenance"]["spans"]} <= kept
    # The same decision again is a completed one, and the model does not move.
    code, again, _ = _main(capsys, grown, *done["options"][:4], "--decision", done["decision"])
    assert (code, again["reason"]) == (0, "already-completed")


def test_c3_the_rebound_need_passes_and_returns_the_two_acquisitions(grown: Path, capsys) -> None:
    _applied(grown, capsys)
    folder = grown.parent
    need = "N07-acquisition"
    assert _ledger("restructuring-decision")["content"]["rebound_need"] == need
    projected = case.project_needs("repaired")
    needs = _write(folder, "needs.json", {**projected, "needs": [item for item in projected["needs"] if item["id"] == need]})
    source = case.load_json(case.POPULATIONS / "repaired.pop.json")
    used = ["acquisition_by_firm", "acquisition_of_business", "acquisition_completed_on", "acquisition_has_consideration"]
    population = _write(folder, "acquisitions.pop.json", {
        "population": {"model": "model.orm.yaml", "model_id": case.load_yaml(grown)["model_id"], "source": "fixture",
                       "covers": used},
        "facts": {name: source["facts"][name] for name in used}})
    result = case.gnd("needs", "check", grown, needs, "--population", population)
    report = json.loads(result.stdout)
    (item,) = report["needs"]
    assert (result.returncode, item["outcome"]) == (0, "pass"), item
    assert item["population_rows"]["status"] == "complete", item["population_rows"]
    rows = [row for row in item["population_rows"]["rows"] if row["firm"] == "Alderbrook Pantry plc"]
    assert sorted((row["completed"], Decimal(row["consideration"])) for row in rows) == [
        ("2026-02-14", Decimal("12.0")), ("2026-08-03", Decimal("20.5"))]


@pytest.mark.parametrize("change,message", [
    (lambda body: body["remove"].append("business_has_registry_number"), "members of the reviewed group"),
    (lambda body: body["add"][0]["roles"].__setitem__(0, {"object_type": "firm", "role_name": "acquisition"}),
     "no role the introduced entity type plays"),
    (lambda body: body["add"][0].__setitem__("id", "firm"), "an id the model or the decision already has"),
    (lambda body: body["entity"].__setitem__("kind", "value"), "is an entity type"),
    (lambda body: body["constraints"][0].__setitem__("status", "confirmed"), "confirms nothing"),
    (lambda body: body["constraints"][0].__setitem__("role_refs", [{"fact_type": "observation_has_amount", "role": "amount"}]),
     "reads an added or rewired fact type"),
    (lambda body: body["rewire"].append(dict(body["rewire"][0])), "removed or rewired once"),
    (lambda body: body.__setitem__("requested_at", "2026-12-14T12:00:00"), "UTC offset"),
    (lambda body: body.__setitem__("surprise", 1), "restructure.surprise"),
    (lambda body: body["add"][0].__setitem__("sample_population", [{"acquisition": "A-1", "acquirer": "Alderbrook Pantry plc"}]),
     "moves and adds no rows"),
])
def test_c4_a_hostile_restructuring_is_refused_and_writes_nothing(grown: Path, capsys, change, message: str) -> None:
    info = _nominated(grown)
    body = json.loads(BODY.read_text())
    change(body)
    decision = _write(grown.parent.parent, "hostile.json", _decision(info, body))
    before = _files(grown.parent)
    for extra in (("--preview-only",), ()):
        code, _, error = _main(capsys, grown, "--nominations", FULL, "--document", DOCUMENT,
                               "--group-id", info["group"]["group_id"], "--decision", decision, *extra)
        assert code == 3 and message in error, error
    assert _files(grown.parent) == before


def test_c4_a_restructure_body_belongs_to_a_restructuring_only(grown: Path) -> None:
    info = _nominated(grown)
    options = {"group_id": info["group"]["group_id"], "nominations_path": FULL, "document_paths": [DOCUMENT]}
    body = json.loads(BODY.read_text())
    with pytest.raises(ValueError, match="only a restructuring carries a restructure body"):
        step(grown, decision=_decision(info, body, action="leave"), **options)
    with pytest.raises(ValueError, match="carries its restructure body"):
        step(grown, decision=_decision(info, None), **options)
    with pytest.raises(ValueError, match="--preview-only reads a restructuring decision"):
        step(grown, decision=_decision(info, None, action="leave"), preview_only=True, **options)
    with pytest.raises(ValueError, match="no eligible group has the selected id"):
        step(grown, group_id="0" * 64, nominations_path=FULL, document_paths=[DOCUMENT])


# --- an unrelated model: dispatches, with no nomination and a reviewer ---

QUOTE = {"user_quote": "A parcel is sent once."}


def _dispatch_model() -> dict[str, Any]:
    def entity(name: str) -> list[dict[str, Any]]:
        return [{"id": name, "name": name.title(), "kind": "entity", "reference": {"mode": "popular", "value_type": f"{name}_id"}},
                {"id": f"{name}_id", "name": name.title() + "Id", "kind": "value", "primitive": "String"}]

    def fact(identifier: str, reading: str, *players: str) -> dict[str, Any]:
        return {"id": identifier, "reading": reading,
                "roles": [{"object_type": player, "role_name": player} for player in players]}

    return {"version": 5, "model_id": "urn:example:dispatch",
            "object_types": [*entity("parcel"), *entity("sender"), *entity("depot"),
                             {"id": "day", "name": "Day", "kind": "value", "primitive": "Date"}],
            "fact_types": [fact("parcel_sent_by", "{Parcel} is sent by {Sender}", "parcel", "sender"),
                           fact("parcel_billed_to", "{Parcel} is billed to {Sender}", "parcel", "sender"),
                           fact("parcel_sent_on", "{Parcel} is sent on {Day}", "parcel", "day"),
                           fact("depot_serves", "{Depot} serves {Sender}", "depot", "sender")]}


DISPATCH = {
    "entity": {"id": "dispatch", "name": "Dispatch", "kind": "entity", "reference": {"mode": "popular", "value_type": "dispatch_id"}},
    "object_types": [{"id": "dispatch_id", "name": "DispatchId", "kind": "value", "primitive": "String"}],
    "add": [{"id": "dispatch_of_parcel", "reading": "{Dispatch} is of {Parcel}",
             "roles": [{"object_type": "dispatch", "role_name": "dispatch"}, {"object_type": "parcel", "role_name": "parcel"}]},
            {"id": "dispatch_by_sender", "reading": "{Dispatch} is by {Sender}",
             "roles": [{"object_type": "dispatch", "role_name": "dispatch"}, {"object_type": "sender", "role_name": "sender"}]}],
    "remove": ["parcel_sent_by"],
    "rewire": [{"fact_type": "parcel_billed_to", "role": "parcel", "role_name": "dispatch",
                "reading": "{Dispatch} is billed to {Sender}"}],
    "proposal_id": "restructure-dispatch", "requested_at": "2026-12-14T09:00:00+00:00",
    "rationale": "A parcel may be sent more than once; each sending is a dispatch.",
}


def _dispatch(tmp_path: Path, model: dict[str, Any] | None = None) -> tuple[Path, dict[str, Any]]:
    folder = tmp_path.resolve() / "dispatch"
    folder.mkdir()
    path = _write(folder, "model.orm.json", model or _dispatch_model())
    assert case.gnd("validate", path).returncode == 0
    info = step(path)
    while not {"parcel_sent_by", "parcel_billed_to"} <= set(info["group"]["members"]):
        assert step(path, decision=_decision(info, None, action="leave"))["reason"] == "completed"
        info = step(path)
    assert info["group"]["kind"] == "fact" and "allowed_actions" not in info["group"]
    return path, info


def _accepted(path: Path, info: dict[str, Any], body: dict[str, Any]) -> dict[str, Any]:
    body = copy.deepcopy(body)
    preview = step(path, decision=_decision(info, body), preview_only=True, group_id=info["group"]["group_id"])
    body["accepted_blast_radius_sha256"] = preview["restructure"]["blast_radius_sha256"]
    return _decision(info, body)


def test_x1_a_finder_group_of_another_model_is_restructured(tmp_path: Path) -> None:
    path, info = _dispatch(tmp_path)
    result = step(path, decision=_accepted(path, info, DISPATCH), group_id=info["group"]["group_id"])
    assert result["reason"] == "completed"
    assert result["decision"]["restructure"]["rewired"] == ["parcel_billed_to"]
    assert case.gnd("validate", path).returncode == 0
    facts = {fact["id"]: fact for fact in json.loads(path.read_text())["fact_types"]}
    assert "parcel_sent_by" not in facts and {"depot_serves", "parcel_sent_on"} <= set(facts)
    assert facts["parcel_billed_to"]["roles"][0] == {"object_type": "dispatch", "role_name": "dispatch"}
    # A fact type outside the group is as it was.
    assert facts["parcel_sent_on"]["roles"][0] == {"object_type": "parcel", "role_name": "parcel"}
    assert step(path)["reason"] in ("needs-decision", "no-eligible-group")


def test_x1_a_fact_type_outside_the_group_is_not_rewired(tmp_path: Path) -> None:
    path, info = _dispatch(tmp_path)
    body = copy.deepcopy(DISPATCH)
    body["rewire"].append({"fact_type": "parcel_sent_on", "role": "parcel", "reading": "{Dispatch} is sent on {Day}"})
    with pytest.raises(ValueError, match="members of the reviewed group: parcel_sent_on"):
        step(path, decision=_decision(info, body), preview_only=True, group_id=info["group"]["group_id"])


def _with_rule(model: dict[str, Any], fact_type: str, status: str, **more: Any) -> dict[str, Any]:
    model = copy.deepcopy(model)
    (fact,) = [fact for fact in model["fact_types"] if fact["id"] == fact_type]
    explicit = status == "confirmed"
    fact["constraints"] = [{"type": "uniqueness", "roles": ["parcel"], "modality": "alethic" if explicit else "deontic",
                            "source": "explicit" if explicit else "llm-inferred", "status": status,
                            **({"provenance": QUOTE} if explicit else
                               {"rationale": "A parcel is sent once.", "provenance": {"rationale_world_fact": "sent once"}}),
                            **more}]
    return model


def test_x1_a_confirmed_rule_on_a_removed_fact_type_refuses_and_a_proposed_one_is_named(tmp_path: Path) -> None:
    path, info = _dispatch(tmp_path, _with_rule(_dispatch_model(), "parcel_sent_by", "confirmed"))
    with pytest.raises(ValueError, match="parcel_sent_by carries a confirmed rule"):
        step(path, decision=_decision(info, DISPATCH), preview_only=True, group_id=info["group"]["group_id"])
    other = tmp_path / "proposed"
    other.mkdir()
    path, info = _dispatch(other, _with_rule(_dispatch_model(), "parcel_sent_by", "proposed"))
    preview = step(path, decision=_decision(info, DISPATCH), preview_only=True, group_id=info["group"]["group_id"])
    assert preview["restructure"]["dropped_proposed_rules"] == [
        {"fact_type": "parcel_sent_by", "type": "uniqueness", "roles": ["parcel"]}]


def test_x1_a_role_a_rule_reads_keeps_its_name(tmp_path: Path) -> None:
    path, info = _dispatch(tmp_path, _with_rule(_dispatch_model(), "parcel_billed_to", "proposed"))
    with pytest.raises(ValueError, match="keep the role name"):
        step(path, decision=_decision(info, DISPATCH), preview_only=True, group_id=info["group"]["group_id"])
    body = copy.deepcopy(DISPATCH)
    del body["rewire"][0]["role_name"]
    result = step(path, decision=_accepted(path, info, body), group_id=info["group"]["group_id"])
    (fact,) = [fact for fact in json.loads(path.read_text())["fact_types"] if fact["id"] == "parcel_billed_to"]
    # The role keeps its name and its rule; only its player changes.
    assert result["reason"] == "completed" and fact["roles"][0] == {"object_type": "dispatch", "role_name": "parcel"}
    assert fact["constraints"][0]["roles"] == ["parcel"]


def test_x1_rows_of_a_removed_or_rewired_fact_type_refuse_the_restructuring(tmp_path: Path) -> None:
    for number, name in enumerate(("parcel_sent_by", "parcel_billed_to")):
        model = _dispatch_model()
        (fact,) = [fact for fact in model["fact_types"] if fact["id"] == name]
        fact["sample_population"] = [{"parcel": "P-1", "sender": "S-1"}]
        folder = tmp_path / str(number)
        folder.mkdir()
        path, info = _dispatch(folder, model)
        with pytest.raises(ValueError, match=f"{name} holds sample rows"):
            step(path, decision=_decision(info, DISPATCH), preview_only=True, group_id=info["group"]["group_id"])


# --- after the unit's independent review: what is refused, and when the change is applied ---

def _proposed(**more: Any) -> dict[str, Any]:
    return {"modality": "deontic", "source": "llm-inferred", "status": "proposed", "rationale": "made up",
            "provenance": {"rationale_world_fact": "made up"}, **more}


def _preview(path: Path, info: dict[str, Any], body: dict[str, Any]) -> dict[str, Any]:
    return step(path, decision=_decision(info, body), preview_only=True, group_id=info["group"]["group_id"])


def test_x2_a_restructuring_is_applied_only_with_the_digest_its_preview_printed(tmp_path: Path) -> None:
    """A role that only changes its player and its name is one modified fact type; it is a breaking change all the same."""
    path, info = _dispatch(tmp_path)
    body = copy.deepcopy(DISPATCH)
    body["remove"] = []
    assert _preview(path, info, body)["restructure"]["breaking"] is True
    before = _files(path.parent)
    with pytest.raises(ValueError, match="acceptance of the reviewed blast radius"):
        step(path, decision=_decision(info, body), group_id=info["group"]["group_id"])
    wrong = {**body, "accepted_blast_radius_sha256": "0" * 64}
    with pytest.raises((ValueError, consolidation.EvolutionError), match="blast radius"):
        step(path, decision=_decision(info, wrong), group_id=info["group"]["group_id"])
    assert _files(path.parent) == before
    assert step(path, decision=_accepted(path, info, body), group_id=info["group"]["group_id"])["reason"] == "completed"


def test_x2_what_a_rule_reads_is_what_it_references_not_what_its_text_spells(tmp_path: Path) -> None:
    path, info = _dispatch(tmp_path)
    body = copy.deepcopy(DISPATCH)
    body["constraints"] = [_proposed(type="value", object_type="sender_id", allowed=["A", "B"], rationale="dispatch_of_parcel")]
    with pytest.raises(ValueError, match="reads an added or rewired fact type"):
        _preview(path, info, body)
    # A rule on an object type the restructuring itself adds belongs to it.
    body["constraints"][0]["object_type"] = "dispatch_id"
    assert _preview(path, info, body)["restructure"]["added_rules"] == [{"type": "value"}]
    # A quote elsewhere that spells the rewired fact type is not a reader of it: the rename stands.
    model = _dispatch_model()
    (other,) = [fact for fact in model["fact_types"] if fact["id"] == "depot_serves"]
    other["constraints"] = [{"type": "uniqueness", "roles": ["depot", "sender"], "modality": "alethic", "source": "explicit",
                             "status": "confirmed", "provenance": {"user_quote": "parcel_billed_to"}}]
    folder = tmp_path / "quoted"
    folder.mkdir()
    path, info = _dispatch(folder, model)
    assert _preview(path, info, DISPATCH)["restructure"]["rewired"] == ["parcel_billed_to"]


def _computed_from(source: str) -> dict[str, Any]:
    return {"derivation": "derived", "storage": "computed",
            "derivation_rule": {"body": [{"fact_type": source, "bind": {"parcel": "$p", "sender": "$s"}}],
                                "head": {"parcel": "$p", "sender": "$s"}}}


@pytest.mark.parametrize("computed,source,message", [
    ("parcel_sent_by", "parcel_billed_to", "removed fact type parcel_sent_by is computed by a derivation rule"),
    ("parcel_billed_to", "parcel_sent_by", "removed fact type parcel_sent_by is read by a rule or a derivation elsewhere"),
])
def test_x2_a_computation_is_never_dropped_or_broken_in_silence(tmp_path: Path, computed: str, source: str, message: str) -> None:
    model = _dispatch_model()
    next(fact for fact in model["fact_types"] if fact["id"] == computed).update(_computed_from(source))
    path, info = _dispatch(tmp_path, model)
    body = copy.deepcopy(DISPATCH)
    body["rewire"] = []
    with pytest.raises(ValueError, match=message):
        _preview(path, info, body)
    if computed == "parcel_billed_to":
        with pytest.raises(ValueError, match="rewired fact type parcel_billed_to is computed by a derivation rule"):
            _preview(path, info, {**copy.deepcopy(DISPATCH), "remove": []})


@pytest.mark.parametrize("reused", ["old_rule", "parcel_sent_by", "dispatch_by_sender"])
def test_x2_an_added_rule_takes_no_id_the_model_or_the_decision_has(tmp_path: Path, reused: str) -> None:
    path, info = _dispatch(tmp_path, _with_rule(_dispatch_model(), "parcel_sent_by", "proposed", id="old_rule"))
    body = copy.deepcopy(DISPATCH)
    body["add"][0]["constraints"] = [_proposed(type="uniqueness", roles=["dispatch"], id=reused)]
    with pytest.raises(ValueError, match="an added rule names an id the model or the decision already has"):
        _preview(path, info, body)
    body["add"][0]["constraints"][0]["id"] = "one_parcel_per_dispatch"
    assert _preview(path, info, body)["restructure"]["added"] == ["dispatch_of_parcel", "dispatch_by_sender"]


@pytest.mark.parametrize("change,message", [
    (lambda body: body["add"][0].__setitem__("constraints", 1), "constraints that are not a list of rules"),
    (lambda body: body["add"][0].__setitem__("constraints", ["rule"]), "constraints that are not a list of rules"),
    (lambda body: body["add"][0].__setitem__("roles", "dispatch"), "needs a list of roles"),
    (lambda body: body["add"][0].__setitem__("roles", [1, 2]), "needs a list of roles"),
])
def test_x2_a_misshapen_declaration_is_refused_with_exit_3(tmp_path: Path, capsys, change, message: str) -> None:
    path, info = _dispatch(tmp_path)
    body = copy.deepcopy(DISPATCH)
    change(body)
    decision = _write(tmp_path, "misshapen.json", _decision(info, body))
    before = _files(path.parent)
    for extra in (("--preview-only",), ()):
        code, _, error = _main(capsys, path, "--group-id", info["group"]["group_id"], "--decision", decision, *extra)
        assert code == 3 and message in error, error
    assert _files(path.parent) == before


def test_x2_a_confirmed_rule_is_not_carried_onto_another_role_player(tmp_path: Path) -> None:
    """The rule was confirmed about parcels. A role that a dispatch plays from now on would make it a rule nobody reviewed."""
    body = copy.deepcopy(DISPATCH)
    del body["rewire"][0]["role_name"]
    path, info = _dispatch(tmp_path, _with_rule(_dispatch_model(), "parcel_billed_to", "confirmed"))
    before = _files(path.parent)
    with pytest.raises(ValueError, match="parcel_billed_to is read by a confirmed rule"):
        _preview(path, info, body)
    assert _files(path.parent) == before
    model = _dispatch_model()
    model["constraints"] = [{"type": "subset", "subset_role_seq": [{"fact_type": "parcel_sent_on", "role": "parcel"}],
                             "superset_role_seq": [{"fact_type": "parcel_billed_to", "role": "parcel"}],
                             "modality": "alethic", "source": "explicit", "status": "confirmed", "provenance": QUOTE}]
    folder = tmp_path / "elsewhere"
    folder.mkdir()
    path, info = _dispatch(folder, model)
    before = _files(path.parent)
    with pytest.raises(ValueError, match="parcel_billed_to is read by a confirmed rule"):
        _preview(path, info, body)
    assert _files(path.parent) == before


def test_x2_a_recovery_is_for_the_group_the_caller_selected(tmp_path: Path, monkeypatch) -> None:
    path, info = _dispatch(tmp_path)
    decision = _accepted(path, info, DISPATCH)
    selected = info["group"]["group_id"]

    def interrupted(self, preview):
        raise RuntimeError("interrupted before publication")

    with monkeypatch.context() as patch:
        patch.setattr(consolidation.EvolutionService, "apply", interrupted)
        with pytest.raises(RuntimeError, match="interrupted"):
            step(path, decision=decision, group_id=selected)
    before = _files(path.parent)
    with pytest.raises(ValueError, match="the pending decision is for another group"):
        step(path, group_id="0" * 64)
    assert _files(path.parent) == before
    assert step(path, group_id=selected)["reason"] == "completed"
    assert "parcel_sent_by" not in {fact["id"] for fact in json.loads(path.read_text())["fact_types"]}
