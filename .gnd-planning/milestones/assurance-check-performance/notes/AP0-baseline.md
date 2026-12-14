# AP0 baseline for issue 424

Measured on 2026-12-11 using the runtime tree at 69abaffb. The benchmark and test commits through 06653874 leave src/gnd byte-identical to that revision. The public PyPI 0.7.1 wheel on Python 3.13 has no bundled evidence directory and its evidence loader returns unavailable. The paired development workload uses Python 3.14.3 and the bundled approvals model with loaded inputs.

| API | Installed, five batch means, median [min, max] ms/check | Authenticated synthetic fixture, three batch means, median [min, max] ms/check |
|---|---|---|
| gnd.api.check | 50.00 [40.80, 50.49] | 100.91 [92.46, 101.46] |
| EvaluationSession.check | 53.45 [45.37, 60.77] | 101.63 [98.46, 114.04] |

The primary measurements are in [isolated-baseline.jsonl](../evidence/AP0/isolated-baseline.jsonl), 22 rows. Each installed timing batch has 200 checks after an initial call and one warm-up. Each synthetic timing batch has three. A prior [run](../evidence/AP0/baseline.jsonl) overlapped the test suite and is retained separately. Reproduce from the repository root with the project interpreter and the [replay script](../evidence/AP0/replay.py), passing a new JSONL output path. AP2 compares its corresponding batches to the isolated run.

On each public route without evidence, 200 profiled warm calls minted 200 executions and made 200 full producer walks. The independent 30-call profile produced the same ratio. With available synthetic evidence, each warm call made one producer walk and one fingerprint walk. Neither warm workload needed a full evidence load. Public report SHA-256 values are in the raw data.

## Execution consumers

- The ordinary Python check ends by returning the payload from the checking service. EvaluationSession.check calls this public route inside a reuse transaction.
- check_with_receipt builds a separate pre-state capability from the checked report, branches, model and population. Existing TP3 tests require payload and trace parity, and transitions rely on the pre-state receipt bindings.
- CLI check and transition commands pass result.execution to prepare_execution. The transport uses the execution band and identity when attaching process evidence to feedback. These paths require their existing capability semantics.
- Unavailable evidence still produces uncovered applicable scope IDs and reports a semantic decision. Returning an empty assurance block would change the public report. A report-only optimization must keep scope derivation and the branch trace, and must still consult current evidence so an installation can recover.

## Verification and review status

The affected selector including the cache tests and project structure guards returned **1142 passed, 2 deselected in 290.00s**. The five benchmark tests passed, including direct/session parity across changed populations and nested evidence mutation followed by restoration. Changed-file Ruff exited 0. Whole-repository Ruff reported 116 diagnostics across ten files, all byte-identical to the baseline. The full lint gate remains outstanding.

AP0 awaits independent phase review. The platform rejected transfer to the separate Claude reviewer because the selected light panel covers plan and milestone-close review. The local review brief is ready. No phase approval or speedup is claimed here.

## Re-verification on 2026-12-13

The [first review](reviews/phase-AP0-r1/FINDINGS.md) challenged the
distinction between an installed package and the editable baseline.
At `9b91c222` the following command was run twice from the repository
root, replacing ROUTE with direct and session. The [two profiles](../evidence/AP0/wheel-check.jsonl)
came from an offline cached install outside the checkout.

```sh
uv run --offline --no-project --python 3.13 --with get-nick-done==0.7.1 python -I tools/measure_assurance_check.py --route ROUTE --mode installed --count 2 --profile
```

Both runs matched the original direct report digest, including all 61
uncovered scope IDs. The [comparison](reviews/phase-AP0-r1/FINDINGS.md#wheel-comparison)
identifies differences in the 0.7.2 tree. The scan pattern and public report
carry over on this workload. Use the paired source revisions to compare
timings. Never compare the two installation types as a speedup.

Each profile covers measured calls only. Cold and warm-up calls are separate.
The CLI can also call `assurance.transport.producer_identity` when emitting a
live receipt. That path reads production identity and the interpreter. The
Python workload emits no such receipt. AP1 must preserve that binding.
