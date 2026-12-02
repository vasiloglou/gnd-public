"""Read-only consolidation signals for one validated conceptual model."""

import re
import unicodedata
from collections import defaultdict
from itertools import combinations

from gnd.artifacts import canonical_json_bytes, sha256_hex
from gnd.evolve.nominations import located_spans, resolve_assessments
from gnd.model._validation import _PLACEHOLDER
from gnd.model_index import ModelIndex
from gnd.model_queries import ordered_declared_roles
from gnd.refscheme import role_player_signature
from gnd.values import identity_key
from gnd.vocabulary import exact_reading_key

DEFAULT_MAX_ITEMS = 20_000_000
DEFAULT_MAX_PAIRS = 1_000_000
ITEMS_HELP = "maximum charged work items (default %(default)s)"
PAIRS_HELP = "maximum distinct candidate pairs compared (default %(default)s)"
LIMIT_REASONS = frozenset({"items-limit", "pairs-limit"})


def partial_warning(reason, work):
    return (
        f"Partial consolidation search ({reason}). This scan used {work['items']} items "
        f"and {work['pairs']} pairs. Unseen groups may rank higher. "
        "Increase the limiting budget to retry."
    )


def _digest(value):
    return sha256_hex(canonical_json_bytes(value, exact_numbers=True))


def _tokens(name):
    """Lexical tokens with Unicode case and word boundaries for model names."""
    name = unicodedata.normalize("NFC", name)
    pieces = []
    for i, ch in enumerate(name):
        if (
            i
            and ch.isupper()
            and (
                name[i - 1].islower()
                or name[i - 1].isdigit()
                or (name[i - 1].isupper() and name[i + 1 : i + 2].islower())
            )
        ):
            pieces.append(" ")
        pieces.append(ch)
    separated = "".join(pieces)
    return re.findall(r"[^\W_]+", separated.casefold())


_UNITS = frozenset(
    [
        "ms",
        "sec",
        "seconds",
        "minutes",
        "hours",
        "days",
        "km",
        "cm",
        "mm",
        "meters",
        "metres",
        "miles",
        "kg",
        "mg",
        "grams",
        "kilograms",
        "bytes",
        "kb",
        "mb",
        "gb",
        "tb",
        "kelvin",
        "celsius",
        "fahrenheit",
        "percent",
        "percentage",
        "usd",
        "eur",
        "gbp",
        "liters",
        "litres",
        "ml",
        "hz",
        "khz",
        "mhz",
        "ghz",
    ]
)


def name_grams(label):
    return {label[i : i + 3] for i in range(max(1, len(label) - 2))} if label else set()


def counted_noun(tokens):
    for marker in ("count", "counts"):
        if marker in tokens and len(tokens) > 1:
            position = tokens.index(marker)
            noun = position - 1 if position else len(tokens) - 1
            return tuple(tokens[:noun] + ["{}"] + tokens[noun + 1 :]), tokens[noun]
    return None


class _Limit(Exception):
    """A discovery ceiling has been reached."""


def _reading_shape(reading, players, spans_by_object):
    slots = iter(players)

    def replace(_match):
        player = next(slots)
        return "{}" if len(spans_by_object.get(player, ())) == 1 else "{" + player + "}"

    return " ".join(
        unicodedata.normalize("NFC", _PLACEHOLDER.sub(replace, reading)).casefold().split()
    )


