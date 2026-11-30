# Light panel review of the source-to-theory milestone

The plan at commit `014efa451b816fd6ea5d1d221a7257f00da8a80c`, SHA-256 `f8b8d3748c28d753e7e4165663739f6ba0dd2dce82c5252f520f6885df13f8ee`, received a light plan review on 2026-11-29. Its status line describes the time it was drafted. The first-phase spec was available as context. There is no independent spec review or owner plan ruling. The reviewed bytes remain intact.

All six seats returned schema-valid responses requesting revision. Required quorum was three. See the [finalized report](PANEL-REVIEW.md) for the 11 agreed concerns and their supporters, the 11 individually attributed concerns, and 13 proposed actions with citations. Full raw evidence remains in the disposable review clone. The run digest is `2a3516fd013f2c41d96987592478f83165fbc97829254611292b9d925a02a012`. The tool checks the reviewed bytes and capability flags and does not enforce read-only execution. High effort was selected per invocation for Claude and Codex only.

| Command in the disposable clone | Exit |
|---|---:|
| `uv run --offline python tools/run_gnd_review_panel.py --light request.json --out panel-run --effort high --reviewer-timeout 600 --overall-timeout 900` | 0 |
| `.venv/bin/gnd review finalize panel-run synthesis.json --out PANEL-REVIEW.md` | 0 |

**Coordinator's triage.** Before ST1 approval, correct the breach oracle and pin a supported source-backed handoff for a reused relation. A focused existing end-to-end test of GND's deontic-only warning path passed. Existing growth guidance already documents a located sample append for a root-owned relation when the host has the source file, and a deferral for an included target. Demonstrate how the review population is produced before contemplating any runtime change. Use original synthetic materials for ST1. Conference provider, spend and corpus permissions can be decided later.

Before ST2, seal independent cases, make reviewer locators neutral, and check a changed derivation against the same probes before and after simplification. Before ST3, freeze the independent grading keys, the missed-defect and false-alarm measures, overclaim and unknown-answer criteria, and the comparison and cost rules. Record effects that the rendering cannot expose. A single pilot is evidence to decide whether to replicate. Further changes or approval would apply to new bytes.
