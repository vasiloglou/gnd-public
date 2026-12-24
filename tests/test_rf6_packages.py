"""RF6b predecessor imports, body pins and complete split ownership."""
from __future__ import annotations

import ast
import hashlib
import importlib
import json
import pickle
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
E = ROOT / '.gnd-planning/milestones/code-refactoring/evidence/RF6'


def runtime_baseline(subject):
    path = E / f'RF6b-{subject}-py{sys.version_info.major}{sys.version_info.minor}.json'
    if not path.exists():
        if (sys.version_info.major, sys.version_info.minor) != (3, 14):
            pytest.skip('No predecessor metadata baseline captured for this interpreter')
        path = E / f'RF6b-{subject}.json'
    return path


def inventory():
    return json.loads((E / 'RF6b-definition-baseline.json').read_text())


def homes():
    path = E / 'RF6b-moves.json'
    return {(r['module'], r['name']): r['home'] for r in json.loads(path.read_text())} if path.exists() else {}


def assert_bindings(baseline):
    producers = {(r['module'], r['name']): r['home'] for r in json.loads((E / 'RF6b-binding-homes.json').read_text())} if (E / 'RF6b-binding-homes.json').exists() else homes()
    for module, rows in baseline.items():
        facade = importlib.import_module(module)
        for row in rows:
            value = getattr(facade, row['name'])
            assert type(value).__name__ == row['kind'], row
            if callable(value):
                assert getattr(value, '__module__', None) == row['module'], row
                assert getattr(value, '__qualname__', None) == row['qualname'], row
            if row['kind'] == 'module':
                assert value.__name__ == row['module'], row
            if 'value' in row and row['name'] not in {
                '_DERIVATION_WORK', '_DERIVATION_ATOM_VISITS', '_DERIVATION_CLASSIFICATION_WORK'
            }:
                assert value == row['value'], row
            if (module, row['name']) in producers:
                assert value is getattr(importlib.import_module(producers[module, row['name']]), row['name'])


def live_baseline():
    """The frozen import baseline less exactly the owner-retired names."""
    from support.rf9_ci_sources import retired_names
    baseline = json.loads(runtime_baseline('import-baseline').read_text())
    assert {k: len(v) for k, v in baseline.items()} == {'gnd.model': 238, 'gnd.checker': 230}
    retired = set(retired_names())
    # RI2 removes only façade exports. FU5's two-home absence rule still applies to its own helpers.
    exports = ROOT / '.gnd-planning/milestones/public-import-retirement/evidence/RI2/checker-exports.json'
    retired.update(('gnd.checker', name) for name in json.loads(exports.read_bytes()))
    assert retired <= {(module, row['name']) for module, rows in baseline.items() for row in rows}
    return {module: [row for row in rows if (module, row['name']) not in retired]
            for module, rows in baseline.items()}


def test_all_predecessor_import_bindings_and_metadata():
    baseline = live_baseline()
    assert {k: len(v) for k, v in baseline.items()} == {'gnd.model': 238, 'gnd.checker': 210}
    assert_bindings(baseline)


def test_retained_checker_exports_match_predecessor_metadata():
    # Independently exercise the checker even when an unrelated model binding has drifted.
    assert_bindings({'gnd.checker': live_baseline()['gnd.checker']})


def test_deleted_binding_is_observed(monkeypatch):
    baseline = live_baseline()
    import gnd.model
    monkeypatch.delattr(gnd.model, 'semantic_validate')
    with pytest.raises(AttributeError):
        assert_bindings(baseline)


def mc1_definition(module, name):
    path = ROOT / '.gnd-planning/milestones/model-composition/evidence/MC1/definition-successors.json'
    rows = json.loads(path.read_text())
    matches = [r for r in rows if (r['module'], r['name']) == (module, name)]
    assert len(matches) <= 1
    selected = matches[0] if matches else None
    # Each successor file names its predecessor by path and digest; the main CI
    # repair (2026-11-16) chains after MC3, and the loader single parse
    # (2026-11-24, D9) after the repair.
    chain = ('.gnd-planning/milestones/model-composition/evidence/MC3/definition-successors.json',
             '.gnd-planning/maintenance/2026-11-16-main-ci-repair/definition-successors.json',
             '.gnd-planning/maintenance/2026-11-24-loader-single-parse/definition-successors.json',
             '.gnd-planning/milestones/nested-includes/evidence/definition-successors.json',
             '.gnd-planning/maintenance/2026-12-15-integrated-ci/definition-successors.json',
             '.gnd-planning/milestones/trace-audit/evidence/phase-1/definition-successors.json')
    predecessor = path
    for successor_name in chain:
        successor_path = ROOT / successor_name
        successor = json.loads(successor_path.read_text())
        assert successor['predecessor'] == predecessor.relative_to(ROOT).as_posix()
        assert successor['predecessor_sha256'] == hashlib.sha256(predecessor.read_bytes()).hexdigest()
        for row in successor['successors']:
            if (row['module'], row['name']) == (module, name):
                assert selected is not None and row['home'] == selected['home'] and row['before'] == selected['after']
                assert row['reason']
                selected = {**selected, 'after': row['after'], 'reason': row['reason']}
        predecessor = successor_path
    return selected


