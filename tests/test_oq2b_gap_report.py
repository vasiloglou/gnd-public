"""Unit U4 (phase OQ2b): the gap report, the held round and the rerun.

The gates read the regression case's ledger: the seven kinds on the grown
run, no uncleared item on the run of the repaired replies, the round held
for a specification gap and its rerun. The other tests use the made-up
lending library, so no rule of the report is fitted to the case.
"""

from __future__ import annotations

import json
import shutil
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from support import oq_regression as case
from support import oq_run
from support.oq_regression import (
    planning_guard,  # noqa: F401  (autouse: the planning folder is closed)
)
from support.oq_run import LENDING, Run, run

from gnd import decisions, gapreport

REPO = Path(__file__).resolve().parents[1]
HOME = REPO / "src/gnd/skills/gnd-ontology/references/run-format.md"
CONTRACT = REPO / "src/gnd/skills/gnd-model-evolve/references/evolution-contract.md"
REPAIRED_REPLIES = [case.GROWTH / "repaired" / f"round-{number:02d}.reply.json" for number in case.ROUNDS]
#: The ledger numbers its kinds; the report names them.
KIND = dict(zip(("1-unclosed-text-types", "2-name-keyed-entities", "3-unconstrained-fact-types",
                 "4-measures-named-in-fact-types", "5-figure-needs-without-measure", "6-open-questions",
                 "7-figures-without-document-link"), gapreport.KINDS, strict=True))


def _ledger() -> dict[str, Any]:
    return case.load_yaml(case.EXPECTED / "ledger.yaml")


def _input(name: str) -> dict[str, Any]:
    (row,) = [row for row in _ledger()["inputs"] if row["id"] == name]
    return row


def _items(report: dict[str, Any], kind: str) -> list[str]:
    return [item["item"] for item in report["kinds"][kind]["items"]]


@pytest.fixture(scope="module")
def grown(tmp_path_factory) -> Run:
    return oq_run.regression_run(tmp_path_factory.mktemp("grown"), [case.reply_path(n) for n in case.ROUNDS],
                                 needs_key="as_grown")


@pytest.fixture(scope="module")
def lending(tmp_path_factory) -> Run:
    return oq_run.lending_run(tmp_path_factory.mktemp("lending"), document_type="branch")


# --- G1: the seven kinds on the grown run ---

def test_g1_gate_each_kind_lists_the_ledgers_items(grown: Run) -> None:
    expected = _ledger()["counts"]["gap_report_grown"]
    code, report = grown.gap_report("--population", case.POPULATIONS / "retail-grown.pop.json")
    assert code == 1 and report["format"] == "gnd-gap-report-v1" and report["unchecked"] == []
    assert sorted(report["kinds"]) == sorted(gapreport.KINDS)
    for name, kind in KIND.items():
        section = report["kinds"][kind]
        assert (section["status"], section["count"]) == ("checked", expected[name]["count"]), name
        assert section["uncleared"] == section["count"]
    for name in ("1-unclosed-text-types", "3-unconstrained-fact-types", "4-measures-named-in-fact-types",
                 "5-figure-needs-without-measure", "7-figures-without-document-link"):
        assert sorted(_items(report, KIND[name])) == sorted(expected[name]["items"]), name
    entities = {item["item"]: item for item in report["kinds"]["name-keyed-entities"]["items"]}
    assert sorted(entities) == sorted(row["entity"] for row in expected["2-name-keyed-entities"]["items"])
    # T06: division with its collision facts, the Retail division of two firms; observation with none here.
    # The grown model has no rule on either fact type, so both of Retail's are listed: two firms, and the
    # observations of both.
    collisions = {collision["fact_type"]: collision for collision in entities["division"]["candidate_collisions"]}
    assert sorted(collisions) == ["division_of_firm", "observation_for_division"]
    collision = collisions["division_of_firm"]
    assert (collision["role"], collision["instance"], len(collision["partners"])) == ("division", "'Retail'", 2)
    assert entities["observation"]["candidate_collisions"] == []
    assert report["uncleared"] == sum(row["count"] for row in expected.values())
    # T02, T05, T12: the ledger's data rows for findings 2, 5 and 12.
    targets = {row["id"]: row for row in case.load_yaml(case.EXPECTED / "targets.yaml")["targets"]}
    assert _items(report, "constants-named-in-fact-types") == [targets["T02-measure-in-fact-type"]["subject"]]
    assert sorted(_items(report, "figures-without-document-link")) == sorted(targets["T05-document-link"]["subject"])
    assert sorted(entities) == sorted(targets["T06-name-keyed-entities"]["subject"])
    questions = report["kinds"]["open-questions"]["items"]
    assert len(questions) == 7 and {item["status"] for item in questions} == {"open"}
    assert [item["note"] for item in questions] == [row["text"] for row in _input("repaired-run-open-questions")["content"]]


