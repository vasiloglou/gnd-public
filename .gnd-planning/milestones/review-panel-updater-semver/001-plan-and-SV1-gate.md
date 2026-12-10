# Plan and SV1 approval

Delegated approval (auto=true), 2026-12-10. Authority is the owner's process-milestone request for review-panel-updater-semver and subsequent selections of the light panel and Claude Code. This approval covers SV1 only, its offline tests, normal repository checks and bounded reviews. It does not authorize merge or release.

Reviewed plan SHA-256 6176f4861bd717567ad1798264178b02e2d06fa836709516035c0e105e786e68. Approved spec SHA-256 2ce36eb3cc222abc54a38fb3c3a46ebb305ced4202076f728107ebc76455e24a. No change to either set of reviewed or approved bytes. This gate supersedes their draft status lines. D1 approved. Compare the complete version with case-sensitive Python string equality. No sorting or migration.

## Evidence and disputed points

See [finalized advisory report](notes/plan-panel-r1.md), [request](notes/plan-request-r1.json) and [synthesis](notes/plan-synthesis-r1.json). Initial launcher exit 74 identified an absent output parent before review. After creating it, the light panel exited 0, with four valid responses, and finalize exited 0. Limits were 600 seconds per reviewer and 900 seconds overall. High effort applies to Claude and Codex only. Claude authentication failed and Kimi was missing. Codex, Qwen, Gemini and GLM succeeded. No finding had two supporters. The immutable raw evidence is retained locally in evidence/plan-review-r1.

- Migration. The updater constructs both snapshots from fresh command output, inventory and registry or endpoint data. It never consumes a saved snapshot as its baseline. No migration is needed.
- Grammar. Keep the existing core and single-suffix character classes. Accept both optional components in order. Full SemVer validation, including tightening preexisting permissive matches, is expressly out of scope. Refuse a dangling plus in a whole endpoint value.
- Banners. The spec and existing direct tests cover leading command names, trailing parenthesized vendor text and absent tokens.
- Identity. Preserve literal case and separators. Include different build, different pre-release and case-only cases in snapshot coverage.
- Verification. The approved spec §9 gives the exact offline commands and guard selection. Implementation is feasible with mocked command and HTTP responses and temp paths. No external service is an implementation prerequisite.

The only implementation phase may proceed. A separate Claude Code phase review and light close review are still required. No outstanding phase dependency or prior carryover was found.
