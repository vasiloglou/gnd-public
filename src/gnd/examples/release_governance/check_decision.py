"""Prove or refute one release decision against the exported approved_requested rule.

This checks one worked example. It is not a general program verifier.
"""
import argparse
import hashlib
import json
import os
import sys
import tempfile
import time
from importlib.metadata import version
from pathlib import Path

from gnd.artifacts import canonical_json_bytes
from gnd.export.lean_io import verify_lean_bundle
from gnd.export.lean_types import DEFAULT_LIMITS
from gnd.export.souffle import INPUT_ERRORS, parse
from gnd.export.souffle_runtime import NativeFailure, command

PIN = "leanprover/lean4:v4.34.0"
CONSTRAINT, SUBSET, SUPERSET, REMOVED = "approved_requested", "approved", "requested", "REL-103"
PROOFS = Path(__file__).resolve().parent / "decision-proof"
REVIEWER_OWNED = ("Statement", "Audit")
COMMAND_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
APPROVED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
# Compile order. Statement comes before every author-owned module.
CLAIMS = {
    "agreement": {
        "sources": ["Statement", "Candidate", "Agreement"],
        "theorem": "Decision.candidate_agrees", "statement": "Decision.Agrees",
        "arguments": {"Decision.candidate": "Candidate"},
        "outcome": "proved", "exit": 0,
    },
    "disagreement": {
        "sources": ["Statement", "AlwaysAccept", "Disagreement"],
        "theorem": "Decision.always_accept_disagrees", "statement": "Decision.Disagrees",
        "arguments": {"Decision.witness": "Witness", "Decision.alwaysAccept": "AlwaysAccept"},
        "outcome": "disagreement", "exit": 1,
    },
}
NOT_COVERED = [
    "that the exporter translates the GND rule faithfully",
    "that an application maps its data to these release IDs",
    "that any deployed code computes this decision",
    "that two decisions give the same reasons for a rejection",
]


class Refused(Exception):
    """Input that no run may accept (exit 3)."""


class Inconclusive(Exception):
    """A run that established neither agreement nor disagreement (exit 4)."""

    def __init__(self, reason, detail=""):
        super().__init__(reason)
        self.reason, self.detail = reason, detail[:4000]


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def one(rows, reason="selection-invalid"):
    rows = list(rows)
    if len(rows) != 1:
        raise Refused(reason)
    return rows[0]


def open_bundle(path):
    verified = verify_lean_bundle(path)
    if verified.exit_code:
        raise Refused("bundle-invalid")
    return verified.files


def select(files):
    """Resolve the rule and its two relations by ID, then by address, to generated symbols."""
    documents = {name: json.loads(files[name])
                 for name in ("manifest.json", "source-map.json", "obligations.json")}
    if set(documents["manifest.json"]["input_formats"].values()) != {"json"}:
        raise Refused("selection-invalid")
    if documents["manifest.json"]["toolchain"] != PIN:
        raise Refused("selection-invalid")
    model, population = (json.loads(files[f"inputs/{name}.json"]) for name in ("model", "candidate"))
    source = documents["source-map.json"]
    entry = one(c for c in documents["obligations.json"]["constraints"] if c["id"] == CONSTRAINT)
    if entry["activity"] != "active" or entry["type"] != "subset":
        raise Refused("selection-invalid")
    constraint = one(c for i, c in enumerate(model["constraints"])
                     if entry["address"] == f"/constraints/{i}")
    sides = [one(constraint[key])["fact_type"] for key in ("subset_role_seq", "superset_role_seq")]
    if sorted(sides) != sorted((SUBSET, SUPERSET)) or model.get("reference_populations"):
        raise Refused("selection-invalid")
    relations, carriers = {}, set()
    for index, fact in enumerate(model["fact_types"]):
        symbol = one(r for r in source["relations"] if r["address"] == f"/fact_types/{index}")["symbol"]
        if fact.get("derivation") or len(fact["roles"]) != 1:
            raise Refused("selection-invalid")
        role = fact["roles"][0]
        relations[fact["id"]] = {"symbol": symbol, "role": role["role_name"],
                                 "object_type": role["object_type"]}
        if fact["id"] in sides:
            carriers.add(role["object_type"])
    carrier = one(c for c in source["carriers"] if c["object_type"] in carriers and len(carriers) == 1)
    return {
        "constraint": CONSTRAINT, "address": entry["address"], "predicate": entry["predicate"],
        "direction": f"{sides[0]} subset of {sides[1]}",
        "relations": relations, "carrier": carrier["symbol"],
        "extent": "e" + carrier["symbol"].removeprefix("T"),
        "values": {row["value"]: row["ordinal"] for row in carrier["values"]},
        "constraints": {c["predicate"]: c["id"] for c in documents["obligations.json"]["constraints"]
                        if c["activity"] == "active"},
    }, population


