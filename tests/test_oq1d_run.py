"""Unit U4 (phase OQ1d): a reply becomes a proposal, and a run keeps its record.

The gates run on the regression case: the four replies, the proposals OQ0
committed, and the grown model's digest. The other tests use a made-up
lending library under ``other-domain/lending``, so no rule is fitted to the
case.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import time
from pathlib import Path
from typing import Any

import pytest
from support import oq_regression as case
from support import oq_run
from support.oq_regression import (
    planning_guard,  # noqa: F401  (autouse: the planning folder is closed)
)
from support.oq_run import LENDING, Run, run

from gnd import runrecord
from gnd.discover import from_reply

REPO = Path(__file__).resolve().parents[1]
HOME = REPO / "src/gnd/skills/gnd-ontology/references/run-format.md"
GROWTH_PAGE = REPO / "src/gnd/skills/gnd-model-from-text/references/unattended-growth.md"


def _ledger() -> dict[str, Any]:
    return case.load_yaml(case.EXPECTED / "ledger.yaml")


@pytest.fixture(scope="module")
def grown(tmp_path_factory) -> Run:
    """The regression run: the four defective replies grown in order."""
    return oq_run.regression_run(tmp_path_factory.mktemp("grown"), [case.reply_path(n) for n in case.ROUNDS],
                                 needs_key="as_grown")


@pytest.fixture(scope="module")
def lending(tmp_path_factory) -> Run:
    return oq_run.lending_run(tmp_path_factory.mktemp("lending"))


# --- R1, R2: gate 1, the replies of the regression case ---

def test_r1_gate_each_reply_becomes_the_committed_proposal(grown: Run) -> None:
    for number in case.ROUNDS:
        name = f"round-{number:02d}"
        assert (grown.folder / f"{name}.proposal.json").read_bytes() == case.proposal_path(number).read_bytes(), name
    assert case.sha256_file(grown.model) == case.sha256_file(case.GROWN)


def test_r2_gate_reuse_counts_and_dropped_entries_are_the_ledgers(grown: Run) -> None:
    logs = _ledger()["counts"]["replies"]
    for number in case.ROUNDS:
        name = f"round-{number:02d}"
        report, expected = grown.reports[name], logs[number]
        assert report["outcome"] == "proposal" and report["round"] == name
        assert report["reused"] == {"object_types": expected["reused_object_types"],
                                    "fact_types": expected["reused_fact_types"]}
        assert report["host_drops"] == expected["dropped"]
        logged = json.loads((grown.folder / f"{name}.round.json").read_text())
        assert logged["host_drops"] == expected["dropped"] and logged["schema_version"] == 1
        assert [row["id"] for row in logged["reused"]] == [*expected["reused_object_types"], *expected["reused_fact_types"]]
        # The round file is the one `gnd evolve summary` reads.
        summary = run("evolve", "summary", grown.folder / f"{name}.round.json",
                      "--proposal", grown.folder / f"{name}.proposal.json")
        assert summary.returncode == 0, summary.stderr
    assert _ledger()["findings"][13]["finding"] == 14  # the ledger row this gate flips


# --- R3, R4: gate 2, the run record ---

def test_r3_gate_the_record_lists_documents_and_one_model_digest_per_round(grown: Run) -> None:
    record = json.loads(grown.record.read_text())
    assert record["format"] == "gnd-run-v1"
    assert [(row["id"], row["sha256"]) for row in record["documents"]] == [
        (name, case.sha256_file(case.SPEC / name)) for name in case.ROUND_DOCUMENTS]
    digests = [entry["model_sha256"] for entry in record["rounds"]]
    proposals = [case.load_json(case.proposal_path(number)) for number in case.ROUNDS]
    assert digests == [proposal["candidate_model"]["sha256"] for proposal in proposals] and len(set(digests)) == 4
    assert record["model"]["sha256_at_init"] == proposals[0]["expected_model_sha256"]


def test_r4_gate_status_reports_them(grown: Run) -> None:
    status = grown.status()
    assert status["format"] == "gnd-run-status-v1"
    assert [row["id"] for row in status["documents"]] == list(case.ROUND_DOCUMENTS)
    assert all(row["completed"] for row in status["documents"]) and status["documents_completed"] == 4
    assert [entry["outcome"] for entry in status["rounds"]] == ["applied"] * 4
    assert status["rounds"][-1]["model_sha256"] == status["model"]["sha256"] == case.sha256_file(case.GROWN)
    assert status["next"] == "review" and status["due"] == _ledger()["counts"]["checkpoint_due"]


# --- R5: gate 3, the packet ---

def test_r5_gate_the_packet_holds_the_due_reason_the_finders_output_and_the_pending_rules(grown: Run) -> None:
    code, summary, packet = grown.checkpoint()
    assert packet["format"] == "gnd-checkpoint-packet-v1"
    assert packet["due"]["reasons"] == _ledger()["counts"]["checkpoint_due"] and packet["due"]["next"] == "review"
    finder = run("consolidate", "candidates", grown.model)
    assert finder.returncode == 0 and packet["finder"] == json.loads(finder.stdout)
    # OQ2c's first gate item, carried from unit U3: the packet lists the rules that await a decision.
    assert len(packet["pending_rules"]) == _ledger()["counts"]["proposed_rules"] == 4
    assert {rule["host"] for rule in packet["pending_rules"]} == {
        "model", "observation_has_measure", "observation_for_period", "firm_acquired_stake_in_business_on"}
    assert summary["pending_rules"] == 4 and summary["finder_groups"] == len(packet["finder"]["groups"])
    assert code == 1 and summary["held"] is True  # the gap report holds it: test_oq2b_gap_report


# --- the reply reader and the translation, on another domain ---

def test_l1_lending_reply_is_translated(lending: Run) -> None:
    report = lending.reports["rules"]
    assert report["host_drops"] == [{"kind": "object_types", "id": "shelf", "reason": "quote does not locate"}]
    assert report["reused"] == {"object_types": [], "fact_types": []} and report["open_questions"] == 1
    model = json.loads(lending.model.read_text())
    text = (LENDING / "rules.md").read_text()
    by_id = {item["id"]: item for item in [*model["object_types"], *model["fact_types"]]}
    assert "shelf" not in by_id and len(model["fact_types"]) == 8
    quotes = {entry["id"]: entry["quote"] for key in ("object_types", "fact_types")
              for entry in json.loads((LENDING / "rules.reply.json").read_text())[key]}
    for identifier, item in by_id.items():
        (span,) = item["provenance"]["spans"]
        assert span["document_sha256"] == case.sha256_file(LENDING / "rules.md")
        # The span is inside the text, holds the reply's quote and carries that excerpt's digest.
        assert 0 <= span["start"] < span["end"] <= len(text)
        assert text[span["start"]:span["end"]] == quotes[identifier]
        assert span["excerpt_sha256"] == hashlib.sha256(quotes[identifier].encode()).hexdigest()
    # A rule on a new fact type is written inline; a rule on the model is a top-level rule. Both are proposals.
    (inline,) = by_id["loan_of_book"]["constraints"]
    (top,) = model["constraints"]
    for rule, source in ((inline, "llm-inferred"), (top, "llm-inferred")):
        assert (rule["source"], rule["status"], rule["modality"]) == (source, "proposed", "deontic")
    assert top["allowed"] == ["short", "long"] and inline["provenance"]["rationale_world_fact"] == "one book"


def test_l2_second_reply_restated_element_occurrence_and_subtype_link(tmp_path: Path) -> None:
    made = oq_run.lending_run(tmp_path)
    recorded = made.grow(LENDING / "fees.reply.json", "fees")
    report = made.reports["fees"]
    assert report["host_drops"] == [{"kind": "object_types", "id": "member", "reason": "restates an existing element"}]
    assert report["reused"]["object_types"] == ["card_number", "loan", "member"]
    assert recorded["outcome"] == "applied" and recorded["host_drops"] == report["host_drops"]
    model = json.loads(made.model.read_text())
    by_id = {item["id"]: item for item in [*model["object_types"], *model["fact_types"]]}
    student = by_id["student_member"]
    assert student["subtype_of"] == ["member"] and student["inherits_reference"] is True
    assert student["provenance"]["rationale"] == "A defined term naming a kind of member."
    assert len(student["provenance"]["spans"]) == 1  # the link's passage is the element's own
    text = (LENDING / "fees.md").read_text()
    (span,) = by_id["fee_waived_for_student_member"]["provenance"]["spans"]
    assert span["start"] == text.index("A fee is waived for")  # quote_occurrence 0 of two
    assert [document["label"] for document in model["source"]["documents"]] == ["rules.md", "fees.md"]
    assert made.status()["next"] == "review"  # the end of the documents


def test_l3_a_link_on_an_existing_type_is_a_modify_and_a_stray_link_is_dropped() -> None:
    document = b"A courier is a kind of carrier. A drone is a kind of carrier too."
    span_free = {"id": "carrier", "name": "Carrier", "kind": "entity"}
    model = {"object_types": [span_free, {"id": "courier", "name": "Courier", "kind": "entity"}], "fact_types": []}
    reply = from_reply.parse_reply({"document": "carriers.txt", "subtype_links": [
        {"subtype": "courier", "supertype": "carrier", "quote": "A courier is a kind of carrier"},
        {"subtype": "drone", "supertype": "carrier", "quote": "A drone is a kind of carrier"}]})
    operations, log = from_reply.translate(model, reply, document)
    (link,) = [operation for operation in operations if operation.operation_id == "link-courier"]
    assert link.kind.value == "modify" and link.after["subtype_of"] == ("carrier",) and "subtype_of" not in link.before
    assert log["host_drops"] == [{"kind": "subtype_links", "id": "drone", "reason": "names no object type"}]
    assert log["reused"]["object_types"] == ["carrier", "courier"]


@pytest.mark.parametrize(("text", "quote", "occurrence", "expected"), [
    ("abc abc", "abc", None, None), ("abc abd", "abc", None, (0, 3)), ("abc abc", "abc", 1, (4, 7)),
    ("abc abc", "abc", 2, None), ("aaaa", "aa", 2, (2, 4)), ("abc", "", None, None), ("abc", "x", 0, None),
    ("café au lait", "au", None, (5, 7)),
])
def test_l4_the_locating_rule(text: str, quote: str, occurrence: int | None, expected: tuple[int, int] | None) -> None:
    assert from_reply.locate(text, quote, occurrence) == expected
    assert from_reply.locate(text, quote, occurrence) == case.locate(text, quote, occurrence)


def test_l5_the_reply_page_names_the_gap_and_the_command() -> None:
    page = GROWTH_PAGE.read_text(encoding="utf-8")
    assert "`specification_gap`" in page and "gnd evolve from-reply" in page


# --- H1: hostile replies ---

def _reply(**changes: Any) -> dict[str, Any]:
    reply = json.loads((LENDING / "rules.reply.json").read_text())
    reply.update(changes)
    return reply


@pytest.mark.parametrize("damage", [
    {"appended_rows": [{"fact_type": "f", "values": {}}]},
    {"appended_rows": [{"fact_type": "f", "quote": "x", "values": []}]},
    {"appended_rows": [{"fact_type": "f", "quote": "x", "values": {}, "roles": []}]},
    {"appended_rows": [{"fact_type": "", "quote": "x", "values": {}}]},
    {"extra": 1}, {"document": "../rules.md"}, {"document": ""}, {"object_types": "none"},
    {"object_types": [{"id": "x", "name": "X", "kind": "value"}]},  # no quote
    {"object_types": [{"id": 7, "quote": "A member borrows books"}]},
    {"fact_types": [{"id": "f", "reading": "{A}", "roles": [], "quote": "A member borrows books"}]},
    {"fact_types": [{"id": "f", "reading": "{A}", "roles": [{"object_type": "member", "role_name": "member"}],
                     "quote": "A member borrows books", "rows": [{"quote": "A member borrows books"}]}]},
    {"constraints": [{"host": "model", "basis": "guess", "constraint": {"type": "value"}, "cue": "c",
                      "quote": "A loan has a term", "rationale": "r"}]},
    {"constraints": [{"host": "model", "basis": "text-cue", "constraint": {"type": "value", "status": "confirmed"},
                      "cue": "c", "quote": "A loan has a term", "rationale": "r"}]},
    {"open_questions": [{"note": "n", "quote": "A loan has a term", "step": "four"}]},
    {"open_questions": [{"note": "n", "quote": "A loan has a term", "quote_occurrence": -1}]},
    {"open_questions": [{"note": "n", "quote": "A loan has a term", "quote_occurrence": True}]},
    {"subtype_links": [{"subtype": "member", "quote": "A member borrows books"}]},
    {"specification_gap": {"note": "n"}}, {"specification_gap": {"note": "", "quote": "A loan has a term"}},
    {"specification_gap": {"note": "n", "quote": "no such passage"}},
    {"object_types": [{"id": "x", "name": "X", "kind": "value", "quote": "\ud800"}]},
    # Review phase-U4-r1, finding 5: a key of the wrong type is refused, never raised.
    {"constraints": [{"host": "model", "basis": [], "constraint": {"type": "value"}, "cue": "c",
                      "quote": "A loan has a term", "rationale": "r"}]},
    {"object_types": [{"id": "x", "name": "X", "kind": "entity", "subtype_of": None, "quote": "A member borrows books"}]},
    # Finding 4: a library rule cites its entry, and only a library rule does.
    {"constraints": [{"host": "model", "basis": "library", "constraint": {"type": "value", "object_type": "term",
                      "allowed": ["short"]}, "cue": "c", "quote": "A loan has a term", "rationale": "r"}]},
    {"constraints": [{"host": "model", "basis": "text-cue", "library_entry": "e", "constraint": {"type": "value",
                      "object_type": "term", "allowed": ["short"]}, "cue": "c", "quote": "A loan has a term",
                      "rationale": "r"}]},
    # Finding 1: a reply whose model would not validate writes no proposal.
    {"fact_types": [{"id": "ghost_seen", "reading": "{Ghost} is seen", "quote": "A member borrows books",
                     "roles": [{"object_type": "ghost", "role_name": "ghost"}]}]},
])
def test_h1_hostile_replies_exit_3_and_write_nothing(tmp_path: Path, damage: dict[str, Any]) -> None:
    made = Run(tmp_path, [LENDING / "rules.md"], seed=oq_run.seed_text("urn:example:lending", LENDING / "rules.md"))
    reply = made.write("hostile.reply.json", _reply(**damage))
    before = made.model.read_bytes()
    result = made.from_reply(reply, "hostile") if damage.get("document", "rules.md") == "rules.md" else run(
        "evolve", "from-reply", made.model, reply, "--document", made.document("rules.md"), "--proposal-id", "hostile",
        "--actor", "a", "--at", oq_run.AT, "--out", made.folder / "hostile.proposal.json")
    assert result.returncode == 3 and result.stderr.startswith("ERROR: from-reply refused:"), result.stderr
    assert not (made.folder / "hostile.proposal.json").exists() and not (made.folder / "hostile.round.json").exists()
    assert made.model.read_bytes() == before
    recorded = made.record_round(reply, "hostile", round_file=False)
    assert recorded.returncode == 3 and json.loads(made.record.read_text())["rounds"] == []


@pytest.mark.parametrize("raw", [b"", b"[1, 2]", b"{\"document\": \"rules.md\", \"document\": \"rules.md\"}", b"\xff\xfe",
                                 b"{\"document\": NaN}", b"[" * 5000])
def test_h1_bytes_that_are_no_reply_exit_3(tmp_path: Path, raw: bytes) -> None:
    made = Run(tmp_path, [LENDING / "rules.md"], seed=oq_run.seed_text("urn:example:lending", LENDING / "rules.md"))
    (made.folder / "raw.reply.json").write_bytes(raw)
    result = run("evolve", "from-reply", made.model, made.folder / "raw.reply.json", "--document",
                 made.document("rules.md"), "--proposal-id", "raw", "--actor", "a", "--at", oq_run.AT,
                 "--out", made.folder / "raw.proposal.json")
    assert result.returncode == 3, result.stderr


def test_h1_missing_files_and_a_reply_about_another_document(tmp_path: Path) -> None:
    made = Run(tmp_path, [LENDING / "rules.md", LENDING / "fees.md"],
               seed=oq_run.seed_text("urn:example:lending", LENDING / "rules.md"))
    common = ["--proposal-id", "r", "--actor", "a", "--at", oq_run.AT, "--out", made.folder / "r.proposal.json"]
    missing = run("evolve", "from-reply", made.model, made.folder / "none.json", "--document", made.document("rules.md"), *common)
    assert missing.returncode == 66
    other = run("evolve", "from-reply", made.model, LENDING / "rules.reply.json", "--document", made.document("fees.md"), *common)
    assert other.returncode == 3 and "rules.md" in other.stderr
    no_offset = run("evolve", "from-reply", made.model, LENDING / "rules.reply.json", "--document",
                    made.document("rules.md"), "--proposal-id", "r", "--actor", "a", "--at", "2026-12-13T12:00:00",
                    "--out", made.folder / "r.proposal.json")
    assert no_offset.returncode == 64


# --- the run record on another domain: order, repeats, reconcile, the interval ---

def test_l6_a_document_is_counted_once_and_a_moved_model_is_reconciled(tmp_path: Path) -> None:
    made = oq_run.lending_run(tmp_path)
    status = made.status()
    assert (status["next"], status["next_document"], status["due"]) == ("grow", "fees.md", [])
    again = made.record_round(LENDING / "rules.reply.json", "rules-again", round_file=False)
    assert again.returncode == 3 and "counted once" in again.stderr
    same_id = made.record_round(LENDING / "fees.reply.json", "rules", round_file=False)
    assert same_id.returncode == 3 and "already recorded" in same_id.stderr
    # A round file of another round is refused.
    made.from_reply(LENDING / "fees.reply.json", "fees")
    shutil.copyfile(made.folder / "rules.round.json", made.folder / "fees.round.json")
    assert made.record_round(LENDING / "fees.reply.json", "fees").returncode == 3
    # The model changed outside a round: the run says reconcile, and writes no checkpoint.
    made.model.write_bytes(made.model.read_bytes() + b"\n")
    assert made.status()["next"] == "reconcile"
    packet = run("ontology", "run", "checkpoint", made.record, "--out", made.folder / "p.json")
    assert packet.returncode == 3 and "reconcile" in packet.stderr and not (made.folder / "p.json").exists()


def test_l7_the_interval_and_a_recorded_review(tmp_path: Path) -> None:
    made = oq_run.lending_run(tmp_path, needs=False, interval=1)
    status = made.status()
    assert status["next"] == "review" and status["due"] == ["interval"]
    resolutions = made.write("resolutions.json", {"format": "gnd-resolutions-v1", "kept": [
        {"kind": kind, "item": item, "reason": "made up for the test"}
        for kind, item in [("name-keyed-entities", "book"), ("name-keyed-entities", "loan"), *[
            ("unconstrained-fact-types", name) for name in (
                "book_has_genre", "book_shelved_at_branch", "loan_by_member", "loan_due_on", "loan_has_term",
                "member_borrowed_book_at_branch", "member_registered_at_branch")]]],
        "open_questions": [{"round": "rules", "question": 0, "status": "kept with a reason", "reason": "asked of the owner"}]})
    held = run("ontology", "run", "checkpoint", made.record, "--out", made.folder / "p.json", "--record-review")
    assert held.returncode == 3 and "held" in held.stderr and json.loads(made.record.read_text())["checkpoints"] == []
    # Unit U5: a family of overlapping fact types without an outcome holds the checkpoint as well.
    lacking = run("ontology", "run", "checkpoint", made.record, "--out", made.folder / "p.json",
                  "--resolutions", resolutions, "--record-review")
    assert lacking.returncode == 3 and "held" in lacking.stderr and json.loads(made.record.read_text())["checkpoints"] == []
    code, summary, _packet = made.checkpoint("--resolutions", resolutions, "--keeps", made.keep_families(), "--record-review")
    assert (code, summary["held"], summary["uncleared"], summary["families_without_outcome"]) == (0, False, 0, 0)
    (review,) = json.loads(made.record.read_text())["checkpoints"]
    assert review == {"documents_reviewed": 1, "model_sha256": case.sha256_file(made.model), "excess_entities": False}
    after = made.status()
    assert (after["next"], after["next_document"], after["documents_reviewed"]) == ("grow", "fees.md", 1)


def test_l8_shared_role_players_are_due_only_for_what_a_round_added(tmp_path: Path) -> None:
    made = oq_run.lending_run(tmp_path, needs=False)
    assert made.status()["signals"]["shared_role_players"] == []
    # Two fact types with the same role players arrive in a second round.
    text = b"A member may reserve a book. A member may also recommend a book."
    (made.folder / "spec" / "fees.md").write_bytes(text)
    record = json.loads(made.record.read_text())
    record["documents"][1]["sha256"] = case.sha256_file(made.folder / "spec" / "fees.md")
    made.record.write_text(json.dumps(record))

    def fact(name: str, verb: str, quote: str) -> dict[str, Any]:
        return {"id": name, "reading": "{Member} " + verb + " {Book}", "quote": quote,
                "roles": [{"object_type": "member", "role_name": "member"}, {"object_type": "book", "role_name": "book"}]}

    reply = made.write("pairs.reply.json", {"document": "fees.md", "fact_types": [
        fact("member_reserves_book", "reserves", "A member may reserve a book"),
        fact("member_recommends_book", "recommends", "A member may also recommend a book")]})
    made.grow(reply, "pairs")
    status = made.status()
    assert status["signals"]["shared_role_players"] == ["member_recommends_book", "member_reserves_book"]
    assert status["due"] == ["shared-role-players", "end-of-documents"]


# --- H1: hostile run records ---

def _record(lending: Run) -> dict[str, Any]:
    return json.loads(lending.record.read_text())


@pytest.mark.parametrize("damage", [
    lambda r: r.update(format="gnd-run-v2"), lambda r: r.update(extra=1), lambda r: r.update(interval=0),
    lambda r: r.update(interval=True), lambda r: r["model"].update(path="/etc/passwd"),
    lambda r: r["model"].update(path="../model.orm.yaml"), lambda r: r["model"].update(sha256_at_init="A" * 64),
    lambda r: r.update(documents=[]), lambda r: r["documents"].append(dict(r["documents"][0])),
    lambda r: r["documents"][0].update(path="spec\\rules.md"), lambda r: r["documents"][1].update(amends="none.md"),
    lambda r: r["rounds"][0].update(document="none.md"), lambda r: r["rounds"][0].update(outcome="done"),
    lambda r: r["rounds"][0].update(outcome="held"), lambda r: r["rounds"][0].update(rerun_of="rules"),
    lambda r: r["rounds"][0].update(specification_gap={"note": "n", "span": {}}),
    lambda r: r["rounds"][0]["reused"].update(object_types=[1]), lambda r: r["rounds"][0].update(host_drops=[{"kind": "k"}]),
    lambda r: r["rounds"].append(dict(r["rounds"][0])), lambda r: r.update(checkpoints=[{"documents_reviewed": -1}]),
    lambda r: r.update(needs="../needs.yaml"), lambda r: r.update(document_type=""),
    # Review phase-U4-r1, findings 7 and 14: histories that cannot be, and keys of the wrong type.
    lambda r: r["rounds"].append({**r["rounds"][0], "round": "again"}),
    lambda r: r.update(checkpoints=[{"documents_reviewed": 2, "model_sha256": "0" * 64, "excess_entities": False}]),
    lambda r: r.update(checkpoints=[{"documents_reviewed": 1, "model_sha256": "0" * 64, "excess_entities": False},
                                    {"documents_reviewed": 0, "model_sha256": "0" * 64, "excess_entities": False}]),
    lambda r: r["documents"][1].update(amends=[]), lambda r: r["rounds"][0].update(document=[]),
    lambda r: r["rounds"][0].update(rerun_of=[]), lambda r: r["rounds"][0].update(outcome=[]),
    lambda r: r["rounds"][0].pop("excess_entities"), lambda r: r["rounds"][0].update(excess_entities=0),
])
def test_h1_hostile_run_records_exit_3(tmp_path: Path, lending: Run, damage) -> None:
    shutil.copytree(lending.folder, tmp_path / "run")
    path = tmp_path / "run" / "run.json"
    record = _record(lending)
    damage(record)
    path.write_text(json.dumps(record))
    for arguments in (["run", "status", path], ["gap-report", path],
                      ["run", "checkpoint", path, "--out", tmp_path / "packet.json"]):
        result = run("ontology", *arguments)
        assert result.returncode == 3 and result.stderr.startswith("ERROR: run "), (arguments, result.stderr)
    assert not (tmp_path / "packet.json").exists()


@pytest.mark.parametrize("raw", [b"", b"[]", b"{\"format\": \"gnd-run-v1\", \"format\": \"gnd-run-v1\"}", b"\xff", b"&a [*a]"])
def test_h1_bytes_that_are_no_record_exit_3(tmp_path: Path, raw: bytes) -> None:
    (tmp_path / "run.json").write_bytes(raw)
    assert run("ontology", "run", "status", tmp_path / "run.json").returncode == 3
    assert run("ontology", "run", "status", tmp_path / "none.json").returncode == 66


def test_h1_init_refuses_files_outside_the_folder_and_an_existing_record(tmp_path: Path, lending: Run) -> None:
    outside = run("ontology", "run", "init", tmp_path / "run.json", "--model", lending.model,
                  "--document", lending.document("rules.md"))
    assert outside.returncode == 3 and "outside the run's directory" in outside.stderr
    again = run("ontology", "run", "init", lending.record, "--model", lending.model,
                "--document", lending.document("rules.md"))
    assert again.returncode == 74 and json.loads(lending.record.read_text())["rounds"]
    link = tmp_path / "link.json"
    link.symlink_to(lending.record)
    assert run("ontology", "run", "status", link).returncode == 3


# --- H2: time bounds ---

def test_h2_quote_location_is_bounded() -> None:
    """A quote that matches everywhere, asked for by a far occurrence, stops at the step limit."""
    text = "a" * 1_500_000
    budget = [from_reply.MAX_LOCATE_STEPS]
    started = time.perf_counter()
    with pytest.raises(from_reply.ReplyError, match="more than"):
        from_reply.locate(text, "a", 1_400_000, budget=budget)
    assert from_reply.locate(text, "a" * 4000 + "b") is None
    assert time.perf_counter() - started < 20


def test_h2_the_run_record_reader_is_bounded(tmp_path: Path, lending: Run) -> None:
    record = _record(lending)
    question = {"note": "n" * 4000, "quote": "q" * 4000}
    entry = {**record["rounds"][0], "open_questions": [question] * 200}
    record["rounds"] = [{**entry, "round": f"r{number}"} for number in range(2)]
    record["rounds"][1]["document"] = "fees.md"
    started = time.perf_counter()
    parsed = runrecord.parse_run(record)
    assert len(parsed["rounds"]) == 2 and time.perf_counter() - started < 10
    big = tmp_path / "run.json"
    big.write_bytes(b"{\"format\": \"" + b"x" * (runrecord.MAX_BYTES + 1) + b"\"}")
    started = time.perf_counter()
    assert run("ontology", "run", "status", big).returncode == 3 and time.perf_counter() - started < 10


# --- X2: the page ---

def test_x2_the_page_is_the_home_of_the_formats() -> None:
    page = HOME.read_text(encoding="utf-8")
    for name in (runrecord.RUN_FORMAT, runrecord.STATUS_FORMAT, runrecord.PACKET_FORMAT, "gnd-gap-report-v1",
                 "gnd-resolutions-v1"):
        assert f"`{name}`" in page, name
    for key in ("sha256_at_init", "interval", "documents_reviewed", "excess_entities", "rerun_of", "specification_gap",
                "host_drops", "open_questions", "document_type", "amends", "pending_rules", "held_rounds"):
        assert f"`{key}`" in page, key
    for word in ("reconcile", "incomplete", "review", "held", "verify", "grow", "interval", "shared-role-players",
                 "excess-entities", "end-of-documents"):
        assert f"`{word}`" in page, word
    assert str(runrecord.MAX_BYTES) in page and str(from_reply.MAX_LOCATE_STEPS) in page


# --- review round phase-U4-r1: one test for each repaired rule ---

def _seeded(tmp_path: Path) -> Run:
    return Run(tmp_path, [LENDING / "rules.md"], seed=oq_run.seed_text("urn:example:lending", LENDING / "rules.md"))


def _resolved(made: Run) -> Path:
    """Resolutions that clear every item of the lending run's gap report."""
    _code, report = made.gap_report()
    kept = [{"kind": kind, "item": item["item"], "reason": "made up for the test"}
            for kind, section in report["kinds"].items() if kind != "open-questions" for item in section["items"]]
    questions = [{"round": item["round"], "question": item["question"], "status": "kept with a reason",
                  "reason": "asked of the owner"} for item in report["kinds"]["open-questions"]["items"]]
    return made.write("resolutions.json", {"format": "gnd-resolutions-v1", "kept": kept, "open_questions": questions})


