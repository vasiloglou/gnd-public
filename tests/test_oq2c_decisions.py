"""Unit U3 (phase OQ2c): decisions on the rules an unattended root proposes.

The gates run ``gnd ontology run decide`` on the grown model of the
regression case with the decisions its ledger gives. The other tests use the
unattended ledger models the repository ships for other purposes, so no rule
of the gate is fitted to the case.
"""

from __future__ import annotations

import copy
import hashlib
import json
import shutil
import time
from pathlib import Path
from typing import Any

import pytest
from support import oq_regression as case
from support.cli_runner import completed_text
from support.oq_regression import (
    planning_guard,  # noqa: F401  (autouse: the planning folder is closed)
)

from gnd import decisions

REPO = Path(__file__).resolve().parents[1]
REFERENCES = REPO / "src/gnd/skills/gnd-orm-core/references"
HOME = REFERENCES / "decisions-format.md"
CONFORMING = REPO / "tests/fixtures/unattended/conforming.orm.yaml"
ROUNDS = REPO / "tests/fixtures/unattended-model-growth/ug3/models/rounds.orm.yaml"
LEDGER_DECISIONS = REPO / "tests/fixtures/ontology-from-questions/other-domain/ledger.decisions.yaml"
FACT = "order_placed_by_customer"


def _run(*arguments: Any):
    """The command run in process, with its streams as text."""
    return completed_text(case.gnd(*arguments))


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _decisions(folder: Path, root: Path, entries: list[dict[str, Any]], name: str = "decisions.json", **extra: Any) -> Path:
    path = folder / name
    path.write_text(json.dumps({"format": "gnd-decisions-v1", "root_sha256": _sha(root), "decisions": entries, **extra}),
                    encoding="utf-8")
    return path


def _decide(root: Path, entries: list[dict[str, Any]], name: str = "decisions.json") -> tuple[int, dict[str, Any], str]:
    result = _run("ontology", "run", "decide", root, "--decisions", _decisions(root.parent, root, entries, name))
    assert "Traceback" not in result.stderr, result.stderr
    return result.returncode, json.loads(result.stdout) if result.stdout else {}, result.stderr


def _copy(tmp_path: Path, source: Path, name: str = "model.orm.yaml") -> Path:
    folder = tmp_path.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    root = folder / name
    shutil.copyfile(source, root)
    return root


def _snapshot(folder: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in sorted(folder.iterdir()) if path.is_file()}


def _rules(document: dict[str, Any]) -> list[dict[str, Any]]:
    found = list(document.get("constraints") or [])
    for fact_type in document.get("fact_types") or []:
        found += fact_type.get("constraints") or []
    for attached in document.get("fact_type_constraints") or []:
        found += attached["constraints"]
    return found


def _ledger_input(name: str) -> list[dict[str, Any]]:
    (row,) = [item for item in case.load_yaml(case.EXPECTED / "ledger.yaml")["inputs"] if item["id"] == name]
    return row["content"]


@pytest.fixture
def first(tmp_path: Path) -> tuple[Path, dict[str, Any]]:
    """The grown model after the first checkpoint of the ledger."""
    root = _copy(tmp_path / "run", case.GROWN)
    code, report, _stderr = _decide(root, _ledger_input("first-checkpoint-decisions"))
    assert code == 0
    return root, report


# --- D1: the reader ---

def _valid() -> dict[str, Any]:
    return {"format": "gnd-decisions-v1", "root_sha256": "a" * 64, "decisions": [
        {"proposal": "rule-0123456789abcdef", "decision": "confirm", "modality": "deontic"},
        {"rule": {"host": "model", "type": "value"}, "decision": "keep", "reason": "not yet"},
        {"rule": {"type": "uniqueness"}, "decision": "reject"}]}


def test_d1_a_decision_names_its_rule_by_proposal_or_by_locator() -> None:
    parsed = decisions.parse_decisions(_valid())
    assert parsed["root_sha256"] == "a" * 64
    assert parsed["decisions"] == _valid()["decisions"]   # every decision as it was written, nothing added or dropped


def _broken() -> list[tuple[str, Any]]:
    def changed(edit) -> dict[str, Any]:
        document = _valid()
        edit(document)
        return document

    first = lambda document: document["decisions"][0]
    return [
        ("not a mapping", []),
        ("format", changed(lambda d: d.update(format="gnd-decisions-v2"))),
        ("unknown top key", changed(lambda d: d.update(note="x"))),
        ("digest in capitals", changed(lambda d: d.update(root_sha256="A" * 64))),
        ("short digest", changed(lambda d: d.update(root_sha256="a" * 63))),
        ("no decisions", changed(lambda d: d.update(decisions=[]))),
        ("decisions not a list", changed(lambda d: d.update(decisions={"0": d["decisions"][0]}))),
        ("too many", changed(lambda d: d.update(decisions=d["decisions"][:1] * (decisions.MAX_DECISIONS + 1)))),
        ("both names", changed(lambda d: first(d).update(rule={"type": "value"}))),
        ("no name", changed(lambda d: first(d).pop("proposal"))),
        ("unknown decision", changed(lambda d: first(d).update(decision="accept"))),
        ("confirm without modality", changed(lambda d: first(d).pop("modality"))),
        ("confirm with a reason", changed(lambda d: first(d).update(reason="because"))),
        ("unknown modality", changed(lambda d: first(d).update(modality="strict"))),
        ("keep without reason", changed(lambda d: d["decisions"][1].pop("reason"))),
        ("keep with modality", changed(lambda d: d["decisions"][1].update(modality="deontic"))),
        ("empty reason", changed(lambda d: d["decisions"][1].update(reason="  "))),
        ("long reason", changed(lambda d: d["decisions"][1].update(reason="x" * (decisions.MAX_TEXT + 1)))),
        ("empty locator", changed(lambda d: d["decisions"][2].update(rule={}))),
        ("locator by status", changed(lambda d: d["decisions"][2].update(rule={"status": "proposed"}))),
        ("locator not a mapping", changed(lambda d: d["decisions"][2].update(rule="uniqueness"))),
        ("unknown decision key", changed(lambda d: d["decisions"][2].update(why="x"))),
        ("proposal not text", changed(lambda d: first(d).update(proposal=7))),
    ]


@pytest.mark.parametrize("name,document", _broken(), ids=[name for name, _ in _broken()])
def test_d1_a_malformed_decisions_document_is_refused(name: str, document: Any) -> None:
    with pytest.raises(decisions.DecisionsError):
        decisions.parse_decisions(document)


def test_d1_a_locator_must_match_exactly_one_proposed_rule(tmp_path: Path) -> None:
    root = _copy(tmp_path, CONFORMING)
    before = _snapshot(root.parent)
    for entries, wanted in (
        ([{"rule": {"type": "mandatory"}, "decision": "reject"}], "matches 2 proposals"),
        ([{"rule": {"type": "frequency"}, "decision": "reject"}], "matches 0 proposals"),
        ([{"rule": {"host": "customer_listed", "type": "uniqueness"}, "decision": "reject"}], "matches 0 proposals"),
        ([{"proposal": "rule-0000000000000000", "decision": "reject"}], "names no proposed rule"),
        ([{"rule": {"type": "uniqueness"}, "decision": "reject"},
          {"rule": {"type": "uniqueness", "roles": ["order"]}, "decision": "confirm", "modality": "alethic"}], "an earlier decision"),
    ):
        code, _report, stderr = _decide(root, entries, "refused.json")
        assert code == 3 and wanted in stderr, (entries, stderr)
        (root.parent / "refused.json").unlink()
    assert _snapshot(root.parent) == before


def test_d1_proposal_ids_follow_the_claim_and_not_the_claimant(tmp_path: Path) -> None:
    root = _copy(tmp_path, CONFORMING)
    ids = {entry["proposal"]: entry for entry in decisions.proposal_ids(root)}
    assert len(ids) == 3 and all(name.startswith("rule-") and len(name) == 21 for name in ids)
    document = case.load_yaml(root)
    (fact,) = [item for item in document["fact_types"] if item["id"] == FACT]
    fact["constraints"][0].update(rationale="Reworded.")                       # why it is claimed changes
    fact["constraints"][1]["role"] = "customer"                                # the claim changes
    fact["constraints"][2]["id"] = "customer_places"                           # the rule has its own id
    changed = _copy(tmp_path / "changed", CONFORMING)
    changed.write_text(json.dumps(document, default=str), encoding="utf-8")
    after = [entry["proposal"] for entry in decisions.proposal_ids(changed)]
    before = [entry["proposal"] for entry in decisions.proposal_ids(root)]
    # Rule 2 now claims what rule 3 claimed on the same host, and has its id; rule 3 goes by its own.
    assert after == [before[0], before[2], "customer_places"]


# --- D2: the first checkpoint on the case (gate items 2 and the pending counts) ---

