"""The installed author replay must distinguish a checked input from a right answer."""

from __future__ import annotations

import hashlib
import json
import runpy
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest
from support.oq_run import LENDING, Run, run, seed_text

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "src/gnd/skills"
SCRIPT = SKILLS / "gnd-ontology/examples/specification_replay.py"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def project(tmp_path_factory):
    root = tmp_path_factory.mktemp("project")
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("HOME", str(root / "home"))
        patch.setenv("CODEX_HOME", str(root / "home/.codex"))
        for command in ("install", "doctor"):
            result = run(command, "--project", cwd=root)
            assert result.returncode == 0, result.stdout + result.stderr
    return root


def play(folder, *args):
    installed = folder.parent / ".codex/skills/gnd-ontology/examples/specification_replay.py"
    done = subprocess.run([sys.executable, str(installed), str(folder), *args], cwd=folder.parent,
                          text=True, capture_output=True, check=False, timeout=180)
    assert done.returncode == 0, done.stderr
    return folder, json.loads(done.stdout), done.stderr


@pytest.fixture(scope="module")
def marina(project):
    return play(project / "marina", "--marina")


def test_computed_need_holds_a_clear_checkpoint(marina):
    folder, ready, trace = marina
    assert "needs check model.orm.yaml needs.json   (exit 4)" in trace
    computed = read(folder / "computed-check.json")
    assert computed["needs"] == [{"id": "vessels", "outcome": "unchecked", "also": [], "findings": [],
                                  "unchecked": ["clause 1: a part is computed, not read from a stored role"]}]
    held = read(folder / "unchecked.json")
    assert held["ready"] is False and not held["headline"]["checkpoint_held"]
    assert held["headline"]["needs"] == {
        "status": "checked", "total": 1, "passed": 0, "failed": 1, "unchecked": 1}
    assert held["needs"] == [{"need": "vessels", "outcome": "unchecked"}]
    assert held["model_sha256"] == ready["model_sha256"]
    assert ready["needs"] == [{"need": "vessels", "outcome": "pass"}]
    assert ready["headline"]["needs"]["failed"] == ready["headline"]["needs"]["unchecked"] == 0
    assert "needs check model.orm.yaml needs.json   (exit 0)" in trace
    rows = read(folder / "inputs.json")["needs"][0]["population_rows"]
    assert rows["status"] == "complete" and rows["count"] == 7
    assert {r["pier"] for r in rows["rows"]} == {"North", "South"}


def test_amendment_review_and_evidence(marina, tmp_path):
    folder, ready, trace = marina
    record = read(folder / "run.json")
    assert [r["outcome"] for r in record["rounds"]] == ["held", "applied", "applied"]
    held, amended, final = record["rounds"]
    assert held["model_sha256"] == record["model"]["sha256_at_init"] != amended["model_sha256"]
    assert not (folder / f"{held['round']}.proposal.json").exists()
    assert held["specification_gap"]["note"] and amended["rerun_of"] == held["round"]
    assert record["documents"][1]["amends"] == held["document"] == final["document"]
    assert amended["document"] == record["documents"][1]["id"]
    for doc in record["documents"]:
        assert doc["sha256"] == hashlib.sha256((folder / doc["path"]).read_bytes()).hexdigest()
    assert all(not r["host_drops"] for r in record["rounds"])
    assert record["checkpoints"] == [{"documents_reviewed": 2, "model_sha256": ready["model_sha256"],
                                      "excess_entities": False}]
    assert read(folder / "decisions.json")["root_sha256"] == final["model_sha256"]
    packet = read(folder / "packet.json")
    assert not packet["pending_rules"] and not packet["held"]
    family, = packet["families"]
    assert set(family["members"]) == {"mooring_at_berth", "mooring_requested_berth"}
    assert family["outcome"] == "kept with a reason" and family["reason"].strip()
    assert "ontology gap-report run.json   (exit 1)" in trace
    assert "ontology run checkpoint run.json --out packet-before.json   (exit 1)" in trace
    assert "--record-review" in trace
    assert family["owners"] == {name: "includes[confirmed]" for name in family["members"]}
    assert record["interval"] == 2
    assert read(folder / "scores.json")["counts"] == {
        "cases": 2, "cases_right": 2, "cases_with_rows": 2, "expected_instances": 7,
        "extracted_instances": 7, "instances_right": 7, "needs": 1, "needs_that_rejoin": 1,
        "source_units": 7, "source_units_on_one_value": 7}
    assert all(read(folder / name)["model_sha256"] == ready["model_sha256"]
               for name in ("family.json", "packet.json"))
    keeps = read(folder / "keeps.json")
    keeps["keeps"][0]["evidence_sha256"] = "0" * 64
    stale = tmp_path / "stale.json"
    stale.write_text(json.dumps(keeps))
    for flags, reason in (
        (["--keeps", "keeps.json"], "uncleared"),
        (["--resolutions", "resolutions.json"], "families_without_outcome"),
        (["--resolutions", "resolutions.json", "--keeps", stale], "families_without_outcome"),
    ):
        result = run("ontology", "run", "readiness", "run.json", *flags, "--scores", "scores.json", cwd=folder)
        assert result.returncode == 1, result.stderr
        report = json.loads(result.stdout)
        assert report["scores"]["scores"]["answers_right"] == "1"
        assert report["headline"][reason] > 0 and report["headline"]["checkpoint_held"]
        assert report["ready"] is False and report["needs"] == ready["needs"]