def test_g2_gate_the_checkpoint_is_held_and_names_the_uncleared_items(grown: Run) -> None:
    twins = _ledger()["counts"]["gap_report_grown"]["3-unconstrained-fact-types"]["discriminating_pair"]
    code, summary, packet = grown.checkpoint()
    assert code == 1 and summary["held"] and packet["held"] and packet["gap_report"]["uncleared"] == summary["uncleared"]
    assert {f"unconstrained-fact-types: {name}" for name in twins} <= set(summary["uncleared_items"])
    assert len(summary["uncleared_items"]) == summary["uncleared"] == 37
    # The twin kept with a reason is cleared, and the one with no reason is not.
    reason = "a firm may trade under several names, and two firms may share one"
    assert reason in _input("unconstrained-twins")["content"]
    kept = grown.write("twins.json", {"format": "gnd-resolutions-v1", "kept": [
        {"kind": "unconstrained-fact-types", "item": "firm_has_trading_name", "reason": reason}]})
    code, summary, packet = grown.checkpoint("--resolutions", kept, name="twins.packet.json")
    by_item = {item["item"]: item for item in packet["gap_report"]["kinds"]["unconstrained-fact-types"]["items"]}
    assert by_item["firm_has_trading_name"] == {"item": "firm_has_trading_name", "cleared": True, "reason": reason}
    assert by_item["firm_has_former_name"] == {"item": "firm_has_former_name", "cleared": False}
    assert code == 1 and summary["uncleared"] == 36 and "unconstrained-fact-types: firm_has_trading_name" not in \
        summary["uncleared_items"]


def test_g3_the_report_command_and_the_packet_agree(grown: Run) -> None:
    code, report = grown.gap_report()
    _code, _summary, packet = grown.checkpoint(name="agree.packet.json")
    assert packet["gap_report"] == report and code == 1
    assert report["model_sha256"] == case.sha256_file(grown.model) == packet["model_sha256"]
    # Without a population the report says nothing of collisions.
    assert all("candidate_collisions" not in item for item in report["kinds"]["name-keyed-entities"]["items"])


# --- G4: the run of the repaired replies ---

MODALITY = {"value": "alethic", "mandatory": "deontic", "uniqueness": "alethic"}


def _repaired_resolutions() -> dict[str, Any]:
    """The ledger's resolutions in the report's format."""
    per_round: dict[int, int] = {}
    questions = []
    for row in _input("repaired-run-open-questions")["content"]:
        position = per_round.get(row["round"], 0)
        per_round[row["round"]] = position + 1
        questions.append({"round": f"round-{row['round']:02d}", "question": position, "status": row["status"],
                          "reason": row.get("resolved_by") or row["reason"]})
    return {"format": "gnd-resolutions-v1", "open_questions": questions, "kept": [
        {"kind": "unconstrained-fact-types", "item": "firm_has_trading_name",
         "reason": "a firm may trade under several names, and two firms may share one"},
        {"kind": "name-keyed-entities", "item": "document",
         "reason": "a document is told apart by its label within one corpus; the specification states no other key"}]}


@pytest.fixture(scope="module")
def repaired(tmp_path_factory) -> Run:
    """The repaired replies grown in order, then every proposed rule confirmed as the ledger says."""
    made = oq_run.regression_run(tmp_path_factory.mktemp("repaired"), REPAIRED_REPLIES, needs_key="repaired")
    pending = decisions.pending_rules(made.model)
    assert pending and {entry["rule"]["type"] for entry in pending} <= set(MODALITY)
    entries = [{"proposal": entry["proposal"], "decision": "confirm", "modality": MODALITY[entry["rule"]["type"]]}
               for entry in pending]
    made.write("decisions.json", {"format": "gnd-decisions-v1", "root_sha256": case.sha256_file(made.model),
                                  "decisions": entries})
    decided = run("ontology", "run", "decide", made.model, "--decisions", made.folder / "decisions.json")
    assert decided.returncode == 0, decided.stderr
    made.write("resolutions.json", _repaired_resolutions())
    # The families a reviewer keeps, each with the ledger's reason; the group ids are read from the finder.
    _code, _summary, packet = made.checkpoint("--resolutions", made.folder / "resolutions.json", name="before-keeps.json")
    groups = {tuple(group["members"]): group for group in packet["finder"]["groups"] if group["kind"] == "fact"}
    kept = _ledger()["counts"]["family_outcomes"]["repaired"]["kept"]
    made.write("keeps.json", {"format": "gnd-finder-keeps-v1", "keeps": [
        {"group_id": groups[tuple(row["members"])]["group_id"],
         "evidence_sha256": groups[tuple(row["members"])]["evidence_sha256"], "reason": row["reason"]} for row in kept]})
    return made