def test_d2_gate_the_first_checkpoint(tmp_path: Path) -> None:
    root = _copy(tmp_path / "run", case.GROWN)
    grown = case.load_yaml(case.GROWN)
    pending = decisions.pending_rules(root)
    assert len(pending) == 4 and all(entry["proposal"].startswith("rule-") for entry in pending)
    code, report, _stderr = _decide(root, _ledger_input("first-checkpoint-decisions"))
    assert (code, report["checkpoint"], report["pending_before"], report["pending_after"]) == (0, 1, 4, 0)
    assert decisions.pending_rules(root) == []
    reviewed_path, log_path = decisions.reviewed_paths(root)
    assert (reviewed_path.name, log_path.name) == ("model.confirmed.orm.json", "model.decisions.json")
    reviewed, document, log = (json.loads(path.read_text()) for path in (reviewed_path, root, log_path))

    # The reviewed file holds exactly the two confirmed rules, with modality, source and proposal id.
    by_id = {entry["proposal"]: entry for entry in pending}
    confirmed = _rules(reviewed)
    assert [(rule["type"], rule["source"], rule["status"], rule["modality"]) for rule in confirmed] == [
        ("value", "user-supplied", "confirmed", "alethic"), ("mandatory", "user-supplied", "confirmed", "deontic")]
    for rule in confirmed:
        proposed = by_id[rule["provenance"]["proposal"]]
        assert proposed["rule"] == {key: value for key, value in rule.items()
                                    if key not in ("source", "status", "modality", "rationale", "provenance")}
        assert rule["provenance"]["added_at_step"] == "checkpoint-1" and rule["provenance"]["spans"]
    assert report["reviewed"] == {"path": reviewed_path.name, "sha256": _sha(reviewed_path), "confirmed_rules": 2}
    assert reviewed["source"]["mode"] != "unattended" and reviewed["version"] == 4

    # The kept rule stays proposed in the root with its reason logged; the rejected rule leaves the root.
    left = _rules(document)
    assert [(rule["type"], rule["status"]) for rule in left] == [("mandatory", "proposed")]
    (kept,) = [entry for entry in log["checkpoints"][0]["decisions"] if entry["decision"] == "keep"]
    assert (kept["host"], kept["reason"]) == ("observation_for_period", "an interim table may state its period only in its heading")
    (rejected,) = [entry for entry in log["checkpoints"][0]["decisions"] if entry["decision"] == "reject"]
    assert rejected["rule"]["type"] == "uniqueness" and rejected["host"] == "firm_acquired_stake_in_business_on"
    (host,) = [item for item in document["fact_types"] if item["id"] == rejected["host"]]
    assert not host.get("constraints") and "fact_type_constraints" not in document
    assert len(_rules(grown)) == 4 and len(left) + len(confirmed) == 3

    # The root includes the file by pin and validates; nothing of the model is lost or doubled.
    assert document["includes"] == [{"id": "confirmed", "path": reviewed_path.name, "sha256": _sha(reviewed_path)}]
    assert document["source"]["mode"] == "unattended"
    validated = _run("validate", root)
    assert validated.returncode == 0 and "2 confirmed" in validated.stdout, validated.stdout
    for key in ("object_types", "fact_types"):
        ids = [item["id"] for item in document[key]] + [item["id"] for item in reviewed[key]]
        assert sorted(ids) == sorted(item["id"] for item in grown[key])
    assert report["moved"] == {"fact_types": ["observation_has_measure"],
                               "object_types": ["measure", "observation", "observation_id"]}
    assert log["checkpoints"][0]["root_after"] == _sha(root) == report["root"]["sha256_after"]
    assert report["root"]["sha256_before"] == _sha(case.GROWN)


# --- D4: the pin holds ---

def test_d4_gate_a_changed_or_missing_reviewed_file_is_refused(first: tuple[Path, dict[str, Any]]) -> None:
    root, _report = first
    reviewed_path, _log = decisions.reviewed_paths(root)
    held = reviewed_path.read_bytes()
    assert _run("validate", root).returncode == 0
    reviewed_path.write_bytes(held.replace(b'"deontic"', b'"alethic"', 1))
    assert _run("validate", root).returncode == 3
    reviewed_path.unlink()
    assert _run("validate", root).returncode == 3
    # decide does not repair it: the root as it stands must be a valid model first.
    code, _report, _stderr = _decide(root, _ledger_input("second-checkpoint-decisions"), "second.json")
    assert code in (3, 66) and not reviewed_path.exists()
    reviewed_path.write_bytes(held)
    assert _run("validate", root).returncode == 0


# --- D5: the second checkpoint ---

def test_d5_gate_the_second_checkpoint_adds_and_changes_nothing_else(first: tuple[Path, dict[str, Any]]) -> None:
    root, earlier = first
    reviewed_path, log_path = decisions.reviewed_paths(root)
    before = json.loads(reviewed_path.read_text())
    assert [entry["proposal"] for entry in decisions.proposal_ids(root)] and decisions.pending_rules(root) == []
    code, report, _stderr = _decide(root, _ledger_input("second-checkpoint-decisions"), "second.json")
    assert (code, report["checkpoint"], report["reviewed"]["confirmed_rules"]) == (0, 2, 3)
    after = json.loads(reviewed_path.read_text())
    assert _rules(after)[:2] == _rules(before) and len(_rules(after)) == 3
    assert json.dumps(_rules(after)[:2]) == json.dumps(_rules(before))   # the first two rules, byte for byte
    assert after["object_types"][:len(before["object_types"])] == before["object_types"]
    assert after["fact_types"][:len(before["fact_types"])] == before["fact_types"]
    assert _rules(after)[2]["provenance"]["added_at_step"] == "checkpoint-2"
    assert (_rules(after)[2]["modality"], _rules(after)[2]["status"], _rules(after)[2]["source"]) == (
        "deontic", "confirmed", "user-supplied")
    held = reviewed_path.read_bytes()   # the earlier rules and elements, in the file's own bytes
    for item in [*_rules(before), *before["object_types"], *before["fact_types"][:0]]:
        assert json.dumps(item, ensure_ascii=False, separators=(",", ":")).encode() in held
    document = json.loads(root.read_text())
    assert document["includes"] == [{"id": "confirmed", "path": reviewed_path.name, "sha256": _sha(reviewed_path)}]
    assert _sha(reviewed_path) != earlier["reviewed"]["sha256"] and _rules(document) == []
    assert _run("validate", root).returncode == 0
    log = json.loads(log_path.read_text())
    assert [entry["checkpoint"] for entry in log["checkpoints"]] == [1, 2]
    assert log["checkpoints"][1]["root_before"] == log["checkpoints"][0]["root_after"]
    assert log["checkpoints"][0]["reviewed_sha256"] == earlier["reviewed"]["sha256"]
    assert (log["checkpoints"][1]["reviewed_sha256"], log["checkpoints"][1]["root_after"]) == (_sha(reviewed_path), _sha(root))
    assert [(entry["decision"], entry["modality"]) for entry in log["checkpoints"][1]["decisions"]] == [("confirm", "deontic")]


def test_d5_gate_a_growth_proposal_that_repins_is_refused(first: tuple[Path, dict[str, Any]]) -> None:
    from test_vg4_seeded_growth_rounds import _op, _proposal, _service

    from gnd.evolve import EvolutionIncludeError, IncludeLocator

    root, _report = first
    before = _snapshot(root.parent)
    pin = dict(json.loads(root.read_text())["includes"][0])
    repin = _op("repin-include", IncludeLocator(include_id=decisions.INCLUDE_ID), before=pin,
                after=dict(pin, sha256="f" * 64), oid="repin")
    for policy in (None, "additive"):
        with pytest.raises(EvolutionIncludeError, match="evolve:unattended-repin: "):
            _service(root).preview(_proposal(root, (repin,), replay=False), policy=policy)
    assert _snapshot(root.parent) == before


# --- D6, D7: the two populations (gate items 5 and 6, datum T03) ---

def _population(root: Path, name: str) -> Path:
    document = case.load_json(case.POPULATIONS / name)
    document["population"]["model"] = root.name
    path = root.parent / name
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


def test_d6_gate_t03_the_confirmed_list_blocks(first: tuple[Path, dict[str, Any]], tmp_path: Path) -> None:
    root, _report = first
    population = _population(root, "gross-bookings.pop.json")
    verified = _run("verify", root, population, "--no-extraction")
    assert verified.returncode == 1, verified.stdout[-600:]
    checked = json.loads(_run("check", root, population, "--format", "json", "--allow-vacuous").stdout)
    (failed,) = [verdict for verdict in checked["verdicts"] if verdict["verdict"] == "fail"]
    assert (failed["constraint_type"], failed["status"], failed["source"], failed["modality"]) == (
        "value", "confirmed", "user-supplied", "alethic")
    # The extraction bundle now gives the list as strict codes, no longer as a labelled proposal.
    (listed,) = case.load_yaml(case.GROWN)["constraints"]
    strict = f'String codes for "measure": {json.dumps(sorted(listed["allowed"]))}'
    texts = {}
    for name, model in (("before", case.GROWN), ("after", root)):
        out = tmp_path / name
        assert _run("extract", model, "--value-lists", "--out", out).returncode == 0
        texts[name] = next(path for path in out.iterdir() if path.name.endswith(".verbalization.txt")).read_text().split("\n")
    assert strict in texts["after"] and strict not in texts["before"] and len(listed["allowed"]) == 3
    assert [line for line in texts["before"] if line.startswith('String vocabulary for "measure"') and "status proposed" in line]
    assert not [line for line in texts["after"] if line.startswith("String vocabulary for")]


