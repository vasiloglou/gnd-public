"""Reproducible discovery calibration. Run from the repository root."""

import hashlib
import json
import time
from pathlib import Path

from gnd.evolve.candidates import discover_candidates
from gnd.model import load_model_bytes


def probe(count, prefix, items, pairs):
    objects = []
    for i in range(count):
        suffix = hashlib.sha256(str(i).encode()).hexdigest()[:12]
        objects.append(
            {"id": f"v{i}", "name": prefix + suffix, "kind": "value", "primitive": "Integer"}
        )
    raw = json.dumps({"version": 1, "object_types": objects, "fact_types": []}).encode()
    model = load_model_bytes(raw, source=Path("synthetic.json"))
    start = time.monotonic()
    result = discover_candidates(model, max_items=items, max_pairs=pairs)
    return {
        "object_types": count,
        "prefix": prefix,
        "max_items": items,
        "max_pairs": pairs,
        "complete": result["complete"],
        "reason": result["reason"],
        "work": result["work"],
        "groups": len(result["groups"]),
        "seconds": round(time.monotonic() - start, 3),
    }


for case in ((512, ""), (512, "Shared"), (1729, ""), (1729, "Shared")):
    for caps in ((100_000, 25_000), (20_000_000, 1_000_000)):
        print(json.dumps(probe(*case, *caps)), flush=True)
