"""Issue 465. A decision, never the order of observations, joins facts into events."""

import copy
import hashlib
import json
from unittest import mock

import pytest
import test_oq3c_restructure as cases
from support.oq_run import Run, seed_text
from test_consolidation_rekey import _confirm, _decide

from gnd import runrecord
from gnd.datafile import load_model_file
from gnd.evolve import consolidation
from gnd.evolve.candidates import discover_candidates


def _roles(**players):
    return [{"role_name": name, "object_type": player} for name, player in players.items()]


def _value(name, primitive="String"):
    return {"id": name, "name": name.title(), "kind": "value", "primitive": primitive}


def _source(name, doc, reading, player, values):
    return {"id": name, "reading": reading, "quote": doc.read_text(),
            "roles": _roles(org="organization", value=player),
            "rows": [{"values": {"org": "Acme", "value": value}, "quote": line}
                     for value, line in zip(values, doc.read_text().splitlines(), strict=True)]}


def _mapping(name, keys, *extra):
    return {"fact_type": name, "assignments": [{"row": i, "key": key} for i, key in enumerate(keys)],
            "project": [{"fact_type": "offered_by", "roles": {"issuer": "org"}}, *extra]}


@pytest.fixture
def offerings(tmp_path):
    return _offerings(tmp_path)


def _offerings(tmp_path, *, tranches=(), amount_primitive="Integer"):
    dates, amounts, later = [tmp_path / name for name in ("dates.md", "amounts.md", "market.md")]
    dates.write_text("Acme issued 1 million shares on 2024-03-01.\nAcme issued 2 million shares on 2025-06-12.")
    if tranches:
        keys, values = zip(*tranches, strict=True)
        amounts.write_text("\n".join(f"Acme raised {value} million for tranche {i}."
                                     for i, value in enumerate(values, 1)))
    else:
        amounts.write_text("Acme raised 30 million in 2025.\nAcme raised 10 million in 2024.")
        values, keys = [30, 10], ["O2", "O1"]
    later.write_text("O1 traded in Paris.")
    need = {"id": "event-totals", "question": "When and how much did each offering raise?",
            "parts": [{"name": "offering", "kind": "entity"},
                      {"name": "day", "kind": "value", "primitive": "Date"},
                      {"name": "amount", "kind": "value", "primitive": amount_primitive}],
            "grain": "offering", "rows_per_instance": "many",
            "binding": {"body": [{"fact_type": "issued_on", "bind": {"event": "$event", "value": "$day"}},
                                 {"fact_type": "proceeds", "bind": {"event": "$event", "amount": "$amount"}}],
                        "head": {"offering": "$event", "day": "$day", "amount": "$amount"}}}
    made = Run(tmp_path / "run", [dates, amounts, later], seed=seed_text("urn:example:offerings", dates),
               needs={"format": "gnd-needs-v1", "needs": [need]})
    first = {"document": dates.name,
             "object_types": [_value("organization"), _value("day", "Date"), _value("shares", "Integer")],
             "fact_types": [_source("issued_on", dates, "{Organization} issued on {Day}", "day",
                                    ["2024-03-01", "2025-06-12"]),
                            _source("issued_shares", dates, "{Organization} issued {Shares}", "shares", [1, 2])]}
    second = {"document": amounts.name, "object_types": [_value("amount", amount_primitive)],
              "fact_types": [_source("raised", amounts, "{Organization} raised {Amount}", "amount", values)],
              "constraints": [{"host": "raised", "basis": "rows", "cue": amounts.read_text(),
                               "constraint": {"type": "uniqueness", "roles": ["org", "value"]},
                               "quote": amounts.read_text(), "rationale": "One row per observation."}]}
    for doc, reply in ((dates, first), (amounts, second)):
        for obj in reply["object_types"]:
            obj["quote"] = doc.read_text()
        made.grow(made.write(doc.stem + ".json", reply), doc.stem)

    members = ["issued_on", "raised", "issued_shares"]
    groups = [{"members": members, "relation": "overlap", "rationale": "These describe the same two offerings.",
               "evidence": [{"member": name, "declaration": name, "bearing": "supports"} for name in members]}]
    path = made.write("nominate.json", {"version": 1, "model_sha256": hashlib.sha256(made.model.read_bytes()).hexdigest(),
                                       "groups": groups})
    report = discover_candidates(load_model_file(made.model), nominations=groups)
    group = next(g for g in report["groups"] if g["signal"] == "nominated")
    options = {"nominations_path": path, "group_id": group["group_id"]}
    info = consolidation.step(made.model, **options)
    facts = {f["id"]: f for f in json.loads(made.model.read_bytes())["fact_types"]}
    citation = copy.deepcopy(facts["issued_on"]["provenance"]["spans"])
    body = {"entity": {"id": "offering", "name": "Offering", "kind": "entity",
                       "reference": {"mode": "popular", "value_type": "code"}},
            "object_types": [{**_value("code"), "provenance": {"spans": citation}}],
            "add": [{"id": "offered_by", "reading": "{Offering} is by {Organization}",
                     "roles": _roles(event="offering", issuer="organization")},
                    {"id": "proceeds", "reading": "{Offering} raised {Amount}",
                     "roles": _roles(event="offering", amount="amount"),
                     "constraints": [{**facts["raised"]["constraints"][0], "roles": ["event"]}]}],
            "remove": ["raised"],
            "rewire": [{"fact_type": "issued_on", "role": "org", "role_name": "event",
                        "reading": "{Offering} occurred on {Day}"},
                       {"fact_type": "issued_shares", "role": "org", "reading": "{Offering} issued {Shares}"}],
            "row_mapping": [_mapping("issued_on", ["O1", "O2"]),
                            _mapping("raised", keys, {"fact_type": "proceeds", "roles": {"amount": "value"}}),
                            _mapping("issued_shares", ["O1", "O2"])],
            "proposal_id": "split-offerings", "requested_at": "2026-12-21T00:00:00Z",
            "rationale": "Distinguish successive offerings by the same issuer."}
    return made, cases._decision(info, body), options