def test_g4_gate_the_repaired_run_has_no_uncleared_item(repaired: Run) -> None:
    expected = _ledger()["counts"]["gap_report_repaired"]
    resolutions = repaired.folder / "resolutions.json"
    code, report = repaired.gap_report("--resolutions", resolutions, "--population", case.POPULATIONS / "repaired.pop.json")
    assert (code, report["uncleared"], report["unchecked"], report["resolutions_without_item"]) == (0, expected["uncleared"], [], [])
    for kind in ("unclosed-text-types", "constants-named-in-fact-types", "needs-with-unused-constant",
                 "figures-without-document-link"):
        assert report["kinds"][kind]["items"] == [], kind
    kept = expected["3-unconstrained-fact-types"]
    section = report["kinds"]["unconstrained-fact-types"]
    assert _items(report, "unconstrained-fact-types") == kept["items"] and section["count"] == kept["count"]
    assert [item["cleared"] for item in section["items"]] == [True] * kept["cleared_with_reason"]
    # Not in OQ0's ledger: the repaired replies leave `document` keyed by a label no passage states.
    named = expected["2-name-keyed-entities"]
    assert _items(report, "name-keyed-entities") == named["items"]
    assert all(item["cleared"] and item["candidate_collisions"] == [] for item in report["kinds"]["name-keyed-entities"]["items"])
    questions = report["kinds"]["open-questions"]["items"]
    assert len(questions) == expected["6-open-questions"]["count"] == 7
    assert [(item["note"], item["status"]) for item in questions] == [
        (row["text"], row["status"]) for row in _input("repaired-run-open-questions")["content"]]
    assert {item["status"] for item in questions} == set(gapreport.QUESTION_STATUSES)
    # The model the replies grow has the repaired model's fact types.
    grown_ids = {fact["id"] for fact in json.loads(repaired.model.read_text())["fact_types"]}
    confirmed = json.loads(decisions.reviewed_paths(repaired.model)[0].read_text())
    assert grown_ids | {fact["id"] for fact in confirmed["fact_types"]} == {
        fact["id"] for fact in case.load_yaml(case.REPAIRED)["fact_types"]}


def test_g4_gate_the_repaired_checkpoint_exits_0_with_no_rule_pending(repaired: Run) -> None:
    code, summary, packet = repaired.checkpoint("--resolutions", repaired.folder / "resolutions.json",
                                                "--keeps", repaired.folder / "keeps.json")
    assert (code, summary["held"], summary["uncleared"], summary["pending_rules"]) == (0, False, 0, 0)
    assert packet["pending_rules"] == [] and packet["due"]["next"] == "review"
    # The decide changed the root between rounds; the run follows it through the decision log.
    status = repaired.status()
    assert status["model"]["sha256"] == status["model"]["recorded_sha256"] != status["rounds"][-1]["model_sha256"]


# --- G5, G6: the specification gap and the rerun ---

def _gap_reply(folder: Path) -> Path:
    """OQ0's gap-declaring reply, its declaration transcribed into the reply's own field."""
    reply = case.load_json(case.GROWTH / "round-04-gap.reply.json")
    (declaration,) = [entry for entry in reply["open_questions"] if entry["note"].startswith("SPECIFICATION GAP:")]
    reply["open_questions"].remove(declaration)
    reply["specification_gap"] = {"note": declaration["note"].removeprefix("SPECIFICATION GAP:").strip(),
                                  "quote": declaration["quote"]}
    path = folder / "round-04-gap.reply.json"
    path.write_text(json.dumps(reply), encoding="utf-8")
    return path


@pytest.fixture(scope="module")
def held(tmp_path_factory) -> Run:
    """Rounds 1 to 3, then round 4 held for the gap its reply declares."""
    made = oq_run.regression_run(tmp_path_factory.mktemp("held"), [case.reply_path(n) for n in (1, 2, 3)],
                                 needs_key="as_grown")
    shutil.copyfile(case.SPEC / "04-profit-attribution.md", made.document("04-profit-attribution.md"))
    record = json.loads(made.record.read_text())
    record["documents"].append({"id": "04-profit-attribution.md", "path": "spec/04-profit-attribution.md",
                                "sha256": case.sha256_file(case.SPEC / "04-profit-attribution.md"), "amends": None})
    made.record.write_text(json.dumps(record))
    return made