def selection_module(chosen):
    relation = chosen["relations"]
    return f"""import Definitions

-- Generated from the verified bundle. The names stand for resolved model IDs.
namespace Decision
open GND
abbrev Release := {chosen["carrier"]}
def extent (p : Population) : List Release := p.{chosen["extent"]}
def approved (p : Population) : List Release := p.{relation[SUBSET]["symbol"]}
def requested (p : Population) : List Release := p.{relation[SUPERSET]["symbol"]}
def policy (p : Population) : Outcome := {chosen["predicate"]} p
end Decision
"""


def expected_witness(chosen, population):
    """The exported population without the one request for REMOVED."""
    role = chosen["relations"][SUPERSET]["role"]
    rows = population["facts"].get(SUPERSET, [])
    kept = [row for row in rows if row[role] != REMOVED]
    if len(rows) - len(kept) != 1:
        raise Refused("selection-invalid")
    return {**population, "facts": {**population["facts"], SUPERSET: kept}}


def witness_module(chosen, expected):
    relation = chosen["relations"][SUPERSET]
    rows = [chosen["values"][row[relation["role"]]] for row in expected["facts"][SUPERSET]]
    return f"""import Selection

-- Generated: the exported population without one request.
namespace Decision
def witness : GND.Population := {{ GND.concrete with {relation["symbol"]} := {rows} }}
end Decision
"""


def show_module(chosen):
    """Print rows and outcomes of the witness, importing generated modules only."""
    lines = ["import Witness"]
    lines += [f"#eval IO.println (toString (Decision.witness.{r['symbol']}.map (·.val)))"
              for r in chosen["relations"].values()]
    lines += [f"#eval GND.{predicate} Decision.witness" for predicate in chosen["constraints"]]
    return "\n".join(lines) + "\n"


def find_toolchain(selected):
    """Return an installed toolchain folder. Elan proxies are never executed: they can download."""
    candidates = [Path(selected)] if selected else []
    if not selected:
        if os.environ.get("GND_TUTORIAL_LAKE"):
            candidates.append(Path(os.environ["GND_TUTORIAL_LAKE"]).resolve().parent.parent)
        home = Path(os.environ.get("ELAN_HOME") or Path.home() / ".elan")
        candidates.append(home / "toolchains" / PIN.replace("/", "--").replace(":", "---"))
    for root in candidates:
        if (root / "lib/lean").is_dir() and all(
                (root / "bin" / name).is_file() for name in ("lean", "leanchecker")):
            return root.resolve()
    raise Inconclusive("tool-absent")


