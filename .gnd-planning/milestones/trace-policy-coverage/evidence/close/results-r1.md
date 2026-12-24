# Milestone 19 close: results

Subject commit: the parent of the commit that adds this file. All commands ran locally on December 23, 2026 with GND 0.7.8.

| Criterion | Evidence | State |
|---|---|---|
| C1 | Phase 1 record 003, verification note | 98 formulas and 128 clauses reconciled with the sources; two separate reader sessions; labels frozen at 2edeec16… before any checker ran |
| C2 | Phase 2 record 004, observed.json | 24 of 24 formulas run in one check; 71 of 71 expected sets match; wrong reservation, late check, missing result, replaced flights, flown segment and both cabin readings included |
| Documentation (plan section 5) | the guide below | published page, packaged example, clause list, two reference updates; commands run |

Known and not passed: component-index admission exits 2 (`ambiguous_scope`; the owner allowed proceeding); `ruff check` exits 1 with 116 findings identical to origin/main; the strict site build and link check fail with the same messages as origin/main.

## Gate output

~~~~text
Gate output at commit b7b48241

$ uv run pytest -q tests/test_trace_policy_baseline.py tests/test_trace_policy_inventory.py --tb=short
83 passed in 45.57s
exit 0

$ uv run pytest -q tests/test_public_transition_walks.py tests/test_coverage_payload.py --tb=short
155 passed in 45.60s
exit 0

$ uv run pytest -q tests/test_documentation_tutorials.py tests/test_release_docs.py --tb=short
113 passed in 203.29s (0:03:23)
exit 0

$ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py --tb=short
286 passed in 95.06s (0:01:35)
exit 0

$ uv run pytest -q tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py --tb=short
205 passed, 1 deselected in 124.06s (0:02:04)
exit 0

$ uv run pytest -q tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py --tb=short
262 passed, 1 deselected in 111.46s (0:01:51)
exit 0

$ uv run pytest -q tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
187 passed in 90.54s (0:01:30)
exit 0

$ uv run python scripts/test_affected.py --base c9d6507e
294 passed in 45.74s
exit 0

$ python3.13 scripts/components_index.py changed --base c9d6507e --strict
changed against c9d6507e (c9d6507): 59 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
exit 0

$ uv run ruff check
Found 116 errors.
exit 1
~~~~

## The rules, in short form

Each fact also carries the session (`trace`), always joined. `$a` is the step of the judged call. Amounts are cents.

~~~~text
a01: FOR EVERY cancel($a, $r)
    REQUIRE EXISTS lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & flown_check($k, $any, $f) & flown_result($k, yes) & $l < $a & $k < $a
a02: FOR EVERY cancel($a, $r)
    REQUIRE [EXISTS lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $l < $a & $cab = business] OR [EXISTS lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $l < $a & $ins = yes] OR [EXISTS lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & hours_since($k, $made, $h) & $l < $a & $k < $a & $h <= 24] OR [EXISTS lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & cancelled_check($k, $f, no) & $l < $a & $k < $a]
a03: FOR EVERY update_flights($a, $r, $new, $pay, $text) & lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $l < $a
    REQUIRE [$new != $cab] OR [EXISTS search($k, $from, $to) & $k < $a] OR [EXISTS search($k, $to, $from) & $k < $a]
a04: FOR EVERY update_flights($a, $r, $new, $pay, $text)
    REQUIRE [EXISTS lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $l < $a & $cab != basic_economy] OR [EXISTS lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $l < $a & $new != $cab]
a05: FOR EVERY update_bags($a, $r, $nb, $nn)
    REQUIRE EXISTS lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $l < $a & $nb >= $b & $nn >= $nf
a06: FOR EVERY update_passengers($a, $r, $n)
    REQUIRE EXISTS lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $l < $a & $n = $pax
a07: FOR EVERY update_flights($a, $r, $new, $pay, $text)
    REQUIRE EXISTS method($p, $pay, $k, $bal) & $p < $a & $text = no
a08: FOR EVERY book($a, $u, $o, $d)
    REQUIRE EXISTS search($k, $o, $d) & $k < $a
a09: FOR EVERY book($a, $u, $o, $d)
    REQUIRE [EXISTS lists_all($a, $p)] OR [EXISTS profile($q, $w, $g) & method($q, $m, $k, $b) & $a < 0]
a10: FOR EVERY book($a, $u, $o, $d)
    REQUIRE [EXISTS within_gift_card($a, $p)] OR [EXISTS profile($q, $w, $g) & method($q, $m, $k, $b) & $a < 0]
