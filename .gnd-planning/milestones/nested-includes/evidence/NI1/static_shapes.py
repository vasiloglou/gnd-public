"""Measure serialized example declarations without invoking a v6 resolver."""
import hashlib
import json


def tree(name, fanout, depth=0):
    document = {"version": 4, "model_id": name, "object_types": [], "fact_types": []}
    descendants = []
    if fanout:
        document = {"version": 6, "model_id": name, "includes": []}
        for index in range(fanout[0]):
            child = f"{name}-{index}"
            raw, rows = tree(child, fanout[1:], depth + 1)
            descendants.extend(rows)
            document["includes"].append({
                "id": child, "path": child + ".json", "sha256": hashlib.sha256(raw).hexdigest()
            })
    raw = (json.dumps(document, sort_keys=True, separators=(",", ":")) + "\n").encode()
    return raw, [(depth, len(raw)), *descendants]


if __name__ == "__main__":
    for name, fanout in [("chain", (1, 1, 1)), ("wide", (8, 7))]:
        _, rows = tree("paper", fanout)
        print(name, len(rows) - 1, max(depth for depth, _ in rows), max(fanout),
              sum(size for depth, size in rows if depth))