def test_v1_a_reply_the_additive_policy_refuses_writes_no_proposal(tmp_path: Path) -> None:
    """Finding 1: narrowing the list of a type with rows is not additive, and from-reply says so before any file is written."""
    made = _seeded(tmp_path)
    reply = _reply()
    (fact,) = [entry for entry in reply["fact_types"] if entry["id"] == "loan_has_term"]
    fact["rows"] = [{"values": {"loan": "L1", "term": "short"}, "quote": "The term is short or long"}]
    assert made.from_reply(made.write("rows.reply.json", reply), "rows").returncode == 0
    made.apply("rows")
    narrow = made.write("narrow.reply.json", {"document": "rules.md", "constraints": [
        {"host": "model", "basis": "text-cue", "constraint": {"type": "value", "object_type": "term", "allowed": ["short"]},
         "cue": "c", "quote": "A loan has a term", "rationale": "r"}]})
    result = made.from_reply(narrow, "narrow")
    assert result.returncode == 3 and "additive policy refuses" in result.stderr, result.stderr + result.stdout
    assert not (made.folder / "narrow.proposal.json").exists() and not (made.folder / "narrow.round.json").exists()


def test_v2_an_unlocated_sample_row_is_dropped_and_logged(tmp_path: Path) -> None:
    """Finding 2: the proposal holds the located rows only, each with its span, and it previews and applies."""
    made = _seeded(tmp_path)
    reply = _reply()
    (fact,) = [entry for entry in reply["fact_types"] if entry["id"] == "loan_has_term"]
    fact["rows"] = [{"values": {"loan": "L1", "term": "short"}, "quote": "The term is short or long"},
                    {"values": {"loan": "L2", "term": "long"}, "quote": "no such passage"}]
    result = made.from_reply(made.write("rows.reply.json", reply), "rows")
    assert result.returncode == 0, result.stderr
    assert {"kind": "rows", "id": "loan_has_term#1", "reason": "quote does not locate"} in json.loads(result.stdout)["host_drops"]
    made.apply("rows")
    (grown,) = [item for item in json.loads(made.model.read_text())["fact_types"] if item["id"] == "loan_has_term"]
    assert grown["sample_population"] == [{"loan": "L1", "term": "short"}]
    (located,) = grown["provenance"]["sample_spans"]
    text = (LENDING / "rules.md").read_text()
    assert located["row"] == 0 and text[located["span"]["start"]:located["span"]["end"]] == "The term is short or long"


