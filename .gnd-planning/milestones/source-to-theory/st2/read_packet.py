"""Run a fresh account-backed, tool-disabled reader on one explicit packet."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


def run_session(instructions, attachments, destination):
    cli_version = subprocess.check_output(["codex", "--version"], text=True).strip()
    destination.mkdir(parents=True, exist_ok=False)
    prompt = (
        instructions
        + "\n\nAttached data follow as a JSON object.\n"
        + json.dumps(attachments, ensure_ascii=False)
    )
    (destination / "input.txt").write_text(prompt)
    with TemporaryDirectory(prefix="gnd-reader-") as empty:
        cmd = [
            "codex",
            "exec",
            "--ignore-user-config",
            "--ignore-rules",
            "--ephemeral",
            "--skip-git-repo-check",
            "-C",
            empty,
            "-s",
            "read-only",
            "-m",
            "gpt-6.2-sol",
            "-c",
            'model_reasoning_effort="medium"',
            "-c",
            'web_search="disabled"',
            "-c",
            "project_doc_max_bytes=0",
            "--disable",
            "plugins",
            "--disable",
            "multi_agent",
            "--disable",
            "multi_agent_v2",
            "--disable",
            "shell_tool",
            "--disable",
            "unified_exec",
            "--json",
            "-o",
            str((destination / "response.txt").resolve()),
            "-",
        ]
        result = subprocess.run(
            cmd, input=prompt, text=True, capture_output=True, cwd=empty, check=False
        )
    events = []
    bad_line = None
    for number, line in enumerate(result.stdout.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except ValueError:
            bad_line = number
            break
        if (
            not isinstance(event, dict)
            or not isinstance(event.get("type"), str)
            or (
                "item" in event
                and (
                    not isinstance(event["item"], dict)
                    or not isinstance(event["item"].get("type"), str)
                )
            )
        ):
            bad_line = number
            break
        events.append(event)
    items = [e.get("item", {}).get("type") for e in events if "item" in e]
    trace = {
        "cli_version": cli_version,
        "model": "gpt-6.2-sol",
        "effort": "medium",
        "exit": result.returncode,
        "usage": [e["usage"] for e in events if "usage" in e],
        "items": items,
    }
    if bad_line is not None:
        trace["malformed_trace_line"] = bad_line
    (destination / "receipt.json").write_text(json.dumps(trace, indent=2) + "\n")
    if bad_line is not None:
        raise RuntimeError(f"malformed reader trace line {bad_line}")
    failure_events = [e for e in events if e.get("type") in {"error", "turn.failed"}]
    if result.returncode or failure_events:
        raise RuntimeError(result.stderr[-1000:] + str(failure_events)[-600:])
    if set(items) - {"agent_message", "reasoning"}:
        raise RuntimeError("unrecognized reader item or unexpected tool use in reader trace")
    response = destination / "response.txt"
    if (
        not events
        or events[-1].get("type") != "turn.completed"
        or sum(e["type"] == "turn.completed" for e in events) != 1
        or sum(e["type"] == "turn.started" for e in events) > 1
        or not any(
            e.get("type") == "item.completed" and e.get("item", {}).get("type") == "agent_message"
            for e in events
        )
        or not response.is_file()
        or not response.read_text().strip()
    ):
        raise RuntimeError("incomplete reader response or event trace")


def fingerprints(files):
    return {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}


def stage(case, destination, cli, allow_vacuous=False):
    """Render an immutable snapshot. Only successful, nonempty outputs get a receipt."""
    files = {
        name: (case / name).read_bytes() for name in ("source.txt", "model.json", "population.json")
    }
    if not files["source.txt"].strip():
        raise ValueError("empty source")
    with TemporaryDirectory() as tmp:
        for name, data in files.items():
            (Path(tmp) / name).write_bytes(data)
        validate = ["validate", "model.json"]
        if json.loads(files["model.json"]).get("source", {}).get("mode") == "unattended":
            validate.extend(["--document", "source.txt", "--require-documents"])

        def run(args):
            return subprocess.check_output([cli, *args], cwd=tmp)

        run(validate)
        check_args = ["check", "model.json", "population.json", "--format", "json"]
        if allow_vacuous:
            check_args.append("--allow-vacuous")
        check = run(check_args)
        for name, args in [
            ("schema.txt", ["verbalize", "model", "model.json"]),
            (
                "rows.jsonl",
                ["verbalize", "population", "model.json", "population.json", "--format", "jsonl"],
            ),
        ]:
            files[name] = run(args)
            if not files[name].strip():
                raise ValueError(f"empty rendering {name}")
    destination.mkdir(parents=True, exist_ok=False)
    for name, data in files.items():
        (destination / name).write_bytes(data)
    (destination / "check.json").write_bytes(check)
    (destination / "digests.json").write_text(json.dumps(fingerprints(files), indent=2) + "\n")


def checked_packet(case, packet):
    files = {
        name: (case / name).read_bytes() for name in ("source.txt", "model.json", "population.json")
    }
    for name in ("schema.txt", "rows.jsonl"):
        files[name] = (packet / name).read_bytes()
    if not all(data.strip() for data in files.values()):
        raise ValueError("empty packet input")
    if fingerprints(files) != json.loads((packet / "digests.json").read_text()):
        raise ValueError("stale packet")
    return {name: files[name].decode() for name in ("source.txt", "schema.txt", "rows.jsonl")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("packet", type=Path)
    parser.add_argument("instructions", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--gnd", default="gnd")
    parser.add_argument(
        "--allow-vacuous",
        action="store_true",
        help="Retain the vacuity report for a source with no witness to its conditional rule",
    )
    args = parser.parse_args()
    stage(args.case, args.packet, args.gnd, args.allow_vacuous)
    run_session(
        args.instructions.read_text(), checked_packet(args.case, args.packet), args.destination
    )