def _preview(made, decision, options):
    return consolidation.step(made.model, decision=decision, preview_only=True, **options)["restructure"]


def _accept(made, decision, options):
    summary = _preview(made, decision, options)
    decision["restructure"]["accepted_blast_radius_sha256"] = summary["blast_radius_sha256"]
    return summary


def _rebind(made, decision, options, document):
    made.model.write_text(json.dumps(document))
    digest = hashlib.sha256(made.model.read_bytes()).hexdigest()
    path = options["nominations_path"]
    nomination = json.loads(path.read_bytes())
    path.write_text(json.dumps({**nomination, "model_sha256": digest}))
    return cases._decision(consolidation.step(made.model, **options), decision["restructure"])


def _add_empty_listing(body):
    body["add"].append({"id": "listed_on", "reading": "{Offering} listed by {Organization}",
                        "roles": _roles(event="offering", venue="organization"),
                        "provenance": body["object_types"][0]["provenance"],
                        "constraints": copy.deepcopy(body["add"][1]["constraints"])})


@pytest.mark.parametrize("allowed, accepted", [(None, True), (["O1", "O2"], True), (["O1"], False)])
def test_empty_added_fact_keeps_its_proposed_rule(offerings, allowed, accepted):
    made, decision, options = offerings
    body = decision["restructure"]
    _add_empty_listing(body)
    if allowed:
        body["constraints"] = [_value_rule(body, "code", allowed)]
    if not accepted:
        before = cases._files(made.folder)
        with pytest.raises(ValueError, match="affected constraint"):
            _preview(made, decision, options)
        assert cases._files(made.folder) == before
        return
    _accept(made, decision, options)
    consolidation.step(made.model, decision=decision, **options)
    listed = next(f for f in json.loads(made.model.read_bytes())["fact_types"] if f["id"] == "listed_on")
    assert not listed.get("sample_population")
    assert listed["constraints"][0]["status"] == "proposed"


@pytest.mark.parametrize("explicit_empty", [False, True])
@pytest.mark.parametrize("reverse", [False, True])
def test_proposed_subset_with_empty_listing(offerings, explicit_empty, reverse):
    made, decision, options = offerings
    body = decision["restructure"]
    _add_empty_listing(body)
    if explicit_empty:
        body["add"][-1]["sample_population"] = []
    left, right = ("offered_by", "listed_on") if reverse else ("listed_on", "offered_by")
    rule = dict(_rule_metadata(body), type="subset",
                subset_role_seq=[{"fact_type": left, "role": "event"}],
                superset_role_seq=[{"fact_type": right, "role": "event"}])
    body["constraints"] = [rule]
    before = cases._files(made.folder)
    if reverse:
        with pytest.raises(ValueError, match="affected constraint"):
            _preview(made, decision, options)
        assert cases._files(made.folder) == before
        return
    _accept(made, decision, options)
    assert cases._files(made.folder) == before
    consolidation.step(made.model, decision=decision, **options)
    assert json.loads(made.model.read_bytes())["constraints"] == [rule]


def _rule_metadata(body):
    rule = body["add"][1]["constraints"][0]
    return {k: v for k, v in rule.items() if k not in ("type", "roles")}


def _value_rule(body, player, allowed):
    return dict(_rule_metadata(body), type="value", object_type=player, allowed=allowed)


def test_unplayed_currency_restriction_survives_row_move(offerings):
    made, decision, options = offerings
    document = json.loads(made.model.read_bytes())
    organization = next(obj for obj in document["object_types"] if obj["id"] == "organization")
    document["object_types"].append(dict(organization, id="currency", name="Currency"))
    restriction = _value_rule(decision["restructure"], "currency", ["EUR", "USD"])
    document["constraints"] = [restriction]
    decision = _rebind(made, decision, options, document)
    _accept(made, decision, options)
    consolidation.step(made.model, decision=decision, **options)
    assert json.loads(made.model.read_bytes())["constraints"] == [restriction]


