# Full panel round 1 disposition

Subject: plan r1, commit `dd2a074e`. This disposition records the changes proposed in r2. The panel opinion applies to r1.

| Round | Valid seats | Per-seat concerns | Introduced by prior repairs | Blocking / total | Severity ceiling | Verdicts |
|---|---|---|---|---|---|---|
| 1 | 5 of 6 | Claude 8, Codex 0, Qwen 15, Gemini 2, GLM 2 | 0 of 27 (initial draft) | 10 of 27 | critical | Four revise, one approve. Kimi missing. |

| R2 location and disposition | Author classification | Round 1 concern ids |
|---|---|---|
| §§2, 4 · v5 admission and migration | blocking | ni-v5-includable-version-omission, ni-v5-to-v6-upgrade-path-absent |
| §§2, 5 · trust at intake and source attribution | blocking | ni-unattended-eligibility-predicate-undefined, ni-imported-provenance-not-carried-downstream |
| §5 · wire version and historical capture | blocking | ni-origin-path-encoding-versus-identity-preservation, nested-historical-replay, ni-historical-capture-transitive-edges |
| §§4, 9 · interim refusal and coverage | blocking | interim-consumer-fail-closed, ni-unsupported-consumer-approximation-risk |
| §§2, 9 · consolidation owner identity | blocking | consolidation-owner-digest |
| §2 · graph traversal, aliases and limits | hardening | cross-level-fault-precedence, graph-identity-key, per-layer-validation-work, ni-budget-caps-mutually-inconsistent, ni-size-cap-versus-stale-pin-precedence |
| §2 · namespaces, assembly and attachment order | hardening | multi-attacher-order, ni-merge-order-attachment-contradiction, ni-declaration-id-namespace-undefined, ni-plan-origin-id-injectivity |
| §2 · flattening and shared-directory examples | completeness | flat-reentry-outcome, flattened-model-reuse, ni-plan-cross-root-reuse-is-byte-copies |
| §§4, 9 and NI1 §6 · inventory and regression evidence | hardening | inventory-phase-conflict, ni-ni1-acceptance-omits-decision-evidence, ni-baseline-probe-not-reproducible, ni-stale-index-versus-affected-test-selection |
| §5 · versioned sections in one reference | completeness | ni-normative-reference-home-ambiguous |

The first five rows identify potential wrong admission, attribution or replay. Hardening items have named phase tests. The four completeness items were addressed in the same edit because the NI4 example and the versioned contract need unambiguous inputs. The suggested higher visit cap was declined pending workload measurements. Local fan-out and whole-tree visit limits apply jointly. V5 compatibility applies to existing v5 roots. Admission of a v5 layer under a new v6 root is a proposed extension.

The finalized run SHA-256 is `20b71a6ebd38fa6f49f96c5d2cd1beb61a944d7de0c8f4d5e36d2b7426e0271f`. Owner decisions remain in [plan §10](nested-includes-plan.md).
