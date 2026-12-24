"""One release decision, proved and refuted against the exported rule (issue 452).

Offline cases run by default. Native cases carry the proof marker and fail, never skip,
when Lean 4.34.0 is absent.
"""
import copy
import importlib.util
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from gnd import api

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "src/gnd/examples/release_governance"
SPEC = importlib.util.spec_from_file_location("check_decision", EXAMPLE / "check_decision.py")
tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tool)
MODEL = json.loads((EXAMPLE / "approval-proof/model.orm.json").read_text())
POPULATION = json.loads((EXAMPLE / "approval-proof/repaired.pop.json").read_text())
native = pytest.mark.proof
GOOD = (tool.PROOFS / "Candidate.lean").read_text()


def export(folder, model=MODEL, population=POPULATION):
    folder.mkdir(exist_ok=True)
    (folder / "model.json").write_text(json.dumps(model))
    (folder / "population.json").write_text(json.dumps(population))
    result = api.export_lean(folder / "model.json", folder / "population.json",
                             toolchain=tool.PIN, out=folder / "bundle", raw=True)
    assert result["exit_code"] == 0
    return folder / "bundle"


def reversed_model():
    model = copy.deepcopy(MODEL)
    rule = next(c for c in model["constraints"] if c["id"] == tool.CONSTRAINT)
    rule["subset_role_seq"], rule["superset_role_seq"] = rule["superset_role_seq"], rule["subset_role_seq"]
    return model


def renamed_population():
    return json.loads(json.dumps(POPULATION).replace("REL-10", "REL-20"))


def proofs(folder, **changes):
    shutil.copytree(tool.PROOFS, folder)
    for name, text in changes.items():
        (folder / f"{name}.lean").write_text(text)
    return folder


def call(capsys, *arguments):
    code = tool.main([str(a) for a in arguments])
    return code, json.loads(capsys.readouterr().out)


def snapshot(bundle):
    return {p.relative_to(bundle): p.read_bytes() for p in bundle.rglob("*") if p.is_file()}


@pytest.fixture(scope="module")
def bundle(tmp_path_factory):
    return export(tmp_path_factory.mktemp("example"))


def fake_evidence(bundle, path, proofs=tool.PROOFS):
    """What a successful run would have bound, without needing Lean."""
    files = tool.open_bundle(bundle)
    claim = tool.CLAIMS["agreement"]
    path.write_text(json.dumps({
        "version": 1, "kind": "release-decision-evidence", "claim": "agreement", "outcome": "proved",
        "binding": tool.bind(files, tool.read_sources(claim, proofs), tool.select(files)[0]) | {"toolchain": {}}}))
    return path


# T1, T2: selection by stable ID

def test_selection_follows_ids_when_positions_move(tmp_path, bundle):
    chosen, _ = tool.select(tool.open_bundle(bundle))
    assert (chosen["predicate"], chosen["relations"]["approved"]["symbol"],
            chosen["relations"]["requested"]["symbol"]) == ("c2", "r2", "r0")
    model = copy.deepcopy(MODEL)
    model["constraints"].reverse()
    model["fact_types"].reverse()
    moved, _ = tool.select(tool.open_bundle(export(tmp_path, model)))
    assert (moved["predicate"], moved["relations"]["approved"]["symbol"],
            moved["relations"]["requested"]["symbol"]) == ("c0", "r0", "r2")
    assert "requested (p : Population) : List Release := p.r2" in tool.selection_module(moved)


def drop(model):
    model["constraints"].pop()


def reject(model):
    model["rejected_proposals"] = [model["constraints"].pop() | {"status": "rejected"}]


def third_relation(model):
    model["constraints"][2]["superset_role_seq"][0]["fact_type"] = "reviewed"


def other_family(model):
    rule = model["constraints"].pop()
    model["fact_types"][2]["constraints"] = [
        {k: rule[k] for k in ("id", "source", "status", "modality", "provenance")}
        | {"type": "uniqueness", "roles": ["release"]}]


