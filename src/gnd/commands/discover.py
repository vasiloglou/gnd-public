from __future__ import annotations

import argparse
from datetime import datetime

import gnd.discover.service as _handler_discover_service
from gnd.commands._arguments import _add_format_argument

FAMILIES = _handler_discover_service.FAMILIES
#: Opt-in discovery families are excluded from the defaults.
OPT_IN = ("fact-type", _handler_discover_service.joined.FAMILY, _handler_discover_service.numeric_join.FAMILY)


def _families(text: str) -> tuple[str, ...]:
    names = tuple(name.strip() for name in text.split(",") if name.strip())
    unknown = sorted(set(names) - set(FAMILIES) - set(OPT_IN))
    if not names or unknown:
        raise argparse.ArgumentTypeError(
            f"unknown families {unknown}; choose from {', '.join(FAMILIES + OPT_IN)}"
        )
    return tuple(family for family in FAMILIES + OPT_IN if family in names)


def _at_least(minimum: int):
    def parse(text: str) -> int:
        try:
            value = int(text)
        except ValueError as error:
            raise argparse.ArgumentTypeError(f"{text!r} is not an integer") from error
        if value < minimum:
            raise argparse.ArgumentTypeError(f"must be at least {minimum}")
        return value

    return parse


def _actor(text: str) -> str:
    if not text.strip():
        raise argparse.ArgumentTypeError("--actor must name who requests the proposal")
    return text


def _requested_at(text: str) -> datetime:
    try:
        value = datetime.fromisoformat(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"{text!r} is not an ISO-8601 time") from error
    if value.tzinfo is None or value.utcoffset() is None:
        raise argparse.ArgumentTypeError("--requested-at needs a UTC offset")
    return value


def _register_discover(subparsers):
    discover_parser = subparsers.add_parser(
        "discover",
        help="propose induced constraints observed in one population (IK4)",
        description=(
            "Propose candidate constraints of seven families (uniqueness, mandatory, "
            "value, frequency, subset, equality, exclusion) that hold in one "
            "population. A candidate is kept only when `gnd check` passes it with "
            "support > 0 and the model neither declares nor entails it. Writes a "
            "discovery report and, when anything is emitted, a `gnd evolve` "
            "proposal of induced, proposed, deontic constraints: admission stays a "
            "reviewed act. Exits 0 on success (also with nothing emitted), 3 on an "
            "invalid model or population, 11 when --out already exists (nothing "
            "written), 64 on a usage error, 66 on a missing input or reference "
            "file, 70 on an internal defect, 74 on a refused output or reference "
            "path."
        ),
    )
    discover_parser.add_argument("model", help="path to the model file")
    discover_parser.add_argument("population", help="path to the population file")
    discover_parser.add_argument("--out", required=True, help="write the evolve proposal here")
    discover_parser.add_argument("--report", required=True, help="write the discovery report here")
    discover_parser.add_argument(
        "--actor", required=True, type=_actor,
        help="who requests the proposal (its audit actor_id)",
    )
    discover_parser.add_argument(
        "--requested-at", required=True, type=_requested_at,
        help="when, as ISO-8601 with a UTC offset (the audit time; keeps output reproducible)",
    )
    discover_parser.add_argument(
        "--families", type=_families, default=FAMILIES,
        help="comma-separated subset of the seven default families; add fact-type, guarded-join or numeric-join to opt in",
    )
    discover_parser.add_argument(
        "--max-values", type=_at_least(1), default=20,
        help="largest distinct-value count for a value candidate (default 20)",
    )
    discover_parser.add_argument(
        "--max-pairs", type=_at_least(0), default=256,
        help="most unordered role pairs compared for subset/equality/exclusion (default 256)",
    )
    discover_parser.add_argument(
        "--min-support", type=_at_least(1), default=None,
        help="fact-type family: fewest distinct entities for a proposal (default 20)",
    )
    discover_parser.add_argument(
        "--show-values", action="store_true",
        help="fact-type family: also report each attribute value as text (disclosure mode decides)",
    )
    discover_parser.add_argument(
        "--type-evidence", default=None, metavar="PATH",
        help="fact-type family: also write the evidence the judgement skills read",
    )
    discover_parser.add_argument(
        "--type-evidence-in", default=None, metavar="PATH",
        help="fact-type family: the evidence file the judgements bind",
    )
    discover_parser.add_argument(
        "--duplicate-judgements", default=None, metavar="PATH",
        help="fact-type family: read duplicate verdicts (needs --type-evidence-in)",
    )
    discover_parser.add_argument(
        "--shape-judgements", default=None, metavar="PATH",
        help="fact-type family: read multi-valued shape verdicts (needs --type-evidence-in)",
    )
    discover_parser.add_argument("--joined-relation", metavar="FACT:SOURCE:TARGET",
                                 help="guarded-join family: binary relation and endpoint roles")
    discover_parser.add_argument("--joined-classifier", metavar="FACT:ENTITY:CLASS",
                                 help="guarded-join family: binary classifier and its roles")
    discover_parser.add_argument("--joined-marker", metavar="FACT:ENTITY:VALUE=JSON",
                                 help="guarded-join family: restrict same-class candidates by a target marker")
    discover_parser.add_argument("--max-directed-pairs", type=_at_least(0), metavar="N",
                                 help="guarded-join family: most ordered class pairs considered (default 256)")
    discover_parser.add_argument("--solver", choices=("sat", "z3"), help="optional solver for numeric completion or set-rule audit")
    discover_parser.add_argument("--numeric-left", nargs=3, metavar=("FACT", "KEY", "TARGET"),
                                 help="numeric-join target fact and roles")
    discover_parser.add_argument("--numeric-right", nargs="+", metavar="ROLE_OR_FACT",
                                 help="numeric-join predictor fact, key and ordered predictor roles")
    discover_parser.add_argument("--numeric-guard", action="append", default=[], metavar="ROLE",
                                 help="eligible Boolean or categorical predictor-side guard role")
    _add_format_argument(discover_parser)
    return {"discover_parser": discover_parser}