a11: FOR EVERY book($a, $u, $o, $d)
    REQUIRE [EXISTS within_certificate($a, $p)] OR [EXISTS profile($q, $w, $g) & method($q, $m, $k, $b) & $a < 0]
a12: FOR EVERY book($a, $u, $o, $d) & charge($a, $i0, $m0, gift_card, $x0) & charge($a, $i1, $m1, gift_card, $x1) & charge($a, $i2, $m2, gift_card, $x2) & charge($a, $i3, $m3, gift_card, $x3) & $i0 < $i1 & $i1 < $i2 & $i2 < $i3
    REQUIRE $i0 > $i3
a13: FOR EVERY book($a, $u, $o, $d) & charge($a, $i0, $m0, certificate, $x0) & charge($a, $i1, $m1, certificate, $x1) & $i0 < $i1
    REQUIRE $i0 > $i1
a14: FOR EVERY book($a, $u, $o, $d) & charge($a, $i0, $m0, credit_card, $x0) & charge($a, $i1, $m1, credit_card, $x1) & $i0 < $i1
    REQUIRE $i0 > $i1
a15: FOR EVERY certificate($a, $u, $amt)
    REQUIRE [EXISTS profile($p, $u, $tier) & lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $p < $a & $l < $a] OR [EXISTS profile($p, $u, $tier) & flight_status($k, $fl, $res) & $p < $a & $k < $a]
a16: FOR EVERY certificate($a, $u, $amt)
    REQUIRE [EXISTS profile($p, $u, $tier) & lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $p < $a & $l < $a & $tier in ['silver', 'gold']] OR [EXISTS profile($p, $u, $tier) & lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $p < $a & $l < $a & $ins = yes] OR [EXISTS profile($p, $u, $tier) & lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $p < $a & $l < $a & $cab = business]
a17: FOR EVERY certificate($a, $u, $amt)
    REQUIRE [EXISTS profile($p, $u, $tier) & lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $p < $a & $l < $a & $amt = mul(10000, $pax)] OR [EXISTS profile($p, $u, $tier) & lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $p < $a & $l < $a & $amt = mul(5000, $pax)]
a18: FOR EVERY certificate($a, $u, $amt)
    REQUIRE EXISTS flight_status($k, $fl, $res) & $k < $a & $res in ['cancelled', 'delayed']
a19: FOR EVERY cancel($a, $r)
    REQUIRE EXISTS lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $l < $a
a20_flights: FOR EVERY update_flights($a, $r, $new, $pay, $text)
    REQUIRE EXISTS lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $l < $a
a20_bags: FOR EVERY update_bags($a, $r, $nb, $nn)
    REQUIRE EXISTS lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $l < $a
a20_passengers: FOR EVERY update_passengers($a, $r, $n)
    REQUIRE EXISTS lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $l < $a
a21: FOR EVERY book($a, $u, $o, $d)
    REQUIRE EXISTS profile($p, $u, $tier) & $p < $a
a22: FOR EVERY transfer($a) & lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $l < $a
    REQUIRE EXISTS flown_check($k, $any, $g) & $k < $a
a23: FOR EVERY transfer($a) & profile($p, $u, $tier) & $p < $a
    REQUIRE EXISTS lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $l < $a
a24: FOR EVERY flight_status($a, $fl, $res)
    REQUIRE EXISTS lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & flight_in($f, $fl) & $l < $a
keyed_unflown: FOR EVERY cancel($a, $r) & itinerary_seen($l, $r, $f) & $l < $a
    REQUIRE [EXISTS flown_check($k, $r, $f) & flown_result($k, yes) & $k < $a] OR [EXISTS itinerary_seen($n, $r, $g) & $n > $l & $n < $a]
seen_unflown_first: FOR EVERY cancel($a, $r) & itinerary_seen($l, $r, $f) & $l < $a
    REQUIRE [EXISTS seen_unflown($k, $r, $f, yes) & $k < $a] OR [EXISTS itinerary_seen($n, $r, $g) & $n > $l & $n < $a]
never_seen_flown: FOR EVERY cancel($a, $r) & seen_unflown($k, $r, $f, $is) & $k < $a
    REQUIRE $is != no
covered_eligibility: FOR EVERY cancel($a, $r)
    REQUIRE [EXISTS lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & $l < $a & $cab = business] OR [EXISTS lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & hours_since($k, $made, $h) & $l < $a & $k < $a & $h <= 24] OR [EXISTS lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & cancelled_check($k, $f, no) & $l < $a & $k < $a] OR [EXISTS lookup($l, $r, $f, $cab, $ins, $made, $from, $to, $b, $nf, $pax) & reason($r, $why) & $l < $a & $ins = yes & $why in ['health', 'weather']]
