"""Nested dependency bindings on the existing public consumers."""
import hashlib
import json
import shutil

import pytest
from support.cli_runner import run_main
from test_nested_model_includes import CORPUS, edge, layer, leaf, write

from gnd.errors import ModelValidationError
from gnd.model import _composed_view, load_model
from gnd.model.flattening import flatten_model


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def wrap_declarations(path):
    root = json.loads(path.read_bytes())
    middle = write(path.with_name('middle.json'), {'version': 5, 'includes': root['includes']})
    root.update(version=6, includes=[edge(middle, 'middle')])
    write(path, root)
    return middle


def test_complete_history_survives_missing_intermediate(tmp_path):
    from gnd.evolve._includes import include_snapshots
    from gnd.evolve.models import verify_nested_snapshots

    chunks = tmp_path / 'layers'
    chunks.mkdir()
    children = []
    for label in ('a', 'b'):
        sub = chunks / label
        sub.mkdir()
        child = leaf(sub / 'seed.json')
        middle = layer(sub / 'mid.json', [('local', child)])
        children.append({'id': label, 'path': middle.relative_to(tmp_path).as_posix(), 'sha256': sha(middle.read_bytes())})
    root = write(tmp_path / 'paper.json', {'version': 6, 'includes': children})
    before = load_model(root)
    captures = include_snapshots(before)
    verify_nested_snapshots(json.loads(root.read_bytes()), captures)
    assert [p.id_path for p in before._included] == [('a',), ('b',), ('a', 'local'), ('b', 'local')]
    history = {p.id: p.raw for p in before._included}
    shutil.rmtree(chunks)
    def reopen(values):
        return _composed_view(root.read_bytes(), source=root, root=tmp_path, historical=values)
    assert flatten_model(reopen(history)).record_bytes == flatten_model(before).record_bytes
    for bad in ({**history, 'extra': b''}, dict(list(history.items())[:-1]), {**history, next(iter(history)): b' '}):
        with pytest.raises(ModelValidationError):
            reopen(bad)


@pytest.mark.parametrize('mode', ['default', 'duckdb', 'lqp'])
def test_export_binds_nested_flattening(mode, tmp_path):
    from test_ir3_pyrel_includes import constants, export

    folder = tmp_path / 'tree'
    shutil.copytree(CORPUS / 'tree', folder)
    root = folder / 'paper.orm.json'
    out = tmp_path / 'export.py'
    model = load_model(root)
    code, msg = export(root, out, mode)
    assert code == 0, msg
    values = constants(out.read_text())
    assert values['FLATTENING_RECORD_SHA256'] == sha(flatten_model(model).record_bytes)
    assert len(values['MODEL_INCLUDES']) == 3
    (folder / 'vocabulary.orm.json').write_bytes(b' ')
    fresh = tmp_path / 'stale.py'
    code, msg = export(root, fresh, mode)
    assert code == 3 and 'include:hash-mismatch' in msg and not fresh.exists()


def test_nested_extract_witness_replay(tmp_path, capsys):
    from test_lx2_witness_flattening import dirs, make_artifacts, replay, witness

    paths = dirs(tmp_path)
    wrap_declarations(paths[0])
    flat, record = make_artifacts(paths[0], tmp_path, capsys)
    args = ('--flat-model', flat, '--flattening-record', record)
    assert witness(paths, *args) == 0
    cert = json.loads(paths[3].read_bytes())
    assert cert['binding']['flattening_sha256'] == sha(record.read_bytes())
    assert cert['nodes'][0]['model_origin']['origin'] == 'includes[["middle","components"]]'
    assert replay(paths, capsys, *args) == [0, None]
    raw = (paths[0].parent / 'components.orm.json').read_bytes()
    (paths[0].parent / 'components.orm.json').write_bytes(raw + b' ')
    assert replay(paths, capsys, *args)[0] == 3


def test_repin_ordinary_leaf_preserves_unaffected_coordinates(tmp_path):
    folder = tmp_path / 'tree'
    shutil.copytree(CORPUS / 'tree', folder)
    paper = folder / 'paper.orm.json'
    doc = json.loads(paper.read_bytes())
    sibling = leaf(folder / 'sibling.json')
    doc['includes'].append(edge(sibling, 'sibling'))
    write(paper, doc)
    old = flatten_model(load_model(paper))
    with (folder / 'vocabulary.orm.json').open('ab') as handle:
        handle.write(b'\n')
    assert run_main(['validate', str(paper)]).returncode == 3
    for name in ('area', 'cluster', 'paper'):
        path = folder / f'{name}.orm.json'
        doc = json.loads(path.read_bytes())
        for row in doc['includes']:
            row['sha256'] = sha((folder / row['path']).read_bytes())
        write(path, doc)
    new = flatten_model(load_model(paper))
    before, after = [json.loads(flat.record_bytes) for flat in (old, new)]
    assert new.model_bytes == old.model_bytes and before['root_sha256'] != after['root_sha256']
    for left, right in zip(before['includes'], after['includes'], strict=True):
        assert (left['sha256'] == right['sha256']) == (left['id'] == 'sibling')
    for left, right in zip(before['origins'], after['origins'], strict=True):
        assert {k: v for k, v in left.items() if k != 'owner_sha256'} == {
            k: v for k, v in right.items() if k != 'owner_sha256'}


