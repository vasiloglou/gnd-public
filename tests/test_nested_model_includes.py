"""Version 6 tree admission, authenticated origins and bounded resolution."""
import hashlib
import json
import os
import shutil
import time
from pathlib import Path

import pytest
from support.cli_runner import run_main

from gnd.errors import ModelValidationError
from gnd.model import load_model
from gnd.model._validation import MAX_MODEL_BYTES

CORPUS = Path(__file__).resolve().parents[1] / '.gnd-planning/milestones/nested-includes/evidence/NI2'


def write(path, document):
    path.write_text(json.dumps(document))
    return path


def edge(path, identifier):
    return {'id': identifier, 'path': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def layer(path, children):
    return write(path, {'version': 6, 'includes': [edge(p, i) for i, p in children]})


def leaf(path, version=4):
    return write(path, {'version': version, 'object_types': [], 'fact_types': []})


def resolve(path):
    return load_model(path)


def test_layered_corpus(tmp_path):
    folder = tmp_path / 'tree'
    shutil.copytree(CORPUS / 'tree', folder)
    answers = json.loads((CORPUS / 'expected.json').read_bytes())
    paper = folder / 'paper.orm.json'
    assert run_main(['validate', str(paper)]).returncode == 0
    model = resolve(paper)
    assert len(model._included) == answers['edges']
    ft = next(ft for ft in model.fact_types if ft['id'] == 'component_imports_component')
    assert [c['id'] for c in ft['constraints']] == answers['attachment_order']
    origins = {o.element_id: o for o in model._provenance}
    for rule, ids in answers['declaring_paths'].items():
        key = json.dumps(ids, separators=(',', ':'))
        assert origins[rule].origin == (f'includes[{key}]' if ids else 'model')
        assert origins[rule].original_address == '$.fact_type_constraints[0].constraints[0]'


@pytest.mark.parametrize('version', [1, 2, 3, 4, 5, 6])
def test_standalone_vocabulary(tmp_path, version):
    path = leaf(tmp_path / 'leaf.json', version)
    model = resolve(layer(tmp_path / 'root.json', [('id[]', path)]))
    assert model._included[0].version == version


@pytest.mark.parametrize(('section', 'value'), [('operations', []), ('source', {'mode': 'unattended'})])
def test_v5_child_cannot_import_forbidden_content(tmp_path, section, value):
    path = write(tmp_path / 'leaf.json', {'version': 4, 'object_types': [], 'fact_types': [], section: value})
    area = write(tmp_path / 'area.json', {'version': 5, 'includes': [edge(path, 'child')]})
    with pytest.raises(ModelValidationError) as exc:
        resolve(layer(tmp_path / 'paper.json', [('area', area)]))
    assert exc.value.issues[0].rule_id == 'include:forbidden-section'
    assert exc.value.issues[0].path == 'includes[["area","child"]]'


def test_path_alias_and_distinct_identical_files(tmp_path):
    a = leaf(tmp_path / 'a.json')
    b = leaf(tmp_path / 'b.json')
    root = layer(tmp_path / 'root.json', [('a', a), ('b', b)])
    assert len(resolve(root)._included) == 2
    b.unlink()
    os.link(a, b)
    with pytest.raises(ModelValidationError, match='include:shared-dependency'):
        resolve(root)
    with pytest.raises(ModelValidationError, match='include:shared-dependency'):
        resolve(layer(root, [('a', a), ('other', a)]))


def test_pins_precede_parsing_across_siblings(tmp_path):
    a = tmp_path / 'a.json'
    a.write_bytes(b'{')
    b = leaf(tmp_path / 'b.json')
    root = layer(tmp_path / 'root.json', [('a', a), ('b', b)])
    b.write_bytes(b' ')
    with pytest.raises(ModelValidationError, match='include:hash-mismatch'):
        resolve(root)


def test_depth_and_visit_limits(tmp_path):
    child = leaf(tmp_path / '0.json')
    for i in range(1, 10):
        child = layer(tmp_path / f'{i}.json', [('next', child)])
        if i == 8:
            assert len(resolve(child)._included) == 8
    with pytest.raises(ModelValidationError, match='include:size'):
        resolve(child)
    parents = []
    for i in range(8):
        children = [(str(j), leaf(tmp_path / f'leaf-{i}-{j}.json')) for j in range(7)]
        parents.append((str(i), layer(tmp_path / f'area-{i}.json', children)))
    root = layer(tmp_path / 'paper.json', parents)
    assert len(resolve(root)._included) == 64
    first = parents[0][1]
    doc = json.loads(first.read_bytes())
    doc['includes'].append(edge(leaf(tmp_path / 'extra.json'), 'extra'))
    write(first, doc)
    with pytest.raises(ModelValidationError, match='include:size'):
        resolve(layer(root, parents))


def test_byte_budgets_and_timed_deep_tree(tmp_path):
    leaves = []
    for i in range(4):
        path = leaf(tmp_path / f'pad-{i}.json')
        with path.open('ab') as stream:
            stream.write(b' ' * (8 * 1024 * 1024 - path.stat().st_size))
        leaves.append((str(i), path))
    direct = layer(tmp_path / 'direct.json', leaves)
    assert len(resolve(direct)._included) == 4
    with leaves[0][1].open('ab') as stream:
        stream.write(b' ')
    with pytest.raises(ModelValidationError, match='include:size'):
        resolve(layer(direct, leaves))
    big = leaves[0][1]
    with big.open('ab') as stream:
        stream.write(b' ' * (MAX_MODEL_BYTES - big.stat().st_size))
    assert resolve(layer(direct, [('only', big)])).version == 6
    with big.open('ab') as stream:
        stream.write(b' ')
    with pytest.raises(ModelValidationError, match='include:size'):
        resolve(direct)
    for group in (leaves[1:2], leaves[1:]):
        child = layer(direct, group)
        for i in range(7):
            child = layer(tmp_path / f'n{i}.json', [('below', child)])
        start = time.monotonic()
        assert resolve(child).version == 6
        assert time.monotonic() - start < 30


def test_ancestor_path_guard_after_authentication(tmp_path):
    # Rooted bytes can describe a root whose historical path is reused for a
    # child. The hash is over the genuine on-disk child, with no fixed point.
    from gnd.model import load_model_bytes_composed

    child = leaf(tmp_path / 'paper.json')
    root = {'version': 6, 'includes': [edge(child, 'loop')]}
    with pytest.raises(ModelValidationError, match='include:cycle'):
        load_model_bytes_composed(json.dumps(root).encode(), source=child, root=tmp_path)


def test_flatten_publishes_nested_record(tmp_path):
    paper = CORPUS / 'tree/paper.orm.json'
    output = tmp_path / 'out'
    result = run_main(['flatten', str(paper), '--out', str(output)])
    assert result.returncode == 0, result.stderr + result.stdout
    from runpy import run_path
    check = run_path(str(CORPUS.parent / 'NI3/check_record.py'))['check']
    check(output / 'paper.orm.flattening.json', output / 'paper.orm.flat.orm.json')


def test_unattended_root_with_reviewed_descendants(tmp_path):
    import vg3_cases

    root = vg3_cases.write(tmp_path)
    doc = json.loads(root.read_bytes())
    middle = layer(tmp_path / 'middle.json', [('seed', tmp_path / vg3_cases.SEED)])
    doc.update(version=6, includes=[edge(middle, 'middle')])
    write(root, doc)
    status, out = vg3_cases.validate(root, '--document', str(tmp_path / vg3_cases.DOC), '--require-documents')
    assert status == 0, out


def test_breadth_first_pin_before_deeper_bad_input(tmp_path):
    stale = leaf(tmp_path / 'stale.json')
    inner = layer(tmp_path / 'inner.json', [('stale', stale)])
    other = leaf(tmp_path / 'other.json')
    first = layer(tmp_path / 'first.json', [('inner', inner)])
    second = layer(tmp_path / 'second.json', [('other', other)])
    root = layer(tmp_path / 'paper.json', [('first', first), ('second', second)])
    stale.write_bytes(b'{')
    other.write_bytes(b' ')
    with pytest.raises(ModelValidationError) as exc:
        resolve(root)
    assert (exc.value.issues[0].rule_id, exc.value.issues[0].path) == (
        'include:hash-mismatch', 'includes[["second","other"]]')


def test_duration_vocabulary_remains_valid_in_v6(tmp_path):
    document = {'version': 3, 'fact_types': [], 'object_types': [
        {'id': 'elapsed', 'name': 'Elapsed', 'kind': 'value', 'primitive': 'Duration'}]}
    path = write(tmp_path / 'durations.json', document)
    assert resolve(layer(tmp_path / 'root.json', [('durations', path)])).object_types == document['object_types']


def test_nested_attachment_refusal_names_its_declaring_layer(tmp_path):
    folder = tmp_path / 'tree'
    shutil.copytree(CORPUS / 'tree', folder)
    paper = folder / 'paper.orm.json'
    root = json.loads(paper.read_bytes())
    cluster = folder / root['includes'][0]['path']
    doc = json.loads(cluster.read_bytes())
    doc['fact_type_constraints'][0]['fact_type'] = 'missing_fact'
    write(cluster, doc)
    root['includes'] = [edge(cluster, 'cluster')]
    write(paper, root)
    with pytest.raises(ModelValidationError) as exc:
        resolve(paper)
    assert (exc.value.issues[0].rule_id, exc.value.issues[0].path) == (
        'include:unknown-target', 'includes[["cluster"]]:$.fact_type_constraints[0]')


def test_rooted_buffer_diagnostic_name_and_resolution_directory(tmp_path):
    from gnd.model import load_model_bytes_composed

    child = leaf(tmp_path / 'vocabulary.json')
    source = tmp_path / 'authored' / child.name
    source.parent.mkdir()
    data = json.dumps({'version': 6, 'includes': [edge(child, 'vocabulary')]}).encode()
    model = load_model_bytes_composed(data, source=source, root=tmp_path)
    assert model._included[0].path == child.name


def test_rooted_buffer_can_use_a_virtual_source_label(tmp_path):
    from gnd.model import load_model_bytes_composed

    child = leaf(tmp_path / 'vocabulary.json')
    data = json.dumps({'version': 6, 'includes': [edge(child, 'vocabulary')]}).encode()
    model = load_model_bytes_composed(data, source=child / 'revision.json', root=tmp_path)
    assert model._included[0].sha256 == edge(child, 'vocabulary')['sha256']


def test_nested_collision_names_both_authors(tmp_path):
    row = {'id': 'elapsed', 'name': 'Elapsed', 'kind': 'value', 'primitive': 'Integer'}
    vocabulary = write(tmp_path / 'vocabulary.json', {'version': 4, 'object_types': [row], 'fact_types': []})
    area = write(tmp_path / 'area.json', {'version': 6, 'object_types': [row],
                                         'includes': [edge(vocabulary, 'vocabulary')]})
    root = layer(tmp_path / 'paper.json', [('area', area)])
    with pytest.raises(ModelValidationError) as exc:
        resolve(root)
    issue = exc.value.issues[0]
    assert issue.rule_id == 'include:collision'
    assert 'includes[["area"]] and includes[["area","vocabulary"]]' in issue.message


def test_subtree_cannot_borrow_an_object_from_a_sibling(tmp_path):
    vocabulary = json.loads((Path(__file__).resolve().parents[1] / 'examples'
                            / 'layered-vocabularies/cluster/area/vocabulary/general.orm.json').read_bytes())
    objects = write(tmp_path / 'objects.json', {**vocabulary, 'fact_types': []})
    facts = write(tmp_path / 'facts.json', {**vocabulary, 'object_types': []})
    root = layer(tmp_path / 'root.json', [('objects', objects), ('facts', facts)])
    with pytest.raises(ModelValidationError) as exc:
        resolve(root)
    issue = exc.value.issues[0]
    assert (issue.rule_id, issue.path) == ('include:invalid-included-model', 'includes[["facts"]]')
    # The same fact is valid once its own layer declares the dependency.
    write(facts, {**vocabulary, 'version': 6, 'object_types': [], 'includes': [edge(objects, 'types')]})
    assert resolve(layer(root, [('facts', facts)])).fact_types[0]['id'] == 'work_cites_work'


def test_per_file_fanout_and_one_validation_per_import(tmp_path, monkeypatch):
    from gnd.model import _includes

    calls = []
    validate = _includes.semantic_validate

    def record(document):
        calls.append(document['model_id'])
        return validate(document)

    monkeypatch.setattr(_includes, 'semantic_validate', record)
    children = [(str(i), write(tmp_path / f'{i}.json', {'version': 4, 'model_id': f'child-{i}',
                 'object_types': [], 'fact_types': []})) for i in range(9)]
    parent = write(tmp_path / 'parent.json', {'version': 6, 'model_id': 'parent',
                   'includes': [edge(path, name) for name, path in children[:8]]})
    root = layer(tmp_path / 'root.json', [('parent', parent)])
    assert len(resolve(root)._included) == 9
    assert sorted(calls) == sorted(['parent', *(f'child-{i}' for i in range(8))])
    document = json.loads(parent.read_bytes())
    document['includes'].append(edge(children[8][1], '8'))
    write(parent, document)
    with pytest.raises(ModelValidationError) as exc:
        resolve(layer(root, [('parent', parent)]))
    assert exc.value.issues[0].rule_id == 'include:declaration'
