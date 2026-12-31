"""Only a confirmed dev-tools-only change may skip distribution acceptance."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from ruamel.yaml import YAML

ROOT = Path(__file__).resolve().parents[1]


def run_gate(gate, results):
    return subprocess.run(
        ['bash', '-e', '-c', gate['steps'][0]['run']], capture_output=True, check=False,
        env={**os.environ, 'RESULTS': json.dumps(results)}, timeout=10,
    ).returncode


@pytest.mark.parametrize('devtools_only', ['true', 'false'])
@pytest.mark.parametrize('state', ['success', 'failure', 'cancelled', 'skipped', 'missing'])
@pytest.mark.parametrize('job', ['candidate', 'regression', 'installed'])
def test_required_check_fails_closed(job, state, devtools_only):
    workflow = YAML(typ='safe').load((ROOT / '.github/workflows/development.yml').read_text())
    gate = workflow['jobs']['phase2']
    assert set(gate['needs']) == {'candidate', 'regression', 'installed'}
    assert gate['if'] == 'always()'
    results = {name: {'result': 'success'} for name in gate['needs']}
    results['candidate']['outputs'] = {'devtools_only': devtools_only}
    if devtools_only == 'true':
        results['installed']['result'] = 'skipped'
    expected = results[job]['result']
    if state == 'missing':
        del results[job]
    else:
        results[job]['result'] = state
    assert (run_gate(gate, results) == 0) == (state == expected)


@pytest.mark.parametrize('outputs', [{}, {'devtools_only': ''}, {'devtools_only': 'yes'}])
def test_missing_or_invalid_scope_cannot_authorize_a_skip(outputs):
    workflow = YAML(typ='safe').load((ROOT / '.github/workflows/development.yml').read_text())
    gate = workflow['jobs']['phase2']
    results = {name: {'result': 'success'} for name in gate['needs']}
    results['candidate']['outputs'] = outputs
    results['installed']['result'] = 'skipped'
    assert run_gate(gate, results) != 0


def test_distribution_scope_controls_only_build_and_installed_jobs():
    jobs = YAML(typ='safe').load((ROOT / '.github/workflows/development.yml').read_text())['jobs']
    candidate = jobs['candidate']
    assert candidate['outputs'] == {'devtools_only': '${{ steps.scope.outputs.devtools_only }}'}
    checkout, python, scope, uv, build, upload = candidate['steps']
    assert checkout['with']['fetch-depth'] == 0
    assert checkout['with']['ref'] == '${{ github.event.pull_request.head.sha || github.sha }}'
    assert all('if' not in step for step in (checkout, python, scope))
    assert scope['id'] == 'scope'
    assert scope['env']['BASE_SHA'] == '${{ github.event.pull_request.base.sha || github.event.before }}'
    assert scope['run'] == 'python -I -B scripts/ci_distribution.py >> "$GITHUB_OUTPUT"'
    assert all(step['if'] == "steps.scope.outputs.devtools_only != 'true'"
               for step in (uv, build, upload))
    assert jobs['installed']['if'] == "needs.candidate.outputs.devtools_only != 'true'"
    assert 'if' not in jobs['regression']
    assert 'needs' not in jobs['regression']


@pytest.fixture
def distribution_repo(tmp_path, monkeypatch):
    from scripts import ci_distribution

    monkeypatch.chdir(tmp_path)

    def git(*args):
        return subprocess.check_output(['git', *args], text=True).strip()

    def commit(changes):
        for name, text in changes.items():
            path = tmp_path / name
            if text is None:
                path.unlink()
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
        git('add', '-A')
        git('commit', '-qm', 'fixture')
        return git('rev-parse', 'HEAD')

    git('init', '-q', '-b', 'main')
    git('config', 'user.name', 'CI fixture')
    git('config', 'user.email', 'ci@example.invalid')
    git('config', 'commit.gpgSign', 'false')
    git('config', 'core.hooksPath', os.devnull)
    base = commit({
        '.devtools-receipt.json': json.dumps({'files': {
            'scripts/components_index.py': {}, '.codex/skills/components/SKILL.md': {},
        }}),
        '.claude/settings.json': '{"extraKnownMarketplaces":{"dvt":{"ref":"old"}}}',
        '.codex/config.toml': '[plugins."dvtm@dvt"]\nenabled = true\n',
        'src/gnd/api.py': 'product',
        'scripts/components_index.py': 'index',
    })
    return git, commit, base, ci_distribution.devtools_only


def test_devtools_changes_and_mixed_renames(distribution_repo):
    _, commit, base, only = distribution_repo
    assert not only('push', base)  # empty diff
    commit({
        '.claude/settings.json': '{"extraKnownMarketplaces":{"dvt":{"ref":"new"}}}',
        '.codex/config.toml': '[plugins."dvtm@dvt"]\nenabled = false\n',
        '.codex/skills/components/SKILL.md': 'updated',
        '.devtools/project.md': 'guide',
        'scripts/components_index.py': 'updated',
    })
    assert only('pull_request', base)
    assert only('push', base)
    assert not only('push', '0' * 40)
    assert not only('pull_request', '0' * 40)
    assert not only('unknown', base)
    commit({'src/gnd/api.py': None, '.devtools/a\nb.py': 'product'})
    assert not only('pull_request', base)
    assert not only('push', base)


@pytest.mark.parametrize('name, content', [
    ('src/gnd/skills/gnd/SKILL.md', 'packaged'),
    ('scripts/ci_distribution.py', 'classifier'),
    ('.github/workflows/development.yml', 'workflow'),
    ('.claude/skills/gnd/SKILL.md', 'unmanaged'),
    ('.claude/settings.json', '{"extraKnownMarketplaces":{"another":{}}}'),
    ('.codex/config.toml', '[plugins."other"]\nenabled = true\n'),
    ('.claude/settings.json', '{'),
    ('pyproject.toml', 'build'),
])
def test_proposed_receipt_cannot_expand_scope(distribution_repo, name, content):
    _, commit, base, only = distribution_repo
    commit({'.devtools-receipt.json': json.dumps({'files': {name: {}}}), name: content})
    assert not only('pull_request', base)


def test_pr_uses_merge_base_and_push_uses_before(distribution_repo):
    git, commit, base, only = distribution_repo
    advanced = commit({'src/gnd/api.py': 'changed upstream'})
    git('checkout', '-qb', 'topic', base)
    commit({'.devtools/project.md': 'guide'})
    assert only('pull_request', advanced)
    assert not only('push', advanced)
    commit({'src/gnd/api.py': 'changed on topic'})
    commit({'.devtools/project.md': 'later tooling change'})
    assert not only('pull_request', advanced)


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
    _check_shard_membership(monkeypatch, tmp_path, measured=False)


def test_shards_cover_measured_modules_and_preserve_order(monkeypatch, tmp_path):
    _check_shard_membership(monkeypatch, tmp_path, measured=True)


def _check_shard_membership(monkeypatch, tmp_path, *, measured):
    from types import SimpleNamespace
    from unittest.mock import Mock

    from scripts import ci_shards

    items = [SimpleNamespace(path=tmp_path / f"module_{i % 9}.py", index=i,
                             nodeid=f"module_{i % 9}.py::case[{i}]") for i in range(30)]
    timings = tmp_path / 'timings.json'
    data = {'module_3.py': 100, 'removed.py': 120}
    if measured:
        data = {'version': 1, 'revision': 'revision', 'run': 'training', 'profile': 'Linux-3.11',
                'modules': {'module_3.py': {
                    'nodes': [item.nodeid for item in items if item.index % 9 == 3],
                    'seconds': 100}}}
    timings.write_text(json.dumps(data))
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


def test_shard_replay_uses_common_measured_costs():
    from scripts import ci_shards as ci

    # Python 3.11 JUnit module totals from the measured seven-module sample.
    sample = [
        ('rf5_commands', 263, 8.173), ('rof4_accept_identities', 79, 11.829),
        ('rf9_repairs', 44, 23.200), ('pull_request_policy', 20, 0.817),
        ('rf6_query_policy', 17, 35.423), ('rf8_structure', 7, 10.688),
        ('disclosure_docs', 6, 0.061),
    ]
    counts = {name: count for name, count, _ in sample}
    selection = [[f'{name}::case[{i}]', name]
                 for name, count, _ in sample for i in range(count)]
    timings = {'version': 1, 'revision': 'sample', 'run': 'training', 'profile': '3.11',
               'modules': {name: {'nodes': [f'{name}::case[{i}]' for i in range(count)],
                                  'seconds': seconds} for name, count, seconds in sample}}
    costs = {name: seconds for name, _, seconds in sample}
    baseline = ci.module_shards(counts, {})
    assert max(ci.schedule_loads(baseline, costs)) == pytest.approx(46.928)
    # An unseen module has a synthetic control cost, not a claimed measurement.
    counts['unseen'] = 1
    selection.append(['unseen::new', 'unseen'])
    costs['unseen'] = 0.2
    baseline = ci.module_shards(counts, {})
    candidate = ci.module_shards(counts, timings, selection)
    assert candidate == ci.module_shards(counts, timings, selection)
    before = max(ci.schedule_loads(baseline, costs))
    after = max(ci.schedule_loads(candidate, costs))
    assert after < before
    assert before - max(ci.schedule_loads(baseline, costs)) == 0
    weights = ci.module_weights(counts, timings, selection)
    assert weights == {**costs, 'unseen': ci.TYPICAL_SECONDS}
    changed = [row.copy() for row in selection]
    changed[0][0] = 'rf5_commands::different'
    assert ci.module_weights(counts, timings, changed)['rf5_commands'] == 263 * 0.2
    changed[0][0] = changed[1][0]
    assert ci.module_weights(counts, timings, changed)['rf5_commands'] == 263 * 0.2
    assert ci.module_weights(counts, {'rf5_commands': 8}, selection)['rf5_commands'] == 60.6


def _timing_inputs():
    from copy import deepcopy

    collection = [['a.py::same', 'a.py'], ['a.py::same', 'a.py'], ['b.py::ok', 'b.py']]
    reference = {'version': 1, 'revision': 'revision', 'run': 'collection', 'profile': 'Linux-3.11',
                     'shard': None, 'collection_only': True, 'exitstatus': 0, 'collection': collection,
                     'selected': collection, 'phases': [], 'default_collection': True}
    trace = deepcopy(reference)
    trace.update(run='training', collection_only=False, default_collection=False,
                 selected=[row.copy() for row in collection])
    trace['phases'] = [
        {'index': i, 'nodeid': collection[i][0], 'when': when, 'outcome': 'passed',
             'xfail': None, 'duration': 0.1}
        for i in range(3) for when in ('setup', 'call', 'teardown')]
    return reference, trace


def test_timing_refresh_replay_and_outcome_comparison(tmp_path):
    from copy import deepcopy

    from scripts import ci_shards as ci

    reference, trace = _timing_inputs()
    destination = tmp_path / 'weights.json'
    ci.refresh(reference, [trace], destination)
    weights = ci.read_json(destination)
    assert weights['modules']['a.py']['nodes'] == ['a.py::same', 'a.py::same']
    assert weights['modules']['a.py']['seconds'] == pytest.approx(0.6)
    evaluation = deepcopy(trace)
    evaluation['run'] = 'independent'
    result = ci.replay(reference, [evaluation], {}, weights)
    assert result['baseline'] == result['candidate']
    assert ci.compare(reference, [trace], [evaluation])
    with pytest.raises(ValueError):
        ci.replay(reference, [trace], {}, weights)
    evaluation['phases'][1]['outcome'] = 'skipped'
    trace['phases'][7]['outcome'] = 'skipped'
    with pytest.raises(ValueError):
        ci.compare(reference, [trace], [evaluation])


@pytest.mark.parametrize('damage', [
    'omitted', 'duplicate', 'unexpected', 'phase', 'missing_phase', 'negative',
    'nan', 'infinity', 'boolean', 'string', 'huge', 'revision', 'profile',
    'filtered', 'interrupted', 'invalid_shape',
])
def test_timing_refresh_rejects_damage_without_replacing(tmp_path, damage):
    from scripts import ci_shards as ci

    reference, trace = _timing_inputs()
    if damage == 'omitted':
        trace['selected'].pop()
    elif damage == 'duplicate':
        trace['selected'][2] = trace['selected'][0]
    elif damage == 'unexpected':
        trace['selected'][2] = ['z.py::new', 'z.py']
    elif damage == 'phase':
        trace['phases'].append(trace['phases'][0])
    elif damage == 'missing_phase':
        trace['phases'].pop()
    elif damage in {'negative', 'nan', 'infinity', 'boolean', 'string', 'huge'}:
        trace['phases'][0]['duration'] = {
            'negative': -1, 'nan': float('nan'), 'infinity': float('inf'),
            'boolean': True, 'string': '0.1', 'huge': 10 ** 400,
        }[damage]
    elif damage in {'revision', 'profile'}:
        trace[damage] = 'other'
    elif damage == 'filtered':
        trace['collection'] = trace['collection'][:1]
        trace['selected'] = trace['selected'][:1]
        trace['phases'] = trace['phases'][:3]
    elif damage == 'interrupted':
        trace['exitstatus'] = 2
    else:
        trace['phases'] = None
    destination = tmp_path / 'weights.json'
    destination.write_text('previous bytes')
    with pytest.raises(ValueError):
        ci.refresh(reference, [trace], destination)
    assert destination.read_text() == 'previous bytes'


def test_timing_four_shards_require_one_run_and_whole_modules(tmp_path):
    from copy import deepcopy

    from scripts import ci_shards as ci

    reference, trace = _timing_inputs()
    captures = []
    for shard in range(1, ci.SHARDS + 1):
        capture = deepcopy(trace)
        indices = [0, 1] if shard == 1 else [2] if shard == 2 else []
        capture.update(run='partition', shard=shard, selected=[trace['selected'][i] for i in indices],
                       phases=[{**row, 'index': indices.index(row['index'])}
                               for row in trace['phases'] if row['index'] in indices])
        captures.append(capture)
    assert ci.compare(reference, [trace], captures)
    for bad in [captures[:3], [captures[0]] * 4]:
        with pytest.raises(ValueError):
            ci.refresh(reference, bad, tmp_path / 'weights.json')
    split = deepcopy(captures)
    split[2]['selected'] = [split[0]['selected'].pop()]
    with pytest.raises(ValueError):
        ci.summarize(reference, split)
    captures[-1]['run'] = 'different'
    with pytest.raises(ValueError):
        ci.summarize(reference, captures)


def test_timing_size_limit_fits_unsharded_capture():
    from scripts import ci_shards as ci

    count = 30_000
    pair = ['a.py::' + 'x' * 594, 'a.py']  # 600-byte node ID.
    _, trace = _timing_inputs()
    phases = [
        {**row, 'index': count - 1, 'nodeid': pair[0]}
        for row in trace['phases'][:3]]
    trace.update(collection=[], selected=[], phases=[])
    size = len(json.dumps(trace, separators=(',', ':')).encode()) + 1
    # Count serialized rows and commas without allocating a full capture.
    # The largest index bounds every setup/call/teardown report's size.
    for rows in ([pair], [pair], phases):
        size += count * sum(
            len(json.dumps(row, separators=(',', ':')).encode()) + 1
            for row in rows) - 1
    assert size <= ci.MAX_BYTES


def test_timing_bounded_json_and_atomic_output(monkeypatch, tmp_path):
    from scripts import ci_shards as ci

    path = tmp_path / 'input.json'
    for content in ['{"x": 1, "x": 2}', '{"x": NaN}', '[' * 2000, 'null']:
        path.write_text(content)
        with pytest.raises(ValueError):
            ci.read_json(path)
    default_max_bytes = ci.MAX_BYTES
    monkeypatch.setattr(ci, 'MAX_BYTES', 32)
    path.write_bytes(b' ' * 33)
    with pytest.raises(ValueError):
        ci.read_json(path)
    monkeypatch.setattr(ci, 'MAX_BYTES', default_max_bytes)
    reference, trace = _timing_inputs()
    path.write_text('previous')
    def fail_replace(*args):
        raise OSError('replace failed')
    monkeypatch.setattr(ci.os, 'replace', fail_replace)
    with pytest.raises(OSError):
        ci.refresh(reference, [trace], path)
    assert path.read_text() == 'previous'
    assert list(tmp_path.iterdir()) == [path]


def test_timing_committed_weights_remain_valid():
    from scripts import ci_shards as ci

    timings = ci.read_json(ci.TIMINGS)
    assert ci._validate_timings(timings) == ('version' in timings)
    assert ci.module_weights({'new.py': 2}, timings) == {'new.py': 0.4}
    for value in [-1, True, float('inf'), '1']:
        with pytest.raises(ValueError):
            ci.module_shards({'new.py': 2}, {'old.py': value})


@pytest.mark.parametrize('filters', [[], ['-k', 'not excluded'], ['-m', 'not omitted'],
                                    ['test_a.py', 'test_a.py']])
def test_shard_real_filtered_collection_and_phase_outcomes(tmp_path, filters):
    from scripts import ci_shards as ci

    (tmp_path / 'pytest.ini').write_text(
        '[pytest]\naddopts = -m "not omitted"\nmarkers = omitted: excluded lane\n')
    (tmp_path / 'test_a.py').write_text(
        'import pytest\n'
        '@pytest.fixture\ndef setup_error():\n    raise RuntimeError("setup")\n'
        '@pytest.fixture\ndef teardown_error():\n    yield\n    raise RuntimeError("teardown")\n'
        'def test_setup(setup_error):\n    pass\n'
        'def test_teardown(teardown_error):\n    pass\n'
        'def test_failure():\n    assert False\n'
        'def test_skip():\n    pytest.skip("skip")\n'
        '@pytest.mark.xfail(reason="expected")\ndef test_xfail():\n    assert False\n'
        '@pytest.mark.xfail(reason="unexpected")\ndef test_xpass():\n    pass\n'
        '@pytest.mark.parametrize("value", ["a::b", "x[y]"])\n'
        'def test_pass(value):\n    pass\n'
        'def test_excluded():\n    pass\n'
        '@pytest.mark.omitted\ndef test_omitted():\n    pass\n')
    for name in 'bcdef':
        (tmp_path / f'test_{name}.py').write_text('def test_ok():\n    pass\n')
    env = {**os.environ, 'PYTHONPATH': str(ROOT), 'PYTEST_DISABLE_PLUGIN_AUTOLOAD': '1',
           'GND_CI_REVISION': 'tiny', 'GND_CI_RUN': 'tiny-run'}
    env.pop('PYTEST_ADDOPTS', None)
    def run(name, *args, run_id=None):
        path = tmp_path / f'{name}.json'
        result = subprocess.run(
            [sys.executable, '-m', 'pytest', '-p', 'scripts.ci_shards', '-q', *filters, *args],
            cwd=tmp_path, env={**env, 'GND_CI_CAPTURE': str(path),
                               'GND_CI_RUN': run_id or name}, capture_output=True,
            text=True, check=False, timeout=30)
        assert result.returncode in {0, 1, 5}, result.stdout + result.stderr
        return ci.read_json(path)
    reference = run('collection', '--collect-only')
    baseline = run('baseline')
    captures = [run(f'shard-{shard}', '--ci-shard', str(shard), run_id='sharded')
                for shard in range(1, ci.SHARDS + 1)]
    assert ci.compare(reference, [baseline], captures)
    assert all('test_omitted' not in node for node, _ in reference['collection'])
    for capture in captures:
        modules = {module for _, module in capture['selected']}
        assert capture['selected'] == [row for row in reference['collection'] if row[1] in modules]
    outcomes = {row['outcome'] for row in baseline['phases']}
    assert outcomes == {'passed', 'failed', 'skipped'}
    assert any(row['xfail'] for row in baseline['phases'])
    assert any(row['when'] == 'setup' and row['outcome'] == 'failed'
               for row in baseline['phases'])
    assert any(row['when'] == 'teardown' and row['outcome'] == 'failed'
               for row in baseline['phases'])


def test_shard_capture_is_opt_in_and_reads_weights_once(monkeypatch, tmp_path):
    from types import SimpleNamespace
    from unittest.mock import Mock

    from scripts import ci_shards as ci

    config = Mock(rootpath=tmp_path)
    config.getoption.return_value = None
    reader = Mock(return_value={})
    monkeypatch.setattr(ci, 'read_json', reader)
    items = [SimpleNamespace(path=tmp_path / 'new.py', nodeid='new.py::case')]
    ci.pytest_collection_modifyitems(config, items)
    reader.assert_not_called()
    config.getoption.return_value = 1
    ci.pytest_collection_modifyitems(config, items)
    reader.assert_called_once_with(ci.TIMINGS)


def test_default_collection_keeps_large_node_ids_out_of_the_log(tmp_path):
    from scripts import ci_shards as ci

    (tmp_path / 'test_large.py').write_text(
        'import pytest\n'
        '@pytest.mark.parametrize("payload", ["x" * 131072])\n'
        'def test_payload(payload):\n    pass\n')
    capture = tmp_path / 'reference.json'
    env = {**os.environ, 'PYTHONPATH': str(ROOT), 'PYTEST_DISABLE_PLUGIN_AUTOLOAD': '1',
           'GND_CI_CAPTURE': str(capture), 'GND_CI_REVISION': 'tiny', 'GND_CI_RUN': 'tiny-run'}
    env.pop('PYTEST_ADDOPTS', None)
    result = subprocess.run(
        [sys.executable, '-m', 'pytest', *ci.DEFAULT_COLLECTION_ARGS],
        cwd=tmp_path, env=env, capture_output=True, text=True, timeout=30, check=True)
    reference = ci.read_json(capture)
    node = 'test_large.py::test_payload[' + 'x' * 131072 + ']'
    assert reference['collection'] == reference['selected'] == [[node, 'test_large.py']]
    assert len(result.stdout) < 1024


def test_shard_workflow_preserves_acceptance_and_capture_identity():
    jobs = YAML(typ='safe').load((ROOT / '.github/workflows/development.yml').read_text())['jobs']
    steps = {step.get('name'): step for step in jobs['regression']['steps']}
    linux = steps['Run integrated regression suite']
    assert linux['if'] == "github.event_name == 'push' && runner.os == 'Linux'"
    assert linux['run'] == ('uv run python -m pytest -p scripts.ci_shards --ci-shard "$CI_SHARD"'
                            ' -q -ra --tb=short --durations=20')
    assert linux['env'] == {
        'CI_SHARD': '${{ matrix.shard }}',
        'GND_CI_CAPTURE': '${{ runner.temp }}/ci-phases-${{ matrix.shard }}.json',
        'GND_CI_REVISION': '${{ github.sha }}',
        'GND_CI_RUN': '${{ github.run_id }}-${{ github.run_attempt }}',
    }
    collection = steps['Collect default regression reference']
    condition = ("always() && github.event_name == 'push' && runner.os == 'Linux'"
                 " && matrix.shard == 1")
    assert collection['if'] == condition
    assert collection['run'] == (
        'uv run python -m pytest -p scripts.ci_shards --collect-only -qq')
    assert collection['env'] == {
        'GND_CI_CAPTURE': '${{ runner.temp }}/ci-default.json',
        'GND_CI_REVISION': '${{ github.sha }}',
        'GND_CI_RUN': '${{ github.run_id }}-${{ github.run_attempt }}',
    }
    retained = steps['Retain default regression reference']
    assert retained['if'] == condition
    assert retained['uses'] == 'actions/upload-artifact@b7c566a772e6b6bfb58ed0dc250532a479d7789f'
    assert retained['with']['name'] == (
        'ci-collection-${{ github.sha }}-${{ github.run_id }}-${{ github.run_attempt }}')
    assert retained['with']['path'] == collection['env']['GND_CI_CAPTURE']
    assert retained['with']['if-no-files-found'] == 'error'
    upload = steps['Retain regression phase capture']
    assert upload['if'] == "always() && github.event_name == 'push' && runner.os == 'Linux'"
    assert upload['uses'] == 'actions/upload-artifact@b7c566a772e6b6bfb58ed0dc250532a479d7789f'
    assert upload['with']['name'] == (
        'ci-phases-${{ github.sha }}-${{ github.run_id }}-'
        '${{ github.run_attempt }}-${{ matrix.shard }}')
    assert upload['with']['path'] == linux['env']['GND_CI_CAPTURE']
    assert upload['with']['if-no-files-found'] == 'error'
    pr = steps['Run affected tests']
    assert pr['if'] == "github.event_name == 'pull_request'"
    assert pr['run'] == 'uv run python scripts/test_affected.py --base "$BASE_SHA"'
    assert pr['env']['BASE_SHA'] == '${{ github.event.pull_request.base.sha }}'
    mac = steps['Check integrated macOS-sensitive cases']
    assert mac['if'] == "github.event_name == 'push' && runner.os == 'macOS'"
    assert mac['run'] == (
        'uv run pytest -q -raP tests/test_agent_cli.py tests/test_guarded_corpus.py '
        'tests/test_public_souffle_successors.py tests/test_v70_phase3_successors.py --tb=short')
    candidate = '\n'.join(step.get('run', '') for step in jobs['candidate']['steps'])
    for command in ['uv build --out-dir candidate/release',
                    'tar -xzf candidate/release/*.tar.gz -C candidate/source',
                    'uv build --wheel candidate/source/* --out-dir "$PWD/candidate/comparison"',
                    'git rev-parse HEAD > candidate/SOURCE_COMMIT',
                    'sha256sum release/* comparison/* > SHA256SUMS', 'sha256sum -c SHA256SUMS']:
        assert command in candidate
    installed = jobs['installed']['steps']
    assert any(step.get('run') == 'test "$(cat candidate/SOURCE_COMMIT)" = "$(git rev-parse HEAD)"'
               for step in installed)
    assert installed[-1]['run'] == (
        'GND_CANDIDATE_DIR="$PWD/candidate" uv run --locked --group acceptance pytest -n 2 --dist=load --maxschedchunk=1 -q -o addopts=\'\' '
        '-m "$WHEEL_TESTS" tests/test_release_acceptance.py -s --tb=short --durations=20')


@pytest.mark.parametrize('failure', ['exit', 'setup', 'call', 'teardown'])
def test_timing_failed_runs_are_diagnostic_only(tmp_path, failure):
    from copy import deepcopy

    from scripts import ci_shards as ci

    reference, trace = _timing_inputs()
    weights, _ = ci.summarize(reference, [trace])
    evaluation = deepcopy(trace)
    evaluation['run'] = 'evaluation'
    if failure == 'exit':
        evaluation['exitstatus'] = 1
    else:
        row = next(row for row in evaluation['phases'] if row['when'] == failure)
        row['outcome'] = 'failed'
        if failure == 'setup':
            evaluation['phases'].pop(1)
    destination = tmp_path / 'weights.json'
    destination.write_text('previous')
    with pytest.raises(ValueError):
        ci.refresh(reference, [evaluation], destination)
    assert destination.read_text() == 'previous'
    with pytest.raises(ValueError):
        ci.replay(reference, [evaluation], {}, weights)
    other = deepcopy(evaluation)
    other['run'] = 'other'
    assert ci.compare(reference, [evaluation], [other])
    with pytest.raises(ValueError):
        ci.compare(reference, [evaluation], [evaluation])


@pytest.mark.parametrize('counts', [None, [], {'a.py': 10 ** 400}])
def test_timing_invalid_counts_raise_value_error(counts):
    from scripts import ci_shards as ci

    with pytest.raises(ValueError):
        ci.module_weights(counts, {})


@pytest.mark.parametrize('bad', [None, []])
def test_timing_invalid_score_maps_raise_value_error(bad):
    from scripts import ci_shards as ci

    with pytest.raises(ValueError):
        ci.schedule_loads(bad, {})
    with pytest.raises(ValueError):
        ci.schedule_loads({}, bad)


@pytest.mark.parametrize('change', ['', 'keyword', 'paths', 'override', 'environment', 'root'])
def test_shard_default_reference_and_missing_identity(monkeypatch, change):
    from types import SimpleNamespace
    from unittest.mock import Mock

    from scripts import ci_shards as ci

    config = Mock(rootpath=ROOT)
    args = ['-p', 'scripts.ci_shards', '--collect-only', '-qq']
    args += {'keyword': ['-k', 'case'], 'paths': ['tests/test_pull_request_policy.py'],
             'override': ['-o', 'addopts=']}.get(change, [])
    config.invocation_params = SimpleNamespace(args=tuple(args), dir=ROOT)
    config.option.collectonly = True
    config.getoption.return_value = None
    if change == 'root':
        config.rootpath = ROOT / 'tests'
    monkeypatch.delenv('PYTEST_ADDOPTS', raising=False)
    if change == 'environment':
        monkeypatch.setenv('PYTEST_ADDOPTS', '-k case')
    monkeypatch.setenv('GND_CI_CAPTURE', 'unused.json')
    for missing in ('REVISION', 'RUN'):
        monkeypatch.setenv('GND_CI_REVISION', 'revision')
        monkeypatch.setenv('GND_CI_RUN', 'run')
        monkeypatch.delenv(f'GND_CI_{missing}')
        with pytest.raises(pytest.UsageError):
            ci.pytest_configure(config)
    monkeypatch.setenv('GND_CI_RUN', 'run')
    ci.pytest_configure(config)
    assert config._ci_capture.data['default_collection'] == (not change)


def test_timing_cli_success_and_refusal(monkeypatch, tmp_path, capsys):
    from copy import deepcopy

    from scripts import ci_shards as ci

    reference, trace = _timing_inputs()
    evaluation = deepcopy(trace)
    evaluation['run'] = 'evaluation'

    def save(name, data):
        path = tmp_path / name
        path.write_text(json.dumps(data))
        return str(path)

    collection = save('collection.json', reference)
    training = save('training.json', trace)
    evaluated = save('evaluation.json', evaluation)
    legacy = save('legacy.json', {})
    output = str(tmp_path / 'weights.json')

    def run(command, captures, *args, collection_path=collection, refused=False):
        monkeypatch.setattr(sys, 'argv', [
            'ci_shards', command, '--collection', collection_path,
            '--captures', captures, *args])
        if refused:
            with pytest.raises(SystemExit) as error:
                ci.main()
            assert error.value.code == 2
            assert not capsys.readouterr().out
            return None
        ci.main()
        return json.loads(capsys.readouterr().out)

    assert run('refresh', training, '--output', output) == {'modules': 2}
    previous = Path(output).read_bytes()
    for baseline in (legacy, output):
        result = run('replay', evaluated, '--baseline', baseline, '--candidate', output)
        assert result['baseline'] == result['candidate']
    run('replay', training, '--baseline', legacy, '--candidate', output, refused=True)
    trained_on_evaluation = ci.read_json(output)
    trained_on_evaluation['run'] = evaluation['run']
    run('replay', evaluated, '--baseline', save('leaked.json', trained_on_evaluation),
        '--candidate', output, refused=True)
    assert run('compare', training, '--other', evaluated) == {'outcomes_equal': True}
    run('compare', training, '--other', training, refused=True)
    run('compare', training, '--other', evaluated, '--other-collection', '', refused=True)

    filtered = {**reference, 'default_collection': False}
    filtered_path = save('filtered.json', filtered)
    run('refresh', training, '--output', output, collection_path=filtered_path, refused=True)
    assert Path(output).read_bytes() == previous
    assert run('replay', evaluated, '--baseline', legacy, '--candidate', output,
               collection_path=filtered_path)
    assert run('compare', training, '--other', evaluated, collection_path=filtered_path)

    next_reference = {**reference, 'revision': 'schedule-change'}
    next_trace = {**evaluation, 'revision': 'schedule-change'}
    next_collection = save('next-collection.json', next_reference)
    next_capture = save('next-capture.json', next_trace)
    run('compare', training, '--other', next_capture, refused=True)
    assert run('compare', training, '--other', next_capture,
               '--other-collection', next_collection) == {'outcomes_equal': True}
    run('replay', next_capture, '--baseline', legacy, '--candidate', output,
        collection_path=next_collection, refused=True)
    for field, value in [('profile', 'other'), ('collection', reference['collection'][:2])]:
        bad_reference = {**next_reference, field: value}
        bad_trace = {**next_trace, field: value}
        if field == 'collection':
            bad_reference['selected'] = value
            bad_trace['selected'] = value
            bad_trace['phases'] = evaluation['phases'][:6]
        run('compare', training, '--other', save('bad-trace.json', bad_trace),
            '--other-collection', save('bad-reference.json', bad_reference), refused=True)

    failed = {**evaluation, 'exitstatus': 1}
    failed_path = save('failed.json', failed)
    run('refresh', failed_path, '--output', output, refused=True)
    assert Path(output).read_bytes() == previous
    run('replay', failed_path, '--baseline', legacy, '--candidate', output, refused=True)


@pytest.mark.parametrize('shard_count', [None, 3, 5])
@pytest.mark.parametrize('baseline_failed,candidate_failed',
                         [(False, False), (False, True), (True, False), (True, True)])
def test_timing_compare_session_failure_status(
        monkeypatch, shard_count, baseline_failed, candidate_failed):
    from copy import deepcopy

    from scripts import ci_shards as ci

    reference, trace = _timing_inputs()
    captures = [deepcopy(trace)]
    captures[0]['run'] = 'candidate'
    if shard_count is not None:
        monkeypatch.setattr(ci, 'SHARDS', shard_count)
        captures[0]['shard'] = 1
        for shard in range(2, ci.SHARDS + 1):
            empty = deepcopy(captures[0])
            empty.update(shard=shard, selected=[], phases=[], exitstatus=5)
            captures.append(empty)
    trace['exitstatus'] = int(baseline_failed)
    if candidate_failed:
        captures[-1]['exitstatus'] = 1
    if baseline_failed == candidate_failed:
        assert ci.compare(reference, [trace], captures)
    else:
        with pytest.raises(ValueError, match='session failure status differs'):
            ci.compare(reference, [trace], captures)
