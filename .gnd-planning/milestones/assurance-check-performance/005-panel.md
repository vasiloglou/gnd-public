---
milestone: assurance-check-performance
station: panel
scope: panel
skill: "gnd-review-panel"
date: 2026-12-13
gates:
  - command: "uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/assurance-check-performance/notes/reviews/close-r1.json --out .gnd-planning/milestones/assurance-check-performance/evidence/close-r1 --reviewer-timeout 600 --overall-timeout 900"
    exit: 0
    output: "\"successful_reviewer_ids\":[\"claude\",\"codex\",\"qwen\",\"glm\"]"
  - command: "uv run gnd review finalize .gnd-planning/milestones/assurance-check-performance/evidence/close-r1 .gnd-planning/milestones/assurance-check-performance/notes/reviews/close-r1-synthesis.json --out .gnd-planning/milestones/assurance-check-performance/notes/reviews/close-r1-report.md"
    exit: 0
    output: "\"agreed_concern_count\":1"
  - command: "uv run python - # notes/close-diagnostic.md, stdout in evidence/close-diagnostic.jsonl"
    exit: 0
    output: "\"pair\": 3"
  - command: "wc -l .gnd-planning/milestones/assurance-check-performance/evidence/close-diagnostic.jsonl"
    exit: 0
    output: "      18 .gnd-planning/milestones/assurance-check-performance/evidence/close-diagnostic.jsonl"
  - command: "coders check --base d65e9b8f --pending 005-panel-message"
    exit: 0
    output: "check: 4 commit(s) checked after d65e9b8f, 0 refused"
evidence:
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/close-r1.json
    sha256: ff788fc0d7d64c5a7c643f2cfd8de6d35eaaf8df4a565fbb0245b40f551606d6
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/close-r1-synthesis.json
    sha256: 039f6461a087e56b55d1f11d3930def3550d25aa8383c4a22b57d3f83c9f2032
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/close-r1-report.md
    sha256: f23bdceeb397ef6b74ceb32ceb0cf5a61b326e96053e55f4b9e1eae5beeb441f
  - path: .gnd-planning/milestones/assurance-check-performance/notes/assurance-check-performance-plan.md
    sha256: 65516c26fc81e546a98b86c5a4e605b2c9aaa47be13f002ae90e4d41b0f55a5e
  - path: .gnd-planning/milestones/assurance-check-performance/notes/AP2-results.md
    sha256: ebc34da641d9b77cd0eea1988f78d70055fcfa7fbd68e8063f7a70ec83d0cb95
  - path: .gnd-planning/milestones/assurance-check-performance/004-phase-AP2.md
    sha256: 43977b6d0f8eaa5d7113103d1e3eef66498312fb631a27ec18d8abce9c5e5aa7
  - path: .gnd-planning/milestones/assurance-check-performance/notes/close-diagnostic.md
    sha256: a5ad0d7a1bfa8fc319000aa3278d0b00dee6c49b6dd05f714409c66d60410f55
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/close-diagnostic.jsonl
    sha256: 30a0ca113251da7c334659b0052e237f91235e6a2473b79a35b8b9bd2cf16710
  - path: .gnd-planning/milestones/assurance-check-performance/.gitignore
    sha256: 15eb598a462792820f0adc52e648352018e03acb4b78385c98483ef2bf779b72
---

# Claim

The full maintained [GND panel](notes/reviews/close-r1-report.md) returned
four complete schema-valid reviews among six attempts. The repository's
four-reviewer bar and the runtime quorum of three were met. Finalization
accounted for seven anchored concerns in one group and four singletons.
The panel is advisory.

## Gate output (verbatim)

```text
$ uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/assurance-check-performance/notes/reviews/close-r1.json --out .gnd-planning/milestones/assurance-check-performance/evidence/close-r1 --reviewer-timeout 600 --overall-timeout 900
"reviewed_artifacts_unchanged":true
"successful_reviewer_ids":["claude","codex","qwen","glm"]
exit 0
$ uv run gnd review finalize .gnd-planning/milestones/assurance-check-performance/evidence/close-r1 .gnd-planning/milestones/assurance-check-performance/notes/reviews/close-r1-synthesis.json --out .gnd-planning/milestones/assurance-check-performance/notes/reviews/close-r1-report.md
"agreed_concern_count":1
"divergent_concern_count":4
"prioritized_fix_count":5
exit 0
```

