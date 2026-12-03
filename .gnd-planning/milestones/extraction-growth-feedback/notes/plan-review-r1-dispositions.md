# Light-panel findings and revision 2

Reviewed plan: `e4b35c7a9790162c6c1cd4a26818b24311179d42402068a8196fbe496b615474`. Revised plan for approval: `a6bcadd9292494ea5fd408abde7b97ea684f191d17e2f0d8d82905b54a85dbad`.

Panel source b3083a89181e6c8d6993e66f732cdd72a6d998c1. In the disposable clone the source-location check passed. The fixed six-seat roster used fail-closed capability checks and required three successful responses. Per-run high effort applied to Claude and Codex. GND checked artifact integrity before and after execution. Reviewer tools ran without a GND-enforced sandbox.

Claude, Codex, Qwen and GLM requested revisions. Gemini approved. Kimi exited 1 and supplied no valid response. All 32 retained concerns had anchored evidence and all five responses were complete.

Commands (exit 0 for both, paths relative to their respective working directories):

```sh
uv run python tools/run_gnd_review_panel.py --light request.json --out panel-run --effort high --reviewer-timeout 600 --overall-timeout 900
gnd review finalize .gnd-planning/milestones/extraction-growth-feedback/evidence/plan-review-r1/panel-run .gnd-planning/milestones/extraction-growth-feedback/evidence/plan-review-r1/synthesis.json --out .gnd-planning/milestones/extraction-growth-feedback/notes/plan-review-r1.md
```

| Report item | Disposition in revision 2 |
|---|---|
| G1 · Trace both feedback kinds into growth | §4 GF2, two separately traced proposals with independent withholding controls. |
| G2 · Make seed-reuse evidence reproducible | §4 GF3, seed producer, provenance, positive and negative expectations. |
| G3 · Exercise the whole-model search budget | §4 GF3, forced exhaustion and complete rerun. |
| G4 · Pin blind extraction compatibility | §4 GF1, byte-level blind controls and equal checker verdicts. |
| G5 · Measure the no-change refusal against v0.6.6 | §4 GF4a, baseline matrix and stable diagnostic. A fresh exit band is optional because scripted callers can distinguish the reason. |
| G6 · Test digest identity and independent integrity checks | §4 GF4b, copied and renamed files, header tampering, include and containment checks. |
| G7 · Sequence shared verifier changes | §3, GF2 lands before GF4b and its verifier fixtures run again. |
| G8 · Map the six owner priorities to phase gates | §4, numbered 1–6 as in the owner brief. |
| claude · gf3-signals-separation-unproven | §4 GF3 exercises grown/grown, zero-shared-reading displacement, and unrelated popularity independently. |
| claude · gf2-annotation-integrity-outcome | §4 GF2 distinguishes valid annotations, malformed evidence and the scope of digest verification. |
| claude · gf5-missing-gf1-dependency | §§3–4 add the GF1 dependency and optional disclosure at population time. |
| qwen · gf2-unplaced-list-exhaustiveness | §4 GF2 uses set equality and deliberately drops one expected claim. |
| qwen · gf3-template-identity-and-denominator-undefined | §4 GF3 pins ordered template identity, per-pair scope and a 2-versus-1 ranking fixture. |
| qwen · gf5-reader-check-unfalsifiable | §4 GF5 requires three observable handoffs and records their artifacts. |
| qwen · skipped-checks-have-no-closure-consequence | §9 blocks close on a skipped must and requires owner disposition for skipped shoulds. |
| qwen · gf2-legacy-sidecar-compatibility-ungated | §4 GF2 gates on a named v0.6.6 sidecar, explicit empty feedback and stale-row refusal. |
| qwen · gf5-ten-document-cadence-threshold | §4 GF5 retains the host-controlled default already documented in unattended-growth.md. |
| qwen · gf5-repo-acceptance-versus-publication | §4 GF5 assigns acceptance to the packaged source and fixture walk. |
| qwen · gf3-consolidator-input-interface-unstated | §3 specifies that GF3 can operate independently of the extraction sidecar. |
| qwen · issue-398-deferral-boundary | §7 limits GF5 to the routing paragraph. |
| qwen · plan-review-record-home-unnamed | §8 names the evidence, report and future owner gate. |
| qwen · experimenter-report-provenance | §1 links the corrected issue and attributes the EXP-006 observation to the experimenter. |