def _currency_dispatch(tmp_path, shape, observed=()):
    model = cases._dispatch_model()
    model["object_types"].append(_value("currency"))
    model["constraints"] = [{"id": "currencies", "type": "value", "object_type": "currency",
                             "allowed": ["EUR", "USD"], "modality": "alethic", "source": "explicit",
                             "status": "confirmed", "provenance": {"user_quote": "Only EUR and USD are accepted."}}]
    model["fact_types"][0]["sample_population"] = [{"parcel": "P", "sender": "S"}]
    if observed:
        model["fact_types"].append({"id": "depot_accepts", "reading": "{Depot} accepts {Currency}",
                                    "roles": _roles(depot="depot", currency="currency"),
                                    "sample_population": [{"depot": "A", "currency": code} for code in observed]})
    path, info = cases._dispatch(tmp_path, model)
    body = copy.deepcopy(cases.DISPATCH)
    body["row_mapping"] = [{"fact_type": "parcel_sent_by", "assignments": [{"row": 0, "key": "D"}],
                            "project": [{"fact_type": "dispatch_of_parcel", "roles": {"parcel": "parcel"}},
                                        {"fact_type": "dispatch_by_sender", "roles": {"sender": "sender"}}]}]
    if shape != "unplayed":
        price = {"id": "priced_in", "reading": "{Dispatch} priced in {Currency}",
                 "roles": _roles(event="dispatch", currency="currency")}
        if shape == "empty":
            price["sample_population"] = []
        body["add"].append(price)
    return path, info, body


@pytest.mark.parametrize("shape, observed", [
    ("unplayed", ()), ("omitted", ()), ("empty", ()),
    ("omitted", ("EUR", "USD")), ("empty", ("EUR", "USD")),
])
def test_confirmed_currency_rule_survives_empty_addition(tmp_path, capsys, shape, observed):
    path, info, body = _currency_dispatch(tmp_path, shape, observed)
    before = cases._files(path.parent)
    original = json.loads(path.read_bytes())
    decision = cases._decision(info, body)
    decision_path = cases._write(tmp_path, "decision.json", decision)
    args = (path, "--group-id", info["group"]["group_id"], "--decision", decision_path)
    code, preview, error = cases._main(capsys, *args, "--preview-only")
    assert cases._files(path.parent) == before
    assert code == 0, error
    assert preview["restructure"]["added_rules"] == []
    body["accepted_blast_radius_sha256"] = preview["restructure"]["blast_radius_sha256"]
    cases._write(tmp_path, "decision.json", decision)
    code, result, error = cases._main(capsys, *args)
    assert code == 0 and result["reason"] == "completed", error
    applied = json.loads(path.read_bytes())
    assert applied["constraints"] == original["constraints"]
    assert not any(f.get("constraints") for f in applied["fact_types"])
    facts, verdicts, _ = consolidation.sample_population_report(load_model_file(path))
    assert list(verdicts.values()) == ["pass" if observed else "vacuous"]
    assert not facts.get("priced_in")
    assert [row["currency"] for rows in facts.values() for row in rows if "currency" in row] == list(observed)
    entry, = consolidation.journal_entries(path)
    assert entry["restructure"] == preview["restructure"]


@pytest.mark.parametrize("shape", ["omitted", "empty"])
@pytest.mark.parametrize("damage", ["disallowed", "unresolved"])
def test_confirmed_currency_rule_refusals_are_read_only(tmp_path, capsys, shape, damage):
    path, info, body = _currency_dispatch(tmp_path, shape, ("GBP",) if damage == "disallowed" else ())
    if damage == "unresolved":
        body["add"][-1]["roles"].append({"role_name": "fee", "object_type": "unknown_fee"})
        body["add"][-1]["reading"] += " with {UnknownFee}"
    decision = cases._write(tmp_path, "decision.json", cases._decision(info, body))
    before = cases._files(path.parent)
    for flags in (("--preview-only",), ()):
        code, _, error = cases._main(capsys, path, "--group-id", info["group"]["group_id"],
                                     "--decision", decision, *flags)
        assert code == 3, error
        assert ("affected constraint" if damage == "disallowed" else "unknown_fee") in error, error
        assert cases._files(path.parent) == before


@pytest.mark.parametrize("shape", ["omitted", "empty"])
@pytest.mark.parametrize("missing", ["subject", "object", "verdict"])
def test_confirmed_currency_rule_requires_complete_sample_report(tmp_path, capsys, shape, missing):
    path, info, body = _currency_dispatch(tmp_path, shape)
    # Obtain a valid approval before disturbing the report, leaving the model valid.
    decision = cases._write(tmp_path, "decision.json", cases._accepted(path, info, body))
    args = (path, "--group-id", info["group"]["group_id"], "--decision", decision)
    report = consolidation.sample_population_report

    def incomplete_report(candidate):
        facts, verdicts, subjects = report(candidate)
        assert verdicts == {"constraints[0]": "vacuous"}
        if missing == "subject":
            resolve = subjects.for_constraint
            subjects.for_constraint = lambda rule, host: resolve(rule, host) | {"unknown_fact"}
        elif missing == "object":
            scope = subjects.object_scope
            subjects.object_scope = lambda rule: scope(rule) | {"unknown_object"}
        else:
            del verdicts["constraints[0]"]
        return facts, verdicts, subjects

    before = cases._files(path.parent)
    for flags in (("--preview-only",), ()):
        with mock.patch.object(consolidation, "sample_population_report", side_effect=incomplete_report) as checked:
            code, _, error = cases._main(capsys, *args, *flags)
        checked.assert_called_once()
        assert code == 3 and "affected constraint at constraints[0]" in error, error
        assert cases._files(path.parent) == before