class Lean:
    """One private folder, one deadline and one output cap for every native step."""

    def __init__(self, folder, toolchain, seconds):
        self.root, self.work, self.toolchain = folder, folder / "work", toolchain
        self.work.mkdir()
        self.deadline = time.monotonic() + seconds
        self.printed = 0
        self.built = {}

    def run(self, tool, *arguments):
        env = {"PATH": str(self.toolchain / "bin"), "HOME": str(self.root),
               "LEAN_SYSROOT": str(self.toolchain), "LEAN_PATH": str(self.work)}
        try:
            code, out, err = command([str(self.toolchain / "bin" / tool), *arguments], self.root,
                                     self.deadline, DEFAULT_LIMITS.native_output_bytes,
                                     prior=self.printed, cwd=self.work, env=env)
        except NativeFailure as error:
            raise Inconclusive(error.reason) from None
        self.printed += len(out) + len(err)
        return code, (out + err).decode("utf-8", "replace")

    def identity(self):
        code, text = self.run("lean", "--version")
        if code or not text.startswith(f"Lean (version {PIN.split(':v')[1]},"):
            raise Inconclusive("tool-version-unsupported", text)
        return {"pin": PIN, "version": text.strip(),
                **{f"{name}_sha256": sha256((self.toolchain / "bin" / name).read_bytes())
                   for name in ("lean", "leanchecker")}}

    def compile(self, name, text):
        (self.work / f"{name}.lean").write_bytes(text)
        code, output = self.run("lean", "-o", f"{name}.olean", f"{name}.lean")
        if code:
            raise Inconclusive("not-compiled", f"{name}.lean\n{output}")
        self.built[name] = sha256((self.work / f"{name}.olean").read_bytes())

    def check_built(self):
        """A source file can run code while it compiles: look for added or replaced modules."""
        expected = {f"{name}{suffix}" for name in self.built for suffix in (".lean", ".olean")}
        extra = {path.name for path in self.work.iterdir()} ^ expected
        if extra:
            raise Inconclusive("modules-changed", ", ".join(sorted(extra)))
        for name, digest in self.built.items():
            if sha256((self.work / f"{name}.olean").read_bytes()) != digest:
                raise Inconclusive("modules-changed", name)


def audit(lean, claim, chosen, compiled):
    """Compare the compiled theorem with the reviewer's statement and fixed allow-lists."""
    code, output = lean.run("lean", "--run", "Audit.lean", claim["sources"][-1], claim["theorem"],
                            claim["statement"], *claim["arguments"])
    if code:
        raise Inconclusive("tool-error", output)
    found = json.loads(output)
    if not (found["found"] and found["theorem"] and found["exact"]
            and found["statement_module"] == "Statement"
            and found["argument_modules"] == list(claim["arguments"].values())):
        raise Inconclusive("statement-mismatch", output)
    if found["unresolved"] or not set(found["axioms"]) <= APPROVED_AXIOMS:
        raise Inconclusive("unapproved-axiom", ", ".join(found["axioms"] + found["unresolved"]))
    own = list(claim["arguments"].values())[-1]
    fields = [chosen["extent"], *(chosen["relations"][name]["symbol"] for name in (SUBSET, SUPERSET))]
    allowed = {"Decision.Release", "Decision.extent", "Decision.approved", "Decision.requested",
               "GND." + chosen["carrier"], "GND.Population",
               *("GND.Population." + field for field in fields)}
    project = [(module, name) for module, name in found["mentioned"] if module in compiled]
    outside = sorted(name for module, name in project if module != own and name not in allowed)
    if outside:
        raise Inconclusive("candidate-dependent", ", ".join(outside))
    if found["raw_fields"]:
        raise Inconclusive("candidate-dependent", ", ".join(found["raw_fields"]))
    replaced = sorted({name for _, name in project} & set(found["replaced"])
                      | {f"csimp in {module}" for module in found["simplified"] if module in compiled})
    if replaced:
        raise Inconclusive("candidate-replaced", ", ".join(replaced))
    code, output = lean.run("leanchecker", *(m for m in found["modules"] if m in compiled))
    if code:
        raise Inconclusive("kernel-replay-failed", output)
    return {"name": claim["theorem"], "statement": found["statement"], "axioms": found["axioms"]}


def read_witness(lean, chosen, population):
    """Decode the compiled witness back into a GND population document."""
    code, output = lean.run("lean", "Show.lean")
    lines = output.splitlines()
    if code or len(lines) != len(chosen["relations"]) + len(chosen["constraints"]):
        raise Inconclusive("tool-error", output)
    releases = {ordinal: value for value, ordinal in chosen["values"].items()}
    facts = {name: [{relation["role"]: releases[n]} for n in json.loads(line)]
             for (name, relation), line in zip(chosen["relations"].items(), lines)}
    outcomes = {identity: line.removeprefix("GND.Outcome.") for identity, line in
                zip(chosen["constraints"].values(), lines[len(chosen["relations"]):])}
    return {**population, "facts": facts}, outcomes


