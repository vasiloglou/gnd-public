"""A finished or stopped session is described without softening its rejection."""
import json
import shutil

import pytest
from support import v71_session_cases as v71
from test_rf1_session_pins import _fresh

from gnd import disclosure
from gnd.exp.incomplete_attempt import RunRefused, describe_run


def tree(root):
    return {path.relative_to(root): path.read_bytes() if path.is_file() else None for path in root.rglob("*")}


def finished(variant, folder):
    """A real session of the shared v7 corpus, with the evidence it kept."""
    result = v71.session_case({"parameters": {"variant": variant}, "branch": "B00"}, v71.bundle("dispatch", folder / "b"))
    run = result["_run_root"]
    return run.parent.parent, run, result


@pytest.mark.parametrize("variant", ["tie", "distinct-rejected", "earlier-better", "a-b-a", "same-candidate"])
def test_a_rejected_session_stays_rejected_and_a_tie_keeps_the_earliest(variant, tmp_path):
    root, run, result = finished(variant, tmp_path)
    before = tree(root)
    described = describe_run(root, run.name)
    assert tree(root) == before
    assert described["accepted"] is False
    assert described["disposition"] == result["disposition"] != "accepted"
    assert described["best_attempt"]["attempt"] == 1
    case, = described["best_attempt"]["cases"]
    assert case["payload_exit"] == case["hints"]["exit_code"]
    assert case["accepted"] is False
    assert case["hints"]["hints"] or case["missing_facts"]


def test_a_walk_and_a_reference_model_are_described(tmp_path):
    root, run, _result = finished("transition-reference", tmp_path)
    case, = describe_run(root, run.name)["best_attempt"]["cases"]
    assert case["hints"]["audience"] == "operator"


def test_the_unmet_rule_of_a_rejected_session_is_cited(tmp_path):
    source = v71.bundle("dispatch", tmp_path / "b")
    source["ids"]["row1"]["units"] = 0
    result = v71.session_case({"parameters": {"variant": "same-candidate"}, "branch": "B00"}, source)
    run = result["_run_root"]
    described = describe_run(run.parent.parent, run.name)
    assert (described["accepted"], described["disposition"]) == (False, "stagnation")
    case, = described["best_attempt"]["cases"]
    assert (case["accepted"], case["payload_exit"]) == (False, 1)
    hint, = case["hints"]["hints"]
    assert (hint["rule"], hint["state"]) == ("dispatch_positive", "violated")
    assert hint["quote"]


@pytest.mark.parametrize("content", [b"{}", b"[]", b"", b"{", b'{"invocation":3}', b"null"])
def test_a_damaged_attempt_record_is_refused(content, session):
    root, run = session(7)
    attempt = run / "attempts/0001/attempt.json"
    attempt.chmod(0o600)
    attempt.write_bytes(content)
    with pytest.raises(RunRefused):
        describe_run(root, run.name)


@pytest.fixture(scope="module")
def sessions(tmp_path_factory):
    """One finished session of each supported contract, built once."""
    built = {}
    for version in (7, 8):
        with pytest.MonkeyPatch.context() as patch:
            bundle, run, _ = _fresh(version, tmp_path_factory.mktemp(f"v{version}"), patch)
            built[version] = bundle.root, run.name
    return built


@pytest.fixture
def session(sessions, tmp_path):
    def copy(version):
        root, run = sessions[version]
        target = tmp_path / root.name
        shutil.copytree(root, target, symlinks=True)
        return target, target / "runs" / run
    return copy


@pytest.mark.parametrize("version", [7, 8])
def test_a_finished_session_is_described_and_untouched(version, session):
    root, run = session(version)
    result = json.loads((run / "result.json").read_bytes())
    before = tree(root)
    described = describe_run(root, run.name)
    assert tree(root) == before
    assert described["disposition"] == result["disposition"]
    assert described["accepted"] is (result["disposition"] == "accepted")
    assert described["attempts"] == result["attempt_count"]
    assert described["best_attempt"]["attempt"] == result["best_attempt"]
    assert described["best_attempt"]["cases"]


@pytest.mark.parametrize("version", [7, 8])
def test_a_session_without_a_result_is_never_accepted(version, session):
    root, run = session(version)
    (run / "result.json").unlink()
    described = describe_run(root, run.name)
    assert (described["disposition"], described["accepted"]) == (None, False)
    assert described["best_attempt"] is not None


def test_an_edited_result_is_refused(session):
    root, run = session(7)
    path = run / "result.json"
    original = json.loads(path.read_bytes())
    other = "budget-exhausted" if original["disposition"] == "accepted" else "accepted"
    for change in ({"disposition": other}, {"best_candidate_sha256": "0" * 64}, {"contract_sha256": "0" * 64},
                   {"attempt_count": original["attempt_count"] + 1}):
        path.write_text(json.dumps({**original, **change}))
        with pytest.raises(RunRefused):
            describe_run(root, run.name)


