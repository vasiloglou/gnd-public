"""Phase OQ3b: family outcomes in the checkpoint packet, the readiness report and specification mode.

The grown and repaired runs of the regression case give the plan's gates. The
rules themselves are tested on the lending library and on a made-up dispatch
model, neither of which shares a name with the regression case.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import test_oq2b_gap_report as gap
import test_oq3c_restructure as restructure
from support import oq_regression as case
from support import oq_run
from support.oq_run import LENDING, Run, run

from gnd import runrecord
from gnd.datafile import load_model_file
from gnd.evolve.candidates import discover_candidates
from gnd.evolve.consolidation import step
from gnd.model_index import ModelIndex

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "src/gnd/skills/gnd-ontology"
COUNTS = case.load_yaml(case.EXPECTED / "ledger.yaml")["counts"]

grown = gap.grown
repaired = gap.repaired


def _readiness(made: Run, *extra: Any) -> tuple[int, dict[str, Any]]:
    result = run("ontology", "run", "readiness", made.record, *extra, cwd=made.folder)
    assert result.returncode in (0, 1), result.stderr
    return result.returncode, json.loads(result.stdout)


def _outcomes(packet: dict[str, Any]) -> list[str | None]:
    return [row["outcome"] for row in packet["families"]]


# --- S1, S2: an outcome for each family ---

def test_s2_gate_the_grown_run_has_six_families_without_an_outcome_and_is_held(grown: Run) -> None:
    code, summary, packet = grown.checkpoint(name="families.json")
    wanted = COUNTS["family_outcomes"]["grown_without_outcome"]
    assert (code, summary["held"], summary["families"], summary["families_without_outcome"]) == (1, True, wanted, wanted)
    assert _outcomes(packet) == [None] * wanted and packet["without_outcome"] == wanted
    assert {row["signal"] for row in packet["families"]} == {"role-players", "contained-parts"}
    # A group the finder reports by wording alone is not a family.
    worded = [group for group in packet["finder"]["groups"] if group["signal"] in ("reading-shape", "near-name")]
    assert worded and not {group["group_id"] for group in worded} & {row["group_id"] for row in packet["families"]}


def test_s1_gate_the_repaired_run_has_an_outcome_for_each_family(repaired: Run) -> None:
    """The ledger names every family and why it has its outcome; the packet is compared member by member."""
    wanted = COUNTS["family_outcomes"]["repaired"]
    resolutions = repaired.folder / "resolutions.json"
    code, summary, packet = repaired.checkpoint("--resolutions", resolutions, name="without-keeps.json")
    assert (code, summary["families"], summary["families_without_outcome"]) == (1, wanted["families"], wanted["without_keeps"])
    lacking = sorted(row["members"] for row in packet["families"] if row["outcome"] is None)
    assert lacking == sorted(row["members"] for row in wanted["kept"])
    # The rules were confirmed into the reviewed file: every member of these families is declared there, not in the root.
    root = json.loads(repaired.model.read_text(encoding="utf-8"))
    assert not {fact["id"] for fact in root["fact_types"]} & {member for members in lacking for member in members}

    code, summary, packet = repaired.checkpoint("--resolutions", resolutions, "--keeps", repaired.folder / "keeps.json",
                                                name="families.json")
    assert (code, summary["families_without_outcome"]) == (0, COUNTS["family_outcomes"]["repaired_without_outcome"])
    rows = {tuple(row["members"]): row for row in packet["families"]}
    assert len(rows) == wanted["families"]
    assert len({entry["reason"] for entry in wanted["kept"]}) == 3
    for kept in wanted["kept"]:
        row = rows.pop(tuple(kept["members"]))
        assert row["owners"] == {member: "includes[confirmed]" for member in kept["members"]}
        assert (row["outcome"], row["reason"]) == ("kept with a reason", kept["reason"])
    model = load_model_file(repaired.model)
    rules = {str(fact["id"]): fact.get("derivation_rule") for fact in ModelIndex.for_model(model).iter_fact_types()}
    for tied in wanted["tied_by_a_rule"]:
        row = rows.pop(tuple(tied["members"]))
        assert row["outcome"] == "tied by a rule"
        assert row["rule"] == {"derivation_of": tied["derivation_of"], "names": sorted([tied["derivation_of"], tied["reads"]])}
        # The dependency is in the model, not only in the packet: the member's rule has an atom over the one it reads.
        atoms = [atom["fact_type"] for clause in _clauses(rules[tied["derivation_of"]]) for atom in clause]
        assert tied["reads"] in atoms
    assert rows == {}


def _clauses(rule: dict[str, Any]) -> list[list[dict[str, Any]]]:
    """The atoms of a structured derivation rule, clause by clause."""
    clauses = rule.get("clauses", [rule])
    return [[*clause.get("body", ()), *clause.get("negate", ())] for clause in clauses]


def test_s1_a_restructuring_is_read_from_the_journal_as_consolidated(tmp_path: Path) -> None:
    """The run follows the consolidation journal: the model moved, and the record accounts for it."""
    made = oq_run.regression_run(tmp_path, [case.reply_path(n) for n in case.ROUNDS], needs_key="as_grown")
    assert made.model.read_bytes() == case.GROWN.read_bytes() or made.status()["next"] != "reconcile"
    nominations = json.loads(restructure.FULL.read_text())
    nominations["model_sha256"] = case.sha256_file(made.model)
    file = made.write("nominations.json", nominations)
    options = {"nominations_path": file, "document_paths": [restructure.DOCUMENT]}
    finder = json.loads(run("consolidate", "candidates", made.model, "--nominations", file,
                            "--document", restructure.DOCUMENT).stdout)
    (group,) = [group for group in finder["groups"] if group["signal"] == "nominated"]
    info = step(made.model, group_id=group["group_id"], **options)
    body = json.loads(restructure.BODY.read_text())
    preview = step(made.model, decision=restructure._decision(info, body), preview_only=True,
                   group_id=group["group_id"], **options)
    body["accepted_blast_radius_sha256"] = preview["restructure"]["blast_radius_sha256"]
    done = step(made.model, decision=restructure._decision(info, body), group_id=group["group_id"], **options)
    assert done["reason"] == "completed"
    status = made.status()
    assert status["next"] != "reconcile" and status["model"]["sha256"] == status["model"]["recorded_sha256"]
    _code, summary, packet = made.checkpoint()
    wanted = COUNTS["family_outcomes"]["grown_after_restructuring"]
    consolidated = [row for row in packet["families"] if row["outcome"] == "consolidated"]
    assert all("owners" not in row for row in consolidated)
    assert len(consolidated) == wanted["consolidated"] and consolidated[0]["into"] == [wanted["into"]]
    assert consolidated[0]["members"] == group["members"] and consolidated[0]["decision"] == done["decision"]["id"]
    assert summary["families_without_outcome"] == wanted["without_outcome"]
    # A journal that does not read accounts for nothing: the record asks for a reconcile.
    journal = next(made.model.parent.glob(".gnd-consolidation/*/decisions.json"))
    journal.write_text("{not json")
    assert made.status()["next"] == "reconcile"


def test_s1_a_keep_gives_a_family_its_reason_until_the_evidence_changes(tmp_path: Path) -> None:
    made = oq_run.lending_run(tmp_path, needs=False, interval=1)
    _code, summary, packet = made.checkpoint()
    assert summary["families_without_outcome"] == len(packet["families"]) == 2 and summary["held"] is True
    keeps = made.keep_families("these two say different things about a branch")
    _code, summary, packet = made.checkpoint("--keeps", keeps)
    assert summary["families_without_outcome"] == 0
    assert [(row["outcome"], row["reason"]) for row in packet["families"]] == [
        ("kept with a reason", "these two say different things about a branch")] * 2
    stale = json.loads(keeps.read_text())
    stale["keeps"][0]["evidence_sha256"] = "0" * 64
    code, summary, packet = made.checkpoint("--keeps", made.write("stale.json", stale))
    assert code == 1 and summary["held"]
    (lacking,) = [row for row in packet["families"] if row["outcome"] is None]
    assert summary["families_without_outcome"] == 1 and lacking["keep_stale"] is True


def _two_facts(rule: dict[str, Any] | None, **second: Any) -> Any:
    model = restructure._dispatch_model()
    model["fact_types"] = [fact for fact in model["fact_types"] if fact["id"] in ("parcel_sent_by", "parcel_billed_to")]
    model["fact_types"][1].update(second)
    if rule is not None:
        model["constraints"] = [rule]
    return model


def _family(tmp_path: Path, model: dict[str, Any]) -> dict[str, Any]:
    path = tmp_path / "model.orm.json"
    path.write_text(json.dumps(model))
    assert case.gnd("validate", path).returncode == 0, case.gnd("validate", path).stderr
    loaded = load_model_file(path)
    (row,) = runrecord._families(loaded, discover_candidates(loaded), [], set())["families"]
    return row


def _subset(status: str) -> dict[str, Any]:
    confirmed = status == "confirmed"
    return {"type": "subset",
            "subset_role_seq": [{"fact_type": "parcel_billed_to", "role": "parcel"}, {"fact_type": "parcel_billed_to", "role": "sender"}],
            "superset_role_seq": [{"fact_type": "parcel_sent_by", "role": "parcel"}, {"fact_type": "parcel_sent_by", "role": "sender"}],
            "modality": "alethic" if confirmed else "deontic", "status": status,
            "source": "explicit" if confirmed else "llm-inferred",
            **({"provenance": {"user_quote": "A parcel is billed to a sender who sent it."}} if confirmed else
               {"rationale": "Billing follows sending.", "provenance": {"rationale_world_fact": "billing follows sending"}})}


def test_s1_only_a_confirmed_rule_that_names_two_members_ties_a_family(tmp_path: Path) -> None:
    assert _family(tmp_path, _two_facts(None))["outcome"] is None
    assert _family(tmp_path, _two_facts(_subset("proposed")))["outcome"] is None
    tied = _family(tmp_path, _two_facts(_subset("confirmed")))
    assert tied["outcome"] == "tied by a rule"
    assert tied["owners"] == {"parcel_sent_by": "root", "parcel_billed_to": "root"}
    assert tied["rule"] == {"constraint": tied["rule"]["constraint"], "type": "subset",
                            "names": ["parcel_billed_to", "parcel_sent_by"]}
    # A confirmed rule on one member alone ties nothing.
    alone = _two_facts(None, constraints=[{"type": "uniqueness", "roles": ["parcel"], "modality": "alethic",
                                           "source": "explicit", "status": "confirmed", "provenance": restructure.QUOTE}])
    assert _family(tmp_path, alone)["outcome"] is None


def test_s1_a_derivation_rule_that_reads_another_member_ties_the_family(tmp_path: Path) -> None:
    derived = {"derivation": "derived", "storage": "computed",
               "derivation_rule": {"body": [{"fact_type": "parcel_sent_by", "bind": {"parcel": "$p", "sender": "$s"}}],
                                   "head": {"parcel": "$p", "sender": "$s"}}}
    tied = _family(tmp_path, _two_facts(None, **derived))
    assert tied["owners"] == {"parcel_sent_by": "root", "parcel_billed_to": "root"}
    assert tied["rule"] == {"derivation_of": "parcel_billed_to", "names": ["parcel_billed_to", "parcel_sent_by"]}


def test_s1_text_that_spells_a_member_ties_nothing(tmp_path: Path) -> None:
    """A quote, and a value in a derivation, each spell ``parcel_sent_by``; neither is a reference to it."""
    quoted = _two_facts(None, constraints=[{"type": "uniqueness", "roles": ["parcel"], "modality": "alethic", "source": "explicit",
                                            "status": "confirmed", "provenance": {"user_quote": "parcel_sent_by"}}])
    assert _family(tmp_path, quoted)["outcome"] is None
    model = _two_facts(None, derivation="derived", storage="computed", derivation_rule={
        "body": [{"fact_type": "depot_serves", "bind": {"depot": "$p", "sender": "parcel_sent_by"}}],
        "head": {"parcel": "$p", "sender": "$p"}})
    model["fact_types"].append(next(fact for fact in restructure._dispatch_model()["fact_types"] if fact["id"] == "depot_serves"))
    path = tmp_path / "literal.orm.json"
    path.write_text(json.dumps(model))
    loaded = load_model_file(path) if case.gnd("validate", path).returncode == 0 else None
    if loaded is not None:  # the validator may refuse this typing; the reference walk is checked either way below
        (row,) = runrecord._families(loaded, discover_candidates(loaded), [], set())["families"]
        assert row["outcome"] is None
    from gnd.model_queries import named_fact_types
    assert named_fact_types(model["fact_types"][1]["derivation_rule"]) == {"depot_serves"}


def test_s1_included_fact_types_that_overlap_are_a_family(tmp_path: Path) -> None:
    """The same two fact types, written in the root and then in a file the root includes: one family either way."""
    flat = _two_facts(None)
    alone = _family(tmp_path, flat)
    included = {**flat, "version": 4, "model_id": "urn:example:dispatch:reviewed",
                "source": {"kind": "text-conversation", "mode": "one-shot"}}
    folder = tmp_path / "split"
    folder.mkdir()
    (folder / "reviewed.orm.json").write_text(json.dumps(included))
    root = {"version": 5, "model_id": "urn:example:dispatch", "source": {"kind": "text-conversation", "mode": "one-shot"},
            "object_types": [], "fact_types": [],
            "includes": [{"id": "reviewed", "path": "reviewed.orm.json", "sha256": case.sha256_file(folder / "reviewed.orm.json")}]}
    path = folder / "model.orm.json"
    path.write_text(json.dumps(root))
    assert case.gnd("validate", path).returncode == 0, case.gnd("validate", path).stderr
    loaded = load_model_file(path)
    # The finder command reports only what the root can change, so it has nothing here.
    assert [group for group in discover_candidates(loaded)["groups"] if group["kind"] == "fact"] == []
    whole = discover_candidates(loaded, owned_only=False)
    (group,) = [group for group in whole["groups"] if group["kind"] == "fact" and group["signal"] == "role-players"]
    assert group["allowed_actions"] == ["leave"] and group["group_id"] == alone["group_id"]
    (row,) = runrecord._families(loaded, whole, [], set())["families"]
    assert (row["members"], row["outcome"], row["evidence_sha256"]) == (alone["members"], None, group["evidence_sha256"])


def test_s1_a_nomination_reaches_the_checkpoint_and_readiness(grown: Run, tmp_path: Path) -> None:
    nominations = json.loads(restructure.FULL.read_text())
    nominations["model_sha256"] = case.sha256_file(grown.model)
    file = tmp_path / "nominations.json"
    file.write_text(json.dumps(nominations))
    code, summary, packet = grown.checkpoint("--nominations", file, "--document", restructure.DOCUMENT, name="nominated.json")
    (row,) = [row for row in packet["families"] if row["signal"] == "nominated"]
    assert row["outcome"] is None and len(row["members"]) == 8
    assert summary["families_without_outcome"] == COUNTS["family_outcomes"]["grown_without_outcome"] + 1
    code, report = _readiness(grown, "--nominations", file, "--document", restructure.DOCUMENT)
    assert code == 1 and report["headline"]["families_without_outcome"] == summary["families_without_outcome"]
    stale = run("ontology", "run", "checkpoint", grown.record, "--out", tmp_path / "p.json", "--nominations", file,
                "--document", tmp_path / "absent.md", cwd=grown.folder)
    assert stale.returncode in (3, 66) and not (tmp_path / "p.json").exists()
    alone = run("ontology", "run", "checkpoint", grown.record, "--out", tmp_path / "p.json", "--document", restructure.DOCUMENT,
                cwd=grown.folder)
    assert alone.returncode == 3 and "--document requires a nominations file" in alone.stderr


def test_s1_a_journal_entry_without_its_record_accounts_for_nothing(tmp_path: Path) -> None:
    """A hand edit and a journal written to explain it: the run still asks for a reconcile."""
    import hashlib

    made = oq_run.lending_run(tmp_path, needs=False, interval=1)
    before = case.sha256_file(made.model)
    made.model.write_bytes(made.model.read_bytes() + b"\n")
    after = case.sha256_file(made.model)
    folder = made.folder / ".gnd-consolidation" / hashlib.sha256(made.model.name.encode()).hexdigest()
    folder.mkdir(parents=True)
    bare = {"model_sha256": before, "after": after}
    whole = {**bare, "action": "merge", "id": "1" * 64, "group_id": "2" * 64, "evidence_sha256": "3" * 64,
             "proposal_id": "made-up", "proposal_sha256": "4" * 64, "work": {"items": 0, "pairs": 0}}
    for entry in (bare, {**bare, "action": "leave"}, whole, {**whole, "proposal_id": "../../records/rules"}):
        (folder / "decisions.json").write_text(json.dumps({"version": 1, "completed": [entry], "pending": None}))
        status = made.status()
        assert status["next"] == "reconcile" and status["model"]["recorded_sha256"] == before, entry
        assert runrecord._journal(made.folder, json.loads(made.record.read_text())) == []


def test_s1_a_journal_row_is_a_family_of_this_run_that_is_gone(tmp_path: Path) -> None:
    flat = _two_facts(None)
    path = tmp_path / "model.orm.json"
    path.write_text(json.dumps(flat))
    loaded = load_model_file(path)
    finder = discover_candidates(loaded)
    (present,) = [group for group in finder["groups"] if group["kind"] == "fact"]

    def entry(signal: str, group_id: str, after: str) -> dict[str, Any]:
        return {"id": "9" * 64, "action": "restructure", "group_id": group_id, "after": after,
                "group": {"kind": "fact", "signal": signal, "members": ["a", "b"], "into": ["c"]}}

    def rows(*journal: dict[str, Any]) -> list[dict[str, Any]]:
        found = runrecord._families(loaded, finder, list(journal), {"a" * 64})["families"]
        return [row for row in found if row["outcome"] == "consolidated"]

    gone, reached = "7" * 64, "a" * 64
    (row,) = rows(entry("role-players", gone, reached))
    assert (row["group_id"], row["into"], row["decision"]) == (gone, ["c"], "9" * 64)
    # A group reported by wording alone is not a family, whatever was done to it.
    assert rows(entry("reading-shape", gone, reached)) == []
    # A decision that led to a digest this run does not account for is another history's.
    assert rows(entry("role-players", gone, "b" * 64)) == []
    # A group the finder still reports has one row: the present one, without an outcome.
    assert rows(entry("role-players", present["group_id"], reached)) == []
    found = runrecord._families(loaded, finder, [entry("role-players", present["group_id"], reached)], {reached})
    assert [(row["group_id"], row["outcome"]) for row in found["families"]] == [(present["group_id"], None)]


# --- S3, S4: the readiness report ---

def test_s3_gate_the_grown_run_is_not_ready_and_says_so_in_needs(grown: Run, tmp_path: Path) -> None:
    workspace = (tmp_path / "rounds").resolve()
    case.replay_rounds(workspace, extra=("--kind-report",))
    previews = [workspace / f"preview-{number:02d}.json" for number in case.ROUNDS]
    code, report = _readiness(grown, *(item for preview in previews for item in ("--kind-report", preview)))
    wanted = COUNTS["readiness"]["grown"]
    headline = report["headline"]
    assert code == 1 and report["format"] == "gnd-readiness-v1" and report["ready"] is False
    assert (headline["needs"]["passed"], headline["needs"]["total"], headline["checkpoint_held"]) == (
        wanted["needs_passed"], wanted["needs_total"], wanted["checkpoint_held"])
    assert headline["needs"]["failed"] == wanted["needs_total"] - wanted["needs_passed"]
    assert headline["families_without_outcome"] == COUNTS["family_outcomes"]["grown_without_outcome"]
    assert headline["uncleared"] == grown.gap_report()[1]["uncleared"] > 0
    assert [item["need"] for item in report["needs"] if item["outcome"] == "pass"] and len(report["needs"]) == 15
    # Finding 11: what the growth reports said is still there, as diagnostics and nowhere else.
    finding = next(row for row in case.load_yaml(case.EXPECTED / "ledger.yaml")["findings"] if row["finding"] == 11)["expected"]
    support = report["diagnostics"]["document_support"]
    assert (support["fact_types"], support["cited_by_two_documents"]) == (
        finding["fact_types"], finding["fact_types_with_two_documents"])
    grades = report["diagnostics"]["kind_grades"]
    assert sorted(row["id"] for row in grades) == sorted(name for names in finding["new_kinds"].values() for name in names)
    assert {row["evidence_grade"] for row in grades} == {finding["grade"]}
    text = json.dumps(headline)
    assert set(headline) == {"needs", "uncleared", "families_without_outcome", "checkpoint_held"}
    for word in (finding["grade"], "document", "grade", "fraction", "evidence"):
        assert word not in text, word


def test_s5_gate_the_repaired_run_is_ready(repaired: Run) -> None:
    resolutions = repaired.folder / "resolutions.json"
    keeps = repaired.folder / "keeps.json"
    code, report = _readiness(repaired, "--resolutions", resolutions, "--keeps", keeps,
                              "--population", case.POPULATIONS / "repaired.pop.json")
    wanted = COUNTS["readiness"]["repaired"]
    assert code == 0 and report["ready"] is True
    assert report["headline"] == {
        "needs": {"status": "checked", "passed": wanted["needs_passed"], "failed": 0, "unchecked": 0, "total": wanted["needs_total"]},
        "uncleared": 0, "families_without_outcome": 0, "checkpoint_held": wanted["checkpoint_held"]}
    assert report["diagnostics"]["kind_grades"] == []
    _code, summary, _packet = repaired.checkpoint("--resolutions", resolutions, "--keeps", keeps, name="ready.json")
    assert (summary["pending_rules"], summary["uncleared"]) == (0, 0)
    # Without the keeps the three pairs hold the checkpoint, whatever the needs say.
    code, report = _readiness(repaired, "--resolutions", resolutions)
    assert code == 1 and report["headline"]["needs"]["failed"] == 0
    assert report["headline"]["families_without_outcome"] == COUNTS["family_outcomes"]["repaired"]["without_keeps"]
    # Without the reasons that clear its items the same run is not ready, whatever its needs say.
    code, report = _readiness(repaired)
    assert code == 1 and report["headline"]["needs"]["failed"] == 0 and report["headline"]["uncleared"] > 0


def test_s3_readiness_on_the_lending_library(tmp_path: Path) -> None:
    made = oq_run.lending_run(tmp_path / "with", interval=1)
    code, report = _readiness(made)
    needs = report["headline"]["needs"]
    assert needs["status"] == "checked" and needs["total"] == len(report["needs"]) > 0
    assert code == (0 if report["ready"] else 1)
    assert report["ready"] is (needs["failed"] == 0 and not report["headline"]["checkpoint_held"])
    bare = oq_run.lending_run(tmp_path / "without", needs=False, interval=1)
    code, report = _readiness(bare)
    # A run without a needs file cannot be ready: nothing says what it must answer.
    assert code == 1 and report["headline"]["needs"] == {"status": "no needs file", "passed": 0, "failed": 0, "unchecked": 0, "total": 0}
    assert report["needs"] == [] and report["ready"] is False


def test_s4_a_kind_report_that_does_not_read_is_refused(tmp_path: Path) -> None:
    made = oq_run.lending_run(tmp_path, interval=1)
    for name, text in (("empty.json", "{}"), ("list.json", "[1]"), ("broken.json", "{"),
                       ("entity.json", json.dumps({"entities": [{"id": "book"}]}))):
        path = made.folder / name
        path.write_text(text)
        result = run("ontology", "run", "readiness", made.record, "--kind-report", path, cwd=made.folder)
        assert result.returncode == 3 and "run readiness refused" in result.stderr, (name, result.stderr)
    bare = made.write("bare.json", {"entities": [{"id": "book", "evidence_grade": "sufficient", "extra": 1}]})
    _code, report = _readiness(made, "--kind-report", bare)
    assert report["diagnostics"]["kind_grades"] == [{"report": "bare.json", "id": "book", "evidence_grade": "sufficient"}]
    missing = run("ontology", "run", "readiness", made.record, "--kind-report", made.folder / "absent.json", cwd=made.folder)
    assert missing.returncode == 66


# --- S6: the skill's procedure, its example and the pages ---

REPLAY = SKILL / "examples" / "specification_replay.py"


def test_s6_the_specification_replay_example_runs() -> None:
    result = subprocess.run([sys.executable, str(REPLAY)],
                            capture_output=True, text=True, timeout=300, check=False)
    assert result.returncode == 0, result.stdout + result.stderr
    last = json.loads(result.stdout.strip().splitlines()[-1])
    assert last["ready"] is True and last["headline"]["needs"]["failed"] == 0
    # The entry checks come first, each exits 0, and the checks that read the needs run again on the grown model.
    ran = [line[len("$ gnd "):] for line in result.stderr.splitlines() if line.startswith("$ gnd ")]
    start = next(index for index, line in enumerate(ran) if line.startswith("ontology run init"))
    assert [line.split("   ")[0] for line in ran[:start]] == [
        "needs check vocabulary.orm.json needs.json", "catalogue check vocabulary.orm.json",
        "needs review vocabulary.orm.json needs.json"], ran
    assert all(line.endswith("(exit 0)") for line in ran[:start])
    decided = next(index for index, line in enumerate(ran) if line.startswith("ontology run decide"))
    assert [line for line in ran[decided:] if line.startswith("needs ")] == [
        "needs check model.orm.yaml needs.json   (exit 0)", "needs review model.orm.yaml needs.json   (exit 0)"], ran
    applied = [index for index, line in enumerate(ran) if line.startswith(("evolve preview", "evolve apply", "ontology run round"))]
    assert applied == sorted(applied) and len(applied) == 3, ran


def test_s6_the_needs_check_binds_a_root_whose_rules_moved_to_an_include(tmp_path: Path) -> None:
    """After the decisions the root owns no fact type: every one is in the confirmed file it includes."""
    done = subprocess.run([sys.executable, str(REPLAY), str(tmp_path)], capture_output=True, text=True, check=False)
    assert done.returncode == 0, done.stderr
    root = json.loads((tmp_path / "model.orm.yaml").read_text(encoding="utf-8"))
    assert root["fact_types"] == [] and [item["id"] for item in root["includes"]] == ["confirmed"]
    checked = run("needs", "check", tmp_path / "model.orm.yaml", tmp_path / "needs.json", cwd=tmp_path)
    assert checked.returncode == 0, checked.stdout + checked.stderr
    assert json.loads(checked.stdout)["counts"] == {"pass": 1}
    # A binding that reads a role the included fact type does not have still fails, so the pass is not vacuous.
    needs = json.loads((tmp_path / "needs.json").read_text(encoding="utf-8"))
    needs["needs"][0]["binding"]["body"][0]["bind"] = {"hire": "$h", "client": "$customer"}
    (tmp_path / "wrong.json").write_text(json.dumps(needs), encoding="utf-8")
    wrong = run("needs", "check", tmp_path / "model.orm.yaml", tmp_path / "wrong.json", cwd=tmp_path)
    assert wrong.returncode != 0 and "client" in wrong.stdout + wrong.stderr, wrong.stdout + wrong.stderr


def test_s6_the_skill_names_the_order_of_work_and_the_command_for_each_design_check() -> None:
    page = " ".join((SKILL / "SKILL.md").read_text(encoding="utf-8").split())
    assert "## Specification mode" in (SKILL / "SKILL.md").read_text(encoding="utf-8")
    for text in ("gnd needs check", "gnd needs review", "gnd catalogue check", "gnd ontology gap-report",
                 "gnd ontology run decide", "gnd ontology run checkpoint", "gnd ontology run readiness",
                 "specification_gap", "examples/specification_replay.py"):
        assert text in page, text
    home = " ".join((SKILL / "references" / "run-format.md").read_text(encoding="utf-8").split())
    for text in ("gnd-readiness-v1", "families_without_outcome", "tied by a rule", "kept with a reason", "consolidated",
                 "document_support", "kind_grades"):
        assert text in home, text
    howto = (REPO / "docs/how-to/build-a-model-from-questions.md").read_text(encoding="utf-8")
    for text in ("gnd needs review", "gnd ontology run readiness", "gnd-question-spec"):
        assert text in howto, text


def test_s6_the_lending_fixture_is_not_the_regression_case() -> None:
    assert LENDING.is_dir() and not {path.name for path in LENDING.iterdir()} & {path.name for path in case.SPEC.iterdir()}


def test_p3_readiness_counts_real_nonpasses(tmp_path):
    from test_oq1d_run import _resolved

    made = oq_run.lending_run(tmp_path)
    source = case.load_yaml(LENDING / "lending.needs.yaml")
    good, bad = source["needs"]
    bad["binding"]["head"].pop("due")
    unknown = {**good, "id": "impossible", "binding": {**good["binding"], "where": [
        {"operator": "<", "left": "$due", "right": "$due"}]}}
    keeps = made.keep_families()
    for entries, outcomes, counts in (
        ([good, unknown, bad], ["pass", "unchecked", "part-not-bound"], (3, 1, 2, 1)),
        ([unknown], ["unchecked"], (1, 0, 1, 1)),
        ([good], ["pass"], (1, 1, 0, 0)),
    ):
        made.write("lending.needs.yaml", {**source, "needs": entries})
        resolutions = _resolved(made)
        for held, extra in ((True, ()), (False, ("--keeps", keeps))):
            code, report = _readiness(made, "--resolutions", resolutions, *extra)
            assert [row["outcome"] for row in report["needs"]] == outcomes
            assert report["headline"]["checkpoint_held"] is held
            needs = report["headline"]["needs"]
            assert (needs["total"], needs["passed"], needs["failed"], needs["unchecked"]) == counts
            ready = outcomes == ["pass"] and not held
            assert (report["ready"], code) == (ready, int(not ready))
    bare = oq_run.lending_run(tmp_path / "bare", needs=False)
    code, report = _readiness(bare, "--resolutions", _resolved(bare), "--keeps", bare.keep_families())
    assert code == 1 and not report["ready"] and not report["headline"]["checkpoint_held"]
    assert report["headline"]["needs"] == {"status": "no needs file", "passed": 0, "failed": 0, "unchecked": 0, "total": 0}
    made.write("lending.needs.yaml", {**source, "needs": []})
    assert run("ontology", "run", "readiness", made.record, cwd=made.folder).returncode == 3


def test_p3_family_owners(tmp_path):
    flat = _two_facts(None)
    for count in (1, 2):
        folder = tmp_path / str(count)
        folder.mkdir()
        child = folder / "fleet.orm.json"
        child.write_text(json.dumps({**flat, "version": 4, "model_id": "dispatch-reviewed",
                                     "fact_types": flat["fact_types"][:count]}))
        seed = {**flat, "version": 5, "model_id": "dispatch", "object_types": [],
                "fact_types": flat["fact_types"][count:],
                "includes": [{"id": "archive", "path": child.name, "sha256": case.sha256_file(child)}]}
        made = Run(folder, [LENDING / "fees.md"], seed=json.dumps(seed))
        code, summary, packet = made.checkpoint()
        assert code == 1 and summary["held"]
        (family,) = packet["families"]
        expected = {fact["id"]: "includes[archive]" if i < count else "root"
                    for i, fact in enumerate(flat["fact_types"])}
        assert family["owners"] == expected and str(folder) not in json.dumps(family)
        keeps = made.keep_families()
        (kept,) = made.checkpoint("--keeps", keeps)[2]["families"]
        assert kept["owners"] == expected and kept["outcome"] == "kept with a reason"


def test_p3_nested_family_owner_uses_logical_ids(tmp_path):
    flat = _two_facts(None)
    base = tmp_path / "internal-data.json"
    base.write_text(json.dumps({**flat, "version": 4, "model_id": "dispatch-base",
                                "fact_types": flat["fact_types"][:1]}))
    middle = tmp_path / "team.json"
    middle.write_text(json.dumps({**flat, "version": 5, "model_id": "dispatch-team",
                                  "object_types": [], "fact_types": flat["fact_types"][1:],
                                  "includes": [{"id": "base", "path": base.name, "sha256": case.sha256_file(base)}]}))
    seed = {**flat, "version": 6, "model_id": "dispatch", "object_types": [], "fact_types": [],
            "includes": [{"id": "shared", "path": middle.name, "sha256": case.sha256_file(middle)}]}
    made = Run(tmp_path, [LENDING / "fees.md"], seed=json.dumps(seed))
    (family,) = made.checkpoint()[2]["families"]
    first, second = flat["fact_types"]
    assert family["owners"] == {first["id"]: 'includes[["shared","base"]]', second["id"]: 'includes[["shared"]]'}
