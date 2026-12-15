---
milestone: ontology-from-questions
station: phase
scope: phase-U4
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-14
gates:
  - command: "uv run pytest -q tests/test_oq1a_finder.py tests/test_oq1d_run.py tests/test_oq2b_gap_report.py tests/test_oq2c_decisions.py tests/test_oq0_regression_case.py tests/test_oq1b_catalogue.py tests/test_oq2a_needs_check.py tests/test_oq_other_domain.py tests/test_consolidation_nominations.py tests/test_consolidation_measurement_review.py tests/test_rf1_cli_pins.py --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
  - command: "uv run python scripts/test_affected.py"
    exit: 0
  - command: "uv run python scripts/components_index.py --check"
    exit: 0
  - command: "uv run python scripts/components_index.py changed --base HEAD"
    exit: 0
  - command: "uv run ruff check <the changed Python files>"
    exit: 0
evidence:
  - path: .gnd-planning/milestones/ontology-from-questions/notes/phase-U4-spec.md
    sha256: 44e12d8d64fc17d7d69658723a9d45b32a642fcce9ccd52a28b07ff9c0a01e12
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U4-r1/BRIEF.md
    sha256: a57db09e2c3b22eec07c8beade9fe99b536254dc812cadfb8699705389735a17
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U4-r1/diff.patch
    sha256: a54442a32771522d459df2507c05ea5195ac837ef071462f229f35c2081d8fa5
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U4-r1/review.md
    sha256: a3c593bce215e83b3a18a5cda0f90cc8966d536c4499507a081047dfb59c15a4
  - path: .gnd-planning/milestones/ontology-from-questions/notes/reviews/phase-U4-r1/FINDINGS.md
    sha256: 022f7967219530ce3ad3e96ce4ebfb03872712c3919428d4d59cb8022654dcd1
  - path: dev/components/COMPONENTS.md
    sha256: 4e68a0b35a7ff11e02c4f461805b3eb06b4f52d56e34ec8797ea0ce279c9d172
  - path: dev/components/graph.md
    sha256: 6f19e4cd90fb1d91f89001bb4f3c478bf747b2c9c124e4eb5c7facb827216232
  - path: dev/components/modules/_root.md
    sha256: e9629efde61062553a4b2edcfea467fa3379ec019120a8e0f2eba9c8d9982df1
  - path: dev/components/modules/commands.md
    sha256: d51c07dd97e246599738ebdb6407107e6d751225280b0d9b7094cf7d5fcbf0c2
  - path: dev/components/modules/discover.md
    sha256: 2a10f91630038a80ce2e49d446f854486182cb1e81bf4bccd29e469bd28a986b
  - path: dev/components/modules/evolve.md
    sha256: 95150eaab78c48aa697a3b7e227f7af1ba2e81ff83be4aea949db2e5460ace63
  - path: docs/reference/disclosure.md
    sha256: 5472b44a397d46cf3e546818532afb031b2d22c3988d18107cc2208291ef109d
  - path: docs/reference/formats.md
    sha256: 7598d0d84d3df29b8f096f96d2412a190cbfcd3d8f5e66cff21e3099d643f133
  - path: src/gnd/commands/discover.py
    sha256: 469189fc9ea265e2568fa91ce7552f1031b6d243a97faccc26596add4cf29f98
  - path: src/gnd/commands/evolve.py
    sha256: 5787cc2832441b1a23b916d268cf2396bf2001ffae185da98c761c938c87ffbd
  - path: src/gnd/commands/ontology.py
    sha256: 2c530d767680f5ee0d4df650af0cbc5d4e89c5bc621eff3bf3c1f2333361f643
  - path: src/gnd/decisions.py
    sha256: 4d52ade82ee94ddd81890ef0966b6b5538b5fe939d8e5ba7e415dc61ebbf3a3c
  - path: src/gnd/disclosure.py
    sha256: 12ff3a2e15d71245fee53a41816f2e60e3887a90f854f046fc6f3879dd030e66
  - path: src/gnd/discover/from_reply.py
    sha256: 0d925e3865a426035f03d29baee7e174606002063a7729dd8b4c56d763e94431
  - path: src/gnd/discover/service.py
    sha256: 489ea4d8afb677219b7c4218b21ea4598660ed4601802ccd4970a4c3fde73afc
  - path: src/gnd/evolve/candidates.py
    sha256: 09169e41fc8f491b9dc509b6da2cda3f4bbe692fc707c0ed8fd3b4ddaefeef75
  - path: src/gnd/evolve/nominations.py
    sha256: b7fe0c341ea9e06e94d54dc24af0eb163c2cfb143e872f87dd17c8aaf2301d33
  - path: src/gnd/evolve/policy.py
    sha256: 79d0d2af42b507b89964320f663a3880695ff59f8c580c8078177097221493f5
  - path: src/gnd/gapreport.py
    sha256: fb70d147afef596fea5fc10f9ed602b7ed063738f37da120486d14ca8852aac0
  - path: src/gnd/runrecord.py
    sha256: 6eb5d9eddcae8dd50688b12c4945f3cf20e47b998d745f9d1a1f4a1f4596fc67
  - path: src/gnd/skills/gnd-consolidate/SKILL.md
    sha256: a69609de836a516e4862134c207a887ceddc91030f30407385a5eee412140677
  - path: src/gnd/skills/gnd-consolidate/references/nominations.md
    sha256: d02b0f37d1c59b0b59262c462fa9ad7753fec83302b8754f5bcfb9831eb4af55
  - path: src/gnd/skills/gnd-model-evolve/references/evolution-contract.md
    sha256: dcc17f0b7389f6531dff469cc49b6dca15a4da76d81c60499f2cc771503c6494
  - path: src/gnd/skills/gnd-model-from-text/references/unattended-growth.md
    sha256: b8d3c0209ff7a616dda6df8fd49c3bf011f6be83ebb6e2e94cfdf7487a3d3bf0
  - path: src/gnd/skills/gnd-ontology/SKILL.md
    sha256: 55730c6950a38a3bc7ab6eeb4d3632ae4953c54b855fee804eb4f8dc1a3a61f1
  - path: src/gnd/skills/gnd-ontology/references/run-format.md
    sha256: 08d171dc062c57cd555dfe86d3abf68f204422d4af0f1ed0d4b2fae2d4abb82a
  - path: src/gnd/skills/gnd-orm-core/references/decisions-format.md
    sha256: 7be09377a033a4c7e85c2668904de9e0395997d4c80031af06868fdcb7d8a938
  - path: tests/fixtures/ontology-from-questions/other-domain/lending/README.md
    sha256: 4bfec12b012c3acc1af965119e13f671e73a0475a6ca8107aa0a7562226be6c1
  - path: tests/fixtures/ontology-from-questions/other-domain/lending/fees-gap.reply.json
    sha256: 0e39db45a576442a3a1bb7285204559b49e7ec049e6ad9d296fc12569f409e7f
  - path: tests/fixtures/ontology-from-questions/other-domain/lending/fees.md
    sha256: 0e3a8128929662c35b366fdb3b3917cece575a6bdeac36710edb40c45d9f9c63
  - path: tests/fixtures/ontology-from-questions/other-domain/lending/fees.reply.json
    sha256: ad49adec53ee3f8c2a9c86948342501b685c5e106010500a91c805190da09bbe
  - path: tests/fixtures/ontology-from-questions/other-domain/lending/lending.needs.yaml
    sha256: 7e1b593608b21a3504f08fd808172c2c40ba2d23ff97802ae1fb0668225e141c
  - path: tests/fixtures/ontology-from-questions/other-domain/lending/rules.md
    sha256: f3d6e1d31b75249c66eeefd1107df47adf0f091516d40fcdd2dbbd8654049a06
  - path: tests/fixtures/ontology-from-questions/other-domain/lending/rules.reply.json
    sha256: d98dfe1f96aa9bcda4e753470860be7c92b27dfa25b19a683fcc56b66b5c6336
  - path: tests/fixtures/ontology-from-questions/regression/expected/ledger.yaml
    sha256: 3eede262008ee675f2c92c5619520031c51239601a58c19c261b2c93451b940b
  - path: tests/fixtures/ontology-from-questions/successors/dynamic-query-successor.json
    sha256: 4d13b21163412bf1d18bd2e5494ff5a9216d403015c1ab48def675fb573cb58d
  - path: tests/fixtures/ontology-from-questions/successors/query-successor.json
    sha256: c34c1f329b14ac2934aaeb1ad59761eb9d2ab91fa286ea0f220c6beae0ba24b4
  - path: tests/support/oq_regression_build.py
    sha256: b130b6e8c3e735ec57fd90e0c12fa6a40c2dc18ff10e57167e4f7553749164db
  - path: tests/support/oq_run.py
    sha256: 66f38ac8230656805ebcfdf375409e765c4e854f412830773b835406d922a356
  - path: tests/support/pyrel_application_successors.py
    sha256: 32c191690f654c203c6cc0df301ab461a06783ae10a3df1c93522ecc363ef305
  - path: tests/test_disclosure_mode.py
    sha256: a7e403f7d9a44127dc5d0cdbdc19cbed63a0c44679e0c96e469f9d735dfa6c8b
  - path: tests/test_oq0_regression_case.py
    sha256: 95b1f69c0aab932ff055419e6a989d815f2a8b3e70107ab5f8f2fd6cfa70837b
  - path: tests/test_oq1a_finder.py
    sha256: 2a307eb29cc83b21b7ae11e8cc933919c5421c504696d670bdd4fb84d4187e1f
  - path: tests/test_oq1d_run.py
    sha256: bf0d13e3496b52a7c98e90aaa9064d0d38eb457eb711daa6aec652a09d0e0110
  - path: tests/test_oq2b_gap_report.py
    sha256: 4083e2b1e6d9359661e3f706e17e756d289be08c9138682d3e104205c4b96302
  - path: tests/test_oq2c_decisions.py
    sha256: d068d68eff60a256268b2fb6a0bfcfb4ced68f3a4d2b2b68922956064b6a4634
  - path: tests/test_packaged_skills.py
    sha256: f42a8b31a074c18dcf31586123440e341d35435fc3e02ed594603e05793f7bac
  - path: tests/test_rf1_cli_pins.py
    sha256: ac6b37659cd986cd2759c7c3574fcf54e2db45cd5b96c373b4b25ccdc0216251
  - path: tests/test_rf5_commands.py
    sha256: a85c0542b77f5d8b7d4fb611e877eae28e89c87f03ba54a7a0eb163a63d9fcd0
  - path: tests/test_rof4_accept_identities.py
    sha256: 9832a927109f823d0acbf6a420c19551c90e1deb97c6765068715f1d485fab66
  - path: tools/gnd_entrypoints.json
    sha256: 0c3f36df7ea1b801f9657df7b7b3bc0324738f21524846b10d45f13cffdf9e76
  - path: tools/gnd_layers.json
    sha256: 8c78b1212b7fa01c184f4ed18c817fabe0935e4b4491bfac82e2380e9e457a68