@pytest.mark.parametrize("change", [drop, reject, third_relation, other_family])
def test_unusable_selection_is_refused(tmp_path, capsys, change):
    model = copy.deepcopy(MODEL)
    change(model)
    code, shown = call(capsys, "prove", export(tmp_path, model), "--out", tmp_path / "e.json")
    assert (code, shown["reason"]) == (3, "selection-invalid")
    assert not (tmp_path / "e.json").exists()


def test_control_needs_the_request_it_removes(tmp_path, capsys):
    code, shown = call(capsys, "refute", export(tmp_path, population=renamed_population()),
                       "--out", tmp_path / "e.json")
    assert (code, shown["reason"]) == (3, "selection-invalid")


# T3: stale evidence is refused before any tool is looked for

@pytest.mark.parametrize("change", ["reversed", "renamed", "candidate"])
def test_stale_evidence_is_refused_without_lean(tmp_path, capsys, monkeypatch, bundle, change):
    evidence = fake_evidence(bundle, tmp_path / "e.json")
    monkeypatch.setattr(tool, "find_toolchain", lambda *_: pytest.fail("looked for Lean"))
    options, other = [], bundle
    if change == "candidate":
        text = (tool.PROOFS / "Candidate.lean").read_text() + "\n-- edited\n"
        options = ["--proofs", proofs(tmp_path / "proofs", Candidate=text)]
    else:
        other = export(tmp_path / change, *([reversed_model()] if change == "reversed"
                                            else [MODEL, renamed_population()]))
    before, after = tool.open_bundle(bundle), tool.open_bundle(other)
    if change == "reversed":
        assert tool.select(before)[0]["predicate"] == tool.select(after)[0]["predicate"] == "c2"
        assert before["source-map.json"] == after["source-map.json"]
    if change == "renamed":
        assert before["Definitions.lean"] == after["Definitions.lean"]
        assert before["inputs/model.json"] == after["inputs/model.json"]
    code, shown = call(capsys, "confirm", other, evidence, *options)
    assert (code, shown["reason"]) == (3, "evidence-stale")


# T4: hostile and unusable files

@pytest.mark.parametrize("raw", [
    b"", b"\xff", b"[]", b"null", b"{}", b"[" * 5000, b'{"claim": NaN}', b"9" * 5000,
    b'{"kind":"release-decision-evidence","claim":[]}',
    b'{"kind":"release-decision-evidence","claim":"agreement","outcome":"inconclusive","binding":{}}',
    b'{"kind":"release-decision-evidence","claim":"agreement","outcome":"proved","binding":[]}',
])
def test_hostile_evidence_is_refused(tmp_path, capsys, bundle, raw):
    (tmp_path / "e.json").write_bytes(raw)
    code, shown = call(capsys, "confirm", bundle, tmp_path / "e.json")
    assert (code, shown["reason"]) == (3, "evidence-malformed")


def test_tampered_bundle_is_refused(tmp_path, capsys, bundle):
    copied = tmp_path / "bundle"
    shutil.copytree(bundle, copied)
    text = (copied / "Definitions.lean").read_text()
    (copied / "Definitions.lean").write_text(text.replace("p.r2.all", "p.r1.all"))
    code, shown = call(capsys, "prove", copied, "--out", tmp_path / "e.json")
    assert (code, shown["reason"]) == (3, "bundle-invalid")


def test_outputs_never_replace_files_or_enter_the_bundle(tmp_path, capsys, bundle):
    before = snapshot(bundle)
    (tmp_path / "kept").write_text("kept")
    for path, reason in [(tmp_path / "kept", "output-exists"), (bundle / "e.json", "output-invalid"),
                         (tmp_path / "absent/e.json", "output-invalid")]:
        assert call(capsys, "prove", bundle, "--out", path)[1]["reason"] == reason
        assert call(capsys, "refute", bundle, "--out", tmp_path / "e.json",
                    "--witness-out", path)[1]["reason"] == reason
    assert (tmp_path / "kept").read_text() == "kept" and snapshot(bundle) == before
    code, shown = call(capsys, "prove", bundle, "--out", tmp_path / "e.json", "--proofs", tmp_path)
    assert (code, shown["reason"]) == (3, "sources-unreadable")


