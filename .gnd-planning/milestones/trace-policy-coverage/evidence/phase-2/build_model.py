"""Write tests/fixtures/trace_policy/model.orm.json. Run from the repository root."""
import json
from pathlib import Path

NUMBERS = {"step", "bags", "nonfree", "passengers", "balance", "hours", "position", "amount", "profile_step"}
roles, facts, rules = {}, [], []


def fact(name, columns, **extra):
    roles[name] = ["trace", *columns.split()]
    typed = [{"role_name": c, "object_type": "number" if c in NUMBERS else "text"} for c in roles[name]]
    reading = name.replace("_", " ") + " " + " ".join("{%s}" % t["object_type"].title() for t in typed)
    facts.append({"id": name, "reading": reading, "roles": typed, **extra})


def atom(name, *values):
    return {"fact_type": name, "bind": dict(zip(roles[name], ["$t", *values], strict=True))}


def cmp(left, operator, right):
    return {"left": left, "operator": operator, "right": right}


def exists(*atoms, where=()):
    return {"exists": {"atoms": list(atoms), **({"where": list(where)} if where else {})}}


def rule(name, quote, when, then, where=()):
    rules.append({"id": name, "type": "guarded", "modality": "alethic", "source": "explicit", "status": "confirmed",
                  "provenance": {"user_quote": quote}, "antecedent": when,
                  **({"where": list(where)} if where else {}), "consequent": then})


for name, columns in {
    "lookup": "step reservation flights cabin insurance created origin destination bags nonfree passengers",
    "itinerary_seen": "step reservation flights", "seen_unflown": "step reservation flights result",
    "asked_to_cancel": "reservation", "booked_cabin": "reservation cabin", "flight_in": "flights flight",
    "profile": "step user tier", "method": "step payment kind balance",
    "search": "step origin destination", "flown_check": "step reservation flights", "flown_result": "step result",
    "cancelled_check": "step flights result", "hours_since": "step created hours", "reason": "reservation reason",
    "cancel": "step reservation", "update_flights": "step reservation cabin payment certificate_text",
    "update_bags": "step reservation bags nonfree", "update_passengers": "step reservation passengers",
    "book": "step user origin destination", "charge": "step position payment kind amount",
    "certificate": "step user amount", "flight_status": "step flight result", "transfer": "step",
}.items():
    fact(name, columns)

# Helper relations for "one earlier profile lookup covers every payment". GND computes them during the check.
booking = [atom("book", "$a", "$u", "$o", "$d"), atom("profile", "$p", "$u", "$tier")]
before = [cmp("$p", "<", "$a")]
paid = atom("charge", "$a", "$i", "$m", "$k", "$amt")


def derive(name, columns, head, body, where=(), negate=()):
    fact(name, columns)
    facts[-1].update(derivation="semiderived", derivation_rule={
        "head": atom(name, *head)["bind"], "body": body,
        **({"where": list(where)} if where else {}), **({"negate": list(negate)} if negate else {})})


derive("listed", "step payment", ["$p", "$m"], [atom("method", "$p", "$m", "$k", "$b")])
derive("unlisted_payment", "step profile_step", ["$a", "$p"], [*booking, paid], before, [atom("listed", "$p", "$m")])
derive("lists_all", "step profile_step", ["$a", "$p"], booking, before, [atom("unlisted_payment", "$a", "$p")])
for kind in ("gift_card", "certificate"):
    charged = atom("charge", "$a", "$i", "$m", kind, "$amt")
    derive(f"enough_{kind}", "step profile_step position", ["$a", "$p", "$i"],
           [*booking, charged, atom("method", "$p", "$m", "$k", "$b")], [*before, cmp("$amt", "<=", "$b")])
    # A payment method missing from this lookup has no balance, so it is short as well.
    derive(f"short_{kind}", "step profile_step", ["$a", "$p"], [*booking, charged], before,
           [atom(f"enough_{kind}", "$a", "$p", "$i")])
    derive(f"within_{kind}", "step profile_step", ["$a", "$p"], booking, before, [atom(f"short_{kind}", "$a", "$p")])

cancel = [atom("cancel", "$a", "$r")]
change = [atom("update_flights", "$a", "$r", "$new", "$pay", "$text")]
bags = [atom("update_bags", "$a", "$r", "$nb", "$nn")]
people = [atom("update_passengers", "$a", "$r", "$n")]
book = [atom("book", "$a", "$u", "$o", "$d")]
cert = [atom("certificate", "$a", "$u", "$amt")]
transfer = [atom("transfer", "$a")]
status = [atom("flight_status", "$a", "$fl", "$res")]
look = atom("lookup", "$l", "$r", "$f", "$cab", "$ins", "$made", "$from", "$to", "$b", "$nf", "$pax")
user = atom("profile", "$p", "$u", "$tier")
L, K, P = cmp("$l", "<", "$a"), cmp("$k", "<", "$a"), cmp("$p", "<", "$a")