def test_v3_an_included_element_is_known_to_the_translation(tmp_path: Path) -> None:
    """Finding 3: an element the root has by an include is reused, and a link or rule on it is dropped with its reason."""
    known = {"object_types": {"member"}, "fact_types": {"loan_by_member"}}
    model = {"object_types": [], "fact_types": [], "source": {"documents": []}}
    reply = from_reply.parse_reply({"document": "rules.md", "object_types": [
        {"id": "member", "name": "Member", "kind": "entity", "quote": "A member borrows books"}],
        "subtype_links": [{"subtype": "member", "supertype": "member", "quote": "A member borrows books"}],
        "constraints": [{"host": "loan_by_member", "basis": "text-cue", "constraint": {"type": "uniqueness", "roles": ["loan"]},
                         "cue": "c", "quote": "A loan has a term", "rationale": "r"}]})
    operations, log = from_reply.translate(model, reply, (LENDING / "rules.md").read_bytes(), known=known)
    assert [operation.operation_id for operation in operations] == ["declare-rules.md"]
    assert sorted((drop["kind"], drop["reason"]) for drop in log["host_drops"]) == [
        ("constraints", "the fact type belongs to an include"), ("object_types", "restates an existing element"),
        ("subtype_links", "the object type belongs to an include")]
    # Without the composed view the same reply would have added a second `member`.
    assert len(from_reply.translate(model, reply, (LENDING / "rules.md").read_bytes())[0]) == 2


