import json, sys, subprocess, tempfile, shutil, os
from pathlib import Path


def run(args, expected=None):
    p = subprocess.run([sys.executable, "-m", *map(str, args)], capture_output=True, text=True)
    print(
        " ".join(map(str, args)).replace(str(d) + "/", ""),
        "=>",
        p.returncode,
        (p.stderr.strip() or "JSON response"),
    )
    if p.returncode:
        assert expected is not None and p.returncode == 3 and expected in p.stderr, p.stderr
        return None
    assert expected is None, "expected a refusal"
    return json.loads(p.stdout)


def put(name, val):
    p = d / name
    p.write_text(json.dumps(val))
    return p


inputs = Path(__file__).resolve().parent
scratch = tempfile.TemporaryDirectory(dir=Path(tempfile.gettempdir()).resolve())
d = Path(scratch.name)
for source in ("a", "b"):
    shutil.copytree(inputs / source, d / source)
shutil.copyfile(inputs / "doc.txt", d / "doc.txt")
os.chdir(d)
for case in ("derived", "uniqueness"):
    roots = [f"{x}/{case}.json" for x in "ab"]
    opts = ["--document", "doc.txt"]
    find = ["gnd", "consolidate", "candidates", *roots]
    inv = run([*find, *opts, "--inventory"])
    args = ["gnd.evolve.consolidation", *roots, "--review-dir", d / case, *opts]
    choice = []
    if case == "derived":
        run(args)
        run(
            [*args, "--destination", d / "without-decisions", "--preview"],
            "publication needs reviewed source role correspondences or type equivalences",
        )
        assert not (d / "without-decisions").exists()

    members = [
        o["alias"]
        for o in inv["origin_table"]["declarations"]
        if o["local_id"] == ("person_name" if case == "derived" else "person")
    ]
    nom = put(
        "nom.json",
        dict(
            version=2,
            subject=inv["subject"],
            groups=[
                dict(
                    members=members,
                    relation="equivalent",
                    rationale="Both source entities represent the person cited in the same sentence.",
                    evidence=[dict(member=m, declaration=m, bearing="supports") for m in members],
                )
            ],
        ),
    )
    args += ["--nominations", nom]
    groups = run([*find, *opts, "--nominations", nom])["groups"]
    group = next(g for g in groups if g["signal"] == "nominated")
    offer = run([*args, "--group-id", group["group_id"]])
    dec = {k: offer[k] for k in ("ledger", "subject", "head")}
    dec.update({k: offer["group"][k] for k in ("group_id", "evidence_sha256")})
    assert run(
        [
            *args,
            "--decision",
            put(
                "decision.json",
                dict(
                    dec,
                    actor="baseline",
                    action="accept-correspondence",
                    rationale="Reproduce reviewed type equivalence.",
                ),
            ),
        ]
    )
    choice = [
        "--publication-choices",
        put(
            "choices.json",
            dict(
                version=2,
                subject=inv["subject"],
                identity_pairs=[],
                same_results=[],
                lift_constraints=[],
                retain_source_roles=[],
                equivalent_types=[members],
            ),
        ),
    ]
    run(
        [*args, *choice, "--destination", d / ("out-" + case), "--preview"],
        "unrepresented carried fact derivation or objectification"
        if case == "derived"
        else "equivalence would change the player of a constrained source fact",
    )
    assert not (d / ("out-" + case)).exists()