@pytest.mark.parametrize("guard, diagnostic", [
    ("rewired", "affected constraint"), ("external", "reference-bound population"),
])
def test_empty_currency_addition_does_not_clear_other_review_requirements(tmp_path, guard, diagnostic):
    path, _, body = _currency_dispatch(tmp_path, "omitted")
    model = json.loads(path.read_bytes())
    if guard == "rewired":
        billed = next(f for f in model["fact_types"] if f["id"] == "parcel_billed_to")
        billed["roles"].extend(_roles(currency="currency"))
        billed["reading"] += " in {Currency}"
        body["rewire"][0]["reading"] += " in {Currency}"
    else:
        population = cases._write(path.parent, "fixed.json", {
            "population": {"model": path.name, "model_id": model["model_id"],
                           "source": "fixture", "covers": ["depot_serves"]},
            "facts": {"depot_serves": [{"depot": "B", "sender": "S"}]}})
        model["reference_populations"] = [{"id": "fixed", "path": population.name,
                                           "sha256": hashlib.sha256(population.read_bytes()).hexdigest(),
                                           "fact_types": ["depot_serves"]}]
    path.write_text(json.dumps(model))
    report = discover_candidates(load_model_file(path))
    group = next(g for g in report["groups"] if {"parcel_sent_by", "parcel_billed_to"} <= set(g["members"]))
    info = consolidation.step(path, group_id=group["group_id"])
    before = cases._files(path.parent)
    with pytest.raises(ValueError, match=diagnostic):
        cases._preview(path, info, body)
    assert cases._files(path.parent) == before


def test_projected_rows_must_still_satisfy_proposed_uniqueness(offerings):
    made, decision, options = offerings
    owner, proceeds = decision["restructure"]["add"]
    owner["constraints"] = [dict(proceeds["constraints"][0], roles=["issuer"])]
    before = cases._files(made.folder)
    with pytest.raises(ValueError, match="affected constraint"):
        _preview(made, decision, options)
    assert cases._files(made.folder) == before


def test_offerings_survive_review_and_growth(offerings):
    made, decision, options = offerings
    before = cases._files(made.folder)
    old = {f["id"]: f for f in json.loads(made.model.read_bytes())["fact_types"]}
    preview = _accept(made, decision, options)
    assert before == cases._files(made.folder)
    assert preview["row_mapping"] == decision["restructure"]["row_mapping"]
    assert preview["dropped_proposed_rules"][0]["fact_type"] == "raised"
    assert preview["added_rules"][0]["fact_type"] == "proceeds"
    result = consolidation.step(made.model, decision=decision, **options)
    assert result["decision"]["restructure"] == preview
    assert result["reason"] == "completed"
    facts = {f["id"]: f for f in json.loads(made.model.read_bytes())["fact_types"]}
    assert "raised" not in facts
    assert facts["proceeds"]["constraints"][0]["status"] == "proposed"
    for name, role, field, expected in (
        ("issued_on", "event", "value", {"O1": "2024-03-01", "O2": "2025-06-12"}),
        ("issued_shares", "org", "value", {"O1": 1, "O2": 2}),
        ("proceeds", "event", "amount", {"O1": 10, "O2": 30}),
        ("offered_by", "event", "issuer", {"O1": "Acme", "O2": "Acme"}),
    ):
        rows = facts[name]["sample_population"]
        assert len(rows) == 2 and {r[role]: r[field] for r in rows} == expected
    for source, target in (("issued_on", "issued_on"), ("issued_shares", "issued_shares"), ("raised", "proceeds")):
        assert facts[target]["provenance"]["sample_spans"] == old[source]["provenance"]["sample_spans"]
        for item in old[source]["provenance"]["sample_spans"]:
            assert item["span"] in facts["offered_by"]["provenance"]["spans"]
    assert made.status()["next"] != "reconcile"
    packet = runrecord.checkpoint(made.record)[0]
    assert any(f["group_id"] == options["group_id"] and f["outcome"] == "consolidated" for f in packet["families"])
    assert packet["model_sha256"] == result["decision"]["after"]
    # Only a separate reviewer decision establishes one amount per offering.
    assert _decide(made, _confirm("proceeds"))[0] == 0
    resolutions = made.write("reviewed-gaps.json", {"format": "gnd-resolutions-v1", "kept": [
        {"kind": "name-keyed-entities", "item": "offering",
         "reason": "The reviewer assigned a unique code to each event across both documents."},
        *[{"kind": "unconstrained-fact-types", "item": name,
           "reason": "These observations do not establish a general cardinality rule."}
          for name in ("issued_on", "issued_shares", "offered_by")]]})
    assert made.checkpoint("--record-review", "--resolutions", resolutions)[0] == 0
    readiness, ready = runrecord.readiness(made.record, resolutions=resolutions)
    assert ready and readiness["needs"] == [{"need": "event-totals", "outcome": "pass"}]
    quote = made.document("market.md").read_text()
    reply = {"document": "market.md", "object_types": [{**_value("market"), "quote": quote}],
             "fact_types": [{"id": "listed", "reading": "{Offering} traded on {Market}", "quote": quote,
                             "roles": _roles(event="offering", market="market"),
                             "rows": [{"values": {"event": "O1", "market": "Paris"}, "quote": quote}]}]}
    assert made.grow(made.write("later.json", reply), "later")["outcome"] == "applied"
    assert made.status()["documents_completed"] == 3