---

# Phase U4: the finder, the run tooling and the gap report (OQ1a, OQ1d, OQ2b)

## Claim

Unit U4 is implemented against its spec (`notes/phase-U4-spec.md`, delegated
ruling of 2026-12-14). Its plan gates pass on the regression case, and the
same rules are tested on two made-up domains that share nothing with it.

**The finder (OQ1a).** `gnd consolidate candidates` reports a seventh signal,
`contained-parts`: the fact types that have one set of two or more role
players, with every fact type whose role players include that set and more.
Entity types that one reading pattern substitutes for each other form one
group, and when a reading-shape group already shows the pattern, that group
lists them and no second group is reported. An entity type and its own
reference value type are no longer paired by name. A group whose members and
witnesses are all pinned is not reported. A nomination file may name a group
of fact types, which is reported for review with the single action `leave`,
and may propose a missing entity with located passages. A keeps file
(`gnd-finder-keeps-v1`) removes a group a reviewer has kept, until its
evidence changes. Findings 7 and 8 of the regression case are met: each
family is one group, the noise is 2 groups where it was 5, the nominations
file is accepted, and the pinned root yields no group of pinned elements only.

**Replies and the run (OQ1d).** `gnd evolve from-reply` translates a growth
reply into an additive proposal and a round file. On the four replies of the
regression case it reproduces the four committed proposals byte for byte, and
the applied rounds end at the grown model's digest. `gnd ontology run
init|round|status|checkpoint` keep a run record (`gnd-run-v1`) and apply the
due rule of the gnd-ontology skill. The checkpoint packet holds the due
reasons, the finder's whole output, the gap report and the rules that await a
decision, which closes U3-Q1.

**The gap report (OQ2b).** `gnd ontology gap-report` lists seven kinds of open
item from the model, the run's needs file and its replies. On the grown run
its counts are the ledger's: 1, 2, 23, 1, 1, 7 and 2. A checkpoint is held,
with exit 1, while an item is uncleared. On the run of the repaired replies,
with every proposed rule confirmed and the ledger's resolutions, no item is
uncleared and the checkpoint exits 0. A reply may declare a specification gap
in a field of its own; the round is then held and the model does not move.
The additive policy now admits a rule's changed spans when each added span
cites a declared document, so the rerun after the amended document previews
and applies (finding 13).

**What differs from the spec or the ledger, and why.**

- The `contained-parts` signal is structural, so it reports an eighth
  contained pair that OQ0's ledger did not list
  (`firm_latest_reported_period` in
  `firm_reports_profit_attributable_to_owners`). The ledger was amended
  (delegated decision 1 of the spec) rather than the signal narrowed to seven.
- The ledger gained `checkpoint_due`, which the plan's gate reads and OQ0 had
  not recorded, and one item in the repaired gap report: the repaired replies
  give `document` a label that no passage states. The repaired run keeps it
  with a reason.
- `gnd ontology run round` is a fourth action. The spec named three; a
  record that only `init` and hand edits could change would not be a record.
- The gap report's kinds carry general names (`constants-named-in-fact-types`,
  `needs-with-unused-constant`), since the rules know no measure or figure.
- A substitution folded into a reading-shape group has no `merge` action of
  its own; the reviewer acts on the shape group.
- A later reply about a held document is recorded only as that round's rerun.
- Reproductions R7, R8, R13, R14, R16 and R17 of OQ0 no longer reproduce a
  defect. Each now checks the ledger's recorded observation and the present
  behaviour; the ledger rows keep what OQ0 measured.

**Size.** About 4,830 hand-written lines against an estimate of 3,900 and a
stop line of 7,800: source 2,200, pages 180, tests and their helper 2,030,
made-up fixtures 420. About 880 of them answer the review. The spec is 2,001
words.

**Component decisions.** The index proposed overlaps for the new functions;
each was read and rejected as a different capability (a file digest helper, a
JSON reader of another format, a process runner). Three entries were added:
`discover.reply_translation`, `check.run_record` and `check.gap_report`.
Reused: `gnd.datafile.parse_data`, `gnd.safefs.atomic_write`,
`gnd.artifacts.read_regular_bounded`, `gnd.evolve.summary.read_round_file`,
`ModelIndex`, `gnd.refscheme.fact_type_signatures`,
`gnd.needs.load_needs` and `gnd.decisions.pending_rules`.

**Review.** One Codex round (`notes/reviews/phase-U4-r1/`), verdict
CHANGES_REQUESTED with 30 findings, 23 High and 7 Medium. All 30 were acted
on in this unit: 27 are defects fixed with a test each, and 3 are tests that
could pass with their rule broken, rewritten. None is deferred.
`FINDINGS.md` gives each disposition. The fixes were written before their
tests, so no new test was seen to fail first; each uses the reviewer's input
or one of its class. The guard list was run again after the fixes.

The review changed six contracts, each stated on its page:

- `gnd ontology run round` takes `--proposal` for an applied round and
  refuses a model that the proposal, followed through the root's decision
  log, does not account for.
- A round entry of `gnd-run-v1` holds `excess_entities`, so a reviewed
  imbalance of entity types is due again once it has gone and come back. The
  format is unreleased; no earlier record exists.
- A reply's `library` constraint carries `library_entry`.
- `gnd evolve from-reply` validates the candidate and runs the additive
  policy before it writes, and reads the model with its includes.
- `constants-named-in-fact-types` is defined as a candidate for a reviewer
  (U4-Q1), and candidate collisions follow every role and the declared
  uniqueness (U4-Q2).
- A root in which a fact type named `model` holds rules is refused by
  `decide`.

## Gate output (verbatim)

```
$ uv run pytest -q tests/test_oq1a_finder.py tests/test_oq1d_run.py tests/test_oq2b_gap_report.py tests/test_oq2c_decisions.py tests/test_oq0_regression_case.py tests/test_oq1b_catalogue.py tests/test_oq2a_needs_check.py tests/test_oq_other_domain.py tests/test_consolidation_nominations.py tests/test_consolidation_measurement_review.py tests/test_rf1_cli_pins.py --tb=short
700 passed
$ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
937 passed, 2 deselected
$ uv run python scripts/test_affected.py
3128 passed, 5 deselected
$ uv run python scripts/components_index.py --check
(no output, exit 0)
$ uv run python scripts/components_index.py changed --base HEAD
changed against HEAD (d03dd45): 56 file(s) differ; 0 to fix, 0 warning(s), 2 to reread, 1 of them subsystem(s)
$ uv run ruff check <the changed Python files>
All checks passed!
```

## Boundary

- Nothing was pushed, and no pull request was opened. The work is one commit
  on the local branch `ontology-from-questions`.
- No live model call was made. The replies are committed fixtures.
- All fixture material is made up. The second domain is a lending library
  under `tests/fixtures/ontology-from-questions/other-domain/lending/`.
- No test reads a file under the planning folder.
- The finder's new signals are reported for review. No command applies a
  nomination of fact types, a missing entity or a contained-parts group.
- The gap report reads the needs file and the document type the run names.
  Without them it says which kinds it did not check; it does not guess.
- The run record follows a decide between rounds through the root's decision
  log. Any other change of the root outside a round is reported as
  `reconcile`, and the tooling does not repair it.
- The full default suite was not run; the affected tests were.

## Open questions

- **U4-Q1 (owner).** The gap report cannot tell that a fact type's name
  carries a constant; it only sees that a need's constant restricts no role
  of a fact type the need returns. The kind `constants-named-in-fact-types`
  is therefore a candidate list and says so. Is that the wanted contract, or
  should the kind be renamed, or dropped in favour of
  `needs-with-unused-constant` alone? Raised by review finding 18.
- **U4-Q2 (owner).** Candidate collisions skip a role that a uniqueness rule
  leaves out, on the reading that such a rule keys the fact type from the
  other side. The reviewer asked for every role without a rule of its own.
  The narrower rule lists less on a constrained model and the same on an
  unconstrained one. Raised by review finding 16.
- **U4-Q3 (U5 or later).** No test runs `gnd evolve from-reply` on a root
  with an include; the composed ids are tested at the translation function.
  A fixture with an included vocabulary would close it.
- **U4-Q4 (U7).** The run tooling has been driven by tests only. The live
  run of U7 is the first use by a host, and is where the next and due rules
  meet a real sequence of replies.
- U3-Q1 is closed: the checkpoint packet holds the rules that await a
  decision.
