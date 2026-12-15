"""Replay specification mode offline, then check a wrong and a correct answer.

    python specification_replay.py [WORKSPACE] [--marina]

The default shop example starts at the three entry checks. The marina
starts at growth and demonstrates a held round and an unchecked count.
Supply an empty directory to retain the documents, reports and commands'
inputs. Otherwise the temporary directory is removed on exit.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import shlex
import sys
import tempfile
from pathlib import Path

from gnd import disclosure
from gnd.artifacts import canonical_json_bytes
from gnd.json_input import bounded_json
from gnd.process import ProcessLimits, run_bounded_process
from gnd.question_inputs import CASES_FORMAT, load_cases
from gnd.safefs import read_bytes_bounded

CAP = 4 * 1024 * 1024
LIMITS = ProcessLimits(timeout_seconds=30, terminate_grace_seconds=1, stdin_limit_bytes=0,
                       stdout_limit_bytes=CAP, stderr_limit_bytes=CAP, total_output_limit_bytes=CAP)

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


def require(condition, step):
    if not condition:
        raise SystemExit(f"Replay stopped at {step}")


def gnd(folder: Path, *arguments: object, exit_code=0, text=False) -> dict:
    """Run one bounded command and check its exit before reading any report."""
    # Path arguments belong to the caller. Strings are already CLI tokens.
    folder = folder.resolve()
    arguments = tuple(a.resolve() if isinstance(a, Path) else a for a in arguments)
    argv = (sys.executable, "-m", "gnd", *map(str, arguments))
    done = asyncio.run(run_bounded_process(argv, cwd=folder, env=disclosure.forward(),
                       disclosed_names=frozenset({disclosure.ENVIRONMENT}), limits=LIMITS))
    shown = shlex.join(str(a.relative_to(folder) if isinstance(a, Path) and a.is_relative_to(folder) else a)
                       for a in arguments)
    print(f"$ gnd {shown}   (exit {done.return_code})", file=sys.stderr)
    require(done.status in ("succeeded", "failed") and done.return_code == exit_code
            and not done.stdout_truncated and not done.stderr_truncated, shown)
    if text:  # Preview and apply publish files. The round verifies the applied proposal.
        return {}
    report = bounded_json(done.stdout, max_bytes=CAP)
    require(isinstance(report, dict) and report, shown)
    return report


def write(path: Path, document: object) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(document if isinstance(document, str) else json.dumps(document, indent=1) + "\n", encoding="utf-8")
    return path


def raw(path):
    return read_bytes_bounded(path, max_bytes=CAP)


def digest(path: Path) -> str:
    return hashlib.sha256(raw(path)).hexdigest()


def prepare(folder, domain, *files):
    source = Path(__file__).resolve().parent / domain
    for name in files:
        (folder / name).write_bytes(raw(source / name))


def start(folder, identifier, document, interval):
    model = write(folder / "model.orm.yaml", {
        "version": 5, "model_id": identifier,
        "source": {"kind": "prose", "mode": "unattended", "reviewer": "none",
                   "documents": [{"sha256": digest(document), "label": document.name}]},
        "object_types": [], "fact_types": []})
    report = gnd(folder, "ontology", "run", "init", folder / "run.json", "--model", model,
                 "--document", document, "--needs", folder / "needs.json", "--interval", interval)
    require(report["model"]["sha256_at_init"] == digest(model), "initial model")


def grow(folder, name, document, answer, *amendment, held=False):
    """Translate the prepared reply. Only a proposal goes through preview and apply."""
    model = folder / "model.orm.yaml"
    before = digest(model)
    proposal, preview = folder / f"{name}.proposal.json", folder / f"{name}.preview.json"
    log = folder / f"{name}.round.json"
    report = gnd(folder, "evolve", "from-reply", model, answer, "--document", document,
                 "--proposal-id", name, "--actor", "agent:grower", "--at", "2026-12-14T09:00:00Z",
                 "--out", proposal, "--round-file", log)
    require(report["outcome"] == ("held" if held else "proposal") and report["host_drops"] == [], name)
    extra = ()
    if held:
        require(not proposal.exists() and report["specification_gap"]["note"], "specification gap")
    else:
        common = ("--workspace", folder, "--records", folder / "records", "--policy", "additive")
        gnd(folder, "evolve", "preview", model, proposal, *common, "--out", preview, text=True)
        gnd(folder, "evolve", "apply", model, proposal, "--preview", preview, *common, text=True)
        extra = ("--proposal", proposal)
    entry = gnd(folder, "ontology", "run", "round", folder / "run.json", "--reply", answer,
                "--round", name, "--round-file", log, *extra, *amendment)
    require(entry["outcome"] == ("held" if held else "applied") and entry["round"] == name
            and entry["model_sha256"] == digest(model) == (before if held else report["candidate_model_sha256"])
            and entry["document"] == document.name and entry["reply_sha256"] == digest(answer), "recorded round")


def confirm(folder, claims):
    """The prepared review confirms only the expected claims."""
    def ordered(pairs):
        return sorted((host, canonical_json_bytes(rule, exact_numbers=True)) for host, rule in pairs)

    record, model = folder / "run.json", folder / "model.orm.yaml"
    status = gnd(folder, "ontology", "run", "status", record)
    require(status["next"] == "review" and status["held_rounds"] == [], "review due")
    first = folder / "packet-before.json"
    summary = gnd(folder, "ontology", "run", "checkpoint", record, "--out", first, exit_code=1)
    packet = bounded_json(raw(first))
    pending = packet["pending_rules"]
    require(summary["held"] is True and packet["model_sha256"] == digest(model)
            and ordered((row["host"], row["rule"]) for row in pending) == ordered(claims),
            "pending rules")
    decisions = write(folder / "decisions.json", {
        "format": "gnd-decisions-v1", "root_sha256": packet["model_sha256"],
        "decisions": [{"proposal": row["proposal"], "decision": "confirm", "modality": "alethic"} for row in pending]})
    applied = gnd(folder, "ontology", "run", "decide", model, "--decisions", decisions)
    require(applied["pending_after"] == 0 and applied["root"]["sha256_after"] == digest(model), "decisions")


def review(folder, reasons, *, families=()):
    """Match gaps by kind and item, then bind each keep to fresh family evidence."""
    record = folder / "run.json"
    report = gnd(folder, "ontology", "gap-report", record, exit_code=1)
    items = [(kind, row["item"]) for kind, group in report["kinds"].items() for row in group["items"]]
    require(report["uncleared"] == len(reasons) and sorted(items) == sorted(reasons), "gap review")
    resolutions = write(folder / "resolutions.json", {"format": "gnd-resolutions-v1", "open_questions": [],
        "kept": [{"kind": kind, "item": key, "reason": reason} for (kind, key), reason in reasons.items()]})
    flags = ("--resolutions", resolutions)
    clear = gnd(folder, "ontology", "gap-report", record, *flags)
    require(clear["uncleared"] == 0 and not clear["resolutions_without_item"], "gap resolutions")
    if families:
        current = folder / "family.json"
        gnd(folder, "ontology", "run", "checkpoint", record, "--out", current, *flags, exit_code=1)
        remaining = dict(families)
        entries = []
        for group in bounded_json(raw(current))["families"]:
            reason = remaining.pop(frozenset(group["members"]), None)
            require(group["outcome"] is None and reason, "family members")
            entries.append({"group_id": group["group_id"], "evidence_sha256": group["evidence_sha256"],
                            "reason": reason})
        require(not remaining, "missing family")
        keeps = write(folder / "keeps.json", {"format": "gnd-finder-keeps-v1", "keeps": entries})
        flags += ("--keeps", keeps)
    out = folder / "packet.json"
    gnd(folder, "ontology", "run", "checkpoint", record, "--out", out, *flags, "--record-review")
    packet = bounded_json(raw(out))
    require(not packet["held"] and not packet["pending_rules"] and
            [row["outcome"] for row in packet["families"]] == ["kept with a reason"] * len(families),
            "recorded review")
    require(gnd(folder, "ontology", "run", "status", record)["next"] == "verify", "completed documents")
    return flags


def answers(folder, domain, flags, wrong_count):
    """Check both case files against the same accepted view and compare readiness before and after."""
    prepare(folder, domain, "raw.pop.json", "questions.rules.yaml", "questions.cases.json")
    model, record = folder / "model.orm.yaml", folder / "run.json"
    population, view = folder / "raw.pop.json", folder / "accepted.json"
    rules, cases = folder / "questions.rules.yaml", folder / "questions.cases.json"
    key = load_cases(cases)
    first, second = key["cases"]
    wrong = write(folder / "wrong.cases.json", {"format": CASES_FORMAT, "cases": [
        {**first, "expect": [{"count": wrong_count}]}, second]})
    readiness = ("ontology", "run", "readiness", record, *flags)
    before = gnd(folder, *readiness)
    require(before["ready"] is True and before["model_sha256"] == digest(model), "ready inputs")
    write(folder / "ready-before.json", before)
    accepted = gnd(folder, "accept", model, population, "--view", view)
    require(accepted["view"]["status"] == "ready" and accepted["view"]["sha256"] == digest(view)
            and accepted["population_sha256"] == digest(population), "accepted view")
    for path, code, output in ((wrong, 1, "wrong.json"), (cases, 0, "correct.json")):
        report = gnd(folder, "rules", "check", model, rules, "--population", view, "--cases", path, exit_code=code)
        require(report["counts"] == ({"fail": 1, "pass": 1} if code else {"pass": 2})
                and not report["without_a_case"] and not report["inexpressible"], output)
        for result, case, miss in zip(report["cases"], key["cases"], (code, 0), strict=True):
            require(result == {"question": case["question"], "case": case["id"], "answer": "computed",
                    "outcome": "fail" if miss else "pass", "rows": case["expect"],
                    "missing": miss, "surplus": miss}, output)
        write(folder / output, report)
    after = gnd(folder, *readiness)
    require(after == before, "unchanged readiness")
    return after


def replay(folder: Path) -> dict:
    """Tool hire, starting with the reviewed vocabulary and catalogue."""
    needs = write(folder / "needs.json", NEEDS)
    reviewed = vocabulary()
    catalogue = write(folder / "references" / "period.catalogue.pop.json", {
        "population": {"model": "../vocabulary.orm.json", "model_id": reviewed["model_id"], "source": "fixture",
                       "covers": ["period_has_definition"]},
        "facts": {"period_has_definition": [{"period": name, "definition": text} for name, text in sorted(PERIODS.items())]}})
    spec = write(folder / "vocabulary.orm.json", {**reviewed, "reference_populations": [{
        "id": "catalogue", "path": "references/period.catalogue.pop.json", "sha256": digest(catalogue),
        "fact_types": ["period_has_definition"]}]})
    gnd(folder, "needs", "check", spec, needs)
    gnd(folder, "catalogue", "check", spec)
    listed = gnd(folder, "needs", "review", spec, needs)
    require(listed["constants_checked"] == 1 and not listed["outside_closed_list"], "vocabulary")

    document = write(folder / "hire-rules.md", DOCUMENT)
    start(folder, "urn:example:tool-hire", document, 1)
    grow(folder, "round-01", document, write(folder / "round-01.reply.json", reply()))
    claims = [(fact[0], {"type": "uniqueness", "roles": ["hire"]}) for fact in FACTS]
    claims.append(("model", {"type": "value", "object_type": "period", "allowed": sorted(PERIODS)}))
    confirm(folder, claims)
    model = folder / "model.orm.yaml"
    gnd(folder, "needs", "check", model, needs)
    grown = gnd(folder, "needs", "review", model, needs)
    require(grown["constants_checked"] == 1 and not grown["outside_closed_list"], "grown vocabulary")
    flags = review(folder, {("name-keyed-entities", "tool"): "The shop assigns asset tags uniquely."})
    return answers(folder, "hire", flags, 3)


def marina(folder):
    """Recover from a gap and replace a computed output with the rows needed to count it."""
    prepare(folder, "marina", "requests.md", "gap.reply.json", "register.md", "register.reply.json",
            "requests.reply.json", "computed.needs.json", "rows.needs.json", "scoring.yaml")
    original, amended = folder / "requests.md", folder / "register.md"
    needs, model, record = folder / "needs.json", folder / "model.orm.yaml", folder / "run.json"
    needs.write_bytes(raw(folder / "computed.needs.json"))
    start(folder, "urn:example:marina", original, 2)
    grow(folder, "gap", original, folder / "gap.reply.json", held=True)
    held = gnd(folder, "ontology", "run", "status", record)
    require(held["next"] == "held" and held["held_rounds"] == ["gap"], "waiting for the register")
    grow(folder, "register", amended, folder / "register.reply.json", "--rerun-of", "gap",
         "--amended-document", amended, "--amends", original.name)
    next_step = gnd(folder, "ontology", "run", "status", record)
    require(next_step["next"] == "grow" and next_step["next_document"] == original.name, "remaining document")
    grow(folder, "requests", original, folder / "requests.reply.json")
    unique = [("mooring_of_vessel", "mooring"), ("mooring_at_berth", "mooring"),
              ("mooring_requested_berth", "mooring"), ("berth_on_pier", "berth"), ("vessel_length", "vessel")]
    confirm(folder, [(host, {"type": "uniqueness", "roles": [role]}) for host, role in unique])
    berths = frozenset(("mooring_at_berth", "mooring_requested_berth"))
    flags = review(folder, {
        ("name-keyed-entities", "mooring"): "The register assigns a unique entry to each visit.",
        ("name-keyed-entities", "berth"): "Berth codes are unique across the marina.",
        ("name-keyed-entities", "pier"): "Pier codes are unique across the marina.",
        ("name-keyed-entities", "vessel"): "The fleet register assigns unique hull codes."},
        families={berths: "A requested berth can differ from the berth actually occupied."})

    checked = gnd(folder, "needs", "check", model, needs, exit_code=4)
    require(checked["counts"] == {"unchecked": 1} and checked["needs"][0]["id"] == "vessels", "computed count")
    write(folder / "computed-check.json", checked)
    unchecked = gnd(folder, "ontology", "run", "readiness", record, *flags, exit_code=1)
    require(unchecked["ready"] is False and not unchecked["headline"]["checkpoint_held"]
            and unchecked["headline"]["needs"] == {"status": "checked", "passed": 0, "failed": 1,
                                                   "unchecked": 1, "total": 1}
            and unchecked["needs"] == [{"need": "vessels", "outcome": "unchecked"}], "unchecked need")
    write(folder / "unchecked.json", unchecked)
    needs.write_bytes(raw(folder / "rows.needs.json"))
    checked = gnd(folder, "needs", "check", model, needs)
    require(checked["counts"] == {"pass": 1}, "stored inputs")
    gnd(folder, "needs", "review", model, needs)
    ready = answers(folder, "marina", flags, 5)
    inputs = gnd(folder, "needs", "check", model, needs, "--population", folder / "accepted.json")
    rows = inputs["needs"][0]["population_rows"]
    require(rows["status"] == "complete" and rows["count"] == 7, "all moorings")
    write(folder / "inputs.json", inputs)

    # A clean control uses one fixture on both sides. Withhold the keep even with perfect scores.
    population = folder / "raw.pop.json"
    scores = gnd(folder, "score", model, "--rules", folder / "questions.rules.yaml", "--cases",
                 folder / "questions.cases.json", "--expected", population, "--extracted", population,
                 "--scoring", folder / "scoring.yaml", "--needs", needs)
    require(scores["counts"]["cases_right"] == 2 and len(scores["scores"]) == 6
            and set(scores["scores"].values()) == {"1"}, "clean scores")
    attachment = write(folder / "scores.json", scores)
    blocked = gnd(folder, "ontology", "run", "readiness", record, "--resolutions", folder / "resolutions.json",
                  "--scores", attachment, exit_code=1)
    require(blocked["ready"] is False and blocked["headline"]["families_without_outcome"] == 1, "missing keep")
    restored = gnd(folder, "ontology", "run", "readiness", record, *flags, "--scores", attachment)
    require(restored.pop("scores") == {"status": "historical", **scores} and restored == ready, "restored keep")
    return ready


def main(arguments: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", nargs="?")
    parser.add_argument("--marina", action="store_true")
    args = parser.parse_args(arguments)
    if args.workspace == "":
        parser.error("workspace must be a nonempty path")
    run = marina if args.marina else replay
    try:
        if args.workspace is not None:
            folder = Path(args.workspace).resolve()
            folder.mkdir(parents=True, exist_ok=True)
            require(not any(folder.iterdir()), "workspace must be empty")
            ready = run(folder)
        else:
            with tempfile.TemporaryDirectory() as temporary:
                ready = run(Path(temporary).resolve())
    except (OSError, ValueError, LookupError, TypeError, AttributeError) as error:
        raise SystemExit("Replay refused invalid or missing evidence") from error
    print(json.dumps(ready, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
