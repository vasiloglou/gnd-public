from pathlib import Path
import json, time, resource
from gnd.model import load_model_bytes
from gnd.evolve.candidates import discover_candidates


def measure(count, items, pairs):
    rows = [
        {
            "id": f"v{i}",
            "name": f"IdenticalSharedLongNameAcrossAllOfTheseTypes{i:04}",
            "kind": "value",
            "primitive": "Integer",
        }
        for i in range(count)
    ]
    doc = json.dumps({"version": 1, "object_types": rows, "fact_types": []}).encode()
    model = load_model_bytes(doc, source=Path("dense.json"))
    start = time.monotonic()
    r = discover_candidates(model, max_items=items, max_pairs=pairs)
    elapsed = time.monotonic() - start
    size = (
        sum(
            len(s.encode())
            for s in json.JSONEncoder(ensure_ascii=False, sort_keys=True).iterencode(r)
        )
        + 1
    )
    print(
        json.dumps(
            dict(
                n=count,
                max_items=items,
                max_pairs=pairs,
                groups=len(r["groups"]),
                complete=r["complete"],
                reason=r["reason"],
                work=r["work"],
                serialized_bytes=size,
                discovery_seconds=round(elapsed, 3),
                process_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            )
        ),
        flush=True,
    )


if __name__ == "__main__":
    import sys

    measure(*map(int, sys.argv[1:]))
