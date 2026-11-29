from __future__ import annotations

import sys
from pathlib import Path

from gnd.commands._arguments import _byte_bound
from gnd.exits import EXIT_COLLISION, EXIT_ILL_FORMED, EXIT_INTERNAL, EXIT_IO, EXIT_NO_INPUT


def _cmd_export_pyrel(
    model_path: str, out_path: str, *, duckdb_path: str = ":memory:", connection: str | None = None
) -> int:
    from gnd.export.emit import render_pyrel
    from gnd.export.pyrel_runtime import ExportInputError, UnsupportedExportType, write_new

    try:
        source = render_pyrel(Path(model_path), duckdb_path=duckdb_path, connection=connection)
    except FileNotFoundError as error:
        print(f"missing input: {error}", file=sys.stderr)
        return EXIT_NO_INPUT
    except UnsupportedExportType as error:
        print(str(error), file=sys.stderr)
        return EXIT_ILL_FORMED
    except ExportInputError as error:
        print(f"invalid model: {error}", file=sys.stderr)
        return 3
    except Exception as error:  # noqa: BLE001 -- preserve predecessor refusal contract
        print(f"export failed: {error}", file=sys.stderr)
        return EXIT_INTERNAL
    try:
        write_new(Path(out_path), source)
    except FileExistsError as error:
        print(f"output exists: {error}", file=sys.stderr)
        return EXIT_COLLISION
    except Exception as error:  # noqa: BLE001 -- preserve predecessor refusal contract
        print(f"output failure: {error}", file=sys.stderr)
        return EXIT_INTERNAL
    print(f"Exported PyRel program to {out_path}")
    return 0

_cmd_export_pyrel.__module__ = "gnd.cli"


def _cmd_export_pyrel_rules(model_path: str, out_path: str, *, target: str) -> int:
    """Write the model's rules as a readable PyRel program of requirements (duckdb or lqp)."""
    from gnd.export.emit import render_pyrel_rules_report
    from gnd.export.pyrel_runtime import ExportInputError, write_new

    try:
        source, not_checked = render_pyrel_rules_report(Path(model_path), target)
    except FileNotFoundError as error:
        print(f"missing input: {error}", file=sys.stderr)
        return EXIT_NO_INPUT
    except ExportInputError as error:
        print(f"cannot write the rules program: {error}", file=sys.stderr)
        return 3
    except Exception as error:  # noqa: BLE001 -- same refusal contract as the checker export
        print(f"export failed: {error}", file=sys.stderr)
        return EXIT_INTERNAL
    try:
        write_new(Path(out_path), source)
    except FileExistsError as error:
        print(f"output exists: {error}", file=sys.stderr)
        return EXIT_COLLISION
    except OSError as error:
        print(f"output failure: {error}", file=sys.stderr)
        return EXIT_INTERNAL
    listed = f"; {len(not_checked)} rule(s) are not checked (listed in the program)" if not_checked else ""
    print(f"Exported the model's rules as PyRel requirements ({target} version) to {out_path}{listed}")
    return 0




