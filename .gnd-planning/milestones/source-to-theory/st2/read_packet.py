"""Run a fresh account-backed, tool-disabled reader on one explicit packet."""
import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def read_packet(instructions, attachments, destination):
    destination.mkdir(parents=True, exist_ok=False)
    prompt = instructions.read_text() + "\n\nAttached data follow as a JSON object.\n" + json.dumps(
        {name: path.read_text() for name, path in attachments.items()}, ensure_ascii=False
    )
    (destination / "input.txt").write_text(prompt)
    with TemporaryDirectory(prefix="gnd-reader-") as empty:
        cmd = [
            "codex", "exec", "--ignore-user-config", "--ignore-rules", "--ephemeral",
            "--skip-git-repo-check", "-C", empty, "-s", "read-only", "-m", "gpt-6.2-sol",
            "-c", 'model_reasoning_effort="medium"', "-c", 'web_search="disabled"',
            "-c", 'project_doc_max_bytes=0', "--disable", "plugins", "--disable", "multi_agent",
            "--disable", "multi_agent_v2", "--disable", "shell_tool", "--disable", "unified_exec",
            "--json", "-o", str((destination / "response.txt").resolve()), "-"
        ]
        result = subprocess.run(cmd, input=prompt, text=True, capture_output=True, cwd=empty)
    events = [json.loads(line) for line in result.stdout.splitlines() if line.startswith("{")]
    items = [e.get("item", {}).get("type") for e in events if "item" in e]
    trace = {"model": "gpt-6.2-sol", "effort": "medium", "exit": result.returncode,
             "usage": [e["usage"] for e in events if "usage" in e], "items": items}
    (destination / "receipt.json").write_text(json.dumps(trace, indent=2) + "\n")
    if result.returncode or not (destination / "response.txt").is_file():
        raise RuntimeError(result.stderr[-1000:] + str([e for e in events if e.get("type") in {"error","turn.failed"}])[-600:])
    if set(items) - {"agent_message", "reasoning", "plan_update"}:
        raise RuntimeError("unexpected tool use in reader trace")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instructions", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("files", type=Path, nargs="+")
    a = parser.parse_args()
    read_packet(a.instructions, {p.name: p for p in a.files}, a.destination)
