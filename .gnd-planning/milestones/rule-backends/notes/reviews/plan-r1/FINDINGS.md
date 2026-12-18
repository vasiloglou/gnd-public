# Plan review round 1 — classification before amendment

Reviewed draft `029bab5888cf1183e2de4df7bc5db0502afb294a`. Four of six valid reviewers; Codex and Qwen approve. Gemini and GLM revise. The following classifications are the supervisor’s own.

| Seat / concern | Class | Confirmed consequence |
|---|---|---|
| gemini / `c2-pyrel-evaluators-lack-qualified-250-structured-parity-seam` | blocking | Neither gnd.export.pyrel_runtime nor gnd.export.pyrel_rules provides structured, parity-preserving constraint verdicts on PyRel 2.5.0 / DuckDB 1.5.6 |
| gemini / `c1-prepared-snapshot-discards-population-rosters-and-multiplicity` | blocking | PreparedDerivations discards the validated Population, explicit instance rosters, physical row multiplicity, and non-derivation base tables required for C1 |
| gemini / `c1-duckdb-check-coverage-roster-and-refusal-divergence` | blocking | gnd.duckdb_check._queries and _evaluate diverge from gnd.checker on Population coverage, rosters, unsupported shapes, and witness projection |
| gemini / `c3-operation-api-missing-and-compiled-checks-diverge` | blocking | C3 omits the prepared API contract for multi-state plans and compiled mode, while pyrel_rules._compiled_checks diverges from gnd.compiled_obligations |
| gemini / `dvt-close-unscoped-ruff-check-fails-on-historical-baseline` | hardening | dvt-close binds unscoped `uv run ruff check`, which currently exits 1 on historical repository findings |
| gemini / `layering-and-process-deadline-seams-across-engines` | hardening | Lower shared adapter placement must respect tools/gnd_layers.json ranks for duckdb_check, transition, and export.pyrel_*, as well as the 5s PyRel worker deadline |
| gemini / `disclosure-and-diagnostic-redaction-mismatch` | hardening | Existing DuckDB model-wide hiding and PyRel diagnostic text diverge from GND's per-role RedactionPolicy and internal/customer disclosure contract |
| glm / `c1-snapshot-retains-no-rosters` | blocking | C1's mandatory family and Python-reference parity need instance rosters the prepared snapshot does not retain |
| glm / `c2-pyrel-runtime-execution-mode` | blocking | C2 does not name the in-process-oracle versus subprocess-runtime mismatch that decides runtime identity |
| glm / `c3-plan-check-structured-emission` | blocking | C3's machine-readable outcomes need a new emission mode because existing plan-check verdicts exist only as printed lines |

| Round | Seats | Counts | Self-inflicted / total | Blocking / total | Ceiling | Verdicts |
|---|---|---|---|---|---|---|
| 1 | 4 valid | Codex 0, Qwen 0, Gemini 7, GLM 3 | 0/10 | 7/10 | critical | 2 approve, 2 revise |

At most one additional panel within the approved budget, solely for invalid quorum/verdict or verified repair. Stop repeated rounds under the project convergence rule. Runtime claims are tested at their phase; this classification is not runtime evidence.
