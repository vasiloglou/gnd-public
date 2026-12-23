import Statement
import Candidate

namespace Decision
open GND

-- The exported rule visits approvals and looks each one up among the requests.
theorem policy_iff (p : Population) :
    holds (policy p) = true ↔ ∀ x ∈ approved p, x ∈ requested p := by
  unfold policy approved requested c2
  cases h : p.r2 with
  | nil => simp [holds]
  | cons a rest =>
    cases hall : (a :: rest).all (fun r => p.r0.contains r) <;>
      simp_all [holds]

-- The candidate visits the whole extent instead.
theorem candidate_iff (p : Population) :
    candidate p = true ↔ ∀ x ∈ extent p, x ∈ approved p → x ∈ requested p := by
  simp [candidate, List.all_eq_true, Classical.or_iff_not_imp_left]

-- Typing is what connects the two walks: every approval is a declared release.
theorem approved_in_extent (p : Population) (typed : wellTyped p = true) :
    ∀ x ∈ approved p, x ∈ extent p := by
  intro x hx
  simp only [wellTyped, Bool.and_eq_true, List.all_eq_true] at typed
  simpa [extent] using typed.2 x hx

theorem candidate_agrees :
    ∀ p : Population, wellTyped p = true → candidate p = holds (policy p) := by
  intro p typed
  rw [Bool.eq_iff_iff, candidate_iff, policy_iff]
  exact ⟨fun h x hx => h x (approved_in_extent p typed x hx) hx, fun h x _ hx => h x hx⟩

end Decision
