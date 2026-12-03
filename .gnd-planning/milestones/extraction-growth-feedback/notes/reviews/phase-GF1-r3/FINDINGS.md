# GF1 final independent review findings

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | A fact-local vocabulary location names the fact by ID while the origin map uses an array position. | yes | completeness | fixed | f337175a | The include fixture reproduced the two address forms in a real bundle. The contract now gives the lookup steps. The parameterized test_unnamed_included_declaration_uses_composed_location checks the label, referenced declaration and original include address in both cases. |
