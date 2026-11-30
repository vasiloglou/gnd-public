"""Stage one synthetic case for an author or independent reviewer in a fresh directory."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

CORPUS = Path(__file__).resolve().parent
SKILLS = CORPUS.parents[3] / "src/gnd/skills"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def comparison_allows(record, model, population):
    """Offline ST1 fixture oracle. This is not a product acceptance API."""
    return record == {
        "model_sha256": digest(model),
        "population_sha256": digest(population),
        "decision": "supported",
    }


def stage(case, dest, recipient, model="model.yaml", population="population.yaml", cli="gnd"):
    dest.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(case / "source.txt", dest / "source.txt")
    if recipient == "author":
        shutil.copyfile(SKILLS / "gnd-authoring/SKILL.md", dest / "guide.md")
        for name in ("representation-format", "constraint-reference", "population-format"):
            shutil.copyfile(SKILLS / f"gnd-orm-core/references/{name}.md", dest / f"{name}.md")
        return "ready"
    shutil.copyfile(SKILLS / "gnd-authoring/review.md", dest / "instructions.md")
    schema = subprocess.run([cli, "verbalize", "model", model], cwd=case, capture_output=True)
    rows = subprocess.run([cli, "verbalize", "population", model, population, "--format", "jsonl"],
                          cwd=case, capture_output=True)
    if schema.returncode or rows.returncode or not schema.stdout.strip() or not rows.stdout.strip():
        return "incomplete"
    (dest / "schema.txt").write_bytes(schema.stdout)
    (dest / "rows.jsonl").write_bytes(rows.stdout)
    if any("[REDACTED INSTANCE DETAIL]" in json.loads(line)["sentence"] for line in rows.stdout.splitlines()):
        return "unassessable"
    return "ready"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=list("abcd"))
    parser.add_argument("recipient", choices=["author", "reviewer"])
    parser.add_argument("destination", type=Path)
    parser.add_argument("--model", default="model.yaml")
    parser.add_argument("--population", default="population.yaml")
    parser.add_argument("--gnd", default="gnd")
    args = parser.parse_args()
    print(stage(CORPUS / args.case, args.destination, args.recipient, args.model, args.population, args.gnd))