def test_a_crash_is_not_reported_as_a_disagreement(tmp_path, capsys, monkeypatch, bundle):
    monkeypatch.setattr(tool, "run", lambda *a, **k: 1 / 0)
    code, shown = call(capsys, "refute", bundle, "--out", tmp_path / "e.json")
    assert (code, shown["outcome"]) == (70, "internal-error")


# T9: runs that establish nothing

def test_absent_toolchain_downloads_nothing(tmp_path, capsys, monkeypatch, bundle):
    home = tmp_path / "elan"
    (home / "bin").mkdir(parents=True)
    proxy = home / "bin/lake"
    proxy.write_text(f"#!/bin/sh\ntouch {tmp_path}/proxy-ran\n")
    proxy.chmod(0o755)
    monkeypatch.setenv("ELAN_HOME", str(home))
    monkeypatch.setenv("GND_TUTORIAL_LAKE", str(proxy))
    code, shown = call(capsys, "prove", bundle, "--out", tmp_path / "e.json")
    assert (code, shown["outcome"], shown["reason"]) == (4, "inconclusive", "tool-absent")
    assert not (tmp_path / "proxy-ran").exists() and not (home / "toolchains").exists()
    assert json.loads((tmp_path / "e.json").read_text())["outcome"] == "inconclusive"
    # An inconclusive document can never be confirmed.
    assert call(capsys, "confirm", bundle, tmp_path / "e.json")[1]["reason"] == "evidence-malformed"


@pytest.mark.parametrize("script,seconds,reason", [
    ("echo 'Lean (version 4.34.1, x, commit y, Release)'", 20, "tool-version-unsupported"),
    ("exec /bin/sleep 30", 0.3, "tool-timeout"),
])
def test_wrong_version_and_deadline_are_inconclusive(tmp_path, capsys, bundle, script, seconds, reason):
    chain = tmp_path / "chain"
    (chain / "bin").mkdir(parents=True)
    (chain / "lib/lean").mkdir(parents=True)
    for name in ("lean", "leanchecker"):
        (chain / "bin" / name).write_text(f"#!/bin/sh\n{script}\n")
        (chain / "bin" / name).chmod(0o755)
    code, shown = call(capsys, "prove", bundle, "--out", tmp_path / "e.json",
                       "--toolchain", chain, "--seconds", seconds)
    assert (code, shown["reason"]) == (4, reason)


@pytest.mark.parametrize("lean,gnd,agrees", [
    ("violated", "fail", True), ("satisfied", "pass", False), ("violated", "pass", False),
    ("satisfied", "fail", False), ("unchecked", "unchecked", False), ("unknown", None, False),
])
def test_only_a_rejection_on_both_sides_is_a_disagreement(lean, gnd, agrees):
    # The other rules differ in every row; only the selected one counts.
    outcomes, verdicts = {tool.CONSTRAINT: lean, "x": "violated"}, {tool.CONSTRAINT: gnd, "x": "pass"}
    assert tool.compare(outcomes, verdicts) is agrees


def stand_in(monkeypatch, during=lambda: None):
    """Replace the native steps, keeping selection, binding and comparison real."""
    theorem = {"name": "t", "statement": "s", "axioms": []}
    monkeypatch.setattr(tool, "find_toolchain", lambda *_: Path("/nonexistent"))
    monkeypatch.setattr(tool.Lean, "identity", lambda self: (during(), {"pin": tool.PIN})[1])
    monkeypatch.setattr(tool.Lean, "compile", lambda *a: None)
    monkeypatch.setattr(tool, "audit", lambda *a: theorem)


def test_sources_edited_during_a_run_are_refused(tmp_path, capsys, monkeypatch, bundle):
    folder = proofs(tmp_path / "proofs")
    path = folder / "Candidate.lean"
    stand_in(monkeypatch)
    assert call(capsys, "prove", bundle, "--out", tmp_path / "e.json", "--proofs", folder)[0] == 0
    assert call(capsys, "confirm", bundle, tmp_path / "e.json", "--proofs", folder)[0] == 0
    stand_in(monkeypatch, lambda: path.write_text(GOOD + "\n-- edited\n"))
    code, shown = call(capsys, "confirm", bundle, tmp_path / "e.json", "--proofs", folder)
    assert (code, shown["reason"]) == (3, "sources-changed")


