```json
{
  "digest_resolution": {
    "A_origin": "900b794790c1745efb2166450e49efbff5c4d29fd039be4e9cb482eb19402552",
    "B_origin": "ee2c0c6310615b16fd957635168e5960839d536a2783fc66e918edff18a373fc",
    "A_txt_sha256": "89312727613afa3a36d99ae9a26f25af48c9c333d615a60bf8e0563d8378328e",
    "B_txt_sha256": "07be2fa3b68ee77ad4e5f121ff3a74703832419c7107cd1611775829ad1cc5ff",
    "note": "Digest table keys are model origins; document sha256s appear in span provenance"
  },

  "source_A_observations": [
    {
      "id": "A-beats-0",
      "rendered_locator": "gnd_b473abc6, row 0",
      "rendered": "'Alpha' outperforms 'Theta' on 'Bench1'",
      "source": "A.txt: 'Alpha outperforms Theta on Bench1.'",
      "verdict": "supported"
    },
    {
      "id": "A-beats-1",
      "rendered_locator": "gnd_b473abc6, row 1",
      "rendered": "'Gamma' outperforms 'Eta' on 'Bench2'",
      "source": "A.txt: 'Gamma outperforms Eta on Bench2.'",
      "verdict": "supported"
    },
    {
      "id": "A-beats-roles",
      "rendered_locator": "gnd_b473abc6 roles: winner=EvictionMethod, opponent=EvictionMethod, benchmark=Benchmark",
      "source": "A.txt winner and opponent are both from 'Alpha, Theta, Gamma and Eta are EvictionMethods'; Bench1/Bench2 are named evaluation suites → Benchmark type",
      "verdict": "supported"
    },
    {
      "id": "A-metric-0",
      "rendered_locator": "gnd_1d6b5029, row 0",
      "rendered": "'Alpha' achieves '90' on 'Bench1' under 'zero-shot'",
      "source": "A.txt: 'Alpha achieves 90 percent on Bench1 under zero-shot.'",
      "verdict": "supported",
      "note": "Participant type EvictionMethod correct; score 90 correct; benchmark Bench1 correct; setting zero-shot correct"
    },
    {
      "id": "A-logged-0",
      "rendered_locator": "gnd_ce57e04c, row 0",
      "rendered": "'Alpha' has registered note 'calibration'",
      "source": "A.txt: 'Alpha has the registered note calibration.'",
      "verdict": "supported"
    },
    {
      "id": "A-declared_eviction",
      "rendered_locator": "gnd_ac49ef54, rows 0-3",
      "rendered": "Alpha, Theta, Gamma, Eta declared EvictionMethod",
      "source": "A.txt: 'Alpha, Theta, Gamma and Eta are EvictionMethods.'",
      "verdict": "supported"
    }
  ],

  "source_B_observations": [
    {
      "id": "B-beats-0",
      "rendered_locator": "gnd_5e4cc173, row 0",
      "rendered": "'Delta' outperforms 'Beta' on 'Accuracy'",
      "source": "B.txt: 'Delta outperforms Beta on Accuracy.'",
      "verdict": "supported"
    },
    {
      "id": "B-beats-1",
      "rendered_locator": "gnd_5e4cc173, row 1",
      "rendered": "'Theta' outperforms 'Kappa' on 'Recall'",
      "source": "B.txt: 'Theta outperforms Kappa on Recall.'",
      "verdict": "supported"
    },
    {
      "id": "B-beats-roles",
      "rendered_locator": "gnd_5e4cc173 roles: winner=EnsembleStrategy, opponent=LearningMethod, metric=Metric",
      "source": "B.txt: Delta/Theta are EnsembleStrategies; Beta/Kappa are LearningMethods; 'Accuracy' and 'Recall' are measure names (Metric), not evaluation suites",
      "verdict": "supported",
      "note": "Qualifier is Metric, not Benchmark — correctly distinct from A's beats type"
    },
    {
      "id": "B-metric-0",
      "rendered_locator": "gnd_25262484, row 0",
      "rendered": "'Alpha' achieves '90' 'Recall' on 'Bench2'",
      "source": "B.txt: 'Alpha achieves 90 percent Recall on Bench2.'",
      "verdict": "supported",
      "note": "Participant type correctly Model; metric=Recall present; no Setting role (B source does not specify setting)"
    },
    {
      "id": "B-declared_ensemble",
      "rendered_locator": "gnd_fb7676de, rows 0-1",
      "rendered": "Delta and Theta declared EnsembleStrategy",
      "source": "B.txt: 'Delta and Theta are EnsembleStrategies.'",
      "verdict": "supported"
    },
    {
      "id": "B-declared_learning",
      "rendered_locator": "gnd_2352ab11, rows 0-1",
      "source": "B.txt: 'Beta and Kappa are LearningMethods.'",
      "verdict": "supported"
    },
    {
      "id": "B-declared_model",
      "rendered_locator": "gnd_c59376, row 0",
      "source": "B.txt: 'Alpha is a Model.'",
      "verdict": "supported"
    }
  ],

  "merged_assertions": [
    {
      "id": "M-separate-metrics",
      "decision": "12d7221152a1c4de78c3bf062fc1112b750acb5e512fe0aaba26b65154ce3e57 (leave)",
      "rendered": "gnd_1d6b5029 (EvictionMethod, Bench1, zero-shot) and gnd_25262484 (Model, Recall, Bench2) retained as distinct fact types",
      "source": "A and B report different benchmarks, different metric dimensions and different participant types for Alpha's 90-percent score",
      "verdict": "supported",
      "note": "approved_source_players correctly carry source-specific types: A score=gnd_50d195, B score=gnd_c997 (aliased to gnd_50d195 via Percentage equivalence); A benchmark=gnd_125069, B benchmark=gnd_f137a0 (aliased to gnd_125069 via Benchmark equivalence)"
    },
    {
      "id": "M-separate-beats",
      "decision": "af31284cca1fb55fbac5bf18b7a6c1eee9960939066b1316164a68548edd83f0 (leave)",
      "rendered": "gnd_b473 (EvictionMethod×EvictionMethod on Benchmark) and gnd_5e4cc1 (EnsembleStrategy×LearningMethod on Metric) retained as distinct fact types",
      "source": "No cross-source comparison pair exists in either source document; participant types and qualifier type differ",
      "verdict": "supported"
    },
    {
      "id": "M-Theta-dual-type",
      "rendered_locator": "gnd_ac49ef54 row 1 (EvictionMethod) and gnd_fb7676de row 1 (EnsembleStrategy)",
      "rendered": "Theta simultaneously declared EvictionMethod and EnsembleStrategy in merged model",
      "source": "A: 'Theta is an EvictionMethod'; B: 'Theta is an EnsembleStrategy'; shared identity confirmed by cross-source identity pair",
      "verdict": "unassessable",
      "reason": "Both assertions are individually source-warranted. Neither source addresses whether these subtypes of Method are disjoint. The signed review preserves both memberships as separate source assertions without flagging the conflict. The reader cannot determine from prose alone whether dual membership is an error or a cross-domain design intent."
    },
    {
      "id": "M-Alpha-dual-type",
      "rendered_locator": "gnd_ac49ef54 row 0 (EvictionMethod) and gnd_c59376 row 0 (Model)",
      "rendered": "Alpha simultaneously declared EvictionMethod and Model in merged model",
      "source": "A: 'Alpha is an EvictionMethod'; B: 'Alpha is a Model'",
      "verdict": "unassessable",
      "reason": "Same cross-source type conflict as Theta. Both individually source-warranted; subtype disjointness not stated in either document."
    }
  ],

  "type_equivalences": [
    {
      "id": "EQ-Benchmark",
      "decision": "7280126e085193da80a1155b15ee2bb9eb5a51484bc2aea5e4c1cebcc9a3c13d",
      "members": ["gnd_125069 (A: 'named evaluation suites')", "gnd_f137a0 (B: 'name of an evaluation suite')"],
      "verdict": "supported"
    },
    {
      "id": "EQ-Percentage",
      "decision": "4f889949d95aefbc60f2f8860b58ed5f3c7f1f572d79164252aa067e973faa49",
      "members": ["gnd_50d195 (A)", "gnd_c997 (B)"],
      "source": "Both: 'A Percentage is a whole-number percentage' — identical wording",
      "verdict": "supported"
    },
    {
      "id": "EQ-Paper-Work-Publication",
      "decision": "86c2ef92e9bf6f41240f6219a613318ae47db84564c3c1d670eb89a9f0529ee1",
      "members": ["gnd_3830 (B Paper)", "gnd_8132 (A Work)", "gnd_cee0 (B Publication)"],
      "source": "A: 'A Work denotes one research contribution indexed by the three catalogues'; B: 'A Publication or Paper denotes one research contribution indexed by the three catalogues'; same catalogue key mechanism",
      "verdict": "supported"
    }
  ],

  "identity_pairs": [
    {
      "id": "IP-Alpha",
      "pair": "A beats row 0 winner (Alpha/EvictionMethod) ↔ B metric row 0 method (Alpha/Model)",
      "source": "A and B both: 'Alpha and Theta use the same respective catalogue keys in reports A and B'",
      "entity_key_check": "identity_group 822dad78 confirmed in source-local entity keys for both origins",
      "verdict": "supported"
    },
    {
      "id": "IP-Theta",
      "pair": "A beats row 0 opponent (Theta/EvictionMethod) ↔ B beats row 1 winner (Theta/EnsembleStrategy)",
      "source": "Same cross-source catalogue key statement",
      "entity_key_check": "identity_group 20914469 confirmed for both Theta entries",
      "verdict": "supported"
    }
  ],

  "note_rule": {
    "rendered_locator": "constraint on gnd_ce57e04c: uniqueness (method, text), status=proposed, modality=deontic",
    "source": "A.txt: 'The proposed note rule is that each Method and Note pair should be registered at most once.'",
    "verdict": "supported",
    "note": "'Proposed' → status=proposed; 'should' → modality=deontic correctly preserved; constraint is not enforced as alethic"
  },

  "omissions": [
    {
      "id": "OM-1",
      "source_passage": "A.txt: 'Each benchmark is a named evaluation suite.' (universally quantified form)",
      "rendered": "Captured only as Benchmark type description; no separate coverage or exclusivity constraint",
      "verdict": "unsupported as a constraint",
      "severity": "low — the definitional content is preserved; the universal quantification adds no new instance claim beyond the type declaration"
    }
  ],

  "summary": {
    "contradictions": [],
    "unsupported_additions": [],
    "omissions": [
      "OM-1: A's 'each benchmark is a named evaluation suite' rendered as type description only, not as a separate constraint rule (low severity)"
    ],
    "unassessable": [
      "M-Theta-dual-type: Theta declared EvictionMethod (A) and EnsembleStrategy (B); subtype disjointness unresolvable from source prose",
      "M-Alpha-dual-type: Alpha declared EvictionMethod (A) and Model (B); same issue"
    ],
    "signed_scope_implementation": "All five signed decisions (12d7221, 4f88994, 7280126, 86c2ef9, af31284) correctly implemented in merged model and population. Measurement signatures retained as separate fact types per leave decisions. Benchmark and Percentage equivalences applied. Retained comparison signatures preserve source-specific role types. Membership and note-rule records present and correctly attributed.",
    "scope_examined": "Both source documents, all source-specific projections (A and B model and population), merged model, merged population, attributions, identity pairs, type equivalences, signed decisions, approved_source_players, and entity key table. No render failures or empty renderings detected."
  }
}
```
