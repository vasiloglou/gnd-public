---
milestone: numeric-join-discovery
station: phase-NJ1
scope: phase-NJ1
skill: repository development
date: 2026-11-29
gates:
  - command: .venv/bin/python -m pytest -q tests/test_numeric_join_baseline.py tests/test_discover_numeric_join.py tests/test_discover.py tests/test_discover_guarded_join.py .gnd-planning/milestones/numeric-join-discovery/evidence/r9 .gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/test_close_repairs.py .gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/test_shipping_scorer.py
    exit: 0
    output: "255 passed in 64.32s (0:01:04)"
  - command: .venv/bin/ruff check .gnd-planning/milestones/numeric-join-discovery/evidence/r9 src/gnd/discover/{numeric_join,numeric_search,service,output}.py src/gnd/commands/discover.py tests/test_discover_numeric_join.py
    exit: 0
    output: All checks passed!
  - command: python3 scripts/components_index.py changed --base dc55aaa1 --strict
    exit: 0
    output: "changed against dc55aaa1 (dc55aaa): 13 file(s) differ; 0 to fix, 0 warning(s), 3 to reread"
    note: Isolated phase-only tree using --root. Output, service and command entries still describe these interfaces.
slow_cadence: Broad optional lanes require separate selection.
evidence:
  - path: .gnd-planning/milestones/numeric-join-discovery/evidence/r9/numeric_certificate.py
    sha256: 5d34b3391919e047baad53f8c880c89489eaab27f6483bc9d652e15a8357459d
  - path: .gnd-planning/milestones/numeric-join-discovery/evidence/r9/release_gate.py
    sha256: 4cd881e4e7d4b268925322f6408a471007d0cdc111fd030f5e39e7cf9a8afa59
  - path: .gnd-planning/milestones/numeric-join-discovery/evidence/r9/test_numeric_certificate.py
    sha256: c8f01a1f96f65bccd3c35410ca64f52a38134758fe1b9f6f387964b3e31301d4
  - path: .gnd-planning/milestones/numeric-join-discovery/evidence/r9/test_release_gate.py
    sha256: 89d1f523cdc08cf67d7a76f281c96faba95090a9c5d2b8ec1d391ac6a92c71b8
  - path: .gnd-planning/milestones/numeric-join-discovery/notes/reviews/nj1-r9/claude.md
    sha256: 3660650bd25b150c0b08fdfa96fa19deb188a1c31ca2f1ea76c934fb7ac1dc4c
  - path: .gnd-planning/milestones/numeric-join-discovery/notes/reviews/nj1-r9/disposition.md
    sha256: b825f14fdf97423740facfd7e1bc1c3fff978948a7f75ec77b37511c230df911
  - path: src/gnd/discover/numeric_join.py
    sha256: c70f4afd26597c33622471409236e62d069f00adfb1293ecf9544ad5f645c63a
  - path: src/gnd/discover/numeric_search.py
    sha256: ceef5e0064b2a0018936f49ffb1603fb047b8263c40e8c71ca7ed681547d4b3a
  - path: tests/test_discover_numeric_join.py
    sha256: 7810c42b3b7a02056dc2e3c84389fbd8c9e001a7bb98d8f8689d8cc017124bb2
  - path: tests/test_numeric_join_baseline.py
    sha256: 7ee25c83129c19a90b6e7c7a4b444bac1262e3882ab826d21db90a746fcf8b19
  - path: .gnd-planning/milestones/numeric-join-discovery/notes/nj1-development/conditional-fee.json
    sha256: 3435c30474564dceb05272bfcee507049d792c00b3947de61b7f35f20a9d2cd4
---

# NJ1 development result

The opt-in command proposes direct and sparse keyed rules through the ordinary checker. Given crossed invoice and shipment facts it generates a conditional-fee hypothesis with two legal predicate choices and a bounded unknown amount. A distinct development case keeps both confounded guard choices. The numeric grader detects a missing fifth predictor and a one-cent violation on the wrong key. It checks discovery support, original source pairs, normalized rules and replay. The separate registered approval, draw, reservation, immutable observations and recovery controls were exercised only on temporary development stores.

Two 12-predictor, 10,000-key development controls ran through the public command. C1 returned complete no-fit. C2 returned coefficients `[0,-1,1,0,0,0,0,1,0,-1,0,0]`. Both reported 10,000 keys and exited 0 within the invocation timeout. This was a development feasibility check. Timing is descriptive.

## Independent review and boundary

One signed-in Claude Code reviewer evaluated the scoped NJ1 diff and tests on stdin. Its [findings and dispositions](notes/reviews/nj1-r9/disposition.md) led to the outstanding-reservation check, separate signoff verification, template disclosure repair and reference-oracle fixes. The reviewer could read only the submitted diff. The final repairs have local regression evidence. The four-seat plan gate concerns different bytes. NJ2 owns both solver integrations, the supervisor and the feature oracle. NJ3 and NJ4 own blind and installed verification. The current development record releases no distribution.

## Refactoring review

None needed beyond the phase implementation. The discovery service already owns model validation, budgets and checker admission. Both the numeric family and other families use those operations. The independent reference reads ordinary facts and proposals separately from production search so that a shared join error can be detected.

## Open questions

Before NJ3 an independent custodian must control the release database, exposure inventory, approval record and post-freeze draw. The approval in the NJ1 test store is synthetic. The latest main branch has the installed discovery recipe, so the integrated freeze must use a clean PR candidate containing that recipe and the new code.