def test_g5_gate_the_gap_round_is_held_and_the_model_does_not_move(held: Run) -> None:
    before = case.sha256_file(held.model)
    reply = _gap_reply(held.folder)
    made = held.from_reply(reply, "round-04")
    report = json.loads(made.stdout)
    assert made.returncode == 0 and report["outcome"] == "held"
    assert report["specification_gap"]["note"].startswith("the measure profit attributable to owners")
    assert not (held.folder / "round-04.proposal.json").exists()
    # No fact type naming the measure is proposed, because nothing is.
    recorded = held.record_round(reply, "round-04")
    assert recorded.returncode == 0 and json.loads(recorded.stdout)["outcome"] == "held"
    status = held.status()  # T13-gap-held
    assert (status["next"], status["held_rounds"]) == ("review", ["round-04"])
    assert status["rounds"][-1]["outcome"] == "held" and status["rounds"][-1]["model_sha256"] == before
    assert case.sha256_file(held.model) == before == status["model"]["sha256"]
    assert status["documents_completed"] == 3
    # Nothing of the held document may be recorded as applied without a rerun of the hold.
    wrong = held.record_round(case.reply_path(4), "round-04b", "--rerun-of", "round-03", round_file=False)
    assert wrong.returncode == 3 and "held round" in wrong.stderr


def test_g6_gate_the_rerun_previews_applies_and_cites_the_amended_document(held: Run) -> None:
    assert held.status()["held_rounds"] == ["round-04"], "runs after the gap round is recorded"
    amended = case.SPEC / "01-measures-amended.md"
    shutil.copyfile(amended, held.document(amended.name))
    reply = case.GROWTH / "round-04-rerun.reply.json"
    made = held.from_reply(reply, "round-04-rerun")
    assert made.returncode == 0, made.stderr
    assert (held.folder / "round-04-rerun.proposal.json").read_bytes() == \
        (case.GROWTH / "round-04-rerun.proposal.json").read_bytes()
    held.apply("round-04-rerun")  # the preview exits 0 under the additive policy: T13-rerun-applies
    recorded = held.record_round(reply, "round-04-rerun", "--rerun-of", "round-04", "--amended-document",
                                 held.document(amended.name), "--amends", "01-measures.md")
    assert recorded.returncode == 0, recorded.stderr
    (listed,) = json.loads(held.model.read_text())["constraints"]
    assert listed["allowed"][-1] == "profit_attributable_to_owners" and len(listed["allowed"]) == 4
    assert {span["document_sha256"] for span in listed["provenance"]["spans"]} == {case.sha256_file(amended)}
    status = held.status()
    assert status["held_rounds"] == [] and status["rounds"][-1]["rerun_of"] == "round-04"
    assert [row["amends"] for row in status["documents"]] == [None, None, None, None, "01-measures.md"]
    # The held document has had no applied round: it is the run's next document once the review is done.
    assert [row["id"] for row in status["documents"] if not row["completed"]] == ["04-profit-attribution.md"]


