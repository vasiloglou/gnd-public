import Selection

/-!
The claims, written by the reviewer. This module imports the generated names only.
It is compiled before any candidate or proof exists, so neither can change its meaning.
-/

namespace Decision
open GND

/-- On every well-typed population the candidate returns the policy's Boolean. -/
def Agrees (candidate : Population → Bool) : Prop :=
  ∀ p : Population, wellTyped p = true → candidate p = holds (policy p)

/-- On one named population the candidate accepts what the policy rejects. -/
def Disagrees (witness : Population) (candidate : Population → Bool) : Prop :=
  wellTyped witness = true ∧ candidate witness = true ∧ holds (policy witness) = false

end Decision
