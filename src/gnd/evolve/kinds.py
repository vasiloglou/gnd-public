"""Bounded evidence about entity additions and newly declared subtype links."""

from collections import defaultdict
from unicodedata import normalize

from gnd.artifacts import canonical_json_bytes
from gnd.model_index import ModelIndex
from gnd.refscheme import entity_reference

from .candidates import _tokens, counted_noun, name_grams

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
    return _tokens(normalize("NFKC", name))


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


def kind_evidence(before, candidate, *, limit=DEFAULT_KIND_LIMIT):
    meter = _Meter(limit)
    entities, alternatives = [], []
    result = {
        "version": 1,
        "complete": False,
        "limit": limit,
        "work": meter.work,
        "entities": entities,
        "alternatives": alternatives,
    }
    observations = defaultdict(dict)
    try:
        meter.charge("declarations", sum(map(ModelIndex.declaration_count, (before, candidate))))
        base_index, final_index = map(ModelIndex.for_model, (before, candidate))
        base_objects, _ = base_index.sorted_vocabulary()
        objects, facts = final_index.sorted_vocabulary()
        old = {i: obj for i, obj in base_objects if obj.get("kind") == "entity"}
        current = {i: obj for i, obj in objects if obj.get("kind") == "entity"}
        for i, obj in current.items():
            added = i not in old
            edges = sorted(
                set(obj.get("subtype_of") or ()) - set(old.get(i, {}).get("subtype_of") or ())
            )
            if added or edges:
                entities.append(
                    {
                        "id": i,
                        "added": added,
                        "new_supertypes": edges,
                        "sample_source": "proposed" if added else "candidate-including-retained",
                        "distinct_references": 0,
                        "evidence_grade": "incomplete",
                        "singleton_reference": None,
                    }
                )
        identity = {row["id"]: entity_reference(row["id"], candidate)[0] for row in entities}
        if entities:
            for _, fact in facts:
                for sample in fact.get("sample_population") or ():
                    for role in fact["roles"]:
                        meter.charge("bindings")
                        i = role["object_type"]
                        value = sample.get(role["role_name"])
                        if value is None or identity.get(i) not in ("direct", "composite"):
                            continue
                        if (identity[i] == "composite") != isinstance(value, dict):
                            continue
                        observations[i][canonical_json_bytes(value, exact_numbers=True)] = value
        for row in entities:
            i = row["id"]
            row["evidence_grade"], row["singleton_reference"] = _sample_grade(
                current[i].get("name") or i, observations[i]
            )
        profiles = {}
        for row in entities:
            if row["added"]:
                i = row["id"]
                left = _profile(i, current[i], final_index)
                for j, other in old.items():
                    meter.charge("comparisons")
                    if j not in profiles:
                        profiles[j] = _profile(j, other, base_index)
                    signals = _signals(left, profiles[j])
                    if signals:
                        alternatives.append({"added": i, "existing": j, "signals": signals})
    except _Exhausted:
        pass
    else:
        result["complete"] = True
    for row in entities:
        row["distinct_references"] = len(observations[row["id"]])
    return result