def check_answers(replayed, question, expected):
    folder, ready, trace = replayed
    commands = [line for line in trace.splitlines() if line.startswith("$ gnd rules check ")]
    assert commands == [
        "$ gnd rules check model.orm.yaml questions.rules.yaml --population accepted.json --cases wrong.cases.json   (exit 1)",
        "$ gnd rules check model.orm.yaml questions.rules.yaml --population accepted.json --cases questions.cases.json   (exit 0)"]
    assert ready["ready"] is True and ready == read(folder / "ready-before.json")
    wrong_key = read(folder / "wrong.cases.json")["cases"]
    assert [c["expect"] for c in wrong_key] == [
        [{"count": expected[0][1] + 1}], [{"count": expected[1][1]}]]
    wrong, correct = read(folder / "wrong.json"), read(folder / "correct.json")
    assert wrong["counts"] == {"fail": 1, "pass": 1} and correct["counts"] == {"pass": 2}
    for report, outcomes in ((wrong, ["fail", "pass"]), (correct, ["pass", "pass"])):
        assert [c["outcome"] for c in report["cases"]] == outcomes
        assert [(c["question"], c["case"], c["rows"]) for c in report["cases"]] == [
            (question, name, [{"count": n}]) for name, n in expected]
    assert wrong["cases"][0]["missing"] == wrong["cases"][0]["surplus"] == 1


def test_distinct_vessels_on_the_actual_pier(marina, tmp_path):
    check_answers(marina, "vessels", [("north", 4), ("south", 2)])
    folder, _, _ = marina
    pop = read(folder / "accepted.json")
    facts = pop["facts"]
    assert len({r["mooring"] for r in facts["mooring_of_vessel"] if r["vessel"] == "Gull"}) == 2
    # Moving a single berth across piers changes both answers. A second
    # mooring of Gull remains on North, so moving its other berth only adds to South.
    for berth, counts in (("N2", [3, 3]), ("N1", [4, 3])):
        changed = read(folder / "accepted.json")
        for row in changed["facts"]["berth_on_pier"]:
            if row["berth"] == berth:
                row["pier"] = "South"
        path = tmp_path / "moved.json"
        path.write_text(json.dumps(changed))
        result = run("rules", "check", "model.orm.yaml", "questions.rules.yaml", "--population", path,
                     "--cases", "questions.cases.json", cwd=folder)
        assert result.returncode == 1, result.stderr
        assert [c["rows"] for c in json.loads(result.stdout)["cases"]] == [[{"count": n}] for n in counts]


def test_tool_hire_answer_is_separate(project):
    folder = project / "hire"
    check_answers(play(folder), "tools", [("first", 2), ("second", 1)])
    assert read(folder / "vocabulary.orm.json")["reference_populations"]
    for name in ("model.orm.yaml", "model.confirmed.orm.json", "round-01.reply.json"):
        assert not read(folder / name).get("reference_populations")


def test_an_exit_one_without_a_wrong_answer_is_refused(tmp_path, monkeypatch):
    replay = runpy.run_path(str(SCRIPT))["replay"]
    command = replay.__globals__["gnd"]

    def substitute(folder, *args, **kwargs):
        report = command(folder, *args, **kwargs)
        if args[:2] == ("rules", "check"):
            report["cases"][0] = {"case": "first", "question": "tools", "outcome": "unavailable"}
        return report

    monkeypatch.setitem(replay.__globals__, "gnd", substitute)
    monkeypatch.chdir(tmp_path.parent)
    with pytest.raises(SystemExit, match="wrong.json"):
        replay(Path(tmp_path.name))
    assert not (tmp_path / "correct.json").exists()


def test_workspace_refusal_precedes_any_write(tmp_path):
    model = tmp_path / "model.orm.yaml"
    model.write_text("existing work")
    done = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path)], check=False,
                          capture_output=True, text=True, timeout=120)
    assert done.returncode != 0 and not done.stdout and "Traceback" not in done.stderr
    assert list(tmp_path.iterdir()) == [model] and model.read_text() == "existing work"


def test_empty_workspace_argument_never_selects_cwd(tmp_path):
    done = subprocess.run([sys.executable, str(SCRIPT), ""], cwd=tmp_path, check=False,
                          capture_output=True, text=True, timeout=120)
    assert done.returncode == 2 and "workspace" in done.stderr and not done.stdout
    assert not list(tmp_path.iterdir())