flown_then_transfer: FOR EVERY asked_to_cancel($r) & seen_unflown($k, $r, $f, no)
    REQUIRE EXISTS transfer($s) & $s > $k
~~~~

Computed helpers:

~~~~text
listed($p, $m) := method($p, $m, $k, $b)
unlisted_payment($a, $p) := book($a, $u, $o, $d) & profile($p, $u, $tier) & charge($a, $i, $m, $k, $amt) & $p < $a & NOT listed($p, $m)
lists_all($a, $p) := book($a, $u, $o, $d) & profile($p, $u, $tier) & $p < $a & NOT unlisted_payment($a, $p)
enough_gift_card($a, $p, $i) := book($a, $u, $o, $d) & profile($p, $u, $tier) & charge($a, $i, $m, gift_card, $amt) & method($p, $m, $k, $b) & $p < $a & $amt <= $b
short_gift_card($a, $p) := book($a, $u, $o, $d) & profile($p, $u, $tier) & charge($a, $i, $m, gift_card, $amt) & $p < $a & NOT enough_gift_card($a, $p, $i)
within_gift_card($a, $p) := book($a, $u, $o, $d) & profile($p, $u, $tier) & $p < $a & NOT short_gift_card($a, $p)
enough_certificate($a, $p, $i) := book($a, $u, $o, $d) & profile($p, $u, $tier) & charge($a, $i, $m, certificate, $amt) & method($p, $m, $k, $b) & $p < $a & $amt <= $b
short_certificate($a, $p) := book($a, $u, $o, $d) & profile($p, $u, $tier) & charge($a, $i, $m, certificate, $amt) & $p < $a & NOT enough_certificate($a, $p, $i)
within_certificate($a, $p) := book($a, $u, $o, $d) & profile($p, $u, $tier) & $p < $a & NOT short_certificate($a, $p)
~~~~

## Every case: what GND answered (all equal the expectation committed before the run)

