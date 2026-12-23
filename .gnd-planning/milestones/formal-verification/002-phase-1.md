---
milestone: formal-verification
station: phase-1
scope: phase-1
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-23
gates:
  - command: "uv run pytest -q tests/test_decision_proof.py --tb=short"
    exit: 0
  - command: "uv run pytest -q -m proof tests/test_decision_proof.py -k planted and (statement or extra or control) --tb=short"
    exit: 0
  - command: "uv run pytest -q -m proof tests/test_decision_proof.py -k planted and not (statement or extra or control) --tb=short"
    exit: 0
  - command: "uv run pytest -q -m proof tests/test_decision_proof.py -k not planted --tb=short"
    exit: 0
  - command: "uv run python tools/run_tutorials.py --group runtime-lean --lane lean"
    exit: 0
  - command: "uv run python src/gnd/examples/release_governance/check_decision.py prove <scratch>/base/b --out <scratch>/evidence-close/agreement.json"
    exit: 0
  - command: "uv run python src/gnd/examples/release_governance/check_decision.py refute <scratch>/base/b --out <scratch>/evidence-close/disagreement.json --witness-out <scratch>/evidence-close/witness.pop.json"
    exit: 1
  - command: "uv run python src/gnd/examples/release_governance/check_decision.py confirm <scratch>/base/b <scratch>/evidence-close/agreement.json"
    exit: 0
  - command: "uv run python src/gnd/examples/release_governance/check_decision.py confirm <scratch>/rb <scratch>/evidence-close/agreement.json"
    exit: 3
  - command: "uv run python src/gnd/examples/release_governance/check_decision.py confirm <scratch>/ren <scratch>/evidence-close/agreement.json"
    exit: 3
  - command: "uv run pytest -q tests/test_external_runtime_tutorials.py tests/test_release_docs.py --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_documentation_tutorials.py -k bookrec or expense or walkthrough or release --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_documentation_tutorials.py -k not (bookrec or expense or walkthrough or release) --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_conformance_payload.py tests/test_development_scaffold.py --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
  - command: "uv run python scripts/test_affected.py --base c9d6507e"
    exit: 0
  - command: "<repo>/.venv/bin/python scripts/components_index.py changed --base c9d6507e --strict"
    exit: 0
  - command: "<repo>/.venv/bin/python scripts/components_index.py --check --strict"
    exit: 0
  - command: "uv run ruff check"
    exit: 1
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request
  reason: No historical bytes or census inputs change