def test_v4_a_library_rule_carries_its_entry(tmp_path: Path) -> None:
    made = _seeded(tmp_path)
    reply = _reply()
    reply["constraints"].append({"host": "loan_by_member", "basis": "library", "library_entry": "one borrower per loan",
                                 "constraint": {"type": "uniqueness", "roles": ["loan"]}, "cue": "one member",
                                 "quote": "Each loan is of one book by one member", "rationale": "A loan has one borrower."})
    result = made.from_reply(made.write("library.reply.json", reply), "library")
    assert result.returncode == 0, result.stderr
    made.apply("library")
    (fact,) = [item for item in json.loads(made.model.read_text())["fact_types"] if item["id"] == "loan_by_member"]
    (rule,) = fact["constraints"]
    assert rule["source"] == "common-sense" and rule["provenance"]["library_entry"] == "one borrower per loan"
    assert "rationale_world_fact" not in rule["provenance"] and len(rule["provenance"]["spans"]) == 1


def test_v5_a_rule_on_a_fact_type_that_is_not_there_is_dropped(tmp_path: Path) -> None:
    made = _seeded(tmp_path)
    reply = _reply()
    reply["constraints"].append({"host": "nowhere", "basis": "text-cue", "constraint": {"type": "uniqueness", "roles": ["x"]},
                                 "cue": "c", "quote": "A loan has a term", "rationale": "r"})
    result = made.from_reply(made.write("stray.reply.json", reply), "stray")
    assert result.returncode == 0, result.stderr
    assert {"kind": "constraints", "id": "nowhere#0", "reason": "names no fact type"} in json.loads(result.stdout)["host_drops"]
    made.apply("stray")


def test_v9_an_output_path_never_names_an_input_or_the_other_output(tmp_path: Path) -> None:
    made = _seeded(tmp_path)
    reply = made.write("own.reply.json", _reply())
    before = {path: path.read_bytes() for path in (reply, made.model, made.document("rules.md"))}
    common = ["evolve", "from-reply", made.model, reply, "--document", made.document("rules.md"), "--proposal-id", "own",
              "--actor", "a", "--at", oq_run.AT]
    for out, log in ((reply, None), (made.model, None), (made.document("rules.md"), None),
                     (made.folder / "same.json", made.folder / "same.json"), (made.folder / "p.json", reply)):
        result = run(*common, "--out", out, *(["--round-file", log] if log else []), cwd=made.folder)
        assert result.returncode == 3 and "output path" in result.stderr, result.stderr
    assert {path: path.read_bytes() for path in before} == before and not (made.folder / "same.json").exists()
    # The run's checkpoint does not write over the record, the model, a document or an input either.
    grown = oq_run.lending_run(tmp_path / "grown")
    kept = {path: path.read_bytes() for path in (grown.record, grown.model, grown.document("rules.md"))}
    for out in kept:
        result = run("ontology", "run", "checkpoint", grown.record, "--out", out, cwd=grown.folder)
        assert result.returncode == 3 and "--out names" in result.stderr, result.stderr
    assert {path: path.read_bytes() for path in kept} == kept


def test_v27_every_search_for_a_quote_is_a_step() -> None:
    budget = [2]
    assert from_reply.locate("a loan x", "x", budget=budget) == (7, 8) and budget == [0]   # found, then not found again
    with pytest.raises(from_reply.ReplyError, match="more than"):
        from_reply.locate("a loan x", "x", budget=budget)
    far = [from_reply.MAX_LOCATE_STEPS]
    text = "a" * 2000 + "x"
    assert from_reply.locate(text, "a", 1999, budget=far) == (1999, 2000) and far == [from_reply.MAX_LOCATE_STEPS - 2000]


def test_v6_an_applied_round_is_tied_to_the_model_by_its_proposal(tmp_path: Path) -> None:
    made = oq_run.lending_run(tmp_path)
    assert made.from_reply(LENDING / "fees.reply.json", "fees").returncode == 0
    # Not applied yet: the model is not the one the proposal makes.
    early = made.record_round(LENDING / "fees.reply.json", "fees")
    assert early.returncode == 3 and "not the one the proposal makes" in early.stderr
    made.apply("fees")
    bare = made.record_round(LENDING / "fees.reply.json", "fees", proposal=False)
    assert bare.returncode == 3 and "--proposal" in bare.stderr
    other = made.record_round(LENDING / "fees.reply.json", "fees-2", "--proposal", made.folder / "fees.proposal.json",
                              round_file=False, proposal=False)
    assert other.returncode == 3 and "not the round" in other.stderr
    # A change no proposal made is never recorded as the round's.
    applied = made.model.read_bytes()
    made.model.write_bytes(applied + b"\n")
    moved = made.record_round(LENDING / "fees.reply.json", "fees")
    assert moved.returncode == 3 and len(json.loads(made.record.read_text())["rounds"]) == 1
    made.model.write_bytes(applied)
    assert made.record_round(LENDING / "fees.reply.json", "fees").returncode == 0
    assert json.loads(made.record.read_text())["rounds"][1]["model_sha256"] == hashlib.sha256(applied).hexdigest()


def test_v8_a_packet_that_cannot_be_written_records_no_review(tmp_path: Path) -> None:
    made = oq_run.lending_run(tmp_path, needs=False, interval=1)
    resolutions = _resolved(made)
    keeps = made.keep_families()
    before = made.record.read_bytes()
    failed = run("ontology", "run", "checkpoint", made.record, "--out", made.folder / "missing" / "p.json",
                 "--resolutions", resolutions, "--keeps", keeps, "--record-review", cwd=made.folder)
    assert failed.returncode in (66, 74), failed.stderr
    assert made.record.read_bytes() == before and made.status()["next"] == "review"
    code, summary, _packet = made.checkpoint("--resolutions", resolutions, "--keeps", keeps, "--record-review")
    assert (code, summary["held"]) == (0, False) and len(json.loads(made.record.read_text())["checkpoints"]) == 1


def test_v10_a_symbolic_link_on_the_way_to_a_file_is_refused(tmp_path: Path, lending: Run) -> None:
    shutil.copytree(lending.folder, tmp_path / "run")
    (tmp_path / "run" / "spec").rename(tmp_path / "elsewhere")
    os.symlink(tmp_path / "elsewhere", tmp_path / "run" / "spec")
    # A round reads its document, and refuses the link on the way to it.
    result = run("ontology", "run", "round", tmp_path / "run" / "run.json", "--reply", LENDING / "fees-gap.reply.json",
                 "--round", "fees")
    assert result.returncode == 3 and "symbolic link" in result.stderr, result.stderr
    started = run("ontology", "run", "init", tmp_path / "run" / "new.json", "--model", tmp_path / "run" / "model.orm.yaml",
                  "--document", tmp_path / "run" / "spec" / "rules.md")
    assert started.returncode == 3 and "symbolic link" in started.stderr and not (tmp_path / "run" / "new.json").exists()


def test_v11_the_record_is_never_written_larger_than_its_reader_takes(tmp_path: Path) -> None:
    with pytest.raises(runrecord.RunError, match="would exceed"):
        runrecord._write(tmp_path / "run.json", b"x" * (runrecord.MAX_BYTES + 1), None)
    assert not (tmp_path / "run.json").exists()


