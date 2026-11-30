"""Replay source and counterfactual populations against a roster model."""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path


def probe(case, cli):
    cases = {
        "source": ([], [], [], 0),
        "source-strict": ([], [], [], 2),
        "Elm loses a necessary signature": ([], [("filed", "Elm")], [], 1),
        "Elm loses that claim too": ([], [("filed", "Elm"), ("scheduled", "Elm")], [], 0),
        "Iris loses invitation": ([], [("invited", "Iris")], [], 1),
        "Yew retains invitation": ([], [("filed", "Yew")], [], 0),
        "Yew retains conjunction": ([], [("invited", "Yew")], [], 0),
        "Ash wrongly scheduled": ([("scheduled", "Ash")], [], [], 1),
        "Rue wrongly omitted from known negatives": ([], [("known_unscheduled", "Rue")], [], 1),
        "Elm given conflicting invitation": ([("invited", "Elm")], [], [], 1),
        "Ash given conflicting filing": ([("filed", "Ash")], [], [], 1),
        "Ash given conflicting invitation": ([("invited", "Ash")], [], [], 1),
        "Rue given conflicting invitation": ([("invited", "Rue")], [], [], 1),
        "Rue given conflicting endorsement": ([("endorsed", "Rue")], [], [], 1),
        "partial claims": ([], [], ["scheduled"], 4),
        "rostered note lacks invitation": ([("rostered", "Elm")], [], [], 0),
        "rostered poster invited": ([("rostered", "Yew")], [], [], 0),
        "rostered poster lacks invitation": ([("rostered", "Yew")], [("invited", "Yew")], [], 0),
    }
    out = {}
    for label, (add, remove, uncovered, expected) in cases.items():
        pop = json.loads((case / "population.json").read_text())
        facts = pop["facts"]
        for key, value in add:
            facts.setdefault(key, []).append({"item": value})
        for key, value in remove:
            facts[key].remove({"item": value})
        for key in uncovered:
            pop["population"]["covers"].remove(key)
            del facts[key]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "probe.json"
            path.write_text(json.dumps(pop))
            cmd = [cli, "check", str(case / "model.json"), str(path), "--format", "json"]
            if label != "source-strict":
                cmd.append("--allow-vacuous")
            result = subprocess.run(cmd, capture_output=True, check=False)
        report = json.loads(result.stdout)
        assert result.returncode == expected, (label, report)
        assert report["counts"]["warning"] == (label == "rostered poster lacks invitation"), label
        out[label] = {
            "exit": result.returncode,
            "counts": report["counts"],
            "derivations": [[v["derivation_ref"], v["verdict"]] for v in report["derivations"]],
            "offenders": [v["offending_facts"] for v in report["verdicts"] if v["offending_facts"]],
        }
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--gnd", default="gnd")
    args = parser.parse_args()
    print(json.dumps(probe(args.case, args.gnd), indent=2))