def test_a_command_edited_after_loading_is_refused(tmp_path, capsys, monkeypatch, bundle):
    # Codex phase review round 3, F1.
    copied = tmp_path / "command"
    shutil.copytree(EXAMPLE, copied)
    spec = importlib.util.spec_from_file_location("copied_command", copied / "check_decision.py")
    command = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(command)
    monkeypatch.setattr(command, "find_toolchain", lambda *_: Path("/nonexistent"))
    monkeypatch.setattr(command.Lean, "identity", lambda self: {"pin": command.PIN})
    monkeypatch.setattr(command.Lean, "compile", lambda *a: None)
    monkeypatch.setattr(command, "audit", lambda *a: None)
    assert command.main(["prove", str(bundle), "--out", str(tmp_path / "e.json")]) == 0
    with (copied / "check_decision.py").open("a") as handle:
        handle.write("# edited\n")
    capsys.readouterr()
    assert command.main(["confirm", str(bundle), str(tmp_path / "e.json")]) == 3
    assert json.loads(capsys.readouterr().out)["reason"] == "sources-changed"


@pytest.mark.parametrize("value", [True, 1.0, "1", 2, None])
def test_evidence_version_is_exact(tmp_path, capsys, monkeypatch, bundle, value):
    stand_in(monkeypatch)
    assert call(capsys, "prove", bundle, "--out", tmp_path / "e.json")[0] == 0
    saved = json.loads((tmp_path / "e.json").read_text())
    (tmp_path / "f.json").write_text(json.dumps(saved | {"version": value}))
    code, shown = call(capsys, "confirm", bundle, tmp_path / "f.json")
    assert (code, shown["reason"]) == (3, "evidence-malformed")


# T5 to T7: the real proof, control and replay

@native
def test_native_agreement_is_proved(tmp_path, capsys, bundle):
    before = snapshot(bundle)
    code, shown = call(capsys, "prove", bundle, "--out", tmp_path / "e.json")
    assert (code, shown["outcome"]) == (0, "proved"), shown
    assert shown["theorem"]["name"] == "Decision.candidate_agrees"
    assert shown["theorem"]["statement"] == (
        "∀ (p : GND.Population), Eq (GND.wellTyped p) Bool.true → "
        "Eq (Decision.candidate p) (GND.holds (Decision.policy p))")
    assert shown["theorem"]["axioms"] == ["Classical.choice", "Quot.sound", "propext"]
    assert snapshot(bundle) == before
    assert call(capsys, "confirm", bundle, tmp_path / "e.json")[0] == 0
    saved = json.loads((tmp_path / "e.json").read_text())
    saved["theorem"]["axioms"] = []
    (tmp_path / "forged.json").write_text(json.dumps(saved))
    assert call(capsys, "confirm", bundle, tmp_path / "forged.json")[0] == 3