evidence:
  - path: src/gnd/examples/release_governance/check_decision.py
    sha256: d0b8b52de65883ac8ca918eb68f025e517e6595fd4632f937f1222413b9b9255
  - path: src/gnd/examples/release_governance/decision-proof/Statement.lean
    sha256: 1a1cc82de8a7cdc48acd4c17c96ed98b67b459e0cc9e3bb7c1c2f8ed946adb43
  - path: src/gnd/examples/release_governance/decision-proof/Candidate.lean
    sha256: 4cc07cf89d1bf7f0953acac479e8928a90de3e65f3a123298f98bc8cf941ce7f
  - path: src/gnd/examples/release_governance/decision-proof/Agreement.lean
    sha256: 5c73b91bb7c40697acc3020ccaa777f217415e32df2ed6cab605a098bc9a90bb
  - path: src/gnd/examples/release_governance/decision-proof/AlwaysAccept.lean
    sha256: fd19d1bbf705890fc81a6d63f2e599e9a130f66b557f898e39d1bd91acb9935a
  - path: src/gnd/examples/release_governance/decision-proof/Disagreement.lean
    sha256: ca3df47aead395fd01d65bcb619e6de8ad58410cda735572102faeb6f1aec41d
  - path: src/gnd/examples/release_governance/decision-proof/Audit.lean
    sha256: 87bf5c6dca87268a2f64461934d7f7efb13e7a4dd62a2015676bb10566be1ee4
  - path: src/gnd/examples/release_governance/decision-proof/README.md
    sha256: a0b0d9f4ad933f47b1baea514c9837af4988dac9faa15d5d5258a5a9f8b8f1a0
  - path: tests/test_decision_proof.py
    sha256: 9ca506a87475b6e259e62dc14386114bfe90ddb8d7bbf65c3d74063454dab792
  - path: docs/runtimes/lean.md
    sha256: 5667eeac2abf1bb8275180fd28cd555954d4a0f4dad15b41b9afd00da1dde214
  - path: .gnd-planning/milestones/formal-verification/notes/formal-verification-plan.md
    sha256: 7bff64e2bc3c4c7a06296658ba501c4c1a6ce9babd9fc0d1eb6b82543ec0bf49
  - path: .gnd-planning/milestones/formal-verification/notes/phase-1-spec.md
    sha256: a63c8212524ceda7e142dde531bcc7c5724b19cf3b6555080c7fe30c60138096
  - path: .gnd-planning/milestones/formal-verification/notes/phase-1-gate.md
    sha256: aae7c25413f1ec2a539fc06026283558370c5138c07550519fde9c86e4b71ba2
  - path: .gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r1/review.md
    sha256: 18b0cf1d607d4aa6f602d4ab757c6a1f7bd61e09409f278eec65888844393c08
  - path: .gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r1/FINDINGS.md
    sha256: 6122b1091f0f8fc0f7c9ddc7931ad5013a220afb47f9da3b25e14c15d7f1b3e2
  - path: .gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r2/FINDINGS.md
    sha256: 01567f398f9239b3dfdb5f27f1e085ede85d02741e28244e64534d52348e636a
  - path: .gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r2/run.json
    sha256: 006bcad7972292c0cc80c33fdec12f29802ce0763e5938ca3c858b2f40914226
  - path: .gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r3/review.md
    sha256: 71a64de23559e114721b412cd5ad80e5dab5d9305a13a1acfc2ab7ecfee2481d
  - path: .gnd-planning/milestones/formal-verification/notes/reviews/phase-1-r3/FINDINGS.md
    sha256: f42e55ca3be036413e8aab208bcf9d0ca6aff95ea4e369144bede824c165cb1d
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/revision.txt
    sha256: 598472e291e2f0fb3836f0952c53a0d4f90411c980004ee0b5cf9a706b926488
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/agreement.json
    sha256: 44a9932364551612fa0c36e542aabf142dc914bb81228abb929074189dfec347
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/disagreement.json
    sha256: 982a510634c4ce10c8cc38130e1cd09c00b30db58d73ad69c3409d1c3d66546b
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/witness.pop.json
    sha256: 470222e4aa6aaa1af098ffa8971108b74b295510a15c7c7541782949d657d395
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/direct-offline.txt
    sha256: 3e6bac575895dd631b74d45a33016a6d3d5963c6df2082877f1ff4c2a544e0ca
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/native-1.txt
    sha256: 5751d1a21a5ecd0c33b7e6f86ac62aeb25f0effd2ba561be00ca1f24f95963ae
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/native-2.txt
    sha256: 9e9af9d95632fd63664721f277a857536d6d4342d3dbd9f9ca8389fe9b64fbea
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/native-3.txt
    sha256: fc4f4b5a557501b23f599315a913e55a43ad630a58bf58f2b022f3bb2dcfcc06
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/tutorial-lean.txt
    sha256: 206a06eb6f47464fd3cde9520a55171c158d7b144455ea35aac2c097823f4865
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/prove.txt
    sha256: abb3b47fe91be7004e8a7949d9801f3112f200ddc24ff5f837ff186b23543400
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/refute.txt
    sha256: 4785eefa5294a27342c171dcc4d009d4b3e17f0d9d1e7bab006fcd2a041491b9
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/confirm-original.txt
    sha256: 708cb88ccc799c0a764c72f973fe6c3b98b34991bc28a5178bb6b3477940b43a
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/confirm-reversed.txt
    sha256: 6be9f86e80b96371beb9fb4455f85466c25a1370c7d0d24099a11e2c34a2e9d0
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/confirm-renamed.txt
    sha256: f5bfdd65601b490273e29ded53f5b8c51ff2c8298a91d017b4d8427bb68737b4
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/consumers-1.txt
    sha256: 33ef571777ce21c16b54a0b5d95da50b3206387e0c8f0997c4e1dd4dbed41b1e
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/consumers-2.txt
    sha256: 977828b069ba1af3ff0cb95426d7cb6f7bba45bd55531e92df43417f6c115613
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/consumers-3.txt
    sha256: d69e3fe636969d5d4bb41fffd7fd801f52497980fab1d12c5639dc06f638ecff
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/guards-1.txt
    sha256: 55d4fd77bfbca88693f22bb23d380dc5bca770e5ac4040319419d7be2c8a34a5
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/guards-2.txt
    sha256: 26aff21e3d13d1dfb2ce9918297f6dfd1bd7ab89b8a08a9b8e0ffcd8e05960c6
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/guards-3.txt
    sha256: ac2396f79151a87a01848368bdddf6cb95dd48926ef2a96032b1905e478e4550
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/guards-4.txt
    sha256: d26fa34f2c06e3b2aad2af65bca7e8abbe2f03cd2ecf238caf49a3b9b31f26f7
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/affected.txt
    sha256: c2a40bded947b5415f0f14885513ce9c21c802af3a253b4465ea32d6c8690c87
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/components.txt
    sha256: 32ef1934af1a01d060c4cc7aae9dee56cfa28b3652cf5e4c593289ed07a84894
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/components-full.txt
    sha256: 65c805fd0d2c8ba042eaf589f1bf59914bc1a5df5c4fbab5b1b1134a52a21ed1
  - path: .gnd-planning/milestones/formal-verification/evidence/phase-1/ruff.txt
    sha256: 9f0d5c600b434ca98bf0ffab541a36f0011d682a4fff29d5d84f54b0375f82ce