def test_g6_the_policy_admits_spans_only_of_declared_documents(tmp_path: Path) -> None:
    """The same widening citing a document the model does not declare is refused by the policy itself (finding 13's rule)."""
    from gnd.datafile import load_model_file
    from gnd.discover import from_reply, output
    from gnd.evolve import policy
    from gnd.evolve.models import EvolutionProposal

    made = oq_run.lending_run(tmp_path)
    rows = dict(json.loads((LENDING / "rules.reply.json").read_text()), document="fees.md", object_types=[], constraints=[],
                open_questions=[])
    rows["fact_types"] = [{"id": "loan_has_grade", "reading": "{Loan} has grade {Term}", "quote": "A fee is an amount",
                           "roles": [{"object_type": "loan", "role_name": "loan"}, {"object_type": "term", "role_name": "term"}],
                           "rows": [{"values": {"loan": "L1", "term": "short"}, "quote": "A late loan carries a fee"}]}]
    made.grow(made.write("rows.reply.json", rows), "rows")   # `term` now has rows, and fees.md is declared
    other = made.folder / "spec" / "notes.md"
    other.write_text("The term is short, long or weekly.")
    widen = from_reply.parse_reply({"document": "notes.md", "constraints": [
        {"host": "model", "basis": "text-cue", "cue": "is short or long", "quote": "The term is short, long or weekly",
         "constraint": {"type": "value", "object_type": "term", "allowed": ["short", "long", "weekly"]},
         "rationale": "The text gives a closed list of two terms."}]})
    text = made.model.read_text()
    data = json.loads(text)
    built, _log = from_reply.build(text, data, widen, other.read_bytes(), proposal_id="widen", actor="a",
                                   origin="test", requested_at=datetime(2026, 12, 13, tzinfo=UTC))
    before = load_model_file(made.model)

    def issues(proposal: EvolutionProposal) -> list[tuple[str, str]]:
        populated = policy.effective_populated(before, proposal, populated_args=())
        return [(issue.cell, issue.detail) for issue in policy.additive_policy_issues(before, proposal, populated=populated)]

    assert [operation.operation_id for operation in built.operations] == ["declare-notes.md", "widen-model-0"]
    assert issues(built) == []
    # The same change without the declaration, as a consistent proposal: the candidate is rebuilt from its operations.
    operations = tuple(operation for operation in built.operations if operation.operation_id != "declare-notes.md")
    candidate = output.candidate_text(output.candidate_document(data, operations))
    undeclared = built.model_copy(update={
        "operations": operations, "candidate_model": type(built.candidate_model).from_text(candidate, media_type="application/yaml")})
    ((cell, detail),) = issues(undeclared)
    assert cell == "constraint.populated.modify" and "provenance.spans" in detail, detail
    (made.folder / "undeclared.proposal.json").write_text(from_reply.proposal_text(undeclared))
    common = ["--workspace", made.folder, "--records", made.folder / "records", "--policy", "additive"]
    refused = run("evolve", "preview", made.model, made.folder / "undeclared.proposal.json", *common,
                  "--out", made.folder / "undeclared.json", cwd=made.folder)
    assert refused.returncode != 0 and "provenance.spans" in refused.stdout + refused.stderr
    contract = CONTRACT.read_text(encoding="utf-8")
    assert "`provenance.spans`" in contract and "declares" in contract


# --- the report on another domain ---

def test_l1_lending_kinds(lending: Run) -> None:
    code, report = lending.gap_report()
    assert code == 1
    assert _items(report, "unclosed-text-types") == ["genre"]  # term has a list; card numbers and names are keys
    assert _items(report, "name-keyed-entities") == ["book", "loan"]  # member and branch have a passage for their key
    assert _items(report, "unconstrained-fact-types") == [
        "book_has_genre", "book_shelved_at_branch", "loan_by_member", "loan_due_on", "loan_has_term",
        "member_borrowed_book_at_branch", "member_registered_at_branch"]  # loan_of_book has a rule
    assert _items(report, "needs-with-unused-constant") == ["short-loans-due"]
    assert report["kinds"]["needs-with-unused-constant"]["items"][0]["constants"] == ["term"]
    # A candidate, not a verdict: the report names the constant that restricts no role and reads no names.
    assert report["kinds"]["constants-named-in-fact-types"]["items"] == [
        {"item": "loan_due_on", "needs": ["short-loans-due"], "constants": ["term"], "cleared": False}]
    assert _items(report, "figures-without-document-link") == ["loan_due_on"]  # no fact type ties a loan to a branch
    assert _items(report, "open-questions") == ["rules#0"]


def test_l2_without_needs_or_a_document_type_the_kinds_are_unchecked(tmp_path: Path) -> None:
    bare = oq_run.lending_run(tmp_path / "bare", needs=False)
    _code, report = bare.gap_report()
    assert report["unchecked"] == ["constants-named-in-fact-types", "figures-without-document-link",
                                   "needs-with-unused-constant", "unclosed-text-types"]
    assert all(report["kinds"][kind]["reason"] == "the run names no needs file" for kind in report["unchecked"])
    typed = oq_run.lending_run(tmp_path / "typed")
    _code, report = typed.gap_report()
    assert report["unchecked"] == ["figures-without-document-link"]
    assert report["kinds"]["figures-without-document-link"]["reason"] == "the run names no document type"
    # A loan tied to the document type is linked: here the type that plays that part is the book.
    linked = oq_run.lending_run(tmp_path / "linked", document_type="book")
    assert _items(linked.gap_report()[1], "figures-without-document-link") == []


