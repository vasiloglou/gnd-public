---
milestone: souffle-derivations
station: phase-1
scope: phase-1
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-16
gates:
  - command: "uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short"
    exit: 0
    output: "85 passed, 62 deselected in 54.64s"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 10.64s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "493 passed, 63 deselected in 133.46s (0:02:13)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "940 passed, 2 deselected in 258.59s (0:04:18)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against origin/main (b6a9f88): 35 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base c8e0650d9ed4fb6c69d663594d62b9ecaec0ac7a --strict"
    exit: 0
    output: "changed against c8e0650d9ed4fb6c69d663594d62b9ecaec0ac7a (c8e0650): 21 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short"
    exit: 0
    output: "3 passed, 24 deselected in 1.24s"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
    output: "204 passed, 1 deselected in 93.17s (0:01:33)"
  - command: "uv run pytest -q tests/test_souffle_derivations.py::test_first_query --tb=short"
    exit: 0
    output: "1 passed in 0.78s"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: 36db7e57bef2ff8df4f6e8377894f5c34f49e435c41d9c879bfd99902c0c614e
  - path: dev/components/graph.md
    sha256: d4065b4070074ae201688a5cba681863e636be733c17aa73768814bd207651f3
  - path: dev/components/modules/_root.md
    sha256: 245a8ac148f9a2741efb6999934dca2d20d0623366dc1c2b473976729a96d44f
  - path: dev/components/modules/export.md
    sha256: 929da3f21894d445ed7c326e5f8a46a9ebc960a3ea1d966b882b433020718520
  - path: docs/reference/souffle-derivations.md
    sha256: 832882934c7fad915b3dbbced354ac0ccff0c6c590c6e04c5278fa356ed1140e
  - path: src/gnd/derivation_backend_souffle.py
    sha256: 57f0534055c5458c2f014f4a9912b7fee304c1b06945482b4fc5fff66a70d354
  - path: src/gnd/export/souffle_runtime.py
    sha256: 61069893eaa70f22ec1b4c3c0c57063d9c9aa00446423976c290d2b1818871b4
  - path: tests/fixtures/derivation_backends/souffle/phase-1/dynamic-query-successor.json
    sha256: 5cb7ba5e44f60871dccb5f4c76d53dbb0a689f59fcd20e3debef80295bbfacfb
  - path: tests/fixtures/derivation_backends/souffle/phase-1/query-successor.json
    sha256: ba5ec43e056eb733a40f2c527d58abe15890fccc8d7ad4bf8b2c45ad9bfb7705
  - path: tests/support/pyrel_application_successors.py
    sha256: bf337b530fdc11fac3ea82eb6769559e60354bf47072738091b1d8e827c2a0ff
  - path: tests/test_development_scaffold.py
    sha256: cff15e6cb064d62bcc54ee78f50b9a5c59f21ddbf8fbe54a2d649b8955ff68ae
  - path: tests/test_souffle_derivations.py
    sha256: 3574ec5ed7e7f3954893329cef3d79873378963bd31824cad7b78aa1ac9b1332
  - path: tools/gnd_layers.json
    sha256: 8de5c04795c6b323d711ccda74925075bef14be0c37bffbf732b02c5efeed655
  - path: .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md
    sha256: d50553431157f9a78df782716a92c38dfaa69312f9c13425a47868ce70ff3c33
  - path: .gnd-planning/milestones/souffle-derivations/notes/phase-1-gate.md
    sha256: 2a44889443d55c593310e0800d0777defd1620a023fa724091ff96c030c21ec6
  - path: .gnd-planning/milestones/souffle-derivations/notes/phase-1-spec.md
    sha256: c83b61aef2dd79b8e318b9dd1c7d403880372c694f4a11ed1dc8e3b582ef8260
  - path: .gnd-planning/milestones/souffle-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-1/additional.txt
    sha256: 1bd1702c111663bb5d0b5085a73ffdb07caeb9cd9725cced1a88c2176096ece0
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-1/affected.txt
    sha256: ce7342894367e4f4113da2fc71840bd4440ea0aa90688dd5aa3a0ae057991507
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-1/base.txt
    sha256: 6545b522e76aaabd8d1f725f7978f7131a55a18f9155e0390da9222678c82aa2
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-1/catalog.txt
    sha256: 09a875005ed0505904b50f6b888711e8e0e4aa166f2bde59637d4263743be207
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-1/consumers.txt
    sha256: 353fd88963690c29c5529f2bbac2df6952f470f5ad7846652711416cdeb5c588
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-1/core.txt
    sha256: fedceb118a93f8e9bed4f5b262246c28f6bfdace0d13713f5045fa2fb6554486
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-1/cost.json
    sha256: 4692b6f240c3095cc71c37f8e7c52f5b4b77ae34c2d588226b5d9fcbbed22ee2
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-1/direct.txt
    sha256: 77e86dd0b8a648de246dfcce4c284bdd535a49494447d03e9aa240d56309acc3
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-1/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-1/guards.txt
    sha256: 535d2d70b2d1bdba394292ca3fe1663c7e4493a0bab94947b1a3acb989c6e5bb
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-1/native.txt
    sha256: 1cd70e305fee1573cb09144ee695df9c8961783258487d99b2d524fdf74512f5
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-1/verification.json
    sha256: 3cfe47e22c094105c917b6c5ff47e29b9d741ac35b6fddcb34875db11a8e3495
  - path: .gnd-planning/milestones/souffle-derivations/notes/phase-1-refactoring.md
    sha256: 6acd15f9116f498ba606e8448253afe31cbf58519c81fb397e35c92a9fdfcb1a
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-1-r1/BRIEF.md
    sha256: 8e6a59d1095775f254fc545224cc459d0b45e7637538010c0a8bc0548802e302
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-1-r1/FINDINGS.md
    sha256: ea8a9368bd97be0b9fc03c165ba8bf53d348c5eb62c1f2d782daaa51315f5190
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-1-r1/brief.json
    sha256: 2abe3b969bea75ea89e5668236e9d9b6faa60e03e81640f00f41ff2632c55585
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-1-r1/diff.patch.gz
    sha256: 74c423e48c681a6d441a352671673d33beb15e92ff500f6481162911e358249a
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-1-r1/review.md
    sha256: bb39d69e89cf59f3a9c40bee23d90c742fa6485c3568ed2342ab25b12cd16d3d
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-1-r1/run.json
    sha256: 6ba1ed42d40e4c399fee7652eabac30d368793c73cd47e8aba90a47108a7e363
