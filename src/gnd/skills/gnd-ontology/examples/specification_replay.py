"""Replay one small specification-mode run end to end, with the commands a host runs.

The material is made up: a shop that hires out tools. The script writes a
question specification (a needs file and a reviewed vocabulary with a closed
list and its definitions) and runs the three entry checks on it. It then
grows a model from one specification document with a prepared reply,
confirms the proposed rules, runs the checks that read the needs on the grown
model, clears the gap report and prints the readiness report. It exits 0 when
the run is ready.

Run it with the interpreter that has GND installed:

    python specification_replay.py [WORKSPACE]

Without WORKSPACE it works in a temporary folder and removes it afterwards.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

DOCUMENT = """# Tool hire

A customer hires tools. A customer is identified by an account number.
A tool is identified by its asset tag.
Each hire is of one tool by one customer. A hire is identified by its hire number.
Each hire has one period. The period is day or week.
Each hire is due back on one return date.
"""

#: Each object type: its id, its kind, its key or primitive, and the passage of the document that states it.
OBJECTS = [
    ("customer", "entity", "account_number", "A customer hires tools"),
    ("account_number", "value", "String", "A customer is identified by an account number"),
    ("tool", "entity", "asset_tag", "A tool is identified by its asset tag"),
    ("asset_tag", "value", "String", "A tool is identified by its asset tag"),
    ("hire", "entity", "hire_number", "Each hire is of one tool by one customer"),
    ("hire_number", "value", "String", "A hire is identified by its hire number"),
    ("period", "value", "String", "Each hire has one period"),
    ("return_date", "value", "Date", "Each hire is due back on one return date"),
]
#: Each fact type about a hire: its id, its reading, the other role player, its passage and the words that give the rule.
FACTS = [
    ("hire_by_customer", "{Hire} is by {Customer}", "customer", "Each hire is of one tool by one customer", "one customer"),
    ("hire_of_tool", "{Hire} is of {Tool}", "tool", "Each hire is of one tool by one customer", "one tool"),
    ("hire_has_period", "{Hire} has {Period}", "period", "Each hire has one period", "one period"),
    ("hire_due_on", "{Hire} is due back on {ReturnDate}", "return_date", "Each hire is due back on one return date",
     "one return date"),
]
PERIODS = {"day": "from collection until the shop closes on the same day",
           "week": "seven days from collection, returned by closing time on the seventh"}


def declared(identifier: str, kind: str, detail: str) -> dict:
    name = identifier.title().replace("_", "")
    more = {"reference": {"mode": "popular", "value_type": detail}} if kind == "entity" else {"primitive": detail}
    return {"id": identifier, "name": name, "kind": kind, **more}


def roles(player: str) -> list[dict]:
    return [{"object_type": "hire", "role_name": "hire"}, {"object_type": player, "role_name": player}]


def vocabulary() -> dict:
    """The reviewed vocabulary of the specification: what the questions are about, the closed list, its definitions."""
    def said(quote: str) -> dict:
        return {"source": "explicit", "status": "confirmed", "modality": "alethic", "provenance": {"user_quote": quote}}

    facts = [{"id": identifier, "reading": reading, "roles": roles(player),
              "constraints": [{"type": "uniqueness", "roles": ["hire"], **said(quote + ".")}]}
             for identifier, reading, player, quote, _cue in FACTS]
    facts.append({"id": "period_has_definition", "reading": "{Period} has {Definition}",
                  "roles": [{"object_type": "period", "role_name": "period"},
                            {"object_type": "definition", "role_name": "definition"}],
                  "constraints": [{"type": "uniqueness", "roles": ["period"], **said("Each period has one definition.")}]})
    return {"version": 5, "model_id": "urn:example:tool-hire:vocabulary",
            "source": {"kind": "text-conversation", "mode": "one-shot"},
            "object_types": [*(declared(identifier, kind, detail) for identifier, kind, detail, _quote in OBJECTS),
                             declared("definition", "value", "String")],
            "fact_types": facts,
            "constraints": [{"type": "value", "object_type": "period", "allowed": sorted(PERIODS),
                             **said("The period is day or week.")}]}


def reply() -> dict:
    """What a grower would answer for the document: the same declarations, each with the passage it rests on."""
    rules = [{"host": identifier, "basis": "text-cue", "constraint": {"type": "uniqueness", "roles": ["hire"]},
              "cue": cue, "quote": quote, "rationale": f"The text gives each hire {cue}."}
             for identifier, _reading, _player, quote, cue in FACTS]
    rules.append({"host": "model", "basis": "text-cue",
                  "constraint": {"type": "value", "object_type": "period", "allowed": sorted(PERIODS)},
                  "cue": "is day or week", "quote": "The period is day or week",
                  "rationale": "The text gives a closed list of two periods."})
    return {"document": "hire-rules.md",
            "object_types": [{**declared(identifier, kind, detail), "quote": quote}
                             for identifier, kind, detail, quote in OBJECTS],
            "fact_types": [{"id": identifier, "reading": reading, "roles": roles(player), "quote": quote}
                           for identifier, reading, player, quote, _cue in FACTS],
            "subtype_links": [], "constraints": rules, "derived_fact_types": [], "open_questions": []}


NEEDS = {"format": "gnd-needs-v1", "needs": [{
    "id": "week-hires-due",
    "question": "Which tools does a customer have on a week's hire, and when is each due back?",
    "parts": [{"name": "customer", "kind": "entity", "parameter": True}, {"name": "tool", "kind": "entity"},
              {"name": "due", "kind": "value", "primitive": "Date"}],
    "constants": {"period": "week"},
    "grain": "hire", "rows_per_instance": "many",
    "binding": {"body": [{"fact_type": "hire_by_customer", "bind": {"hire": "$h", "customer": "$customer"}},
                         {"fact_type": "hire_of_tool", "bind": {"hire": "$h", "tool": "$tool"}},
                         {"fact_type": "hire_has_period", "bind": {"hire": "$h", "period": "$period"}},
                         {"fact_type": "hire_due_on", "bind": {"hire": "$h", "return_date": "$due"}}],
                "head": {"customer": "$customer", "tool": "$tool", "due": "$due"}}}]}


def gnd(folder: Path, *arguments: object, allowed: tuple[int, ...] = (0,)) -> dict:
    """Run one GND command in FOLDER; its JSON output, or an empty mapping when it prints none."""
    command = [sys.executable, "-m", "gnd", *(str(argument) for argument in arguments)]
    done = subprocess.run(command, cwd=folder, capture_output=True, text=True, check=False)
    shown = " ".join(Path(str(argument)).name if isinstance(argument, Path) else str(argument) for argument in arguments)
    print(f"$ gnd {shown}   (exit {done.returncode})", file=sys.stderr)
    if done.returncode not in allowed:
        raise SystemExit(f"unexpected exit {done.returncode}: {done.stderr.strip() or done.stdout.strip()}")
    try:
        return json.loads(done.stdout)
    except ValueError:
        return {}


def write(path: Path, document: object) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(document if isinstance(document, str) else json.dumps(document, indent=1) + "\n", encoding="utf-8")
    return path


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replay(folder: Path) -> dict:
    # 1. The question specification: the needs, and the reviewed vocabulary with its catalogue of definitions.
    needs = write(folder / "needs.json", NEEDS)
    reviewed = vocabulary()
    catalogue = write(folder / "references" / "period.catalogue.pop.json", {
        "population": {"model": "../vocabulary.orm.json", "model_id": reviewed["model_id"], "source": "fixture",
                       "covers": ["period_has_definition"]},
        "facts": {"period_has_definition": [{"period": name, "definition": text} for name, text in sorted(PERIODS.items())]}})
    spec = write(folder / "vocabulary.orm.json", {**reviewed, "reference_populations": [{
        "id": "catalogue", "path": "references/period.catalogue.pop.json", "sha256": digest(catalogue),
        "fact_types": ["period_has_definition"]}]})

    # 2. The entry checks, on the specification. Growth starts only when all three exit 0.
    gnd(folder, "needs", "check", spec, needs)
    gnd(folder, "catalogue", "check", spec)
    listed = gnd(folder, "needs", "review", spec, needs)
    assert listed["constants_checked"] == 1 and listed["outside_closed_list"] == [], listed

    # 3. The run starts from an empty unattended root that declares the specification document. The document
    #    states the vocabulary in words, and growth declares it from the document, each declaration with its passage.
    document = write(folder / "hire-rules.md", DOCUMENT)
    model = write(folder / "model.orm.yaml", json.dumps({
        "version": 5, "model_id": "urn:example:tool-hire",
        "source": {"kind": "prose", "mode": "unattended", "reviewer": "none",
                   "documents": [{"sha256": digest(document), "label": document.name}]},
        "object_types": [], "fact_types": []}) + "\n")
    record = folder / "run.json"
    gnd(folder, "ontology", "run", "init", record, "--model", model, "--document", document, "--needs", needs,
        "--interval", 1)

    # 4. One round: the reply becomes a proposal, the proposal is previewed and applied, the round is recorded.
    #    A reply that reports a specification gap is recorded as held instead, and the run stops there.
    answer = write(folder / "round-01.reply.json", reply())
    proposal, preview = folder / "round-01.proposal.json", folder / "round-01.preview.json"
    gnd(folder, "evolve", "from-reply", model, answer, "--document", document, "--proposal-id", "round-01",
        "--actor", "agent:grower", "--at", "2026-12-14T09:00:00Z", "--out", proposal,
        "--round-file", folder / "round-01.round.json")
    common = ("--workspace", folder, "--records", folder / "records", "--policy", "additive")
    gnd(folder, "evolve", "preview", model, proposal, *common, "--out", preview)
    gnd(folder, "evolve", "apply", model, proposal, "--preview", preview, *common)
    gnd(folder, "ontology", "run", "round", record, "--reply", answer, "--round", "round-01", "--proposal", proposal,
        "--round-file", folder / "round-01.round.json")

    # 5. The checkpoint is due. Its packet lists the rules that await a decision; a reviewer confirms them.
    status = gnd(folder, "ontology", "run", "status", record)
    assert status["next"] == "review", status
    first = folder / "packet-before.json"
    gnd(folder, "ontology", "run", "checkpoint", record, "--out", first, allowed=(0, 1))
    pending = json.loads(first.read_text(encoding="utf-8"))["pending_rules"]
    assert len(pending) == len(FACTS) + 1, pending
    decisions = write(folder / "decisions.json", {
        "format": "gnd-decisions-v1", "root_sha256": digest(model),
        "decisions": [{"proposal": entry["proposal"], "decision": "confirm", "modality": "alethic"} for entry in pending]})
    gnd(folder, "ontology", "run", "decide", model, "--decisions", decisions)

    # 6. The checks that read the needs, now on the grown model: it declares what the specification's vocabulary
    #    declares, under the same ids, so the same needs file binds to it.
    gnd(folder, "needs", "check", model, needs)
    grown = gnd(folder, "needs", "review", model, needs)
    assert grown["constants_checked"] == 1 and grown["outside_closed_list"] == [], grown

    # 7. What the gap report still lists is cleared with a reason, item by item.
    report = gnd(folder, "ontology", "gap-report", record, allowed=(0, 1))
    reasons = {"name-keyed-entities": "the shop issues each of these numbers once"}
    kept = [{"kind": kind, "item": item["item"], "reason": reasons.get(kind, "reviewed and kept as it is")}
            for kind, section in report["kinds"].items() if kind != "open-questions"
            for item in section["items"] if not item["cleared"]]
    resolutions = write(folder / "resolutions.json", {"format": "gnd-resolutions-v1", "kept": kept, "open_questions": []})

    # 8. The checkpoint is recorded as reviewed, and the readiness report gives the headline. No two fact types of
    #    this model overlap, so no family needs an outcome.
    packet = folder / "packet.json"
    gnd(folder, "ontology", "run", "checkpoint", record, "--out", packet, "--resolutions", resolutions, "--record-review")
    assert json.loads(packet.read_text(encoding="utf-8"))["families"] == []
    return gnd(folder, "ontology", "run", "readiness", record, "--resolutions", resolutions)


def main(arguments: list[str]) -> int:
    if arguments:
        folder = Path(arguments[0]).resolve()
        folder.mkdir(parents=True, exist_ok=True)
        ready = replay(folder)
    else:
        with tempfile.TemporaryDirectory() as temporary:
            ready = replay(Path(temporary).resolve())
    print(json.dumps(ready, sort_keys=True))
    return 0 if ready.get("ready") else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
