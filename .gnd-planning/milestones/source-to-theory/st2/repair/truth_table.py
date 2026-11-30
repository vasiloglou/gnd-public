"""Check both possible scheduling claims for every combination of its three premises."""

import argparse
import itertools
import json
import subprocess
import tempfile
from pathlib import Path


def check_table(case, cli):
    result = []
    for e, f, i in itertools.product((False, True), repeat=3):
        outcomes = []
        for claimed in (False, True):
            pop = json.loads((case / "population.json").read_text())
            pop["instances"]["note"].append("Test witness")
            for fact, present in zip(
                ("endorsed", "filed", "invited", "scheduled"), (e, f, i, claimed), strict=True
            ):
                if present:
                    pop["facts"][fact].append({"item": "Test witness"})
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "population.json"
                path.write_text(json.dumps(pop))
                run = subprocess.run(
                    [
                        cli,
                        "check",
                        case / "model.json",
                        path,
                        "--allow-vacuous",
                        "--format",
                        "json",
                    ],
                    capture_output=True,
                    check=False,
                )
            verdict = next(
                v["verdict"]
                for v in json.loads(run.stdout)["derivations"]
                if v["derivation_ref"] == "derivation:scheduled"
            )
            correct = claimed == ((e and f) or i)
            assert (run.returncode, verdict) == ((0, "pass") if correct else (1, "fail"))
            outcomes.append(verdict)
        result.append(
            {
                "endorsed": e,
                "filed": f,
                "invited": i,
                "claim_absent": outcomes[0],
                "claim_present": outcomes[1],
            }
        )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--gnd", default="gnd")
    args = parser.parse_args()
    print(json.dumps(check_table(args.case, args.gnd), indent=2))