@pytest.mark.parametrize("damage, diagnostic", [
    ("missing-fact", "every populated"), ("extra-fact", "every populated"), ("duplicate-fact", "every populated"),
    ("missing-row", "every row"), ("duplicate-row", "duplicate assignment"), ("unknown-row", "unknown row"),
    ("boolean-row", "assignments"), ("empty-key", "key"), ("numeric-key", "key"), ("untrimmed", "key"),
    ("conflict", "conflicting values"), ("wrong-type", "invalid or repeated role"),
    ("missing-role", "unmapped roles"), ("unknown-role", "non-event role"),
    ("reused-role", "invalid or repeated role"), ("foreign-target", "unknown or repeated projection"),
    ("injected-row", "holds rows"), ("injected-binding", "sample spans"), ("confirmed", "confirmed"),
    ("invalid-identifier", "Integer"), ("no-acceptance", "acceptance"), ("stale-model", "differs"),
])
def test_invalid_move_is_a_read_only_cli_refusal(offerings, capsys, tmp_path, damage, diagnostic):
    made, decision, options = offerings
    body = decision["restructure"]
    mapping = body["row_mapping"]
    rows = mapping[1]["assignments"]
    projects = mapping[1]["project"]
    if damage == "missing-fact":
        mapping.pop()
    elif damage == "extra-fact":
        mapping.append(_mapping("elsewhere", ["E"]))
    elif damage == "duplicate-fact":
        mapping.append(mapping[0])
    elif damage == "missing-row":
        rows.pop()
    elif damage == "duplicate-row":
        rows[1]["row"] = 0
    elif damage == "unknown-row":
        rows[1]["row"] = 2
    elif damage == "boolean-row":
        rows[0]["row"] = False
    elif damage in ("empty-key", "numeric-key", "untrimmed", "conflict"):
        rows[0]["key"] = {"empty-key": "", "numeric-key": 3, "untrimmed": " O1", "conflict": "O1"}[damage]
    elif damage == "wrong-type":
        projects[0]["roles"]["issuer"] = "value"
    elif damage == "missing-role":
        projects.pop()
    elif damage == "unknown-role":
        projects[0]["roles"] = {"nonexistent": "org"}
    elif damage == "reused-role":
        projects[1]["roles"]["amount"] = "org"
    elif damage == "foreign-target":
        projects[0]["fact_type"] = "issued_on"
    elif damage == "injected-row":
        body["add"][0]["sample_population"] = [{"event": "O3", "issuer": "Other"}]
    elif damage == "injected-binding":
        body["add"][0]["provenance"] = {"sample_spans": [{"row": 0}]}
    elif damage == "confirmed":
        body["add"][1]["constraints"][0]["status"] = "confirmed"
    elif damage == "invalid-identifier":
        body["object_types"][0]["primitive"] = "Integer"
    elif damage == "stale-model":
        _accept(made, decision, options)
        decision["model_sha256"] = "a" * 64
    before = cases._files(made.folder)
    path = cases._write(tmp_path, "decision.json", decision)
    code, _, error = cases._main(capsys, made.model, "--group-id", options["group_id"],
                                 "--nominations", options["nominations_path"], "--decision", path)
    assert code == 3 and diagnostic in error, error
    assert cases._files(made.folder) == before


TRANCHES = (("O2", 30), ("O1", 10), ("O1", 5))


def _tranches(tmp_path, observations=TRANCHES, *, amount_primitive="Integer"):
    made, decision, options = _offerings(tmp_path, tranches=observations, amount_primitive=amount_primitive)
    body = decision["restructure"]
    del body["add"][1]["constraints"]
    body["row_mapping"][1]["project"][1]["multiple"] = True
    return made, decision, options


@pytest.mark.parametrize("primitive, observations, positions", [
    ("Integer", TRANCHES, [0, 1, 2]),
    ("Integer", TRANCHES[::-1], [0, 1, 2]),
    ("Integer", (*TRANCHES, ("O1", 10)), [0, 1, 2, 1]),
    ("Integer", (*TRANCHES, ("O2", 10)), [0, 1, 2, 3]),
    ("Decimal", (("O2", "30"), ("O1", "10.0"), ("O1", "10")), [0, 1, 1]),
    ("Rational", (("O2", "30/1"), ("O1", "20/2"), ("O1", "10/1")), [0, 1, 1]),
    ("String", (("O2", "30"), ("O1", "10.0"), ("O1", "10")), [0, 1, 2]),
])
def test_multiple_proceeds_preserve_observations(tmp_path, primitive, observations, positions):
    made, decision, options = _tranches(tmp_path, observations, amount_primitive=primitive)
    before = cases._files(made.folder)
    source = next(f for f in json.loads(made.model.read_bytes())["fact_types"] if f["id"] == "raised")
    preview = _accept(made, decision, options)
    assert cases._files(made.folder) == before
    assert preview["row_mapping"] == decision["restructure"]["row_mapping"]
    assert preview["projected_rows"]["raised"]["proceeds"] == positions
    consolidation.step(made.model, decision=decision, **options)
    facts = {f["id"]: f for f in json.loads(made.model.read_bytes())["fact_types"]}
    assert "raised" not in facts
    assert facts["offered_by"]["sample_population"] == [{"event": key, "issuer": "Acme"} for key in ("O1", "O2")]
    proceeds = facts["proceeds"]
    rows = proceeds["sample_population"]
    # The first observation supplies the stored spelling and primary citation.
    assert len(rows) == len(set(positions))
    spans = {entry["row"]: entry["span"] for entry in source["provenance"]["sample_spans"]}
    for i, position in enumerate(positions):
        key, amount = observations[positions.index(position)]
        assert rows[position] == {"event": key, "amount": amount}
        assert spans[i] in proceeds["provenance"]["spans"]
    assert proceeds["provenance"]["sample_spans"] == [
        {"row": i, "span": spans[positions.index(i)]} for i in range(len(rows))]
    entry, = consolidation.journal_entries(made.model)
    assert entry["restructure"] == preview
    assert made.status()["next"] != "reconcile"