---

# Claim

`check_decision.py prove` exited 0 on the committed example under Lean 4.34.0 with this theorem:

```lean
theorem Decision.candidate_agrees :
    ∀ p : Population, wellTyped p = true → candidate p = holds (policy p)
```

`policy` is the exported predicate for `approved_requested`, `c2` in this bundle. The axioms are `propext`, `Classical.choice` and `Quot.sound`. `refute` exited 1: the always-accept control disagrees on the population without the REL-103 request, and `gnd check` fails the same rule on that population. Evidence offered with the reversed rule or with renamed releases exited 3.

All gates ran on one unchanged revision, named in `evidence/phase-1/revision.txt`. This record cites the [spec](notes/phase-1-spec.md) and its [delegated ruling](notes/phase-1-gate.md).

## Planted faults that ran and were refused

| Plan fault | Cases | Reason returned |
|---|---|---|
| 1 | `sorry` in a proof helper, `sorry` in the control, a project axiom | `unapproved-axiom` |
| 2 | extra `hard` premise, a different witness | `statement-mismatch` |
| 3 | candidate calls the policy, candidate reads the reviewed relation by position | `candidate-dependent` |
| 4 | unchecked declaration in an imported helper, and in an extra module | `kernel-replay-failed`, `modules-changed` |
| 5 | reversed rule, renamed releases, edited candidate | `evidence-stale` |
| 6 | forced replay mismatch, forced wrong witness | `replay-mismatch` |
| 7 | absent toolchain with no download, wrong version, deadline | `tool-absent`, `tool-version-unsupported`, `tool-timeout` |

Faults 6 and part of 7 are forced by substitution in the test, because the real tools do not produce them.

## Review

Codex reviewed the diff under the owner's approval. Round 1 returned eight findings, all reproduced and repaired. Round 2 returned no review. Round 3 confirmed those repairs and returned one hardening finding, repaired in `faef6c7d`. That last repair has no reviewer opinion. One reviewer is one reviewer.

## Entry and capture

Usage capture was installed by the owner's choice. The entry check exited 0 before the first implementation file, and the completed-run check for that turn exited 0 with observed usage. Output token counts were not available in the trace. Every later turn is listed as completed, apart from the one still open while this was written. The commit hook was active for every commit after the merge at `78e58e2e`. The newer component admission check exited 2 with `ambiguous_scope` and was **not passed**; the owner approved proceeding for all eight milestones with the repository's own strict component check, which exited 0.

## Added lines

| Category | Estimate | Added | Ratio to the top |
|---|---|---|---|
| source | 380–560 | 636 | 1.14 |
| tests | 220–360 | 452 | 1.26 |
| fixtures | 0 | 0 | n/a |

The excess is the review repairs and their cases. The page gained 217 lines, which the estimate did not count. Base `cc9494e4`, candidate `2dec064e`.

## Gate output (verbatim)