def test_d7_gate_the_deontic_rule_still_only_warns(first: tuple[Path, dict[str, Any]]) -> None:
    root, _report = first
    checked = _run("check", root, _population(root, "no-measure.pop.json"), "--format", "json", "--allow-vacuous")
    report = json.loads(checked.stdout)
    assert (checked.returncode, report["counts"]["fail"], report["counts"]["warning"]) == (0, 0, 1)
    (warned,) = [verdict for verdict in report["verdicts"] if verdict["verdict"] == "warning"]
    assert (warned["constraint_type"], warned["status"], warned["source"], warned["modality"]) == (
        "mandatory", "confirmed", "user-supplied", "deontic")
    assert "observation_has_measure" in warned["constraint_ref"]


# --- D3: what a confirmed rule takes with it, on a model built from the shipped ledger model ---

def _extended() -> dict[str, Any]:
    """The shipped ledger model with a subtype, a second fact type, a derived fact type and two cross rules."""
    document = case.load_yaml(CONFORMING)
    cited = {"spans": copy.deepcopy(document["object_types"][0]["provenance"]["spans"])}
    document["version"] = 4
    document["object_types"].append({"id": "patron", "name": "Patron", "kind": "entity", "subtype_of": ["customer"],
                                     "inherits_reference": True, "provenance": copy.deepcopy(cited)})
    proposed = {"source": "llm-inferred", "status": "proposed", "modality": "deontic",
                "rationale": "Read from the ledger text.",
                "provenance": {"rationale_world_fact": "Stated in the ledger text.", **copy.deepcopy(cited)}}
    document["fact_types"] += [
        {"id": "order_gifted_to_patron", "reading": "{Order} is gifted to {Patron}",
         "roles": [{"object_type": "order", "role_name": "order"}, {"object_type": "patron", "role_name": "patron"}],
         "provenance": copy.deepcopy(cited),
         "constraints": [{"type": "uniqueness", "roles": ["order"], **copy.deepcopy(proposed)},
                         {"type": "mandatory", "role": "patron", **copy.deepcopy(proposed)}]},
        {"id": "customer_ordered", "reading": "{Customer} ordered", "derivation": "derived",
         "roles": [{"object_type": "customer", "role_name": "customer"}], "provenance": copy.deepcopy(cited),
         "derivation_rule": {"body": [{"fact_type": FACT, "bind": {"order": "$o", "customer": "$c"}}],
                             "head": {"customer": "$c"}}},
    ]
    document["constraints"] = [
        {"type": "subset", "subset_role_seq": [{"fact_type": "customer_listed", "role": "customer"}],
         "superset_role_seq": [{"fact_type": "customer_ordered", "role": "customer"}], **copy.deepcopy(proposed)},
    ]
    return document


def _extended_root(tmp_path: Path) -> Path:
    folder = tmp_path.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    root = folder / "ledger.orm.json"
    root.write_text(json.dumps(_extended(), default=str), encoding="utf-8")
    assert _run("validate", root).returncode == 0, _run("validate", root).stdout
    return root


def _ids(document: dict[str, Any], key: str) -> list[str]:
    return sorted(item["id"] for item in document.get(key) or [])


def test_d3_a_subtype_takes_its_supertype_and_their_value_types(tmp_path: Path) -> None:
    root = _extended_root(tmp_path)
    code, report, stderr = _decide(root, [{"rule": {"host": "order_gifted_to_patron", "type": "uniqueness"},
                                           "decision": "confirm", "modality": "alethic"}])
    assert code == 0, stderr
    assert report["moved"] == {"fact_types": ["order_gifted_to_patron"],
                               "object_types": ["customer", "customer_no", "order", "order_no", "patron"]}
    document, reviewed = json.loads(root.read_text()), json.loads(decisions.reviewed_paths(root)[0].read_text())
    # The sibling rule nobody decided stays the root's own, attached to the moved fact type.
    assert document["fact_type_constraints"] == [{"fact_type": "order_gifted_to_patron", "constraints": [
        rule for rule in _extended()["fact_types"][-2]["constraints"] if rule["type"] == "mandatory"]}]
    assert [rule["type"] for rule in _rules(reviewed)] == ["uniqueness"] and report["pending_after"] == 6 - 1
    assert _ids(document, "fact_types") == sorted([FACT, "customer_listed", "customer_ordered"]) and document["object_types"] == []
    assert _run("validate", root).returncode == 0
    # The attached rule can be confirmed at a later checkpoint: its fact type is in the reviewed file already.
    code, report, stderr = _decide(root, [{"rule": {"host": "order_gifted_to_patron", "type": "mandatory"},
                                           "decision": "confirm", "modality": "deontic"}], "second.json")
    assert code == 0 and report["moved"] == {"fact_types": [], "object_types": []}, stderr
    assert "fact_type_constraints" not in json.loads(root.read_text()) and _run("validate", root).returncode == 0


def test_d3_a_cross_rule_takes_every_fact_type_it_cites_and_what_a_derivation_reads(tmp_path: Path) -> None:
    root = _extended_root(tmp_path)
    code, report, stderr = _decide(root, [{"rule": {"host": "model", "type": "subset"}, "decision": "confirm",
                                           "modality": "deontic"}])
    assert code == 0, stderr
    assert report["moved"] == {"fact_types": sorted([FACT, "customer_listed", "customer_ordered"]),
                               "object_types": ["customer", "customer_no", "order", "order_no"]}
    document, reviewed = json.loads(root.read_text()), json.loads(decisions.reviewed_paths(root)[0].read_text())
    assert _ids(document, "fact_types") == ["order_gifted_to_patron"] and _ids(document, "object_types") == ["patron"]
    assert [rule["type"] for rule in reviewed["constraints"]] == ["subset"] and "constraints" not in document
    # Sample rows go with their fact type; the three proposed rules of the moved fact type stay the root's.
    (moved,) = [item for item in reviewed["fact_types"] if item["id"] == FACT]
    assert moved["sample_population"] == case.load_yaml(CONFORMING)["fact_types"][0]["sample_population"]
    assert "constraints" not in moved
    assert [(entry["fact_type"], len(entry["constraints"])) for entry in document["fact_type_constraints"]] == [(FACT, 3)]
    assert _run("validate", root).returncode == 0 and report["pending_after"] == 5


def test_d3_a_result_that_would_not_validate_changes_nothing(tmp_path: Path) -> None:
    """The role players sit in an include this tool does not write: the reviewed file could not stand alone."""
    folder = tmp_path.resolve()
    document = case.load_yaml(CONFORMING)
    base = {"version": 4, "model_id": "ledger-base", "source": {"kind": "text-conversation", "mode": "one-shot"},
            "object_types": [{key: value for key, value in item.items() if key != "provenance"}
                             for item in document["object_types"]], "fact_types": []}
    data = json.dumps(base).encode()
    (folder / "base.orm.json").write_bytes(data)
    document.update(version=5, object_types=[],
                    includes=[{"id": "base", "path": "base.orm.json", "sha256": hashlib.sha256(data).hexdigest()}])
    root = folder / "ledger.orm.json"
    root.write_text(json.dumps(document, default=str), encoding="utf-8")
    assert _run("validate", root).returncode == 0, _run("validate", root).stdout
    before = _snapshot(folder)
    code, _report, stderr = _decide(root, [{"rule": {"type": "uniqueness"}, "decision": "confirm", "modality": "alethic"}],
                                    "bad.json")
    assert code == 3 and "would give, is not a valid model" in stderr, stderr
    (folder / "bad.json").unlink()
    assert _snapshot(folder) == before and not list(folder.glob(".decide-staging-*"))


def test_d3_keeps_and_rejections_alone_need_a_reviewed_file_first(tmp_path: Path) -> None:
    root = _extended_root(tmp_path)
    before = _snapshot(root.parent)
    code, _report, stderr = _decide(root, [{"rule": {"host": "model", "type": "subset"}, "decision": "reject"}], "only.json")
    assert code == 3 and "confirms at least one rule" in stderr
    (root.parent / "only.json").unlink()
    assert _snapshot(root.parent) == before


# --- D8: hostile input; nothing is written on a refusal ---