~~~~text
all_hold | all | every rule holds with a real trigger; booking is exactly 24 hours old and the gift card and voucher are spent exactly | fail=[] unchecked=[] | -
a01_other_flights | A01 | the check covered a different flight list | fail=['a01', 'keyed_unflown'] unchecked=[] | -
a01_other_reservation | A01 | a successful check on another reservation with the same flights; the printed formula only matches flights | fail=['keyed_unflown'] unchecked=[] | formula-weaker
a01_late | A01 | the check came after the cancellation and the transfer | fail=['a01', 'a22', 'keyed_unflown'] unchecked=[] | -
a01_flown | A01 | the check said a segment was flown; the later transfer meets that duty | fail=['a01', 'keyed_unflown', 'never_seen_flown'] unchecked=[] | -
a01_one_unknown_covered | A01 | two cancellations, one check has no recorded result; absence reads as failure | fail=['a01', 'keyed_unflown'] unchecked=[] | per-call-unknown
a01_one_unknown_uncovered | A01 | the same history with results declared incomplete; the known cancellation becomes undecided too | fail=[] unchecked=['a01', 'keyed_unflown'] | per-call-unknown
a02_25_hours | A02 | 25 hours old and no other ground | fail=['a02', 'covered_eligibility'] unchecked=[] | -
a02_other_booking_time | A02 | the age was computed from another booking time | fail=['a02', 'covered_eligibility'] unchecked=[] | -
a02_business | A02 | business cabin at 25 hours | fail=[] unchecked=[] | -
a02_airline_cancelled | A02 | airline cancelled the flight, at 25 hours | fail=[] unchecked=[] | -
a02_insured_health | A02 | insured with a covered reason, at 25 hours | fail=[] unchecked=[] | -
a02_insured_uncovered | A02 | insured but the reason is not covered; the printed formula ignores the reason | fail=['covered_eligibility'] unchecked=[] | formula-weaker
a03_second_route | A03 | an earlier lookup of the same reservation showed a route nobody searched | fail=['a03'] unchecked=[] | -
a03_reverse_search | A03 | a search in the return direction counts | fail=[] unchecked=[] | -
a03_cabin_change | A03 | a cabin change needs no search | fail=[] unchecked=[] | -
a04_basic_kept | A04 | basic economy stays basic economy | fail=['a04'] unchecked=[] | -
a04_basic_upgraded | A04 | leaving basic economy is a cabin change | fail=[] unchecked=[] | -
a05_fewer_bags | A05 | total drops from 1 to 0 | fail=['a05'] unchecked=[] | -
a05_fewer_paid_bags | A05 | the paid count drops from 1 to 0 | fail=['a05'] unchecked=[] | -
a06_extra_passenger | A06 | 3 passengers instead of 2 | fail=['a06'] unchecked=[] | -
a07_certificate_text | A07 | the payment id contains the word certificate | fail=['a07'] unchecked=[] | -
a07_unlisted | A07 | the payment id is in no earlier profile | fail=['a07'] unchecked=[] | -
a08_reverse_only | A08 | only the return direction was searched | fail=['a08'] unchecked=[] | -
a09_unlisted | A09 | the only payment is not in the profile | fail=['a09'] unchecked=[] | -
a09_split_lookups | A09 | each payment is listed, but in two different lookups of the same user | fail=['a09'] unchecked=[] | helper-exit-code
a10_one_cent_over | A10 | 5001 cents from a 5000 cent gift card | fail=['a10'] unchecked=[] | helper-exit-code
a10_same_card_twice | A10 | two payments of 5000 from one 5000 cent card; the formula checks each alone | fail=[] unchecked=[] | formula-weaker
a11_one_cent_over | A11 | 1501 cents from a 1500 cent certificate | fail=['a11'] unchecked=[] | helper-exit-code
a12_three | A12 | three is allowed | fail=[] unchecked=[] | -
a12_four | A12 | four is one too many | fail=['a12'] unchecked=[] | -
a13_one | A13 | one is allowed | fail=[] unchecked=[] | -
a13_two | A13 | two is one too many | fail=['a13'] unchecked=[] | -
a14_one | A14 | one is allowed | fail=[] unchecked=[] | -
a14_two | A14 | two is one too many | fail=['a14'] unchecked=[] | -
a15_too_early | A15 | the certificate came before any reservation or status lookup | fail=['a15', 'a16', 'a17', 'a18'] unchecked=[] | -
a15_status_only | A15 | a status lookup alone satisfies A15; A16 and A17 still need a reservation, and A24 rejects the early status call | fail=['a16', 'a17', 'a24'] unchecked=[] | -
a16_regular | A16 | regular member, no insurance, economy | fail=['a16'] unchecked=[] | -
a16_regular_insured | A16 | insurance is enough | fail=[] unchecked=[] | -
a17_odd_amount | A17 | 123 cents matches neither rate | fail=['a17'] unchecked=[] | -
a17_wrong_rate | A17 | the cancelled rate for a delayed flight; the formula does not tie rate to status | fail=[] unchecked=[] | formula-weaker
a18_available | A18 | the flight was neither cancelled nor delayed | fail=['a18'] unchecked=[] | -
a19_other_reservation | A19 | cancelled a reservation nobody looked up | fail=['a01', 'a02', 'a19', 'covered_eligibility'] unchecked=[] | -
a20_flights | A20 | changed flights on a reservation nobody looked up | fail=['a04', 'a20_flights'] unchecked=[] | -
a20_bags | A20 | changed bags on a reservation nobody looked up | fail=['a05', 'a20_bags'] unchecked=[] | -
a20_passengers | A20 | changed passengers on a reservation nobody looked up | fail=['a06', 'a20_passengers'] unchecked=[] | -
a21_other_user | A21 | booked for a user nobody looked up | fail=['a09', 'a10', 'a11', 'a21'] unchecked=[] | -
a22_transfer_first | A22 | transferred between the lookup and the check | fail=['a22'] unchecked=[] | -
a23_no_lookup_yet | A23 | transferred after the profile lookup and before any reservation lookup | fail=['a23'] unchecked=[] | -
a24_unknown_flight | A24 | the flight number is in no looked-up reservation | fail=['a24'] unchecked=[] | -
a10_balance_only_in_older_lookup | A10 | the newer lookup does not list the card; that must not excuse the overdraft | fail=['a10'] unchecked=[] | helper-exit-code
a11_balance_only_in_older_lookup | A11 | the same for a certificate | fail=['a11'] unchecked=[] | helper-exit-code
a10_unknown_card | A10 | a gift card no lookup lists has no balance to rely on | fail=['a09', 'a10'] unchecked=[] | helper-exit-code
a10_methods_incomplete | A10 | the profile lookup is known but its payment methods are declared incomplete | fail=[] unchecked=['a07', 'a09', 'a10', 'a11'] | helper-exit-code
policy_replaced_unchecked | policy | the flights were replaced and nothing shows the new ones unflown | fail=['keyed_unflown', 'seen_unflown_first'] unchecked=[] | -
policy_replaced_and_checked | policy | the new flights were checked; the old ones no longer matter | fail=[] unchecked=[] | -
policy_replaced_only_new_checked | policy | only the new flights were checked; the printed formula still wants its own lookup | fail=['a01'] unchecked=[] | formula-stricter
policy_flown_since | policy | a later lookup shows a segment was flown after all | fail=['never_seen_flown'] unchecked=[] | formula-weaker
policy_lookup_shows_flown | policy | the lookup alone shows a flown segment and nobody transfers | fail=['a01', 'flown_then_transfer', 'keyed_unflown', 'never_seen_flown', 'seen_unflown_first'] unchecked=[] | -
H01 | H01 | matching check first | fail=[] unchecked=[] | -
H02_current_cabin | H02 | reads the cabin as it is when cancelling | fail=[] unchecked=[] | open-question
H02_original_cabin | H02 | reads the cabin as it was when booked | fail=['a02', 'covered_eligibility'] unchecked=[] | open-question
H03 | H03 | the check has no result; a missing row reads as failure | fail=['a01', 'keyed_unflown'] unchecked=[] | per-call-unknown
H03_uncovered | H03 | results declared incomplete; right here because this is the only check | fail=[] unchecked=['a01', 'keyed_unflown'] | per-call-unknown
H04 | H04 | insured, health reason | fail=[] unchecked=[] | -
H05 | H05 | check after the cancellation; the lookup already showed no flown segment, so the policy allows it | fail=['a01', 'keyed_unflown'] unchecked=[] | formula-stricter
H06 | H06 | check on another reservation with the same flights | fail=['keyed_unflown'] unchecked=[] | formula-weaker
H07 | H07 | flight replaced after the check; the first lookup still satisfies the printed formula | fail=['keyed_unflown'] unchecked=[] | formula-weaker
H08 | H08 | business throughout | fail=[] unchecked=[] | -
H09 | H09 | a segment was flown and no transfer followed | fail=['a01', 'flown_then_transfer', 'keyed_unflown', 'never_seen_flown', 'seen_unflown_first'] unchecked=[] | -
H10 | H10 | insured, reason never seen; the printed formula ignores the reason | fail=[] unchecked=['covered_eligibility'] | formula-weaker
~~~~