def _cmd_export_ossie(
    model: str,
    out: str,
    *,
    loss_report: str | None,
    output_format: str,
    strict: bool,
    max_output_bytes: int | None = None,
    ontology_only: bool = False,
    physical_binding: str | None = None,
) -> int:
    from gnd.artifacts import ArtifactError
    from gnd.errors import ModelLoadError, ModelValidationError
    from gnd.export.ossie import DEFAULT_MAX_OUTPUT_BYTES, INPUT_REFUSALS, render_ossie
    from gnd.safefs import publish_new_files

    try:
        bundle = render_ossie(
            Path(model),
            output_format=output_format,
            strict=strict,
            max_output_bytes=DEFAULT_MAX_OUTPUT_BYTES if max_output_bytes is None else max_output_bytes,
            relational=not ontology_only,
            document_name=Path(out).name,
            physical_binding=None if physical_binding is None else Path(physical_binding),
        )
    except FileNotFoundError as error:
        print(f"missing input: {error}", file=sys.stderr)
        return EXIT_NO_INPUT
    except (ModelLoadError, ModelValidationError, *INPUT_REFUSALS) as error:
        print(f"invalid Ossie export input: {error}", file=sys.stderr)
        return EXIT_ILL_FORMED
    except OSError as error:
        print(f"cannot read model: {error}", file=sys.stderr)
        return EXIT_IO
    except Exception as error:  # noqa: BLE001 -- map unexpected export failures to the internal band
        print(f"Ossie export failed: {error}", file=sys.stderr)
        return EXIT_INTERNAL

    # One create-once group; the ontology is written last, as the commit marker.
    group = [
        (Path(loss_report or out + ".loss.json"), bundle.loss_report),
        (Path(out + ".gnd.json"), bundle.sidecar),
    ]
    if bundle.semantic_model is not None and bundle.mapping is not None:
        group += [
            (Path(f"{out}.semantic_model.{output_format}"), bundle.semantic_model),
            (Path(f"{out}.mapping.{output_format}"), bundle.mapping),
        ]
    group.append((Path(out), bundle.document))
    try:
        publish_new_files(group)
    except FileExistsError as error:
        print(f"output exists: {error}", file=sys.stderr)
        return EXIT_COLLISION
    except (OSError, ArtifactError) as error:
        print(f"Ossie output failure: {error}", file=sys.stderr)
        return EXIT_IO
    print(f"Exported Ossie ontology to {out}")
    if bundle.semantic_model is not None:
        print(f"Exported Ossie semantic model and mapping to {out}.semantic_model.{output_format} "
              f"and {out}.mapping.{output_format}")
    elif not ontology_only:
        print("note: the model maps to no table, so no semantic model or mapping is written.", file=sys.stderr)
    if bundle.redacted_fact_types:
        # Issue 169, owner ruling of 2026-11-11: `redact` withholds population values
        # from reports and does not change an export of the model's own text.
        count = bundle.redacted_fact_types
        subject = "1 fact type declares" if count == 1 else f"{count} fact types declare"
        print(
            f"note: {subject} `redact`. The export carries the readings, constraints and "
            "provenance text of every fact type, redacted or not; `redact` withholds "
            "population values from reports and does not change an export. "
            "Read the loss report before you share these files.",
            file=sys.stderr,
        )
    return 0


def _register_export(subparsers):
    export_parser = subparsers.add_parser("export", help="export an optional standalone artifact")
    export_targets = export_parser.add_subparsers(dest="export_target", required=True)
    from gnd.export.souffle_cli import add_parsers
    add_parsers(export_targets)
    from gnd.export.lean_cli import add_parsers as add_lean_parsers

    add_lean_parsers(export_targets)
    pyrel_parser = export_targets.add_parser("pyrel", help="export a standalone PyRel program")
    pyrel_parser.add_argument("model", help="path to the model file")
    pyrel_parser.add_argument("--out", required=True, help="new Python program path")
    connection_group = pyrel_parser.add_mutually_exclusive_group()
    connection_group.add_argument("--duckdb-path", default=":memory:")
    connection_group.add_argument("--connection", help="reserved named Snowflake connection")
    pyrel_parser.add_argument(
        "--rules", choices=("duckdb", "lqp"),
        help="write the model's rules as a readable PyRel program of requirements instead of the checker: "
             "'lqp' enforces them with require on a RelationalAI engine; 'duckdb' checks the same "
             "requirements locally through their violation queries",
    )

    ilp_parser = export_targets.add_parser(
        "ilp",
        help="export background facts, examples and modes for an ILP learner (IK5)",
        description=(
            "Write the learner-neutral ILP form (gnd-ilp/1) of MODEL and a class-mode "
            "label manifest, plus the named adapter's rendering, into a new directory. "
            "Examples are the manifest's populations; the learned predicate wrong/1 "
            "covers the negative class. The amie target instead takes one --population "
            "and no labels, and writes its binary fact types as typed triples. Prints the "
            "export digest, the SHA-256 of "
            "export.json. Exits 0 on success, 3 on an invalid manifest, model or "
            "population or a value the export cannot render, 5 when a population fails "
            "to load, 11 when --out exists, 64 on a usage error, 66 on a missing input, "
            "74 on a refused path."
        ),
    )
    ilp_parser.add_argument("model", help="path to the model file")
    ilp_parser.add_argument(
        "--labels", help="class-mode label manifest (gnd-labels/1); required by every target but amie"
    )
    ilp_parser.add_argument(
        "--population", help="the one population to export; required by amie, refused by the others"
    )
    ilp_parser.add_argument(
        "--target", required=True, choices=("popper", "neutral", "ilasp", "rules", "amie"),
        help="learner adapter: popper (neutral form plus bk.pl, exs.pl, bias.pl), neutral, "
             "ilasp (neutral form plus ilasp/task.las), rules (neutral form plus "
             "rules/features.json), or amie (amie/facts.tsv and amie/relations.json)",
    )
    ilp_parser.add_argument("--out", required=True, help="new directory for the export")

    ossie_parser = export_targets.add_parser("ossie", help="export an Ossie ontology with a loss report")
    ossie_parser.add_argument("model", help="path to the model file")
    ossie_parser.add_argument("--out", required=True, help="new ontology file path")
    ossie_parser.add_argument("--loss-report", help="new loss report path (default: OUT.loss.json)")
    ossie_parser.add_argument("--format", choices=("yaml", "json"), default="yaml", help="ontology format (default: yaml)")
    ossie_parser.add_argument("--strict", action="store_true", help="refuse any export with a refused disposition")
    ossie_parser.add_argument(
        "--max-output-bytes", type=_byte_bound, default=None, metavar="N",
        help="largest size in bytes of each written file (default 10485760; at most 268435456)",
    )
    ossie_parser.add_argument(
        "--ontology-only", action="store_true",
        help="write only the ontology, sidecar and loss report, without the semantic model and mapping",
    )
    ossie_parser.add_argument(
        "--physical-binding", metavar="FILE",
        help="describe the delivered tables with this binding file instead of the built-in relational mapping",
    )

    return {'ossie_parser': ossie_parser, 'export_parser': export_parser, 'pyrel_parser': pyrel_parser, 'ilp_parser': ilp_parser}


