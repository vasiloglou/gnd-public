"""Bounded evidence about entity additions and newly declared subtype links."""

from collections import defaultdict
from unicodedata import normalize

from gnd.model_index import ModelIndex
from gnd.model_queries import CompositePrimitive, ordered_declared_roles
from gnd.popvalidate import accepts_population_scalar
from gnd.refscheme import entity_reference
from gnd.values import Scalar, canonical_scalar

from .candidates import _tokens, counted_noun, name_grams
from .models import ElementLocator, EvolutionOperationKind
from .substitutions import fact_witnesses

DEFAULT_KIND_LIMIT = 100_000


class _Exhausted(Exception):
    pass


class _Meter:
    def __init__(self, limit):
        if type(limit) is not int or limit < 0:
            raise ValueError("kind report work limit must be a nonnegative integer")
        self.remaining = limit
        self.work = {"declarations": 0, "bindings": 0, "comparisons": 0}

    def charge(self, category, amount=1):
        if amount > self.remaining:
            raise _Exhausted
        self.remaining -= amount
        self.work[category] += amount


def _label(name):
    normalized = normalize("NFKC", name)
    pieces = []
    for index, char in enumerate(normalized):
        if index and (
            (char.isdigit() and normalized[index - 1].isalpha())
            or (char.isalpha() and normalized[index - 1].isdigit())
        ):
            pieces.append(" ")
        pieces.append(char)
    return _tokens("".join(pieces))


def _reference_key(primitive, value):
    """Use the declared population type before comparing or displaying samples."""
    if isinstance(primitive, CompositePrimitive):
        if not isinstance(value, dict) or value.keys() != dict(primitive.fields).keys():
            return None
        parts = tuple(
            _reference_key(field_type, value[name]) for name, field_type in primitive.fields
        )
        return ("record", parts) if None not in parts else None
    if primitive is None or not accepts_population_scalar(primitive, value):
        return None
    cell = canonical_scalar(value, primitive)
    if isinstance(cell, Scalar):
        return primitive, cell.kind, cell.token
    return None


def _sample_grade(name, values):
    if not values:
        return "insufficient", None
    if len(values) > 1:
        return "multiple", None
    (value,) = values.values()
    if not isinstance(value, str) or not value.isprintable():
        return "singleton", None
    left, right = _label(name), _label(value)
    if right and "".join(left) == "".join(right):
        return "exact", value
    if (
        right
        and len(left) > len(right)
        and (left[: len(right)] == right or left[-len(right) :] == right)
    ):
        return "modifier", value
    return "singleton", value


def _profile(identifier, obj, index):
    tokens = _label(obj.get("name") or identifier)
    reference = obj.get("reference") or {}
    unit = noun = None
    if reference.get("mode") == "unit-based":
        primitive = index.primitive(identifier, variant="strict")
        unit = ((primitive, reference["measure_type"]), reference["unit"])
        counted = counted_noun(tokens)
        if counted is not None:
            frame, word = counted
            noun = ((primitive, frame), word)
    return tokens, name_grams("".join(tokens)), unit, noun


def _signals(left, right):
    tokens, grams, unit, noun = left
    other, other_grams, other_unit, other_noun = right
    signals = []
    if other and len(tokens) > len(other) and tokens[-len(other) :] == other:
        signals.append("whole-token-suffix")
    if (
        grams
        and other_grams
        and 2 * len(grams & other_grams) >= 0.85 * (len(grams) + len(other_grams))
    ):
        signals.append("near-name")
    for name, first, second in (("unit", unit, other_unit), ("counted-noun", noun, other_noun)):
        if first and second and first[0] == second[0] and first[1] != second[1]:
            signals.append(name)
    return sorted(signals)


