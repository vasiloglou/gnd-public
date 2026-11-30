"""Exercise the roster obligation for a new poster with and without the identity row."""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path


def probe(case, cli):
    pop = json.loads((case / "population.json").read_text())
    pop["instances"]["poster"].append("Linden")
    pop["facts"]["rostered"] = [{"item": "Linden"}]
    results = {}
    for identity in (False, True):
        if identity:
            pop["facts"]["poster_identity"].append({"item": "Linden"})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "probe.json"
            path.write_text(json.dumps(pop))
            run = subprocess.run(
                [cli, "check", case / "model.json", path, "--allow-vacuous", "--format", "json"],
                capture_output=True,
                check=False,
            )
        report = json.loads(run.stdout)
        results["with-identity" if identity else "missing-identity"] = {
            "exit": run.returncode,
            "offenders": [v for v in report["verdicts"] if v["verdict"] in ("warning", "fail")],
        }
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--gnd", default="gnd")
    args = parser.parse_args()
    print(json.dumps(probe(args.case, args.gnd), indent=2))
