---
milestone: formal-verification
station: milestone-close
scope: milestone-close
skill: "n/a -- repository development"
date: 2026-12-23
gates:
  - command: "uv run pytest -q tests/test_decision_proof.py --tb=short"
    exit: 0
  - command: "uv run pytest -q -m proof tests/test_decision_proof.py --tb=short"
    exit: 0
  - command: "uv run python tools/run_tutorials.py --group runtime-lean --lane lean"
    exit: 0
  - command: "uv run python src/gnd/examples/release_governance/check_decision.py prove <scratch>/base/b --out <scratch>/evidence-final-close/agreement.json"
    exit: 0
  - command: "uv run python src/gnd/examples/release_governance/check_decision.py refute <scratch>/base/b --out <scratch>/evidence-final-close/disagreement.json --witness-out <scratch>/evidence-final-close/witness.pop.json"
    exit: 1
  - command: "uv run python src/gnd/examples/release_governance/check_decision.py confirm <scratch>/base/b <scratch>/evidence-final-close/agreement.json"
    exit: 0
  - command: "uv run python src/gnd/examples/release_governance/check_decision.py confirm <scratch>/rb <scratch>/evidence-final-close/agreement.json"
    exit: 3
  - command: "uv run python src/gnd/examples/release_governance/check_decision.py confirm <scratch>/ren <scratch>/evidence-final-close/agreement.json"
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
  - command: "uv run --group docs zensical build --strict"
    exit: 1
  - command: "uv run python tools/check_docs.py site"
    exit: 1
  - command: "uv run python tools/run_gnd_review_panel.py --light REQUEST --out PRIVATE_RUN --effort high --reviewer-timeout 600 --overall-timeout 900"
    exit: 0
  - command: "uv run gnd review finalize PRIVATE_RUN SYNTHESIS --out PANEL-REVIEW.md"
    exit: 0
  - command: "ruling: delegated (auto=true) approved .gnd-planning/milestones/formal-verification/notes/close-ruling.md sha256 773ca4eac96d3d721f57a37ed8880e3940bf0f3e1e30db6777a7777a05e5148d"
    exit: n/a -- ruling