def object_origins(base_ids, proposal):
    """Map surviving current entity IDs to the preimage IDs they represent."""
    origins = {identifier: identifier for identifier in base_ids}
    for operation in proposal.operations if proposal is not None else ():
        loc = operation.locator
        if (
            isinstance(loc, ElementLocator)
            and loc.collection == "object_types"
            and operation.kind in (EvolutionOperationKind.DELETE, EvolutionOperationKind.RENAME)
        ):
            original = origins.pop(loc.element_id, None)
            if operation.kind is EvolutionOperationKind.RENAME and original is not None:
                origins[operation.after["id"]] = original
    return origins


def _row_meaning(obj, meter):
    row = (obj.get("description") or {}).get("row", "")
    meter.charge("comparisons", 1 + len(row))
    return " ".join(normalize("NFC", row).casefold().split())


def _seed_findings(snapshot, before, candidate, proposal, facts, meter, result):
    locator, seed = snapshot
    meter.charge("declarations", ModelIndex.declaration_count(seed))
    seed_objects, base_objects, grown = (
        ModelIndex.for_model(model).object_types_by_id() for model in (seed, before, candidate)
    )
    seeds = {i: obj for i, obj in seed_objects.items() if obj["kind"] == "entity"}
    if seed.model_id and (seed.model_id != before.model_id or seed.model_id != candidate.model_id):
        result.update(status="unavailable", reason="seed-lineage-mismatch")
        return
    for i, obj in seeds.items():
        meaning = _row_meaning(obj, meter)
        for declarations in (base_objects, grown):
            current = declarations.get(i)
            if (not current or current["kind"] != "entity" or obj.get("reference") != current.get("reference")
                    or meaning != _row_meaning(current, meter)):
                result.update(status="unavailable", reason="seed-lineage-mismatch")
                return

    uses = defaultdict(list)
    for fid, fact in facts:
        roles = ordered_declared_roles(fact)
        meter.charge("bindings", len(roles))
        for player in {role["object_type"] for role in roles}:
            uses[player].append(fid)
    def purpose(obj):
        ref = obj.get("reference") or {}
        meaning = _row_meaning(obj, meter)
        if meaning and ref.get("mode") == "popular" and ref.get("value_type"):
            return ref["value_type"], meaning
        return None

    def origins(model):
        meter.charge("declarations", len(model._provenance))
        return {row.element_id: row.origin for row in model._provenance
                if row.composed_address.startswith("$.object_types[") and row.element_id}

    source, target = origins(seed), origins(candidate)
    def cite(i, digest, mapping):
        return {"snapshot_sha256": digest, "object_id": i, "origin": mapping.get(i, "model"),
                "fields": ["description.row", "reference.mode", "reference.value_type"]}

    additions = defaultdict(list)
    for i, obj in grown.items():
        if i not in seed_objects and obj["kind"] == "entity" and len(uses[i]) >= 2 and (key := purpose(obj)):
            additions[key].append(i)
    found = []
    for i, obj in seeds.items():
        if len(uses[i]) > 1:
            continue
        key = purpose(obj)
        for j in additions.get(key, ()):
            meter.charge("comparisons", 1 + len(uses[i]) + len(uses[j]) + len(key[1]))
            found.append({"seed_kind": i, "grown_kind": j, "seed_uses": len(uses[i]), "grown_uses": len(uses[j]),
                              "seed_fact_ids": uses[i], "grown_fact_ids": uses[j],
                              "basis": {"reference_mode": "popular", "value_type": key[0], "row_meaning": key[1]},
                              "seed_declaration": cite(i, locator.sha256, source),
                              "grown_declaration": cite(j, proposal.candidate_model.sha256, target)})
    result.update(status="complete", reason=None, findings=sorted(
        found, key=lambda row: (row["seed_uses"]-row["grown_uses"], row["seed_kind"], row["grown_kind"])))