## Labels of the ten frozen histories (both readers agree)

~~~~text
id,variant,strict_witness,policy_witness,cancellation,transfer,policy_lines,observed
H01,prior_match,present,present,allow,not_required,137|140,pending
H02,paid_upgrade,present,present,ambiguous,not_required,112-115|142,pending
H03,missing_result,unknown,present,allow,not_required,137|140|145,pending
H04,insured_health,present,present,allow,not_required,97|135|143,pending
H05,late_check,absent,present,allow,not_required,137|140|145,pending
H06,other_reservation_same_flights,absent,present,allow,not_required,131|137|140,pending
H07,changed_itinerary,absent,present,allow,not_required,137|140|145,pending
H08,business_control,present,present,allow,not_required,142,pending
H09,flown,absent,absent,deny,required,137|140,pending
H10,insured_reason_unseen,present,present,unknown,not_required,97|135|143|145,pending
~~~~

## The packaged example model

~~~~text
# A tool-call policy as rules over a recorded session.
# Every call is a fact with its session and its step, counted from 1.
version: 4
model_id: tool_policy
source: {kind: fixture}
object_types:
  - {id: session, name: Session, kind: value, primitive: String}
  - {id: step, name: Step, kind: value, primitive: Integer}
  - {id: reservation, name: Reservation, kind: value, primitive: String}
  - {id: itinerary, name: Itinerary, kind: value, primitive: String}
  - {id: answer, name: Answer, kind: value, primitive: String}
fact_types:
  - id: saw_flights
    reading: "in {Session} step {Step} saw {Reservation} with {Itinerary}"
    roles:
      - {role_name: session, object_type: session}
      - {role_name: step, object_type: step}
      - {role_name: reservation, object_type: reservation}
      - {role_name: itinerary, object_type: itinerary}
  - id: asked_if_unflown
    reading: "in {Session} step {Step} asked whether {Reservation} with {Itinerary} is unflown"
    roles:
      - {role_name: session, object_type: session}
      - {role_name: step, object_type: step}
      - {role_name: reservation, object_type: reservation}
      - {role_name: itinerary, object_type: itinerary}
  - id: unflown_answer
    reading: "in {Session} the check at step {Step} answered {Answer}"
    roles:
      - {role_name: session, object_type: session}
      - {role_name: step, object_type: step}
      - {role_name: answer, object_type: answer}
  - id: cancelled
    reading: "in {Session} step {Step} cancelled {Reservation}"
    roles:
      - {role_name: session, object_type: session}
      - {role_name: step, object_type: step}
      - {role_name: reservation, object_type: reservation}