def _substitution_pairs(facts, objects, charge, counted):
    """Index single-slot holes in complete forward templates before pairing players."""
    buckets = defaultdict(dict)
    for fact_id, fact in facts:
        reading = fact["reading"]
        roles = ordered_declared_roles(fact)
        charge("items", len(reading) + len(roles))
        parts = []
        end = 0
        for match, role in zip(_PLACEHOLDER.finditer(reading), roles, strict=True):
            parts.append(("literal", unicodedata.normalize("NFC", reading[end:match.start()])))
            qualifier = match.group()[1:-1].partition(":")[2].strip()
            parts.append(("player", role["object_type"], qualifier))
            end = match.end()
        parts.append(("literal", unicodedata.normalize("NFC", reading[end:])))
        for slot, role in enumerate(roles):
            player = role["object_type"]
            if objects[player]["kind"] != "entity":
                continue
            charge("items", len(reading) + len(parts))
            position = 2 * slot + 1
            key = (*parts[:position], ("hole", parts[position][2]), *parts[position + 1:])
            buckets[(key, slot)].setdefault(player, (fact_id, reading))
    found = defaultdict(list)
    for (key, slot), entries in sorted(buckets.items(), key=lambda row: canonical_json_bytes(row[0])):
        for a, b in combinations(sorted(entries), 2):
            charge("items", len(entries[a][1]) + len(entries[b][1]) + 1)
            pair = ("object", a, b)
            if pair not in counted:
                charge("pairs")
                counted.add(pair)
            found[a, b].append({"slot": slot, "template": key, "left_fact": entries[a][0],
                                "right_fact": entries[b][0], "left_reading": entries[a][1],
                                "right_reading": entries[b][1]})
    return found


def _group_order(group):
    if group["signal"] == "reading-substitution":
        return -group["score"], 1, -group["distinct_templates"], group["members"]
    return -group["score"], 0, group["group_id"]