def test_compose_check_replay_and_coverage(tmp_path):
    from test_mc2_consumers import CORPUS as composition_corpus

    from gnd import api
    from gnd.artifacts import canonical_json_bytes

    a = tmp_path / 'src'
    shutil.copytree(composition_corpus / 'anchored', a)
    root = a / 'project.orm.json'
    wrap_declarations(root)
    result = api.compose(root, a / 'composition')
    assert result['exit_code'] == 0, result
    pop = a / 'include-composed.population.json'
    record = tmp_path / 'record.json'
    record.write_bytes(canonical_json_bytes(result['record']))
    live = api.check(root, pop, composition=record, sources=a / 'composition')
    assert live['exit_code'] in (0, 1), live
    assert live['composition']['record_sha256'] == sha(record.read_bytes())
    covered = run_main(['coverage', str(root), '--format', 'json'])
    assert covered.returncode == 0, covered.stdout + covered.stderr
    flat = tmp_path / 'flat.json'
    flat.write_bytes(flatten_model(load_model(root)).model_bytes)
    assert api.check(root, pop)['exit_code'] == api.check(flat, pop)['exit_code']


def test_verify_nested_extraction(tmp_path):
    from test_lx1_flattening import FIXTURE, extract, verify, write_doc
    from test_lx1_flattening import sha as file_hash

    folder = tmp_path / 'src'
    shutil.copytree(FIXTURE, folder)
    model = folder / 'project.orm.json'
    wrap_declarations(model)
    bundle = tmp_path / 'bundle'
    assert extract(model, bundle) == 0
    index = json.loads((bundle / 'project.orm.artifacts.json').read_bytes())
    pop = folder / 'pop.json'
    write_doc(pop, {'population': index['header_template'],
                    'facts': json.loads((folder / 'facts.json').read_bytes())})
    doc = folder / 'document.txt'
    write_doc(pop.with_suffix('.extraction.json'), {
        'schema_version': 1, 'model': model.name, 'model_sha256': file_hash(model),
        'population': pop.name, 'population_sha256': file_hash(pop),
        'document': doc.name, 'document_sha256': file_hash(doc),
        'projection_sha256': file_hash(bundle / 'project.orm.projection.schema.json'),
        'skill': 'gnd-extract', 'skill_version': '1', 'executing_model': 'fixture'})
    assert verify((model, bundle, pop)) == 0
    with (folder / 'components.orm.json').open('ab') as handle:
        handle.write(b' ')
    assert verify((model, bundle, pop)) != 0


def test_consolidation_descendant_owners_survive_inline_transport(tmp_path):
    import base64

    from test_cross_model_consolidation import FIXTURE, finder

    folder = tmp_path / 'models'
    folder.mkdir()
    for name in ('A.json', 'B.json', 'seed.json'):
        shutil.copyfile(FIXTURE / name, folder / name)
    roots = [folder / name for name in ('A.json', 'B.json')]
    for root in roots:
        middle = wrap_declarations(root)
    run = finder(*roots, '--inventory')
    assert run.returncode == 0, run.stdout + run.stderr
    report = json.loads(run.stdout)
    seed = folder / 'seed.json'
    owner = sha(seed.read_bytes())
    assert any(row['origin'] == owner for row in report['origin_table']['declarations'])
    def capture(path):
        raw = path.read_bytes()
        return {'sha256': sha(raw), 'base64': base64.b64encode(raw).decode('ascii')}
    bundle = {'version': 2, 'format': 'gnd-consolidation-union', 'origin_table': report['origin_table'],
              'roots': [capture(root) for root in roots], 'pins': [capture(seed), capture(middle)]}
    path = write(tmp_path / 'union.json', bundle)
    shutil.rmtree(folder)
    verified = finder(path, '--inventory')
    assert verified.returncode == 0, verified.stdout + verified.stderr
    assert json.loads(verified.stdout)['origin_table'] == report['origin_table']
    bundle['pins'].pop(0)
    write(path, bundle)
    assert finder(path, '--inventory').returncode != 0


def test_nested_note_without_optional_rationale_round_trips(tmp_path):
    from gnd import api

    note = {'text': 'Review this assumption with the author.'}
    seed = write(tmp_path / 'seed.json', {'version': 4, 'object_types': [], 'fact_types': [], 'deontic_notes': [note]})
    model = load_model(layer(tmp_path / 'root.json', [('seed', seed)]))
    assert api.validate(model)['exit_code'] == 0
    assert json.loads(flatten_model(model).model_bytes)['deontic_notes'] == [note]