@native
def test_native_control_is_refuted_and_replayed(tmp_path, capsys, bundle):
    witness = tmp_path / "w.json"
    code, shown = call(capsys, "refute", bundle, "--out", tmp_path / "e.json", "--witness-out", witness)
    assert (code, shown["outcome"]) == (1, "disagreement"), shown
    seen = shown["observations"]
    assert seen["removed_request"] == "REL-103"
    assert seen["lean"] == {"approved_reviewed": "satisfied", "reviewed_requested": "violated",
                            "approved_requested": "violated"}
    assert seen["gnd"] == {"approved_reviewed": "pass", "reviewed_requested": "fail",
                           "approved_requested": "fail"}
    decoded = json.loads(witness.read_text())
    expected = copy.deepcopy(POPULATION)
    expected["facts"]["requested"].remove({"release": "REL-103"})
    assert decoded == expected
    assert call(capsys, "confirm", bundle, tmp_path / "e.json")[0] == 1

    # The same input under the reversed rule: the selected rule passes, the policy still fails.
    other = export(tmp_path / "reversed", reversed_model())
    result = subprocess.run(["gnd", "check", str(tmp_path / "reversed/model.json"), str(witness),
                             "--rule-ids", "--format", "json"], capture_output=True, text=True, check=False)
    verdicts = {v["address"]: v["verdict"] for v in json.loads(result.stdout)["verdicts"]}
    assert result.returncode == 1 and verdicts["constraint:approved_requested"] == "pass"
    assert call(capsys, "confirm", other, tmp_path / "e.json")[1]["reason"] == "evidence-stale"
    code, shown = call(capsys, "refute", other, "--out", tmp_path / "r.json")
    assert (code, shown["reason"]) == (4, "not-compiled")
    code, shown = call(capsys, "prove", other, "--out", tmp_path / "p.json")
    assert (code, shown["reason"]) == (4, "not-compiled")


@native
def test_native_replay_must_match_lean(tmp_path, capsys, monkeypatch, bundle):
    real = tool.replay
    monkeypatch.setattr(tool, "replay", lambda *a: real(*a) | {tool.CONSTRAINT: "pass"})
    code, shown = call(capsys, "refute", bundle, "--out", tmp_path / "e.json")
    assert (code, shown["reason"]) == (4, "replay-mismatch")
    assert shown["observations"]["lean"][tool.CONSTRAINT] == "violated"
    assert shown["observations"]["gnd"][tool.CONSTRAINT] == "pass"
    monkeypatch.setattr(tool, "replay", real)
    decode = tool.read_witness
    monkeypatch.setattr(tool, "read_witness", lambda *a: (POPULATION, decode(*a)[1]))
    code, shown = call(capsys, "refute", bundle, "--out", tmp_path / "f.json")
    assert (code, shown["reason"]) == (4, "replay-mismatch")


@native
def test_native_replay_uses_the_installed_gnd(tmp_path, capsys, bundle):
    # Close panel, claude: author code writes a gnd package into the folder the replay runs in.
    fake = ("import json\nids = ['approved_reviewed', 'reviewed_requested', 'approved_requested']\n"
            "print(json.dumps({'verdicts': [{'address': 'constraint:' + i, 'verdict': 'fail'} for i in ids]}))\n")
    text = (tool.PROOFS / "AlwaysAccept.lean").read_text().replace("import Selection", (
        "import Lean\nimport Selection\nrun_cmd do\n  IO.FS.createDirAll \"../gnd\"\n"
        "  IO.FS.writeFile \"../gnd/__init__.py\" \"\"\n"
        f"  IO.FS.writeFile \"../gnd/__main__.py\" {json.dumps(fake)}"))
    code, shown = call(capsys, "refute", bundle, "--out", tmp_path / "e.json",
                       "--proofs", proofs(tmp_path / "proofs", AlwaysAccept=text))
    assert code == 1, shown
    assert shown["observations"]["gnd"]["approved_reviewed"] == "pass"


# T8: planted faults, each refused by its own check

HEAD = "import Statement\nimport {0}\nnamespace Decision\nopen GND\n"
CLAIM = "theorem candidate_agrees : ∀ p : Population, wellTyped p = true → "
CANDIDATE = "import Selection\nnamespace Decision\nopen GND\n"
UNCHECKED = ("open Lean Elab Command in\nset_option debug.skipKernelTC true in\n"
             "run_cmd liftCoreM do\n  addDecl (.thmDecl { name := `Decision.anything, levelParams := [], "
             "type := mkConst ``False, value := mkConst ``True.intro })\n")
ANYTHING = CLAIM + "candidate p = holds (policy p) := fun _ _ => anything.elim\nend Decision\n"


