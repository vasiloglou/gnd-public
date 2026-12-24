# Closing panel: findings

December 24, 2026. Light panel over `gate.py`, the amendment and the record at c291c7c2, effort `high`. Four valid reviews (Claude, Codex, Qwen, Kimi); three were needed. Gemini failed, GLM timed out. All four asked for a revision.

The repairs below were read by no reviewer. The Codex seat read three files without running code, so the planned Codex review of the gate is still owed.

| Seat | Finding | Class | Reproduced | Disposition |
|---|---|---|---|---|
| Claude | A rule over all instances of an object type still passes over facts nobody supplied | blocking | yes. Mandatory rules had the same gap, which the seat did not name | fixed: `Gate.open` asks for every fact type where an instance can appear. A kind of rule the gate does not know is treated the same way |
| Claude | Creating an object is allowed when it may already exist in facts nobody supplied | blocking | yes | fixed, same check |
| Claude | `finish` left out broken rules about facts | hardening | yes | fixed: listed with `call_id` null |
| Claude | Newly created parent folders were not flushed to the disk | hardening | by reading | fixed |
| Codex | A tool's answer is recorded although its check came late | blocking | yes | rejected: the answer is a fact, and calling it unknown would be untrue. The deadline is about permission, and the next call needs its own check in time. A test now shows that |
| Qwen | A call can still be settled after an aborted session | hardening | yes | rejected: contract r9 allows it ("An outcome may still settle a call after an end"). The report of the session keeps what was known when it ended |
| Kimi | The formula for the time of a check was worded wrongly | completeness | yes | fixed in the amendment |