evidence:
  - path: src/gnd/examples/release_governance/check_decision.py
    sha256: cf9aa1cb0aaf9ea8d1e91987a4b33e764b2f2331b2ad4e4911bc744595af6017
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
    sha256: 9ca700ac992e819cc9712066cf498e2acd4a39ad354c563c7f2071111d0a9a70
  - path: src/gnd/examples/release_governance/decision-proof/README.md
    sha256: a0b0d9f4ad933f47b1baea514c9837af4988dac9faa15d5d5258a5a9f8b8f1a0
  - path: tests/test_decision_proof.py
    sha256: 9f418c1a773cb39d3038c6445892e3a55ec0e17d4f3dd594f5c8a491a7d69f52
  - path: docs/runtimes/lean.md
    sha256: 610cc71981be141218e0bd267209475a72218d46483918c3d68397593c849697
  - path: .gnd-planning/milestones/formal-verification/001-plan-gate.md
    sha256: 28126df2bbbc8a5ff4be154622a9e9a7f2644be966645953c1e56112479a82b8
  - path: .gnd-planning/milestones/formal-verification/002-phase-1.md
    sha256: 3345b6d7ef976062d9c7545206ec2076bae385580a47f910646b4829a4d680d7
  - path: .gnd-planning/milestones/formal-verification/notes/formal-verification-plan.md
    sha256: 7bff64e2bc3c4c7a06296658ba501c4c1a6ce9babd9fc0d1eb6b82543ec0bf49
  - path: .gnd-planning/milestones/formal-verification/notes/phase-1-spec.md
    sha256: a5705ef6904c5d94346701f5bebf4ccdca8fbdcdaaeeb9903ecf0f2dfd32d5eb
  - path: .gnd-planning/milestones/formal-verification/notes/auto-intake.md
    sha256: 691324d3eec5d460678ad0790c683991800eb2529f9298e4b872679f64e8ad94
  - path: .gnd-planning/milestones/formal-verification/notes/close-results.md
    sha256: 4faf38dd7b380ba6393bfad6dee5a0758a403789706a9186b862ff973b5ab6d6
  - path: .gnd-planning/milestones/formal-verification/notes/close-delta.md
    sha256: ce7ed7117c11fbdd27ba8caf91df2555266689d54731394e30875afde9c03b8d
  - path: .gnd-planning/milestones/formal-verification/notes/close-ruling.md
    sha256: 773ca4eac96d3d721f57a37ed8880e3940bf0f3e1e30db6777a7777a05e5148d
  - path: .gnd-planning/milestones/formal-verification/notes/reviews/close-r1/request.json
    sha256: f0c783cb3c85956490f1efe5faf454b236905635c68c0775a82a6f9585110045
  - path: .gnd-planning/milestones/formal-verification/notes/reviews/close-r1/run-manifest.json
    sha256: 4736aa8ae8cb7b258279bab173131027e6d7f536032a050cc4d9609f556b4557
  - path: .gnd-planning/milestones/formal-verification/notes/reviews/close-r1/synthesis.json
    sha256: 7318451a901462bedbcca98b00fbf952fff80bf758fdb9f7f152852cb07ea344
  - path: .gnd-planning/milestones/formal-verification/notes/reviews/close-r1/PANEL-REVIEW.md
    sha256: 655008976e8a0ac19b2fb474514c0f3f14bd443daf5cfc53e8c538ff0102be9f
  - path: .gnd-planning/milestones/formal-verification/notes/reviews/close-r1/FINDINGS.md
    sha256: a1fb5d17880eb313422dfd6f38eb3b0dc114044a519da84f82e3fe2e1935cf0c
  - path: .gnd-planning/milestones/formal-verification/evidence/close/affected.txt
    sha256: 1647e6ac337159aff822bec1d68052115cfd5d11f88b5d238c6e6db20e177147
  - path: .gnd-planning/milestones/formal-verification/evidence/close/agreement.json
    sha256: 86efac89b7057c5438725bd8326fb483df273049baf9561522ebce4f57116b6c
  - path: .gnd-planning/milestones/formal-verification/evidence/close/base-site-build.txt
    sha256: c0f3f247d13b6689a4a3528c24581858d8b7581beba9dd8ea45ff9b00855cdf3
  - path: .gnd-planning/milestones/formal-verification/evidence/close/base-site-links.txt
    sha256: 8643a2549aca3347492a671aa66739f5faf7535597639609f3e5649839f9fa0a
  - path: .gnd-planning/milestones/formal-verification/evidence/close/components-full.txt
    sha256: 65c805fd0d2c8ba042eaf589f1bf59914bc1a5df5c4fbab5b1b1134a52a21ed1
  - path: .gnd-planning/milestones/formal-verification/evidence/close/components.txt
    sha256: 176c76278e27f1a0d6dfbb09fb78a1eaea17955521ce62a8ad09fdfb30220887
  - path: .gnd-planning/milestones/formal-verification/evidence/close/confirm-original.txt
    sha256: b0111b876aabbc58d04e56632638377105e7b386fc0a4ecfa148b9a378ae18cb
  - path: .gnd-planning/milestones/formal-verification/evidence/close/confirm-renamed.txt
    sha256: a6005970fe93c0c33d90d0ccb7270e21f13d63b50a20955515faabad3eceee96
  - path: .gnd-planning/milestones/formal-verification/evidence/close/confirm-reversed.txt
    sha256: 39cc643864ffdea710efcf06437cb2343bd8efb924161355bfb17c07765917b3
  - path: .gnd-planning/milestones/formal-verification/evidence/close/consumers-1.txt
    sha256: 9053e49c955a05ffe86650a457ac77b5684d496c4bb901d84cb5fd0e51124e66
  - path: .gnd-planning/milestones/formal-verification/evidence/close/consumers-2.txt
    sha256: 51dc5ad190660a7736bf6001359c3efd653f618c4b50ad6609ee309b6fcb7249
  - path: .gnd-planning/milestones/formal-verification/evidence/close/consumers-3.txt
    sha256: 47b75697653fa4dd425170eaefd50b319b03f9a68b632ecf945fef108a766a26
  - path: .gnd-planning/milestones/formal-verification/evidence/close/direct-offline.txt
    sha256: aa05b2d62ef081e85cba51cdfe9007ab3ebb686e090cbf8f00502e5a9634d857
  - path: .gnd-planning/milestones/formal-verification/evidence/close/disagreement.json
    sha256: cc821ecf4bef6533b31131324c5097448e619f1f8556d26886d37bc6b9adb2bc
  - path: .gnd-planning/milestones/formal-verification/evidence/close/guards-1.txt
    sha256: a9c30c03d4bc016c1b42fd66367be235b48ce5a87669141dbd79a8e997de7712
  - path: .gnd-planning/milestones/formal-verification/evidence/close/guards-2.txt
    sha256: a902be8bb60e33f73f4451b5dbbdbc51a3f1f2a19984a0cd9cd1aab6ba06b747
  - path: .gnd-planning/milestones/formal-verification/evidence/close/guards-3.txt
    sha256: 7886bed74c12296ea91c8f91110d975cf3b446f22ae3e639082fc4f73e80eb51
  - path: .gnd-planning/milestones/formal-verification/evidence/close/guards-4.txt
    sha256: 771fd192aaad8162a331e8277fd3c6f2e61468d17ced1e175b6eb13200e3a0a1
  - path: .gnd-planning/milestones/formal-verification/evidence/close/native.txt
    sha256: b5e421f7cf289b74c16884368ca3d5d9c4141318fb4530ce1c9ad349ad16d9ae
  - path: .gnd-planning/milestones/formal-verification/evidence/close/prove.txt
    sha256: 5363f0bbc9f9eaa0c1dad53a0ea34252ebe55da741ef6e85701ffb0693aa2fb4
  - path: .gnd-planning/milestones/formal-verification/evidence/close/refute.txt
    sha256: 98431c50d37bcd8e6ff297d523da469540a8823cbb3b9f3c1f7ba4e98c6a4f75
  - path: .gnd-planning/milestones/formal-verification/evidence/close/revision.txt
    sha256: c15a85e3c80f83fd6c4992316086887e0b830f7e713bdd13fd04952d8f4dd664
  - path: .gnd-planning/milestones/formal-verification/evidence/close/ruff.txt
    sha256: 9f0d5c600b434ca98bf0ffab541a36f0011d682a4fff29d5d84f54b0375f82ce
  - path: .gnd-planning/milestones/formal-verification/evidence/close/site-build.txt
    sha256: c0f3f247d13b6689a4a3528c24581858d8b7581beba9dd8ea45ff9b00855cdf3
  - path: .gnd-planning/milestones/formal-verification/evidence/close/site-links.txt
    sha256: 8643a2549aca3347492a671aa66739f5faf7535597639609f3e5649839f9fa0a
  - path: .gnd-planning/milestones/formal-verification/evidence/close/tutorial-lean.txt
    sha256: 206a06eb6f47464fd3cde9520a55171c158d7b144455ea35aac2c097823f4865
  - path: .gnd-planning/milestones/formal-verification/evidence/close/witness.pop.json
    sha256: 470222e4aa6aaa1af098ffa8971108b74b295510a15c7c7541782949d657d395
