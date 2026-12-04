# NJ1 phase-close repairs and replacement freeze

The arithmetic grammar, workload population, scoring floors and product caps remain those approved in r5. The earlier [signed manifest](held-out-r5/manifest.json), [owner receipt](owner-signoff-r5.json), calibration directories and [reviewed sources](reviewed-r5-sources.zip) preserve the first experiment. The [original findings ledger](../../notes/reviews/phase-NJ1-r1/FINDINGS.md) is the repair checklist.

| Finding | Change and regression |
|---|---|
| F1. Reuse after a veto or invalid run | An exclusive SQLite transaction reserves the manifest, seed and input identities before either policy can start. A unique registry ID is bound into the signed packet. A second freeze on the same roster, a reused replay seed, a missing reservation or altered observations cannot ship. Exact regrading of a sealed run succeeds. Invalid history is loaded from the registry and recovery requires its repair receipts. A concurrent open experiment cannot overtake an unfinished one. |
| F2. Imported bytes absent from the identity | The cold worker uses an isolated, archived import tree. It includes tracked and local GND sources (including the modified verbalization module), the worker and the installed runtime dependency closure. Python starts with isolated mode and site startup disabled. The runtime descriptor binds the executable, libpython, standard library, platform, CPU, startup command and archive. A test inspects the transitive module path in the fresh interpreter and rejects a modified archive. |
| F3 and F5. Calibration and scope | Manifest construction requires an explicit calibration directory, independently checks its raw observations and source receipts, and binds the measurement setup. Reservation requires the matching setup and a scope consistent with the supplied owner receipt. The receipt and candidate route-domain attestation are trusted inputs. |
| F4. Sparse cutoff | Both exact methods support an optional nonnegative candidate budget. Exhaustion drops an unproved optimum. The joined result keeps completed direct rules and exposes the incomplete sparse result. Tests also swap amounts on two keys and rename and reorder a predictor. The frozen comparator runs the full search. |
| L1. Coincident boundary witnesses | The two sides of one threshold must identify different input bytes. A fixture can still serve both a control and one side of a boundary. |
| L3. Unsupported A/A cap | A censored call needs a monitor-attributed kill, a matching signal exit and measurements supporting the enforced limit. A successful one-byte exit labelled as a cap invalidates the replica. |
| F6 and F7. Rank coverage | The audit reconstructs the fixture, verifies its input hash, and rechecks its algebraic rank and augmented-rank certificate off the clock, including enumeration-only controls. The fast enumeration policy incurs no additional timed elimination. Persistent tests cover large-integer rank deficiency and inconsistency on both methods. |

The [regression cases](test_close_repairs.py) use development inputs and fabricated evaluations. The [calibration grader](calibrate.py) and [offline auditor](report.py) operate on the archived A/A observations. The [signoff brief](SIGNOFF-REFREEZE.md) describes the scope of the replacement approval.

## Runtime and evaluation state

The [runtime descriptor](runtime-04/runtime.json) identifies the [archived package](runtime-04/runtime.zip). Run commands from the repository root. A new calibration series uses its own directory and fresh seeds.

```sh
p=.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1
.venv/bin/python "$p/calibrate.py" calibration-NEW --runtime "$p/runtime-04"
.venv/bin/python "$p/report.py" "$p/calibration-NEW"
.venv/bin/python "$p/evaluation_manifest.py" /tmp/nj1-reproduction --calibration "$p/calibration-NEW"
```

For NJ3, use the [evaluation registry](evaluation-registry.sqlite3) from the approved manifest as the single authoritative journal. Preserve the live file with the evidence between runs. Backups are for recovery of the whole journal. A newly initialized database has a different identity. A lost reservation or missing observations must be accounted for before another collection. Close an interrupted run by scoring its available records, including an empty list if nothing was collected.

1. After signoff and the NJ2 route and boundary freeze, bind the owner receipt with `evaluation_manifest.binding` in `owner_signoff_sha256`. Include the approved manifest hash, measurement-setup hash, comparator ID, calibration receipt, candidate ID and route-domain evidence in the freeze.
2. Run `.venv/bin/python "$p/shipping_scorer.py" reserve MANIFEST FREEZE OWNER_RECEIPT` once before collection. Record the returned freeze digest with every observation. Reservation consumes these seeds, including after an interruption.
3. Run `.venv/bin/python "$p/shipping_scorer.py" score MANIFEST FREEZE CERTIFICATES ATTEMPTS.jsonl` to seal and grade the raw evidence. An incomplete experiment exits 2. Identical sealed evidence can be scored again for audit.


## Calibration and verification evidence

The first full series on this frozen comparator produced 2,120 correct completions. Sixteen replicas exceeded the noise limit, spanning two narrow controls, eleven wide controls, two decisions and one descriptive input. The worst difference used 2.134 times its allowance. The sampled one-minute host load ranged from 5.35 to 20.20. Development checks overlapped part of this rejected series. The replacement series uses fresh seeds after the checks finish. [Calibration 04](calibration-04/REPORT.md)

The phase guard run between calibration series returned 864 passed, two failed and two deselected. The failures match the previous close review: CLI parity for the separately edited `gnd verbalize model` interface and the missing review-tool reference under `.agents/skills`. Repository-wide Ruff also reproduced the nine existing findings in `my_rules.py`, `rules.py` and `rules_lqp.py`. The changed numeric modules, shipping scorer, frozen-runtime builder, evaluation registry, manifest generator and close regression file pass targeted Ruff.

The fresh-seed repeat used the same archived comparator and measurement sources. All 2,120 calls again completed correctly under the hard limits. In this series 190 of 212 replicas passed and 22 exceeded the timing-noise limit. The worst ratio was 4.080 on the descriptive 12-predictor, 10,000-key instance. Sampled one-minute load ranged from 4.62 to 17.91 even with no project tests running alongside the measurement. [Calibration 05](calibration-05/REPORT.md)

**Owner disposition.** Report the failed gate and prepare the [draft manifest](held-out-r5-refreeze-1/manifest.json). This packet carries `calibration_gate=failed` and cannot be reserved for evaluation. The [brief](SIGNOFF-REFREEZE.md) contains a proposed correctness-first milestone gate reflecting the owner's lower priority for speed. The approved r5 gate remains the basis of both reported results. The phase-close review has not been rerun.

The full-input collision check caught a two-key refusal with fresh seeds that regenerated the earlier signed input exactly. The held-out generator now gives refusal fixtures seed-derived integer key IDs on both sides of the join. Matched-key counts, numerical values and expected refusal reasons are preserved. The regression exercises 32 short fixtures. This affects the preparation of correctness-only inputs. Both timed A/A rosters used the frozen worker and its original generator.

Final focused verification passed all 173 cases in 69.79 seconds. The packet test reproduced the draft manifest and offline certificates byte for byte and verified that ordinary signoff-ready generation rejects the failed calibration. The draft manifest SHA-256 is `a65a9d5383429f6c5dc2463807c94ce898eb929aa1dc2821268748918685505c`. All 432 training and replay seeds for the 216 fixtures are disjoint from the 2,584 retained prior seeds, and their input hashes are disjoint from 1,276 earlier input hashes. The evaluation registry contains zero reservations. No policy was run on a held-out fixture.