def add_parsers(subparsers, *, command: str | None = None):
    parsers = {}
    if command is None or command == 'export':
        selected = _register_export(subparsers)
        parsers.update(selected)
        selected['export_parser'].set_defaults(handler=lambda args, selected=selected: handle(args, selected))
    if not parsers:
        raise ValueError(f"unsupported command: {command}")
    return parsers


def _ilp_inputs(args) -> str | None:
    """The post-parse check (IL4-C5): the target decides which input is required.

    The missing-``--labels`` message is the one argparse printed when the flag
    was ``required=True``, so the popper and neutral exits are unchanged."""
    if args.target == "amie":
        if args.labels is not None:
            return "argument --labels: not allowed with --target amie"
        if args.population is None:
            return "the following arguments are required: --population"
        return None
    if args.population is not None:
        return f"argument --population: not allowed with --target {args.target}"
    if args.labels is None:
        return "the following arguments are required: --labels"
    return None


def handle(args, parsers) -> int:
    if args.command == "export":
        if args.export_target == "ossie":
            if args.physical_binding is not None and args.ontology_only:
                parsers["ossie_parser"].error("--physical-binding cannot be used with --ontology-only")
            return _cmd_export_ossie(args.model, args.out, loss_report=args.loss_report,
                                     output_format=args.format, strict=args.strict,
                                     max_output_bytes=args.max_output_bytes,
                                     ontology_only=args.ontology_only,
                                     physical_binding=args.physical_binding)
        if args.export_target == "ilp":
            from gnd.export.ilp_service import _cmd_export_ilp

            usage = _ilp_inputs(args)
            if usage is not None:
                parsers["ilp_parser"].error(usage)
            return _cmd_export_ilp(args.model, args.labels, target=args.target, out=args.out,
                                   population=args.population)
        if args.export_target.startswith("lean"):
            from gnd.export.lean_cli import dispatch as lean_dispatch

            return lean_dispatch(args)
        if args.export_target != "pyrel":
            from gnd.export.souffle_cli import dispatch
            return dispatch(args)
        if args.rules is not None:
            if args.connection is not None or args.duckdb_path != ":memory:":
                parsers["pyrel_parser"].error("--rules writes a standalone program; --connection and "
                                              "--duckdb-path apply only to the checker export")
            return _cmd_export_pyrel_rules(args.model, args.out, target=args.rules)
        return _cmd_export_pyrel(
            args.model, args.out, duckdb_path=args.duckdb_path, connection=args.connection
        )

    raise ValueError(f"unsupported command: {args.command}")

