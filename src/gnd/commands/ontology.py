from __future__ import annotations

import json
import sys


def _register_ontology(subparsers):
    ontology_parser = subparsers.add_parser("ontology", help="tools of an ontology run over a growing model")
    groups = ontology_parser.add_subparsers(dest="ontology_command", required=True)
    run_parser = groups.add_parser("run", help="steps of an ontology run")
    actions = run_parser.add_subparsers(dest="run_action", required=True)
    decide_parser = actions.add_parser(
        "decide", help="apply an owner's decisions on the rules an unattended root proposes",
        description=(
            "Reads a gnd-decisions-v1 file and applies it to an unattended root. A confirmed rule moves, with "
            "the elements it needs, to <stem>.confirmed.orm.json, which the root includes by pin; a kept rule "
            "stays proposed and its reason is logged in <stem>.decisions.json; a rejected rule is removed. "
            "Nothing is written unless the new root and the reviewed file compose and validate. Exits 0 when "
            "the decisions are applied, 3 for a refused decisions file, log or root, 66 for a missing file "
            "and 74 for an I/O error."))
    decide_parser.add_argument("root", help="path to the unattended root model")
    decide_parser.add_argument("--decisions", required=True, help="path to the decisions file")

    refusals = ("Exits 0, 3 for a refused run record, model or input, 66 for a missing file and 74 for an "
                "I/O error.")
    init_parser = actions.add_parser(
        "init", help="start the record of a run",
        description=("Writes a new gnd-run-v1 record at RUN: the model, the documents in order with their "
                     "digests, and the review interval. Every file lies in the record's directory. " + refusals))
    init_parser.add_argument("run", help="path of the run record to write")
    init_parser.add_argument("--model", required=True, help="the model the run grows")
    init_parser.add_argument("--document", action="append", required=True, default=None,
                             help="a document of the run, in order (repeatable)")
    init_parser.add_argument("--interval", type=_interval, default=10,
                             help="completed documents between reviewed checkpoints (default %(default)s)")
    init_parser.add_argument("--needs", help="the run's gnd-needs-v1 file, which the gap report reads")
    init_parser.add_argument("--document-type", help="the object type that stands for a source document")
    round_parser = actions.add_parser(
        "round", help="record one growth round",
        description=("Appends one round to RUN from its reply: applied, with the model's digest now, or held "
                     "when the reply declares a specification gap, which leaves the model as it was. "
                     + refusals))
    round_parser.add_argument("run", help="path of the run record")
    round_parser.add_argument("--reply", required=True, help="the round's growth reply")
    round_parser.add_argument("--round", required=True, dest="round_id", help="the round's id")
    round_parser.add_argument("--proposal", help="the proposal an applied round applied; it ties the round to the model")
    round_parser.add_argument("--round-file", help="the round's gnd-round file, for its reuse and drops")
    round_parser.add_argument("--rerun-of", help="the held round this round reruns")
    round_parser.add_argument("--amended-document", help="an amended document to admit to the run")
    round_parser.add_argument("--amends", help="the document the amended one amends")
    status_parser = actions.add_parser(
        "status", help="say what a run has done and what it owes next",
        description=("Prints one gnd-run-status-v1 report: the documents, the rounds with the model digest "
                     "each left, the held rounds, and the next step with the reasons a review is due. "
                     + refusals))
    status_parser.add_argument("run", help="path of the run record")
    checkpoint_parser = actions.add_parser(
        "checkpoint", help="write the packet a reviewer reads at a checkpoint",
        description=("Writes a gnd-checkpoint-packet-v1 file: what is due and why, the finder's output, the "
                     "gap report, the rules awaiting a decision and an outcome for each family of overlapping "
                     "fact types. Exits 0, 1 when the checkpoint is held by an uncleared item of the gap report "
                     "or a family without an outcome, 3 for a refused input, 66 for a missing file and 74 for "
                     "an I/O error."))
    checkpoint_parser.add_argument("run", help="path of the run record")
    checkpoint_parser.add_argument("--out", required=True, help="where to write the packet")
    _add_review_inputs(checkpoint_parser)
    checkpoint_parser.add_argument("--keeps", help="a gnd-finder-keeps-v1 file of groups a reviewer has kept")
    checkpoint_parser.add_argument("--nominations", help="a nominations file bound to the model's digest, as the finder reads it")
    checkpoint_parser.add_argument("--document", action="append", default=[],
                                 help="a source document the nominations cite (repeatable)")
    checkpoint_parser.add_argument("--record-review", action="store_true",
                                   help="record a checkpoint that is not held as reviewed")
    readiness_parser = actions.add_parser(
        "readiness", help="report whether the run's model answers its needs",
        description=("Prints one gnd-readiness-v1 report. Its headline is the result of the round-trip check for each "
                     "need, the gap report's uncleared count, the families without an outcome and whether the "
                     "checkpoint is held; document support and kind grades are diagnostics. Exits 0 when every "
                     "need passes and the checkpoint is not held, 1 otherwise, 3 for a refused input, 66 for a "
                     "missing file and 74 for an I/O error."))
    readiness_parser.add_argument("run", help="path of the run record")
    readiness_parser.add_argument("--scores", help="attach a historical gnd-scores-v1 report")
    _add_review_inputs(readiness_parser)
    readiness_parser.add_argument("--keeps", help="a gnd-finder-keeps-v1 file of groups a reviewer has kept")
    readiness_parser.add_argument("--nominations", help="a nominations file bound to the model's digest, as the finder reads it")
    readiness_parser.add_argument("--document", action="append", default=[],
                                help="a source document the nominations cite (repeatable)")
    readiness_parser.add_argument("--kind-report", action="append", default=[],
                                  help="a preview or kind report whose grades the diagnostics list (repeatable)")
    gap_parser = groups.add_parser(
        "gap-report", help="list what a run's model still leaves open",
        description=("Prints one gnd-gap-report-v1 report over the run's model, needs file and replies: seven "
                     "kinds of item, each cleared or not. Exits 0, 1 when an item is uncleared, 3 for a refused "
                     "input, 66 for a missing file and 74 for an I/O error."))
    gap_parser.add_argument("run", help="path of the run record")
    _add_review_inputs(gap_parser)
    return {"ontology_parser": ontology_parser}


