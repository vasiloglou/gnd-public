```json
{
  "digest_table": {
    "A": {
      "label": "A.txt",
      "source_digest": "116bad305dbebabd9d2ba170fb25fba17d667e9f7bef13697395fdded7fe1a96",
      "document_sha256": "89312727613afa3a36d99ae9a26f25af48c9c333d615a60bf8e0563d8378328e"
    },
    "B": {
      "label": "B.txt",
      "source_digest": "17644526a94676351bb9b5dbde54a11997a9bf5393eb493f0b975cc07b3061d3",
      "document_sha256": "07be2fa3b68ee77ad4e5f121ff3a74703832419c7107cd1611775829ad1cc5ff"
    }
  },

  "source_A_projection": {
    "verdicts": [
      {
        "id": "A-beats-row0",
        "rendered": "gnd_fa20...row0: 'Alpha' outperforms 'Theta' on 'Bench1'",
        "source": "A.txt 136-170",
        "verdict": "supported"
      },
      {
        "id": "A-beats-row1",
        "rendered": "gnd_fa20...row1: 'Gamma' outperforms 'Eta' on 'Bench2'",
        "source": "A.txt 171-203",
        "verdict": "supported"
      },
      {
        "id": "A-metric-row0",
        "rendered": "result 358c... method Alpha / percentage 90 / benchmark Bench1 / setting zero-shot",
        "source": "A.txt 204-256: 'Alpha achieves 90 percent on Bench1 under zero-shot.'",
        "verdict": "supported"
      },
      {
        "id": "A-logged-row0",
        "rendered": "gnd_058d...row0: 'Alpha' has registered note 'calibration'",
        "source": "A.txt 331-373: 'Alpha has the registered note calibration.'",
        "verdict": "supported"
      },
      {
        "id": "A-eviction-membership-Alpha-provenance",
        "rendered": "gnd_22d5...row0: 'Alpha' is a EvictionMethod (provenance span 204-256)",
        "source": "A.txt 374-422: 'Alpha, Theta, Gamma and Eta are EvictionMethods.'",
        "verdict": "supported",
        "note": "Fact is correct but the provenance anchor points to the metric sentence (204-256) rather than the direct membership declaration (374-422). The metric span is an indirect inference; the declaration span is the stronger and more direct evidence."
      },
      {
        "id": "A-eviction-membership-Theta-Gamma-Eta",
        "rendered": "No explicit 'is a EvictionMethod' rows for Theta, Gamma, or Eta in any population",
        "source": "A.txt 374-422: 'Alpha, Theta, Gamma and Eta are EvictionMethods.'",
        "verdict": "omission"
      },
      {
        "id": "A-uniqueness-constraint",
        "rendered": "[constraint uniqueness...proposed/deontic] Each (method, text) at most once; rationale='Distinct observed source entries.'",
        "source": "A.txt 721-848: 'The proposed note rule is that each Method and Note pair should be registered at most once.'",
        "verdict": "supported",
        "note": "Constraint content is correct. The rationale misrepresents its basis: the source contains an explicit rule statement, not an inference from distinct sample entries. Status 'proposed' correctly reflects the source wording."
      },
      {
        "id": "A-work-type",
        "rendered": "gnd_21e6...: Work identified by MethodCode",
        "source": "A.txt 257-330",
        "verdict": "supported"
      }
    ]
  },

  "source_B_projection": {
    "verdicts": [
      {
        "id": "B-beats-row0",
        "rendered": "gnd_7691...row0: 'Delta' outperforms 'Beta' on 'Accuracy'",
        "source": "B.txt 146-181",
        "verdict": "supported"
      },
      {
        "id": "B-beats-row1",
        "rendered": "gnd_7691...row1: 'Theta' outperforms 'Kappa' on 'Recall'",
        "source": "B.txt 182-216",
        "verdict": "supported"
      },
      {
        "id": "B-metric-row0",
        "rendered": "result 59c1... method Alpha / percentage 90 / metric Recall / benchmark Bench2",
        "source": "B.txt 217-260: 'Alpha achieves 90 percent Recall on Bench2.'",
        "verdict": "supported"
      },
      {
        "id": "B-beats-role-typing",
        "rendered": "gnd_7691...: winner=EnsembleStrategy, opponent=LearningMethod, third-role=Metric",
        "source": "B.txt 0-145 and 351-444: 'Delta and Theta are EnsembleStrategies. Beta and Kappa are LearningMethods. Metrics name measures.'",
        "verdict": "supported"
      },
      {
        "id": "B-model-membership-Alpha-provenance",
        "rendered": "gnd_253e...row0: 'Alpha' is a Model (provenance span 217-260)",
        "source": "B.txt 351-444: 'Alpha is a Model.'",
        "verdict": "supported",
        "note": "Same provenance pattern issue as A: membership fact anchored to metric sentence rather than direct declaration."
      },
      {
        "id": "B-EnsembleStrategy-LearningMethod-memberships",
        "rendered": "No explicit 'is an EnsembleStrategy' facts for Delta or Theta; no 'is a LearningMethod' facts for Beta or Kappa",
        "source": "B.txt 351-444: 'Delta and Theta are EnsembleStrategies. Beta and Kappa are LearningMethods.'",
        "verdict": "omission"
      },
      {
        "id": "B-publication-paper",
        "rendered": "Work/Publication/Paper unified as gnd_21e6... with reviewed equivalence note",
        "source": "B.txt 261-350 and 583+: 'A Publication or Paper denotes one research contribution... Publication and Paper are source vocabulary names for research contributions.'",
        "verdict": "supported"
      }
    ]
  },

  "merged_assertions": {
    "verdicts": [
      {
        "id": "merged-Alpha-dual-type",
        "rendered": "merged population: 'Alpha' is a EvictionMethod (A) AND 'Alpha' is a Model (B)",
        "source_A": "A.txt 374-422: 'Alpha, Theta, Gamma and Eta are EvictionMethods.'",
        "source_B": "B.txt 351-444: 'Alpha is a Model.'",
        "verdict": "unassessable",
        "reason": "Both attributions are individually correct. Identity pair 1 links A-Alpha (EvictionMethod) with B-Alpha (Model) via matching MethodCode. The merged model implicitly asserts Alpha occupies two distinct Method subtypes simultaneously. Neither source states these subtypes are mutually exclusive or co-applicable; the domain rule is absent."
      },
      {
        "id": "merged-Theta-dual-type",
        "rendered": "Theta participates as EvictionMethod opponent in gnd_fa20...row0 AND as EnsembleStrategy winner in gnd_7691...row1",
        "source_A": "A.txt 374-422: 'Alpha, Theta, Gamma and Eta are EvictionMethods.'",
        "source_B": "B.txt 351-444: 'Delta and Theta are EnsembleStrategies.'",
        "verdict": "unassessable",
        "reason": "Identity pair 2 explicitly links A-Theta (EvictionMethod) with B-Theta (EnsembleStrategy) on reviewer-approved catalogue-key correspondence. The two beats fact types are correctly kept separate. The same individual nonetheless participates in two incompatible subtype roles; type compatibility is unverifiable from the sources."
      },
      {
        "id": "merged-beats-not-unified",
        "rendered": "Two separate beats fact types retained: gnd_fa20... (EvictionMethod×EvictionMethod on Benchmark) and gnd_7691... (EnsembleStrategy×LearningMethod on Metric)",
        "verdict": "supported",
        "reason": "Role types are incompatible across sources (symmetric vs asymmetric participants; Benchmark vs Metric as third role). Retained fact decision c2145... explicitly documents the rationale."
      },
      {
        "id": "merged-method-role-promotion",
        "rendered": "gnd_3e25... method role declared as plain Method supertype for both A and B rows",
        "verdict": "unsupported",
        "reason": "A's source metric requires EvictionMethod; B's requires Model. The merged fact silently promotes both to the Method supertype. Role coordinates record the mapping but no explicit reviewer decision approves this type widening. This removes the schema-enforced constraint that only EvictionMethod or Model entities may appear in that role."
      },
      {
        "id": "merged-benchmark-implicit-unification",
        "rendered": "Two Benchmark types kept (gnd_43f88 from A; gnd_004a2f from B); merged benchmark fact gnd_855... uses only gnd_43f88 for both source rows",
        "verdict": "unassessable",
        "reason": "Both Benchmark types are semantically equivalent (String, named evaluation suite) but no formal equivalence review exists (contrast Work/Publication/Paper). The fact type silently assigns B's Bench2 observation to A's Benchmark type via the role mapping. The reader cannot verify this unification was intentional."
      },
      {
        "id": "merged-percentage-implicit-unification",
        "rendered": "Two Percentage types kept (gnd_4e6a from A; gnd_2efd from B); merged fact gnd_3e25... uses only gnd_4e6a",
        "verdict": "unassessable",
        "reason": "Same pattern as Benchmark: semantically identical, no formal equivalence review, implicit promotion through role mapping."
      },
      {
        "id": "merged-work-publication-paper-unification",
        "rendered": "Work/Publication/Paper unified as gnd_21e6... with explicit equivalence review and 'Reviewed equivalent source names' note",
        "verdict": "supported",
        "reason": "Formal reviewer decision documents equivalence with evidence from both sources. B additionally clarifies 'Publication and Paper are source vocabulary names for research contributions.'"
      },
      {
        "id": "merged-result-objects-separated",
        "rendered": "Two distinct result objects: 358c... (A: Alpha/90/Bench1/zero-shot) and 59c1... (B: Alpha/90/Recall/Bench2)",
        "verdict": "supported",
        "reason": "Different benchmarks and incompatible qualifier dimensions (setting vs metric). Correctly modeled as independent observations."
      }
    ]
  },

  "research_contribution_declarations": {
    "extensional_equivalence_verdict": "unassessable",
    "reason": "No Work, Publication, or Paper instances appear in any population. Equivalence is type-level only; without instances, the extension cannot be verified.",
    "joining_effect": "The reviewed decision merges Work (A), Publication (B), and Paper (B) into one type. All future instances asserted under any of the three source names will share the same type node. No current population facts are affected."
  },

  "summary": {
    "contradictions": [],
    "unsupported_additions": [
      "gnd_3e25... method role widened to plain Method supertype: neither source authorizes this promotion from EvictionMethod/Model."
    ],
    "omissions": [
      "A.txt 374-422: Theta, Gamma, and Eta are EvictionMethods — no explicit membership facts in any population.",
      "B.txt 351-444: Delta and Theta are EnsembleStrategies; Beta and Kappa are LearningMethods — no explicit membership facts.",
      "Uniqueness constraint rationale cites sample induction; actual basis is an explicit rule declaration at A.txt 721-848.",
      "Membership provenance for Alpha (both sources) anchored to metric spans rather than direct declaration spans."
    ],
    "unassessable": [
      "Alpha typed as both EvictionMethod (A) and Model (B) simultaneously — domain exclusivity unresolvable.",
      "Theta typed as both EvictionMethod (A) and EnsembleStrategy (B) simultaneously — same issue; identity is reviewer-approved but type compatibility is not addressed.",
      "Benchmark type unification (gnd_43f88/gnd_004a2f): implicit, undocumented.",
      "Percentage type unification (gnd_4e6a/gnd_2efd): implicit, undocumented.",
      "Work/Publication/Paper extensional equivalence: no instances to verify."
    ],
    "scope": "All source claims and all merged model/population assertions examined. Merged attributions, identity pairs, retained fact decisions, and role coordinates cross-checked. Source digests verified against digest table."
  }
}
```