@pytest.mark.parametrize("text", [
    "format: gnd-decisions-v1\nroot_sha256: !!binary x\ndecisions: !!omap x\n",
    "decisions: !!set x\n",
    "a: &a [1, 2]\nb: [*a, *a, *a, *a, *a, *a, *a, *a, *a]\n",
    "!!python/object/apply:os.system ['true']\n",
    ('{"format": "gnd-decisions-v1", "root_sha256": "ROOT", "decisions": [{"rule": {"type": "uniqueness"}, '
    '"decision": "reject", "decision": "reject"}]}'),
    "",
    "\x00\x01",
], ids=["tags", "set", "aliases", "python-object", "duplicate-key", "empty", "binary"])
def test_d8_a_hostile_decisions_file_is_refused(tmp_path: Path, text: str) -> None:
    root = _copy(tmp_path, CONFORMING)
    before = _snapshot(root.parent)
    for name in ("d.yaml", "d.json"):
        path = root.parent / name
        path.write_text(text.replace("ROOT", _sha(root)), encoding="utf-8")   # whole but for the one fault
        result = _run("ontology", "run", "decide", root, "--decisions", path)
        assert result.returncode == 3 and "Traceback" not in result.stderr, (name, result.stderr)
        path.unlink()
    assert _snapshot(root.parent) == before


def test_d8_other_refusals_write_nothing(tmp_path: Path) -> None:
    root = _copy(tmp_path, CONFORMING)
    entries = [{"rule": {"type": "uniqueness"}, "decision": "confirm", "modality": "alethic"}]
    before = _snapshot(root.parent)

    def refused(decisions_path: Path, target: Path = root) -> tuple[int, str]:
        result = _run("ontology", "run", "decide", target, "--decisions", decisions_path)
        assert "Traceback" not in result.stderr, result.stderr
        return result.returncode, result.stderr

    elsewhere = tmp_path.resolve() / "elsewhere"
    elsewhere.mkdir()
    stale = _decisions(elsewhere, root, entries)
    document = json.loads(stale.read_text())
    document["root_sha256"] = "b" * 64
    stale.write_text(json.dumps(document))
    code, stderr = refused(stale)
    assert code == 3 and "other bytes" in stderr
    large = stale.with_name("large.json")
    large.write_bytes(b" " * (decisions.MAX_BYTES + 1))
    assert refused(large)[0] == 3
    assert refused(stale.with_name("absent.json"))[0] == 66
    assert refused(stale, root.with_name("absent.orm.yaml"))[0] == 66
    # A model that is not unattended has nothing awaiting confirmation.
    attended = tmp_path.resolve() / "attended" / "model.orm.json"
    attended.parent.mkdir()
    reviewed_model = case.load_yaml(CONFORMING)
    reviewed_model["source"] = {"kind": "text-conversation", "mode": "one-shot"}
    attended.write_text(json.dumps(reviewed_model, default=str))
    code, stderr = refused(_decisions(attended.parent, attended, entries), attended)
    assert code == 3 and "not an unattended model" in stderr
    assert _snapshot(root.parent) == before and sorted(path.name for path in attended.parent.iterdir()) == [
        "decisions.json", "model.orm.json"]


def test_d8_an_include_this_tool_did_not_write_is_not_overwritten(tmp_path: Path) -> None:
    root = _copy(tmp_path, CONFORMING)
    entries = [{"rule": {"type": "uniqueness"}, "decision": "confirm", "modality": "alethic"}]
    assert _decide(root, entries)[0] == 0
    reviewed_path, log_path = decisions.reviewed_paths(root)
    held = log_path.read_bytes()
    more = [{"rule": {"type": "mandatory", "role": "order"}, "decision": "confirm", "modality": "deontic"}]
    log_path.unlink()   # without its log the include is somebody else's
    before = _snapshot(root.parent)
    code, _report, stderr = _decide(root, more, "more.json")
    assert code == 3 and "not overwritten" in stderr
    (root.parent / "more.json").unlink()
    assert _snapshot(root.parent) == before
    log_path.write_bytes(held.replace(b"gnd-decision-log-v1", b"gnd-decision-log-v0"))
    assert _decide(root, more, "more.json")[0] == 3
    log_path.write_bytes(held)
    assert _decide(root, more, "more.json")[0] == 0 and _run("validate", root).returncode == 0
    assert len(_rules(json.loads(reviewed_path.read_text()))) == 2


def test_d8_the_unattended_rules_of_the_root_still_hold(first: tuple[Path, dict[str, Any]]) -> None:
    """A decided root is still an unattended model: a confirmed rule written into it by hand is refused."""
    root, _report = first
    document = json.loads(root.read_text())
    (kept,) = _rules(document)
    kept.update(status="confirmed", source="user-supplied")
    root.write_text(json.dumps(document), encoding="utf-8")
    assert _run("validate", root).returncode == 3


# --- Review round 1: publication, ownership, identity, closure ---

UNIQUE = {"rule": {"type": "uniqueness"}, "decision": "confirm", "modality": "alethic"}
ORDER = {"rule": {"type": "mandatory", "role": "order"}, "decision": "confirm", "modality": "deontic"}
CUSTOMER = {"rule": {"type": "mandatory", "role": "customer"}, "decision": "confirm", "modality": "deontic"}


def _written(tmp_path: Path, document: dict[str, Any], name: str = "ledger.orm.json") -> Path:
    folder = tmp_path.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    root = folder / name
    root.write_text(json.dumps(document, default=str), encoding="utf-8")
    assert _run("validate", root).returncode == 0, _run("validate", root).stdout
    return root


def _proposed_rule(document: dict[str, Any], **claim: Any) -> dict[str, Any]:
    cited = {"spans": copy.deepcopy(document["object_types"][0]["provenance"]["spans"])}
    return {**claim, "source": "llm-inferred", "status": "proposed", "modality": "deontic", "rationale": "Read from the text.",
            "provenance": {"rationale_world_fact": "Stated in the text.", **cited}}


def test_r1_a_root_with_a_reference_population_is_decided_and_still_loads(tmp_path: Path) -> None:
    document = case.load_yaml(CONFORMING)
    document["version"] = 4
    held = json.dumps({"population": {"model": "ledger.orm.json", "model_id": document["model_id"], "source": "fixture",
                                      "covers": ["customer_listed"]}, "facts": {"customer_listed": [{"customer": 1}]}}).encode()
    folder = tmp_path.resolve()
    (folder / "listed.pop.json").write_bytes(held)
    document["reference_populations"] = [{"id": "listed", "path": "listed.pop.json", "sha256": hashlib.sha256(held).hexdigest(),
                                          "fact_types": ["customer_listed"]}]
    root = _written(tmp_path, document)
    code, report, stderr = _decide(root, [UNIQUE])
    assert code == 0 and report["reviewed"]["confirmed_rules"] == 1, stderr
    assert _run("validate", root).returncode == 0 and _run("catalogue", "check", root).returncode == 0


def test_r2_a_file_that_changes_while_deciding_stops_the_publication_and_all_is_put_back(tmp_path: Path, monkeypatch) -> None:
    root = _copy(tmp_path, CONFORMING)
    assert _decide(root, [UNIQUE], "one.json")[0] == 0
    (root.parent / "one.json").unlink()
    reviewed_path, log_path = decisions.reviewed_paths(root)
    before = _snapshot(root.parent)
    staged = decisions._validate_staged

    def rival(*arguments: Any) -> None:   # another checkpoint lands after this one read its files
        staged(*arguments)
        reviewed_path.write_bytes(reviewed_path.read_bytes() + b" ")

    monkeypatch.setattr(decisions, "_validate_staged", rival)
    code, _report, stderr = _decide(root, [ORDER], "two.json")
    assert code == 74 and "Traceback" not in stderr
    (root.parent / "two.json").unlink()
    after = _snapshot(root.parent)
    assert after[log_path.name] == before[log_path.name] and after[root.name] == before[root.name]
    assert after[reviewed_path.name] == before[reviewed_path.name] + b" "   # the rival's bytes are not overwritten


@pytest.mark.parametrize("failing", [1, 2, 3, 4], ids=["backup", "log", "reviewed", "root"])
def test_r2_a_write_that_fails_leaves_the_three_files_as_they_were(tmp_path: Path, monkeypatch, failing: int) -> None:
    from gnd import safefs

    root = _copy(tmp_path, CONFORMING)
    assert _decide(root, [UNIQUE], "one.json")[0] == 0
    (root.parent / "one.json").unlink()
    before = _snapshot(root.parent)
    real, calls = safefs.atomic_write, []

    def failing_write(*arguments: Any, **options: Any) -> None:
        calls.append(arguments[1])
        if len(calls) == failing:
            raise OSError(28, "No space left on device")
        real(*arguments, **options)

    monkeypatch.setattr(safefs, "atomic_write", failing_write)
    code, _report, _stderr = _decide(root, [ORDER], "two.json")
    monkeypatch.setattr(safefs, "atomic_write", real)
    (root.parent / "two.json").unlink()
    assert code == 74 and len(calls) >= failing and _snapshot(root.parent) == before
    assert _run("validate", root).returncode == 0 and _decide(root, [ORDER], "again.json")[0] == 0


