"""Measure AF1 refusal and recovery at the receipt-bound public CLI."""

import csv
import io
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from replay_reported import digest, replay, write


def observe(work):
    replay(work)
    rules = work / "rules.tsv"
    receipt = work / "receipt.json"
    proposal = work / "close-proposal.json"
    original = rules.read_bytes()
    rows = list(csv.reader(io.StringIO(original.decode()), delimiter="\t"))
    controls = [
        ("body-only", "-5"),
        ("absent", "-26"),
        ("out-of-range", "-27"),
        ("padded", "-02"),
        ("uppercase", "?B"),
        ("internal-space", "? b"),
        ("wrong-support", None),
        ("empty", None),
        ("restored", None),
    ]
    result = []
    for case, figure in controls:
        changed = [row.copy() for row in rows]
        if figure is not None:
            changed[1][-1] = figure
        elif case == "wrong-support":
            changed[1][4] = "29"
        elif case == "empty":
            changed.clear()
        with rules.open("w", encoding="utf-8", newline="") as stream:
            csv.writer(stream, delimiter="\t", lineterminator="\n").writerows(changed)
        if case == "restored":
            assert rules.read_bytes() == original
        binding = json.loads(receipt.read_bytes())
        binding["rules_sha256"] = digest(rules)
        write(receipt, binding)
        process = subprocess.run(
            [
                sys.executable,
                "-m",
                "gnd",
                "import",
                "mined-rules",
                "model.json",
                rules.name,
                "--population",
                "population.json",
                "--reported",
                receipt.name,
                "--target",
                "amie",
                "--out",
                proposal.name,
                "--actor",
                "fixture",
                "--requested-at",
                "2026-01-01T00:00:00Z",
                "--format",
                "json",
            ],
            cwd=work,
            capture_output=True,
            check=False,
            text=True,
        )
        restored = case == "restored"
        assert process.returncode == (0 if restored else 3), process.stderr
        assert proposal.exists() == restored
        if figure is not None:
            assert "line 2: functional variable" in process.stderr
        observation = {
            "case": case,
            "figure": figure,
            "exit": process.returncode,
            "stderr": process.stderr.strip(),
            "receipt_sha256": digest(receipt),
            "rules_sha256": digest(rules),
            "proposal_exists": proposal.exists(),
        }
        if restored:
            observation["operations"] = len(json.loads(proposal.read_bytes())["operations"])
            assert observation["operations"] == 2
        result.append(observation)
    return result


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        print(json.dumps(observe(Path(directory)), indent=2))