@pytest.mark.parametrize('row', inventory(), ids=lambda r: r['module'] + '.' + r['name'])
def test_original_definition_body_is_verbatim(row):
    mc1 = mc1_definition(row['module'], row['name'])
    module = mc1['home'] if mc1 else homes().get((row['module'], row['name']), row['module'])
    from support.rf9_ci_sources import definition_successor, retired_names
    successor = definition_successor(row['module'], row['name'])
    source_home = successor.get('current_home', module) if successor else module
    relative = source_home.replace('.', '/')
    path = ROOT / 'src' / (relative + '.py')
    if not path.is_file():
        path = ROOT / 'src' / relative / '__init__.py'
    source = path.read_text()
    definitions = [n for n in ast.parse(source).body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == row['name']]
    if (row['module'], row['name']) in retired_names():
        assert definitions == []
        return
    assert len(definitions) == 1
    from support.definition_source import definition_source
    body = definition_source(source, definitions[0])
    if successor:
        assert successor['home'] == (mc1['historical_home'] if mc1 else module)
        assert successor['before'] == row['sha256'] and successor['reason']
    expected = successor['after'] if successor else row['sha256']
    if mc1:
        assert mc1['before'] == expected and mc1['reason']
        expected = mc1['after']
    changes = ROOT / ".gnd-planning/milestones/model-query-migration/evidence/MQ2/checker-definition-successors.json"
    for change in json.loads(changes.read_text()):
        if (change["module"], change["name"]) == (row["module"], row["name"]):
            assert change["before"] == expected and change["path"] == path.relative_to(ROOT).as_posix()
            expected = change["after"]
    assert hashlib.sha256(body.encode()).hexdigest() == expected
    value = getattr(importlib.import_module(row['module']), row['name'])
    assert value is getattr(importlib.import_module(source_home), row['name'])
    assert pickle.loads(pickle.dumps(value)) is value


def test_actual_predecessor_validation_and_checker_patches_have_effect(monkeypatch):
    from gnd import checker, model
    from gnd.documents import Model
    from gnd.population import Population
    validation = importlib.import_module(model.semantic_validate.__code__.co_filename.endswith('/_validation.py') and 'gnd.model._validation' or 'gnd.model')
    seen = []
    monkeypatch.setattr(validation, '_SEMANTIC_RULES', (lambda doc: seen.append(doc) or [],))
    doc = {'object_types': [], 'fact_types': []}
    assert model.semantic_validate(doc) == []
    assert seen == [doc]
    core = importlib.import_module('gnd.checker._core' if Path(checker.check.__code__.co_filename).name == '_core.py' else 'gnd.checker')
    sentinel = object()
    monkeypatch.setattr(core, '_check_dispatch', lambda *args: sentinel)
    m = Model(version=1, object_types=[], fact_types=[])
    p = Population.model_construct(fact_types={})
    assert checker.check(m, p) is sentinel


def split_homes():
    return {ROOT / 'src/gnd' / name for name in (
        'model/__init__.py', 'model/_validation.py', 'model/_operations.py',
        'model/_includes.py', 'model/_paths.py',
        # Trace audit (2026-12-23): version 7, results and trace rules, and their refusal.
        'model/_trace.py',
        # IK2 (2026-10-24): induced-provenance rules, split out at the size ceiling.
        'model/_induction.py',
        # Evolve-loading follow-up r2 (2026-10-27): the shared JSON-value walk.
        'model/_documents.py',
        # CI repair (2026-11-06): the MG5 unattended-source rules, split out at the size ceiling.
        'model/_unattended.py',
        # LX1 (2026-11-15): flat re-entry bytes for a resolved include root.
        'model/flattening.py',
        # CI repair (2026-11-16): the GW/GC guarded validation additions and the
        # bounded model-document parser, split out at the size ceiling.
        'model/_guarded.py', 'model/_parsing.py', 'model/_authoring.py',
        'checker/__init__.py', 'checker/_reports.py', 'checker/_core.py',
        # CI repair (2026-11-06): the CT2 composed-anchor check, split out at the size ceiling.
        'checker/_composed.py')}


def assert_complete_homes(actual):
    assert actual == split_homes()
    assert all(p.is_file() for p in actual)


def test_new_package_scope_is_complete():
    actual = set((ROOT / 'src/gnd/model').rglob('*.py')) | set((ROOT / 'src/gnd/checker').rglob('*.py'))
    assert_complete_homes(actual)
    with pytest.raises(AssertionError):
        assert_complete_homes(actual - {ROOT / 'src/gnd/model/_operations.py'})


