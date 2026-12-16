# C1 refactoring review

Keep generated models separate from observations, the independent comparator and the pytest controls. These are test-only modules. Do not extend the public parity oracle or import the optional engines. The private observation uses the snapshot selection seam and must be exercised again if C2 changes dispatch. The expected file remains handwritten. The private supplement records distinct observations for opaque and uncovered negative cases. Moving the comparator to runtime would couple the independent check to the implementation under test.

In the first candidate a tampered digest, a wrong public head and a hidden row passed. Recheck those at the observation boundary and keep the private role and row checks separate. A wrong-width canary exercises arity alone. Use the declared arity to reach the row comparison. No new runtime module, query exception, alias or import allowance.