def add_consolidate_parser(subparsers):
    limits = _handler_discover_service.consolidation

    root = subparsers.add_parser("consolidate", help="review consolidation candidates in one model")
    root.set_defaults(handler=_handler_discover_service.run_candidates)
    actions = root.add_subparsers(dest="consolidate_action", required=True)
    candidates = actions.add_parser("candidates", help="find candidate groups with source locations",
                                    description="Complete search exits 0. Partial search exits 19 and writes a warning to stderr. Unseen groups may rank higher. Errors exit 3 (model), 64 (usage), 66 (missing file) or 74 (I/O).")
    candidates.add_argument("model")
    candidates.add_argument("other_models", nargs="*", metavar="MODEL", help="additional roots sharing the same pinned vocabulary")
    candidates.add_argument("--document", action="append", default=[], help="source document for cited passages (repeatable)")
    candidates.add_argument("--mappings", help="source-bound proposed fact and role mappings")
    candidates.add_argument("--nominations", help="review a model-bound entity assessment file")
    candidates.add_argument("--keeps", help="a gnd-finder-keeps-v1 file of groups a reviewer has kept")
    candidates.add_argument("--inventory", action="store_true", help="include the declaration inventory")
    candidates.add_argument("--max-items", type=_at_least(0), default=limits.DEFAULT_MAX_ITEMS, help=limits.ITEMS_HELP)
    candidates.add_argument("--max-pairs", type=_at_least(0), default=limits.DEFAULT_MAX_PAIRS, help=limits.PAIRS_HELP)


def add_parsers(subparsers, *, command: str | None = None):
    parsers = {}
    if command is None or command == "discover":
        selected = _register_discover(subparsers)
        parsers.update(selected)
        selected["discover_parser"].set_defaults(
            handler=lambda args, selected=selected: handle(args, selected)
        )
    if not parsers:
        raise ValueError(f"unsupported command: {command}")
    return parsers


def handle(args, parsers) -> int:
    if args.command == "discover":
        judging = {"type_evidence_in": args.type_evidence_in, "duplicate_judgements": args.duplicate_judgements,
                   "shape_judgements": args.shape_judgements}
        judging = {key: value for key, value in judging.items() if value is not None}
        if "fact-type" not in args.families and (args.min_support is not None
                                                 or args.type_evidence is not None or judging):
            parsers["discover_parser"].error(
                "--min-support, --type-evidence, --type-evidence-in and the judgements "
                "options need --families fact-type")
        show_values, show_digests = False, True
        exposes_values = bool({"numeric-join", "fact-type"}.intersection(args.families))
        if args.show_values and not exposes_values:
            parsers["discover_parser"].error("--show-values needs --families fact-type or numeric-join")
        if exposes_values:
            import sys

            from gnd.disclosure import DisclosureRefused, resolve, values_allowed

            try:
                show_values = values_allowed(args.show_values, "--show-values")
                show_digests = resolve() != "customer"
            except DisclosureRefused as error:
                print(f"gnd: error: {error}", file=sys.stderr)
                return 3
        joined = _handler_discover_service.joined
        joined_settings = None
        if joined.FAMILY in args.families:
            if args.joined_relation is None or args.joined_classifier is None:
                parsers["discover_parser"].error("guarded-join needs --joined-relation and --joined-classifier")
            try:
                joined_settings = joined.configure(
                    args.joined_relation, args.joined_classifier, args.joined_marker, args.max_directed_pairs
                )
            except ValueError as error:
                parsers["discover_parser"].error(str(error))
        elif any(value is not None for value in (
            args.joined_relation, args.joined_classifier, args.joined_marker, args.max_directed_pairs
        )):
            parsers["discover_parser"].error("joined options need --families guarded-join")
        if args.solver and not set(args.families).intersection({"numeric-join", "subset", "exclusion", "equality"}):
            parsers["discover_parser"].error("--solver needs numeric-join or a set-rule family")
        numeric_selection = None
        if "numeric-join" in args.families:
            if not args.numeric_left or not args.numeric_right or len(args.numeric_right) < 3:
                parsers["discover_parser"].error("numeric-join needs --numeric-left and --numeric-right")
            right, key, *predictors = args.numeric_right
            numeric_selection = _handler_discover_service.numeric_join.Selection(
                *args.numeric_left, right, key, tuple(predictors), tuple(args.numeric_guard)
            )
        elif args.numeric_left or args.numeric_right or args.numeric_guard:
            parsers["discover_parser"].error("numeric selectors need --families numeric-join")
        return _handler_discover_service._cmd_discover(
            args.model,
            args.population,
            out=args.out,
            report=args.report,
            actor=args.actor,
            requested_at=args.requested_at,
            families=args.families,
            max_values=args.max_values,
            max_pairs=args.max_pairs,
            output_format=args.format,
            **({"solver_backend": args.solver} if args.solver else {}),
            **({"show_values": show_values} if numeric_selection is not None and "fact-type" not in args.families else {}),
            **({"numeric_selection": numeric_selection} if numeric_selection is not None else {}),
            **({} if joined_settings is None else {"joined_settings": joined_settings}),
            **({} if "fact-type" not in args.families else {
                "min_support": 20 if args.min_support is None else args.min_support,
                "show_values": show_values,
                "show_digests": show_digests,
                **({} if args.type_evidence is None else {"type_evidence": args.type_evidence}),
                **judging,
            }),
        )

    raise ValueError(f"unsupported command: {args.command}")