def test_r2_a_checkpoint_that_did_not_finish_is_dropped_or_named(tmp_path: Path) -> None:
    root = _copy(tmp_path, CONFORMING)
    reviewed_path, log_path = decisions.reviewed_paths(root)
    fresh = root.read_bytes()
    assert _decide(root, [UNIQUE], "one.json")[0] == 0
    first_root, first_reviewed = root.read_bytes(), reviewed_path.read_bytes()
    # Stopped after the log and the reviewed file of a first checkpoint: the file is this log's, and is written again.
    root.write_bytes(fresh)
    code, report, stderr = _decide(root, [UNIQUE], "retry.json")
    assert (code, report["checkpoint"]) == (0, 1), stderr
    assert len(json.loads(log_path.read_text())["checkpoints"]) == 1 and _run("validate", root).returncode == 0
    assert _decide(root, [ORDER], "two.json")[0] == 0
    # Stopped after the log and the reviewed file of a later checkpoint: the root pins the bytes that are gone.
    root.write_bytes(first_root)
    code, _report, stderr = _decide(root, [CUSTOMER], "three.json")
    assert code == 3 and "checkpoint 2 did not finish" in stderr and reviewed_path.name in stderr
    # With the reviewed file put back, the unfinished checkpoint is dropped and the next takes its number.
    reviewed_path.write_bytes(first_reviewed)
    code, report, stderr = _decide(root, [CUSTOMER], "three.json")
    assert (code, report["checkpoint"], report["reviewed"]["confirmed_rules"]) == (0, 2, 2), stderr
    log = json.loads(log_path.read_text())
    assert [[entry["rule"].get("role") for entry in item["decisions"]] for item in log["checkpoints"]] == [[None], ["customer"]]
    assert _run("validate", root).returncode == 0


def test_r3_text_that_cannot_be_written_is_refused_before_anything_is_written(tmp_path: Path) -> None:
    root = _copy(tmp_path, CONFORMING)
    before = _snapshot(root.parent)
    path = root.parent / "d.json"
    path.write_text(json.dumps({"format": "gnd-decisions-v1", "root_sha256": _sha(root), "decisions": [
        UNIQUE, {"rule": {"type": "mandatory", "role": "customer"}, "decision": "keep", "reason": "\ud800"}]}))
    result = _run("ontology", "run", "decide", root, "--decisions", path)
    path.unlink()
    assert result.returncode == 3 and "Traceback" not in result.stderr and _snapshot(root.parent) == before
    # A root that holds a value JSON cannot carry: a date written bare in YAML.
    text = CONFORMING.read_text(encoding="utf-8")
    place = "    provenance: { library_entry:"
    assert text.count(place) == 1
    dated = tmp_path.resolve() / "dated" / "model.orm.yaml"
    dated.parent.mkdir()
    dated.write_text(text.replace(place, "    provenance: { reviewed_on: 2026-12-01, library_entry:"), encoding="utf-8")
    assert _run("validate", dated).returncode == 0
    before = _snapshot(dated.parent)
    code, _report, stderr = _decide(dated, [UNIQUE], "d.json")
    (dated.parent / "d.json").unlink()
    assert code == 3 and "JSON in UTF-8 cannot carry" in stderr and _snapshot(dated.parent) == before


def test_r4_a_file_this_tool_did_not_write_is_not_overwritten(tmp_path: Path) -> None:
    root = _copy(tmp_path / "reviewed", CONFORMING)
    reviewed_path, log_path = decisions.reviewed_paths(root)
    reviewed_path.write_text("family budget", encoding="utf-8")
    before = _snapshot(root.parent)
    code, _report, stderr = _decide(root, [UNIQUE], "d.json")
    (root.parent / "d.json").unlink()
    assert code == 3 and "not overwritten" in stderr and _snapshot(root.parent) == before
    # A log of another reviewed file.
    root = _copy(tmp_path / "log", CONFORMING)
    reviewed_path, log_path = decisions.reviewed_paths(root)
    log_path.write_text(json.dumps({"format": "gnd-decision-log-v1", "include": {"id": "foreign", "path": "other.json"},
                                    "checkpoints": []}), encoding="utf-8")
    before = _snapshot(root.parent)
    code, _report, stderr = _decide(root, [UNIQUE], "d.json")
    (root.parent / "d.json").unlink()
    assert code == 3 and "is not the log" in stderr and _snapshot(root.parent) == before
    # A link where a file of this tool goes is not followed.
    for position, name in enumerate(("model.confirmed.orm.json", "model.decisions.json")):
        root = _copy(tmp_path / f"link{position}", CONFORMING)
        target = root.parent / "elsewhere.txt"
        target.write_text("kept", encoding="utf-8")
        (root.parent / name).symlink_to(target)
        code, _report, stderr = _decide(root, [UNIQUE], "d.json")
        assert code == 3 and "symbolic link" in stderr and target.read_text() == "kept"
        assert (root.parent / name).is_symlink() and not list(root.parent.glob(".decide-staging-*"))


def test_r5_only_the_latest_checkpoints_file_is_added_to(tmp_path: Path) -> None:
    root = _copy(tmp_path, CONFORMING)
    reviewed_path, _log_path = decisions.reviewed_paths(root)
    assert _decide(root, [UNIQUE], "one.json")[0] == 0
    early = reviewed_path.read_bytes()
    assert _decide(root, [ORDER], "two.json")[0] == 0
    # The root as it stands, pinning the earlier file again: valid, and one confirmation short.
    document = json.loads(root.read_text())
    document["includes"][0]["sha256"] = hashlib.sha256(early).hexdigest()
    root.write_text(json.dumps(document), encoding="utf-8")
    reviewed_path.write_bytes(early)
    assert _run("validate", root).returncode == 0
    for name in ("one.json", "two.json"):
        (root.parent / name).unlink()
    before = _snapshot(root.parent)
    code, _report, stderr = _decide(root, [CUSTOMER], "three.json")
    (root.parent / "three.json").unlink()
    assert code == 3 and "latest checkpoint" in stderr and _snapshot(root.parent) == before


def test_r6_two_rules_with_one_claim_are_one_proposal_and_are_decided_together(tmp_path: Path) -> None:
    document = case.load_yaml(CONFORMING)
    document["fact_types"][0]["constraints"][1]["role"] = "customer"   # now the claim of the third rule, from another source
    for position, decision in enumerate(({"decision": "confirm", "modality": "deontic"}, {"decision": "reject"},
                                         {"decision": "keep", "reason": "later"})):
        root = _written(tmp_path / str(position), copy.deepcopy(document))
        ids = [entry["proposal"] for entry in decisions.proposal_ids(root)]
        assert len(ids) == 2 and len(decisions.pending_rules(root)) == 2
        code, report, stderr = _decide(root, [UNIQUE, {"rule": {"type": "mandatory"}, **decision}])
        assert (code, report["pending_before"], report["pending_after"]) == (0, 2, 0), stderr
        reviewed = json.loads(decisions.reviewed_paths(root)[0].read_text())
        proposals = [rule["provenance"]["proposal"] for rule in _rules(reviewed)]
        assert len(proposals) == len(set(proposals)) == (2 if position == 0 else 1)
        assert len(_rules(json.loads(root.read_text()))) == (2 if position == 2 else 0)
        assert _run("validate", root).returncode == 0
        if position == 2:   # the kept pair is one proposal still, and one later decision takes both
            assert [entry["proposal"] for entry in decisions.proposal_ids(root)] == [ids[1]]
            code, report, _stderr = _decide(root, [{"proposal": ids[1], "decision": "confirm", "modality": "deontic"}], "later.json")
            assert (code, report["reviewed"]["confirmed_rules"]) == (0, 2) and _rules(json.loads(root.read_text())) == []


def test_r7_a_keep_stands_only_for_the_claim_it_was_given_for(tmp_path: Path) -> None:
    document = case.load_yaml(CONFORMING)
    document["fact_types"][0]["constraints"][1]["id"] = "ord"
    root = _written(tmp_path, document)
    assert _decide(root, [UNIQUE, {"proposal": "ord", "decision": "keep", "reason": "later"}])[0] == 0
    assert [entry["proposal"] for entry in decisions.pending_rules(root)] != ["ord"] and len(decisions.pending_rules(root)) == 1
    changed = json.loads(root.read_text())
    (named,) = [rule for rule in _rules(changed) if rule.get("id") == "ord"]
    named["role"] = "customer"   # the same name, another claim
    root.write_text(json.dumps(changed), encoding="utf-8")
    assert _run("validate", root).returncode == 0
    assert "ord" in [entry["proposal"] for entry in decisions.pending_rules(root)]
    # A log entry that says keep and gives no reason, or no claim, is not a keep this tool wrote.
    log_path = decisions.reviewed_paths(root)[1]
    held = json.loads(log_path.read_text())
    for damage in (lambda entry: entry.pop("reason"), lambda entry: entry.update(rule={}),
                   lambda entry: entry.update(modality="deontic")):
        broken = copy.deepcopy(held)
        damage(broken["checkpoints"][0]["decisions"][1])
        log_path.write_text(json.dumps(broken), encoding="utf-8")
        with pytest.raises(decisions.DecisionsError):
            decisions.pending_rules(root)