def test_l3_collisions_follow_the_role_and_the_declared_shape(lending: Run, tmp_path: Path) -> None:
    rows = {"facts": {
        # A rule on the loan's role alone: a second book is the checker's finding, and many loans of one
        # book are the declared shape.
        "loan_of_book": [{"loan": "L1", "book": "B1"}, {"loan": "L1", "book": "B2"}, {"loan": "L2", "book": "B1"}],
        "loan_by_member": [{"loan": "L1", "member": "M1"}, {"loan": "L1", "member": "M2"}, {"loan": "L2", "member": "M1"}],
        "book_shelved_at_branch": [{"book": "B1", "branch": "North"}, {"book": "B1", "branch": "North"}],
        "book_has_genre": [{"genre": "fiction", "book": "B3"}, {"genre": "travel", "book": "B3"}],
        # Three roles, the book in the middle: its partner is what the other two hold.
        "member_borrowed_book_at_branch": [{"member": "M1", "book": "B2", "branch": "North"},
                                           {"member": "M2", "book": "B2", "branch": "North"}],
        "member_registered_at_branch": [{"member": "M1", "branch": "North"}, {"member": "M1", "branch": "South"}]}}
    population = tmp_path / "rows.pop.json"
    population.write_text(json.dumps(rows))
    _code, report = lending.gap_report("--population", population)
    by_item = {item["item"]: item["candidate_collisions"] for item in report["kinds"]["name-keyed-entities"]["items"]}
    assert by_item["book"] == [
        {"fact_type": "book_has_genre", "role": "book", "instance": "'B3'", "partners": ["'fiction'", "'travel'"]},
        {"fact_type": "member_borrowed_book_at_branch", "role": "book", "instance": "'B2'",
         "partners": ["['North', 'M1']", "['North', 'M2']"]}]
    assert by_item["loan"] == [{"fact_type": "loan_by_member", "role": "loan", "instance": "'L1'", "partners": ["'M1'", "'M2'"]}]


def _need(change) -> dict[str, Any]:
    from gnd import needs as needs_module

    document = case.load_yaml(LENDING / "lending.needs.yaml")
    change({need["id"]: need for need in document["needs"]})
    return {need["id"]: need for need in needs_module.parse_needs(document)["needs"]}


def test_l3_what_a_need_reads_does_not_depend_on_the_order_of_its_head(lending: Run) -> None:
    """Review finding 15: two parts on one variable, one of them a parameter, in either order."""
    from gnd.datafile import load_model_file

    view = gapreport._View(load_model_file(lending.model))

    def asked(order: tuple[str, ...]):
        def change(needs: dict[str, Any]) -> None:
            need = needs["short-loans-due"]
            need["parts"].append({"name": "asked", "kind": "value", "primitive": "Date", "parameter": True})
            terms = {"member": "$member", "due": "$due", "asked": "$due"}
            need["binding"]["head"] = {name: terms[name] for name in order}
        return gapreport._need_facts(view, _need(change)["short-loans-due"])

    first, second = asked(("member", "due", "asked")), asked(("member", "asked", "due"))
    assert first == second and first["returned"] == {} and first["unused"] == ["term"]


def test_l3_a_negated_atom_filters_as_a_positive_one_does(lending: Run) -> None:
    """Review finding 17: the genre a need rules out is still a text type it reads."""
    from gnd.datafile import load_model_file

    view = gapreport._View(load_model_file(lending.model))

    def change(needs: dict[str, Any]) -> None:
        binding = needs["loans-of-genre"]["binding"]
        binding["negate"] = [atom for atom in binding["body"] if atom["fact_type"] == "book_has_genre"]
        binding["body"] = [atom for atom in binding["body"] if atom["fact_type"] != "book_has_genre"]

    positive = gapreport._need_facts(view, _need(lambda needs: None)["loans-of-genre"])
    negated = gapreport._need_facts(view, _need(change)["loans-of-genre"])
    assert "genre" in positive["fixed"] and "genre" in negated["fixed"] and negated["unused"] == []
    assert "book_has_genre" not in negated["returned"]


def test_l4_resolutions_clear_items_and_stale_ones_are_named(lending: Run) -> None:
    resolutions = lending.write("resolutions.json", {"format": "gnd-resolutions-v1", "kept": [
        {"kind": "unclosed-text-types", "item": "genre", "reason": "genres are free text by design"},
        {"kind": "unclosed-text-types", "item": "colour", "reason": "no such type"}],
        "open_questions": [{"round": "rules", "question": 0, "status": "sent back as an amendment", "reason": "asked"},
                           {"round": "rules", "question": 5, "status": "kept with a reason", "reason": "none such"}]})
    _code, report = lending.gap_report("--resolutions", resolutions)
    assert report["kinds"]["unclosed-text-types"]["items"] == [
        {"item": "genre", "needs": ["loans-of-genre"], "cleared": True, "reason": "genres are free text by design"}]
    (question,) = report["kinds"]["open-questions"]["items"]
    assert (question["status"], question["cleared"]) == ("sent back as an amendment", True)
    assert report["resolutions_without_item"] == ["unclosed-text-types: colour", "open-questions: rules#5"]
    assert report["uncleared"] == 2 + 7 + 1 + 1 + 1