@pytest.mark.parametrize("damage, diagnostic", [
    ("omitted", "conflicting values"), ("false", "conflicting values"), ("string", "multiple"),
    ("unique", "proceeds"), ("mixed", "offered_by"), ("mixed-first", "offered_by"),
])
def test_multiple_proceeds_refusal_is_read_only(tmp_path, capsys, damage, diagnostic):
    made, decision, options = _offerings(tmp_path, tranches=TRANCHES)
    body = decision["restructure"]
    if damage != "unique":
        del body["add"][1]["constraints"]
    projects = body["row_mapping"][1]["project"]
    if damage != "omitted":
        projects[1]["multiple"] = {"false": False, "string": "true"}.get(damage, True)
    if damage == "mixed":
        projects[0]["multiple"] = True
    elif damage == "mixed-first":
        body["row_mapping"][0]["project"][0]["multiple"] = True
    before = cases._files(made.folder)
    path = cases._write(tmp_path, "decision.json", decision)
    for extra in (["--preview-only"], []):
        code, _, error = cases._main(capsys, made.model, "--group-id", options["group_id"],
                                     "--nominations", options["nominations_path"], "--decision", path, *extra)
        assert code == 3 and diagnostic in error, error
        assert cases._files(made.folder) == before


@pytest.mark.parametrize("change", ["reorder", "swap", "swap-equal", "multiple"])
def test_acceptance_binds_row_mapping_even_for_same_candidate(tmp_path, change):
    repeated = (("O1", 10), ("O2", 10)) * 2 if change == "swap-equal" else ()
    made, decision, options = _offerings(tmp_path, tranches=repeated)
    before = cases._files(made.folder)
    original = _accept(made, decision, options)
    body = decision["restructure"]
    entries = body["row_mapping"][1]["assignments"]
    if change == "reorder":
        entries.reverse()
    elif change == "multiple":
        projection = body["row_mapping"][1]["project"][1]
        projection["multiple"] = False
        assert _preview(made, decision, options) == original
        projection["multiple"] = True
    else:
        # With repeated evidence, the first two rows still supply the primary citations.
        left, right = entries[-2:]
        left["key"], right["key"] = right["key"], left["key"]
    with pytest.raises(consolidation.EvolutionError, match="accepted blast radius"):
        consolidation.step(made.model, decision=decision, **options)
    del body["accepted_blast_radius_sha256"]
    changed = _preview(made, decision, options)
    assert (original["candidate_model_sha256"] == changed["candidate_model_sha256"]) == (change != "swap")
    assert changed["blast_radius_sha256"] != original["blast_radius_sha256"]
    assert before == cases._files(made.folder)


@pytest.mark.parametrize("stage", ["before", "after", "finalized"])
@pytest.mark.parametrize("multiple", [False, True])
def test_retry_is_exactly_once(tmp_path, monkeypatch, stage, multiple):
    made, decision, options = _tranches(tmp_path) if multiple else _offerings(tmp_path)
    preview = _accept(made, decision, options)
    method = "finalize" if stage == "finalized" else "apply"
    original = getattr(consolidation.EvolutionService, method)

    def interrupt(service, operation):
        if stage != "before":
            original(service, operation)
        raise RuntimeError("interrupted")

    with monkeypatch.context() as patch:
        patch.setattr(consolidation.EvolutionService, method, interrupt)
        with pytest.raises(RuntimeError, match="interrupted"):
            consolidation.step(made.model, decision=decision, **options)
    wrong = copy.deepcopy(decision)
    if multiple:
        del wrong["restructure"]["row_mapping"][1]["project"][1]["multiple"]
    else:
        wrong["restructure"]["row_mapping"][0]["assignments"].reverse()
    with pytest.raises(ValueError, match="pending"):
        consolidation.step(made.model, decision=wrong, **options)
    assert consolidation.step(made.model, decision=decision, **options)["reason"] == "completed"
    assert hashlib.sha256(made.model.read_bytes()).hexdigest() == preview["candidate_model_sha256"]
    before = cases._files(made.folder)
    assert consolidation.step(made.model, decision=decision, **options)["reason"] == "already-completed"
    assert cases._files(made.folder) == before
    entry, = consolidation.journal_entries(made.model)
    assert entry["restructure"] == preview
    assert made.status()["next"] != "reconcile"


