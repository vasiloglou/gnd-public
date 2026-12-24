"""A stand-in for the airline's system. It counts every call that reaches it."""
from gnd.gate import Gate, GateSettings
from gnd.trace import load_trace_model, load_trace_population

runs = []
FLIGHTS = {"R1": ("F100 06-01, F200 06-02", False), "R2": ("F300 05-10, F400 06-09", True)}


def check_flown(arguments):
    runs.append("check_flown")
    itinerary, flown = FLIGHTS[arguments["reservation"]]
    return {"itinerary": itinerary, "flown": flown}


def cancel_reservation(arguments):
    runs.append("cancel_reservation")


def cancel_and_time_out(arguments):
    runs.append("cancel_reservation")
    raise TimeoutError("no answer from the airline")


def open_session(name):
    policy = load_trace_model("gated_agent/model.orm.yaml")
    start = load_trace_population(policy, "gated_agent/start.pop.yaml")
    return Gate.open(f"sessions/{name}", policy, start, session=name,
                     settings=GateSettings(read_only={"check_flown"}))


def attempt(gate, call_id, tool, reservation, operation=None):
    """Preview one call, and run the tool only on a clear yes."""
    call = {"call_id": call_id, "op": operation or tool.__name__, "bindings": {"reservation": reservation}}
    decision = gate.preview(call)
    print(f"{call['op']} {reservation}: {decision.decision} ({decision.reason})", *decision.rules)
    if decision.decision != "allow":
        return decision
    return gate.dispatch(decision.permit, call, tool)
