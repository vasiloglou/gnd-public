# Difference between the approved spec and the result

| Spec | Result |
|---|---|
| Ten test groups, T1 to T10 | All present, plus cases for each review finding |
| Refusal reasons in section 6 | Added `modules-changed`, `sources-changed`, `sources-unreadable`, `output-invalid`, and exit 70 for an internal error, so a crash is not read as a disagreement |
| `--proofs` supplies the Lean sources | It supplies the author's files only. The statement and audit always come from the command's folder |
| Independence by reachable names | Judged by what the candidate's own terms mention. No population constructor is allowed, and reading a field by position is refused |
| Replaced compiled bodies | Also refuses compiler simplification entries. `attribute [local csimp]` leaves no entry and is not detected |
| 380 to 560 source lines, 220 to 360 test lines | 636 and 452 at the panel, more after its repairs. The close record has the final count |

Not established: that another author's decision is executable, exporter fidelity, input mapping, deployed or compiled code, diagnostic reasons, other rules or toolchains. The build folder check is not a sandbox.

Carried to the owner: who runs the proved function in an application, whether `tools/run_tutorials.py` should stop calling a bare `lake`, and who repairs the two broken documentation links.