def test_review_matches_whole_claims_and_each_family(tmp_path):
    example = runpy.run_path(str(SCRIPT))
    rules = tmp_path / "rules.md"
    rules.write_text((LENDING / "rules.md").read_text() + "The genre is art or history.\n")
    made = Run(tmp_path, [rules], seed=seed_text("urn:example:lending", rules), interval=1)
    reply = read(LENDING / "rules.reply.json")
    reply["open_questions"] = []
    reply["constraints"].append({"host": "model", "basis": "text-cue",
        "constraint": {"type": "value", "object_type": "genre", "allowed": ["art", "history"]},
        "cue": "is art or history", "quote": "The genre is art or history",
        "rationale": "The text lists two genres."})
    made.grow(made.write("rules.reply.json", reply), "rules")
    claims = [(row["host"], row["constraint"]) for row in reply["constraints"]]
    with pytest.raises(SystemExit, match="pending rules"):
        example["confirm"](tmp_path, [claims[0], claims[1], claims[1]])
    assert not (tmp_path / "decisions.json").exists()
    example["confirm"](tmp_path, list(reversed(claims)))
    reasons = {("name-keyed-entities", name): "The library assigns unique identifiers." for name in ("book", "loan")}
    for fact in reply["fact_types"]:
        if fact["id"] != "loan_of_book":
            reasons["unconstrained-fact-types", fact["id"]] = "No further restriction was supplied."
    borrowed = "member_borrowed_book_at_branch"
    families = {frozenset((borrowed, "book_shelved_at_branch")): "Loans may occur away from the shelf.",
                frozenset((borrowed, "member_registered_at_branch")): "Members can borrow at any branch."}
    example["review"](tmp_path, reasons, families=families)
    packet = read(tmp_path / "packet.json")
    assert {frozenset(row["members"]): row["reason"] for row in packet["families"]} == families


def test_guidance_separates_the_three_checks():
    spec = (SKILLS / "gnd-question-spec/SKILL.md").read_text()
    assert "write the rule in the binding" not in spec
    for token in ("aggregate", "unchecked", "unnamed", "--population", "gnd rules check"):
        assert token in spec
    for path in (SKILLS / "gnd-ontology/SKILL.md", ROOT / "docs/how-to/build-a-model-from-questions.md"):
        page = path.read_text()
        for token in ("--interval", "--record-review", "--rerun-of", "--marina", "gnd accept",
                      "gnd rules check", "gnd score", "reference population", "unchecked"):
            assert token in page
    howto = (ROOT / "docs/how-to/build-a-model-from-questions.md").read_text()
    reference = (SKILLS / "gnd-ontology/references/run-format.md").read_text()
    command = 'python .codex/skills/gnd-ontology/examples/specification_replay.py "$PWD/marina" --marina'
    assert command in reference and command in howto
    for name in ("gnd-decisions-v1", "gnd-resolutions-v1", "gnd-finder-keeps-v1", "evidence_sha256"):
        assert name in howto


def test_invalid_reply_stops_before_recording_or_applying(tmp_path):
    script = tmp_path / SCRIPT.name
    shutil.copyfile(SCRIPT, script)
    shutil.copytree(SCRIPT.parent / "marina", tmp_path / "marina")
    reply = tmp_path / "marina/gap.reply.json"
    changed = read(reply)
    changed["specification_gap"]["quote"] = "No such sentence in the document"
    reply.write_text(json.dumps(changed))
    folder = tmp_path / "output"
    result = subprocess.run([sys.executable, "-O", str(script), "--marina", str(folder)], check=False,
                            text=True, capture_output=True, timeout=60)
    assert result.returncode != 0 and not result.stdout
    assert "(exit 3)" in result.stderr and "Traceback" not in result.stderr
    assert read(folder / "run.json")["rounds"] == []
    assert not list(folder.glob("*.proposal.json")) and not (folder / "packet.json").exists()


def test_replay_read_budget(tmp_path):
    example = runpy.run_path(str(SCRIPT))
    cap = 4 * 1024 * 1024
    path = tmp_path / "reply.json"
    path.write_bytes(b"{}" + b" " * (cap - 2))
    start = time.monotonic()
    assert len(example["raw"](path)) == cap
    with path.open("ab") as stream:
        stream.write(b" ")
    with pytest.raises(ValueError):
        example["raw"](path)
    assert time.monotonic() - start < 5


def test_passing_report_with_a_substituted_row_is_refused(marina, tmp_path, monkeypatch):
    source, _, _ = marina
    for name in ("run.json", "model.orm.yaml", "model.confirmed.orm.json", "model.decisions.json",
                 "needs.json", "resolutions.json", "requests.md", "register.md"):
        shutil.copyfile(source / name, tmp_path / name)
    answers = runpy.run_path(str(SCRIPT))["answers"]
    command = answers.__globals__["gnd"]

    def substitute(folder, *args, **kwargs):
        report = command(folder, *args, **kwargs)
        if args[:2] == ("rules", "check") and report["counts"] == {"pass": 2}:
            report["cases"][1]["rows"] = [{"count": 4}]
        return report

    monkeypatch.setitem(answers.__globals__, "gnd", substitute)
    flags = ("--resolutions", tmp_path / "resolutions.json", "--keeps", source / "keeps.json")
    with pytest.raises(SystemExit, match="correct.json"):
        answers(tmp_path, "marina", flags, 5)
    assert (tmp_path / "wrong.json").is_file() and not (tmp_path / "correct.json").exists()
