---
milestone: trace-policy-coverage
station: flown-ruling
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
scope: flown-ruling
date: 2026-12-23
gates:
  - command: "ruling: owner decided the flown-flight question carried by 006-cabin-ruling.md"
    exit: n/a -- ruling
  - command: "uv run pytest -q tests/test_trace_policy_baseline.py tests/test_trace_policy_inventory.py --tb=short"
    exit: 0
  - command: "uv run python tools/run_tutorials.py --group tool-policy"
    exit: 0
  - command: "uv run pytest -q tests/test_development_scaffold.py --tb=short"
    exit: 0
  - command: "python3.13 scripts/components_index.py changed --base c9d6507e --strict"
    exit: 0
evidence:
  - path: .gnd-planning/milestones/trace-policy-coverage/006-cabin-ruling.md
    sha256: 0b93d7a75732c174ee1672b2902d5a318fb90bfa1db75bdd48bc7fe2a3e59523
  - path: .gnd-planning/milestones/trace-policy-coverage/evidence/ruling-2/gates.txt
    sha256: 60bade79e7817ece876d09a21dd8d24acb5adc7769501e464f09980b10cf2ec9
  - path: .gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/observed.json
    sha256: ce53fd8bd4adfe1842b81a159e42d2b70e4c4ddfa293370b1589136df99bd7d6
  - path: tests/fixtures/trace_policy/cases.json
    sha256: eb8f77cbd901698add29b8d6403b4bd445c385ddce772233565957a74972d2a9
  - path: tests/test_trace_policy_baseline.py
    sha256: 4b8353bcc814ce253fd8c4cd2607e7b3ce00ab81baf7975047fe32e2a6ffd74b
  - path: docs/how-to/check-tool-call-policies.md
    sha256: d3239b38729d2ab43318bc7e3d4b34e05c21b3a0a63708b2911126cba42b38ba
---

# Claim

The owner answered the last open policy question. The rules already followed that reading, so no rule and no verdict changed.

## Gate output (verbatim)

Owner, December 23, 2026, in this session. Asked "Does a flown flight still block cancelling after it was replaced in the booking?", the owner wrote:

> Yes, it blocks

    Gate output on the tree of this commit

    $ uv run pytest -q tests/test_trace_policy_baseline.py tests/test_trace_policy_inventory.py --tb=short
    90 passed in 26.12s
    exit 0

    $ uv run python tools/run_tutorials.py --group tool-policy
    8 tutorial blocks passed
    exit 0

    $ uv run pytest -q tests/test_development_scaffold.py --tb=short
    156 passed, 1 deselected in 43.03s
    exit 0

    $ python3.13 scripts/components_index.py changed --base c9d6507e --strict
    changed against c9d6507e (c9d6507): 76 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0


## What changed

- Case `policy_flown_then_replaced` is no longer marked `open-question`. Its expected verdicts are the same.
- The guide says that our cases read the policy this way.

## Boundary -- what this result did NOT establish

- This decides how our cases read the policy, not what its authors meant.
- No reviewer has read the changes made after the close panel: `102ca91b`, the cabin ruling and this one.

## Open questions

- None.

## Refactoring review

None needed. One label and one sentence changed.