def replay(lean, model, witness):
    """Ask GND's checker for its own verdict on every rule, by declared ID."""
    (lean.root / "model.orm.json").write_bytes(model)
    (lean.root / "witness.pop.json").write_bytes(canonical_json_bytes(witness))
    try:
        code, out, _ = command(
            # -P keeps this folder, which proof files could write to, off the import path.
            [sys.executable, "-P", "-m", "gnd", "check", "model.orm.json", "witness.pop.json",
             "--rule-ids", "--format", "json"],
            lean.root, lean.deadline, DEFAULT_LIMITS.native_output_bytes, cwd=lean.root,
            env=dict(os.environ))
    except NativeFailure as error:
        raise Inconclusive(error.reason) from None
    if code not in (0, 1):
        raise Inconclusive("replay-mismatch", f"gnd check exited {code}")
    report = json.loads(out)
    return {v["address"].removeprefix("constraint:"): v["verdict"] for v in report["verdicts"]}


def compare(lean_outcomes, gnd_verdicts):
    """Both sides must reject. A rule that passes cannot support a disagreement."""
    return lean_outcomes.get(CONSTRAINT) == "violated" and gnd_verdicts.get(CONSTRAINT) == "fail"


def read_sources(claim, proofs):
    """Read every source once. The statement and audit never come from the author's folder."""
    if sha256(Path(__file__).read_bytes()) != COMMAND_SHA256:
        raise Refused("sources-changed")
    try:
        return {name: ((PROOFS if name in REVIEWER_OWNED else proofs) / f"{name}.lean").read_bytes()
                for name in [*claim["sources"], "Audit"]}
    except OSError:
        raise Refused("sources-unreadable") from None


def bind(files, sources, chosen):
    """Everything the result depends on that can be read without a toolchain."""
    return {
        "bundle_manifest_sha256": sha256(files["manifest.json"]),
        "definitions_sha256": sha256(files["Definitions.lean"]),
        "model_sha256": sha256(files["inputs/model.json"]),
        "selection": {k: chosen[k] for k in ("constraint", "address", "predicate", "direction")}
        | {"relations": {name: chosen["relations"][name]["symbol"] for name in (SUBSET, SUPERSET)}},
        "selection_module_sha256": sha256(selection_module(chosen).encode()),
        "sources": {f"{name}.lean": sha256(text) for name, text in sources.items()},
        "command_sha256": COMMAND_SHA256,
        "gnd_version": version("get-nick-done"),
    }


def run(bundle, claim_name, *, proofs, toolchain, seconds, witness_out=None):
    """Return (exit code, evidence document) for one claim."""
    claim = CLAIMS[claim_name]
    files = open_bundle(bundle)
    chosen, population = select(files)
    sources = read_sources(claim, proofs)
    document = {"version": 1, "kind": "release-decision-evidence", "claim": claim_name,
                "outcome": "inconclusive", "reason": None,
                "binding": bind(files, sources, chosen),
                "theorem": None, "observations": {}, "not_covered": NOT_COVERED}
    control = claim_name == "disagreement"
    expected = expected_witness(chosen, population) if control else None
    try:
        with tempfile.TemporaryDirectory(prefix="gnd-decision-") as folder:
            lean = Lean(Path(folder).resolve(), find_toolchain(toolchain), seconds)
            document["binding"]["toolchain"] = lean.identity()
            generated = {"Definitions": files["Definitions.lean"],
                         "Selection": selection_module(chosen).encode()}
            if control:
                generated["Witness"] = witness_module(chosen, expected).encode()
            compiled = {**generated, **{name: sources[name] for name in claim["sources"]}}
            for name, text in compiled.items():
                lean.compile(name, text)
            lean.check_built()
            (lean.work / "Audit.lean").write_bytes(sources["Audit"])
            document["theorem"] = audit(lean, claim, chosen, compiled)
            if control:
                (lean.work / "Show.lean").write_text(show_module(chosen), encoding="utf-8")
                witness, outcomes = read_witness(lean, chosen, population)
                if witness != expected:
                    raise Inconclusive("replay-mismatch", "the decoded witness is not the expected one")
                verdicts = replay(lean, files["inputs/model.json"], witness)
                document["observations"] = {"removed_request": REMOVED, "lean": outcomes, "gnd": verdicts}
                if not compare(outcomes, verdicts):
                    raise Inconclusive("replay-mismatch", "Lean and GND differ on the selected rule")
                if witness_out:
                    write_new(witness_out, json.dumps(witness, indent=2).encode() + b"\n")
        if open_bundle(bundle) != files:
            raise Refused("bundle-invalid")
        if read_sources(claim, proofs) != sources:
            raise Refused("sources-changed")
    except Inconclusive as error:
        return 4, {**document, "reason": error.reason, "detail": error.detail}
    return claim["exit"], {**document, "outcome": claim["outcome"]}


