---
milestone: questions-feedback
station: phase-4
scope: phase-4
skill: n/a -- repository development, not a gnd-solve station over a domain model
date: '2026-12-15'
gates:
- command: install.py --phase-readiness --root . --target 507ee843711a1874e13d95b96a9de3f4b17ac220
  exit: 1
- command: usage_capture.py arm --repo "$PWD" --milestone questions-feedback --phase phase-4
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-4 --harness codex --session <redacted>
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-4 --harness codex --session <redacted> --completed <redacted>
  exit: 0
  output: '{"observations": 187, "tokens": {"fresh_input": {"known": 373867, "unknown_rows": 0}, "cache_read": {"known": 24942856, "unknown_rows": 0}, "cache_write": {"known": 0, "unknown_rows": 0}, "output": {"known": 70717, "unknown_rows": 0}, "reasoning_output": {"known": 10801, "unknown_rows": 0}}, "trace_issues": {}}'
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-4 --harness codex --session <redacted>
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-4 --harness codex --session <redacted> --completed <redacted>
  exit: 0
  output: '{"observations": 40, "tokens": {"fresh_input": {"known": 102107, "unknown_rows": 0}, "cache_read": {"known": 3276354, "unknown_rows": 0}, "cache_write": {"known": 0, "unknown_rows": 0}, "output": {"known": 11759, "unknown_rows": 0}, "reasoning_output": {"known": 2726, "unknown_rows": 0}}, "trace_issues": {}}'
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-4 --harness codex --session <redacted>
  exit: 0
- command: usage_capture.py check --repo "$PWD" --milestone questions-feedback --phase phase-4 --harness codex --session <redacted> --completed <redacted>
  exit: 0
  output: '{"observations": 20, "tokens": {"fresh_input": {"known": 49968, "unknown_rows": 0}, "cache_read": {"known": 945764, "unknown_rows": 0}, "cache_write": {"known": 0, "unknown_rows": 0}, "output": {"known": 3395, "unknown_rows": 0}, "reasoning_output": {"known": 255, "unknown_rows": 0}}, "trace_issues": {}}'
- command: uv run pytest -q tests/test_oq2d_rule_forms.py tests/test_oq4a_question_rules.py tests/test_oq2a_needs_check.py tests/test_oq_other_domain.py tests/test_rf1_cli_pins.py tests/test_reference_universe.py tests/test_packaged_skills.py --tb=short
  exit: 0
  output: 599 passed in 251.91s (0:04:11)
- command: uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
  exit: 1
  output: 1 failed, 936 passed, 2 deselected in 210.24s (0:03:30)
- command: uv run python scripts/test_affected.py
  exit: 0
  output: 1802 passed in 479.55s (0:07:59)
- command: uv run ruff check
  exit: 1
  output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
- command: uv run python scripts/components_index.py --check
  exit: 0
- command: uv run python scripts/components_index.py changed --base main --strict
  exit: 0
  output: 'changed against origin/main (507ee84): 214 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
- command: uv run python scripts/components_index.py changed --base 42707b102cde41fa46ce76fa8d47142f3eae96b8 --strict
  exit: 0
  output: 'changed against 42707b102cde41fa46ce76fa8d47142f3eae96b8 (42707b1): 169 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
- command: uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py "$BASE"
  exit: 0
  output: "Ruff base=116 candidate=116 added=0\nlinks base=8 candidate=8 added=0"
- command: uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py --self-test
  exit: 0
  output: D7 controls passed
- command: claude --print --safe-mode --model glm-5.3 --permission-mode plan --output-format text --no-session-persistence --tools "" < p4r1/brief.txt
  exit: 143
  output: Owner stopped GLM before a verdict. No opinion counted.
- command: agy --model gemini-4-carbon-high --mode plan --sandbox --settings '{"permissions":{"deny":["command(*)"]}}' --disable-slash-commands --input-format stream-json --output-format stream-json --print-timeout 900s --print '' < p4r1/request.ndjson
  exit: 0
- command: agy --model gemini-4-carbon-high --mode plan --sandbox --settings '{"permissions":{"deny":["command(*)"]}}' --input-format stream-json --output-format stream-json --print-timeout 2100s --print '' < p4r2/request.ndjson
  exit: 0
- command: coders check --base 42707b102cde41fa46ce76fa8d47142f3eae96b8 --pending <message>
  exit: 0
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Separate owner selection
  reason: Focused gates cover the changed contracts. Historical replays and exhaustive scans remain separate.
