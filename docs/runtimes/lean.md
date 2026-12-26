# Lean: prove a finite policy and find a counterexample

Use this when checking one successful snapshot is insufficient: you want to know
whether one policy follows from the others. Continue from [the shared setup](scenario.md).
You will inspect generated propositions, complete three proofs, refute an
incorrect implication, and prove that a separately written decision matches one rule. The application is a small approval-policy library.

## Select a finite policy view

Our proof view states **approved ⊆ reviewed**, **reviewed ⊆ requested**, and
**approved ⊆ requested**. The third rule should follow from the first two.
A pending release may be reviewed without being approved. This view deliberately
omits the audit model's mandatory approval rule and reviewer identity policies.

The diagram shows the pending counterexample used later in the guide.

![Approval sets and the implication we can prove](../assets/release-policy.svg)

The selected GND exporter accepts finite value carriers and positive acyclic
rules. It cannot export the recursive dependency graph from the previous guide.
That is a supported-profile boundary, not evidence that the graph is false.

<!-- gnd-run expect=2 -->
```sh
gnd export lean release-governance/dependencies/model.orm.json release-governance/dependencies/repaired.base.pop.json --toolchain leanprover/lean4:v4.34.0 --raw --out unsupported-recursive-lean --json
```

<!-- gnd-run expect=0 -->
```sh
gnd export lean release-governance/approval-proof/model.orm.json release-governance/approval-proof/repaired.pop.json --toolchain leanprover/lean4:v4.34.0 --raw --out lean-approval --json
gnd export lean-verify lean-approval --json
```

<!-- gnd-run expect=0 -->
```python
import json
from pathlib import Path
assert not Path("unsupported-recursive-lean").exists()
source = json.loads(Path("lean-approval/source-map.json").read_text())
obligations = json.loads(Path("lean-approval/obligations.json").read_text())
assert source["carriers"][0]["values"][2] == {"ordinal": 2, "value": "REL-103"}
assert source["relations"] == [{"address": "/fact_types/0", "symbol": "r0"}, {"address": "/fact_types/1", "symbol": "r1"}, {"address": "/fact_types/2", "symbol": "r2"}]
assert obligations["constraints"][2]["id"] == "approved_requested"
assert obligations["constraints"][2]["proposition"] == "redundant2"
assert all(c["status"] == "unproved" for c in obligations["constraints"])
print("Source map: r0 requested, r1 reviewed, r2 approved; ordinal 2 is REL-103.")
```

`Definitions.lean` defines `Population`, finite carrier `Fin 5`, relation lists,
constraint outcomes, and propositions. `ProofObligations.lean` contains explicit
`by sorry` templates. The export has not proved those propositions.

| Proposition | What it asks |
|---|---|
| `concreteWitness` | Is this supplied population well typed, nonempty, and hard-policy compliant? |
| `satisfiability` | Does some population over these finite carriers satisfy those conditions? |
| `redundant2` | For every well-typed population, do the other hard constraints imply approved ⊆ requested? |

The lists can vary; the proof of redundancy quantifies over their interpretations,
not just our one concrete snapshot. Carriers remain fixed to these five IDs.
Concrete validity alone would not answer the universal redundancy question.

## Compile definitions and recognize unproved templates

These commands require the provisioned **Lean 4.34.0** toolchain. If you use elan
and its default is another version, set `GND_TUTORIAL_LAKE` to the `bin/lake` file
inside the 4.34.0 toolchain folder first. A bare `lake` follows elan's default and
can start downloading a different Lean:

<!-- gnd-run expect=0 lane=lean -->
```sh
gnd export lean-compile lean-approval --executable "${GND_TUTORIAL_LAKE:-lake}" --elaborate-stubs --json > lean-compile.json
```

<!-- gnd-run expect=0 lane=lean -->
```python
import json
from pathlib import Path
result = json.loads(Path("lean-compile.json").read_text())
assert result["exit_code"] == 0 and result["status"] == "compiled"
assert result["proof_status"] == "unproved"
assert result["definitions"]["status"] == result["stubs"]["status"] == "completed"
print("Definitions and templates elaborate; proof status remains unproved.")
```

Lean accepts `sorry` as a placeholder. A zero compiler exit from a template is
therefore insufficient. We now create **separate developer-owned proof sources**
that import only verified definitions, leaving the bundle unchanged.

