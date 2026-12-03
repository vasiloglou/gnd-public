# NI1 compatibility inventory

Baseline d53a80f1. The canonical schema and packaged copy both admit model versions 1–5. The operation and reference-population conditionals separately enumerate allowed versions. The includes conditional requires exactly 5. The induction token's version is unrelated. NI2 must update both schema copies and each applicable conditional in the same change. Runtime admission is independently restricted in model/_includes.py, parse_declarations and compose. The standalone scripts in gnd-model-from-text and gnd-adopt have their own unsupported-route behavior.

| Consumer | Current v5 evidence or owner | V6 verification assigned to NI2/NI3 |
|---|---|---|
| Rooted load, validate and check | model/__init__.py, test_mc1_model_includes.py and test_vg3_unattended_includes.py | Guard ordinary loader paths until enabled. Compare declaration and diagnostic origins at each depth. |
| Unrooted bytes and unsupported commands | model/_includes.py, test_mc1_guards.py and test_mc2_consumers.py | Refuse before side effects. Cover existing dispatch inventory and the unrooted API. |
| Compose, check replay, model verbalization | api.py, checking_service.py and test_mc2_consumers.py | Bind transitive pins before reading dependent input. Verify rendered ownership and existing v5 identity. |
| Extract, flatten, verify | model/flattening.py, extract/service.py and extract/flatten_service.py | Existing equality between direct pins and model.includes cannot represent a closure. Verify the version-selected record including descendants and compare old wire digests. |
| PyRel default, DuckDB and LQP | export/include_roots.py and test_ir3_pyrel_includes.py | Compare flat projection and recorded pin closure. Preserve semantic refusal for unsupported temporal inputs. |
| Judgments | judgments.py and test_ir1_judgments_includes.py | Verify nested binding and unchanged separation of reference root. |
| Coverage and discovery | discover/service.py and representation-format route table | Attribute an inherited fact and its root-owned attachment separately. |
| Evolution preview, apply, finalize and historical replay | evolve/service.py, publication_checks.py and test_mc3_evolution.py | Refuse interim mutations. Verify pins, snapshot bytes and attachments including missing original directories. |
| Consolidation, deontic notes and publication ownership | evolve/consolidation_inputs.py and publication_checks.py | Replace direct lookup by local include id with lookup by full id path, including owner_sha256. |
| Rooted witness and replay | witness/flattening.py and test_lx2_witness_flattening.py | Re-derive flattened bytes and bind full capture. Keep unsupported certificate refusals. |
| Other closed-format routes | MC1 guard inventory and MC2 consumer fixtures | Preserve established admission boundaries. Exercise a v6 include at each actual positive and negative entry point when lifting the shared guard. |

Case A uses MC1's composed and attachment origin cases. Cases B–D use test_layered_vocabulary_v5_flatten_and_reinclude with fixed root, vocabulary, projection and record SHA-256 values. E uses VG3's T1 and T4 controls. F uses MC1 T10 and T21. G uses MC1 T25. H uses IR2 T1, T10 and T11 plus the new wire digest assertions. The proposed v6 opt-in takes the next unused integer at this baseline. The imported source policy reuses the existing forbidden-section check at each depth.

## Static workload measurements

The following shapes measure UTF-8 JSON byte lengths and topology only. Each synthetic leaf is an empty v4 vocabulary with a distinct model id. Each intermediate declares v6 and pins its children by exact SHA-256. Serialize sorted keys with compact separators followed by one newline. Paper, cluster, area and vocabulary form a three-edge chain. The wide shape is a root with eight area children, each of which includes seven distinct leaves. Resolver time and RSS belong to NI2.

* chain: 3 edges, depth 3, peak fan-out 1, 413 included bytes.

* wide: 64 edges, depth 2, peak fan-out 8, 11024 included bytes.