evidence:
- path: .gnd-planning/milestones/questions-feedback/notes/questions-feedback-plan.md
  sha256: f035c5f1a518167c78287ea9f8ebd4335ef10872a5426f906fcb65af26d2d37a
- path: .gnd-planning/milestones/questions-feedback/notes/plan-amendment-1.md
  sha256: 4c0dec6f02ca4ce424b3b19730e025fb6074715b7d485918148ff238f4931641
- path: .gnd-planning/milestones/questions-feedback/notes/phase-4-spec.md
  sha256: b8532552bc7333991207ee48b996c4fe6a1c3076c52ca643ba80c81b5b2dc399
- path: .gnd-planning/milestones/questions-feedback/notes/phase-4-ruling.md
  sha256: 80ab0e31c265dd80a339ab6ce85b56f012a7f7c2a8b81cd4b4a587a73a410c5a
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-4-r1/FINDINGS.md
  sha256: 860e4e68ce284a437deccb845d999fd1d30f851567ca7dab782290f607670e97
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-4-r1/brief.json
  sha256: 8ea5577bd62f280dc1a4bfef95956dc4690cf57991fbe428f660e9b92199e6d1
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-4-r1/review.md
  sha256: d15dfa5848f7ff0c437640caca07567ffa7a46738f6be0842196d7f1632d161f
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-4-r2/FINDINGS.md
  sha256: 3d9b9987bb920e6a6454bc6c89838f17cf531b59a393ebf35cad1580503680c8
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-4-r2/brief.json
  sha256: a778c4a35280ed6ebc8192e6ac31f92987f06e7386ae5a5dae801943f3e2c295
- path: .gnd-planning/milestones/questions-feedback/notes/reviews/phase-4-r2/review.md
  sha256: 3a0981c71ea128f5f58dd26c33795fbcd4a4b36cb630e72f0976c7697ab82320
- path: AGENTS.md
  sha256: 2390f549bbaf173addaef0860f4a11988008bfddc4853991dec6edd4c65d7b69
- path: dev/components/COMPONENTS.md
  sha256: ca09c1ca1261b650ce20f9ba668e348ffda104c88942a91f8b2662d4e5820470
- path: dev/components/graph.md
  sha256: 29826b072b5bbaf494df9d52608a157feac29ced8838e1535bce27dedb117646
- path: dev/components/modules/_root.md
  sha256: 28a7dbd0a07bf53403ff0a1f6fa06da1323d2a0329a65753f362d5f7d4d7ec41
- path: dev/components/modules/commands.md
  sha256: 637d109faab51018ec22749257955dad4b13d04f6646611e98a7a993c63ca790
- path: docs/agents/index.md
  sha256: c2e86a171168a824b0475ca38bf7c6339d454a8603fd6b31a02db9a4b9326825
- path: docs/agents/skill-migration.md
  sha256: f5c94bf8f65516e394d99c72d2bdde6e3e14f7b61c8e041c898513882200b3e6
- path: docs/reference/disclosure.md
  sha256: 54138348c414ede21acd25066abf969770cdd008313236ef153aa0658285ec7c
- path: docs/reference/formats.md
  sha256: 3b0a01aa4cf8713e91c3cf01fed63410cb439f7471a8f3fe16bdf1f844ee84bc
- path: docs/release-notes.md
  sha256: d9a60fe2b02af84b52534b30306f3faa1d81894f09cde468286c189078f3c4ed
- path: src/gnd/api.py
  sha256: f2d59294c7005aa10387f7a30894b738fd465b14278dad3186ca74ad1f6b012d
- path: src/gnd/cli.py
  sha256: 724dfa2d24afa62fb833586d7995cbc87949b843468f76c25dec2cb66f7764b6
- path: src/gnd/commands/checking.py
  sha256: 16e3bfedda4d8ee49ad3bfefead29829fa47ae0c0c53ecbbf6df32f90fe9a9de
- path: src/gnd/disclosure.py
  sha256: 3d16ee63af4fe6a1fdff89cf4af6f1079e19743cb90e0af01fa98b2b7143662f
- path: src/gnd/extension_selection.py
  sha256: ddb723685eff9ec2a04570d8eef9bcaa58f12430f5568424487663de1e016732
- path: src/gnd/needs.py
  sha256: d29fc3704b6e7655c38ec58a6dd89e5a01fa679241bd3733bd21d7bc926b1519
- path: src/gnd/question_binding.py
  sha256: 62c73e3bc7bf8220e394f1300f4b38f5075c6670f6a0bf06259558705361921f