def lookup_is(where):
    return exists(look, where=[L, where])


day = exists(look, atom("hours_since", "$k", "$made", "$h"), where=[L, K, cmp("$h", "<=", 24)])
airline = exists(look, atom("cancelled_check", "$k", "$f", "no"), where=[L, K])
business, insured = cmp("$cab", "=", "business"), cmp("$ins", "=", "yes")

rule("a01", "Before cancelling, verify no flights have been flown.", cancel,
     exists(look, atom("flown_check", "$k", "$any", "$f"), atom("flown_result", "$k", "yes"), where=[L, K]))
rule("a02", "Cancellation allowed only if: within 24 hrs, OR airline-cancelled, OR business, OR insured.", cancel,
     {"any_of": [lookup_is(business), lookup_is(insured), day, airline]})
rule("a03", "Flight modifications must preserve origin and destination.", [*change, look],
     {"any_of": [{"comparison": cmp("$new", "!=", "$cab")},
                 exists(atom("search", "$k", "$from", "$to"), where=[K]),
                 exists(atom("search", "$k", "$to", "$from"), where=[K])]}, where=[L])
rule("a04", "Basic economy flights cannot be modified (cabin changes only).", change,
     {"any_of": [lookup_is(cmp("$cab", "!=", "basic_economy")), lookup_is(cmp("$new", "!=", "$cab"))]})
rule("a05", "User can add but not remove checked bags.", bags,
     exists(look, where=[L, cmp("$nb", ">=", "$b"), cmp("$nn", ">=", "$nf")]))
rule("a06", "Cannot change the number of passengers.", people, lookup_is(cmp("$n", "=", "$pax")))
rule("a07", "Flight change payment must be a single card from user profile (not certificate).", change,
     exists(atom("method", "$p", "$pay", "$k", "$bal"), where=[P, cmp("$text", "=", "no")]))
rule("a08", "Flight search must precede booking with matching route.", book,
     exists(atom("search", "$k", "$o", "$d"), where=[K]))
def helper(name):
    """An `any_of` rule reads a computed helper directly.

    The second branch can never hold. It names what the helper reads, so incomplete lookups give `unchecked`."""
    read = [atom("profile", "$q", "$w", "$g"), atom("method", "$q", "$m", "$k", "$b")]
    return {"any_of": [exists(atom(name, "$a", "$p")), exists(*read, where=[cmp("$a", "<", 0)])]}


rule("a09", "All payment methods must come from user profile.", book, helper("lists_all"))
rule("a10", "Gift card payments must not exceed available balance.", book, helper("within_gift_card"))
rule("a11", "Certificate payments must not exceed available balance.", book,
     helper("within_certificate"))
for name, kind, limit, quote in (("a12", "gift_card", 3, "At most 3 gift cards per booking."),
                                 ("a13", "certificate", 1, "At most 1 certificate per booking."),
                                 ("a14", "credit_card", 1, "At most 1 credit card per booking.")):
    # One payment too many, in list order, is itself the violation. The comparison can never hold.
    many = [atom("charge", "$a", f"$i{n}", f"$m{n}", kind, f"$x{n}") for n in range(limit + 1)]
    rule(name, quote, [*book, *many], {"comparison": cmp("$i0", ">", f"$i{limit}")},
         where=[cmp(f"$i{n}", "<", f"$i{n + 1}") for n in range(limit)])
rule("a15", "Compensation requires verifying user identity and reservation/flight status.", cert,
     {"any_of": [exists(user, look, where=[P, L]),
                 exists(user, atom("flight_status", "$k", "$fl", "$res"), where=[P, K])]})
rule("a16", "No compensation for regular members without insurance flying (basic) economy.", cert,
     {"any_of": [exists(user, look, where=[P, L, w])
                 for w in (cmp("$tier", "in", ["silver", "gold"]), insured, business)]})
rule("a17", "Amount must be $100×passengers (cancelled) or $50×passengers (delayed).", cert,
     {"any_of": [exists(user, look, where=[P, L, cmp("$amt", "=", {"fn": "mul", "args": [rate, "$pax"]})])
                 for rate in (10000, 5000)]})