def load_evidence(path):
    """Read saved evidence as untrusted data."""
    try:
        with Path(path).open("rb") as handle:
            saved = parse(handle.read(DEFAULT_LIMITS.document_bytes + 1), "json", DEFAULT_LIMITS)
    except OSError:
        raise Refused("evidence-malformed") from None
    except INPUT_ERRORS:
        raise Refused("evidence-malformed") from None
    if (type(saved) is not dict or type(saved.get("version")) is not int or saved["version"] != 1
            or saved.get("kind") != "release-decision-evidence"
            or type(saved.get("claim")) is not str or saved["claim"] not in CLAIMS
            or saved.get("outcome") != CLAIMS[saved["claim"]]["outcome"]
            or type(saved.get("binding")) is not dict):
        raise Refused("evidence-malformed")
    return saved


def confirm(bundle, evidence, *, proofs, toolchain, seconds):
    """Refuse stale evidence without running Lean, then run the claim again."""
    saved = load_evidence(evidence)
    files = open_bundle(bundle)
    chosen, _ = select(files)
    current = bind(files, read_sources(CLAIMS[saved["claim"]], proofs), chosen)
    if canonical_json_bytes({**saved["binding"], "toolchain": None}) != canonical_json_bytes(
            {**current, "toolchain": None}):
        raise Refused("evidence-stale")
    code, document = run(bundle, saved["claim"], proofs=proofs, toolchain=toolchain, seconds=seconds)
    # Compare encodings: Python treats true and 1 as equal.
    if code != 4 and canonical_json_bytes(document) != canonical_json_bytes(saved):
        raise Refused("evidence-stale")
    return code, document


def check_output(path, bundle):
    """Refuse an unusable output before any work, and never write into the bundle."""
    if os.path.lexists(path):
        raise Refused("output-exists")
    parent = path.resolve().parent
    if not parent.is_dir() or parent.is_relative_to(bundle.resolve()):
        raise Refused("output-invalid")


def write_new(path, data):
    try:
        with Path(path).open("xb") as handle:
            handle.write(data)
    except FileExistsError:
        raise Refused("output-exists") from None
    except OSError:
        raise Refused("output-invalid") from None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    for action in ("prove", "refute", "confirm"):
        sub = actions.add_parser(action)
        sub.add_argument("bundle", type=Path)
        if action == "confirm":
            sub.add_argument("evidence", type=Path)
        else:
            sub.add_argument("--out", type=Path, required=True, help="new evidence file")
        if action == "refute":
            sub.add_argument("--witness-out", type=Path, help="new population file for gnd check")
        sub.add_argument("--proofs", type=Path, default=PROOFS,
                         help="folder with the author's decision and proof files")
        sub.add_argument("--toolchain", type=Path, help="installed Lean 4.34.0 folder")
        sub.add_argument("--seconds", type=float, default=120)
    args = parser.parse_args(argv)
    options = {"proofs": args.proofs, "toolchain": args.toolchain, "seconds": args.seconds}
    try:
        if args.action == "confirm":
            code, document = confirm(args.bundle, args.evidence, **options)
        else:
            check_output(args.out, args.bundle)
            if args.action == "refute" and args.witness_out:
                check_output(args.witness_out, args.bundle)
                options["witness_out"] = args.witness_out
            code, document = run(args.bundle, "agreement" if args.action == "prove" else "disagreement",
                                 **options)
            write_new(args.out, json.dumps(document, indent=2, ensure_ascii=False).encode() + b"\n")
    except Refused as error:
        code, document = 3, {"outcome": "refused", "reason": str(error)}
    except Exception as error:  # noqa: BLE001 -- Python would exit 1, which means disagreement here
        code, document = 70, {"outcome": "internal-error", "reason": type(error).__name__}
    summary = {k: document.get(k) for k in ("outcome", "reason", "detail", "theorem", "observations")}
    print(json.dumps({k: v for k, v in summary.items() if v}, indent=2, ensure_ascii=False))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