- path: src/gnd/question_inputs.py
  sha256: 180c1909eed13b1de8564fd2f232a6291dfadcab4de10abbe3037a1f5e5d476f
- path: src/gnd/question_values.py
  sha256: 2aec43ed327cd70952773040df741d0af1ce1f0183287592f32afc7b7622cb7e
- path: src/gnd/questionrules.py
  sha256: 65572669be1b25e693bd9c6536f0771d2afc8b63d4f6a1c29b3c34e17a6c1bdb
- path: src/gnd/skills/gnd-orm-core/SKILL.md
  sha256: adf5bc64c817c24982445a3fdb383678b41b8d26368e076a977ba06239dfd14f
- path: src/gnd/skills/gnd-question-rules/SKILL.md
  sha256: 68ed0b3433b59be5d83d05db4f8bffc6d4db8cfd7ef6655ff79463a7eeb42a69
- path: src/gnd/skills/gnd-question-rules/examples/hires.pop.json
  sha256: f3202a10957261262c163a9cb9587482496ca7165d6ef8ffb4530fb13abc5443
- path: src/gnd/skills/gnd-question-rules/examples/model.orm.yaml
  sha256: 4db857825b15f83eea43f8044d05c3235157b68a5333097897b11025029023dd
- path: src/gnd/skills/gnd-question-rules/examples/questions.cases.yaml
  sha256: 82fa701fedca49d19b9d003ab5083d9e385eef8988646d9730c982a8ff11c3b0
- path: src/gnd/skills/gnd-question-rules/examples/questions.rules.yaml
  sha256: 4c0e15d2b2a0678b997771242445c288e30eede243750add42a08bd66b035747
- path: src/gnd/skills/gnd-question-rules/references/rules-format.md
  sha256: ca2895362d95dc73a8064fade96e424a3f69062d2c92349b0aebef12f3e916d9
- path: src/gnd/skills/gnd-question-spec/SKILL.md
  sha256: f6934e1ee71627a902ceb0c208526f9d5d68c558d26ca628abef11c0f67c19ee
- path: src/gnd/skills/gnd/SKILL.md
  sha256: 2ba47f297bc54ebc035fc78815d7c6c7c620f5256f8122147b4c1a54a35e0bce
- path: tests/fixtures/ontology-from-questions/regression/rules/questions.rules.json
  sha256: e6bee611a817977c1766b3f9dc6b479bbfc8be759451d4e6a6e4f2d95b6148c0
- path: tests/fixtures/questions-feedback/phase-4/dynamic-query-successor.json
  sha256: 207fa3788ef2c6e585f5303fa4bdcff7877709a0a4ad19195be48d02a3109f65
- path: tests/fixtures/questions-feedback/phase-4/query-successor.json
  sha256: 1d8f1b66c066acd8b7135da0059d4199fc7f2d5f7fa4e0db23f5efb15aba0f85
- path: tests/support/oq_rules.py
  sha256: daa706b094d33f0b6cda93767102b535cbcbf9df928385f4d22b24fbee3aa6f6
- path: tests/support/pyrel_application_successors.py
  sha256: 33f665a88852f7877929c62672338270d25f43dcb9ecebd9d9d8496863ffb7c6
- path: tests/test_disclosure_mode.py
  sha256: 4967febc622e989babb825839c010018ed501b0430c9bad4227bca343b7aa5a3
- path: tests/test_doctor_uninstall.py
  sha256: 5ae7ea32d9babb9fd39143387ee42956a30096ed9106c82f03ac988c69067f76
- path: tests/test_oq2d_rule_forms.py
  sha256: b67605a3b817220e921a4cd214389c3908738e0608c8ef1fad5e80ca5880d3b4
- path: tests/test_oq4a_question_rules.py
  sha256: 3874c0a45a4af5bd6aaa7403165f1e49762811bd1c3236a4e69edc3e90c31ab6
- path: tests/test_packaged_skills.py
  sha256: a89968e6f803991d09de997ee345ee9f5b9cf4f9820ee846415065d1a9759e4e
- path: tests/test_rf1_cli_pins.py
  sha256: 3e18948c47a6f52b0a2b84f3e86d2c42af011b672347eb8e3733f2c8d467de19
- path: tests/test_rf5_commands.py
  sha256: 1846dbbc1999b946b1a4d19b15df3417bdc2a139acc38df351562bba2720fe4e
