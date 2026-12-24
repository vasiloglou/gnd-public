# Second reading of the lifecycle scenarios

December 23, 2026. A Claude subagent read plan section 2 as committed at d99c1071 and the 63 lifecycle scenarios with every answer, reason and explanation removed and the names replaced by numbers. It ran no checker. It is the same model family as the first reader, so agreement shows that the contract is clear, not that it is right. The 33 policy rows were not part of this reading.

**Result.** 156 steps compared on decision, reason code and tool runs, plus three totals per scenario. Two differences, both reason codes in `named_lookup_is_judged_after`, where the contract had no fitting code. The decisions agreed. For the two races, only the number of runs was compared.

**One label changed.** Those two steps now say `audit-after`. Reason: the contract gained that code, because `rules-hold` claims too much and `no-rule-applies` is wrong.

**What the contract did not say, and now does:**

| Question from the reader | Answer added to plan section 2 |
|---|---|
| When are the arguments frozen? | At `preview`. `dispatch` compares the call it is given |
| Which code when a permit is both used and stale? | Fixed order: `foreign`, `altered`, `used`, `stale` |
| What happens when an entry or an outcome cannot be written? | Nothing runs, or the result is returned marked as not recorded |
| Does an end-of-session duty block the call that starts it? | No, it is pending until `finish` |
| Is `completed` refused when a duty was not met? | No, it is accepted and reported |
| Does a blocked request use up its call ID? | No |
| Is a missing result field a bad result? | No, it is recorded as missing. A wrong type or an undeclared field is |
| Does `recover` count as settling the call? | No |
| Which codes do refused host actions have? | None. They raise an error that names the cause |

No reader has checked the amended text, or the 23 scenarios added later: ten for milestone 21's contract and thirteen after the plan review.
