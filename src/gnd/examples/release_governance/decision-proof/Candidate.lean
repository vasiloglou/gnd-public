import Selection

namespace Decision
open GND

/-- Visit every release: if it is approved, it must have been requested. -/
def candidate (p : Population) : Bool :=
  (extent p).all fun x => !(approved p).contains x || (requested p).contains x

end Decision