def test_changed_evidence_and_a_session_stopped_during_an_attempt_are_refused(session):
    root, run = session(7)
    launch = run / "launches" / "9999.json"
    launch.write_text("{}")
    with pytest.raises(RunRefused) as refused:
        describe_run(root, run.name)
    assert "uncommitted launch intent" in str(refused.value.__cause__)
    launch.unlink()
    (run / ".staging" / "0002").mkdir()
    with pytest.raises(RunRefused) as refused:
        describe_run(root, run.name)
    assert "staging" in str(refused.value.__cause__)
    (run / ".staging" / "0002").rmdir()
    attempt = run / "attempts/0001/attempt.json"
    attempt.chmod(0o600)
    attempt.write_bytes(attempt.read_bytes().replace(b"0001", b"0009", 1))
    with pytest.raises(RunRefused):
        describe_run(root, run.name)


@pytest.mark.parametrize("name", ["run-9999", "", ".", "..", "../runs/run-0001", "a/b", "a\0b", 3])
def test_an_unknown_run_is_refused_and_not_created(name, session):
    root, _run = session(7)
    before = tree(root)
    with pytest.raises(RunRefused):
        describe_run(root, name)
    assert tree(root) == before


def test_a_partial_run_is_not_completed(session):
    root, run = session(7)
    (run / ".staging").rmdir()
    with pytest.raises(RunRefused):
        describe_run(root, run.name)
    assert not (run / ".staging").exists()


def test_an_older_contract_is_refused(tmp_path, monkeypatch):
    built, run, _ = _fresh(2, tmp_path, monkeypatch)
    with pytest.raises(RunRefused, match="contracts 7 and 8"):
        describe_run(built.root, run.name)


def test_customer_mode_refuses(tmp_path):
    with disclosure.invocation("customer"), pytest.raises(disclosure.DisclosureRefused):
        describe_run(tmp_path, "run-0001")


def test_an_accepted_session_whose_ranking_prefers_a_rejected_attempt(tmp_path):
    source = v71.bundle("dispatch", tmp_path / "b")
    source["contract"]["ranking"] = [{"metric": "alethic_failures", "direction": "min"}]
    result = v71.session_case({"parameters": {}, "branch": "B00"}, source)
    run = result["_run_root"]
    described = describe_run(run.parent.parent, run.name)
    assert (described["accepted"], described["accepted_attempt"], described["attempts"]) == (True, 2, 2)
    assert described["best_attempt"]["attempt"] == 1
    case, = described["best_attempt"]["cases"]
    assert case["accepted"] is False


def test_a_result_that_names_another_ending_is_refused(tmp_path):
    root, run, result = finished("same-candidate", tmp_path)
    assert result["disposition"] == "stagnation"
    path = run / "result.json"
    path.chmod(0o600)
    path.write_text(json.dumps({**json.loads(path.read_bytes()), "disposition": "budget-exhausted"}))
    with pytest.raises(RunRefused, match="does not agree"):
        describe_run(root, run.name)


def test_a_case_its_judges_rejected_is_not_accepted(tmp_path, monkeypatch):
    import sys

    import tests.support
    from tests import test_public_v71_full_judgments as closure

    for name, module in (("v71_judgment_cases", closure._JUDGMENTS), ("v71_session_cases", closure._SESSIONS)):
        monkeypatch.setitem(sys.modules, "tests.support." + name, module)
        monkeypatch.setattr(tests.support, name, module, raising=False)
    built = closure._JUDGMENTS.session_case(
        {"domain": "dispatch", "mode": "session", "parameters": {"variant": "policy-negative"}},
        closure._JUDGMENTS.bundle("dispatch", tmp_path))
    described = describe_run(built["_root"], built["_run"].name)
    case, = described["best_attempt"]["cases"]
    assert (case["payload_exit"], case["hints"]["hints"], case["missing_facts"]) == (0, [], [])
    assert (described["accepted"], case["accepted"], case["judgment_admitted"]) == (False, False, False)


def test_a_linked_run_directory_is_refused(session, tmp_path):
    root, run = session(7)
    (run / "attempts").rename(tmp_path / "elsewhere")
    (run / "attempts").symlink_to(tmp_path / "elsewhere")
    with pytest.raises(RunRefused, match="not a real directory"):
        describe_run(root, run.name)


def test_a_refusal_does_not_repeat_a_retained_file_name(session):
    root, run = session(7)
    folder = run / "attempts/0001/candidate"
    folder.chmod(0o700)
    (folder / "SECRET-TICKET-314159").symlink_to(root)
    with pytest.raises(RunRefused) as refused:
        describe_run(root, run.name)
    assert "SECRET" not in str(refused.value)
