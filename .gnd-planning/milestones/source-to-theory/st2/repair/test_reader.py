"""Exercise packet staging without starting any model sessions."""

import runpy
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent
host = runpy.run_path(str(ROOT.parent / "read_packet.py"))


@pytest.fixture
def staged(tmp_path, monkeypatch):
    case = tmp_path / "case"
    shutil.copytree(ROOT / "baseline", case)
    packet = tmp_path / "packet"
    monkeypatch.setattr(subprocess, "check_output", lambda args, **kw: b"{}\n")
    host["stage"](case, packet, "fake")
    return case, packet


@pytest.mark.parametrize(
    "name", ["model.json", "population.json", "source.txt", "schema.txt", "rows.jsonl"]
)
def test_reader_rejects_stale_inputs(staged, name):
    case, packet = staged
    assert set(host["checked_packet"](case, packet)) == {"source.txt", "schema.txt", "rows.jsonl"}
    path = (packet if name in {"schema.txt", "rows.jsonl"} else case) / name
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="stale"):
        host["checked_packet"](case, packet)


@pytest.mark.parametrize("result", [b" ", None])
def test_host_rejects_failed_and_empty_rendering(tmp_path, monkeypatch, result):
    def fake(args, **kwargs):
        if "verbalize" in args:
            if result is None:
                raise subprocess.CalledProcessError(1, args)
            return result
        return b"{}"

    monkeypatch.setattr(subprocess, "check_output", fake)
    packet = tmp_path / "packet"
    with pytest.raises((ValueError, subprocess.CalledProcessError)):
        host["stage"](ROOT / "baseline", packet, "fake")
    assert not packet.exists()


def test_packet_with_other_case_rendering(staged, tmp_path):
    case, packet = staged
    other = tmp_path / "second"
    shutil.copytree(case, other)
    (other / "source.txt").write_text("A different document.")
    with pytest.raises(ValueError, match="stale"):
        host["checked_packet"](other, packet)


@pytest.mark.parametrize(
    ("trace", "answer", "error"),
    [
        ('{"type":"turn.completed"}', "", "incomplete"),
        ("warning", "answer", "trace line 1"),
        ("[]", "answer", "trace line 1"),
        ('{"type":"item.completed","item":null}', "answer", "trace line 1"),
        (
            '{"type":"turn.completed"}\n{"type":"item.completed","item":{"type":"agent_message"}}\n{"type":"turn.completed"}',
            "answer",
            "incomplete",
        ),
        ('{"type":"item.completed","item":{"type":"agent_message"}}', "partial", "incomplete"),
        (
            (
                ' {"type":"item.completed","item":{"type":"command_execution"}}\n'
                '{"type":"item.completed","item":{"type":"agent_message"}}\n'
                '{"type":"turn.completed"}'
            ),
            "answer",
            "tool use",
        ),
        (
            ' {"type":"item.completed","item":{"type":"agent_message"}}\n{"type":"turn.completed"}',
            "answer",
            None,
        ),
    ],
)
def test_live_reader_requires_a_complete_tool_free_trace(
    tmp_path, monkeypatch, trace, answer, error
):
    destination = tmp_path / "review"
    monkeypatch.setattr(subprocess, "check_output", lambda *args, **kwargs: "test CLI")

    def run(cmd, **kwargs):
        (destination / "response.txt").write_text(answer)
        return subprocess.CompletedProcess(cmd, 0, trace, "")

    monkeypatch.setattr(subprocess, "run", run)
    if error:
        with pytest.raises(RuntimeError, match=error):
            host["run_session"]("review", {}, destination)
    else:
        host["run_session"]("review", {}, destination)

    assert (destination / "receipt.json").is_file()