def discover_candidates(model, *, max_items=DEFAULT_MAX_ITEMS, max_pairs=DEFAULT_MAX_PAIRS,
                        nominations=(), inventory=False, document_paths=(), _compared=None):
    """Return deterministic groups, provenance and explicit charged work."""
    if min(max_items, max_pairs) < 0:
        raise ValueError("discovery budgets must be nonnegative")
    work = {"items": 0, "pairs": 0}
    limits = {"items": max_items, "pairs": max_pairs}
    groups = []

    def charge(kind, amount=1):
        if amount > limits[kind] - work[kind]:
            raise _Limit(kind)
        work[kind] += amount

    assessments, admission_work = resolve_assessments(model, nominations, document_paths, DEFAULT_MAX_ITEMS)
    nominated_ids = {m for claim, _ in assessments for m in claim['members']}
    declarations = []
    eligible = {"root": [], "read_only": []}
    global_constraints = []
    restrictions = {}
    evidence = {}
    spans_by_object = {}
    object_locations = {}
    observed = defaultdict(set)
    observations = defaultdict(list)
    buckets = defaultdict(list)
    exact = defaultdict(list)
    name_index = defaultdict(list)
    labels = {}
    facts_by_arity = defaultdict(list)

    def emit(signal, kind, ids, score, assessment=None):
        members = sorted(ids)
        items = []
        for identifier in members:
            item = evidence[kind, identifier]
            charge(
                "items",
                1
                + sum(len(item.get(field, ())) for field in ("spans", "samples", "observations"))
                + sum(map(len, item.get("player_spans", {}).values())),
            )
            items.append(item)
        groups.append(
            {
                "signal": signal,
                "kind": kind,
                "members": members,
                "score": score,
                "group_id": _digest([signal, kind, members]),
                "evidence_sha256": _digest(items),
                "evidence": items,
            }
        )

        if assessment is not None:
            claim, rationale = assessment
            pinned = {e["id"] for e in items if e.get("root_owned") is False}
            actions = ["leave"]
            if claim["relation"] == "equivalent" and len(pinned) <= 1:
                actions.append("merge")
            if claim["relation"] == "subtype" and claim["members"][0] not in pinned:
                actions.append("link-subtype")
            if len(actions) == 1:
                groups[-1]["leave_reason"] = ("pinned ownership prevents this mutation"
                                               if claim["relation"] in ("equivalent", "subtype")
                                               else "relation permits only a leave")
            groups[-1]["allowed_actions"] = actions
            groups[-1]["assessment"] = {**claim, "rationale": rationale}
            groups[-1]["evidence_sha256"] = _digest(claim)

    def name_entry(kind, identifier, tokens):
        label = "".join(tokens)
        if not label:
            return
        charge("items", len(label))
        grams = name_grams(label)
        labels[kind, identifier] = grams
        for gram in sorted(grams):
            charge("items")
            name_index[kind, gram].append(identifier)

    try:
        charge("items", 1 + admission_work)
        # Each validated declaration costs at least one visit before any group can be emitted.
        if ModelIndex.declaration_count(model) > max_items - work["items"]:
            raise _Limit("items")
        index = ModelIndex.for_model(model)
        object_rows, fact_rows = index.sorted_vocabulary()
        objects = dict(object_rows)
        role_maps = index.role_object_types()
        foreign = {
            row.element_id for row in model._provenance if row.origin != "model" and row.element_id
        }
        if inventory:
            pins = {f"includes[{pin.id}]": pin.sha256 for pin in model._included}
            owners = {row.element_id: pins[row.origin] for row in model._provenance if row.origin in pins}
        for kind, elements in (("object", object_rows), ("fact", fact_rows)):
            for identifier, element in elements:
                charge("items")
                provenance = element.get("provenance") or {}
                spans, located_rows = located_spans(provenance, charge)
                sample_spans = {row: span for row, span in located_rows}
                if kind == "object":
                    object_locations[identifier] = spans
                    spans_by_object[identifier] = {
                        span["document_sha256"] for span in spans if "document_sha256" in span
                    }
                else:
                    roles = role_maps[identifier]
                    sample_evidence = []
                    for i, row in enumerate(element.get("sample_population") or []):
                        charge("items", 1 + len(roles))
                        row_evidence = {"row": i, "span": sample_spans.get(i)}
                        sample_evidence.append(row_evidence)
                        for key, player in roles.items():
                            if key in row and objects.get(player, {}).get("kind") == "entity":
                                observed[player].add(identity_key(row[key]))
                                observations[player].append(
                                    {"fact": identifier, "role": key, **row_evidence}
                                )
                if inventory:
                    charge("items", 1 + len(spans) + len(located_rows))
                    if kind == "object" and element.get("kind") == "entity":
                        eligible["read_only" if identifier in foreign else "root"].append(identifier)
                    fields = ("name", "description", "definition", "subtype_of", "roles",
                              "constraints", "sample_population", "objectification")
                    declarations.append({
                        "kind": element.get("kind", kind), "root_owned": identifier not in foreign,
                        **index.vocabulary_fields(kind, element),
                        **({"pin_sha256": owners[identifier]} if identifier in owners else {}),
                        **{key: element[key] for key in fields if key in element},
                        "spans": spans, "sample_spans": sample_spans,
                        **({"sample_locators": [{"row": row, "span": span} for row, span in located_rows]}
                           if len(located_rows) > len(sample_spans) else {}),
                    })
                if kind == "fact":
                    exact[exact_reading_key(element)].append(identifier)
                    if _compared is None:
                        facts_by_arity[len(roles)].append((identifier, element))
                if identifier in foreign:
                    if kind == "fact":
                        evidence[kind, identifier] = {
                            "id": identifier, "reading": element["reading"], "spans": spans,
                            "role_players": tuple(roles.values()), "root_owned": False,
                        }
                    if kind == "object" and (identifier in nominated_ids or element.get("kind") == "entity"):
                        evidence[kind, identifier] = {"id": identifier, "name": element.get("name") or identifier,
                                                      "spans": spans, "root_owned": False}
                    continue
                name = element.get("name") or identifier
                tokens = _tokens(name)
                item = {"id": identifier, "name": name, "spans": spans}
                evidence[kind, identifier] = item
                name_entry(kind, identifier, tokens)
                if kind == "object":
                    reference = element.get("reference") or {}
                    if (
                        element.get("kind") == "value" or reference.get("mode") == "unit-based"
                    ) and tokens:
                        primitive = index.primitive(identifier, variant="strict")
                        item["primitive"] = primitive
                        if reference.get("mode") == "unit-based":
                            item["unit"] = reference["unit"]
                            item["measure_type"] = reference["measure_type"]
                            buckets["unit", kind, (primitive, reference["measure_type"])].append(
                                identifier
                            )
                        elif len(tokens) > 1 and tokens[-1] in _UNITS:
                            item["unit"] = tokens[-1]
                            buckets["unit", kind, (primitive, tuple(tokens[:-1]))].append(
                                identifier
                            )
                        counted = counted_noun(tokens)
                        if counted is not None:
                            frame, item["counted_noun"] = counted
                            buckets["counted-noun", kind, (primitive, frame)].append(identifier)
                    continue
                roles = role_maps[identifier]
                players = tuple(roles.values())
                item["role_players"] = players
                charge(
                    "items", sum(len(object_locations.get(player, ())) for player in set(players))
                )
                item["player_spans"] = {
                    player: object_locations.get(player, []) for player in sorted(set(players))
                }
                item["reading"] = element["reading"]
                buckets["role-players", kind, role_player_signature(roles)].append(identifier)
                shape = _reading_shape(element["reading"], players, spans_by_object)
                buckets["reading-shape", kind, shape].append(identifier)
                item["samples"] = sorted(sample_evidence, key=canonical_json_bytes)
        if inventory:
            for ref, constraint, host in index.iter_constraints_shared():
                charge("items")
                if host is None:
                    global_constraints.append({"ref": ref, "constraint": constraint})
        for members in exact.values():
            if len(members) > 1:
                emit("identical", "fact", members, 100)
                if all(member in foreign for member in members):
                    groups[-1]["allowed_actions"] = ["leave"]
                    groups[-1]["leave_reason"] = "all identical facts belong to pinned includes"
        for identifier, values in sorted(observed.items()):
            if len(values) == 1 and identifier not in foreign and ("object", identifier) in evidence:
                evidence["object", identifier]["observations"] = sorted(
                    observations[identifier], key=canonical_json_bytes
                )
                emit("singleton", "object", [identifier], 100)
        for (signal, kind, _), ids in buckets.items():
            if len(ids) < 2:
                continue
            qualifier = {"unit": "unit", "counted-noun": "counted_noun"}.get(signal)
            if qualifier and len({evidence[kind, member][qualifier] for member in ids}) < 2:
                continue
            emit(signal, kind, ids, 90)
        compared = set()
        counted = compared if _compared is None else _compared
        for (kind, _), ids in sorted(name_index.items()):
            for a, b in combinations(ids, 2):
                charge("items")
                pair = kind, a, b
                if pair in compared:
                    continue
                if pair not in counted:
                    charge("pairs")
                    counted.add(pair)
                compared.add(pair)
                left, right = labels[kind, a], labels[kind, b]
                charge("items", min(len(left), len(right)))
                ratio = 2 * len(left & right) / (len(left) + len(right))
                if ratio >= 0.85:
                    emit("near-name", kind, [a, b], round(100 * ratio))
        for claim, rationale in assessments:
            ordered = claim["members"]
            charge("items", 1 + len(ordered) + len(claim["evidence"]))
            for left, right in combinations(ordered, 2):
                charge("items")
                a, b = sorted((left, right))
                key = "object", a, b
                if key not in counted:
                    charge("pairs")
                    counted.add(key)
                interpretation = (claim["relation"], left if claim["relation"] == "subtype" else None)
                if restrictions.setdefault((a, b), interpretation) != interpretation:
                    raise ValueError("conflicting assessments of the same entity pair")
            emit("nominated", "object", ordered, 90, (claim, rationale))
        if _compared is None:  # Cross-model discovery owns its own mapping signals.
            comparable = (row for rows in facts_by_arity.values() if len(rows) > 1 for row in rows)
            for members, witnesses in _substitution_pairs(comparable, objects, charge, counted).items():
                emit("reading-substitution", "object", members, 90)
                group = groups[-1]
                group.update(distinct_templates=len(witnesses), witnesses=witnesses,
                             evidence_sha256=_digest([group["evidence"], witnesses]))
                pinned = foreign.intersection(members)
                if pinned:
                    group["allowed_actions"] = ["leave", "merge"] if len(pinned) == 1 else ["leave"]
    except _Limit as error:
        reason = str(error) + "-limit"
    else:
        reason = "complete"
    return {
        **({"inventory": declarations, "global_constraints": global_constraints,
            "eligible_nomination_members": eligible} if inventory else {}),
        "schema_version": 1,
        "complete": reason == "complete",
        "reason": reason,
        "work": work,
        "groups": sorted(groups, key=_group_order),
    }
