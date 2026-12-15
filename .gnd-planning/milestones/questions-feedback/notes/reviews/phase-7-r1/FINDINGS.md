# Phase 7 · Gemini initial review

[Brief](brief.json), [response](review.md), patch
`740f9570aba4ad77ce5cab63cd9b231abaa14a552294249abb78826b1a6cf689`.
Inspection confirmed the checks, held run, correction, evidence binding,
independent answers and controls. Execution was local.

1. Reproduced a 66 on a relative workspace and an exception displaying
   an external path. Resolve the workspace and display either kind safely.
2. The old reference command added 55 files to a symlinked disposable
   installation while doctor reported success. Run in a separate project.
   The revised examples preserve every installed byte.
3. An empty argument wrote 26 entries to the current directory. Reject
   it with exit 2. Omission still uses a temporary workspace.
4. Reproduced duplicate-host and different-family failures in lending.
   Identify each full rule and require per-family reasons.
5. The original checkout-based test missed a broken installed replay.
   The new clean-target test detects it. Keep both examples in the gate.

One reviewer. Two blocking findings, two hardening repairs, one coverage
improvement. Five failed tests before repair. No earlier repair. Request
the final read of the revised example and instructions.