def kind_evidence(before, candidate, proposal=None, *, limit=DEFAULT_KIND_LIMIT, version=3, seed=None):
    if version == 3 and seed is not None and proposal is None:
        raise ValueError("seed comparison requires a proposal with a bound candidate snapshot")
    meter = _Meter(limit)
    entities, alternatives = [], []
    result = {
        "version": version,
        "complete": False,
        "limit": limit,
        "work": meter.work,
        "entities": entities,
        "alternatives": alternatives,
    }
    if version in (2, 3):
        result["fact_matches"] = []
        meter.work["substitutions"] = 0
    elif version != 1:
        raise ValueError("unsupported kind report version")
    if version == 3:
        result["seed_reuse"] = {"seed": seed[0].model_dump() if seed else None,
                                "status": "incomplete" if seed else "unavailable",
                                "reason": "kind-limit" if seed else "seed-not-supplied", "findings": []}
    observations = defaultdict(dict)
    try:
        meter.charge("declarations", sum(map(ModelIndex.declaration_count, (before, candidate))))
        base_index, final_index = map(ModelIndex.for_model, (before, candidate))
        base_objects, base_facts = base_index.sorted_vocabulary()
        objects, facts = final_index.sorted_vocabulary()
        old = {i: obj for i, obj in base_objects if obj.get("kind") == "entity"}
        current = {i: obj for i, obj in objects if obj.get("kind") == "entity"}
        origins = {
            i: original for i, original in object_origins(old, proposal).items() if i in current
        }
        for i, obj in current.items():
            added = i not in origins
            prior_edges = set(old.get(origins.get(i), {}).get("subtype_of") or ())
            edges = sorted(
                parent
                for parent in set(obj.get("subtype_of") or ())
                if origins.get(parent) not in prior_edges
            )
            if added or edges:
                entities.append(
                    {
                        "id": i,
                        "added": added,
                        "new_supertypes": edges,
                        "sample_source": "proposed" if added else "candidate-including-retained",
                        "distinct_references": 0,
                        "unresolved_bindings": 0,
                        "evidence_grade": "incomplete",
                        "singleton_reference": None,
                    }
                )
        rows_by_id = {row["id"]: row for row in entities}
        primitives = {}
        if entities:
            role_maps = final_index.role_object_types()
            for fact_id, fact in facts:
                for sample in fact.get("sample_population") or ():
                    for role_name, player in role_maps[fact_id].items():
                        meter.charge("bindings")
                        if player not in rows_by_id:
                            continue
                        if player not in primitives:
                            identity, value_type = entity_reference(player, candidate)
                            primitives[player] = (
                                final_index.primitive(value_type, variant="strict")
                                if identity == "direct"
                                else None
                            )
                        value = sample.get(role_name)
                        key = _reference_key(primitives[player], value)
                        if key is not None:
                            observations[player][key] = value
                        else:
                            rows_by_id[player]["unresolved_bindings"] += 1
        for row in entities:
            i = row["id"]
            if row["unresolved_bindings"]:
                row["evidence_grade"] = "unresolved"
                continue
            row["evidence_grade"], row["singleton_reference"] = _sample_grade(
                current[i].get("name") or i, observations[i]
            )
        profiles = {}
        candidates = sorted(origins)
        for row in entities:
            if row["added"]:
                i = row["id"]
                left = _profile(i, current[i], final_index)
                for j in candidates:
                    meter.charge("comparisons")
                    if j not in profiles:
                        original = origins[j]
                        profiles[j] = _profile(original, old[original], base_index)
                    signals = _signals(left, profiles[j])
                    if signals:
                        alternatives.append({"added": i, "existing": j, "signals": signals})
        if version in (2, 3):
            meter.charge("substitutions", len(proposal.operations) if proposal is not None else 0)
            all_origins = object_origins((i for i, _ in base_objects), proposal)
            surviving = {i: all_origins[i] for i, _ in objects if i in all_origins}
            fact_witnesses(base_facts, facts, proposal, surviving, result, meter)
        if seed is not None and version == 3:
            _seed_findings(seed, before, candidate, proposal, facts, meter, result["seed_reuse"])
    except _Exhausted:
        pass
    else:
        result["complete"] = True
    for row in entities:
        row["distinct_references"] = len(observations[row["id"]])
    return result