def test_r8_what_a_confirmed_rule_names_moves_and_what_its_provenance_names_does_not(tmp_path: Path) -> None:
    # A partition names its supertype and subtypes.
    document = _extended()
    document["object_types"].append({**copy.deepcopy(document["object_types"][-1]), "id": "donor", "name": "Donor"})
    document.setdefault("constraints", []).append(_proposed_rule(document, type="subtype-partition", supertype="customer",
                                                                 subtypes=["patron", "donor"], exclusive=True))
    root = _written(tmp_path / "partition", document)
    code, report, stderr = _decide(root, [{"rule": {"type": "subtype-partition"}, "decision": "confirm", "modality": "alethic"}])
    assert code == 0 and report["moved"] == {"fact_types": [], "object_types": ["customer", "customer_no", "donor", "patron"]}, stderr
    assert _run("validate", root).returncode == 0
    # A fact type takes the fact types it says it depends on.
    document = case.load_yaml(CONFORMING)
    document["fact_types"][0]["depends_on"] = ["customer_listed"]
    root = _written(tmp_path / "depends", document)
    code, report, stderr = _decide(root, [UNIQUE])
    assert code == 0 and report["moved"]["fact_types"] == ["customer_listed", FACT], stderr
    # An inline rule takes the object type it names, though no role of its fact type plays it.
    document = case.load_yaml(CONFORMING)
    document["fact_types"][1]["constraints"] = [_proposed_rule(document, type="value", object_type="order_no", allowed=[1])]
    root = _written(tmp_path / "inline", document)
    code, report, stderr = _decide(root, [{"rule": {"type": "value"}, "decision": "confirm", "modality": "alethic"}])
    assert code == 0 and report["moved"] == {"fact_types": ["customer_listed"],
                                             "object_types": ["customer", "customer_no", "order_no"]}, stderr
    assert _run("validate", root).returncode == 0
    # A name under a rule's provenance is not something the rule constrains.
    document = case.load_yaml(CONFORMING)
    document["fact_types"][1]["constraints"] = [_proposed_rule(document, type="mandatory", role="customer")]
    document["fact_types"][1]["constraints"][0]["provenance"].update(fact_type=FACT, object_type="order")
    root = _written(tmp_path / "provenance", document)
    code, report, stderr = _decide(root, [{"rule": {"host": "customer_listed", "type": "mandatory"}, "decision": "confirm",
                                           "modality": "alethic"}])
    assert code == 0 and report["moved"] == {"fact_types": ["customer_listed"], "object_types": ["customer", "customer_no"]}, stderr


def test_r9_a_root_whose_include_has_includes_of_its_own_is_decided_where_it_stands(tmp_path: Path) -> None:
    folder = tmp_path.resolve()
    (folder / "shared").mkdir(parents=True)
    plain_source = {"kind": "text-conversation", "mode": "one-shot"}
    leaf = json.dumps({"version": 4, "model_id": "leaf", "source": plain_source, "fact_types": [],
                       "object_types": [{"id": "book", "kind": "value", "primitive": "String"}]}).encode()
    (folder / "shared" / "leaf.orm.json").write_bytes(leaf)
    middle = json.dumps({"version": 5, "model_id": "middle", "source": plain_source, "object_types": [], "fact_types": [],
                         "includes": [{"id": "leaf", "path": "leaf.orm.json", "sha256": hashlib.sha256(leaf).hexdigest()}]}).encode()
    (folder / "shared" / "middle.orm.json").write_bytes(middle)
    document = case.load_yaml(CONFORMING)
    document.update(version=6, includes=[{"id": "middle", "path": "shared/middle.orm.json",
                                          "sha256": hashlib.sha256(middle).hexdigest()}])
    root = _written(tmp_path, document)
    before = sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file())
    code, report, stderr = _decide(root, [UNIQUE])
    assert code == 0 and report["reviewed"]["confirmed_rules"] == 1, stderr
    (folder / "decisions.json").unlink()
    after = sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file())
    assert sorted(set(after) - set(before)) == ["ledger.confirmed.orm.json", "ledger.decisions.json"]
    assert _run("validate", root).returncode == 0


def test_r10_a_log_the_reader_would_refuse_is_never_written(tmp_path: Path) -> None:
    document = case.load_yaml(CONFORMING)
    document["fact_types"][0]["constraints"][0]["id"] = "x" * (decisions.MAX_TEXT + 1)
    root = _written(tmp_path, document)
    before = _snapshot(root.parent)
    code, _report, stderr = _decide(root, [UNIQUE], "d.json")
    (root.parent / "d.json").unlink()
    assert code == 3 and "proposal" in stderr and _snapshot(root.parent) == before


def test_r15_a_locator_matches_by_value_and_kind(tmp_path: Path) -> None:
    document = case.load_yaml(CONFORMING)
    document["constraints"] = [_proposed_rule(document, type="value", object_type="order_no", allowed=[1])]
    root = _written(tmp_path, document)
    for allowed, code in (([True], 3), ([1.0], 3), (["1"], 3), ([1], 0)):
        result = _decide(root, [{"rule": {"type": "value", "allowed": allowed}, "decision": "confirm", "modality": "deontic"}],
                         "d.json")
        (root.parent / "d.json").unlink()
        assert result[0] == code, (allowed, result[2])


# --- D9: time bound on the reader ---