@pytest.mark.parametrize("reverse", [False, True])
def test_multiple_uses_every_destination_role_across_sources(tmp_path, reverse):
    model = cases._dispatch_model()
    facts = {f["id"]: f for f in model["fact_types"]}
    sent, billed = "parcel_sent_by", "parcel_billed_to"
    facts[sent]["sample_population"] = [{"parcel": "A", "sender": "Q"}, {"parcel": "A", "sender": "R"}]
    facts[billed]["sample_population"] = [{"parcel": "A", "sender": "Q"}, {"parcel": "B", "sender": "Q"},
                                          {"parcel": "A", "sender": "Q"}]
    path, info = cases._dispatch(tmp_path, model)
    body = copy.deepcopy(cases.DISPATCH)
    body["remove"], body["rewire"] = [sent, billed], []
    body["add"] = [{"id": "shipment_pair", "reading": "{Dispatch} delivers {Parcel} from {Sender}",
                    "roles": _roles(event="dispatch", item="parcel", party="sender")}]
    body["row_mapping"] = [
        {"fact_type": name, "assignments": [{"row": i, "key": key} for i, key in enumerate(keys)],
         "project": [{"fact_type": "shipment_pair", "multiple": True, "roles": roles}]}
        for name, keys, roles in [(sent, ["D1", "D1"], {"item": "parcel", "party": "sender"}),
                                  (billed, ["D1", "D1", "D2"], {"party": "sender", "item": "parcel"})]]
    if reverse:
        body["row_mapping"].reverse()
    accepted = cases._accepted(path, info, body)
    result = consolidation.step(path, decision=accepted, group_id=info["group"]["group_id"])
    rows = next(f["sample_population"] for f in json.loads(path.read_bytes())["fact_types"]
                if f["id"] == "shipment_pair")
    positions = result["decision"]["restructure"]["projected_rows"]
    assert len(rows) == 4
    for mapping in body["row_mapping"]:
        name = mapping["fact_type"]
        for assignment in mapping["assignments"]:
            i = assignment["row"]
            source = facts[name]["sample_population"][i]
            assert rows[positions[name]["shipment_pair"][i]] == {
                "event": assignment["key"], "item": source["parcel"], "party": source["sender"]}
    entry, = consolidation.journal_entries(path)
    assert entry["restructure"]["projected_rows"] == positions


@pytest.mark.parametrize("multiple", [False, True])
def test_dispatch_keeps_unrelated_facts_and_redaction(tmp_path, multiple):
    model = cases._dispatch_model()
    facts = {fact["id"]: fact for fact in model["fact_types"]}
    facts["parcel_sent_by"]["sample_population"] = [{"parcel": "P", "sender": "S"}]
    facts["parcel_sent_by"]["roles"][1]["redact"] = True
    if multiple:
        facts["parcel_sent_by"]["sample_population"].append({"parcel": "Q", "sender": "S"})
        facts["parcel_sent_by"]["roles"][0]["redact"] = True
    facts["parcel_billed_to"]["sample_population"] = [{"parcel": "P", "sender": "B"}]
    facts["parcel_sent_on"]["sample_population"] = [{"parcel": "P", "day": "2024-07-01"}]
    path, info = cases._dispatch(tmp_path, model)
    body = copy.deepcopy(cases.DISPATCH)
    body["row_mapping"] = [
        {"fact_type": name, "assignments": [{"row": 0, "key": "S-1"}],
         "project": [{"fact_type": "dispatch_of_parcel", "roles": {"parcel": "parcel"}},
                     *([{"fact_type": "dispatch_by_sender", "roles": {"sender": "sender"}}]
                       if name == "parcel_sent_by" else [])]}
        for name in ("parcel_billed_to", "parcel_sent_by")]
    if multiple:
        for mapping in body["row_mapping"]:
            mapping["project"][0]["multiple"] = True
        body["row_mapping"][1]["assignments"].append({"row": 1, "key": "S-1"})
    accepted = cases._accepted(path, info, body)
    consolidation.step(path, decision=accepted, group_id=info["group"]["group_id"])
    result = {f["id"]: f for f in json.loads(path.read_bytes())["fact_types"]}
    assert result["parcel_sent_on"] == facts["parcel_sent_on"]
    assert result["dispatch_by_sender"]["redact"] is True
    parcels = result["dispatch_of_parcel"]
    expected = ["P", "Q"] if multiple else ["P"]
    assert parcels["sample_population"] == [{"dispatch": "S-1", "parcel": parcel} for parcel in expected]
    if multiple:
        assert parcels["redact"] is True
    assert result["parcel_billed_to"]["sample_population"] == [{"dispatch": "S-1", "sender": "B"}]


def test_row_free_identity_is_unchanged(tmp_path):
    path, info = cases._dispatch(tmp_path)
    decision = cases._accepted(path, info, cases.DISPATCH)
    assert "row_mapping" not in consolidation._payload(consolidation.Decision.model_validate(decision))["restructure"]