---

# Claim

The first experiment in issue #452 is complete on revision `f3d19bc3ae26640ec286bdf3cf7a162b8241cb8f`. Under Lean 4.34.0, `check_decision.py prove` exited 0 on this theorem:

```lean
theorem Decision.candidate_agrees :
    ∀ p : Population, wellTyped p = true → candidate p = holds (policy p)
```

`policy` is the exported predicate for `approved_requested`. The axioms are `propext`, `Classical.choice` and `Quot.sound`. No other rule is assumed.

`refute` exited 1: an always-accept decision disagrees on the population without the REL-103 request, and `gnd check` rejects the same rule on the same population. Old evidence exited 3 against the reversed rule and against renamed releases. The tutorial ran as written in both lanes.

One phase was planned and one is complete: [plan gate](001-plan-gate.md), [phase 1](002-phase-1.md).

## Changes since the phase record

`002-phase-1.md` describes revision `2dec064e`. The close panel then found two code gaps, repaired in `a3de37bb`, so its file digests for `check_decision.py`, `Audit.lean`, the tests and the page are superseded by the ones above. The candidate, statement, theorem and axioms did not change. Added lines since `cc9494e4` are now 652 source and 492 test, against estimates of 380–560 and 220–360.

## Review

One light panel read the packet at `b2783282`. Four responses were valid: Codex and GLM approve, Claude and Qwen asked for revision. Gemini and Kimi exited nonzero. The owner had accepted three for this close. See the [findings](notes/reviews/close-r1/FINDINGS.md).

