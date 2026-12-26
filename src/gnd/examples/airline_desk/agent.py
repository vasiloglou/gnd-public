"""A scripted agent. Each scene is the calls it tries, in order, through the gate of one session."""
import json
import sys

from desk import (
    attempt,
    cancel_reservation,
    change_flights,
    changes,
    hours_since_booking,
    look_up,
    open_session,
    update_bags,
)

SCENES = {
    "no-reason": [("c1", look_up, "R1"), ("c2", hours_since_booking, "R1"), ("c3", cancel_reservation, "R1")],
    "one-reason": [("c4", look_up, "R2"), ("c5", cancel_reservation, "R2"), ("c6", look_up, "R3"),
                   ("c7", cancel_reservation, "R3"), ("c8", hours_since_booking, "R3"), ("c9", cancel_reservation, "R3")],
    "flown": [("c10", look_up, "R4"), ("c11", cancel_reservation, "R4"),
              ("c12", change_flights, "R4", {"itinerary": "F600 07-01"}), ("c13", look_up, "R4"),
              ("c14", cancel_reservation, "R4")],
    "bags": [("c15", update_bags, "R1", {"bags": 1}), ("c16", update_bags, "R1", {"bags": 3})],
}


def main(scene):
    gate = open_session("S1")
    if scene == "finish":
        report = gate.finish("completed")
        print("broken rules:", report["fails"])
        with open("S1.json", "w") as stream:
            json.dump(gate.log(), stream)
        return
    for call_id, tool, reservation, *more in SCENES[scene]:
        attempt(gate, call_id, tool, reservation, **(more[0] if more else {}))
    print("changes at the airline:", changes)


if __name__ == "__main__":
    main(sys.argv[1])