def test_l5_a_lending_round_is_held_for_a_gap_and_rerun(tmp_path: Path) -> None:
    made = oq_run.lending_run(tmp_path)
    before = case.sha256_file(made.model)
    gap = LENDING / "fees-gap.reply.json"
    report = json.loads(made.from_reply(gap, "fees").stdout)
    assert report["outcome"] == "held" and "candidate_model_sha256" not in report
    text = (LENDING / "fees.md").read_text(encoding="utf-8")
    span = report["specification_gap"]["span"]
    assert text[span["start"]:span["end"]] == "A late loan carries a fee"
    assert not (made.folder / "fees.proposal.json").exists()
    assert json.loads(made.record_round(gap, "fees").stdout)["outcome"] == "held"
    status = made.status()
    assert (status["next"], status["held_rounds"], status["due"]) == ("held", ["fees"], [])
    assert case.sha256_file(made.model) == before
    # A second reply for the held document is its rerun, and nothing else is.
    made.from_reply(LENDING / "fees.reply.json", "fees-2")
    made.apply("fees-2")
    plain = made.record_round(LENDING / "fees.reply.json", "fees-2")
    assert plain.returncode == 3 and "held round" in plain.stderr
    assert made.record_round(LENDING / "fees.reply.json", "fees-2", "--rerun-of", "fees").returncode == 0
    status = made.status()
    assert (status["next"], status["held_rounds"], status["documents_completed"]) == ("review", [], 2)
    assert status["due"] == ["end-of-documents"]


# --- X1: models made for other purposes ---

UG3 = REPO / "tests/fixtures/unattended-model-growth/ug3"


@pytest.mark.parametrize("name", ["plain", "rounds", "span-constraint", "span-element", "span-sample"])
def test_x1_the_report_and_the_packet_on_the_growth_fixture_models(tmp_path: Path, name: str) -> None:
    folder = tmp_path.resolve()
    shutil.copyfile(UG3 / "models" / f"{name}.orm.yaml", folder / "model.orm.yaml")
    shutil.copytree(UG3 / "documents", folder / "documents")
    started = run("ontology", "run", "init", folder / "run.json", "--model", folder / "model.orm.yaml",
                  *[argument for document in sorted((folder / "documents").iterdir()) for argument in ("--document", document)])
    assert started.returncode == 0, started.stderr
    status = json.loads(run("ontology", "run", "status", folder / "run.json").stdout)
    assert status["next"] == "grow" and status["due"] == [] and status["documents_completed"] == 0
    reported = run("ontology", "gap-report", folder / "run.json")
    assert reported.returncode in (0, 1), reported.stderr
    report = json.loads(reported.stdout)
    model = case.load_yaml(folder / "model.orm.yaml")
    ids = {fact["id"] for fact in model["fact_types"]}
    assert set(_items(report, "unconstrained-fact-types")) <= ids
    assert report["unchecked"] == ["constants-named-in-fact-types", "figures-without-document-link",
                                   "needs-with-unused-constant", "unclosed-text-types"]
    assert report["uncleared"] == sum(section["uncleared"] for section in report["kinds"].values())
    packet = run("ontology", "run", "checkpoint", folder / "run.json", "--out", folder / "packet.json")
    assert packet.returncode == (1 if report["uncleared"] else 0)
    written = json.loads((folder / "packet.json").read_text())
    assert written["gap_report"] == report
    # Only an unattended root has rules awaiting a decision.
    unattended = (model.get("source") or {}).get("mode") == "unattended"
    assert bool(written["pending_rules"]) <= unattended
    assert unattended == (name != "plain")


# --- H1: hostile resolutions and populations ---

@pytest.mark.parametrize("document", [
    [], {"format": "gnd-resolutions-v2"}, {"format": "gnd-resolutions-v1", "extra": []},
    {"format": "gnd-resolutions-v1", "kept": {}}, {"format": "gnd-resolutions-v1", "kept": [{"kind": "open-questions", "item": "x", "reason": "r"}]},
    {"format": "gnd-resolutions-v1", "kept": [{"kind": "no-such-kind", "item": "x", "reason": "r"}]},
    {"format": "gnd-resolutions-v1", "kept": [{"kind": "unclosed-text-types", "item": "x", "reason": " "}]},
    {"format": "gnd-resolutions-v1", "kept": [{"kind": "unclosed-text-types", "item": "x", "reason": "r"}] * 2},
    {"format": "gnd-resolutions-v1", "open_questions": [{"round": "r", "question": 0, "status": "done", "reason": "r"}]},
    {"format": "gnd-resolutions-v1", "open_questions": [{"round": "r", "question": True, "status": "kept with a reason", "reason": "r"}]},
    {"format": "gnd-resolutions-v1", "open_questions": [{"round": "r", "question": 0, "status": "kept with a reason"}]},
])
def test_h1_hostile_resolutions_exit_3(lending: Run, document: Any) -> None:
    path = lending.write("hostile.json", document) if not isinstance(document, list) else lending.folder / "hostile.json"
    if isinstance(document, list):
        path.write_text("[]")
    for arguments in (["gap-report", lending.record, "--resolutions", path],
                      ["run", "checkpoint", lending.record, "--out", lending.folder / "hostile.packet.json",
                       "--resolutions", path]):
        result = run("ontology", *arguments)
        assert result.returncode == 3 and "refused" in result.stderr, result.stderr
    assert not (lending.folder / "hostile.packet.json").exists()