These are selected fields of the JSON responses. The clean launch revision
was 5c36fa5fd66068c406d03e1c4a36d5c4f856f92c. Panel source and both skills
matched HEAD and the imported module was src/gnd/__init__.py inside the
checkout. Both required credential names came from the parent environment.
Authentication preflight succeeded. The [request](notes/reviews/close-r1.json)
names three committed artifacts. The run SHA-256 is
`8a8546067763734a1585b5fd7962f26ef9f5b51c5bec307889827ecae2e213aa`.
The immutable run directory evidence/close-r1/ is outside history, on the
review host. Only holders of those private bytes can replay finalization.
The public record retains the exact [synthesis](notes/reviews/close-r1-synthesis.json)
and report. Reviewer outputs were treated as data. No silent retry or model
fallback. No reviewer was given authority to implement changes.

| Seat | Envelope | Disposition or cause |
|---|---|---|
| Claude | success | revise, four anchored concerns |
| Codex | success | approve, no concerns |
| Qwen | success | revise, one anchored concern |
| Gemini | nonzero | invocation returned 1, cleanup succeeded |
| Kimi | malformed | validation refused unread lines on an approve response |
| GLM | success | revise, two anchored concerns |

No successful response lost a concern. All four reported matching artifact
digests and the panel rechecked the files. Full effort was xhigh where
supported. Capability probes check syntax. They do not establish account
access or isolation. Claude and GLM use the same CLI with separate providers.
GND uses vendor controls and digest verification, with no GND-enforced
read-only sandbox. Qwen received verified bytes inline. The other seats
were offered references. Kimi uses argv. A response cannot establish which
files were actually read.

## Concern disposition and supplemental checks

One round, seven concerns (four hardening, three completeness), zero
blocking. One agreement group and four independent views. No new round.

- **Authenticated slowdown**, Claude, Qwen and GLM. Recomputed the old
  results. The direct warm distributions did not overlap and the session
  distributions did. The original medians rose by about 33% and 24%.
  Keep both and require the close decision to accept the residual risk.
  The [additional diagnostic](notes/close-diagnostic.md) alternated
  revisions over four pairs per API with six warm checks per fresh process.
  [Observed](evidence/close-diagnostic.jsonl) medians changed from 73.427
  to 71.685 ms direct and 80.465 to 77.468 ms session. The candidate was
  slower in one direct pair and zero session pairs. All hashes matched
  their own revision. The slowdown did not recur consistently. No cause
  or speedup on authenticated packages is established.
- **Noisy default ratios**, Claude. The slowest candidate against the
  fastest baseline still gave 3.10× direct and 1.44× session in this
  sample. Report these beside 3.88× and 2.22× median ratios.
- **Remaining work**, Claude. Separate 30-call default profiles in the
  diagnostic show cumulative checker time per call of 5.355 ms direct
  and 20.411 ms session. Session reuse accounted for 13.018 ms per check
  across 150 reuse calls. Assurance used 0.425 and 0.495 ms respectively,
  including minting, deriving scope and reading evidence. Cumulative times
  overlap and include profiler overhead. Do not add them or equate them
  to uninstrumented latency.
- **Draft header**, Claude. The first paragraph is historical. The dated
  [gate](001-plan-gate.md) records four valid light-panel responses on
  the earlier draft and the later delegated amendment. Preserve reviewed
  plan bytes and identify the governing decision in milestone navigation.
- **Reference estimate**, GLM. Both default medians exceeded 5–6 ms. The
  close ruling must address that explicitly along with authenticated work
  and standalone harness limits.

## Boundary

This is the repository-selected GND instrument for the existing plan.
The review describes only the three supplied artifacts. Subsequent
diagnostics and rulings have no panel opinion of their own. Quantitative
acceptance, publication and certification remain distinct from review.

## Open questions

The close ruling owns the residual decisions above. No phase blocker
or unanswered review finding remains.
