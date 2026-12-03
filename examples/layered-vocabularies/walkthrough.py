"""Run the paper example against an installed GND CLI in a disposable directory."""
import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def write(path, doc):
    path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")


def invoke(*args, expected=0):
    result = subprocess.run(["gnd", *map(str, args)], capture_output=True, text=True, check=False)
    output = result.stdout + result.stderr
    if result.returncode != expected:
        raise RuntimeError(f"gnd {args[0]} returned {result.returncode}\n{output}")
    return result


def gnd(*args):
    return invoke(*args).returncode


def refusal(model, path, rule, message):
    result = invoke("validate", model, "--format", "json", expected=3)
    issues = json.loads(result.stdout)["issues"]
    if len(issues) != 1 or any(issues[0][k] != v for k, v in
                               (("path", path), ("rule_id", rule), ("message", message))):
        raise RuntimeError(f"Unexpected validation issues: {issues}")
    issue = issues[0]
    return {"exit": result.returncode, "reason": issue["rule_id"], "path": issue["path"],
            "message": issue["message"]}


def refresh(parent):
    """Update only the hashes declared in one file."""
    doc = read(parent)
    for edge in doc["includes"]:
        edge["sha256"] = digest(parent.parent / edge["path"])
    write(parent, doc)


def run():
    here = Path(__file__).resolve().parent
    with TemporaryDirectory() as temporary:
        scratch = Path(temporary).resolve(strict=True)
        shared = scratch / "shared"
        shared.mkdir()
        shutil.copytree(here / "cluster", shared / "cluster")
        paper = shared / "paper.orm.json"
        shutil.copyfile(here / paper.name, paper)
        second = shared / "second.orm.json"
        write(second, {**read(paper), "model_id": "second-paper"})
        statuses = [gnd("validate", model) for model in (paper, second)]
        independent = scratch / "independent"
        shutil.copytree(shared, independent)
        copied = independent / paper.name
        copied_status = gnd("validate", copied)
        gnd("flatten", paper, "--out", shared / "flat")
        record = read(shared / "flat/paper.orm.flattening.json")
        owners = {row["element_id"]: {k: row[k] for k in ("id_path", "owner_sha256")} for row in record["origins"]}
        chain = [shared / edge["path"] for edge in record["includes"]]
        for edge in record["includes"]:
            if digest(independent / edge["path"]) != edge["sha256"]:
                raise RuntimeError("The copied subtree does not match its original pin")
        cluster, area, vocabulary = chain
        # Add a real concept to the general vocabulary, leaving all old pins in place.
        general = read(vocabulary)
        general["object_types"].append({"id": "edition_name", "name": "EditionName",
                                        "kind": "value", "primitive": "String"})
        write(vocabulary, general)
        stale = refusal(paper, 'includes[["cluster","area","general"]]', "include:hash-mismatch", "include:hash-mismatch")
        for parent in (area, cluster, paper):
            refresh(parent)
        repaired = gnd("validate", paper)
        refusal(second, 'includes[["cluster"]]', "include:hash-mismatch", "include:hash-mismatch")
        refresh(second)
        gnd("validate", second)
        gnd("validate", copied)

        projection = shared / "flat/paper.orm.flat.orm.json"
        trial = shared / "projection-consumer.json"
        write(trial, {"version": 6, "includes": [{"id": "projected",
              "path": projection.relative_to(shared).as_posix(), "sha256": digest(projection)}]})
        rejected = refusal(trial, 'includes[["projected"]]', "include:forbidden-section",
                           "include:forbidden-section: rejected_proposals")
        return {"record_format": record["format"], "edges_per_paper": len(chain),
                "owners": owners, "edge_paths": [{k: edge[k] for k in ("declared_path", "path")}
                                               for edge in record["includes"]], "validate_shared_papers": statuses,
                "validate_disjoint_copy": copied_status, "stale_leaf": stale,
                "valid_after_repin": repaired, "flattened_child": rejected}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
