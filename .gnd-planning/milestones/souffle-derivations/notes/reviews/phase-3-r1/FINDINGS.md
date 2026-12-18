# Phase 3 independent review

GLM-5.4 requested changes. The reviewer inspected the packet without executing it. Supervisor checks reproduced two concerns on the reviewed source. Phase 3 remains incomplete. The close panel can assess this candidate and identify additional issues. No vote count can cure the worker failure.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Group cleanup masks the worker failure on macOS | yes | blocking | open | — | A supervised test adapter exited with code 7 from configure_worker before writing a frame. Ten of ten native macOS runs raised PermissionError errno 1 instead of BackendRefused execution-failure. The parent reaches killpg before reaping the exited group leader. Preserve the established reason, reap within the remaining allowance and test both dead leaders and surviving descendants. |
| 2 | Driver rejects version spacing accepted by the bridge | yes | hardening | open | — | An executable emitting Version 2.5 with one trailing space after the version and standard word size passed the bridge version check and failed _runtime_identity. Share one policy including the word size check. This fail-closed mismatch does not invalidate the observed identity of the measured executable. |
| 3 | A response alone cannot establish timely completion | yes | completeness | rejected | — | execute checks join and the clock before decoding and validation at derivation_backend_process.py lines 111–130. A 4999 ms response with outstanding validation at 5000 ms must time out. This follows the single request budget and prevents accepting a late result. |

The checks used private temporary files. The supervisor joined remaining direct children of the test harness. No production modification, new phase approval or claim about persistent leaks follows from this experiment.