---

# Phase 1 · Verified whole-model Soufflé execution

Apply [plan decision](001-plan-gate.md), [spec](notes/phase-1-spec.md), [phase decision](notes/phase-1-gate.md) and [refactoring review](notes/phase-1-refactoring.md). C1 is a private implementation. Keep #443 open.

The isolated 64-bit Soufflé 2.5 binary ran all three native cases. The complete-closure tests exercise a join, cycle, grouped count, negation, an empty result and the Integer boundary. The private adapter verifies the original inputs and refuses a rehashed substitution. The public name remains reserved. Selective projection and the workload fit ledger belong to C2.

The original CLI check compared bytes to text. Encoding the independently rendered expected JSON to UTF-8 preserves exact final newline comparisons and lets the substitution test proceed. Additional controls cover wrong roles, exact resource and emission boundaries, customer output, cleanup under SIGTERM and expiry after verification. A copied count previously widened unrelated Integer roles to the global cap. The repaired estimate uses the supplying relation bound and retains conservative work refusal. Ruff organized a test import.

One reviewer is one reviewer. [GLM-5.4 review](notes/reviews/phase-1-r1/review.md) covers the pre-repair patch. See the [ledger](notes/reviews/phase-1-r1/FINDINGS.md) for separate reproduction and decisions. Retain the exact patch compressed with gzip. Later edits carry no review opinion. The shared #27 scaffold repair binds the unchanged close packet to the original records' common directory.

## Controller reconciliation

The interrupted first implementation retains a charged gap. Audited files, worktree, branch and reservations before the owner-authorized recovery. The installed controller checked live entries and completed usage without trace issues. Observation counts were 52 for recovery and 19 for repair. Manual staged checks apply under the phase exception. Only the exact approved 116-finding Ruff output is accepted.


## Added lines

The source and test rows share a combined 1,800 line estimate for phase 1. Individual ratios use this shared denominator. Inventory and fixtures are listed separately. The base was `581cde3218d6252f4c5c07aa8663f34a2af9d9db` and the tested candidate was `6c22221769a06083ede9c33598d48b9b56cc1c20`. The original and applicable spec digest was `c83b61aef2dd79b8e318b9dd1c7d403880372c694f4a11ed1dc8e3b582ef8260`. The ruling digest was `2a44889443d55c593310e0800d0777defd1620a023fa724091ff96c030c21ec6`. [Paths and counts](evidence/phase-1/cost.json) use Git numstat with rename detection. The planning link was unavailable to the status reader. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 0–1800 | 412 | 0.23 |
| tests | 0–1800 | 778 | 0.43 |
| fixtures | separate | 161 | n/a |
| generated | 0–0 | 52 | undefined |

## Verification


    $ uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short
    85 passed, 62 deselected in 54.64s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 10.64s
    exit 0

    $ uv run python scripts/test_affected.py
    493 passed, 63 deselected in 133.46s (0:02:13)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 258.59s (0:04:18)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against origin/main (b6a9f88): 35 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base c8e0650d9ed4fb6c69d663594d62b9ecaec0ac7a --strict
    changed against c8e0650d9ed4fb6c69d663594d62b9ecaec0ac7a (c8e0650): 21 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short
    3 passed, 24 deselected in 1.24s
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 93.17s (0:01:33)
    exit 0

    $ uv run pytest -q tests/test_souffle_derivations.py::test_first_query --tb=short
    1 passed in 0.78s
    exit 0

## Open questions


C2 owns the full capability matrix and benchmark. Four valid reviews remain mandatory at close.