def test_d9_the_reader_is_bounded_at_its_size_cap(tmp_path: Path) -> None:
    entry = {"rule": {"host": "h" * 200, "type": "t" * 200}, "decision": "keep", "reason": "r" * decisions.MAX_TEXT}
    document = {"format": "gnd-decisions-v1", "root_sha256": "a" * 64, "decisions": []}
    size = len(json.dumps(entry)) + 2
    document["decisions"] = [entry] * min(decisions.MAX_DECISIONS, (decisions.MAX_BYTES - 200) // (size + 400))
    for name, text in (("cap.json", json.dumps(document)), ("cap.yaml", json.dumps(document, indent=1)),
                       ("deep.yaml", "[" * 50_000), ("wide.json", "[" + "0," * 400_000 + "0]")):
        path = tmp_path.resolve() / name
        path.write_text(text[: decisions.MAX_BYTES], encoding="utf-8")
        started = time.monotonic()
        try:
            parsed = decisions.load_decisions(path)
        except decisions.DecisionsError:
            parsed = None
        assert time.monotonic() - started < 20, name
        # A whole file near the cap is read, every decision of it; the cut ones are refused.
        whole = name.startswith("cap") and len(text) <= decisions.MAX_BYTES
        assert (parsed is not None) == whole, name
        assert parsed is None or parsed["decisions"] == document["decisions"]
    assert len(json.dumps(document, indent=1)) <= decisions.MAX_BYTES < 2 * len(json.dumps(document))


# --- D10: models that have nothing to do with the case ---

@pytest.mark.parametrize("model", [CONFORMING, ROUNDS], ids=["conforming", "rounds"])
def test_d10_other_domain_models(tmp_path: Path, model: Path) -> None:
    root = _copy(tmp_path, model, "ledger.orm.yaml")
    made = case.load_yaml(LEDGER_DECISIONS)
    made["root_sha256"] = _sha(root)
    path = root.parent / "ledger.decisions.yaml"
    path.write_text(json.dumps(made), encoding="utf-8")
    proposed = decisions.pending_rules(root)
    assert len(proposed) == 3
    result = _run("ontology", "run", "decide", root, "--decisions", path)
    report = json.loads(result.stdout)
    assert (result.returncode, report["pending_before"], report["pending_after"]) == (0, 3, 0), result.stderr
    assert [entry["decision"] for entry in report["decisions"]] == ["confirm", "keep", "reject"]
    reviewed_path, log_path = decisions.reviewed_paths(root)
    assert (reviewed_path.name, log_path.name) == ("ledger.confirmed.orm.json", "ledger.decisions.json")
    reviewed, document = json.loads(reviewed_path.read_text()), json.loads(root.read_text())
    (confirmed,) = _rules(reviewed)
    assert (confirmed["type"], confirmed["status"], confirmed["source"], confirmed["modality"]) == (
        "uniqueness", "confirmed", "user-supplied", "alethic")
    (kept,) = _rules(document)
    assert (kept["type"], kept["role"], kept["status"]) == ("mandatory", "customer", "proposed")
    assert report["moved"]["fact_types"] == [FACT] and _ids(document, "fact_types") == ["customer_listed"]
    assert _run("validate", root).returncode == 0
    # The kept rule is no longer pending, and is still there to decide.
    assert decisions.pending_rules(root) == [] and len(decisions.proposal_ids(root)) == 1
    again = _decide(root, [{"proposal": decisions.proposal_ids(root)[0]["proposal"], "decision": "confirm",
                            "modality": "deontic"}], "again.json")
    assert again[0] == 0 and again[1]["reviewed"]["confirmed_rules"] == 2 and _run("validate", root).returncode == 0


# --- G1: the normative home ---

def test_g1_the_page_names_every_key_and_format(first: tuple[Path, dict[str, Any]]) -> None:
    root, report = first
    page = HOME.read_text(encoding="utf-8")
    log = json.loads(decisions.reviewed_paths(root)[1].read_text())
    names = {decisions.DECISIONS_FORMAT, decisions.LOG_FORMAT, decisions.REPORT_FORMAT, decisions.INCLUDE_ID,
             *decisions.DECISIONS, *decisions.MODALITIES, "proposal", "rule", "decision", "modality", "reason",
             "root_sha256", "decisions", "format", "host", *report, *report["reviewed"], *report["root"], *report["moved"],
             *log, *log["include"], *log["checkpoints"][0], *log["checkpoints"][0]["decisions"][0],
             "user-supplied", "confirmed", "added_at_step", ".confirmed.orm.json", ".decisions.json",
             str(decisions.MAX_DECISIONS), str(decisions.MAX_TEXT), "evolve:unattended-repin"}
    assert not sorted(name for name in names if name not in page)
    formats = (REPO / "docs/reference/formats.md").read_text(encoding="utf-8")
    index = (REFERENCES.parent / "SKILL.md").read_text(encoding="utf-8")
    assert "references/decisions-format.md" in formats and "references/decisions-format.md" in index


# --- review round phase-U4-r1 ---

def test_v19_what_describes_a_rule_names_no_fact_type() -> None:
    rule = {"type": "subset", "subset_role_seq": [{"fact_type": "a", "role": "x"}],
            "superset_role_seq": [{"fact_type": "b", "role": "x"}],
            "provenance": {"fact_type": "c", "spans": [{"fact_types": ["d"]}]}, "rationale": {"fact_type": "e"}}
    assert decisions.named_fact_types(rule) == {"a", "b"}


def test_v20_a_fact_type_named_model_that_holds_rules_is_refused() -> None:
    rule = {"type": "uniqueness", "roles": ["x"], "status": "proposed"}
    with pytest.raises(decisions.DecisionsError, match="rename the fact type"):
        decisions._own_rules({"fact_types": [{"id": "model", "constraints": [rule]}]})
    with pytest.raises(decisions.DecisionsError, match="rename the fact type"):
        decisions._own_rules({"fact_type_constraints": [{"fact_type": "model", "constraints": [rule]}]})
    assert decisions._own_rules({"fact_types": [{"id": "model"}], "constraints": [rule]})[0].host == "model"


def test_v21_a_failed_publication_withdraws_only_what_it_still_owns(tmp_path, monkeypatch) -> None:
    from gnd import safefs

    created, blocked = tmp_path / "created.json", tmp_path / "blocked.json"
    blocked.write_bytes(b"someone else's bytes")
    with pytest.raises(safefs.InstallError):   # the second file is not the one that was read
        decisions._publish([(created, b"new", None), (blocked, b"next", b"what this call read")])
    assert not created.exists() and blocked.read_bytes() == b"someone else's bytes"
    # Another writer replaces the created file before the failure: it is theirs now, and it stays.
    real = safefs.atomic_write

    blocked.write_bytes(b"what this call read")  # pass the whole-set preflight, then race the second write

    def write_then_lose(folder, name, data, **keywords):
        result = real(folder, name, data, **keywords)
        if name == created.name:
            blocked.write_bytes(b"someone else's bytes")
            created.write_bytes(b"another writer's bytes")
        return result

    monkeypatch.setattr(safefs, "atomic_write", write_then_lose)
    with pytest.raises(safefs.InstallError):
        decisions._publish([(created, b"new", None), (blocked, b"next", b"what this call read")])
    assert created.read_bytes() == b"another writer's bytes"


def _interrupt(root, request, target, when):
    """A process exit bypasses both exception rollback and finally cleanup."""
    import subprocess
    import sys

    program = """
import os, sys
from gnd import decisions, safefs
root, request, target, when = sys.argv[1:]
write = safefs.atomic_write
def interrupted(folder, name, data, **options):
    if name == target and when == 'before':
        os._exit(91)
    write(folder, name, data, **options)
    if name == target and when == 'after':
        os._exit(91)
safefs.atomic_write = interrupted
decisions.decide(root, request)
"""
    result = subprocess.run([sys.executable, "-c", program, root, request, target.name, when],
                            cwd=REPO, timeout=30, capture_output=True, check=False)
    assert result.returncode == 91, result.stderr


def _checkpoint(folder, number):
    root = _copy(folder, CONFORMING)
    if number == 2:
        assert _decide(root, [UNIQUE], "first.json")[0] == 0
    reviewed, log = decisions.reviewed_paths(root)
    request = _decisions(root.parent, root, [ORDER if number == 2 else UNIQUE])
    return root, request, (log, reviewed, root)


@pytest.mark.parametrize("number", [1, 2])
@pytest.mark.parametrize("target", [0, 1, 2], ids=["log", "reviewed", "root"])
@pytest.mark.parametrize("when", ["before", "after"])
def test_p3_restart(tmp_path, number, target, when, monkeypatch):
    other, original, _ = _checkpoint(tmp_path / "clean", number)
    expected = decisions.decide(other, original)
    root, request, paths = _checkpoint(tmp_path / "run", number)
    before = _snapshot(root.parent)
    after = _snapshot(other.parent)
    _interrupt(root, request, paths[target], when)
    progress = _snapshot(root.parent)
    for index, path in enumerate(paths):
        source = after if index < target + (when == "after") else before
        assert progress.get(path.name) == source.get(path.name)
    write, replaced = decisions.safefs.atomic_write, []

    def record(folder, name, data, **options):
        replaced.append(name)
        write(folder, name, data, **options)

    monkeypatch.setattr(decisions.safefs, "atomic_write", record)
    assert decisions.run(root, request) == (0, expected, None)
    assert replaced == [path.name for path in paths if progress.get(path.name) != after[path.name]]
    assert _snapshot(root.parent) == after
    log, reviewed, _ = paths
    entries = json.loads(log.read_bytes())["checkpoints"]
    assert [row["checkpoint"] for row in entries] == list(range(1, number + 1))
    assert entries[-1]["root_after"] == _sha(root)
    assert entries[-1]["reviewed_sha256"] == _sha(reviewed) == json.loads(root.read_bytes())["includes"][0]["sha256"]
    assert _run("validate", root).returncode == 0
    assert decisions.run(root, request)[0] == 3 and _snapshot(root.parent) == after


def test_p3_interrupted_retry(tmp_path):
    root, request, (log, reviewed, _) = _checkpoint(tmp_path, 2)
    _interrupt(root, request, log, "after")
    _interrupt(root, request, reviewed, "after")
    assert decisions.decide(root, request)["checkpoint"] == 2
    assert len(json.loads(log.read_bytes())["checkpoints"]) == 2
    assert _run("validate", root).returncode == 0


@pytest.mark.parametrize("target", ["log", "reviewed", "root"])
@pytest.mark.parametrize("damage", ["edit", "link"])
def test_p3_unknown_identity(tmp_path, target, damage):
    root, request, paths = _checkpoint(tmp_path, 2)
    _interrupt(root, request, paths[0], "after")
    path = dict(zip(("log", "reviewed", "root"), paths, strict=True))[target]
    if damage == "link":
        other = path.rename(tmp_path / "private")
        path.symlink_to(other)
    else:
        path.write_bytes(path.read_bytes() + b" ")
    before = _snapshot(root.parent)
    code, report, error = decisions.run(root, request)
    assert _snapshot(root.parent) == before and path.is_symlink() == (damage == "link")
    assert (code, report) == (3, None) and "restore" in error


def test_p3_forged_unfinished_log_cannot_claim_unknown_reviewed_bytes(tmp_path):
    root, request, (log, reviewed, _) = _checkpoint(tmp_path, 1)
    _interrupt(root, request, reviewed, "after")
    reviewed.write_bytes(b"owner's document")
    fake = json.loads(log.read_bytes())
    fake["checkpoints"][0]["reviewed_sha256"] = _sha(reviewed)
    log.write_text(json.dumps(fake, ensure_ascii=False, sort_keys=True, indent=1) + "\n")
    before = _snapshot(root.parent)
    assert decisions.run(root, request)[0] == 3
    assert _snapshot(root.parent) == before


@pytest.mark.parametrize("problem", ["missing", "corrupt", "oversize", "link", "forged", "wrong-request"])
def test_p3_refuse_damaged_recovery(tmp_path, problem):
    root, request, (_log, reviewed, _) = _checkpoint(tmp_path, 2)
    old = _snapshot(root.parent)
    _interrupt(root, request, reviewed, "after")
    (name,) = _snapshot(root.parent).keys() - old.keys()
    backup = root.parent / name
    if problem == "missing":
        backup.unlink()
    elif problem == "link":
        backup.symlink_to(backup.rename(tmp_path / "someone-else"))
    elif problem == "oversize":
        with backup.open("wb") as stream:
            stream.truncate(29 * 1024 * 1024)
    elif problem == "wrong-request":
        request = _decisions(root.parent, root, [CUSTOMER])
    elif problem == "forged":
        # Alter even the recorded output digest. The root pin and recomputed
        # transition, not assertions in a backup, determine the allowed bytes.
        known = _sha(reviewed)
        reviewed.write_bytes(b"unrelated file")
        forged = backup.read_bytes().replace(known.encode(), _sha(reviewed).encode())
        assert forged != backup.read_bytes()
        backup.write_bytes(forged)
    else:
        backup.write_bytes(b'{"path":"../unexpected"}\n')
    before = _snapshot(root.parent)
    code, report, error = decisions.run(root, request)
    assert _snapshot(root.parent) == before and backup.is_symlink() == (problem == "link")
    assert (code, report) == (3, None) and "restore" in error


def test_p3_changed_log_after_publication_stops_before_reviewed(tmp_path, monkeypatch):
    from gnd import safefs

    root, request, (log, reviewed, _) = _checkpoint(tmp_path, 2)
    before = root.read_bytes(), reviewed.read_bytes()
    write = safefs.atomic_write

    def rival(folder, name, data, **options):
        write(folder, name, data, **options)
        if name == log.name:
            log.write_bytes(b"my edit")

    monkeypatch.setattr(safefs, "atomic_write", rival)
    assert decisions.run(root, request)[0] == 74
    assert (root.read_bytes(), reviewed.read_bytes()) == before and log.read_bytes() == b"my edit"


@pytest.mark.parametrize("mode", ["internal", "customer"])
def test_p3_legacy_forgery_and_invalid_request(tmp_path, mode, monkeypatch):
    monkeypatch.setenv("GND_DISCLOSURE", mode)
    root, request, (log, reviewed, _) = _checkpoint(tmp_path, 1)
    fresh = root.read_bytes()
    decisions.decide(root, request)
    root.write_bytes(fresh)
    reviewed.write_bytes(b"UNKNOWN PRIVATE MATERIAL")
    fake = json.loads(log.read_bytes())
    fake["checkpoints"][0]["reviewed_sha256"] = _sha(reviewed)
    log.write_text(json.dumps(fake, sort_keys=True, indent=1) + "\n")
    before = _snapshot(root.parent)
    result = _run("ontology", "run", "decide", root, "--decisions", request)
    assert result.returncode == 3 and "restore" in result.stderr
    assert "UNKNOWN PRIVATE MATERIAL" not in result.stdout + result.stderr and _snapshot(root.parent) == before
    request.write_text("{}")
    result = _run("ontology", "run", "decide", root, "--decisions", request)
    assert result.returncode == 3 and "lacks format" in result.stderr


def test_p3_log_only_commit_is_not_replayed(tmp_path):
    root, request, (log, reviewed, _) = _checkpoint(tmp_path, 2)
    _decisions(root.parent, root, [{"rule": ORDER["rule"], "decision": "keep", "reason": "pending review"}])
    unchanged = root.read_bytes(), reviewed.read_bytes()
    _interrupt(root, request, log, "after")
    committed = log.read_bytes()
    assert decisions.decide(root, request)["checkpoint"] == 2
    assert (root.read_bytes(), reviewed.read_bytes(), log.read_bytes()) == (*unchanged, committed)


def test_p3_recovery_refuses_out_of_order_and_cleanup_race(tmp_path, monkeypatch):
    root, request, (log, reviewed, _) = _checkpoint(tmp_path, 2)
    old_log = log.read_bytes()
    original = _snapshot(root.parent)
    _interrupt(root, request, reviewed, "after")
    new_log = log.read_bytes()
    log.write_bytes(old_log)
    before = _snapshot(root.parent)
    assert decisions.run(root, request)[0] == 3 and _snapshot(root.parent) == before
    log.write_bytes(new_log)
    (name,) = before.keys() - original.keys()
    backup = root.parent / name
    remove = decisions.safefs.artifact_remove_regular_if_unchanged

    def race(folder, leaf, **options):
        if leaf == name:
            backup.write_bytes(b"owner edit")
        remove(folder, leaf, **options)

    monkeypatch.setattr(decisions.safefs, "artifact_remove_regular_if_unchanged", race)
    assert decisions.run(root, request)[0] == 74 and backup.read_bytes() == b"owner edit"
    assert log.read_bytes() == new_log and _run("validate", root).returncode == 0
    before = _snapshot(root.parent)
    assert decisions.run(root, request)[0] == 3 and _snapshot(root.parent) == before


def test_p3_recovery_input_limits(tmp_path):
    from gnd.model._parsing import MAX_MODEL_BYTES

    root, request, (log, reviewed, _) = _checkpoint(tmp_path, 2)
    # A valid snapshot with trailing whitespace on all three files. Pin
    # the inputs independently, without using the transaction writer.
    reviewed.write_bytes(reviewed.read_bytes().ljust(MAX_MODEL_BYTES))
    document = json.loads(root.read_bytes())
    document["includes"][0]["sha256"] = _sha(reviewed)
    root.write_bytes(json.dumps(document).encode().ljust(MAX_MODEL_BYTES))
    history = json.loads(log.read_bytes())
    history["checkpoints"][0].update(reviewed_sha256=_sha(reviewed), root_after=_sha(root))
    log.write_bytes(json.dumps(history).encode().ljust(decisions.MAX_LOG_BYTES))
    _decisions(root.parent, root, [ORDER])
    _interrupt(root, request, reviewed, "after")
    started = time.monotonic()
    assert decisions.decide(root, request)["checkpoint"] == 2
    elapsed = time.monotonic() - started
    print(f"28 MiB recovery {elapsed:.4f} s")
    assert elapsed < 20 and _run("validate", root).returncode == 0


@pytest.mark.parametrize("action", ["keep", "reject"])
def test_p3_no_confirmation_preserves_exact_pinned_bytes(tmp_path, action):
    root, request, (log, reviewed, _) = _checkpoint(tmp_path, 2)
    original = reviewed.read_bytes() + b"\n"
    reviewed.write_bytes(original)
    document = json.loads(root.read_bytes())
    document["includes"][0]["sha256"] = _sha(reviewed)
    root.write_text(json.dumps(document))
    history = json.loads(log.read_bytes())
    history["checkpoints"][0].update(reviewed_sha256=_sha(reviewed), root_after=_sha(root))
    log.write_text(json.dumps(history))
    assert _run("validate", root).returncode == 0
    _decisions(root.parent, root, [{"rule": ORDER["rule"], "decision": action, "reason": "not decided here"}])
    report = decisions.decide(root, request)
    assert reviewed.read_bytes() == original
    assert json.loads(root.read_bytes())["includes"] == document["includes"]
    assert report["reviewed"]["sha256"] == _sha(reviewed)
    assert _run("validate", root).returncode == 0


def test_p3_legacy_partial_log_must_match_the_decided_rule(tmp_path):
    root, request, (log, reviewed, _) = _checkpoint(tmp_path, 2)
    prior = root.read_bytes(), reviewed.read_bytes()
    decisions.decide(root, request)
    root.write_bytes(prior[0])
    reviewed.write_bytes(prior[1])
    forged = json.loads(log.read_bytes())
    forged["checkpoints"][-1]["decisions"][0]["rule"]["role"] = "customer"
    log.write_text(json.dumps(forged, sort_keys=True, indent=1) + "\n")
    before = _snapshot(root.parent)
    assert decisions.run(root, request)[0] == 3
    assert _snapshot(root.parent) == before


def test_failed_staging_write_removes_partial_bytes(tmp_path, monkeypatch):
    import errno
    import os
    from contextlib import contextmanager

    root = _copy(tmp_path, CONFORMING)
    before = _snapshot(root.parent)
    original = os.fdopen

    @contextmanager
    def interrupted(fd, mode):
        with original(fd, mode) as stream:
            class Broken:
                def write(self, data):
                    stream.write(data[:7])
                    stream.flush()
                    raise OSError(errno.ENOSPC, "full disk")

            yield Broken()

    monkeypatch.setattr(os, "fdopen", interrupted)
    with pytest.raises(OSError) as error:
        decisions._validate_staged(root, {"version": 5}, None, None)
    assert error.value.errno == errno.ENOSPC
    assert _snapshot(root.parent) == before
