# Phase 1 decision

December 23, 2026. Authority: `auto=true` ([intake](auto-intake.md)).

Delegated (auto=true) approved the spec, its size limits and its two parts on these bytes. Plan questions Q1 to Q4 and Q6 keep their cautious answers.

- **Part 1a may start** when token capture is armed for phase 1.
- **Part 1b may not start** until milestone 21's evaluator and a public list of rules and operations are on this branch. If either differs from contract r4 where the gate reads it, this ruling is amended first.
- Part 1a closes nothing. C1 and C2a stay open, and no text may say that the gate works.

Implementability, checked on this revision:

| Point | Observed |
|---|---|
| One winner per journal position | 40 two-process races on `publish_leaf_atomic`: one writer each time, mode 0600, no file left behind |
| A lock two gate objects in one process respect | `flock` on two descriptors: the second is refused |
| Mandatory entries of the state walk | `src/gnd/transition.py` lists eight kinds; `create-freshness` and `retract-target` are always mandatory failures |
| Calls into milestone 21's modules | Not available here. Part 1a raises an error in their place |

The panel read spec r5 beside the plan, not r6.

## Bound inputs (SHA-256)

    d565ff5699a65fe3685108448e5bcedd07bcbcddd7492a70e6f6dbcf3fc27f01  runtime-monitor-plan.md
    26d4e03f6f130fdd856e0104cbb74b778f532d0cb1500b17fe37ed046ee7b604  phase-1-spec.md
    70ebba83f1a35c24432803107abef6de7868903c7fbe97afb82759a8bc7fe1df  inputs/trace-interface-r4.md
    04b58c114324c9976ee82c0c14d1f6d4f7a870b8978c09df7761307b0ab3ab13  tests/fixtures/runtime_gate/scenarios.json

## Amendment for part 1b

December 23, 2026. Delegated (auto=true) approved the [part 1b amendment](phase-1b-amendment.md) on the bytes below, after the connection was already committed. That order broke this ruling and is recorded there. The owner approved the new size limit, and a review by a fresh Claude session, on December 23, 2026.

    4874d9d49f4ff944351de162a16617bf564e0d802dcf8d4b6f21c4ec2cc9e44e  phase-1b-amendment.md
    6c49ce81e353e5786d89b836941c8399b4d1ca498edcc2322e8189b9291ef310  ../../trace-audit/notes/trace-interface.md

Ruled again when the measured limits were added on December 23, and on December 24, 2026 after the independent review, the panel, and the merge of contract r10 (no verdict changed). The hashes are those of the last bytes.