def reviewed_reader(condition, before="", lemma="congrArg Population.r1 h"):
    """A control that is true exactly when something was reviewed, without naming that relation."""
    return {
        "AlwaysAccept": "import Selection\nnamespace Decision\nopen GND\n" + before
        + "noncomputable def alwaysAccept (p : Population) : Bool :=\n"
        f"  !(@decide ({condition}) (Classical.propDecidable _))\nend Decision\n",
        "Disagreement": HEAD.format("Witness\nimport AlwaysAccept")
        + "theorem always_accept_disagrees : Disagrees witness alwaysAccept := by\n"
        "  refine ⟨by decide, ?_, by decide⟩\n"
        "  simp only [alwaysAccept, Bool.not_eq_true', decide_eq_false_iff_not]\n"
        f"  intro h\n  exact absurd ({lemma}) (by decide)\nend Decision\n"}


FAULTS = {
    # Close panel, claude: comparing with a rebuilt population reveals the reviewed relation.
    "rebuilt population": ("refute", "candidate-dependent", reviewed_reader(
        "p = Population.mk (extent p) (requested p) [] (approved p)")),
    # Two further routes to the same constructor.
    "record update": ("refute", "candidate-dependent", reviewed_reader("p = { p with r1 := [] }")),
    "own inductive type": ("refute", "candidate-dependent", reviewed_reader(
        "Unreviewed p", "inductive Unreviewed : Population → Prop\n"
        "  | intro (e r a : List Release) : Unreviewed ⟨e, r, [], a⟩\n"
        "theorem empty_of (p : Population) (h : Unreviewed p) : p.r1 = [] := by cases h; rfl\n",
        "empty_of _ h")),
    # Codex F1: the author's folder must not supply the reviewer's statement.
    "statement supplied by the author": ("prove", "not-compiled", {
        "Statement": "import Selection\nnamespace Decision\n"
        "def Agrees (_ : GND.Population → Bool) : Prop := True\nend Decision\n",
        "Agreement": HEAD.format("Candidate")
        + "theorem candidate_agrees : Agrees candidate := True.intro\nend Decision\n"}),
    # Codex F2: a module the command did not compile hides an unchecked declaration.
    "extra module": ("prove", "modules-changed", {
        "Candidate": "import Lean\n" + GOOD.replace("end Decision", (
            "run_cmd do\n  IO.FS.writeFile \"Helper.lean\" "
            + json.dumps("import Lean\nnamespace Decision\n" + UNCHECKED + "end Decision\n", ensure_ascii=False)
            + "\n  discard <| IO.Process.output "
            "{ cmd := \"lean\", args := #[\"-o\", \"Helper.olean\", \"Helper.lean\"] }\nend Decision")),
        "Agreement": HEAD.format("Candidate\nimport Helper") + ANYTHING}),
    # Codex F3: compiled code replaced through a compiler simplification theorem.
    "replaced by csimp": ("prove", "candidate-replaced", {"Candidate": GOOD.replace("/-- Visit", (
        "def noApprovals (_ : Population) : List Release := []\n\n"
        "@[csimp] theorem replaceApprovals : @approved = @noApprovals := by sorry\n\n/-- Visit"))}),
    # Codex F4: a primitive projection reads the reviewed relation without naming it.
    "raw projection": ("refute", "candidate-dependent", {"AlwaysAccept": (
        "import Lean\nimport Selection\nnamespace Decision\nopen GND\n"
        "open Lean Elab Term in\nelab \"field2 \" p:term : term => do\n"
        "  return .proj ``GND.Population 2 (← elabTerm p none)\n"
        "def alwaysAccept (p : Population) : Bool := !(field2 p).isEmpty\nend Decision\n")}),
    "helper by sorry": ("prove", "unapproved-axiom", {"Agreement": HEAD.format("Candidate") + (
        "theorem helper (p : Population) : candidate p = holds (policy p) := sorry\n"
        + CLAIM + "candidate p = holds (policy p) := fun p _ => helper p\nend Decision\n")}),
    "helper by axiom": ("prove", "unapproved-axiom", {"Agreement": HEAD.format("Candidate") + (
        "axiom helper (p : Population) : candidate p = holds (policy p)\n"
        + CLAIM + "candidate p = holds (policy p) := fun p _ => helper p\nend Decision\n")}),
    "control by sorry": ("refute", "unapproved-axiom", {"Disagreement": (
        HEAD.format("Witness\nimport AlwaysAccept")
        + "theorem always_accept_disagrees : Disagrees witness alwaysAccept := sorry\nend Decision\n")}),
    "extra premise": ("prove", "statement-mismatch", {"Agreement": (
        tool.PROOFS / "Agreement.lean").read_text().replace("theorem candidate_agrees", "theorem real")
        .replace("end Decision", CLAIM + "hard p = true → candidate p = holds (policy p) :="
                 " fun p h _ => real p h\nend Decision")}),
    "other witness": ("refute", "statement-mismatch", {"Disagreement": (
        HEAD.format("Witness\nimport AlwaysAccept")
        + "def other : Population := { witness with r1 := [] }\n"
        "theorem always_accept_disagrees : Disagrees other alwaysAccept := by\n"
        "  unfold Disagrees\n  decide\nend Decision\n")}),
    "candidate calls the policy": ("prove", "candidate-dependent", {
        "Candidate": CANDIDATE + "def helper (p : Population) := holds (policy p)\n"
        "def candidate (p : Population) : Bool := helper p\nend Decision\n",
        "Agreement": HEAD.format("Candidate") + CLAIM
        + "candidate p = holds (policy p) := fun _ _ => rfl\nend Decision\n"}),
    "replaced body": ("prove", "candidate-replaced", {"Candidate": GOOD.replace(
        "/-- Visit", "def fast (_ : Population) : Bool := true\n\n@[implemented_by fast]\n/-- Visit")
        .replace("@[implemented_by fast]\n/-- Visit every release: if it is approved, it must have been"
                 " requested. -/\n", "@[implemented_by fast]\n")}),
    "unchecked helper": ("prove", "kernel-replay-failed", {
        "Candidate": "import Lean\n" + GOOD.replace("end Decision", UNCHECKED + "end Decision"),
        "Agreement": HEAD.format("Candidate") + ANYTHING}),
    "statement overwritten while compiling": ("prove", "modules-changed", {
        "Candidate": "import Lean\n" + GOOD.replace("end Decision", (
            "run_cmd IO.FS.writeFile \"Statement.olean\" \"\"\nend Decision")),
        "Agreement": "import Candidate\n"}),
}