The last lines of each run. Full output is under `evidence/phase-1/`, with private paths masked.

    $ uv run pytest -q tests/test_decision_proof.py --tb=short
    39 passed, 17 deselected in 2.86s
    exit 0

    $ uv run pytest -q -m proof tests/test_decision_proof.py -k planted and (statement or extra or control) --tb=short
    5 passed, 51 deselected in 23.26s
    exit 0

    $ uv run pytest -q -m proof tests/test_decision_proof.py -k planted and not (statement or extra or control) --tb=short
    8 passed, 48 deselected in 43.13s
    exit 0

    $ uv run pytest -q -m proof tests/test_decision_proof.py -k not planted --tb=short
    4 passed, 52 deselected in 53.54s
    exit 0

    $ uv run python tools/run_tutorials.py --group runtime-lean --lane lean
    22 tutorial blocks passed
    exit 0

    $ uv run python src/gnd/examples/release_governance/check_decision.py prove <scratch>/base/b --out <scratch>/evidence-close/agreement.json
    {
      "outcome": "proved",
      "theorem": {
        "name": "Decision.candidate_agrees",
        "statement": "∀ (p : GND.Population), Eq (GND.wellTyped p) Bool.true → Eq (Decision.candidate p) (GND.holds (Decision.policy p))",
        "axioms": [
          "Classical.choice",
          "Quot.sound",
          "propext"
        ]
      }
    }
    exit 0

    $ uv run python src/gnd/examples/release_governance/check_decision.py refute <scratch>/base/b --out <scratch>/evidence-close/disagreement.json --witness-out <scratch>/evidence-close/witness.pop.json
    {
      "outcome": "disagreement",
      "theorem": {
        "name": "Decision.always_accept_disagrees",
        "statement": "And (Eq (GND.wellTyped Decision.witness) Bool.true) (And (Eq (Decision.alwaysAccept Decision.witness) Bool.true) (Eq (GND.holds (Decision.policy Decision.witness)) Bool.false))",
        "axioms": [
          "propext"
        ]
      },
      "observations": {
        "removed_request": "REL-103",
        "lean": {
          "approved_reviewed": "satisfied",
          "reviewed_requested": "violated",
          "approved_requested": "violated"
        },
        "gnd": {
          "approved_reviewed": "pass",
          "reviewed_requested": "fail",
          "approved_requested": "fail"
        }
      }
    }
    exit 1

    $ uv run python src/gnd/examples/release_governance/check_decision.py confirm <scratch>/base/b <scratch>/evidence-close/agreement.json
    {
      "outcome": "proved",
    exit 0

    $ uv run python src/gnd/examples/release_governance/check_decision.py confirm <scratch>/rb <scratch>/evidence-close/agreement.json
    {
      "outcome": "refused",
      "reason": "evidence-stale"
    }
    exit 3

    $ uv run python src/gnd/examples/release_governance/check_decision.py confirm <scratch>/ren <scratch>/evidence-close/agreement.json
    {
      "outcome": "refused",
      "reason": "evidence-stale"
    }
    exit 3

    $ uv run pytest -q tests/test_external_runtime_tutorials.py tests/test_release_docs.py --tb=short
    28 passed in 1.69s
    exit 0

    $ uv run pytest -q tests/test_documentation_tutorials.py -k bookrec or expense or walkthrough or release --tb=short
    5 passed, 105 deselected in 154.70s (0:02:34)
    exit 0

    $ uv run pytest -q tests/test_documentation_tutorials.py -k not (bookrec or expense or walkthrough or release) --tb=short
    105 passed, 5 deselected in 132.99s (0:02:12)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py --tb=short
    293 passed in 103.24s (0:01:43)
    exit 0

    $ uv run pytest -q tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_conformance_payload.py tests/test_development_scaffold.py --tb=short
    326 passed, 2 deselected in 193.49s (0:03:13)
    exit 0

    $ uv run pytest -q tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py --tb=short
    134 passed in 42.56s
    exit 0

    $ uv run pytest -q tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    187 passed in 92.17s (0:01:32)
    exit 0

    $ uv run python scripts/test_affected.py --base c9d6507e
    360 passed, 17 deselected in 256.15s (0:04:16)
    exit 0

    $ <repo>/.venv/bin/python scripts/components_index.py changed --base c9d6507e --strict
    changed against c9d6507e (c9d6507): 49 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ <repo>/.venv/bin/python scripts/components_index.py --check --strict
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

Ruff exits 1 on the untouched base with the same output, SHA-256 `a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f`.

`uv run --group docs zensical build --strict` and `uv run python tools/check_docs.py site` exit 1 at this revision and at `92096d86`, with the same two broken links in `release-notes` and `python-api`. They are not green and this phase did not cause them.

## Boundary -- what this result did NOT establish

- That the exporter translates the GND rule faithfully. The replay tests one population.
- That an application maps its records to these release IDs, or handles others.
- Anything about deployed code, including a compiled build of this definition.
- That two decisions give the same reasons.
- Anything about other constraints, models or toolchains.
- `attribute [local csimp]` changes compilation inside one file and is not detected.
- The build folder check detects added or replaced modules. It is not a sandbox for hostile code.
- The toolchain binding covers the `lean` and `leanchecker` binaries and the version text, not every library file.

## Open questions

Who owns running the proved function in an application?
Should `tools/run_tutorials.py` stop calling a bare `lake`, which can make elan download another Lean?
Who repairs the two broken documentation links on the base?

## Refactoring review

None needed. The phase added one example command, its Lean files and its tests, and reuses the bundle verifier, bounded process runner, JSON reader and checker unchanged. No existing module was edited.