<!-- gnd-run expect=0 -->
```python
from pathlib import Path
import shutil
proofs = Path("approval-proofs")
proofs.mkdir()
for name in ("Definitions.lean", "lean-toolchain"):
    shutil.copy2(Path("lean-approval") / name, proofs / name)
for name in ("Proofs.lean", "FalseClaim.lean"):
    shutil.copy2(Path("release-governance") / name, proofs / name)
print("Copied verified definitions and developer-owned proofs; templates are not imported.")
```

## Complete proofs using ordinary tactics

```lean
--8<-- "src/gnd/examples/release_governance/Proofs.lean"
```

`candidate_valid` uses `decide` to reduce the concrete finite calculation in the
kernel. `policy_satisfiable` supplies that concrete population as an existential
witness. `approval_requested_redundant` uses subset transitivity: an approved
release is reviewed, and every reviewed release is requested.

The helper `holds_subset` connects GND's generated Outcome predicate to list
membership. It is not a replacement generated model. The theorem uses the actual
`redundant2` proposition, so a change to the definitions can break the proof.

<!-- gnd-run expect=0 lane=lean -->
```sh
(cd approval-proofs && export LEAN_PATH="$PWD" && "${GND_TUTORIAL_LAKE:-lake}" env lean -o Definitions.olean Definitions.lean && "${GND_TUTORIAL_LAKE:-lake}" env lean Proofs.lean > proof-audit.txt)
```

## Refute the tempting converse

REL-103 is requested and reviewed but pending. Its approval is removed in the
proof's `pending` interpretation. This interpretation satisfies all three subset
policies; it disproves “every reviewed release is approved.”

The following deliberately false proof must fail:

```lean
--8<-- "src/gnd/examples/release_governance/FalseClaim.lean"
```

<!-- gnd-run expect=1 lane=lean -->
```sh
(cd approval-proofs && export LEAN_PATH="$PWD" && "${GND_TUTORIAL_LAKE:-lake}" env lean FalseClaim.lean > false-claim.txt 2>&1)
```

<!-- gnd-run expect=0 lane=lean -->
```python
from pathlib import Path
text = Path("approval-proofs/false-claim.txt").read_text()
assert "decide" in text and "false" in text.lower()
audit = Path("approval-proofs/proof-audit.txt").read_text()
for theorem in ("candidate_valid", "policy_satisfiable", "approval_requested_redundant", "reviewed_does_not_imply_approved"):
    assert "ReleaseProof." + theorem in audit
assert all(forbidden not in audit for forbidden in ("sorryAx", "Lean.ofReduceBool", "Lean.ofReduceNat"))
print(text.strip())
print(audit.strip())
```

`reviewed_does_not_imply_approved` completes the repair by proving the negation
using that counterexample. The `#print axioms` output audits theorem dependencies,
including dependencies inherited through helpers. Completed sources use no added
axioms, `sorry`, or `native_decide`. Ordinary foundational axioms, if reported,
remain visible; this is not a claim to eliminate Lean's trusted foundation.

<!-- gnd-run expect=0 lane=lean -->
```sh
gnd export lean-verify lean-approval --json
```

The original bundle still verifies and its obligation metadata remains unproved.
The completed tutorial theorems are separate evidence, not a new GND proof replay
command or assurance upgrade. A real release policy may require richer domains
than this finite exporter profile supports.

## Prove that a decision matches the exported rule

So far you have proved facts about the policy itself. A different question comes
up when someone writes code that decides: **does this decision give the policy's
answer for every input, including inputs nobody tested?** This section answers it
for one small decision and one rule, `approved_requested`.

!!! note "Not in a release yet"

    The files of this section need GND from the `main` branch. Version 0.7.8 and
    earlier do not have them. Install it with
    `python -m pip install "get-nick-done @ git+https://github.com/vasiloglou/gnd-public@main"`.

The two sides must be computed differently, or the proof says nothing. The
exported rule walks the approvals and looks each one up among the requests. The
decision walks every declared release instead:

```lean
--8<-- "src/gnd/examples/release_governance/decision-proof/Candidate.lean"
```

`Selection` is a small module generated from the verified bundle. It starts from
the constraint ID and the fact type IDs, follows their addresses, and gives the
generated symbols readable names. You never type `c2` or `r0` in a claim.

The reviewer writes the claims in a separate module that imports no decision and
no proof:

```lean
--8<-- "src/gnd/examples/release_governance/decision-proof/Statement.lean"
```

`Agrees` covers every well-typed population over the five declared releases:
empty lists, repeated entries and any order. It does not assume that the policy
holds. Assuming the other two rules would be a mistake, because together they
already imply this one, and a decision that always says yes could then be
"proved" correct.

```lean
--8<-- "src/gnd/examples/release_governance/decision-proof/Agreement.lean"
```

The step that connects the two walks is `approved_in_extent`. A well-typed
population approves declared releases only, so walking every release misses no
approval.

### Run the proof and its audit

<!-- gnd-run expect=0 lane=lean -->
```sh
python release-governance/check_decision.py prove lean-approval --out agreement.json
```

<!-- gnd-run expect=0 lane=lean -->
```python
import json
from pathlib import Path
evidence = json.loads(Path("agreement.json").read_text())
assert evidence["outcome"] == "proved"
assert evidence["theorem"]["name"] == "Decision.candidate_agrees"
assert evidence["theorem"]["axioms"] == ["Classical.choice", "Quot.sound", "propext"]
assert evidence["binding"]["selection"]["predicate"] == "c2"
print(evidence["theorem"]["statement"])
print("Axioms:", ", ".join(evidence["theorem"]["axioms"]))
```

A clean compile is not enough to report `proved`. The command also checks that:

- the bundle still reproduces exactly from its model and population;
- the statement and the audit come from the command's own folder, even when you
  supply another proof with `--proofs`;
- the theorem's type is the reviewer's statement, not one with an extra premise;
- the decision and its helpers mention only the population type, the release list and
  the two relations. They cannot call the rule, and they cannot take a population
  apart or rebuild one, which would reveal the reviewed relation;
- everything the theorem depends on uses Lean's three standard axioms at most,
  which rules out `sorry` at any depth;
- Lean's own `leanchecker` accepts every module of the proof again, and no other
  module appeared while they compiled.

### Refute a decision that always says yes

A check that cannot fail is not worth much. The negative control approves
everything:

```lean
--8<-- "src/gnd/examples/release_governance/decision-proof/AlwaysAccept.lean"
```

To expose it, the command takes the repaired population and removes one fact: the
request for REL-103. All five approvals and reviews stay. Lean proves that the
control accepts this population while the policy rejects it:

```lean
--8<-- "src/gnd/examples/release_governance/decision-proof/Disagreement.lean"
```

The command then reads that same population back out of Lean, turns ordinal 2 into
REL-103 with the source map, and asks `gnd check` for its own verdict. Exit 1
means a disagreement was found and reproduced:

<!-- gnd-run expect=1 lane=lean -->
```sh
python release-governance/check_decision.py refute lean-approval --out disagreement.json --witness-out witness.pop.json
```

<!-- gnd-run expect=1 lane=lean -->
```sh
gnd check release-governance/approval-proof/model.orm.json witness.pop.json --rule-ids
```

<!-- gnd-run expect=0 lane=lean -->
```python
import json
from pathlib import Path
seen = json.loads(Path("disagreement.json").read_text())["observations"]
assert seen["lean"]["approved_requested"] == "violated"
assert seen["gnd"]["approved_requested"] == "fail"
assert seen["gnd"]["reviewed_requested"] == "fail"
assert seen["gnd"]["approved_reviewed"] == "pass"
before = json.loads(Path("release-governance/approval-proof/repaired.pop.json").read_text())["facts"]
after = json.loads(Path("witness.pop.json").read_text())["facts"]
assert [r for r in before["requested"] if r not in after["requested"]] == [{"release": "REL-103"}]
print("Lean and GND agree: approved_requested fails because REL-103 was never requested.")
```

`reviewed_requested` fails too, because REL-103 is also reviewed. That is why the
comparison uses the constraint ID and not the overall exit code.

### Change the rule and watch the evidence expire

Reverse the selected rule, so that every requested release must be approved, and
export again:

<!-- gnd-run expect=0 lane=lean -->
```python
import json
from pathlib import Path
model = json.loads(Path("release-governance/approval-proof/model.orm.json").read_text())
rule = next(c for c in model["constraints"] if c["id"] == "approved_requested")
rule["subset_role_seq"], rule["superset_role_seq"] = rule["superset_role_seq"], rule["subset_role_seq"]
Path("reversed.orm.json").write_text(json.dumps(model, indent=2))
```