def test_v12_a_reviewed_imbalance_is_due_again_once_it_has_gone_and_come_back(tmp_path: Path) -> None:
    """Finding 12: entity types outnumber fact types, are reviewed, are outnumbered, and outnumber again."""
    texts = ["An alpha meets a beta.", "An alpha greets a beta. An alpha warns a beta.", "A gamma. A delta. An epsilon."]
    documents = []
    for number, text in enumerate(texts, 1):
        documents.append(tmp_path / f"d{number}.md")
        documents[-1].write_text(text)
    made = Run(tmp_path / "run", documents, seed=oq_run.seed_text("urn:example:imbalance", documents[0]), interval=50)

    def entity(name: str, quote: str) -> list[dict[str, Any]]:
        return [{"id": name, "name": name.title(), "kind": "entity", "reference": {"mode": "popular", "value_type": name + "_id"},
                 "quote": quote},
                {"id": name + "_id", "name": name.title() + "Id", "kind": "value", "primitive": "String", "quote": quote}]

    def fact(verb: str, quote: str) -> dict[str, Any]:
        return {"id": f"alpha_{verb}_beta", "reading": "{Alpha} " + verb + " {Beta}", "quote": quote,
                "roles": [{"object_type": "alpha", "role_name": "alpha"}, {"object_type": "beta", "role_name": "beta"}]}

    first = made.write("one.reply.json", {"document": "d1.md", "object_types": entity("alpha", "An alpha") + entity("beta", "a beta"),
                                          "fact_types": [fact("meets", "An alpha meets a beta")]})
    made.grow(first, "one")
    assert made.status()["due"] == ["excess-entities"]
    record = json.loads(made.record.read_text())
    assert record["rounds"][0]["excess_entities"] is True
    record["checkpoints"].append({"documents_reviewed": 1, "model_sha256": case.sha256_file(made.model), "excess_entities": True})
    made.record.write_text(json.dumps(record))
    assert made.status()["due"] == []
    second = made.write("two.reply.json", {"document": "d2.md", "fact_types": [
        fact("greets", "An alpha greets a beta"), fact("warns", "An alpha warns a beta")]})
    made.grow(second, "two")
    assert (made.status()["signals"]["excess_entities"], made.status()["due"]) == (False, ["shared-role-players"])
    third = made.write("three.reply.json", {"document": "d3.md", "object_types": [
        *entity("gamma", "A gamma"), *entity("delta", "A delta"), *entity("epsilon", "An epsilon")]})
    made.grow(third, "three")
    after = made.status()
    assert after["signals"]["excess_entities"] is True and "excess-entities" in after["due"]


def test_v13_only_the_roots_own_decision_log_explains_a_change(tmp_path: Path) -> None:
    from gnd import decisions

    made = oq_run.lending_run(tmp_path)
    assert decisions.root_changes(made.model) == []
    _reviewed, log = decisions.reviewed_paths(made.model)
    os.symlink(made.model, log)
    with pytest.raises(decisions.DecisionsError, match="symbolic link"):
        decisions.root_changes(made.model)
    assert made.status()["next"] == "grow"   # a log that does not read explains nothing, and breaks nothing
    log.unlink()
    # A well-formed log of some other root: its checkpoints are not this root's.
    log.write_text(json.dumps({"format": "gnd-decision-log-v1", "checkpoints": [
        {"checkpoint": 1, "root_before": case.sha256_file(made.model), "root_after": "1" * 64, "reviewed_sha256": "2" * 64,
         "decisions": []}]}))
    made.model.write_bytes(made.model.read_bytes() + b"\n")
    assert made.status()["next"] == "reconcile"


def test_p3_grow_again_after_rejection(tmp_path):
    from gnd import decisions
    from gnd.datafile import load_model_file
    from gnd.model_index import ModelIndex

    made = oq_run.lending_run(tmp_path)
    root = made.model
    reviewed, log = decisions.reviewed_paths(root)

    def decide(entry):
        request = made.write("request.json", {"format": "gnd-decisions-v1", "root_sha256": case.sha256_file(root),
                                               "decisions": [entry]})
        result = run("ontology", "run", "decide", root, "--decisions", request, cwd=made.folder)
        assert result.returncode == 0, result.stderr

    decide({"decision": "confirm", "rule": {"type": "uniqueness"}, "modality": "alethic"})
    original = reviewed.read_bytes()
    pin = json.loads(root.read_bytes())["includes"]
    assert pin == [{"id": "confirmed", "path": reviewed.name, "sha256": hashlib.sha256(original).hexdigest()}]
    (proposal,) = decisions.pending_rules(root)
    decide({"decision": "reject", "proposal": proposal["proposal"], "reason": "list may grow"})
    logged = log.read_bytes()
    assert [row["decisions"][0]["decision"] for row in json.loads(logged)["checkpoints"]] == ["confirm", "reject"]
    assert json.loads(logged)["checkpoints"][1]["decisions"] == [
        {key: proposal[key] for key in ("proposal", "host", "rule")} | {"decision": "reject", "reason": "list may grow"}]
    assert not decisions.proposal_ids(root) and not json.loads(root.read_bytes()).get("rejected_proposals")
    reply = _reply()
    reply["fact_types"].append({"id": "loan_for_branch", "reading": "{Loan} is for {Branch}",
                                "roles": [{"role_name": name, "object_type": name} for name in ("loan", "branch")],
                                "quote": "A loan of a book by a member is recorded at a branch"})
    result = made.from_reply(made.write("repeat.reply.json", reply), "again")
    assert result.returncode == 0, result.stderr
    dropped = [(row["kind"], row["id"]) for row in json.loads(result.stdout)["host_drops"]]
    for key, name in (("object_types", "book"), ("object_types", "loan"), ("fact_types", "loan_of_book")):
        assert dropped.count((key, name)) == 1
    made.apply("again")
    assert run("validate", root).returncode == 0
    index = ModelIndex.for_model(load_model_file(root))
    facts = [fact["id"] for fact in index.iter_fact_types()]
    assert facts.count("loan_for_branch") == facts.count("loan_of_book") == 1
    assert {"loan", "book"} <= index.object_types_by_id().keys()
    assert decisions.pending_rules(root) == [proposal]
    assert json.loads(root.read_bytes())["includes"] == pin
    assert (reviewed.read_bytes(), log.read_bytes()) == (original, logged)


def test_appended_rows_leave_pinned_and_unknown_facts_untouched():
    row = {"fact_type": "pinned", "values": {"item": 1}, "quote": "one"}
    reply = from_reply.parse_reply({"document": "page.txt", "appended_rows": [row, dict(row, fact_type="absent")]})
    ops, log = from_reply.translate({}, reply, b"one", known={"fact_types": {"pinned"}})
    assert [op.operation_id for op in ops] == ["declare-page.txt"]
    assert log["reused"]["fact_types"] == ["pinned"]
    assert [drop["reason"] for drop in log["host_drops"]] == ["the fact type belongs to an include", "names no fact type"]


def test_appended_rows_bind_the_document_even_when_previously_declared(tmp_path):
    made = _seeded(tmp_path)
    made.grow(LENDING / "rules.reply.json", "first")
    row = {"fact_type": "loan_has_term", "values": {"loan": "L1", "term": "short"},
           "quote": "The term is short or long"}
    reply = made.write("samples.json", {"document": "rules.md", "appended_rows": [
        row, row, dict(row, values={"loan": "L2", "term": "other"}),
        {"fact_type": "loan_of_book", "values": {"loan": "L1", "book": "B1"},
         "quote": "Each loan is of one book by one member"}]})
    result = made.from_reply(reply, "samples")
    assert result.returncode == 0, result.stderr
    proposal = made.folder / "samples.proposal.json"
    built = json.loads(proposal.read_text())
    assert [op["kind"] for op in built["operations"]] == ["modify", "modify"]
    drops = json.loads(result.stdout)["host_drops"]
    assert [d["id"] for d in drops] == ["loan_has_term#1", "loan_has_term#2"]
    assert "value" in drops[1]["reason"]
    doc = made.document("rules.md")
    assert built["sample_document"] == {"path": "spec/rules.md", "sha256": case.sha256_file(doc)}
    before = made.model.read_bytes()
    preview = made.folder / "preview.json"
    common = [made.model, proposal, "--workspace", made.folder, "--records", made.folder / "records"]
    assert run("evolve", "preview", *common, "--out", preview, cwd=made.folder).returncode != 0
    common += ["--policy", "additive"]
    checked = run("evolve", "preview", *common, "--out", preview, cwd=made.folder)
    assert checked.returncode == 0, checked.stderr
    doc.write_text(doc.read_text() + " changed")
    apply = run("evolve", "apply", *common, "--preview", preview, cwd=made.folder)
    assert apply.returncode != 0 and "document has changed" in apply.stderr
    assert made.model.read_bytes() == before


def test_unrelated_drop_keeps_jointly_supported_appends(tmp_path):
    made = _seeded(tmp_path)
    rules = _reply()
    quote = "Each loan is of one book by one member"
    rules["constraints"].append({
        "host": "model", "basis": "text-cue", "quote": quote, "cue": quote, "rationale": quote,
        "constraint": {"type": "subset",
                       "subset_role_seq": [{"fact_type": "loan_of_book", "role": "loan"}],
                       "superset_role_seq": [{"fact_type": "loan_by_member", "role": "loan"}]},
    })
    made.grow(made.write("first.json", rules), "first")
    reply = made.write("later.json", {"document": "rules.md", "appended_rows": [
        {"fact_type": "loan_of_book", "values": {"loan": "L1", "book": "B1"}, "quote": quote},
        {"fact_type": "loan_has_term", "values": {"loan": "L1", "term": "unknown"}, "quote": "A loan has a term"},
        {"fact_type": "loan_by_member", "values": {"loan": "L1", "member": "M1"}, "quote": quote},
    ]})
    result = made.from_reply(reply, "later")
    assert result.returncode == 0, result.stderr
    assert [entry["id"] for entry in json.loads(result.stdout)["host_drops"]] == ["loan_has_term#1"]
    made.apply("later")


def _two_documents(tmp_path, rules=None):
    made = Run(tmp_path, [LENDING / "rules.md", LENDING / "fees.md"],
               seed=oq_run.seed_text("urn:example:lending", LENDING / "rules.md"))
    made.grow(made.write("first.json", rules or _reply()), "first")
    return made


def _observation(fact="loan_of_book", loan="L1", **roles):
    return {"fact_type": fact, "values": {"loan": loan, **roles}, "quote": "A late loan carries a fee"}