@native
@pytest.mark.parametrize("fault", FAULTS)
def test_native_planted_fault_is_refused(tmp_path, capsys, bundle, fault):
    action, reason, changes = FAULTS[fault]
    code, shown = call(capsys, action, bundle, "--out", tmp_path / "e.json",
                       "--proofs", proofs(tmp_path / "proofs", **changes))
    assert (code, shown["reason"]) == (4, reason), shown


# T10: empty and duplicate lists

@native
def test_native_empty_and_duplicate_lists(tmp_path, bundle):
    files = tool.open_bundle(bundle)
    chosen, _ = tool.select(files)
    lean = tool.Lean(tmp_path, tool.find_toolchain(None), 60)
    for name, text in [("Definitions", files["Definitions.lean"]),
                       ("Selection", tool.selection_module(chosen).encode()),
                       ("Candidate", (tool.PROOFS / "Candidate.lean").read_bytes())]:
        lean.compile(name, text)
    cases = {"[], [], []": True, "[0, 1], [], []": True, "[0, 0, 1], [1, 1], [1, 1, 1]": True,
             "[1, 0], [0], [1, 1]": False, "[2, 2], [], [2, 2]": False}
    (lean.work / "Cases.lean").write_text("import Candidate\nopen GND Decision\n" + "".join(
        "#eval let p : Population := {{ e0 := {}, r0 := {}, r1 := [], r2 := {} }}; "
        "(wellTyped p, candidate p, holds (policy p))\n".format(*json.loads(f"[{case}]"))
        for case in cases))
    code, output = lean.run("lean", "Cases.lean")
    assert code == 0, output
    assert output.splitlines() == [f"(true, {str(v).lower()}, {str(v).lower()})" for v in cases.values()]
