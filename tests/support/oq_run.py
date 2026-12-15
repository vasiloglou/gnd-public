"""Drive an ontology run in a workspace: the helper of the unit U4 tests.

``Run`` copies the documents beside a seed model, starts a run record, and
grows the model one reply at a time with the product's own commands:
``gnd evolve from-reply``, ``preview``, ``apply`` and ``gnd ontology run
round``. Nothing here knows a domain.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from support import oq_regression as case
from support.cli_runner import completed_text

ACTOR = "agent:grower"
AT = "2026-12-13T12:00:00Z"
REPO = Path(__file__).resolve().parents[2]
LENDING = REPO / "tests/fixtures/ontology-from-questions/other-domain/lending"


def run(*arguments: Any, cwd: Path | None = None):
    """The command run in process, with its streams as text; never a traceback."""
    result = completed_text(case.gnd(*arguments, cwd=cwd))
    assert "Traceback" not in result.stderr, result.stderr
    return result


def seed_text(model_id: str, document: Path) -> str:
    """An empty unattended root that declares DOCUMENT."""
    return json.dumps({"version": 5, "model_id": model_id,
                       "source": {"kind": "prose", "mode": "unattended", "reviewer": "none",
                                  "documents": [{"sha256": case.sha256_file(document), "label": document.name}]},
                       "object_types": [], "fact_types": []}) + "\n"


class Run:
    """One run in a workspace: ``model.orm.yaml``, ``run.json`` and the documents under ``spec/``."""

    def __init__(self, workspace: Path, documents: list[Path], *, seed: Path | str, needs: dict[str, Any] | Path | None = None,
                 document_type: str | None = None, interval: int | None = None) -> None:
        self.folder = workspace.resolve()
        (self.folder / "spec").mkdir(parents=True, exist_ok=True)
        self.model = self.folder / "model.orm.yaml"
        self.record = self.folder / "run.json"
        if isinstance(seed, Path):
            shutil.copyfile(seed, self.model)
        else:
            self.model.write_text(seed, encoding="utf-8")
        for document in documents:
            shutil.copyfile(document, self.folder / "spec" / document.name)
        arguments = ["ontology", "run", "init", self.record, "--model", self.model]
        for document in documents:
            arguments += ["--document", self.folder / "spec" / document.name]
        if needs is not None:
            target = self.folder / ("needs.json" if isinstance(needs, dict) else needs.name)
            if isinstance(needs, dict):
                target.write_text(json.dumps(needs), encoding="utf-8")
            else:
                shutil.copyfile(needs, target)
            arguments += ["--needs", target]
        if document_type is not None:
            arguments += ["--document-type", document_type]
        if interval is not None:
            arguments += ["--interval", str(interval)]
        started = run(*arguments, cwd=self.folder)
        assert started.returncode == 0, started.stderr
        self.reports: dict[str, dict[str, Any]] = {}

    def document(self, name: str) -> Path:
        return self.folder / "spec" / name

    def from_reply(self, reply: Path, round_id: str):
        """``gnd evolve from-reply`` for REPLY: the completed command."""
        name = json.loads(reply.read_text(encoding="utf-8"))["document"]
        return run("evolve", "from-reply", self.model, reply, "--document", self.document(name), "--proposal-id", round_id,
                   "--actor", ACTOR, "--at", AT, "--out", self.folder / f"{round_id}.proposal.json",
                   "--round-file", self.folder / f"{round_id}.round.json", cwd=self.folder)

    def apply(self, round_id: str, *, policy: str = "additive") -> None:
        proposal = self.folder / f"{round_id}.proposal.json"
        preview = self.folder / f"{round_id}.preview.json"
        common = ["--workspace", self.folder, "--records", self.folder / "records", "--policy", policy]
        previewed = run("evolve", "preview", self.model, proposal, *common, "--out", preview, cwd=self.folder)
        assert previewed.returncode == 0, previewed.stdout + previewed.stderr
        applied = run("evolve", "apply", self.model, proposal, "--preview", preview, *common, cwd=self.folder)
        assert applied.returncode == 0, applied.stdout + applied.stderr

    def record_round(self, reply: Path, round_id: str, *extra: Any, round_file: bool = True, proposal: bool | None = None):
        """Record the round; its proposal is named when it has one (PROPOSAL forces or withholds it)."""
        arguments = ["ontology", "run", "round", self.record, "--reply", reply, "--round", round_id, *extra]
        made = self.folder / f"{round_id}.proposal.json"
        if made.exists() if proposal is None else proposal:
            arguments += ["--proposal", made]
        if round_file:
            arguments += ["--round-file", self.folder / f"{round_id}.round.json"]
        return run(*arguments, cwd=self.folder)

    def grow(self, reply: Path, round_id: str) -> dict[str, Any]:
        """One whole round: the reply becomes a proposal, is applied and is recorded."""
        made = self.from_reply(reply, round_id)
        assert made.returncode == 0, made.stderr
        self.reports[round_id] = json.loads(made.stdout)
        self.apply(round_id)
        recorded = self.record_round(reply, round_id)
        assert recorded.returncode == 0, recorded.stderr
        return json.loads(recorded.stdout)

    def status(self) -> dict[str, Any]:
        result = run("ontology", "run", "status", self.record, cwd=self.folder)
        assert result.returncode == 0, result.stderr
        return json.loads(result.stdout)

    def gap_report(self, *extra: Any) -> tuple[int, dict[str, Any]]:
        result = run("ontology", "gap-report", self.record, *extra, cwd=self.folder)
        assert result.returncode in (0, 1), result.stderr
        return result.returncode, json.loads(result.stdout)

    def checkpoint(self, *extra: Any, name: str = "packet.json") -> tuple[int, dict[str, Any], dict[str, Any]]:
        """The exit code, the printed summary and the packet."""
        packet = self.folder / name
        result = run("ontology", "run", "checkpoint", self.record, "--out", packet, *extra, cwd=self.folder)
        assert result.returncode in (0, 1), result.stderr
        return result.returncode, json.loads(result.stdout), json.loads(packet.read_text(encoding="utf-8"))

    def keep_families(self, reason: str = "made up for the test", name: str = "keeps.json") -> Path:
        """A keeps file with a reason for every family the packet lists without an outcome."""
        _code, _summary, packet = self.checkpoint(name="families-packet.json")
        lacking = {row["group_id"] for row in packet["families"] if row["outcome"] is None}
        keeps = [{"group_id": group["group_id"], "evidence_sha256": group["evidence_sha256"], "reason": reason}
                 for group in packet["finder"]["groups"] if group["group_id"] in lacking]
        return self.write(name, {"format": "gnd-finder-keeps-v1", "keeps": keeps})

    def write(self, name: str, document: dict[str, Any]) -> Path:
        path = self.folder / name
        path.write_text(json.dumps(document), encoding="utf-8")
        return path


def regression_run(workspace: Path, replies: list[Path], *, needs_key: str) -> Run:
    """The regression case's run over REPLIES, in order, each reply's document admitted at the start."""
    documents: list[Path] = []
    for reply in replies:
        document = case.SPEC / json.loads(reply.read_text(encoding="utf-8"))["document"]
        if document not in documents:
            documents.append(document)
    made = Run(workspace, documents, seed=case.SEED, needs=case.project_needs(needs_key), document_type="document")
    for number, reply in enumerate(replies, 1):
        made.grow(reply, f"round-{number:02d}")
    return made


def lending_run(workspace: Path, *, needs: bool = True, document_type: str | None = None, interval: int | None = None) -> Run:
    """The made-up lending run with its first document grown."""
    made = Run(workspace, [LENDING / "rules.md", LENDING / "fees.md"],
               seed=seed_text("urn:example:lending", LENDING / "rules.md"),
               needs=LENDING / "lending.needs.yaml" if needs else None, document_type=document_type, interval=interval)
    made.grow(LENDING / "rules.reply.json", "rules")
    return made