def _interval(text: str) -> int:
    import argparse

    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a whole number") from None
    if not 1 <= value <= 4096:
        raise argparse.ArgumentTypeError("the interval is from 1 to 4096")
    return value


def _add_review_inputs(parser) -> None:
    parser.add_argument("--resolutions", help="a gnd-resolutions-v1 file: reasons and statuses that clear items")
    parser.add_argument("--population", help="a population in which to look for colliding names")


def add_parsers(subparsers, *, command: str | None = None):
    parsers = {}
    if command is None or command == "ontology":
        selected = _register_ontology(subparsers)
        parsers.update(selected)
        selected["ontology_parser"].set_defaults(
            handler=lambda args, selected=selected: handle(args, selected))
    if not parsers:
        raise ValueError(f"unsupported command: {command}")
    return parsers


def handle(args, parsers) -> int:
    if args.command == "ontology" and args.ontology_command == "run" and args.run_action == "decide":
        from gnd import decisions

        code, report, message = decisions.run(args.root, args.decisions)
        if report is None:
            print(f"ERROR: {message}", file=sys.stderr)
            return code
        json.dump(report, sys.stdout, ensure_ascii=False, sort_keys=True)
        sys.stdout.write("\n")
        return code
    if args.command == "ontology":
        from gnd import runrecord

        if args.ontology_command == "gap-report":
            action, arguments = "gap-report", {"run": args.run, "resolutions": args.resolutions,
                                               "population": args.population}
        else:
            action = args.run_action
            arguments = {
                "init": lambda: {"run": args.run, "model": args.model, "documents": args.document,
                                 "interval": args.interval, "needs": args.needs,
                                 "document_type": args.document_type},
                "round": lambda: {"run": args.run, "reply": args.reply, "round_id": args.round_id,
                                  "proposal": args.proposal, "round_file": args.round_file,
                                  "rerun_of": args.rerun_of,
                                  "amended_document": args.amended_document, "amends": args.amends},
                "status": lambda: {"run": args.run},
                "checkpoint": lambda: {"run": args.run, "out": args.out, "resolutions": args.resolutions,
                                       "population": args.population, "keeps": args.keeps,
                                       "nominations": args.nominations, "documents": args.document,
                                       "record_review": args.record_review},
                "readiness": lambda: {"run": args.run, "resolutions": args.resolutions,
                                      "population": args.population, "keeps": args.keeps,
                                      "nominations": args.nominations, "documents": args.document,
                                      "kind_reports": args.kind_report, "scores": args.scores},
            }[action]()
        code, report, message = runrecord.run_command(action, **arguments)
        if report is None:
            print(f"ERROR: {message}", file=sys.stderr)
            return code
        json.dump(report, sys.stdout, ensure_ascii=False, sort_keys=True)
        sys.stdout.write("\n")
        return code
    raise ValueError(f"unsupported command: {args.command}")
