"""Time fresh CLI processes for the admission corpus. macOS wait4 reports RSS bytes."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time


def write(directory, identifier, children, padding=0):
    path = directory / (identifier + ".json")
    document = {"version": 4, "model_id": identifier, "object_types": [], "fact_types": []}
    if children:
        document = {"version": 6, "model_id": identifier, "includes": [
            {"id": child.stem, "path": child.name, "sha256": hashlib.sha256(child.read_bytes()).hexdigest()}
            for child in children]}
    path.write_bytes(json.dumps(document, separators=(",", ":"), sort_keys=True).encode() + b"\n")
    if padding:
        with path.open("ab") as stream:
            stream.write(b" " * (padding - path.stat().st_size))
    return path


def run():
    with TemporaryDirectory() as scratch:
        root = Path(scratch)
        leaves = [write(root, f"pad{i}", [], 8 << 20) for i in range(3)]
        paths = {}
        for name, group in (("depth-eight-one-leaf", leaves[:1]), ("depth-eight-three-leaves", leaves)):
            child = write(root, name + "0", group)
            for i in range(1, 8):
                child = write(root, name + str(i), [child])
            paths[name] = child
        children = [write(root, f"area{i}", [write(root, f"seed{i}{j}", []) for j in range(7)])
                    for i in range(8)]
        paths["wide-64"] = write(root, "wide", children)
        for name, path in paths.items():
            start = time.monotonic()
            with subprocess.Popen([sys.executable, "-m", "gnd", "validate", str(path)],
                                  stdout=subprocess.DEVNULL) as process:
                _, status, usage = os.wait4(process.pid, 0)
                process.returncode = os.waitstatus_to_exitcode(status)
                if process.returncode:
                    raise RuntimeError(f"validate failed for {name}: {process.returncode}")
            elapsed = time.monotonic() - start
            rss = usage.ru_maxrss if sys.platform == "darwin" else usage.ru_maxrss * 1024
            print(f"{name} {elapsed:.3f} seconds, {rss} bytes process peak RSS")
            assert elapsed < 30


if __name__ == "__main__":
    run()