@pytest.mark.parametrize("rule, observations, rejected", [
    ("member-first", ["member", "book", "conflict"], {2: "uniqueness"}),
    ("book-first", ["book", "typo", "member"], {1: "invalid sample"}),
    ("book-first", ["book", "orphan", "member"], {1: "subset"}),
    ("book-first", ["book", "typo", "orphan", "member"], {1: "invalid sample", 2: "subset"}),
    ("book-first", ["book", "orphan", "other", "member"], {1: "subset", 2: "subset"}),
    ("book-first", ["member", "book", "orphan", "conflict"], {2: "subset", 3: "uniqueness"}),
    ("term-first", ["short", "term", "long", "book"], {1: "subset", 2: "subset"}),
    ("term-first", ["term", "short", "book", "long"], {0: "subset", 3: "subset"}),
    ("mandatory", ["book", "term", "term"], {1: "mandatory", 2: "distinct"}),
    ("mandatory", ["term", "long", "book"], {0: "mandatory", 1: "mandatory"}),
    ("book-first", ["member", "orphan", "orphan", "book"], {1: "subset", 2: "distinct"}),
    ("unique-term", ["unknown", "short"], {0: "value"}),
    ("unique-term", ["short", "unknown"], {1: "value"}),
    ("unique-term", ["unknown", "short", "short"], {0: "value", 2: "distinct"}),
    ("mandatory", ["book", "term"], {1: "mandatory"}),
    ("mandatory", ["term", "book"], {0: "mandatory"}),
    ("mandatory", ["term"], {0: "mandatory"}),
])
def test_append_retains_supported_rows(tmp_path, rule, observations, rejected):
    rules = _reply()
    quote = "Each loan is of one book by one member"
    entry = {"host": "model", "basis": "text-cue", "quote": quote, "cue": quote, "rationale": quote}
    if rule == "mandatory":
        entry.update(host="loan_of_book", constraint={"type": "mandatory", "role": "loan"})
    elif rule == "unique-term":
        entry.update(host="loan_has_term", constraint={"type": "uniqueness", "roles": ["loan"]})
    else:
        pair = ["loan_of_book", "loan_by_member"]
        if rule == "term-first":
            pair = ["loan_has_term", "loan_of_book"]
        if rule == "member-first":
            pair.reverse()
        entry["constraint"] = {"type": "subset", "subset_role_seq": [{"fact_type": pair[0], "role": "loan"}],
                               "superset_role_seq": [{"fact_type": pair[1], "role": "loan"}]}
    rules["constraints"].append(entry)
    made = _two_documents(tmp_path, rules)
    examples = {"short": _observation("loan_has_term", term="short"),
                "long": _observation("loan_has_term", "L9", term="long"),
                "unknown": _observation("loan_has_term", term="unknown"),
                "other": _observation(loan="L8", book="B8"),
                "member": _observation("loan_by_member", member="M1"), "book": _observation(book="B1"),
                "conflict": _observation(book="B2"), "typo": _observation("loan_has_term", trem="short"),
                "orphan": _observation(loan="L9", book="B9"), "term": _observation("loan_has_term", "L9", term="short")}
    rows = [examples[name] for name in observations]
    made.grow(made.write("later.json", {"document": "fees.md", "appended_rows": rows}), "later")
    drops = made.reports["later"]["host_drops"]
    assert [d["id"] for d in drops] == [f"{rows[i]['fact_type']}#{i}" for i in rejected]
    for reason, drop in zip(rejected.values(), drops, strict=True):
        assert reason in drop["reason"]
    for fact in json.loads(made.model.read_text())["fact_types"]:
        assert fact.get("sample_population", []) == [
            row["values"] for i, row in enumerate(rows) if i not in rejected and row["fact_type"] == fact["id"]]


def test_append_unused_object_constraint_keeps_whole_batch(tmp_path, monkeypatch):
    from gnd.evolve import population_check

    made = _two_documents(tmp_path)
    rows = [_observation("loan_has_term", f"L{i}", term="short") for i in range(50)]
    quote = rows[0]["quote"]
    reply = made.write("later.json", {
        "document": "fees.md", "appended_rows": rows,
        "object_types": [{"id": "fee_status", "name": "FeeStatus", "kind": "value", "primitive": "String",
                          "quote": quote}],
        "constraints": [{"host": "model", "basis": "text-cue", "quote": quote, "cue": quote, "rationale": quote,
                         "constraint": {"type": "value", "object_type": "fee_status", "allowed": ["due", "waived"]}}],
    })
    calls = []
    original = population_check.sample_append_outcomes

    def counted(*args, **kwargs):
        calls.append(1)
        return original(*args, **kwargs)

    monkeypatch.setattr(population_check, "sample_append_outcomes", counted)
    result = made.from_reply(reply, "later")
    assert result.returncode == 0, result.stderr
    assert 1 <= len(calls) <= 2
    assert not json.loads(result.stdout)["host_drops"]
    made.apply("later")
    assert made.record_round(reply, "later").returncode == 0


def test_append_only_drops_keeps_diagnostics(tmp_path):
    made = _two_documents(tmp_path)
    reply = made.write("later.json", {"document": "rules.md", "appended_rows": [_observation(book="B1")]})
    result = made.from_reply(reply, "later")
    assert result.returncode == 3 and "quote does not locate" in result.stderr
    assert not (made.folder / "later.proposal.json").exists()
    assert json.loads((made.folder / "later.round.json").read_text())["host_drops"][0]["id"] == "loan_of_book#0"


def test_append_maximum_fact_id_round_trips(tmp_path):
    rules = _reply()
    name = "m" * 256
    next(f for f in rules["fact_types"] if f["id"] == "loan_by_member")["id"] = name
    made = _two_documents(tmp_path, rules)
    rows = [_observation(book="B1"), dict(_observation(name, member="M1"), quote="absent")]
    made.grow(made.write("later.json", {"document": "fees.md", "appended_rows": rows}), "later")
    drop, = made.reports["later"]["host_drops"]
    assert name in drop["reason"] and drop["id"] == "appended_rows[1]"


def test_append_oversize_round_stops_before_proposal(tmp_path):
    made = _two_documents(tmp_path)
    rows = [_observation(book="B1")] + [_observation("m" * 240, member="M1")] * 4095
    result = made.from_reply(made.write("later.json", {"document": "fees.md", "appended_rows": rows}), "later")
    assert result.returncode == 3 and "exceeds" in result.stderr
    assert not (made.folder / "later.proposal.json").exists()
    assert not (made.folder / "later.round.json").exists()


@pytest.mark.parametrize("alias", [False, True])
def test_append_binds_registered_document_bytes(tmp_path, alias):
    made = _two_documents(tmp_path)
    if alias:
        parent = tmp_path.parent / (tmp_path.name + "-alias")
        parent.symlink_to(made.folder, target_is_directory=True)
        doc = parent / "spec/fees.md"
    else:
        doc = made.folder / "drafts/fees.md"
        doc.parent.mkdir()
        doc.write_text("A late loan carries a fee in the draft.")
    reply = made.write("later.json", {"document": "fees.md", "appended_rows": [_observation(book="B1")]})
    proposal = made.folder / "later.proposal.json"
    result = run("evolve", "from-reply", made.model, reply, "--document", doc, "--proposal-id", "later",
                 "--actor", oq_run.ACTOR, "--at", oq_run.AT, "--out", proposal,
                 "--round-file", made.folder / "later.round.json", cwd=made.folder)
    assert result.returncode == 0, result.stderr
    made.apply("later")
    before = made.record.read_bytes()
    result = made.record_round(reply, "later")
    if alias:
        assert result.returncode == 0, result.stderr
    else:
        assert result.returncode == 3 and "sample document" in result.stderr
        assert made.record.read_bytes() == before
        built = json.loads(proposal.read_text())
        built["sample_document"]["sha256"] = case.sha256_file(made.document("fees.md"))
        proposal.write_text(json.dumps(built))
        assert made.record_round(reply, "later").returncode == 3
        del built["sample_document"]
        proposal.write_text(json.dumps(built))
        assert made.record_round(reply, "later").returncode == 3
        assert made.record.read_bytes() == before


def _preference():
    return {"id": "member_prefers_term", "reading": "{Member} prefers {Term}", "quote": "A loan has a term",
            "roles": [{"role_name": name, "object_type": name} for name in ("member", "term")]}


def test_append_value_rule_on_shared_type_only_needs_observed_values(tmp_path):
    rules = _reply()
    rules["fact_types"].append(_preference())
    made = _two_documents(tmp_path, rules)
    rows = [_observation("loan_has_term", term="short"), _observation("loan_has_term", term="unknown")]
    made.grow(made.write("later.json", {"document": "fees.md", "appended_rows": rows}), "later")
    drop, = made.reports["later"]["host_drops"]
    assert drop["id"] == "loan_has_term#1" and "value" in drop["reason"]
    term = next(f for f in json.loads(made.model.read_text())["fact_types"] if f["id"] == "loan_has_term")
    assert term["sample_population"] == [rows[0]["values"]]


def test_append_missing_subset_coverage_is_one_batch(tmp_path, monkeypatch):
    from gnd.evolve import population_check

    rules = _reply()
    quote = "Each loan is of one book by one member"
    rules["constraints"].append({
        "host": "model", "basis": "text-cue", "quote": quote, "cue": quote, "rationale": quote,
        "constraint": {"type": "subset",
                       "subset_role_seq": [{"fact_type": "loan_of_book", "role": "loan"}],
                       "superset_role_seq": [{"fact_type": "loan_by_member", "role": "loan"}]},
    })
    made = _two_documents(tmp_path, rules)
    rows = [_observation(loan=f"L{i}", book=f"B{i}") for i in range(50)]
    rows.insert(11, _observation("loan_has_term", term="short"))
    calls = []
    original = population_check.sample_append_outcomes

    def counted(*args, **kwargs):
        calls.append(1)
        return original(*args, **kwargs)

    monkeypatch.setattr(population_check, "sample_append_outcomes", counted)
    result = made.from_reply(made.write("later.json", {"document": "fees.md", "appended_rows": rows}), "later")
    assert result.returncode == 0, result.stderr
    assert 1 <= len(calls) <= 3
    drops = json.loads(result.stdout)["host_drops"]
    assert len(drops) == 50 and all("subset" in drop["reason"] for drop in drops)
    made.apply("later")
    term = next(f for f in json.loads(made.model.read_text())["fact_types"] if f["id"] == "loan_has_term")
    assert term["sample_population"] == [rows[11]["values"]]


