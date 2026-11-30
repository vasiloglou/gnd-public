"""Stage one synthetic case for an author or independent reviewer in a fresh directory."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

from gnd.model import load_model
from gnd.redaction import RedactionPolicy

CORPUS = Path(__file__).resolve().parent
SKILLS = CORPUS.parents[3] / "src/gnd/skills"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def comparison_allows(record, model, population):
    """Offline ST1 fixture oracle. This is not a product acceptance API."""
    return record == {
        "source_sha256": digest(model.parent / "source.txt"),
        "model_sha256": digest(model),
        "population_sha256": digest(population),
        "decision": "supported",
    }


def stage(case, dest, recipient, model="model.yaml", population="population.yaml", cli="gnd", comparison=None):
    if recipient == "compression":
        if not comparison_allows(comparison, case / "model.yaml", case / "population.yaml"):
            return "blocked"
    dest.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(case / "source.txt", dest / "source.txt")
    if recipient == "author":
        shutil.copyfile(SKILLS / "gnd-authoring/SKILL.md", dest / "guide.md")
        for name in ("representation-format", "constraint-reference", "population-format"):
            shutil.copyfile(SKILLS / f"gnd-orm-core/references/{name}.md", dest / f"{name}.md")
        return "ready"
    shutil.copyfile(SKILLS / "gnd-authoring/review.md", dest / "instructions.md")
    args = [cli, "validate", model]
    valid = subprocess.run(args, cwd=case, capture_output=True)
    if valid.returncode:
        return "incomplete"
    loaded = load_model(str(case / model))
    if loaded.source.get("mode") == "unattended":
        bound = subprocess.run([*args, "--document", "source.txt", "--require-documents"], cwd=case, capture_output=True)
        if bound.returncode:
            return "incomplete"
    checked = subprocess.run([cli, "check", model, population, "--format", "json"], cwd=case, capture_output=True)
    if checked.returncode:
        return "incomplete"
    schema = subprocess.run([cli, "verbalize", "model", model], cwd=case, capture_output=True)
    rows = subprocess.run([cli, "verbalize", "population", model, population, "--format", "jsonl"],
                          cwd=case, capture_output=True)
    if schema.returncode or rows.returncode or not schema.stdout.strip() or not rows.stdout.strip():
        return "incomplete"
    (dest / "schema.txt").write_bytes(schema.stdout)
    (dest / "rows.jsonl").write_bytes(rows.stdout)
    policy = RedactionPolicy.from_model(loaded)
    if any(policy.fact_roles(json.loads(line)["fact_ref"]["fact_type"]) for line in rows.stdout.splitlines()):
        return "unassessable"
    return "warning" if json.loads(checked.stdout)["counts"]["warning"] else "ready"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=list("abcd"))
    parser.add_argument("recipient", choices=["author", "reviewer", "compression"])
    parser.add_argument("destination", type=Path)
    parser.add_argument("--model", default="model.yaml")
    parser.add_argument("--population", default="population.yaml")
    parser.add_argument("--gnd", default="gnd")
    parser.add_argument("--comparison", type=Path)
    args = parser.parse_args()
    comparison = json.loads(args.comparison.read_text()) if args.comparison else None
    print(stage(CORPUS / args.case, args.destination, args.recipient, args.model, args.population, args.gnd, comparison))