<!-- gnd-run expect=0 lane=lean -->
```sh
gnd export lean reversed.orm.json release-governance/approval-proof/repaired.pop.json --toolchain leanprover/lean4:v4.34.0 --raw --out lean-reversed --json
cmp lean-approval/source-map.json lean-reversed/source-map.json
```

The rule is still called `c2`, and the source map has not changed by a byte. A
check based on names would accept the old proof. The evidence is bound to the
whole bundle, so confirming it against the new one exits 3 before Lean starts:

<!-- gnd-run expect=3 lane=lean -->
```sh
python release-governance/check_decision.py confirm lean-reversed agreement.json
```

On this input the reversed rule passes, although the policy as a whole still fails:

<!-- gnd-run expect=0 lane=lean -->
```python
import json
import subprocess
result = subprocess.run(["gnd", "check", "reversed.orm.json", "witness.pop.json", "--rule-ids",
                         "--format", "json"], capture_output=True, text=True)
verdicts = {v["address"]: v["verdict"] for v in json.loads(result.stdout)["verdicts"]}
assert result.returncode == 1
assert verdicts["constraint:approved_requested"] == "pass"
assert verdicts["constraint:reviewed_requested"] == "fail"
print("The reversed rule passes on the same input; reviewed_requested still fails.")
```

Against the original bundle the evidence is confirmed by running the proof again.
The saved file is a record of what was checked. It is never trusted on its own:

<!-- gnd-run expect=0 lane=lean -->
```sh
python release-governance/check_decision.py confirm lean-approval agreement.json
```

### Read the outcome

| Exit | Outcome | Meaning |
|---|---|---|
| 0 | `proved` | The audited theorem holds for every well-typed population over these releases |
| 1 | `disagreement` | Lean proved a counterexample and `gnd check` reproduced it |
| 4 | `inconclusive` | Nothing was established, with a reason such as `not-compiled`, `unapproved-axiom` or `tool-timeout` |
| 3 | `refused` | The bundle, selection, output path or evidence cannot be used, for example `evidence-stale` |

Read the `outcome` field, not only the exit code. An inconclusive run is not a bug
report. A proof attempt can fail because the claim is false, because the proof is
incomplete, or because Lean ran out of time. Only a reproduced counterexample
shows a disagreement.

The command calls the installed Lean 4.34.0 directly. If it is missing, the run is
inconclusive and nothing is downloaded.

### What this proof does not cover

The theorem relates one Lean function to one exported Lean predicate. It says
nothing about:

- **The exporter.** You trust GND to translate the rule into Lean faithfully. The
  replay tests that on one population; it does not prove it.
- **The input mapping.** Nothing shows that an application's records become these
  release IDs correctly, or what happens to an ID outside the five.
- **Deployed code.** The decision proved here is the Lean definition. A similar
  function in Python or another language is a different program, and so is a
  compiled build of this one.
- **Reasons.** Two decisions can both reject a population and explain it
  differently. Only the yes or no is compared.

The audit has limits too. It does not require a decision to be executable: Lean can
define one with classical logic that nothing could run. It does not notice
`attribute [local csimp]`, which changes compiled code inside one file and leaves no
record. Proof files can run code while they compile, so only check files you would be
willing to run.

The result also rests on Lean's kernel and standard axioms. The GND obligations in
`lean-approval` stay marked unproved, because this evidence belongs to the
example, not to the bundle.

## Exercise and explicit handoff

Exercise: remove the reviewed ⊆ requested assumption from the redundancy theorem.
Construct an approved and reviewed release absent from requested, then observe why
the implication no longer holds. Keep the generated definitions unchanged and
write the experiment in a new developer-owned proof file.

> Use `gnd-export` for the supplied finite policy view and verify its bundle.
> I explicitly select Lean compilation. Then hand off proof authoring: import
> verified definitions into a separate workspace, complete the selected theorems,
> test the false claim, and audit dependencies. Do not mark generated templates
> proved or claim unrestricted ORM entailment.

Read the official [proof validation guide](https://lean-lang.org/doc/reference/latest/ValidatingProofs/)
and [Theorem Proving in Lean](https://lean-lang.org/theorem_proving_in_lean4/).
Continue to [interpret the combined release evidence](decision.md).
