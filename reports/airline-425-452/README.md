# Airline verification research archive

18 December 2026 · [#425, execution policy](https://github.com/vasiloglou/gnd-public/issues/425) · [#452, Lean decision equivalence](https://github.com/vasiloglou/gnd-public/issues/452)

**Start with the [full replay](airline-200/findings.md) and [mutation findings](airline-mutations/findings.md).** The tables and checker outputs are already here. No setup or rerun is needed to review them. These are offline experiments on a finite projection of tool histories. Neither issue has been implemented or certified by this work.

## Where to resume

**#425.** Keep historical audit findings separate from the decision to dispatch a new call. In [the four retry probes](airline-200/retry.jsonl), omitting earlier blocked calls changed later decisions. A live monitor still needs a trustworthy record of proposals, actual results and provenance. The [Airline model](airline/model.orm.json) checks snapshots of facts supplied by an adapter. It cannot observe a call or prevent dispatch by itself.

**#452.** The first proof remains the small release example in the [Lean tutorial](../../docs/runtimes/lean.md). The [existing proofs](../../src/gnd/examples/release_governance/Proofs.lean) establish redundancy. The proposed theorem asks for Boolean equality between an independent decision and the predicate selected by `approved_requested` for every well-typed population, without assuming the other policy rules. The planned negative control removes only the request for REL-103. No new Lean proof, generated Lean bundle or release replay was produced in the Airline experiments.

**Where the two meet.** Before proving a production gate correct, choose the observable result. For [task 8, trial 0, step 8](airline-mutations/cases.csv), find `8/0:8:unknown_payment`. Both systems rejected the proposal, but the independently evaluated rule sets differed. The [missing-key probe](airline-mutations/missing-key.csv) explains why decision equality alone cannot guarantee the same repair advice. See [the original findings on #425](https://github.com/vasiloglou/gnd-public/issues/425#issuecomment-7832382322).

## Evidence index

| Run | Inputs and method | Saved evidence |
|---|---|---|
| [Synthetic model](airline/README.md) | [Builder](airline/airline.py), [rule map](airline/mapping.md), [29-rule model](airline/model.orm.json), [five extra policy checks](airline/policy.orm.json) | [18 original results](airline/results.json), [9 companion results](airline/policy-results.json), [log](airline/run.log), populations, verbalizations and two complete reports |
| [Selected replay](replay/README.md) | Three Soteria fixtures and eleven selected τ² executions | [82 steps](replay/steps.md), [rule verdicts](replay/rules.csv), both raw checker streams |
| [Full replay](airline-200/findings.md) | All 200 simulations in the pinned GPT-4.1 file. This includes the eleven above and excludes the three Soteria fixtures. | [1,531 proposals](airline-200/steps.csv), [44,399 rule rows](airline-200/rules.csv), [scope differences](airline-200/discrepancies.csv), [coverage](airline-200/coverage.csv), [profiling](airline-200/profiling/guard.jsonl) |
| [Mutation replay](airline-mutations/findings.md) | [Exact changes](airline-mutations/cases.json) to recorded proposals with their earlier history intact. No execution of mutated calls. | [301 comparisons](airline-mutations/cases.csv), [13 target rules](airline-mutations/targets.csv), [all verdicts](airline-mutations/rules.csv), [32 solver probes](airline-mutations/missing-key.csv) |

Full replay findings count **143** whole-history versus action-scope differences and **four** current-occurrence versus action-scope differences. All prefix failure sets matched. Across mutations, all 174 negative decisions and 127 controls agreed. On 16 unknown payment IDs, SpecGuard's individual balance predicates reported additional failures. The combined guard stops at the first failure. All 29 rules now have at least one negative example across both datasets. This is empirical coverage, not an equivalence proof.

## Integrity and reproduction

From this directory, `shasum -a 256 -c SHA256SUMS` verifies the archived files. Keep each run in a separate scratch copy when reproducing it. The scripts overwrite local results. In particular, do not mix the selected and full replay adapters. The mutation run includes its own frozen copies of the full replay's steps and coverage. No live airline or model calls are needed.

- [Synthetic instructions](airline/README.md) use [GND 0.7.4 at b6a9f881](https://github.com/vasiloglou/gnd-public/tree/b6a9f8817d73c5357795917ce5cc964c14c7130a). To regenerate the mapping rows, put the pinned Airline spec source beside [map.py](airline/map.py) and run it after the builder. It emits table rows without the Markdown header.
- Follow the individual guides for [selected replay](replay/REPRODUCE.md), [full replay](airline-200/README.md) and [mutations](airline-mutations/README.md). The dependency lists record the observed versions. The full run's [profiling variant](airline-200/profiling/) was reconstructed from the original instrumentation and full replay adapter. Run it separately with the full run's prepared samples, model, Soteria and τ² directories and Python environment. The standard full replay uses the four part files.
- Upstream repositories, raw benchmark conversations, virtual environments and credentials are excluded. Obtain the inputs from the pinned sources below. [UPSTREAM.sha256](UPSTREAM.sha256) uses paths relative to a scratch run with the two source checkouts in `sot/` and `tau/`. Check the files before copying the results file to `official.json`.

| Source | Pinned input |
|---|---|
| [Soteria 63fa3b3](https://github.com/TrustedAgents/Soteria/tree/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4) | [Policy](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/plans/airline/policy.md), [registered predicates](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/benchmarks/tau2-bench/airline_specs.py), [three sample traces](https://github.com/TrustedAgents/Soteria/blob/63fa3b383c8a13d1124f055dc51f052ec7ef7ab4/tests/fixtures/trace_samples.json) |
| [τ² 11f4d1d](https://github.com/AD1024/tau2-bench/tree/11f4d1d976c01212b2e3255eab6e3acd007e5143) | [GPT-4.1 Airline, four trials per task](https://github.com/AD1024/tau2-bench/blob/11f4d1d976c01212b2e3255eab6e3acd007e5143/data/tau2/results/final/gpt-4.1-2025-04-14_airline_default_gpt-4.1-2025-04-14_4trials.json), Git blob `f4847076cbf6e509098d22fbf26ff26a7f2b4603` |