def test_scrambled_citations_bind_by_row_and_record_every_contributor(offerings):
    made, decision, options = offerings
    document = json.loads(made.model.read_bytes())
    raised = next(f for f in document["fact_types"] if f["id"] == "raised")
    spans = raised["provenance"]["sample_spans"]
    spans.reverse()
    decision = _rebind(made, decision, options, document)
    preview = _accept(made, decision, options)
    assert preview["projected_rows"]["raised"] == {"offered_by": [1, 0], "proceeds": [0, 1]}
    consolidation.step(made.model, decision=decision, **options)
    facts = {f["id"]: f for f in json.loads(made.model.read_bytes())["fact_types"]}
    assert facts["proceeds"]["provenance"]["sample_spans"] == list(reversed(spans))
    for entry in spans:
        assert entry["span"] in facts["offered_by"]["provenance"]["spans"]


@pytest.mark.parametrize("pending", [True, False])
def test_journal_cannot_substitute_another_mapping(offerings, monkeypatch, pending):
    made, decision, options = offerings
    _accept(made, decision, options)
    if pending:
        def stop(*args):
            raise RuntimeError("interrupted")
        with monkeypatch.context() as patch:
            patch.setattr(consolidation.EvolutionService, "apply", stop)
            with pytest.raises(RuntimeError):
                consolidation.step(made.model, decision=decision, **options)
    else:
        consolidation.step(made.model, decision=decision, **options)
    journal, = (made.folder / ".gnd-consolidation").glob("*/decisions.json")
    state = json.loads(journal.read_bytes())
    entry = state["pending"] if pending else state["completed"][0]
    entry["restructure"]["projected_rows"]["raised"]["offered_by"].reverse()
    journal.write_text(json.dumps(state))
    before = cases._files(made.folder)
    with pytest.raises(ValueError, match="row mapping"):
        if pending:
            consolidation.step(made.model, **options)
        else:
            consolidation.journal_entries(made.model)
    assert cases._files(made.folder) == before


@pytest.mark.parametrize("damage", ["confirmed", "reader", "outside", "bad-provenance", "bad-span", "unused"])
def test_populated_restructuring_keeps_existing_guards(tmp_path, damage):
    model = cases._dispatch_model()
    fact = model["fact_types"][0]
    fact["sample_population"] = [{"parcel": "P", "sender": "S"}]
    body = copy.deepcopy(cases.DISPATCH)
    body["row_mapping"] = [{"fact_type": fact["id"], "assignments": [{"row": 0, "key": "D"}],
                            "project": [{"fact_type": "dispatch_of_parcel", "roles": {"parcel": "parcel"}},
                                        {"fact_type": "dispatch_by_sender", "roles": {"sender": "sender"}}]}]
    if damage == "confirmed":
        model = cases._with_rule(model, fact["id"], "confirmed")
        reason = "confirmed rule"
    elif damage == "reader":
        model["constraints"] = [cases._proposed(type="subset",
                                  subset_role_seq=[{"fact_type": "parcel_sent_by", "role": "parcel"}],
                                  superset_role_seq=[{"fact_type": "parcel_billed_to", "role": "parcel"}])]
        reason = "read by a rule"
    elif damage == "outside":
        body["remove"].append("depot_serves")
        reason = "reviewed group"
    elif damage == "bad-provenance":
        body["add"][0]["provenance"] = "uncited"
        reason = "invalid provenance"
    elif damage == "bad-span":
        body["add"][0]["provenance"] = {"spans": "uncited"}
        reason = "invalid provenance"
    else:
        body["row_mapping"][0]["project"][1]["roles"] = {"sender": "parcel"}
        reason = "invalid or repeated role"
    path, info = cases._dispatch(tmp_path, model)
    before = cases._files(path.parent)
    with pytest.raises(ValueError, match=reason):
        cases._preview(path, info, body)
    assert cases._files(path.parent) == before


def test_rewire_only_preserves_the_pinned_role_players(tmp_path):
    model = cases._dispatch_model()
    model["fact_types"][1]["sample_population"] = [{"parcel": "P", "sender": "B"}]
    included = cases._write(tmp_path, "types.orm.json", {
        "version": 4, "model_id": "reviewed-players", "object_types": model["object_types"], "fact_types": []})
    original = included.read_bytes()
    pin = {"id": "players", "path": included.name, "sha256": hashlib.sha256(original).hexdigest()}
    path = cases._write(tmp_path, "model.orm.json", {**model, "object_types": [], "includes": [pin]})
    report = discover_candidates(load_model_file(path))
    group = next(g for g in report["groups"] if {"parcel_sent_by", "parcel_billed_to"} <= set(g["members"]))
    info = consolidation.step(path, group_id=group["group_id"])
    body = copy.deepcopy(cases.DISPATCH)
    body["remove"] = []
    body["add"] = [body["add"][0]]
    body["row_mapping"] = [{"fact_type": "parcel_billed_to", "assignments": [{"row": 0, "key": "D1"}],
                            "project": [{"fact_type": "dispatch_of_parcel", "roles": {"parcel": "parcel"}}]}]
    accepted = cases._accepted(path, info, body)
    consolidation.step(path, decision=accepted, group_id=group["group_id"])
    document = json.loads(path.read_bytes())
    assert included.read_bytes() == original and document["includes"] == [pin]
    facts = {fact["id"]: fact for fact in document["fact_types"]}
    assert facts["dispatch_of_parcel"]["sample_population"] == [{"dispatch": "D1", "parcel": "P"}]
    assert facts["parcel_billed_to"]["sample_population"] == [{"dispatch": "D1", "sender": "B"}]