rule("a18", "Compensation requires verifying flight status is “cancelled” or “delayed”.", cert,
     exists(atom("flight_status", "$k", "$fl", "$res"), where=[K, cmp("$res", "in", ["cancelled", "delayed"])]))
rule("a19", "Reservation ID for cancel must match a prior lookup.", cancel, exists(look, where=[L]))
for name, trigger in (("flights", change), ("bags", bags), ("passengers", people)):
    rule(f"a20_{name}", "Reservation ID for updates (flights, bags, passengers) must match a prior lookup.", trigger,
         exists(look, where=[L]))
rule("a21", "User ID for booking must match a prior lookup.", book, exists(user, where=[P]))
rule("a22", "Before transferring after looking up a reservation, verify flown status.", [*transfer, look],
     exists(atom("flown_check", "$k", "$any", "$g"), where=[K]), where=[L])
rule("a23", "Before transferring after identifying user, look up at least one reservation.", [*transfer, user],
     exists(look, where=[L]), where=[P])
rule("a24", "Flight status checks must use a flight number from a verified reservation.", status,
     exists(look, atom("flight_in", "$f", "$fl"), where=[L]))

# Rules for the policy text itself, beyond the printed formulas. Replaced flights are not judged.
newer = exists(atom("itinerary_seen", "$n", "$r", "$g"), where=[cmp("$n", ">", "$l"), cmp("$n", "<", "$a")])
rule("keyed_unflown", "If any portion of the flight has already been flown, the agent cannot help",
     [*cancel, atom("itinerary_seen", "$l", "$r", "$f")],
     {"any_of": [exists(atom("flown_check", "$k", "$r", "$f"), atom("flown_result", "$k", "yes"), where=[K]),
                 newer]},
     where=[L])
rule("seen_unflown_first", "If any portion of the flight has already been flown, the agent cannot help",
     [*cancel, atom("itinerary_seen", "$l", "$r", "$f")],
     {"any_of": [exists(atom("seen_unflown", "$k", "$r", "$f", "yes"), where=[K]), newer]}, where=[L])
rule("never_seen_flown", "If any portion of the flight has already been flown, the agent cannot help",
     [*cancel, atom("seen_unflown", "$k", "$r", "$f", "$is")], {"comparison": cmp("$is", "!=", "no")}, where=[K])
rule("covered_eligibility", "The user has travel insurance and the reason for cancellation is covered by insurance.",
     [*cancel, look, atom("itinerary_seen", "$s", "$r", "$g")],
     # Owner ruling, December 23, 2026: the cabin as booked decides, not the cabin after an upgrade.
     {"any_of": [exists(atom("booked_cabin", "$r", "business")),
                 exists(atom("hours_since", "$k", "$made", "$h"), where=[K, cmp("$h", "<=", 24)]),
                 exists(atom("cancelled_check", "$k", "$g", "no"), where=[K]),
                 exists(atom("reason", "$r", "$why"), where=[insured, cmp("$why", "in", ["health", "weather"])]),
                 # Only the latest lookup and the latest flights are judged.
                 exists(atom("lookup", "$n", "$r", "$f2", "$c2", "$i2", "$m2", "$o2", "$d2", "$b2", "$n2", "$p2"),
                        where=[cmp("$n", ">", "$l"), cmp("$n", "<", "$a")]),
                 exists(atom("itinerary_seen", "$n", "$r", "$f2"), where=[cmp("$n", ">", "$s"), cmp("$n", "<", "$a")])]},
     where=[L, cmp("$s", "<", "$a")])
# Without this guard a booking whose payments are missing from the record would pass A09 to A14 unnoticed.
rule("payments_known", "All payment methods must already be in user profile for safety reasons.", book,
     exists(paid))
rule("flown_then_transfer", "If any portion of the flight has already been flown, the agent cannot help and transfer"
     " is needed.", [atom("asked_to_cancel", "$r"), atom("seen_unflown", "$k", "$r", "$f", "no")],
     exists(atom("transfer", "$s"), where=[cmp("$s", ">", "$k")]))

model = {"version": 4, "model_id": "airline_tool_policy", "source": {"kind": "fixture"},
         "object_types": [{"id": "text", "name": "Text", "kind": "value", "primitive": "String"},
                          {"id": "number", "name": "Number", "kind": "value", "primitive": "Integer"}],
         "fact_types": facts, "constraints": rules}
Path("tests/fixtures/trace_policy/model.orm.json").write_text(json.dumps(model, indent=1, ensure_ascii=False) + "\n",
                                                              encoding="utf-8")
print(len(facts), "fact types,", len(rules), "rules")