def test_append_new_fact_and_constraint_long_drop_ids(tmp_path):
    made = _two_documents(tmp_path)
    name = "m" * 256
    missing = "n" * 256
    quote = "A late loan carries a fee"
    fact = dict(_preference(), id=name, quote=quote,
                rows=[{"values": {"member": "M1", "term": "short"}, "quote": "absent"}])
    constraint = {"host": missing, "basis": "text-cue", "quote": quote, "cue": quote, "rationale": quote,
                  "constraint": {"type": "mandatory", "role": "loan"}}
    made.grow(made.write("later.json", {"document": "fees.md", "fact_types": [fact],
                                       "constraints": [constraint]}), "later")
    row, rule = made.reports["later"]["host_drops"]
    assert name in row["reason"] and "quote does not locate" in row["reason"]
    assert missing in rule["reason"] and "names no fact type" in rule["reason"]
    assert any(f["id"] == name for f in json.loads(made.model.read_text())["fact_types"])


def test_append_reconsiders_alternatives_after_another_conflict(tmp_path):
    rules = _reply()
    quote = "Each loan is of one book by one member"
    for role in ("loan", "term"):
        rules["constraints"].append({
            "host": "loan_has_term", "basis": "text-cue", "quote": quote, "cue": quote, "rationale": quote,
            "constraint": {"type": "uniqueness", "roles": [role]},
        })
    made = _two_documents(tmp_path, rules)
    rows = [_observation("loan_has_term", "L0", term="short"), _observation("loan_has_term", term="short"),
            _observation("loan_has_term", term="long")]
    made.grow(made.write("later.json", {"document": "fees.md", "appended_rows": rows}), "later")
    drop, = made.reports["later"]["host_drops"]
    assert drop["id"] == "loan_has_term#1" and "uniqueness" in drop["reason"]
    term = next(f for f in json.loads(made.model.read_text())["fact_types"] if f["id"] == "loan_has_term")
    assert term["sample_population"] == [rows[i]["values"] for i in (0, 2)]


@pytest.mark.parametrize("rule", ["exclusion", "exclusive-or", "frequency", "dependent", "decimal", "disjoint"])
def test_append_related_observations_and_typed_witnesses(tmp_path, rule):
    rules = _reply()
    quote = "Each loan is of one book by one member"
    book, member, term = "loan_of_book", "loan_by_member", "loan_has_term"

    def constrain(host, family, **body):
        rules["constraints"].append({"host": host, "basis": "text-cue", "cue": quote,
                                     "quote": quote, "rationale": quote, "constraint": dict(type=family, **body)})

    def book_row(loan, title):
        return _observation(book, loan, book=title)

    def member_row(loan, person):
        return _observation(member, loan, member=person)

    def term_row(loan, value="short"):
        return _observation(term, loan, term=value)

    a, b = [{"fact_type": book, "role": "loan"}], [{"fact_type": member, "role": "loan"}]
    if rule == "exclusion":
        constrain("model", rule, role_seq_a=a, role_seq_b=b)
        rows = [book_row("L1", "B1"), book_row("L2", "B2"), member_row("L2", "M2")]
        rejected = [1]
    elif rule == "exclusive-or":
        for old in [book_row("L5", "B5"), member_row("L6", "M6")]:
            fact = next(f for f in rules["fact_types"] if f["id"] == old["fact_type"])
            fact["rows"] = [{"values": old["values"], "quote": quote}]
        constrain("model", rule, role_seqs=[a, b])
        rows = [term_row("L1"), term_row("L9"), term_row("L9", "long"), book_row("L1", "B1")]
        rejected = [1, 2]
    elif rule == "frequency":
        constrain(member, rule, scope="internal", roles=["loan"], bound={"min": 3})
        rows = [member_row("L9", "M1"), member_row("L1", "M1"), member_row("L9", "M2"),
                member_row("L1", "M2"), member_row("L1", "M3")]
        rejected = [0, 2]
    elif rule == "dependent":
        constrain(book, "uniqueness", roles=["book"])
        constrain(book, "mandatory", role="loan")
        rows = [book_row("L0", "B1"), book_row("L1", "B1"), book_row("L1", "B2"), term_row("L1")]
        rejected = [1]
    else:
        next(o for o in rules["object_types"] if o["id"] == "loan_ref")["primitive"] = "Decimal"
        if rule == "decimal":
            constrain(book, "mandatory", role="loan")
            rows = [term_row("1.00"), term_row("9.00"), term_row("9.00", "long"), book_row("1.00", "B1")]
            rejected = [1, 2]
        else:
            rows = [book_row("1.00", "B1"), dict(book_row("1.0", "B1"), quote="A fee is an amount"),
                    book_row("1", "B1")]
            rejected = [2]

    made = _two_documents(tmp_path, rules)
    before = {f["id"]: f.get("sample_population", []) for f in json.loads(made.model.read_text())["fact_types"]}
    made.grow(made.write("later.json", {"document": "fees.md", "appended_rows": rows}), "later")
    drops = made.reports["later"]["host_drops"]
    assert [d["id"] for d in drops] == [f"{rows[i]['fact_type']}#{i}" for i in rejected]
    for fact in json.loads(made.model.read_text())["fact_types"]:
        expected = before[fact["id"]] + [row["values"] for i, row in enumerate(rows)
                                        if i not in rejected and row["fact_type"] == fact["id"]]
        assert fact.get("sample_population", []) == expected


@pytest.mark.parametrize("append", [False, True])
def test_append_checks_rows_of_new_facts_in_same_reply(tmp_path, append):
    made = _two_documents(tmp_path)
    row = _observation("loan_has_term", term="short")
    quote = row["quote"]
    fact = dict(_preference(), quote=quote, rows=[
        {"values": {"member": "M1", "term": "unknown"}, "quote": quote},
        {"values": {"member": "M2", "term": "long"}, "quote": quote}])
    made.grow(made.write("later.json", {"document": "fees.md", "fact_types": [fact],
                                       "appended_rows": [row] if append else []}), "later")
    drop, = made.reports["later"]["host_drops"]
    assert drop["kind"] == "rows" and drop["id"] == "member_prefers_term#0"
    facts = {f["id"]: f for f in json.loads(made.model.read_text())["fact_types"]}
    assert facts["loan_has_term"].get("sample_population", []) == ([row["values"]] if append else [])
    assert facts["member_prefers_term"]["sample_population"] == [fact["rows"][1]["values"]]
    assert facts["member_prefers_term"]["provenance"]["sample_spans"][0]["row"] == 0


@pytest.mark.parametrize("fact, values, reason", [
    ("loan_has_term", {"trem": "short"}, "role mismatch"),
    ("loan_due_on", {"due_date": "31/12/2025"}, "wrong value type"),
])
def test_append_wire_errors_are_collected_together(tmp_path, monkeypatch, fact, values, reason):
    from gnd.evolve import population_check

    made = _two_documents(tmp_path)
    rows = [_observation(fact, f"L{i}", **values) for i in range(200)]
    rows.insert(17, _observation("loan_has_term", term="short"))
    calls = []
    original = population_check.sample_append_outcomes

    def counted(*args, **kwargs):
        calls.append(1)
        return original(*args, **kwargs)

    monkeypatch.setattr(population_check, "sample_append_outcomes", counted)
    result = made.from_reply(made.write("later.json", {"document": "fees.md", "appended_rows": rows}), "later")
    assert result.returncode == 0, result.stderr
    assert 1 <= len(calls) <= 3
    drops = json.loads(result.stdout)["host_drops"]
    assert len(drops) == 200 and all(reason in d["reason"] for d in drops)
    assert "loan_has_term#17" not in {d["id"] for d in drops}


@pytest.mark.parametrize("quote", [None, "absent", "A late loan carries a fee"])
def test_append_does_not_change_declaration_coverage(tmp_path, quote):
    made = _two_documents(tmp_path)
    cue = "A late loan carries a fee"
    row = {"values": {"member": "M1", "term": "short"}, "quote": cue}
    subset = {"type": "subset", "subset_role_seq": [{"fact_type": "member_prefers_term", "role": "member"}],
              "superset_role_seq": [{"fact_type": "loan_by_member", "role": "member"}]}
    reply = {"document": "fees.md", "fact_types": [dict(_preference(), quote=cue, rows=[row])],
             "constraints": [{"host": "model", "basis": "text-cue", "cue": cue, "quote": cue,
                              "rationale": cue, "constraint": subset}]}
    if quote:
        reply["appended_rows"] = [dict(_observation("loan_has_term", term="short"), quote=quote)]
    made.grow(made.write("later.json", reply), "later")
    facts = {f["id"]: f for f in json.loads(made.model.read_text())["fact_types"]}
    assert facts["member_prefers_term"]["sample_population"] == [row["values"]]
    assert [d["kind"] for d in made.reports["later"]["host_drops"]] == (
        ["appended_rows"] if quote == "absent" else [])


def _sample_rule(rules, host, family, **fields):
    cue = "Each loan is of one book by one member"
    rules["constraints"].append({"host": host, "basis": "text-cue", "cue": cue, "quote": cue,
                                 "rationale": cue, "constraint": dict(type=family, **fields)})


@pytest.mark.parametrize("reverse", [False, True])
def test_append_keeps_mutually_required_rows(tmp_path, reverse):
    rules = _reply()
    _sample_rule(rules, "loan_of_book", "uniqueness", roles=["book"])
    for name in ("loan_of_book", "loan_by_member"):
        _sample_rule(rules, name, "mandatory", role="loan")
    made = _two_documents(tmp_path, rules)
    rows = [_observation(loan="L0", book="B1"), _observation("loan_by_member", "L0", member="M0"),
            _observation(book="B1"), _observation(book="B2"), _observation("loan_by_member", member="M1")]
    if reverse:
        rows.reverse()
        # Valid observations outside the conflict must not consume the search budget.
        rows.extend(_observation(loan=f"L{i}", book=f"B{i}") for i in range(3, 153))
        rows.extend(_observation("loan_by_member", f"L{i}", member=f"M{i}") for i in range(3, 153))
    made.grow(made.write("later.json", {"document": "fees.md", "appended_rows": rows}), "later")
    drop, = made.reports["later"]["host_drops"]
    assert drop["id"] == "loan_of_book#2" and "uniqueness" in drop["reason"]
    facts = {f["id"]: f for f in json.loads(made.model.read_text())["fact_types"]}
    for name in ("loan_of_book", "loan_by_member"):
        assert facts[name]["sample_population"] == [
            r["values"] for i, r in enumerate(rows) if i != 2 and r["fact_type"] == name]


