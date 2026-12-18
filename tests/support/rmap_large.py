"""Deterministic large models for the Rmap time-bound tests (OB2 T4)."""

from __future__ import annotations

_MOD = {"source": "explicit", "status": "confirmed", "modality": "alethic", "provenance": {"user_quote": "generated"}}


def _uc(roles):
    return {"type": "uniqueness", "roles": roles, **_MOD}


def large_rmap_model(entities: int = 1400, fact_types: int = 4500) -> dict:
    """``entities`` popular-reference entities and ``fact_types`` fact types: one in four
    functional to a value type, m:n between entities, unary, or ternary with an n-1 key."""
    objects = [{"id": "code", "name": "Code", "kind": "value", "primitive": "String"}]
    for e in range(entities):
        objects.append({"id": f"e{e:05d}", "name": f"E{e:05d}", "kind": "entity",
                        "reference": {"mode": "popular", "value_type": f"e{e:05d}_id"}})
        objects.append({"id": f"e{e:05d}_id", "name": f"E{e:05d}Id", "kind": "value", "primitive": "Integer"})
    facts = []
    for f in range(fact_types):
        a, b, c = f"e{f % entities:05d}", f"e{(f * 7 + 1) % entities:05d}", f"e{(f * 13 + 2) % entities:05d}"
        fid = f"f{f:05d}"
        shape = f % 4
        if shape == 0:
            facts.append({"id": fid, "reading": f"{{E{a[1:]}}} has {{Code}}",
                          "roles": [{"object_type": a, "role_name": "subject"}, {"object_type": "code", "role_name": "code"}],
                          "constraints": [_uc(["subject"])]})
        elif shape == 1:
            facts.append({"id": fid, "reading": f"{{E{a[1:]}}} relates to {{E{b[1:]}}}",
                          "roles": [{"object_type": a, "role_name": "left"}, {"object_type": b, "role_name": "right"}],
                          "constraints": [_uc(["left", "right"])]})
        elif shape == 2:
            facts.append({"id": fid, "reading": f"{{E{a[1:]}}} is flagged",
                          "roles": [{"object_type": a, "role_name": "subject"}]})
        else:
            facts.append({"id": fid, "reading": f"{{E{a[1:]}}} meets {{E{b[1:]}}} at {{E{c[1:]}}}",
                          "roles": [{"object_type": a, "role_name": "first"}, {"object_type": b, "role_name": "second"},
                                    {"object_type": c, "role_name": "place"}],
                          "constraints": [_uc(["first", "second"])]})
    return {"version": 1, "source": {"kind": "text-conversation", "confidence": "standard", "mode": "guided"},
            "object_types": objects, "fact_types": facts}


def measure_rmap_models(paths, *, report_dispositions=False):
    """Measure normal wall time and algorithmic growth with timeit."""
    import gc
    from timeit import Timer

    from gnd.model import load_model
    from gnd.rmap import dispositions, map_model

    def collect_and_enable():
        gc.collect()
        gc.enable()

    measurements = []
    for path in paths:
        model = load_model(path)
        schema = None

        def run(current_model=model):
            nonlocal schema
            schema = map_model(current_model)
            if report_dispositions:
                dispositions(current_model, schema)

        # Keep the practical wall-time bound with normal collection. Timeit
        # ordinarily disables cyclic collection during each sample, isolating
        # algorithmic growth from generation-2 scheduling. Collect before every
        # sample outside the measured interval.
        wall = min(Timer(run, setup=collect_and_enable).repeat(repeat=3, number=1))
        algorithm = min(Timer(run, setup=gc.collect).repeat(repeat=3, number=1))
        measurements.append({
            "wall_seconds": wall,
            "algorithm_seconds": algorithm,
            "tables": [[table.name, len(table.unique_keys)] for table in schema.tables],
        })
    return measurements


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--dispositions", action="store_true")
    args = parser.parse_args()
    print(json.dumps(measure_rmap_models(args.paths, report_dispositions=args.dispositions)))
