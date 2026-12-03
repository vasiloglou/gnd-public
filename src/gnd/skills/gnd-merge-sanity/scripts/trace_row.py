"""Trace one published observation back to its source rows and located passages."""

import argparse
import sys
from decimal import Decimal
from functools import cache
from pathlib import Path

from gnd import input_policy
from gnd.anchors import canonical_document_text, excerpt_matches
from gnd.artifacts import ArtifactError, canonical_json_bytes, read_regular_bounded
from gnd.disclosure import values_allowed
from gnd.errors import ModelLoadError, ModelValidationError, PopulationLoadError
from gnd.evolve.consolidation_inputs import Source
from gnd.evolve.nominations import read_input
from gnd.model import _composed_view
from gnd.model_queries import reference_fact_ids
from gnd.values import identity_key


def _wire_key(value):
    """Compare JSON numbers by the decimal value carried across publication."""
    if isinstance(value, (float, Decimal)):
        return ("number", Decimal(str(value)))
    if isinstance(value, dict):
        return ("record", tuple((key, _wire_key(item)) for key, item in sorted(value.items())))
    if isinstance(value, list):
        return ("array", tuple(map(_wire_key, value)))
    return identity_key(value)


def trace(args):
    values_allowed(True, "merge sanity row evidence")

    def read(name):
        return read_regular_bounded(args.destination, name, max_bytes=input_policy.MAX_BYTES)

    raw, stamp = read("receipt.json")
    if args.receipt_sha256 and args.receipt_sha256 != stamp.sha256:
        raise ValueError("Published receipt differs from the requested revision.")
    files = input_policy.loads(raw)["files"]

    @cache
    def artifact(name):
        data, identity = read(name)
        if files[name] != identity.sha256:
            raise ValueError(f"Receipt digest mismatch for {name}.")
        return input_policy.loads(data, parse_float=Decimal)

    model = artifact("model.orm.json")
    population = artifact("population.json")
    fixed = {
        f: r["path"] for r in model.get("reference_populations", []) for f in reference_fact_ids(r)
    }

    def row(fact, number):
        if type(number) is not int or number < 0:
            raise ValueError("Row coordinates are nonnegative integers.")
        owner = artifact(fixed[fact]) if fact in fixed else population
        return owner["facts"][fact][number]

    target = row(args.fact, args.row)
    (attribution,) = (
        a
        for a in artifact("verbalization/attributions.json")
        if (a["target_fact"], a["target_row"]) == (args.fact, args.row)
    )
    witnesses = attribution["source_occurrences"]
    if not witnesses or not 0 <= args.offset < len(witnesses) or args.limit < 1:
        raise ValueError("No witnesses at the requested offset, or invalid page size.")
    page = witnesses[args.offset : args.offset + args.limit]
    coordinates = {(w["origin"], w["fact"], w["row"], w.get("span_index")) for w in page}
    occurrences = {}
    for entry in artifact("occurrences.json"):
        key = entry["origin"], entry["fact"], entry["row"], entry["span_index"]
        if key in coordinates:
            if key in occurrences:
                raise ValueError("Ambiguous source occurrence.")
            occurrences[key] = entry

    sources = {}
    for path in args.source:
        data, identity = read_input(path, input_policy.MAX_BYTES)
        if any(w["origin"] == identity.sha256 for w in page):
            model_view = _composed_view(data, source=path, root=path.parent)
            sources[identity.sha256] = Source(identity.sha256, model_view, {}, [])
    documents = {}
    for path in args.document:
        data, identity = read_input(path, input_policy.MAX_BYTES)
        if any((w.get("span") or {}).get("document_sha256") == identity.sha256 for w in page):
            documents[identity.sha256] = canonical_document_text(data)

    evidence, exceptions = [], []
    for witness in page:
        origin, fact, number = witness["origin"], witness["fact"], witness["row"]
        coordinate = {"origin": origin, "fact": fact, "row": number}
        item = {**witness}
        if witness.get("included"):
            if (fact, number) != (args.fact, args.row):
                raise ValueError("Included row attribution names a different coordinate.")
            item["association"] = "included"
            restored, dropped = target, set()
        else:
            entry = occurrences[origin, fact, number, witness["span_index"]]
            if entry["span"] != witness["span"]:
                raise ValueError("Source occurrence and attribution disagree on the passage.")
            item.update(bindings=entry["bindings"], result=entry["result"], drops=entry["drops"])
            direct = any(
                (binding["target_fact"], binding["target_row"]) == (args.fact, args.row)
                for binding in entry["bindings"]
            )
            item["association"] = "role-binding" if direct else "indirect-attribution"
            restored = {}
            dropped = {d["role"] for d in entry["drops"]}
            for b in entry["bindings"]:
                dest = row(b["target_fact"], b["target_row"])
                value = dest[b["target_role"]]
                if b.get("result_role") and _wire_key(dest[b["result_role"]]) != _wire_key(
                    entry["result"]
                ):
                    raise ValueError("Binding points to a different result.")
                if (membership := b.get("source_membership")) and _wire_key(
                    row(membership["fact"], membership["row"])["member"]
                ) != _wire_key(value):
                    raise ValueError("Source membership and target role disagree.")
                if b.get("identity"):
                    ident = artifact("identities.json")[b["identity"]]
                    if ident["origin"] != origin or _wire_key(ident["target_value"]) != _wire_key(
                        value
                    ):
                        raise ValueError("Identity record and target binding disagree.")
                    value = ident["source_value"]
                restored[b["source_role"]] = value
        item["reconstructed"] = restored
        source = sources.get(origin)
        item["source_row_checked"] = source is not None
        if source is not None:
            if type(number) is not int or number < 0:
                raise ValueError("Invalid source row coordinate.")
            declaration = source.index.fact_type(fact)
            if declaration is None:
                raise ValueError("Original model lacks the attributed fact.")
            if not witness.get("included"):
                spans = [
                    record["span"]
                    for record in (declaration.get("provenance") or {}).get("sample_spans") or ()
                    if record["row"] == number
                ] or [None]
                index = witness["span_index"]
                if (
                    type(index) is not int
                    or not 0 <= index < len(spans)
                    or spans[index] != witness["span"]
                ):
                    raise ValueError("Published citation differs from the original row locator.")
            original = source.samples(declaration)[number]
            item["original"] = original
            if restored.keys() != original.keys() - dropped or any(
                _wire_key(value) != _wire_key(original[key]) for key, value in restored.items()
            ):
                exceptions.append(
                    {
                        **coordinate,
                        "reason": "reconstructed roles disagree with original row",
                        "original": original,
                        "reconstructed": restored,
                    }
                )
        if span := witness.get("span"):
            text = documents.get(span["document_sha256"])
            if text is not None:
                start, end = span["start"], span["end"]
                if not excerpt_matches(text, start, end, span["excerpt_sha256"]):
                    raise ValueError("Located passage differs from its recorded digest.")
                item["excerpt"] = text[start : min(end, start + 1000)]
                item["excerpt_truncated"] = end - start > 1000
        evidence.append(item)
    return {
        "receipt_sha256": stamp.sha256,
        "fact": args.fact,
        "row": args.row,
        "target": target,
        "evidence": evidence,
        "exceptions": exceptions,
        "total_witnesses": len(witnesses),
        "next_offset": args.offset + len(page)
        if args.offset + len(page) < len(witnesses)
        else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("fact")
    parser.add_argument("row", type=int)
    parser.add_argument("--receipt-sha256")
    parser.add_argument("--source", action="append", default=[], type=Path)
    parser.add_argument("--document", action="append", default=[], type=Path)
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--limit", type=int, default=8)
    args = parser.parse_args()
    try:
        result = trace(args)
        code = 2 if result["exceptions"] else 0
    except (
        ArtifactError,
        ModelLoadError,
        ModelValidationError,
        PopulationLoadError,
        ValueError,
        OSError,
        KeyError,
        IndexError,
        TypeError,
    ) as error:
        result, code = {"status": "unresolved", "reason": str(error)}, 3
    sys.stdout.buffer.write(canonical_json_bytes(result, exact_numbers=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