@pytest.mark.parametrize("roles", [["member", "book"], ["book", "member"]])
def test_append_frequency_uses_complete_projection(tmp_path, roles):
    rules = _reply()
    name = "member_borrowed_book_at_branch"
    _sample_rule(rules, name, "frequency", scope="internal", roles=roles, bound={"min": 3})
    made = _two_documents(tmp_path, rules)
    rows = [{"fact_type": name, "values": {"member": member, "book": book, "branch": branch},
             "quote": "A late loan carries a fee"}
            for branch in ("H1", "H2", "H3")
            for member, book in (("M1", "B2"), ("M1", "B1"), ("M2", "B1"), ("M2", "B2"))
            if branch != "H3" or (member, book) in {("M1", "B1"), ("M2", "B2")}]
    made.grow(made.write("later.json", {"document": "fees.md", "appended_rows": rows}), "later")
    assert [d["id"] for d in made.reports["later"]["host_drops"]] == [f"{name}#{i}" for i in (0, 2, 4, 6)]
    fact = next(f for f in json.loads(made.model.read_text())["fact_types"] if f["id"] == name)
    assert fact["sample_population"] == [rows[i]["values"] for i in (1, 3, 5, 7, 8, 9)]


def test_append_reports_historical_witness(tmp_path):
    rules = _reply()
    _sample_rule(rules, "loan_of_book", "mandatory", role="loan")
    term = next(f for f in rules["fact_types"] if f["id"] == "loan_has_term")
    term["rows"] = [{"quote": "Each loan is of one book by one member", "values": {"loan": "L0", "term": "short"}}]
    made = _two_documents(tmp_path, rules)
    rows = [_observation(book="B1"), _observation("loan_has_term", term="short")]
    made.grow(made.write("later.json", {"document": "fees.md", "appended_rows": rows}), "later")
    drops = made.reports["later"]["host_drops"]
    assert len(drops) == 2
    assert all("mandatory" in d["reason"] and "existing samples" in d["reason"] for d in drops)


def test_append_search_matches_exhaustive_selection(monkeypatch):
    """Every possible gate on three observations, including non-monotone gates."""
    from gnd.evolve.population_check import SampleRefusal

    located = [(n, None) for n in range(3)]
    refusal = SampleRefusal("conflict")
    for admissible in range(1, 256, 2):  # Empty is always allowed.
        def gate(batch, admissible=admissible):
            kept = {n for n, _ in batch}
            mask = sum(1 << n for n in kept)
            return {} if admissible & (1 << mask) else {refusal: (kept, set(), kept, None)}

        subsets = [[item for item in located if mask & (1 << item[0])] for mask in range(8)]
        expected = min((batch for batch in subsets if not gate(batch)), key=lambda batch: (-len(batch), batch))
        assert from_reply._select_rows(located, gate)[0] == expected

    monkeypatch.setattr(from_reply, "MAX_SAMPLE_TRIALS", 2)
    with pytest.raises(from_reply.ReplyError, match="repair budget"):
        from_reply._select_rows(located, lambda batch: gate(batch, 1))


@pytest.mark.parametrize("append", [False, True])
def test_append_preserves_ambiguous_declaration_evidence(tmp_path, append):
    made = _two_documents(tmp_path)
    cue = "A late loan carries a fee"
    samples = [{"quote": cue, "values": {"member": "M1", "term": term}} for term in ("long", "short")]
    reply = {"document": "fees.md", "fact_types": [dict(_preference(), quote=cue, rows=samples)],
             "constraints": [{"host": "member_prefers_term", "basis": "rows", "quote": cue, "cue": cue, "rationale": cue,
                              "constraint": {"type": "uniqueness", "roles": ["member"]}}]}
    if append:
        reply["appended_rows"] = [_observation(book="B1")]
    made.grow(made.write("later.json", reply), "later")
    facts = {f["id"]: f for f in json.loads(made.model.read_text())["fact_types"]}
    assert facts["member_prefers_term"]["sample_population"] == [row["values"] for row in samples]
    assert not made.reports["later"]["host_drops"]


@pytest.mark.parametrize("kind", ["uniqueness", "overlap", "exclusion"])
def test_append_independent_conflicts_are_batched(tmp_path, kind, monkeypatch):
    rules = _reply()
    if kind == "uniqueness":
        _sample_rule(rules, "loan_by_member", kind, roles=["loan"])
    if kind == "exclusion":
        _sample_rule(rules, "model", kind, role_seq_a=[{"fact_type": "loan_of_book", "role": "loan"}],
                     role_seq_b=[{"fact_type": "loan_by_member", "role": "loan"}])
    made = _two_documents(tmp_path, rules)
    rows = []
    for i in range(16):
        book = _observation(loan=f"L{i}", book=f"B{i}")
        member = _observation("loan_by_member", f"L{i}", member=f"M{i}")
        if kind == "overlap":
            rows.extend([book, dict(book, quote=book["quote"] + ".")])
        elif kind == "exclusion":
            rows.extend([book, member])
        elif i % 2:
            rows.extend([book, _observation(loan=f"L{i}", book="other")])
        else:
            rows.extend([member, _observation("loan_by_member", f"L{i}", member="other")])
    rows.extend(_observation(loan=f"L{i}", book=f"B{i}") for i in range(16, 166))
    monkeypatch.setattr(from_reply, "MAX_SAMPLE_TRIALS", 4)
    made.grow(made.write("later.json", {"document": "fees.md", "appended_rows": rows}), "later")
    dropped = list(range(1, 32, 2))
    if kind == "exclusion":
        dropped[-1] = 30  # Keep the last member to preserve coverage.
    assert [d["id"] for d in made.reports["later"]["host_drops"]] == [
        f"{rows[i]['fact_type']}#{i}" for i in dropped]


def test_append_existing_count_conflict_keeps_independent_fact(tmp_path):
    rules = _reply()
    book = next(f for f in rules["fact_types"] if f["id"] == "loan_of_book")
    book["rows"] = [{"values": {"loan": "L0", "book": title}, "quote": book["quote"]} for title in ("A", "B")]
    made = _two_documents(tmp_path, rules)
    rows = [_observation(loan=f"L{i}", book=f"B{i}") for i in range(1, 10)]
    rows.append(_observation("loan_has_term", term="short"))
    made.grow(made.write("later.json", {"document": "fees.md", "appended_rows": rows}), "later")
    drops = made.reports["later"]["host_drops"]
    assert len(drops) == 9 and all("existing samples" in d["reason"] for d in drops)
    facts = {f["id"]: f for f in json.loads(made.model.read_text())["fact_types"]}
    assert facts["loan_has_term"]["sample_population"] == [rows[-1]["values"]]


def test_append_reports_invalid_declaration_before_repair(tmp_path):
    made = _two_documents(tmp_path)
    cue = "A late loan carries a fee"
    samples = [{"quote": cue, "values": {"member": f"M{i}", "term": "short"}} for i in range(8)]
    reply = {"document": "fees.md", "fact_types": [dict(_preference(), quote=cue, rows=samples)],
             "constraints": [{"host": "member_prefers_term", "basis": "text-cue", "quote": cue,
                              "cue": cue, "rationale": cue, "constraint": {"type": "mandatory", "role": "absent"}}]}
    result = made.from_reply(made.write("later.json", reply), "later")
    assert result.returncode == 3 and "does not validate" in result.stderr and "absent" in result.stderr


def test_append_reference_restriction_applies_only_to_appends(tmp_path):
    made = _two_documents(tmp_path)
    model = json.loads(made.model.read_text())
    population = made.write("reference.json", {
        "population": {"model": made.model.name, "model_id": model["model_id"], "source": "tool-output",
                       "covers": ["loan_of_book"]},
        "facts": {"loan_of_book": [{"loan": "L0", "book": "B0"}]}})
    model["reference_populations"] = [{"id": "books", "path": population.name,
                                       "sha256": case.sha256_file(population), "fact_types": ["loan_of_book"]}]
    made.model.write_text(json.dumps(model))
    cue = "A late loan carries a fee"
    sample = {"quote": cue, "values": {"member": "M1", "term": "short"}}
    reply = {"document": "fees.md", "fact_types": [dict(_preference(), quote=cue, rows=[sample])],
             "appended_rows": [_observation(book="B1")]}
    result = made.from_reply(made.write("later.json", reply), "later")
    assert result.returncode == 0, result.stderr
    drop, = json.loads(result.stdout)["host_drops"]
    assert drop["kind"] == "appended_rows" and "reference populations" in drop["reason"]
    made.apply("later")
    facts = {f["id"]: f for f in json.loads(made.model.read_text())["fact_types"]}
    assert facts["member_prefers_term"]["sample_population"] == [sample["values"]]


@pytest.mark.parametrize("populated", [False, True])
def test_append_declaration_independent_of_unrelated_coverage(tmp_path, populated):
    rules = _reply()
    _sample_rule(rules, "loan_of_book", "mandatory", role="loan")
    if populated:
        book = next(f for f in rules["fact_types"] if f["id"] == "loan_of_book")
        book["rows"] = [{"values": {"loan": "L0", "book": "A"}, "quote": book["quote"]}]
    made = _two_documents(tmp_path, rules)
    cue = "A late loan carries a fee"
    sample = {"values": {"loan": "L9", "branch": "H1"}, "quote": cue}
    fact = {"id": "loan_overdue_at_branch", "reading": "{Loan} is overdue at {Branch}", "quote": cue,
            "roles": [{"role_name": role, "object_type": role} for role in ("loan", "branch")], "rows": [sample]}
    made.grow(made.write("later.json", {"document": "fees.md", "fact_types": [fact]}), "later")
    assert not made.reports["later"]["host_drops"]
    facts = {f["id"]: f for f in json.loads(made.model.read_text())["fact_types"]}
    assert facts[fact["id"]]["sample_population"] == [sample["values"]]
