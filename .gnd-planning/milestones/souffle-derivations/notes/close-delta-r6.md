# Changes since round five

The approved plan is unchanged. [Phase 3](phase-3-spec.md) supplements the original criteria. Use the current results and checks for every assertion about execution. Earlier measurements, acceptance decisions and reviews describe earlier revisions only. The phase repair remains distinct from a joint backend release. The earlier round is [recorded here](reviews/close-r5/FINDINGS.md).

## Independent review of the repair

GLM-5.4 reviewed the code diff and tests, with the benchmark summary and verification. One reviewer is one reviewer. The owner authorized this review separately from the original repair decision. The pending labels in the immutable verification record describe the point before this review. The raw ledgers are linked from the current results. The following disposition is the supervisor's assessment.

# Phase 3 independent review

GLM-5.4 requested changes. The reviewer inspected the packet without executing it. Supervisor checks reproduced two concerns on the reviewed source. Phase 3 remains incomplete. The close panel can assess this candidate and identify additional issues. No vote count can cure the worker failure.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Group cleanup masks the worker failure on macOS | yes | blocking | open | — | A supervised test adapter exited with code 7 from configure_worker before writing a frame. Ten of ten native macOS runs raised PermissionError errno 1 instead of BackendRefused execution-failure. The parent reaches killpg before reaping the exited group leader. Preserve the established reason, reap within the remaining allowance and test both dead leaders and surviving descendants. |
| 2 | Driver rejects version spacing accepted by the bridge | yes | hardening | open | — | An executable emitting Version 2.5 with one trailing space after the version and standard word size passed the bridge version check and failed _runtime_identity. Share one policy including the word size check. This fail-closed mismatch does not invalidate the observed identity of the measured executable. |
| 3 | A response alone cannot establish timely completion | yes | completeness | rejected | — | execute checks join and the clock before decoding and validation at derivation_backend_process.py lines 111–130. A 4999 ms response with outstanding validation at 5000 ms must time out. This follows the single request budget and prevents accepting a late result. |

The checks used private temporary files. The supervisor joined remaining direct children of the test harness. No production modification, new phase approval or claim about persistent leaks follows from this experiment.

## What the measurements cover

The private Soufflé 2.5 bridge projects the selected closure and checks the retained source and constraint boundary. Projected inputs retain limits of 10 MiB per document, 100,000 rows and 400,000 cells. The admitted original population may be larger. It checks a conservative 100,000 intermediate row limit across joins, counts and recursion, a limit of 100,000 returned cells and 8 MiB of encoded output. The default prepared API row cap is 1,000. A five-second request budget includes startup and decoding with a separate second for cleanup. The exporter's own 30-second ceiling cannot extend that budget.

Coverage includes supported joins, disjunction, stratified negation, positive recursion, grouped count without an explicit domain and bounded integer comparisons. It excludes general Decimal and Rational arithmetic, explicit count domains and membership. Two 500-group clauses with swapped count positions can supply 1,000 rows to a cross product with 500 codes, requiring refusal before execution. Numeric controls exercise signed endpoints, overflow and distinct proof counting. Projection tests include edited source and a crossing constraint. The earlier owner-approved test fixture edit eliminated YAML aliases. Parser restrictions remained unchanged.

Each completed ledger covers 200 questions. Timing summarizes only supported questions in the fixed timing subset. These are separate calls. The medians cannot support a speedup. Direct-child RSS excludes native grandchildren. The engine identity was checked on both sides of each run. There is no claim about process tree peaks, total process counts or admission to the default registry. The one-shot supervisor still needs integrated tests alongside changes on the other two branches.

## Decision still pending

The failed-worker case is reproducible even though all selected regression commands passed. An adapter with supervise_group enabled calls os._exit(7) in configure_worker immediately after setsid. Run the existing one-shot execute path with that test double. The pipe closes before a frame is written. The expected execution-failure is replaced by PermissionError on Darwin. The review ran before this supervisor check. Review the full candidate including this blocker. The owners have authorized this advisory panel separately. A numbered phase record and close ruling must wait.

## Source and test evidence

- docs/reference/souffle-derivations.md at 1dc6d8edf36bfac65447659afb38ec813f43beb304931b165948429ae3502fba
- src/gnd/derivation_backend_process.py at 743418fd1350be1a5b712acb2b0729484b9210568515e44dca8ee1d05be263e2
- src/gnd/derivation_backend_souffle.py at 6ea3476f3a29fc1411d2d4251608fe2f367eed52791354d778947b135c106fab
- src/gnd/derivation_backend_souffle_projection.py at 6de3af01170223c5e6f1d743a36cbbf04390b758a5b2034d0bce8f1d7d3c3dc1
- src/gnd/export/souffle_runtime.py at 30e665775b8943d7d7e05e40ab04c74291c54badf299c493134b9cbea39f6075
- tests/fixtures/derivation_backends/souffle/phase-3/dynamic-query-successor.json at 50a77324ed14c7780b33686dfba22743e44dd8a278aa0963ad5ed37821b33ba9
- tests/fixtures/derivation_backends/souffle/phase-3/query-successor.json at 567a6e6ee3a73c425284763f8ccb32624aa56ccb5614b144128e21ff6ddf474e
- tests/support/pyrel_application_successors.py at 69d681614a252be1583577e0a6094257837ba5eabce5b711ee7aaefd364e0787
- tests/test_souffle_derivations.py at a2b94248229e40fb309d3bfd90d731051681aeec5dbb0b89c8b5d94624778a26
- tools/measure_souffle_derivations.py at 3c1d90ba380944c596bf55f892b1da5121b77f31c879151b4082d17f81dcd9d8

## Historical audit

Each record was checked against its introducing commit and each bound file against the blob at that commit. Later changes do not alter earlier findings. The manual staged checks and identical Ruff exception apply to this phase. The ontology scope and exclusions are missing, so ontology admission remains advisory. Keep #443 open. Four valid responses in this round are required.

- 001-plan-gate.md introduced by c8e0650d9ed4fb6c69d663594d62b9ecaec0ac7a. Record SHA-256 c43724e04dabe9d7fb23ee50e28612a052113dfcf13121dea64e2e12aacd2382.
- 002-phase-1.md introduced by 7ea059b44240dca5058fb4bd860b8c50e9ed6bf9. Record SHA-256 0f79302c12aff8b75debfece84dbeb488d69e4f84bad2bbd26647fb69baf86ce.
- 003-phase-2.md introduced by d4e0225de16630fcc25098349477650d508db121. Record SHA-256 f8f5a95a6f6ffc47f81c032976a2aa3bd030db8bf8c28a3a85411c7c180bff1c.
