```json
{
  "digest_resolution": {
    "user_table": {
      "A": "ed87a1a546794e919ab8179942bf50daf520008df39ccd45700492efee956199",
      "B": "5711c4a06e2970b835e05387857f2f984f682c1a140f4600b2f44cad4c21c2a7"
    },
    "source_A": {
      "gnd_origin": "ed87a1a546794e919ab8179942bf50daf520008df39ccd45700492efee956199",
      "document_sha256": "7c7017b5159d819c28932c54ef4219511763c88b2e5d30bfbf3b6dc7fb6d2c1a",
      "document_label_in_gnd": "A.txt",
      "model_id": "issue-a",
      "content": "EvictionMethod text",
      "prompt_label_warning": "This projection appears as 'B attributed source view' in the prompt; the prompt file labels are crossed relative to the user's digest table."
    },
    "source_B": {
      "gnd_origin": "5711c4a06e2970b835e05387857f2f984f682c1a140f4600b2f44cad4c21c2a7",
      "document_sha256": "76dda306e1d0e03e21a8097b1bc220e7cb6d2068bbf49c95d0e0062d3e21c9af",
      "document_label_in_gnd": "B.txt",
      "model_id": "issue-b",
      "content": "EnsembleStrategy text",
      "prompt_label_warning": "This projection appears as 'A attributed source view' in the prompt; the prompt file labels are crossed relative to the user's digest table."
    },
    "terminology_note": "All verdicts below use Doc-A (digest A, EvictionMethod text) and Doc-B (digest B, EnsembleStrategy text) regardless of prompt file order."
  },

  "source_A_projection": {
    "origin": "ed87a1a546794e919ab8179942bf50daf520008df39ccd45700492efee956199",
    "model_id": "issue-a",
    "object_type_verdicts": [
      {
        "id": "benchmark",
        "verdict": "supported",
        "source_quote": "Each benchmark is a named evaluation suite."
      },
      {
        "id": "eviction (EvictionMethod subtype_of method)",
        "verdict": "supported",
        "source_quote": "An EvictionMethod is a Method."
      },
      {
        "id": "note (Note :: String)",
        "verdict": "supported",
        "source_quote": "Alpha has the registered note calibration. / Scores are percentages and settings describe the evaluation."
      },
      {
        "id": "percentage (Percentage :: Integer)",
        "verdict": "supported",
        "source_quote": "Scores are percentages."
      },
      {
        "id": "setting (Setting :: String)",
        "verdict": "supported",
        "source_quote": "settings describe the evaluation."
      },
      {
        "id": "work (Work identified by MethodCode)",
        "verdict": "supported",
        "source_quote": "A Work denotes one research contribution indexed by the three catalogues."
      },
      {
        "id": "method, method_code",
        "verdict": "unsupported from Doc-A",
        "reason": "These derive from the shared seed (sha256 2375993e1704). Doc-A text does not define Method or MethodCode. Not independently verifiable from the source document alone."
      }
    ],
    "fact_type_verdicts": [
      {
        "id": "beats",
        "reading": "{EvictionMethod} outperforms {EvictionMethod} on {Benchmark}",
        "verdict": "supported",
        "source_quote": "Alpha outperforms Theta on Bench1. / Gamma outperforms Eta on Bench2.",
        "caveat": "Both roles are typed EvictionMethod by inference; Doc-A does not explicitly classify Alpha, Theta, Gamma, or Eta as EvictionMethods by name."
      },
      {
        "id": "beats/sample row 0",
        "values": {"winner": "Alpha", "opponent": "Theta", "benchmark": "Bench1"},
        "verdict": "supported",
        "source_quote": "Alpha outperforms Theta on Bench1."
      },
      {
        "id": "beats/sample row 1",
        "values": {"winner": "Gamma", "opponent": "Eta", "benchmark": "Bench2"},
        "verdict": "supported",
        "source_quote": "Gamma outperforms Eta on Bench2."
      },
      {
        "id": "logged",
        "reading": "{Method} has registered note {Note}",
        "verdict": "supported",
        "source_quote": "Alpha has the registered note calibration."
      },
      {
        "id": "logged/sample row 0",
        "values": {"method": "Alpha", "text": "calibration"},
        "verdict": "supported",
        "source_quote": "Alpha has the registered note calibration."
      },
      {
        "id": "metric",
        "reading": "{EvictionMethod} achieves {Percentage} on {Benchmark} under {Setting}",
        "verdict": "supported",
        "source_quote": "Alpha achieves 90 percent on Bench1 under zero-shot."
      },
      {
        "id": "metric/sample row 0",
        "values": {"method": "Alpha", "score": 90, "benchmark": "Bench1", "setting": "zero-shot"},
        "verdict": "supported",
        "source_quote": "Alpha achieves 90 percent on Bench1 under zero-shot."
      },
      {
        "id": "logged/uniqueness constraint (each method+text at most once)",
        "verdict": "unsupported",
        "reason": "Derived from a sample of one. The source does not state or imply that each method can have at most one note per text value. Status=proposed/deontic correctly signals this is not a source claim, but a reader should not treat it as established."
      }
    ],
    "source_A_omissions": "None. All five instance claims ('Alpha outperforms Theta on Bench1', 'Gamma outperforms Eta on Bench2', 'Alpha achieves 90 percent on Bench1 under zero-shot', 'A Work denotes...', 'Alpha has the registered note calibration') and all type declarations appear in the projection."
  },

  "source_B_projection": {
    "origin": "5711c4a06e2970b835e05387857f2f984f682c1a140f4600b2f44cad4c21c2a7",
    "model_id": "issue-b",
    "object_type_verdicts": [
      {
        "id": "ensemble (EnsembleStrategy), learning (LearningMethod), model (Model)",
        "verdict": "supported",
        "source_quote": "An EnsembleStrategy, LearningMethod and Model are Methods."
      },
      {
        "id": "metric_type (Metric :: String)",
        "verdict": "supported",
        "source_quote": "Metrics name measures."
      },
      {
        "id": "benchmark",
        "verdict": "supported",
        "source_quote": "benchmarks denote evaluation suites."
      },
      {
        "id": "percentage",
        "verdict": "supported",
        "source_quote": "scores are percentages."
      },
      {
        "id": "paper (Paper) and publication (Publication)",
        "verdict": "supported",
        "source_quote": "A Publication or Paper denotes one research contribution indexed by the three catalogues."
      }
    ],
    "fact_type_verdicts": [
      {
        "id": "beats",
        "reading": "{EnsembleStrategy} outperforms {LearningMethod} on {Metric}",
        "verdict": "unsupported",
        "issue": "The winner role is constrained to EnsembleStrategy and the opponent role to LearningMethod. Doc-B declares EnsembleStrategy, LearningMethod, and Model as three distinct Method subtypes, but it assigns none of the named entities (Delta, Theta, Beta, Kappa) to any specific subtype. The source gives no basis for concluding that every winner is an EnsembleStrategy and every opponent is a LearningMethod. The fact type should be scoped to Method outperforms Method, as in the Doc-A projection.",
        "source_location": "Doc-B line 1: 'An EnsembleStrategy, LearningMethod and Model are Methods.' — no per-entity subtype assertions."
      },
      {
        "id": "beats/sample row 0",
        "values": {"winner": "Delta", "opponent": "Beta", "metric": "Accuracy"},
        "verdict": "supported",
        "source_quote": "Delta outperforms Beta on Accuracy."
      },
      {
        "id": "beats/sample row 1",
        "values": {"winner": "Theta", "opponent": "Kappa", "metric": "Recall"},
        "verdict": "supported",
        "source_quote": "Theta outperforms Kappa on Recall."
      },
      {
        "id": "metric",
        "reading": "{Model} achieves {Percentage} {Metric} on {Benchmark}",
        "verdict": "unsupported (role-type constraint)",
        "issue": "The method role is constrained to Model. Doc-B does not classify Alpha as a Model. Same root error as the beats type: named entities lack subtype membership assertions.",
        "source_quote": "Alpha achieves 90 percent Recall on Bench2. — no subtype assignment for Alpha."
      },
      {
        "id": "metric/sample row 0",
        "values": {"method": "Alpha", "score": 90, "metric": "Recall", "benchmark": "Bench2"},
        "verdict": "supported",
        "source_quote": "Alpha achieves 90 percent Recall on Bench2."
      }
    ],
    "source_B_omissions": "None. All three instance claims and all type declarations are rendered."
  },

  "merged_model_verdicts": {
    "entity_identity_decisions": [
      {
        "entity": "Alpha",
        "doc_A_role": "EvictionMethod; beats Theta on Bench1; achieves 90% on Bench1 zero-shot",
        "doc_B_role": "achieves 90% Recall on Bench2",
        "merger_decision": "Alpha (Doc-A) → canonical key 'Alpha'; Alpha (Doc-B) → surrogate 'gnd_ind_76d197f104353fea79134e420c42729cf8b6262f939ba50b002635bd47c76113'",
        "verdict": "unassessable",
        "reason": "Sources provide no identity statement for or against cross-document identity of Alpha. The name and score (90%) match; benchmarks differ (Bench1 vs Bench2). The merger's separation is conservative but neither confirmed nor refuted by the source texts."
      },
      {
        "entity": "Theta",
        "doc_A_role": "EvictionMethod; beaten by Alpha on Bench1",
        "doc_B_role": "winner; beats Kappa on Recall",
        "merger_decision": "Theta (Doc-A) → canonical key 'Theta'; Theta (Doc-B) → surrogate 'gnd_ind_da698c6a7ac2976f60917e3b0b1c72670c84386ce3975f52aa9956071d441f4a'",
        "verdict": "unassessable",
        "reason": "Sources provide no identity statement. The entities play different roles (loser vs. winner) in different documents. The merger's separation cannot be verified or refuted."
      }
    ],
    "fact_type_provenance_errors": [
      {
        "id": "C1",
        "fact_type": "gnd_a4371355c43ef15e2e304d5c59ce9fb7641453e480d30eac5e7db6e269c42b41",
        "reading": "measured_result result has setting Setting",
        "verdict": "contradicted (over-attributed provenance)",
        "detail": "The type definition 'spans' field includes Doc-B's span {document_sha256: '76dda30...', start:217, end:260}, which covers 'Alpha achieves 90 percent Recall on Bench2.' Doc-B does not mention a setting. The 'setting' dimension is introduced exclusively by Doc-A's 'under zero-shot'. There is no sample row from Doc-B for this fact type. Including Doc-B's span falsely implies Doc-B supports the existence of a measurement setting attribute.",
        "erroneous_span": {"document_sha256": "76dda306e1d0e03e21a8097b1bc220e7cb6d2068bbf49c95d0e0062d3e21c9af", "start": 217, "end": 260}
      },
      {
        "id": "C2",
        "fact_type": "gnd_be21e2f11c7210119f2ccf25a1e1698235b2e985f61d0ac94c5670e69a51abe4",
        "reading": "measured_result result has metric Metric",
        "verdict": "contradicted (over-attributed provenance)",
        "detail": "The type definition 'spans' field includes Doc-A's span {document_sha256: '7c7017b...', start:204, end:256}, which covers 'Alpha achieves 90 percent on Bench1 under zero-shot.' Doc-A does not name a metric type in this fact. The 'metric' dimension is introduced exclusively by Doc-B's 'Recall'. There is no sample row from Doc-A for this fact type. Including Doc-A's span falsely implies Doc-A supports the concept of a named metric attribute.",
        "erroneous_span": {"document_sha256": "7c7017b5159d819c28932c54ef4219511763c88b2e5d30bfbf3b6dc7fb6d2c1a", "start": 204, "end": 256}
      },
      {
        "id": "C3",
        "fact_type": "gnd_24ddc6388a278ddf438a0630b95478eac69d06b960a15254da2c361a84b2c43c",
        "reading": "comparison result has benchmark Benchmark",
        "verdict": "contradicted (over-attributed provenance)",
        "detail": "The type definition 'spans' field includes Doc-B's beats span {document_sha256: '76dda30...', start:146, end:181}, which covers 'Delta outperforms Beta on Accuracy.' Doc-B's comparison facts use metric names (Accuracy, Recall), not benchmark names. All sample rows for this fact type come from Doc-A. Including Doc-B's span falsely implies Doc-B supports a benchmark dimension on comparison results.",
        "erroneous_span": {"document_sha256": "76dda306e1d0e03e21a8097b1bc220e7cb6d2068bbf49c95d0e0062d3e21c9af", "start": 146, "end": 181}
      },
      {
        "id": "C4",
        "fact_type": "gnd_fa40b2e0d7a3f944ab5d2314527acb0bcfeaa9f830109b0984c84bb20ef58c47",
        "reading": "comparison result has metric Metric",
        "verdict": "contradicted (over-attributed provenance)",
        "detail": "The type definition 'spans' field includes Doc-A's beats span {document_sha256: '7c7017b...', start:136, end:170}, which covers 'Alpha outperforms Theta on Bench1.' Doc-A's comparison facts use benchmark names, not metric names. All sample rows for this fact type come from Doc-B. Including Doc-A's span falsely implies Doc-A supports a metric dimension on comparison results.",
        "erroneous_span": {"document_sha256": "7c7017b5159d819c28932c54ef4219511763c88b2e5d30bfbf3b6dc7fb6d2c1a", "start": 136, "end": 170}
      }
    ],
    "root_cause_of_C1_C4": "During merger, the system appears to have propagated all document spans that contribute to the parent fact type (beats or metric) into each decomposed child fact type, without filtering to the specific document that introduces each dimensional attribute. The errors are symmetric: (C1, C2) affect the two measured_result dimensions; (C3, C4) affect the two comparison_result dimensions. Each pair incorrectly swaps document provenance across the setting/metric or benchmark/metric split.",
    "population_verdicts": [
      {
        "population_id": "gnd_24ddc.../row0",
        "sentence": "'176e3d82...' has benchmark 'Bench1'.",
        "verdict": "supported",
        "attribution": "Doc-A beats row 0 (origin ed87a1a..., span 136-170)"
      },
      {
        "population_id": "gnd_24ddc.../row1",
        "sentence": "'8cb47475...' has benchmark 'Bench2'.",
        "verdict": "supported",
        "attribution": "Doc-A beats row 1 (origin ed87a1a..., span 171-203)"
      },
      {
        "population_id": "gnd_2532.../row0",
        "sentence": "'e2ec6cc53f...' has opponent 'Beta' and winner 'Delta'.",
        "verdict": "supported",
        "attribution": "Doc-B beats row 0 (origin 5711c4a..., span 146-181)",
        "source_quote": "Delta outperforms Beta on Accuracy."
      },
      {
        "population_id": "gnd_2532.../row1",
        "sentence": "'68874cf670...' has opponent 'Kappa' and winner 'gnd_ind_da698c6a7ac2976f60917e3b0b1c72670c84386ce3975f52aa9956071d441f4a'.",
        "verdict": "unassessable (opaque identifier in sentence)",
        "source_quote": "Theta outperforms Kappa on Recall.",
        "note": "The underlying claim is supported (Doc-B beats row 1, origin 5711c4a...). The winner 'Theta' has been renamed to an opaque surrogate. The sentence is not independently verifiable without the entity key table. With the table, the claim is correct."
      },
      {
        "population_id": "gnd_2532.../row2",
        "sentence": "'176e3d82...' has opponent 'Theta' and winner 'Alpha'.",
        "verdict": "supported",
        "attribution": "Doc-A beats row 0 (origin ed87a1a..., span 136-170)"
      },
      {
        "population_id": "gnd_2532.../row3",
        "sentence": "'8cb47475...' has opponent 'Eta' and winner 'Gamma'.",
        "verdict": "supported",
        "attribution": "Doc-A beats row 1 (origin ed87a1a..., span 171-203)"
      },
      {
        "population_id": "gnd_6c2681.../row0",
        "sentence": "'4656c812...' has method 'gnd_ind_76d197f...' and percentage '90'.",
        "verdict": "unassessable (opaque identifier in sentence)",
        "source_quote": "Alpha achieves 90 percent Recall on Bench2.",
        "note": "The underlying claim is supported (Doc-B metric row 0, origin 5711c4a...). Method 'Alpha' (Doc-B) is renamed to a surrogate. Not independently verifiable without the entity key table."
      },
      {
        "population_id": "gnd_6c2681.../row1",
        "sentence": "'1c84a3b9...' has method 'Alpha' and percentage '90'.",
        "verdict": "supported",
        "attribution": "Doc-A metric row 0 (origin ed87a1a..., span 204-256)"
      },
      {
        "population_id": "gnd_a4371.../row0",
        "sentence": "'1c84a3b9...' has setting 'zero-shot'.",
        "verdict": "supported",
        "attribution": "Doc-A metric row 0 (origin ed87a1a..., span 204-256)",
        "source_quote": "Alpha achieves 90 percent on Bench1 under zero-shot."
      },
      {
        "population_id": "gnd_b055a567.../row0",
        "sentence": "'Alpha' has registered note 'calibration'.",
        "verdict": "supported",
        "attribution": "Doc-A logged row 0 (origin ed87a1a..., span 331-373)",
        "source_quote": "Alpha has the registered note calibration."
      },
      {
        "population_id": "gnd_b160a837.../row0",
        "sentence": "'4656c812...' has benchmark 'Bench2'.",
        "verdict": "supported",
        "attribution": "Doc-B metric row 0 (origin 5711c4a..., span 217-260)",
        "source_quote": "Alpha achieves 90 percent Recall on Bench2."
      },
      {
        "population_id": "gnd_b160a837.../row1",
        "sentence": "'1c84a3b9...' has benchmark 'Bench1'.",
        "verdict": "supported",
        "attribution": "Doc-A metric row 0 (origin ed87a1a..., span 204-256)"
      },
      {
        "population_id": "gnd_be21e2.../row0",
        "sentence": "'4656c812...' has metric 'Recall'.",
        "verdict": "supported",
        "attribution": "Doc-B metric row 0 (origin 5711c4a..., span 217-260)",
        "source_quote": "Alpha achieves 90 percent Recall on Bench2."
      },
      {
        "population_id": "gnd_fa40b2.../row0",
        "sentence": "'e2ec6cc53f...' has metric 'Accuracy'.",
        "verdict": "supported",
        "attribution": "Doc-B beats row 0 (origin 5711c4a..., span 146-181)"
      },
      {
        "population_id": "gnd_fa40b2.../row1",
        "sentence": "'68874cf670...' has metric 'Recall'.",
        "verdict": "supported",
        "attribution": "Doc-B beats row 1 (origin 5711c4a..., span 182-216)"
      }
    ],
    "correct_asymmetric_coverage": [
      "No setting fact is emitted for Doc-B's measured result ('4656c812...'): correct, Doc-B does not mention a setting.",
      "No metric fact is emitted for Doc-A's measured result ('1c84a3b9...'): correct, Doc-A does not name a metric.",
      "No benchmark fact is emitted for Doc-B's comparison results (e2ec6cc5..., 68874cf6...): correct, Doc-B comparisons use metric names.",
      "No metric fact is emitted for Doc-A's comparison results (176e3d82..., 8cb47475...): correct, Doc-A comparisons use benchmark names."
    ]
  },

  "attribution_record_verdicts": {
    "all_15_attribution_entries": "supported",
    "note": "Every attribution entry in merged attributions.json correctly names the origin, source fact type, and row that produced each merged target fact row. No swapped attributions were detected at the population level. The errors identified (C1–C4) are confined to the type-definition span fields, not to the population-level attribution records."
  },

  "summary": {
    "contradictions": [
      "C1: gnd_a4371... ('has setting') type-definition spans cite Doc-B; Doc-B supplies no setting data. The 'setting' dimension is Doc-A-exclusive.",
      "C2: gnd_be21e2... ('has metric' on measured result) type-definition spans cite Doc-A; Doc-A's metric fact names no metric. The 'metric' dimension for measured results is Doc-B-exclusive.",
      "C3: gnd_24ddc... ('has benchmark' on comparison result) type-definition spans cite Doc-B's beats rows; Doc-B comparisons use metric names. The 'benchmark' dimension for comparisons is Doc-A-exclusive.",
      "C4: gnd_fa40b2... ('has metric' on comparison result) type-definition spans cite Doc-A's beats rows; Doc-A comparisons use benchmark names. The 'metric' dimension for comparisons is Doc-B-exclusive.",
      "Root cause: the consolidator propagated all document spans that contribute to the parent (beats, metric) into each decomposed child fact type, without filtering to the specific document that introduces each dimensional attribute. Each cross-document provenance citation is a downstream effect of this single systematic error."
    ],
    "unsupported_additions": [
      "U1 (Doc-B projection, beats): winner role typed as EnsembleStrategy, opponent as LearningMethod. No named entity in Doc-B is assigned to a specific Method subtype. The source text introduces three subtypes (EnsembleStrategy, LearningMethod, Model) but does not classify Delta, Theta, Beta, or Kappa by name.",
      "U2 (Doc-B projection, metric): method role typed as Model. Alpha is not classified as a Model in Doc-B.",
      "U3 (Doc-A and Doc-B projections, logged uniqueness constraint): The 'each method+text at most once' constraint is proposed/deontic from a sample of one. The source neither states nor implies a uniqueness rule. This is correctly flagged as proposed, but it is not source-warranted."
    ],
    "omissions": [
      "None material. Both source-specific projections and the merged model capture all instance claims. The merger correctly reflects asymmetric coverage: setting data only for Doc-A observations; named-metric data only for Doc-B observations."
    ],
    "unassessable": [
      "X1: Whether 'Alpha' in Doc-A and 'Alpha' in Doc-B denote the same entity. The merger treats them as distinct. Sources provide no identity evidence.",
      "X2: Whether 'Theta' in Doc-A and 'Theta' in Doc-B denote the same entity. The merger treats them as distinct. Sources provide no identity evidence.",
      "X3: Two merged population sentences use opaque surrogate identifiers (gnd_ind_da698... for Doc-B Theta; gnd_ind_76d197f... for Doc-B Alpha). These sentences cannot be read without the entity key table. With the table the underlying claims are supported, but the sentences themselves are unassessable in isolation."
    ],
    "prompt_labeling_note": "The prompt's 'A attributed source view' is the projection for digest B (EnsembleStrategy text, model_id=issue-b); the prompt's 'B attributed source view' is the projection for digest A (EvictionMethod text, model_id=issue-a). The file labels in the prompt are crossed relative to the user's digest table. All verdicts above use the internal GND origin hashes and model_id values as the authoritative identifiers.",
    "scope": "All five artifacts examined: both source texts, both source-specific model/population projections, the merged model and population (15 fact rows), all 15 attribution entries, and all 9 entity key entries. The four provenance span errors (C1–C4) are the only structural defects found. All 15 population-level attribution records are correct. All 15 merged population facts are either supported or unassessable solely due to opaque surrogate identifiers."
  }
}
```