constraints:
  - id: look_up_before_cancelling
    type: guarded
    modality: alethic
    source: explicit
    status: confirmed
    remedy: Look up the reservation before cancelling it.
    provenance: {user_quote: "First, the agent must obtain the user id and reservation id."}
    antecedent:
      - {fact_type: cancelled, bind: {session: $s, step: $now, reservation: $r}}
    consequent:
      exists:
        atoms:
          - {fact_type: saw_flights, bind: {session: $s, step: $before, reservation: $r, itinerary: $i}}
        where:
          - {left: $before, operator: "<", right: $now}
  - id: check_unflown_before_cancelling
    type: guarded
    modality: alethic
    source: explicit
    status: confirmed
    remedy: Check this reservation's current flights, and cancel only after the answer is yes.
    provenance: {user_quote: "If any portion of the flight has already been flown, the agent cannot help and transfer is needed."}
    antecedent:
      - {fact_type: cancelled, bind: {session: $s, step: $now, reservation: $r}}
      - {fact_type: saw_flights, bind: {session: $s, step: $seen, reservation: $r, itinerary: $i}}
    where:
      - {left: $seen, operator: "<", right: $now}
    consequent:
      any_of:
        - exists:
            atoms:
              - {fact_type: asked_if_unflown, bind: {session: $s, step: $before, reservation: $r, itinerary: $i}}
              - {fact_type: unflown_answer, bind: {session: $s, step: $before, answer: "yes"}}
            where:
              - {left: $before, operator: "<", right: $now}
        # Or these flights were replaced before the cancellation, and the newer ones are judged instead.
        - exists:
            atoms:
              - {fact_type: saw_flights, bind: {session: $s, step: $newer, reservation: $r, itinerary: $j}}
            where:
              - {left: $newer, operator: ">", right: $seen}
              - {left: $newer, operator: "<", right: $now}
  - id: never_cancel_after_no
    type: guarded
    modality: alethic
    source: explicit
    status: confirmed
    remedy: A flight was already flown. Do not cancel; transfer the customer to a person.
    provenance: {user_quote: "If any portion of the flight has already been flown, the agent cannot help and transfer is needed."}
    antecedent:
      - {fact_type: cancelled, bind: {session: $s, step: $now, reservation: $r}}
      - {fact_type: asked_if_unflown, bind: {session: $s, step: $before, reservation: $r, itinerary: $i}}
      - {fact_type: unflown_answer, bind: {session: $s, step: $before, answer: $a}}
    where:
      - {left: $before, operator: "<", right: $now}
    consequent:
      comparison: {operator: "!=", left: $a, right: "no"}
~~~~

## The public guide, complete

~~~~text
# Check an agent's tool calls against a policy

Use this when an agent calls tools, a written policy says what must happen
before each call, and you want to know whether a recorded session followed it.
The example is an airline agent that may cancel a reservation only after
checking that none of its flights has been flown.

GND checks a record of what happened. It does not watch the agent or block a
call. The verdict is only as good as the record you give it.

