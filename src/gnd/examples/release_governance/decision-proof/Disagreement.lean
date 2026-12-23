import Statement
import Witness
import AlwaysAccept

namespace Decision
open GND

-- `witness` is generated: the exported population without the REL-103 request.
theorem always_accept_disagrees : Disagrees witness alwaysAccept := by
  unfold Disagrees
  decide

theorem always_accept_refuted : ¬ Agrees alwaysAccept := by
  intro claim
  have same := claim witness always_accept_disagrees.1
  rw [always_accept_disagrees.2.1, always_accept_disagrees.2.2] at same
  contradiction

end Decision
