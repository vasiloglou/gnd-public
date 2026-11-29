"""Replay the two public issue rows on a synthetic one-to-one population."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
RELATIONS = {
    "assertion_cites_passage": ("assertion", "passage"),
    "version_has_passage": ("version", "passage"),
    "assertion_in_version": ("assertion", "version"),
}


def write(path, doc):
    path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replay(work):
    objects = []
    kinds = ("assertion", "passage", "version")
    for kind in kinds:
        objects.extend(
            [
                {
                    "id": kind,
                    "name": kind.title(),
                    "kind": "entity",
                    "reference": {"mode": "popular", "value_type": kind + "_code"},
                },
                {
                    "id": kind + "_code",
                    "name": kind.title() + "Code",
                    "kind": "value",
                    "primitive": "String",
                },
            ]
        )
    declarations = [
        {
            "id": name,
            "reading": "{" + left.title() + "} links {" + right.title() + "}",
            "roles": [{"role_name": role, "object_type": role} for role in (left, right)],
        }
        for name, (left, right) in RELATIONS.items()
    ]
    write(
        work / "model.json",
        {
            "version": 1,
            "model_id": "functional-example",
            "source": {"kind": "fixture"},
            "object_types": objects,
            "fact_types": declarations,
        },
    )
    roster = {kind: [f"{kind}-{i}" for i in range(30)] for kind in kinds}
    facts = {
        name: [
            dict(zip(roles, values, strict=True))
            for values in zip(*(roster[k] for k in roles), strict=True)
        ]
        for name, roles in RELATIONS.items()
    }
    write(
        work / "population.json",
        {
            "format_version": 2,
            "population": {
                "model": "model.json",
                "model_id": "functional-example",
                "source": "fixture",
                "covers": list(RELATIONS),
            },
            "instances": roster,
            "facts": facts,
        },
    )
    python = sys.executable
    subprocess.run(
        [
            python,
            "-m",
            "gnd",
            "export",
            "ilp",
            "model.json",
            "--population",
            "population.json",
            "--target",
            "amie",
            "--out",
            "export",
        ],
        cwd=work,
        check=True,
        capture_output=True,
    )
    rules = work / "rules.tsv"
    clean = (ROOT / "reported-rules.tsv").read_bytes()
    args = [
        python,
        "-m",
        "gnd",
        "import",
        "mined-rules",
        "model.json",
        rules.name,
        "--population",
        "population.json",
        "--reported",
        "receipt.json",
        "--target",
        "amie",
        "--out",
        "proposal.json",
        "--actor",
        "fixture",
        "--requested-at",
        "2026-01-01T00:00:00Z",
        "--format",
        "json",
    ]
    rows = []
    for label, contents in (
        ("invalid-second", clean.replace(b"\t-2\n", b"\t-26\n")),
        ("clean", clean),
    ):
        rules.write_bytes(contents)
        write(
            work / "receipt.json",
            {
                "schema_version": "gnd-mined-run/1",
                "learner": {"name": "amie", "version": "4.0.0"},
                "rules_sha256": digest(rules),
                "population_sha256": digest(work / "population.json"),
                "facts_sha256": digest(work / "export/amie/facts.tsv"),
            },
        )
        result = subprocess.run(args, cwd=work, capture_output=True, text=True)
        out = work / "proposal.json"
        row = {
            "case": label,
            "exit": result.returncode,
            "proposal_exists": out.exists(),
            "stderr": result.stderr.strip(),
        }
        if label == "clean":
            assert result.returncode == 0, result.stderr
            report = json.loads(result.stdout)
            row["rules"] = [
                {"support": r["support"], "reported": r["reported"]} for r in report["rules"]
            ]
            assert [r["reported"]["functional_variable"] for r in row["rules"]] == ["-1", "-2"]
            assert all(r["support"] == {"numerator": 30, "denominator": 30} for r in row["rules"])
            row["operations"] = len(json.loads(out.read_bytes())["operations"])
            assert row["operations"] == 2
        else:
            assert (
                result.returncode == 3
                and not out.exists()
                and "line 2: functional variable" in result.stderr
            )
        rows.append(row)
    return rows


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        print(json.dumps(replay(Path(directory)), indent=2))
