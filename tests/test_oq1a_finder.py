"""Unit U4 (phase OQ1a): the finder's new signals, nominations of fact types, missing entities and keeps.

The gates on the regression case are in ``test_oq0_regression_case.py``
(targets x07 and x08). These tests use small made-up models of a delivery
yard and the made-up lending library, so no signal is fitted to the case.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import pytest
from support import oq_regression as case
from support import oq_run
from support.oq_regression import (
    planning_guard,  # noqa: F401  (autouse: the planning folder is closed)
)
from support.oq_run import LENDING, run

from gnd.datafile import load_model_file
from gnd.evolve import candidates, nominations

REPO = Path(__file__).resolve().parents[1]
PAGE = REPO / "src/gnd/skills/gnd-consolidate/references/nominations.md"
SKILL = REPO / "src/gnd/skills/gnd-consolidate/SKILL.md"


def _name(identifier: str) -> str:
    return identifier.title().replace("_", "")


def _model(entities: list[str], facts: list[tuple[str, str, list[str]]], values: tuple[str, ...] = ()) -> dict[str, Any]:
    """A plain model: each entity keyed by its own id type, each fact type a verb over its players."""
    objects: list[dict[str, Any]] = []
    for entity in entities:
        objects += [{"id": entity, "name": _name(entity), "kind": "entity",
                     "reference": {"mode": "popular", "value_type": f"{entity}_id"}},
                    {"id": f"{entity}_id", "name": _name(entity) + "Id", "kind": "value", "primitive": "String"}]
    objects += [{"id": value, "name": _name(value), "kind": "value", "primitive": "String"} for value in values]
    fact_types = []
    for identifier, verb, players in facts:
        seen: dict[str, int] = {}
        roles = []
        for player in players:
            seen[player] = seen.get(player, 0) + 1
            roles.append({"object_type": player,
                          "role_name": player if players.count(player) == 1 else f"{player}_{seen[player]}"})
        rest = " and ".join("{" + _name(player) + "}" for player in players[1:])
        fact_types.append({"id": identifier, "reading": "{" + _name(players[0]) + "} " + verb + " " + rest, "roles": roles})
    return {"version": 5, "model_id": "urn:example:yard", "object_types": objects, "fact_types": fact_types}


YARD = (["depot", "garage", "yard", "van", "parcel", "parcels"], [
    ("van_parked_at_depot", "is parked at", ["van", "depot"]),
    ("van_parked_at_garage", "is parked at", ["van", "garage"]),
    ("van_parked_at_yard", "is parked at", ["van", "yard"]),
    ("parcel_loaded_on_van", "is loaded on", ["parcel", "van"]),
    ("parcel_moved", "is moved by", ["parcel", "van", "depot"]),
    ("van_swaps", "swaps with", ["van", "van", "depot"]),
    ("van_between_depots", "runs between", ["van", "depot", "depot"]),
])


def _write(folder: Path, model: dict[str, Any], name: str = "yard.orm.json") -> Path:
    path = folder.resolve() / name
    path.write_text(json.dumps(model), encoding="utf-8")
    assert run("validate", path).returncode == 0
    return path


def _finder(model: Path, *extra: Any):
    return run("consolidate", "candidates", model, *extra)


def _groups(model: Path, *extra: Any) -> list[dict[str, Any]]:
    result = _finder(model, *extra)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)["groups"]


def _by_members(groups: list[dict[str, Any]]) -> dict[tuple[str, ...], dict[str, Any]]:
    return {tuple(group["members"]): group for group in groups}


@pytest.fixture(scope="module")
def yard(tmp_path_factory) -> Path:
    return _write(tmp_path_factory.mktemp("yard"), _model(*YARD))


# --- F1: a fact type whose role players contain another's ---

def test_f1_contained_parts_groups_each_part_with_its_wholes(yard: Path) -> None:
    found = {members: group for members, group in _by_members(_groups(yard)).items()
             if group["signal"] == "contained-parts"}
    # The part's players are counted: van and depot are in all three wholes, van twice or depot twice included.
    assert sorted(found) == [("parcel_loaded_on_van", "parcel_moved"),
                             ("parcel_moved", "van_between_depots", "van_parked_at_depot", "van_swaps")]
    whole = found[("parcel_moved", "van_between_depots", "van_parked_at_depot", "van_swaps")]
    assert (whole["kind"], whole["score"], whole["parts"]) == ("fact", 80, ["van_parked_at_depot"])


def test_f1_a_part_needs_each_player_as_often_as_it_has_it(tmp_path: Path) -> None:
    model = _write(tmp_path, _model(["van", "depot"], [
        ("van_tows_van", "tows", ["van", "van"]), ("depot_supplies_depot", "supplies", ["depot", "depot"]),
        ("van_serves", "serves", ["van", "depot", "depot"])]))
    found = [group for group in _groups(model) if group["signal"] == "contained-parts"]
    assert [(group["members"], group["parts"]) for group in found] == [
        (["depot_supplies_depot", "van_serves"], ["depot_supplies_depot"])]  # two vans are not in one van


def test_f1_unary_and_equal_signatures_are_not_parts(tmp_path: Path) -> None:
    model = _write(tmp_path, _model(["van", "depot"], [
        ("van_is_idle", "is idle", ["van"]), ("van_at_depot", "is at", ["van", "depot"]),
        ("van_left_depot", "left", ["van", "depot"])]))
    assert [group for group in _groups(model) if group["signal"] == "contained-parts"] == []


def test_f1_lending_parts(tmp_path: Path) -> None:
    made = oq_run.lending_run(tmp_path)
    found = sorted(tuple(group["members"]) for group in _groups(made.model) if group["signal"] == "contained-parts")
    assert found == [("book_shelved_at_branch", "member_borrowed_book_at_branch"),
                     ("member_borrowed_book_at_branch", "member_registered_at_branch")]


# --- F2, F3: substitutions are joined, and folded into the shape group that already shows them ---

def test_f2_substitutions_of_one_slot_are_one_group(yard: Path) -> None:
    groups = [group for group in _groups(yard) if group["signal"] == "reading-substitution"]
    (group,) = groups
    assert group["members"] == ["depot", "garage", "yard"] and group["distinct_templates"] == 1
    assert {tuple(sorted((witness["left_fact"], witness["right_fact"]))) for witness in group["witnesses"]} == {
        ("van_parked_at_depot", "van_parked_at_garage"), ("van_parked_at_depot", "van_parked_at_yard"),
        ("van_parked_at_garage", "van_parked_at_yard")}


def test_f3_a_substitution_inside_one_shape_group_is_folded_into_it(tmp_path: Path) -> None:
    """Three readings of one shape, two of them differing in an entity type: one group says both things."""
    text = "A van is kept at a depot. A van is kept at a garage. A van is kept in a bay. A van has a plate."
    document = tmp_path / "vans.txt"
    document.write_text(text, encoding="utf-8")
    made = oq_run.Run(tmp_path / "run", [document], seed=oq_run.seed_text("urn:example:vans", document))

    def entity(name: str, quote: str) -> list[dict[str, Any]]:
        return [{"id": name, "name": _name(name), "kind": "entity", "quote": quote, "quote_occurrence": 0,
                 "reference": {"mode": "popular", "value_type": f"{name}_tag"}},
                {"id": f"{name}_tag", "name": _name(name) + "Tag", "kind": "value", "primitive": "String", "quote": quote,
                 "quote_occurrence": 0}]

    def fact(place: str, quote: str) -> dict[str, Any]:
        return {"id": f"van_kept_at_{place}", "reading": "{Van} is kept at {" + _name(place) + "}", "quote": quote,
                "roles": [{"object_type": "van", "role_name": "van"}, {"object_type": place, "role_name": place}]}

    reply = made.write("vans.reply.json", {"document": "vans.txt", "object_types": [
        *entity("van", "A van has a plate"), *entity("depot", "A van is kept at a depot"),
        *entity("garage", "A van is kept at a garage"),
        {"id": "bay", "name": "Bay", "kind": "value", "primitive": "String", "quote": "A van is kept in a bay"}],
        "fact_types": [fact("depot", "A van is kept at a depot"), fact("garage", "A van is kept at a garage"),
                       fact("bay", "A van is kept in a bay")]})
    made.grow(reply, "vans")
    groups = _groups(made.model)
    folded = [group for group in groups if "substitutions" in group]
    assert [(group["signal"], group["substitutions"]) for group in folded] == [("reading-shape", [["depot", "garage"]])]
    assert {"van_kept_at_depot", "van_kept_at_garage"} <= set(folded[0]["members"])
    assert not [group for group in groups if group["signal"] == "reading-substitution"]
    # Review finding 23: what the group names is part of what a reviewer keeps. A keep given for the
    # shape alone, before the entity types were named, no longer stands.
    assert folded[0]["evidence_sha256"] != candidates._digest(folded[0]["evidence"])
    early = _keeps(tmp_path, [{"group_id": folded[0]["group_id"], "reason": "one shape, three places",
                               "evidence_sha256": candidates._digest(folded[0]["evidence"])}])
    document = json.loads(_finder(made.model, "--keeps", early).stdout)
    (back,) = [group for group in document["groups"] if group["group_id"] == folded[0]["group_id"]]
    assert back["keep_stale"] is True and back["substitutions"] == [["depot", "garage"]] and document["kept"] == []
    now = _keeps(tmp_path, [{"group_id": folded[0]["group_id"], "reason": "reviewed with the two places",
                             "evidence_sha256": folded[0]["evidence_sha256"]}], "now.json")
    assert [row["group_id"] for row in json.loads(_finder(made.model, "--keeps", now).stdout)["kept"]] == [folded[0]["group_id"]]


# --- F4: an entity type and its own key are no pair ---

def test_f4_an_entity_and_its_reference_type_are_not_grouped_by_name(yard: Path) -> None:
    named = [group["members"] for group in _groups(yard) if group["signal"] == "near-name"]
    assert named == [["parcel", "parcels"]]
    assert not [members for members in named if any(member.endswith("_id") for member in members)]


# --- F5: nominations of fact types ---

def _nominate(folder: Path, model: Path, groups: list[dict[str, Any]], name: str = "nominations.json", **more: Any) -> Path:
    path = folder / name
    path.write_text(json.dumps({"version": 1, "model_sha256": case.sha256_file(model), "groups": groups, **more}))
    return path


def _facts_group(members: list[str], relation: str = "overlap") -> dict[str, Any]:
    return {"members": members, "relation": relation, "rationale": "These hold parts of one event.",
            "evidence": [{"member": member, "declaration": member, "bearing": "supports"} for member in members]}


def test_f5_a_group_of_fact_types_is_reported_for_review(yard: Path) -> None:
    members = ["parcel_loaded_on_van", "van_parked_at_depot", "van_swaps"]
    file = _nominate(yard.parent, yard, [_facts_group(members)])
    (group,) = [group for group in _groups(yard, "--nominations", file) if group["signal"] == "nominated"]
    assert (group["members"], group["kind"], group["relation"], group["score"]) == (sorted(members), "fact", "overlap", 90)
    # Fact types are never merged on a nomination; a reviewed restructuring may replace them.
    assert group["allowed_actions"] == ["leave", "restructure"] and "leave_reason" not in group
    # A citation of another fact type's role player connects through the member's own role.
    cited = _facts_group(["parcel_loaded_on_van", "van_swaps"])
    cited["evidence"][0]["declaration"] = "parcel"
    assert _finder(yard, "--nominations", _nominate(yard.parent, yard, [cited], "cited.json")).returncode == 0


@pytest.mark.parametrize("group", [
    _facts_group(["parcel_loaded_on_van", "van"]),                       # a fact type and an entity type
    _facts_group(["parcel_loaded_on_van", "van_swaps"], "subtype"),      # fact types have no subtype relation
    _facts_group(["parcel_loaded_on_van", "no_such_fact"]),
    _facts_group(["parcel_loaded_on_van", "parcel_loaded_on_van"]),
    {**_facts_group(["parcel_loaded_on_van", "van_swaps"]), "evidence": [
        {"member": "parcel_loaded_on_van", "declaration": "parcel_loaded_on_van", "bearing": "supports"},
        {"member": "van_swaps", "declaration": "garage", "bearing": "supports"}]},  # no connection to the member
])
def test_f5_other_groups_of_fact_types_are_refused(yard: Path, group: dict[str, Any]) -> None:
    result = _finder(yard, "--nominations", _nominate(yard.parent, yard, [group], "refused.json"))
    assert result.returncode == 3 and result.stderr.startswith("ERROR: consolidation refused:"), result.stderr


# --- F6: a missing entity ---

def _missing(start: int = 0, end: int = 12, **changes: Any) -> dict[str, Any]:
    return {"id": "route", "rationale": "The text speaks of routes and the model has none.",
            "roles": ["van_serves_route", "route_starts_at_depot"],
            "evidence": [{"bearing": "supports", "span": {
                "document_sha256": case.sha256_file(LENDING / "rules.md"), "start": start, "end": end}}], **changes}


def test_f6_a_missing_entity_is_reported_with_its_located_passage(yard: Path) -> None:
    file = _nominate(yard.parent, yard, [], "missing.json", missing_entities=[_missing(2, 15)])
    result = _finder(yard, "--nominations", file, "--document", LENDING / "rules.md")
    assert result.returncode == 0, result.stderr
    (entity,) = json.loads(result.stdout)["missing_entities"]
    assert (entity["id"], entity["roles"]) == ("route", ["van_serves_route", "route_starts_at_depot"])
    text = (LENDING / "rules.md").read_text(encoding="utf-8")
    (passage,) = entity["evidence"]
    assert passage["span"]["excerpt_sha256"] == nominations.sha256_hex(text[2:15].encode("utf-8"))
    # Without the file the groups are what they were, and the key is absent.
    assert "missing_entities" not in json.loads(_finder(yard).stdout)


@pytest.mark.parametrize(("proposal", "documents", "code"), [
    (_missing(id="van"), True, 3),                                   # the model has it
    (_missing(id="van_parked_at_depot"), True, 3),                   # a fact type has it
    (_missing(id=" "), True, 3), (_missing(id="route "), True, 3), (_missing(roles=[" "]), True, 3),
    (_missing(rationale="\ud800"), True, 3),
    (_missing(roles=["a", "a"]), True, 3), (_missing(roles=[]), True, 3), (_missing(rationale=" "), True, 3),
    (_missing(0, 10**7), True, 3), (_missing(5, 5), True, 3), (_missing(extra=1), True, 3),
    (_missing(evidence=[]), True, 3), (_missing(), False, 66),       # the cited document is not supplied
])
def test_f6_other_missing_entities_are_refused(yard: Path, proposal: dict[str, Any], documents: bool, code: int) -> None:
    file = _nominate(yard.parent, yard, [], "refused-missing.json", missing_entities=[proposal])
    extra = ["--document", LENDING / "rules.md"] if documents else []
    result = _finder(yard, "--nominations", file, *extra)
    assert result.returncode == code, result.stderr
    twice = _nominate(yard.parent, yard, [], "twice.json", missing_entities=[_missing(), _missing()])
    assert _finder(yard, "--nominations", twice, "--document", LENDING / "rules.md").returncode == 3


# --- F7: keeps ---

def _keeps(folder: Path, entries: list[dict[str, Any]], name: str = "keeps.json") -> Path:
    path = folder / name
    path.write_text(json.dumps({"format": "gnd-finder-keeps-v1", "keeps": entries}))
    return path


def test_f7_a_kept_group_leaves_the_list_until_its_evidence_changes(tmp_path: Path) -> None:
    model = _write(tmp_path, _model(*YARD))
    before = _groups(model)
    target = _by_members(before)[("parcel", "parcels")]
    keep = {"group_id": target["group_id"], "evidence_sha256": target["evidence_sha256"],
            "reason": "a parcel and a parcel lot are different things"}
    result = _finder(model, "--keeps", _keeps(tmp_path, [keep]))
    document = json.loads(result.stdout)
    assert result.returncode == 0 and len(document["groups"]) == len(before) - 1
    assert document["kept"] == [{"group_id": keep["group_id"], "signal": "near-name", "kind": "object",
                                 "members": ["parcel", "parcels"], "reason": keep["reason"]}]
    assert json.loads(_finder(model, "--keeps", _keeps(tmp_path, [], "none.json")).stdout)["kept"] == []
    assert "kept" not in json.loads(_finder(model).stdout)
    # The reviewer saw other evidence: the group is back, and marked.
    stale = _keeps(tmp_path, [{**keep, "evidence_sha256": "0" * 64}], "stale.json")
    document = json.loads(_finder(model, "--keeps", stale).stdout)
    (back,) = [group for group in document["groups"] if group["group_id"] == keep["group_id"]]
    assert back["keep_stale"] is True and document["kept"] == []
    # A keep of a group the finder no longer reports is no error and keeps nothing.
    gone = _keeps(tmp_path, [{**keep, "group_id": "1" * 64}], "gone.json")
    assert len(json.loads(_finder(model, "--keeps", gone).stdout)["groups"]) == len(before)


@pytest.mark.parametrize("document", [
    [], {"format": "gnd-finder-keeps-v2", "keeps": []}, {"format": "gnd-finder-keeps-v1"},
    {"format": "gnd-finder-keeps-v1", "keeps": [], "extra": 1}, {"format": "gnd-finder-keeps-v1", "keeps": {}},
    {"format": "gnd-finder-keeps-v1", "keeps": [{"group_id": "a" * 64, "evidence_sha256": "b" * 64}]},
    {"format": "gnd-finder-keeps-v1", "keeps": [{"group_id": "A" * 64, "evidence_sha256": "b" * 64, "reason": "r"}]},
    {"format": "gnd-finder-keeps-v1", "keeps": [{"group_id": "a" * 64, "evidence_sha256": "b" * 64, "reason": " "}]},
    {"format": "gnd-finder-keeps-v1", "keeps": [{"group_id": "a" * 64, "evidence_sha256": "b" * 64, "reason": "r"}] * 2},
])
def test_h1_hostile_keeps_exit_3(yard: Path, document: Any) -> None:
    path = yard.parent / "hostile-keeps.json"
    path.write_text(json.dumps(document))
    result = _finder(yard, "--keeps", path)
    assert result.returncode == 3 and result.stderr.startswith("ERROR: consolidation refused:"), result.stderr
    assert _finder(yard, "--keeps", yard.parent / "no-keeps.json").returncode == 66


@pytest.mark.parametrize("raw", [b"", b"{", b"\xff", b"{\"version\": 1, \"version\": 1}", b"[" * 5000])
def test_h1_bytes_that_are_no_nomination_file_exit_3(yard: Path, raw: bytes) -> None:
    path = yard.parent / "raw-nominations.json"
    path.write_bytes(raw)
    assert _finder(yard, "--nominations", path).returncode == 3
    path.write_bytes(raw)
    assert _finder(yard, "--keeps", path).returncode == 3


# --- H2: time bounds ---

def test_h2_the_contained_parts_signal_is_bounded(tmp_path: Path) -> None:
    """Many wide fact types over few entity types: the signal charges its work and stops at the limit."""
    entities = [f"kind_{number}" for number in range(12)]
    facts = [(f"pair_{left}_{right}", "meets", [entities[left], entities[right]])
             for left in range(12) for right in range(left + 1, 12)]
    facts += [(f"wide_{number}", "joins", entities[number % 3:number % 3 + 9]) for number in range(40)]
    model = load_model_file(_write(tmp_path, _model(entities, facts), "wide.orm.json"))
    started = time.perf_counter()
    complete = candidates.discover_candidates(model)
    assert complete["complete"] and time.perf_counter() - started < 60
    parts = [group for group in complete["groups"] if group["signal"] == "contained-parts"]
    # Every pair of kinds that some wide fact type holds is a part; a pair no wide one holds is not.
    held = {(left, right) for number in range(3) for left in range(number, number + 9)
            for right in range(left + 1, number + 9)}
    assert sorted(tuple(group["parts"]) for group in parts) == sorted((f"pair_{left}_{right}",) for left, right in held)
    started = time.perf_counter()
    limited = candidates.discover_candidates(model, max_items=2000)
    assert not limited["complete"] and limited["reason"] == "items-limit" and time.perf_counter() - started < 20


class _Spent(Exception):
    pass


def _meter(limit: int | None = None):
    spent = [0]

    def charge(_kind: str, amount: int = 1) -> None:
        spent[0] += amount
        if limit is not None and spent[0] > limit:
            raise _Spent

    return spent, charge


@pytest.mark.parametrize(("shorter", "branch"), [(1100, "its own sub-multisets"), (5, "every shorter signature")])
def test_h2_each_contained_parts_search_stops_on_its_own_work(shorter: int, branch: str) -> None:
    """Review finding 29: the signal alone, each of its two searches forced, each stopped by what it charged."""
    players = [f"kind_{number:02d}" for number in range(50)]
    pairs = [(left, right) for index, left in enumerate(players) for right in players[index + 1:]][:shorter]
    signatures = {f"pair_{number}": pair for number, pair in enumerate(pairs)}
    signatures["wide"] = tuple(players[:10])
    indexing = len(signatures)
    spent, charge = _meter()
    found = list(candidates._contained_parts(signatures, charge))
    held = [pair for pair in pairs if set(pair) <= set(players[:10])]
    assert sorted(part for part, _parts, _wholes in found) == sorted(held), branch
    # The search itself is charged: more than the one step each signature costs to index.
    searched = spent[0] - indexing
    assert searched >= (2 ** 10 - 12 if shorter > 1024 else 2 * shorter), (branch, searched)
    limit = indexing + min(20, searched // 2)
    spent, charge = _meter(limit)
    with pytest.raises(_Spent):
        list(candidates._contained_parts(signatures, charge))
    assert limit < spent[0] <= limit + 10, branch   # it stopped at the step that crossed the limit


def test_h2_sub_multisets_are_distinct_and_charged_before_they_are_made() -> None:
    spent, charge = _meter()
    made = list(candidates._sub_multisets([("a", 2), ("b", 1), ("c", 1)], 2, charge))
    assert sorted(made) == [("a", "a"), ("a", "b"), ("a", "c"), ("b", "c")] and spent[0] >= len(made)
    spent, charge = _meter(3)
    with pytest.raises(_Spent):
        list(candidates._sub_multisets([(f"p{number}", 1) for number in range(30)], 15, charge))
    assert spent[0] == 4


def test_f2_a_witness_is_chosen_by_rule_not_by_the_order_of_fact_ids() -> None:
    """Review finding 22: one player read by a pinned and an owned fact type keeps the owned one as its witness."""
    objects = {name: {"kind": "entity"} for name in ("van", "depot", "garage")}

    def fact(identifier: str, place: str) -> tuple[str, dict[str, Any]]:
        return identifier, {"reading": "{Van} is parked at {" + place.title() + "}",
                            "roles": [{"object_type": "van", "role_name": "van"}, {"object_type": place, "role_name": place}]}

    for pinned, owned in (("a_pinned", "z_owned"), ("z_pinned", "a_owned")):
        facts = [fact(pinned, "depot"), fact(owned, "depot"), fact("m_pinned", "garage")]
        for order in (facts, facts[::-1]):
            _spent, charge = _meter()
            found = candidates._substitution_pairs(order, objects, charge, set(), frozenset({pinned, "m_pinned"}))
            (witness,) = found["depot", "garage"]
            assert (witness["left_fact"], witness["right_fact"]) == (owned, "m_pinned")


def test_f6_a_missing_entity_may_not_take_a_rules_id(tmp_path: Path) -> None:
    """Review finding 24: one namespace holds the ids of object types, fact types and rules."""
    model = _model(*YARD)
    model["version"] = 5
    model["fact_types"][0]["constraints"] = [{
        "id": "one_depot", "type": "uniqueness", "roles": ["van"], "source": "llm-inferred", "status": "proposed",
        "modality": "deontic", "rationale": "A van has one depot.", "provenance": {"rationale_world_fact": "one depot"}}]
    path = _write(tmp_path, model)
    file = _nominate(tmp_path, path, [], "rule-id.json", missing_entities=[_missing(id="one_depot")])
    result = _finder(path, "--nominations", file, "--document", LENDING / "rules.md")
    assert result.returncode == 3 and "already has" in result.stderr, result.stderr


def test_f7_a_keep_whose_reason_cannot_be_written_is_refused(yard: Path) -> None:
    """Review finding 26."""
    path = yard.parent / "surrogate.json"
    path.write_text('{"format": "gnd-finder-keeps-v1", "keeps": [{"group_id": "' + "0" * 64 + '", "evidence_sha256": "'
                    + "0" * 64 + '", "reason": "\\ud800"}]}')
    result = _finder(yard, "--keeps", path)
    assert result.returncode == 3 and "consolidation refused" in result.stderr, result.stderr


def test_f5_the_generated_schema_takes_what_the_finder_takes(yard: Path) -> None:
    """Review finding 25: a group of fact types and a missing entity are valid against the schema, a mixed group is not."""
    from jsonschema import Draft202012Validator

    inventory = json.loads(_finder(yard, "--inventory").stdout)
    schema = nominations.nomination_schema(inventory)
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    digest = case.sha256_file(yard)

    def file(groups: list[dict[str, Any]], **more: Any) -> dict[str, Any]:
        return {"version": 1, "model_sha256": digest, "groups": groups, **more}

    facts = _facts_group(["parcel_loaded_on_van", "van_parked_at_depot", "van_swaps"])
    assert validator.is_valid(file([facts])) and validator.is_valid(file([], missing_entities=[_missing(2, 15)]))
    assert not validator.is_valid(file([{**facts, "relation": "subtype"}]))
    assert not validator.is_valid(file([_facts_group(["parcel_loaded_on_van", "van"])]))
    assert not validator.is_valid(file([_facts_group(["parcel_loaded_on_van", "no_such_fact"])]))
    assert not validator.is_valid(file([], missing_entities=[{"id": "route"}])) and not validator.is_valid(file([], extra=1))
    entities = {"members": ["depot", "garage"], "relation": "overlap", "rationale": "Both are places a van is parked.",
                "evidence": [{"member": member, "declaration": member, "bearing": "supports"} for member in ("depot", "garage")]}
    assert validator.is_valid(file([entities]))
    assert _finder(yard, "--nominations", _nominate(yard.parent, yard, [facts], "schema-facts.json")).returncode == 0
    assert _finder(yard, "--nominations", _nominate(yard.parent, yard, [entities], "schema-entities.json")).returncode == 0


def test_h2_the_nomination_reader_is_bounded(yard: Path) -> None:
    group = _facts_group(["parcel_loaded_on_van", "van_swaps"])
    group["evidence"] = group["evidence"] * 20000
    path = _nominate(yard.parent, yard, [group], "wide-nominations.json")
    started = time.perf_counter()
    assert _finder(yard, "--nominations", path).returncode in (0, 3, 19)
    big = yard.parent / "big-nominations.json"
    big.write_bytes(b"{\"version\": 1, \"model_sha256\": \"" + b"a" * 64 + b"\", \"groups\": [], \"pad\": \""
                    + b"x" * (8 * 1_048_576) + b"\"}")
    assert _finder(yard, "--nominations", big).returncode == 3 and time.perf_counter() - started < 60


# --- X2: the pages ---

def test_x2_the_pages_name_the_new_inputs_and_signals() -> None:
    page, skill = PAGE.read_text(encoding="utf-8"), SKILL.read_text(encoding="utf-8")
    for name in ("`missing_entities`", "`gnd-finder-keeps-v1`", "`--keeps`", "`keep_stale`", "`kept`", "`leave_reason`"):
        assert name in page, name
    for name in ("`contained-parts`", "`substitutions`", "seven signals"):
        assert name in skill, name