- **Codex did not see `faef6c7d` in its phase reviews.** In this panel Claude, Codex and GLM each read it and found no fault.
- **No reviewer has read the last repairs, `a3de37bb`.** They change how the audit judges independence and how the replay starts Python. Their evidence is four cases that failed before the change and pass after it, plus the full gates below.

## Entry checks

Usage capture and the commit hook were installed by the owner's choice. Every finished turn is listed as completed in the private journal. The newer component admission check exited 2 with `ambiguous_scope` and was **not passed**. The owner approved proceeding for all eight milestones with the older strict component check, which exited 0.

## Gate output (verbatim)

The last lines of each run. Full output is under `evidence/close/`, with private paths masked.

    $ uv run pytest -q tests/test_decision_proof.py --tb=short
    39 passed, 21 deselected in 1.75s
    exit 0

    $ uv run pytest -q -m proof tests/test_decision_proof.py --tb=short
    21 passed, 39 deselected in 63.31s (0:01:03)
    exit 0

    $ uv run python tools/run_tutorials.py --group runtime-lean --lane lean
    22 tutorial blocks passed
    exit 0

    $ uv run python src/gnd/examples/release_governance/check_decision.py prove <scratch>/base/b --out <scratch>/evidence-final-close/agreement.json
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

    $ uv run python src/gnd/examples/release_governance/check_decision.py refute <scratch>/base/b --out <scratch>/evidence-final-close/disagreement.json --witness-out <scratch>/evidence-final-close/witness.pop.json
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

    $ uv run python src/gnd/examples/release_governance/check_decision.py confirm <scratch>/base/b <scratch>/evidence-final-close/agreement.json
    {
      "outcome": "proved",
    exit 0

    $ uv run python src/gnd/examples/release_governance/check_decision.py confirm <scratch>/rb <scratch>/evidence-final-close/agreement.json
    {
      "outcome": "refused",
      "reason": "evidence-stale"
    }
    exit 3

    $ uv run python src/gnd/examples/release_governance/check_decision.py confirm <scratch>/ren <scratch>/evidence-final-close/agreement.json
    {
      "outcome": "refused",
      "reason": "evidence-stale"
    }
    exit 3

    $ uv run pytest -q tests/test_external_runtime_tutorials.py tests/test_release_docs.py --tb=short
    28 passed in 1.66s
    exit 0

    $ uv run pytest -q tests/test_documentation_tutorials.py -k bookrec or expense or walkthrough or release --tb=short
    5 passed, 105 deselected in 116.63s (0:01:56)
    exit 0

    $ uv run pytest -q tests/test_documentation_tutorials.py -k not (bookrec or expense or walkthrough or release) --tb=short
    105 passed, 5 deselected in 99.19s (0:01:39)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py --tb=short
    293 passed in 82.97s (0:01:22)
    exit 0

    $ uv run pytest -q tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_conformance_payload.py tests/test_development_scaffold.py --tb=short
    326 passed, 2 deselected in 137.30s (0:02:17)
    exit 0

    $ uv run pytest -q tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py --tb=short
    134 passed in 31.11s
    exit 0

    $ uv run pytest -q tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    187 passed in 69.26s (0:01:09)
    exit 0

    $ uv run python scripts/test_affected.py --base c9d6507e
    360 passed, 21 deselected in 192.57s (0:03:12)
    exit 0

    $ <repo>/.venv/bin/python scripts/components_index.py changed --base c9d6507e --strict
    changed against c9d6507e (c9d6507): 86 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ <repo>/.venv/bin/python scripts/components_index.py --check --strict
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ uv run --group docs zensical build --strict
    RuntimeError: Aborted because --strict flag is set
    exit 1

    $ uv run python tools/check_docs.py site
    AssertionError: release-notes/index.html: missing ../../examples/prepared_derivations.py
    reference/python-api/index.html: missing ../../../.gnd-planning/milestones/prepared-derivations/evidence/phase-4/comparison/
    exit 1

Three gates exited 1, and each does so on the untouched base `92096d86`:

- Ruff: the same 116 findings, output SHA-256 `a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f`.
- Strict site build and link check: the same two broken links, in `release-notes` and `python-api`. The base output is kept as `base-site-build.txt` and `base-site-links.txt`.

## Boundary -- what this result did NOT establish

- That the exporter translates the GND rule faithfully. The replay tests one population.
- That an application maps its records to these release IDs, or handles others.
- Anything about deployed code, including a compiled build of this definition.
- That two decisions give the same reasons for a rejection.
- Anything about other rules, models or toolchains.

Known limits of the audit, also stated in the tutorial except the last:

- It does not require another author's decision to be executable. The committed one is evaluated in a test.
- `attribute [local csimp]` changes compiled code inside one file and is not detected.
- Proof files can run code while they compile. The checks for added or replaced modules are not a sandbox.
- The toolchain binding covers the `lean` and `leanchecker` binaries and the version text, not every library file.

## Open-questions sweep

| Raised in | Question | Disposition |
|---|---|---|
| Plan, 001, 002 | Who owns running the proved function in an application? | Carried to the owner. It is step 1 of the roadmap in issue #452 and outside this milestone |
| 001 | May Codex review the phase diff? | Closed. The owner approved up to two reviews |
| 001 | Does the close panel need four valid responses? | Closed. The owner accepted three. Four were returned |
| 002 | Should `tools/run_tutorials.py` stop calling a bare `lake`? | Carried to the coordinating session. It can make elan download another Lean |
| 002 | Who repairs the two broken documentation links on the base? | Carried to the coordinating session |

## Conservative choices for the owner's review

- Only Lean's three standard axioms are approved.
- A disagreement needs a rejection from both Lean and GND.
- Saved evidence is never trusted. Confirming it runs the proof again.
- `leanchecker` must accept every project module.
- A population constructor in a decision is refused, even where its use would be harmless.

## Left for the coordinating session

- Docs index and navigation: `docs/runtimes/lean.md` is already listed. Its summary can add "prove that a decision matches one exported rule, refute a wrong one and confirm the evidence".
- `PROJECT.md`: milestone `formal-verification`, closed locally on December 23, 2026, one phase, record `003-milestone-close.md`, issue #452.
- `docs/runtimes/decision.md` lists the completed Lean proofs. A row for this one is optional.
- The branch is not pushed. Issue #452 and milestone 33 are untouched on GitHub.
- The first tutorial run left `~/.elan/tmp/4bp706r8v0ealvo__file` (114 MB) and `~/.elan/toolchains/leanprover--lean4---v4.37.lock`. Nothing was installed. They are the owner's to remove.

## Refactoring review

None needed. The milestone added one example command with its Lean files, tests and page. It reuses the bundle verifier, process runner, JSON reader and checker, and edits no existing module. The repairs replaced the independence rule rather than adding cases to it. No refactoring was deferred.
