"""A stand-in for the airline's system. It counts every call that changes something."""
from gnd.gate import Gate, GateSettings
from gnd.trace import load_trace_model, load_trace_population

changes = []
#: reservation: cabin, insured, a flight was flown, checked bags, hours since booking
TRIPS = {"R1": ["economy", False, False, 2, 30], "R2": ["economy", True, False, 0, 400],
         "R3": ["economy", False, False, 0, 3], "R4": ["business", False, True, 1, 900]}


def look_up(arguments):
    cabin, insured, flown, bags, _ = TRIPS[arguments["reservation"]]
    return {"cabin": cabin, "insured": insured, "flown": flown, "bags": bags}


def hours_since_booking(arguments):
    return {"hours": TRIPS[arguments["reservation"]][4]}


def change_flights(arguments):
    changes.append("change_flights")
    TRIPS[arguments["reservation"]][2] = False  # the new flights are all in the future


def update_bags(arguments):
    changes.append("update_bags")
    TRIPS[arguments["reservation"]][3] = arguments["bags"]


def cancel_reservation(arguments):
    changes.append("cancel_reservation")


def open_session(name):
    policy = load_trace_model("airline_desk/model.orm.yaml")
    start = load_trace_population(policy, "airline_desk/start.pop.yaml")
    return Gate.open(f"sessions/{name}", policy, start, session=name,
                     settings=GateSettings(read_only={"look_up", "hours_since_booking"}))


def attempt(gate, call_id, tool, reservation, **more):
    """Preview one call, and run the tool only on a clear yes."""
    call = {"call_id": call_id, "op": tool.__name__, "bindings": {"reservation": reservation, **more}}
    decision = gate.preview(call)
    print(f"{call['op']} {reservation}: {decision.decision} ({decision.reason})", *decision.rules)
    if decision.decision != "allow":
        return decision
    return gate.dispatch(decision.permit, call, tool)
