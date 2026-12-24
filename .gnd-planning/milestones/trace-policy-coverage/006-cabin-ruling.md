---
milestone: trace-policy-coverage
station: cabin-ruling
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
scope: cabin-ruling
date: 2026-12-23
gates:
  - command: "ruling: owner decided the cabin question carried by 005-milestone-close.md"
    exit: n/a -- ruling
  - command: "uv run pytest -q tests/test_trace_policy_baseline.py tests/test_trace_policy_inventory.py --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_documentation_tutorials.py tests/test_release_docs.py --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_development_scaffold.py tests/test_packaged_skills.py --tb=short"
    exit: 0
  - command: "uv run python scripts/test_affected.py --base c9d6507e"
    exit: 0
  - command: "python3.13 scripts/components_index.py changed --base c9d6507e --strict"
    exit: 0
  - command: "uv run ruff check"
    exit: 1
evidence:
  - path: .gnd-planning/milestones/trace-policy-coverage/005-milestone-close.md
    sha256: 8eaf7aba043ffca1af0b3d701e2f5c8be3ef3c7f69cda6fef0bc57e4e0b6711e
  - path: .gnd-planning/milestones/trace-policy-coverage/evidence/ruling/gates.txt
    sha256: 523ea09995b0a70cf41bd69839a428913653b0646b682c753d4c3a3652d5ca73
  - path: .gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/observed.json
    sha256: b59308aa732b2ea5d2e7e1ac0c28c36a45381c267353b427d6c4d934ced01f99
  - path: .gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/build_model.py
    sha256: c65eeddf210393dc8d68084a9157035bc18c7546b473c5120014b0e1476486f4
  - path: tests/fixtures/trace_policy/model.orm.json
    sha256: 54d43fb5b4cceb7797a962d6f90b6e849cdbfcf6a2340cb7c2005f354bdb7797
  - path: tests/fixtures/trace_policy/cases.json
    sha256: feb4a9ed538dbe20d81d20e2849561bdda5ae67761fae254e803ebca392ba015
  - path: tests/test_trace_policy_baseline.py
    sha256: 540aa0671bd67f709377c1e0bfcc4ed2e8264c5a7f6f2592bc416024ca16c511
  - path: docs/how-to/check-tool-call-policies.md
    sha256: 6b8349b8a44584d423671ac24bd5c1a239ec37e1989ada65bef8d9d81b167d3a
---

# Claim

The owner answered the open cabin question, and the policy cases follow the answer. The baseline test exited 0 with 78 of 78 expected sets matching.

## Gate output (verbatim)

Owner, December 23, 2026, in this session. Asked whether the original or the current cabin decides when a customer upgrades and then cancels, the owner wrote:

> Original cabin

    Gate output at commit 84e5a64b

    $ uv run pytest -q tests/test_trace_policy_baseline.py tests/test_trace_policy_inventory.py --tb=short
    90 passed in 34.28s
    exit 0

    $ uv run pytest -q tests/test_documentation_tutorials.py tests/test_release_docs.py --tb=short
    113 passed in 184.01s (0:03:04)
    exit 0

    $ uv run pytest -q tests/test_development_scaffold.py tests/test_packaged_skills.py --tb=short
    215 passed, 1 deselected in 73.40s (0:01:13)
    exit 0

    $ uv run python scripts/test_affected.py --base c9d6507e
    301 passed in 47.39s
    exit 0

    $ python3.13 scripts/components_index.py changed --base c9d6507e --strict
    changed against c9d6507e (c9d6507): 74 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ uv run ruff check
    Found 116 errors.
    exit 1


`ruff check` exited 1 with the count of findings `origin/main` has.

## What changed

| Item | Before | Now |
|---|---|---|
| `covered_eligibility` | cabin of the latest lookup | cabin as booked, from the new fact `booked_cabin` |
| H02, original cabin | open question | the answer: the policy denies. Printed A02 allows, so the gap is `formula-weaker` |
| H02, current cabin | open question | kept as `reading-not-chosen`, still compared with the readers' label |
| `policy_downgraded` | denied | allowed: booked in business |
| `policy_upgraded` | -- | new case, denied |

The printed rule `a02` is unchanged, because it states what the paper prints. The frozen histories, labels and ledger are unchanged; both readers had recorded both readings.

This replaces two statements in [005](005-milestone-close.md): the first row of its open-questions sweep, and the boundary line saying eligibility uses the cabin of the latest lookup.

## Boundary -- what this result did NOT establish

- This decides how our cases read the policy. It does not say what the policy's authors meant, and the guide tells readers to ask.
- No reviewer has read this change or the repairs in `102ca91b`.
- H02 still has no place in an accuracy figure for the readers, who called it ambiguous.

## Open questions

- Does a "no" about flights that were later replaced still block a cancellation? Owner's decision. The rules use the cautious reading: it blocks.

## Refactoring review

None needed. One rule and its cases changed.
