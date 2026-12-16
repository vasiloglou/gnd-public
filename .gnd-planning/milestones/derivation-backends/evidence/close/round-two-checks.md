# Close review follow-up

## Mixed result budget

The original comparison checked the list form with a shared budget. This additional observation checks both forms on the same snapshot in each order. With two rows available the first head completes and the second returns output-limit without leaking rows. The request succeeds. Both default and explicit Python passed. Reproduce from the checkout root with uv run python - and the following input.

~~~python
from pathlib import Path
from tempfile import TemporaryDirectory
from gnd import api
from tests.test_prepared_derivations import _prepared_pair

with TemporaryDirectory() as folder:
    paths = _prepared_pair(Path(folder))
    for selection in ({}, {"backend": "python"}):
        with api.prepare_derivations(*paths, **selection) as snapshot:
            for names in (["eligible", "active"], ["active", "eligible"]):
                request = dict(fact_types=names, max_rows=2)
                items = snapshot.evaluate(**request)
                result = snapshot.evaluate_result(**request)
                print(selection, result)
                assert result == dict(backend="python", status="ok", reason=None, extensions=items)
                assert items == [
                    dict(fact_type=names[0], status="complete", rows=[{"id":"a"}, {"id":"b"}]),
                    dict(fact_type=names[1], status="output-limit"),
                ]
~~~

~~~
{} {'backend': 'python', 'status': 'ok', 'reason': None, 'extensions': [{'fact_type': 'eligible', 'status': 'complete', 'rows': [{'id': 'a'}, {'id': 'b'}]}, {'fact_type': 'active', 'status': 'output-limit'}]}
{} {'backend': 'python', 'status': 'ok', 'reason': None, 'extensions': [{'fact_type': 'active', 'status': 'complete', 'rows': [{'id': 'a'}, {'id': 'b'}]}, {'fact_type': 'eligible', 'status': 'output-limit'}]}
{'backend': 'python'} {'backend': 'python', 'status': 'ok', 'reason': None, 'extensions': [{'fact_type': 'eligible', 'status': 'complete', 'rows': [{'id': 'a'}, {'id': 'b'}]}, {'fact_type': 'active', 'status': 'output-limit'}]}
{'backend': 'python'} {'backend': 'python', 'status': 'ok', 'reason': None, 'extensions': [{'fact_type': 'active', 'status': 'complete', 'rows': [{'id': 'a'}, {'id': 'b'}]}, {'fact_type': 'eligible', 'status': 'output-limit'}]}
~~~

## Gate exceptions and timings

The owner approved only byte-identical Ruff findings for #27 as recorded in [intake](../../notes/auto-intake.md). The [baseline](../ruff-baseline.txt) has SHA-256 a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f. Both unchanged phase bases and the integrated lint log matched those bytes via cmp. Ruff exited 1 with 116 findings. No new findings were accepted.

The original concurrent logs again matched [direct](direct.txt) and [consumers](consumers.txt) byte for byte. They show 74 and 78 passes respectively in 33.94 seconds each.

## Fixture decision under auto=true

Accept the 180 added lines of tests/fixtures/derivation_backends/phase-2/dynamic-query-successor.json against the original estimate of zero. This is a delegated cost decision within the approved C2 requirement to preserve the exact live RF6 inventory. Two tests failed with the old counts. The successor binds the prior file and the exact added and removed syntax candidates. No new exemption, runtime feature or scope transfer. The integrated guards passed. Keep the original estimate visible.