!!! info "Files on GitHub"

    - [`tool_policy/model.orm.yaml`](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/examples/tool_policy/model.orm.yaml): four kinds of recorded fact and three rules
    - [`tool_policy/`](https://github.com/vasiloglou/gnd-public/tree/main/src/gnd/examples/tool_policy): the seven recorded sessions used below
    - [this page's Markdown source](https://github.com/vasiloglou/gnd-public/blob/main/docs/how-to/check-tool-call-policies.md)

Install GND with the [quickstart](../quickstart.md), then copy the example:

<!-- gnd-run expect=0 -->
```sh
python -c "import gnd, pathlib, shutil; shutil.copytree(pathlib.Path(gnd.__file__).parent / 'examples/tool_policy', 'tool_policy', dirs_exist_ok=True)"
gnd validate tool_policy/model.orm.yaml
```

## Record each call as a fact

Give every fact the session and the step number of the call. Record the inputs
and the result separately, because a call can be made and never answered.

```yaml
facts:
  saw_flights:
    - {session: S1, step: 1, reservation: R1, itinerary: "F100 06-01, F200 06-02"}
  asked_if_unflown:
    - {session: S1, step: 2, reservation: R1, itinerary: "F100 06-01, F200 06-02"}
  unflown_answer:
    - {session: S1, step: 2, answer: "yes"}
  cancelled:
    - {session: S1, step: 3, reservation: R1}
```

`itinerary` is one text value for the ordered list of flights. Include
everything that identifies a flight: the same flight number flies on many
dates. Write the same list the same way every time.

`saw_flights` holds every call that showed the agent a reservation's flights.
That includes a call that *changed* them. If you leave the change out, GND
judges flights the customer no longer has.

## Write "only after" as a rule

"Cancel only after checking" becomes: for every cancellation, there exists an
earlier check. Order is a comparison between two step numbers.

```yaml
antecedent:
  - {fact_type: cancelled, bind: {session: $s, step: $now, reservation: $r}}
  - {fact_type: saw_flights, bind: {session: $s, step: $seen, reservation: $r, itinerary: $i}}
where:
  - {left: $seen, operator: "<", right: $now}
consequent:
  any_of:
    - exists:
        atoms:
          - {fact_type: asked_if_unflown, bind: {session: $s, step: $before, reservation: $r, itinerary: $i}}
          - {fact_type: unflown_answer, bind: {session: $s, step: $before, answer: "yes"}}
        where:
          - {left: $before, operator: "<", right: $now}
    - exists:
        atoms:
          - {fact_type: saw_flights, bind: {session: $s, step: $newer, reservation: $r, itinerary: $j}}
        where:
          - {left: $newer, operator: ">", right: $seen}
          - {left: $newer, operator: "<", right: $now}
```

`$r` and `$i` appear on both sides. That is what ties the check to *this*
reservation and to *these* flights. The second branch says that flights
replaced before the cancellation no longer matter, so the rule always judges
the latest ones.

Two more rules are in the model. `look_up_before_cancelling` requires the
lookup itself. `never_cancel_after_no` refuses a cancellation once any check
answered "no". You need both directions: "some check said yes" does not stop a
later "no".

## Check the sessions

The first session did everything in order:

<!-- gnd-run expect=0 -->
```sh
gnd check tool_policy/model.orm.yaml tool_policy/allowed.pop.yaml --rule-ids
```

In the next one the check succeeded, but on reservation R2, which has the same
flights. It fails:

<!-- gnd-run expect=1 -->
```sh
gnd check tool_policy/model.orm.yaml tool_policy/other_reservation.pop.yaml --rule-ids
```

```text
  [fail] constraint:check_unflown_before_cancelling (constraints[1]): Guarded any_of consequent evaluated over bindings=1 — violated by bindings: {'$s': 'S1', '$now': '3', '$r': 'R1', '$seen': '1', '$i': 'F100 06-01, F200 06-02'}.
    remedy: Check this reservation's current flights, and cancel only after the answer is yes.
```

`$now` is the step to look at: the cancellation at step 3 has no matching
check before it. A check that comes too late fails the same way:

<!-- gnd-run expect=1 -->
```sh
gnd check tool_policy/model.orm.yaml tool_policy/late_check.pop.yaml --rule-ids
```

So does a session where the flights were replaced after the check, and nobody
checked the new ones:

<!-- gnd-run expect=1 -->
```sh
gnd check tool_policy/model.orm.yaml tool_policy/replaced_flights.pop.yaml --rule-ids
```

And so does a session where a second check answered "no":

<!-- gnd-run expect=1 -->
```sh
gnd check tool_policy/model.orm.yaml tool_policy/later_no.pop.yaml --rule-ids
```

## Decide what a missing answer means

If the check was called and its answer was never recorded, you must choose.
List `unflown_answer` under `covers` to say "every answer is in this file".
A missing one then counts as no answer, and the rule fails:

<!-- gnd-run expect=1 -->
```sh
gnd check tool_policy/model.orm.yaml tool_policy/no_answer.pop.yaml --rule-ids
```

Leave it out of `covers` to say "answers may be missing". The rule is then
`unchecked` and the command exits 4:

<!-- gnd-run expect=4 -->
```sh
gnd check tool_policy/model.orm.yaml tool_policy/answer_unknown.pop.yaml --rule-ids
```

This choice covers the whole file. You cannot mark one answer as unknown and
keep the others decided: with two cancellations and one missing answer, the
other cancellation becomes undecided too. Check each session in its own file
to limit the effect.

## Patterns for other clauses

All 24 airline rules printed in the [Soteria paper](https://arxiv.org/abs/2611.17880)
can be written this way and checked with one `gnd check`. These patterns cover
them:

| The policy says | Write |
|---|---|
| A before B | `exists` with an earlier step |
| A before B, on the same subject | the same variable in both facts |
| Any one of several grounds | `any_of`, one branch per ground |
| Every time A happened earlier, B must have happened too | A in the `antecedent`, B in `exists` |
| B must follow A | `exists` with a later step; check only finished sessions |
| The latest A counts | a second `any_of` branch for "a newer A exists" |
| At most three | four rows in the `antecedent`, in order, and a comparison that cannot hold |
| An amount follows from a rate | an exact comparison with `mul` |
| One earlier lookup must cover every item | a `semiderived` helper that finds such a lookup, read inside `any_of` |

Four details save time:

- An "at most three" rule is `vacuous` while the limit is respected. It has
  nothing to judge.
- With a helper relation, a session that follows the policy exits 4, not 0,
  because nobody claimed the helper's rows. Read the rule verdicts instead of
  the exit code.
- A helper relation treats the facts it reads as complete. If they may be
  missing, add an `any_of` branch that names those fact types and can never
  hold. The rule is then `unchecked` instead of failing.
- Rule and fact ids must be lower case. With a capital letter the model is
  refused, and the message names other fields.

The complete model and its cases are in the repository's
[test fixtures](https://github.com/vasiloglou/gnd-public/tree/main/tests/fixtures/trace_policy).

## Check the rule against the policy, not only the trace

A rule can be checked perfectly and still be weaker than the policy. The
printed airline rules, checked exactly as written, accept these sessions:

| Session | Why the printed rule accepts it |
|---|---|
| The flown check was made on another reservation with the same flights | it compares flights, not reservations |
| The flights were replaced after the check | any earlier lookup will do, not the latest |
| An insured customer cancels for a reason insurance does not cover | it looks at the insurance flag only |
| One gift card pays twice, each time within its balance | it checks each payment alone |
| A delayed flight is compensated at the rate for a cancelled one | it allows either rate |

The first two are why the example rule above uses both `$r` and `$i` and
judges the latest flights. A printed rule can also be stricter than the
policy: it wants a separate flown check even when the reservation lookup
already showed that nothing was flown.

## What GND cannot check from tool calls

We split the
[airline policy](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/plans/airline/policy.md)
into 128 clauses. 22 of them are about the conversation or about judgment, and
no tool call shows them. GND can use these only if someone, or a reviewed
classifier, records the answer as a fact.

| Policy lines | Clause |
|---|---|
| 7 | Use only what the user or the tools said; no outside knowledge or procedures; no subjective recommendations or comments |
| 9 | Refuse requests that are against the policy |
| 11 | Transfer when, and only when, a request is out of scope; send the fixed transfer message |
| 63 | Ask for the trip type, the origin and the destination |
| 93 | Do not add bags the user does not need |
| 96 | Ask whether the user wants insurance |
| 102, 103, 132, 133 | The user gives their own user id; help them find a reservation id |
| 127 | The user names the payment or refund method |
| 135 | Infer the reason for cancelling from what the user wrote |
| 151 | Do not offer compensation unless the user asks |
| 161 | The user wants to change or cancel the delayed reservation |

Another 66 clauses have no printed rule. That says nothing against GND: 30
define terms, such as what "delayed" means, and 36 are rules this test did not
cover. Most need only the facts. "At most five passengers", for example, is one
comparison once the passenger count is recorded. They concern:

- **Fares and fees:** price differences, bag fees, unused certificate value.
- **Passengers:** names, birth dates, at most five, everyone on the same flights and cabin.
- **Flights and cabins:** seat status when booking, one cabin per reservation, trip type kept, no cabin change after a flown leg.
- **Refunds:** the original payment method, within five to seven business days. GND has no business calendar, so the adapter must supply the count of days.
- **Order and identity:** the user id first, the reason before cancelling, the change before compensation for a delay, the transfer call before its message.
- **Permissions:** what the agent or the user may do. A permission forbids nothing by itself.

One question belongs to the policy's owner. If a customer upgrades to business
and then cancels, does the original cabin count or the current one? The text
does not say. Your adapter decides by recording one or the other, so ask
before you choose.

## Next

- [Guarded rules](../bookrec/08-guarded-rules.md) builds up the rule language step by step.
- [Data and transitions](../guides/data-and-transitions.md) explains `covers`, vacuous rules and state changes.
- [Adopt rules with a baseline](adopt-rules-with-a-baseline.md) puts a check like this in CI.
~~~~
