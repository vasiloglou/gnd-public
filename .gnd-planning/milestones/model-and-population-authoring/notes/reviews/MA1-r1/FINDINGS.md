# MA1 dispositions

F1. Included-rule structural and semantic diagnostics now recover the source address and inherited fields while retaining the normal include error classification. The two-file test changes one included rule and re-pins its digest.

F2. Deduplicate the immutable source records after attachment composition. Two includes, one attachment and one root constraint yield four distinct declarations.

F3. The evolve service translates authoring errors to its ordinary validation refusal. Include detection handles invalid defaults through its existing boolean interface. Both cases have regression coverage.

S1. Document separate raw and expansion byte budgets and test the exact expansion threshold.
