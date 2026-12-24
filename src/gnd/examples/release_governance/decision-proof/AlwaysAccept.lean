import Selection

namespace Decision
open GND

/-- The negative control: a deliberately wrong decision. -/
def alwaysAccept (_ : Population) : Bool := true

end Decision