- path: tools/gnd_entrypoints.json
  sha256: 349755677dce0a40a16faba2eb66ceee5ab08dac87e9eca7747cfc5fc19e8697
- path: tools/gnd_layers.json
  sha256: 49a1d82e7f4c2bb66abbda9833c72047c9dc3d31909b9dd28889a66a9f3a001e
---
# Phase 4 · question rules and cases

The [spec](notes/phase-4-spec.md) and [ruling](notes/phase-4-ruling.md)
cover T1–T7. The owner accepted manual staged checks for the missing hook.
Reachability is disabled. Measured entry and completion checks passed.

## Outcomes

Before the command existed, the four correct and four incorrect claims
were already distinguished by the evaluator. CLI cases returned 64 and the
library import failed. Coverage includes hidden computation, external keys,
type comparisons, row shapes, reordered and isolated set inputs, reference
ownership, malformed data, unavailable and protected projections and
structure before evaluation. The regression corpus passes 18 cases over 14
questions on repaired facts and all six packaged example cases pass.
Nine additional questions needed the computed classification. Q14 requires
the parent join. Preserve the 15 existing needs and the answer key. No
evaluator grammar change. Acceptance of both views remains a P5 obligation.

The first installer attempt in the controller sandbox exited 74 and doctor
exited 11. From this worktree the coordinator ran
`uv run gnd install --symlink --project --force` and
`uv run gnd doctor --project` with exit 0. Both roots had 36 current skills.
The two Git inventory assertions passed after staging the generated links.
Both link blobs are f42808a4 (relative to the packaged skill). Their bytes
are in the reviewed patch, separate from the regular-file hashes.
The offline wheel contained 111 pinned skill files. The local uv 0.12.19
build emitted a compatibility warning for uv-build below 0.11.0.
Both marketplace manifests use the skills directory.

The inherited raw structure failure under 002 is

```text
FAILED tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap
```

P2-Q1. The 128 MiB limit charges repeated input and reference reads.
125 evaluations with a 1 MiB reference ran. 128 plus population bytes
exceeded the cap and were refused before evaluation. The separate evaluation
limit admitted 256 groups and refused 257. Measured times for these paired
controls were 6.51 and 2.49 seconds. The joint extension test took 1.56 s.
The first full implementation timing run exited 0.

```text
uv run pytest -q tests/test_oq4a_question_rules.py -k 'limit or budget or 256 or work' --durations=12 --tb=short
9 passed, 84 deselected in 16.29s
```

## Review and refactoring

[Gemini round one](notes/reviews/phase-4-r1/FINDINGS.md) gives dispositions.
On December 15 the owner directed “kill it, use gemini instead”.
The coordinator stopped only the GLM review of this patch (143, no
opinion). Gemini through agy replaces GLM for the phase diff review
under this delegation. The full close panel still applies. No product
or test change accompanied this switch. Two local invocation errors
preceded submission. Only a completed review counts. Reconstruct agy
stdin as one JSON line with event user and message.content equal to
the joined lines of the brief. The initial agy invocation disabled
slash-command expansion, which agy reported disables plan mode.
Shell denial and sandbox flags remained set.
Refactoring review executed. The API and cases share extension selection,
and needs shares the temporary binding helper. The checker remains the
evaluator. Applicability and partial checking serve separate contracts.
Reuse population loading and bounded reads. Snapshot ordering, artifact
directory reads and the stream guard do not subsume typed identity,
population binding or command exit mapping.

[Repair review and convergence](notes/reviews/phase-4-r2/FINDINGS.md)
records five dispositions. One independent reviewer read the runtime
changes. The first response was cut short and the second reported input
truncation. The final one-line budget move and its regression were
verified locally, with no further opinion. The earlier 590 direct and
1793 affected, then 598 direct and 1801 affected, were superseded by
the final runs above. No approval by Gemini is claimed.

Final sizes in lines are +933/−112 product and maps, +1434/−9 tests,
+2792 fixtures including successors, +415/−2 documentation, examples
and links, +297/−88 generated catalog. Workflow records are separate.

## Open questions

P4-Q1. The existing evaluator can join wire identities differently from
the typed comparison of final answers. Set cases maintain standalone
semantics even for derived-only spellings. A tagged decimal literal
did not join in either mode. Core evaluator maintenance owns further
investigation before changing join semantics. No blanket coercion.
P4-Q2. Use the full integrated checks and close panel to assess the
remaining risk from the limited review coverage. Keep the inherited
lint, scaffold and build compatibility issues with release maintenance.