def test_package_size_targets_and_over_ceiling_negative():
    model_sizes = {p.name: len(p.read_text().splitlines()) for p in (ROOT / 'src/gnd/model').glob('*.py')}
    checker_sizes = {p.name: len(p.read_text().splitlines()) for p in (ROOT / 'src/gnd/checker').glob('*.py')}
    def check(m, c):
        assert m and c
        assert max(m.values()) <= 5000  # strictly below measured5385
        assert max(c.values()) <= 2400  # strictly below measured2469
        assert m['__init__.py'] <= 900 and c['__init__.py'] <= 400
    check(model_sizes, checker_sizes)
    with pytest.raises(AssertionError):
        check({**model_sizes, '_validation.py': 5001}, checker_sizes)


#: Package homes no gnd.model import reaches: LX1's flattening is imported
#: lazily by extraction and witness only, so the measure and generation
#: closures never read it. The extraction lane and the tree-wide provider scan do.
LEAF_HOMES = {ROOT / 'src/gnd/model/flattening.py'}


def test_actual_source_observers_cover_all_package_homes():
    from test_rf6_moves import assert_scanned
    assert_scanned(split_homes() - LEAF_HOMES)


def test_leaf_package_homes_are_read_by_the_extraction_and_provider_scans():
    import test_measure_offline as scans
    visited = set()
    original = Path.read_text
    def observe(path, *args, **kwargs):
        visited.add(path)
        return original(path, *args, **kwargs)
    from unittest.mock import patch
    with patch.object(Path, 'read_text', observe):
        for run in (scans.test_no_network_library_is_reachable_from_the_extraction_lane,
                    scans.test_no_provider_client_anywhere_in_the_package):
            visited.clear()
            run()
            assert LEAF_HOMES <= visited, sorted(LEAF_HOMES - visited)


def test_source_observer_package_omission_is_red(monkeypatch):
    import test_measure_offline as scans
    from test_rf6_moves import assert_scanned
    original = scans._module_path
    monkeypatch.setattr(scans, '_module_path', lambda name: None if name == 'gnd.model._operations' else original(name))
    with pytest.raises(AssertionError):
        assert_scanned(split_homes())


def test_predecessor_class_method_metadata_is_preserved():
    baseline = runtime_baseline('method-metadata')
    rows = json.loads(baseline.read_text())
    assert rows
    for row in rows:
        owner = getattr(importlib.import_module(row['module']), row['owner'])
        value = owner.__dict__[row['name']]
        if row['accessor']:
            value = getattr(value, row['accessor'])
        assert (value.__module__, value.__qualname__, value.__name__) == (
            row['defining_module'], row['qualname'], row['function_name'])


def test_split_metric_has_complete_homes_and_no_new_cycles():
    metric = json.loads((E.parent / 'metrics-RF6.json').read_text())
    def check(data):
        expected = {'gnd.model', 'gnd.model._validation', 'gnd.model._operations',
                    'gnd.checker', 'gnd.checker._reports', 'gnd.checker._core'}
        assert expected <= {row['module'] for row in data['modules']}
        assert not data['layering']['wrong_way']
        for scope in ('runtime', 'module_only'):
            assert not any(len(component) > 1 and expected.intersection(component)
                           for component in data['sccs'][scope])
    check(metric)
    metric['sccs']['runtime'].append(['gnd.model', 'gnd.model._validation'])
    with pytest.raises(AssertionError):
        check(metric)


def test_original_module_documentation_is_preserved():
    for name, doc in json.loads((E / 'RF6b-module-docs.json').read_text()).items():
        assert importlib.import_module(name).__doc__ == doc


def test_uncaptured_runtime_baseline_reports_unavailable(monkeypatch):
    from types import SimpleNamespace
    monkeypatch.setattr(sys, 'version_info', SimpleNamespace(major=99, minor=1))
    with pytest.raises(pytest.skip.Exception, match='No predecessor metadata baseline'):
        runtime_baseline('import-baseline')


@pytest.mark.parametrize('damage', ['predecessor', 'before', 'after'])
def test_mc3_definition_chain_rejects_changed_binding(monkeypatch, damage):
    selected = next(row for row in inventory() if (row['module'], row['name']) ==
                    ('gnd.model', 'validate_declarations'))
    original = Path.read_text
    def changed(path, *args, **kwargs):
        source = original(path, *args, **kwargs)
        if path.name == 'definition-successors.json' and path.parent.name == 'MC3':
            value = json.loads(source)
            if damage == 'predecessor':
                value['predecessor_sha256'] = '0' * 64
            else:
                value['successors'][0][damage] = '0' * 64
            return json.dumps(value)
        return source
    monkeypatch.setattr(Path, 'read_text', changed)
    with pytest.raises(AssertionError):
        test_original_definition_body_is_verbatim(selected)
