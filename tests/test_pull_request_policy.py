"""The required PR check must reject failed, skipped and missing acceptance jobs."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from ruamel.yaml import YAML

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('state', ['success', 'failure', 'cancelled', 'skipped', 'missing'])
@pytest.mark.parametrize('job', ['candidate', 'regression', 'installed'])
def test_required_check_fails_closed(job, state):
    workflow = YAML(typ='safe').load((ROOT / '.github/workflows/development.yml').read_text())
    gate = workflow['jobs']['phase2']
    assert set(gate['needs']) == {'candidate', 'regression', 'installed'}
    assert gate['if'] == 'always()'
    results = {name: {'result': 'success'} for name in gate['needs']}
    if state == 'missing':
        del results[job]
    else:
        results[job]['result'] = state
    script = gate['steps'][0]['run'].split("python - <<'PY'\n", 1)[1].rsplit('\nPY', 1)[0]
    run = subprocess.run([sys.executable, '-c', script], capture_output=True, check=False,
                         env={**os.environ, 'RESULTS': json.dumps(results)}, timeout=10)
    assert (run.returncode == 0) == (state == 'success')


def test_contribution_policy_requires_pull_requests():
    for name in ['AGENTS.md', 'CONTRIBUTING.md']:
        text = (ROOT / name).read_text()
        assert 'submit a pull request' in text
        assert 'Never push directly to main' in text


def test_installed_jobs_consume_same_candidate_without_rebuilding():
    workflow = YAML(typ='safe').load((ROOT / '.github/workflows/development.yml').read_text())
    installed = workflow['jobs']['installed']
    assert installed['needs'] == 'candidate'
    assert installed['strategy']['matrix']['include'] == [
        {'os': 'ubuntu-latest', 'python': '3.11'}, {'os': 'macos-latest', 'python': '3.13'}]
    assert installed['strategy']['matrix']['os'] == ['ubuntu-latest', 'macos-latest']
    assert installed['strategy']['matrix']['markers'] == ['not comparison_wheel', 'comparison_wheel']
    assert installed['steps'][-1]['env']['WHEEL_TESTS'] == '${{ matrix.markers }}'
    assert '-m "$WHEEL_TESTS"' in installed['steps'][-1]['run']
    scripts = '\n'.join(step.get('run', '') for step in installed['steps'])
    assert 'uv build' not in scripts
    assert 'candidate/SOURCE_COMMIT' in scripts
    assert 'tests/test_release_acceptance.py' in scripts
    assert any(step.get('with', {}).get('name') == 'candidate-${{ github.run_id }}'
               and step.get('uses', '').startswith('actions/download-artifact@')
               for step in installed['steps'])


def test_affected_runner_selects_component_and_changed_tests(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(ROOT / 'scripts'))
    import test_affected as runner

    monkeypatch.setattr(runner, 'ROOT', tmp_path)
    names = ['tests/test_new case.py', 'tests/fixtures/example/test_generated.py']
    for name in names:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
    components = [{'id': 'example', 'modules': 'src/example/', 'tests': 'tests/test_api.py'}]
    changed = {'src/example/sub/module.py', 'tests/test_deleted.py', *names}
    assert set(runner.selected_tests(changed, components)) == {
        *runner.SMOKE, 'tests/test_new case.py', 'tests/test_api.py'}


def test_push_workflow_runs_every_linux_shard_and_one_macos_job():
    from scripts import ci_shards

    matrix = YAML(typ='safe').load((ROOT / '.github/workflows/development.yml').read_text())[
        'jobs']['regression']['strategy']['matrix']
    assert matrix['os'] == ['ubuntu-latest']
    numbers = list(range(1, ci_shards.SHARDS + 1))
    assert matrix['shard'] == ("${{ fromJSON(github.event_name == 'push' && '"
                               + json.dumps(numbers, separators=(',', ':')) + "' || '[1]') }}")
    assert matrix['include'] == [{'os': 'ubuntu-latest', 'python': '3.11'},
                                 {'os': 'macos-latest', 'python': '3.13', 'shard': 1}]


def test_shards_cover_new_modules_and_preserve_order(monkeypatch, tmp_path):
    from types import SimpleNamespace
    from unittest.mock import Mock

    from scripts import ci_shards

    items = [SimpleNamespace(path=tmp_path / f"module_{i % 9}.py", index=i) for i in range(30)]
    timings = tmp_path / 'timings.json'
    timings.write_text('{"module_3.py": 100, "removed.py": 120}')
    monkeypatch.setattr(ci_shards, 'TIMINGS', timings)
    owners = {}
    seen = []
    for shard in range(1, ci_shards.SHARDS + 1):
        config = Mock(rootpath=tmp_path)
        config.getoption.return_value = shard
        selected = items.copy()
        ci_shards.pytest_collection_modifyitems(config, selected)
        deselected = config.hook.pytest_deselected.call_args.kwargs['items']
        assert selected and selected == [item for item in items if item not in deselected]
        for item in selected:
            assert owners.setdefault(item.path, shard) == shard
            seen.append(item.index)
    assert sorted(seen) == list(range(len(items)))
