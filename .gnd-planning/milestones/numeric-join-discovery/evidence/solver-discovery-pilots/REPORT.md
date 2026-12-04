# Two SAT and SMT discovery pilots

These exploratory runs used synthetic decisions and hand-specified candidate rules. They exercise a possible step after GND generates candidates. They used no reserved inputs or production dependencies. [Executable experiment](run.py) · [Recorded solver results](results.json)

## Which question separates the rules?

A Silver customer was denied an 18% discount on an $8,000 order. A Gold customer received it on a $12,000 order. Four policies explain those two decisions. The discount could require Gold status, an order of at least $10,000, either condition, or both conditions.

For each of the six competing pairs, Z3 sought a concrete order on which the decisions differed. MiniSat checked the Boolean tier and threshold choices. Exhaustive enumeration checked 400 possible orders per pair. All three found the same disagreement regions. An identical-policy control produced no distinguishing question. Given multiple concrete orders in a region, the SMT query favored round amounts.

| Allow 18% for Silver at $12,000? | Allow 18% for Gold at $8,000? | Surviving policy |
|---|---|---|
| Yes | Yes | Either condition |
| Yes | No | Order of at least $10,000 |
| No | Yes | Gold status |
| No | No | Both conditions |

Simulating each of the four policies as the respondent identified it in two questions, the minimum worst-case count for four alternatives with yes/no answers. No human was interviewed. Other policies outside this candidate set could fit the same answers.

## What does a proposed credit rule add?

Assume strategic customers receive net-60 terms and net-60 requires a score of at least 700. Within the declared score range of 600–750 and three Boolean fields, Z3 and enumeration agreed on all five satisfiability queries over 1,208 possible states.

- **Redundant.** Strategic accounts exist under the assumptions, and every such account already requires a score of at least 700.
- **Vacuous.** A proposed review requirement for strategic accounts below 680 has no reachable triggering account.
- **New restriction.** Raising the net-60 minimum to 720 would change decisions. For example, net-60 at a score of 700 is permitted under the existing rules.
- **Conflict.** Add the synthetic facts that an account is strategic, its score is 640 and it is under review. Z3 isolated the two accepted rules and the first two account facts. Removing any one of these four restores consistency. Review status is irrelevant to the conflict.

## What the experiments establish

A solver can convert ambiguity into a question, and a rule interaction into an explanation with a concrete example or a small conflicting set. Enumeration recovered the same logical results here. MiniSat sufficed for the discount choices once the amount threshold was expressed as a Boolean. Z3 directly represented the numeric threshold and generated a concrete amount. The pilots give no evidence yet about usefulness to human modelers, behavior on actual GND proposals, or comparative speed.

To reproduce, run `python run.py` with Python 3.12, `python-sat==1.9.dev25` and `z3-solver==5.4.1.0` in a separate environment. The script checks solver decisions against the reference cases. Concrete witnesses may vary across solver versions.