@pytest.mark.parametrize("raw", [b"[]", b"{\"facts\": []}", b"{\"facts\": {\"f\": [1]}}", b"\xff", b"{\"facts\": {\"f\": {}}}"])
def test_h1_hostile_populations_exit_3(lending: Run, raw: bytes) -> None:
    path = lending.folder / "hostile.pop.json"
    path.write_bytes(raw)
    assert run("ontology", "gap-report", lending.record, "--population", path).returncode == 3
    assert run("ontology", "gap-report", lending.record, "--population", lending.folder / "none.json").returncode == 66


def test_h1_a_refused_needs_file_exits_3(tmp_path: Path) -> None:
    made = oq_run.lending_run(tmp_path)
    (made.folder / "lending.needs.yaml").write_text("format: gnd-needs-v1\nneeds: []\n")
    assert run("ontology", "gap-report", made.record).returncode == 3


# --- X2: the page ---

def test_x2_the_page_names_every_kind_status_and_key() -> None:
    page = HOME.read_text(encoding="utf-8")
    for name in (*gapreport.KINDS, *gapreport.QUESTION_STATUSES, "candidate_collisions", "resolutions_without_item",
                 "unchecked", "uncleared", "cleared", "kept", "name_type"):
        assert f"`{name}`" in page, name
    assert LENDING.exists()


@pytest.mark.parametrize("unique", ["loan", "book", None])
def test_p3_collision_directions(tmp_path, unique):
    made = Run(tmp_path, [LENDING / "rules.md"], seed=oq_run.seed_text("library", LENDING / "rules.md"))
    reply = case.load_json(LENDING / "rules.reply.json")
    if unique:
        reply["constraints"][0]["constraint"]["roles"] = [unique]
    else:
        reply["constraints"].pop(0)
    made.grow(made.write("shape.json", reply), "shape")
    population = made.write("sample.pop.json", {"facts": {"loan_of_book": [
        {"loan": "L1", "book": "B1"}, {"loan": "L1", "book": "B2"}, {"loan": "L2", "book": "B1"}]}})
    code, report = made.gap_report("--population", population)
    assert code == 1
    collisions = {row["item"]: row["candidate_collisions"] for row in report["kinds"]["name-keyed-entities"]["items"]}
    assert collisions == {
        "loan": [] if unique else [{"fact_type": "loan_of_book", "role": "loan", "instance": "'L1'",
                                    "partners": ["'B1'", "'B2'"]}],
        "book": [] if unique else [{"fact_type": "loan_of_book", "role": "book", "instance": "'B1'",
                                    "partners": ["'L1'", "'L2'"]}]}


@pytest.mark.parametrize("name", ["loan_due_on", "short_loan_due_on"])
def test_p3_constant_candidates_ignore_spelling(tmp_path, name):
    needs = case.load_yaml(LENDING / "lending.needs.yaml")
    reply = case.load_json(LENDING / "rules.reply.json")
    for fact in reply["fact_types"]:
        if fact["id"] == "loan_due_on":
            fact["id"] = name
    for need in needs["needs"]:
        for atom in need["binding"]["body"]:
            if atom["fact_type"] == "loan_due_on":
                atom["fact_type"] = name
    made = Run(tmp_path, [LENDING / "rules.md"], seed=oq_run.seed_text("library", LENDING / "rules.md"), needs=needs)
    made.grow(made.write("shape.json", reply), "shape")
    assert made.gap_report()[1]["kinds"]["constants-named-in-fact-types"]["items"] == [
        {"item": name, "needs": ["short-loans-due"], "constants": ["term"], "cleared": False}]
    needs["needs"][1]["binding"]["body"].append(
        {"fact_type": "loan_has_term", "bind": {"loan": "$l", "term": "$term"}})
    made.write("needs.json", needs)
    report = made.gap_report()[1]
    assert _items(report, "constants-named-in-fact-types") == _items(report, "needs-with-unused-constant") == []
