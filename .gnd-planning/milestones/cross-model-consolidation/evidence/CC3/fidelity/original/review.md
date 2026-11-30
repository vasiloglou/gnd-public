```json
{
  "digest_resolution": {
    "A": "ed87a1a546794e919ab8179942bf50daf520008df39ccd45700492efee956199",
    "B": "5711c4a06e2970b835e05387857f2f984f682c1a140f4600b2f44cad4c21c2a7",
    "note": "These are the projection/origin digests. Document file digests differ: A.txt=7c7017b5..., B.txt=76dda306... The two are distinct and both are needed to follow provenance spans."
  },

  "source_A_projection": {
    "overall": "supported with one structural unsupported claim and one semantic omission",
    "observations": [
      {
        "item": "object-type:eviction",
        "rendered": "EvictionMethod is a kind of Method",
        "source_loc": "A sentence 1",
        "quote": "An EvictionMethod is a Method.",
        "verdict": "supported"
      },
      {
        "item": "object-type:work description",
        "rendered": "Description: 'A Work denotes one research contribution indexed by the three catalogues.'",
        "source_loc": "A sentence 5",
        "quote": "A Work denotes one research contribution indexed by the three catalogues.",
        "verdict": "supported"
      },
      {
        "item": "object-type:benchmark description field",
        "rendered": "Benchmark is a value of type String [no description field]",
        "source_loc": "A sentence 2",
        "quote": "Each benchmark is a named evaluation suite.",
        "verdict": "unsupported",
        "reason": "Source supplies a semantic description ('named evaluation suite') that the rendering discards. Work gets a description; Benchmark does not receive equivalent treatment."
      },
      {
        "item": "fact-type:beats winner/opponent role types",
        "rendered": "winner and opponent are both played by EvictionMethod",
        "source_loc": "A sentences 3–4",
        "quote": "Alpha outperforms Theta on Bench1. Gamma outperforms Eta on Bench2.",
        "verdict": "unsupported",
        "reason": "Source does not assert Alpha, Theta, Gamma, or Eta are EvictionMethods. The subtype constraint on both roles is an inference, not a stated fact."
      },
      {
        "item": "fact-type:beats sample row 0",
        "rendered": "winner=Alpha, opponent=Theta, benchmark=Bench1",
        "source_loc": "A sentence 3",
        "quote": "Alpha outperforms Theta on Bench1.",
        "verdict": "supported"
      },
      {
        "item": "fact-type:beats sample row 1",
        "rendered": "winner=Gamma, opponent=Eta, benchmark=Bench2",
        "source_loc": "A sentence 4",
        "quote": "Gamma outperforms Eta on Bench2.",
        "verdict": "supported"
      },
      {
        "item": "fact-type:metric sample row 0",
        "rendered": "method=Alpha, score=90, benchmark=Bench1, setting=zero-shot",
        "source_loc": "A sentence 5b",
        "quote": "Alpha achieves 90 percent on Bench1 under zero-shot.",
        "verdict": "supported"
      },
      {
        "item": "fact-type:logged sample row 0",
        "rendered": "method=Alpha, text=calibration",
        "source_loc": "A sentence 6",
        "quote": "Alpha has the registered note calibration.",
        "verdict": "supported"
      }
    ],
    "population_verdict": "all 4 rows supported"
  },

  "source_B_projection": {
    "overall": "three unsupported role-type constraints; content rows supported",
    "observations": [
      {
        "item": "object-type:ensemble / learning / model subtypes",
        "rendered": "EnsembleStrategy, LearningMethod, Model are kinds of Method",
        "source_loc": "B sentence 1",
        "quote": "An EnsembleStrategy, LearningMethod and Model are Methods.",
        "verdict": "supported"
      },
      {
        "item": "fact-type:beats role:winner — EnsembleStrategy",
        "rendered": "winner is played by EnsembleStrategy",
        "source_loc": "B sentences 3–4",
        "quote": "Delta outperforms Beta on Accuracy. Theta outperforms Kappa on Recall.",
        "verdict": "unsupported",
        "reason": "B does not state that Delta or Theta are EnsembleStrategies. The subtype assignment is an inference with no textual support."
      },
      {
        "item": "fact-type:beats role:opponent — LearningMethod",
        "rendered": "opponent is played by LearningMethod",
        "source_loc": "B sentences 3–4",
        "quote": "Delta outperforms Beta on Accuracy. Theta outperforms Kappa on Recall.",
        "verdict": "unsupported",
        "reason": "B does not state that Beta or Kappa are LearningMethods."
      },
      {
        "item": "fact-type:beats sample rows 0–1",
        "rendered": "Delta/Beta/Accuracy and Theta/Kappa/Recall",
        "source_loc": "B sentences 3–4",
        "verdict": "supported"
      },
      {
        "item": "fact-type:metric role:method — Model",
        "rendered": "method is played by Model",
        "source_loc": "B sentence 5",
        "quote": "Alpha achieves 90 percent Recall on Bench2.",
        "verdict": "unsupported",
        "reason": "B does not assert Alpha is a Model."
      },
      {
        "item": "fact-type:metric sample row 0",
        "rendered": "method=Alpha, score=90, metric=Recall, benchmark=Bench2",
        "source_loc": "B sentence 5",
        "verdict": "supported"
      },
      {
        "item": "object-type:paper and object-type:publication — dual entities",
        "rendered": "Paper and Publication as two separate entity types with identical descriptions",
        "source_loc": "B sentence 6",
        "quote": "A Publication or Paper denotes one research contribution indexed by the three catalogues.",
        "verdict": "unsupported",
        "reason": "'Or' in the source signals alternative names for one concept, not two distinct types. The rendering introduces an extra entity type (Publication) beyond what the disjunction requires, though it is not contradicted."
      },
      {
        "item": "object-type:metric_type description",
        "rendered": "Metric is a value of type String [no description]",
        "source_loc": "B sentence 2",
        "quote": "Metrics name measures",
        "verdict": "unsupported",
        "reason": "Semantic description 'name measures' is dropped; Benchmark description is similarly absent."
      }
    ],
    "population_verdict": "all 3 rows supported"
  },

  "merged_model": {
    "overall": "fact population correct; four fact-type-level span sets carry incorrect cross-document entries; two entity non-unifications are unassessable; value-type duplication is ungrounded",
    "observations": [
      {
        "item": "comparison result reification — winner/opponent rows (gnd_2532eb30, rows 0–3)",
        "source_coverage": "A beats rows 0–1, B beats rows 0–1",
        "verdict": "supported",
        "note": "All four observations correctly placed. A's Theta retains label 'Theta'; B's Theta correctly rendered as 'gnd_ind_da698c6a...' per entity key table."
      },
      {
        "item": "comparison result benchmark rows (gnd_24ddc6, rows 0–1)",
        "rendered": "result 176e3d82/Bench1 and 8cb47475/Bench2",
        "source_passage": "A: Alpha outperforms Theta on Bench1; Gamma outperforms Eta on Bench2.",
        "verdict": "supported — per-row attribution correct",
        "provenance_error": "fact-type-level 'spans' field includes B.txt (76dda306...). B's beats fact uses metric not benchmark; B.txt contributes zero benchmark observations to this type. The contamination is in the type-level metadata only; sample_spans and attribution rows are correctly A-only."
      },
      {
        "item": "comparison result metric rows (gnd_fa40b2, rows 0–1)",
        "rendered": "e2ec6cc5/Accuracy and 68874cf6/Recall",
        "source_passage": "B: Delta outperforms Beta on Accuracy; Theta outperforms Kappa on Recall.",
        "verdict": "supported — per-row attribution correct",
        "provenance_error": "fact-type-level 'spans' includes A.txt (7c7017...). A's beats uses benchmark not metric; A.txt contributes no metric observations to this type."
      },
      {
        "item": "measured_result metric row (gnd_be21e2f1, row 0)",
        "rendered": "result 4656c812/Recall",
        "source_passage": "B: Alpha achieves 90 percent Recall on Bench2.",
        "verdict": "supported — per-row attribution correct",
        "provenance_error": "fact-type-level 'spans' includes A.txt. A's metric fact has no Metric dimension (dimensions: Percentage, Benchmark, Setting). A.txt does not contribute to this fact type."
      },
      {
        "item": "measured_result setting row (gnd_a4371355, row 0)",
        "rendered": "result 1c84a3b9/zero-shot",
        "source_passage": "A: Alpha achieves 90 percent on Bench1 under zero-shot.",
        "verdict": "supported — per-row attribution correct",
        "provenance_error": "fact-type-level 'spans' includes B.txt. B's metric fact has no Setting dimension (dimensions: Percentage, Metric, Benchmark). B.txt does not contribute to this fact type."
      },
      {
        "item": "measured_result method+percentage rows (gnd_6c2681, rows 0–1)",
        "rendered": "row 0: gnd_ind_76d197f/90 (B's Alpha); row 1: Alpha/90 (A's Alpha)",
        "source_passage": "B: Alpha achieves 90 Recall on Bench2; A: Alpha achieves 90 on Bench1 zero-shot.",
        "verdict": "supported"
      },
      {
        "item": "logged row (gnd_b055a567, row 0)",
        "rendered": "Alpha has registered note calibration",
        "source_passage": "A: Alpha has the registered note calibration.",
        "verdict": "supported — B has no equivalent; A-only attribution is correct."
      },
      {
        "item": "Alpha entity non-unification (A's Alpha vs B's Alpha)",
        "verdict": "unassessable",
        "reason": "A's Alpha (key 6eb98ac3, target='Alpha') and B's Alpha (key 76d197f1, target='gnd_ind_76d197f...') are assigned distinct merged identities. The two texts each mention 'Alpha' performing on a different benchmark under different conditions; whether they are the same system cannot be determined from the text. Downstream consequence: the calibration note from A is NOT attributed to B's Alpha. If they are the same system, the note is effectively omitted for B's observations."
      },
      {
        "item": "Theta entity non-unification (A's Theta vs B's Theta)",
        "verdict": "unassessable",
        "reason": "A's Theta is an opponent (beaten by Alpha on Bench1); B's Theta is a winner (beats Kappa on Recall). These could be the same or different systems. The merger correctly keeps them separate per entity keys but the decision cannot be verified."
      },
      {
        "item": "Percentage type duplication (gnd_b28a5e44 from B, gnd_e222a5e0 from A)",
        "verdict": "unsupported",
        "reason": "Both sources define Percentage as Integer using the same seed vocabulary. No source distinction justifies two separate type objects. Non-unification is not contradicted but has no textual warrant."
      },
      {
        "item": "Benchmark type duplication (gnd_100c1e37 from A, gnd_ec93e377 from B)",
        "verdict": "unsupported",
        "reason": "Same issue as Percentage. Both sources give Benchmark the same primitive type from the shared seed."
      },
      {
        "item": "gnd_2532eb30 row 1: winner=gnd_ind_da698c6a (B's Theta), opponent=Kappa",
        "source_passage": "B: Theta outperforms Kappa on Recall.",
        "verdict": "supported"
      }
    ],
    "omissions_from_merged": [
      {
        "source_passage": "B: 'Metrics name measures'",
        "missing": "No description field on the merged Metric object type (gnd_f03e87...)."
      },
      {
        "source_passage": "A: 'Each benchmark is a named evaluation suite.' / B: 'benchmarks denote evaluation suites'",
        "missing": "No description field on either merged Benchmark object type (gnd_100c1e37, gnd_ec93e377)."
      },
      {
        "source_passage": "B: 'A Publication or Paper denotes one research contribution...'",
        "missing": "The merged model retains Publication and Paper as separate entity types from B's source view without resolving the alternative-name relationship. The merger is silent on whether these should be unified."
      }
    ]
  },

  "summary": {
    "contradictions": [],
    "unsupported_additions": [
      {
        "location": "B source view — beats winner/opponent role types (EnsembleStrategy, LearningMethod)",
        "root_error": "Role-type assignments for beats participants are not grounded in B's text.",
        "downstream_effect": "Isolated to B's source view; merged model correctly uses Method supertype and is unaffected."
      },
      {
        "location": "B source view — metric method role type (Model)",
        "root_error": "Alpha not stated to be a Model in B.",
        "downstream_effect": "Isolated to B's source view; merged model uses Method supertype."
      },
      {
        "location": "Merged gnd_24ddc6 (comparison result has benchmark) — type-level spans include B.txt",
        "root_error": "B's beats has no benchmark dimension; B.txt does not warrant inclusion in this fact type's provenance.",
        "downstream_effect": "Metadata error only; row-level attributions and sample rows are correctly A-only."
      },
      {
        "location": "Merged gnd_fa40b2 (comparison result has metric) — type-level spans include A.txt",
        "root_error": "A's beats has no metric dimension.",
        "downstream_effect": "Metadata error only; row-level attributions are correctly B-only."
      },
      {
        "location": "Merged gnd_be21e2f1 (measured_result has metric) — type-level spans include A.txt",
        "root_error": "A's metric fact has no Metric dimension.",
        "downstream_effect": "Metadata error only."
      },
      {
        "location": "Merged gnd_a4371355 (measured_result has setting) — type-level spans include B.txt",
        "root_error": "B's metric fact has no Setting dimension.",
        "downstream_effect": "Metadata error only."
      },
      {
        "location": "Merged model — Percentage and Benchmark type duplication",
        "root_error": "No source distinction justifies separate type objects for the same seed-defined value types.",
        "downstream_effect": "Role-player type references in merged fact types are source-specific rather than shared."
      }
    ],
    "omissions": [
      "A/B Benchmark type descriptions ('named evaluation suite', 'denote evaluation suites') not captured in any object-type description field.",
      "B Metric type description ('name measures') not captured.",
      "B 'Publication or Paper' — alternative-name semantics (single concept, two labels) not represented; treated as two separate entity types."
    ],
    "unassessable": [
      {
        "item": "Alpha cross-source identity",
        "what_reader_cannot_verify": "Whether A's Alpha and B's Alpha are the same system. If they are, B's Alpha lacks the calibration note and both 90% scores may refer to the same subject."
      },
      {
        "item": "Theta cross-source identity",
        "what_reader_cannot_verify": "Whether A's Theta (opponent) and B's Theta (winner) are the same system. The two appearances have no shared qualifier to link them."
      }
    ],
    "scope": "All claims in source documents A and B, all object types and fact types in both source-specific projections, all merged model fact types and their span metadata, all 15 merged population rows, the full attribution file, and all entity key assignments were examined. Digest aliases resolved per supplied table. No redactions encountered."
  }
}
```
