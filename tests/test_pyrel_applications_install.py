"""Red-first fresh-install resource and origin boundaries."""
import importlib.util
import zipfile
from pathlib import Path

import pytest

ROOT=Path(__file__).resolve().parents[1]


def tool():
    path=ROOT/'tools/accept_pyrel_applications_install.py'
    assert path.exists(),'fresh-install acceptance harness is absent'
    spec=importlib.util.spec_from_file_location('pa_install',path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


def wheel(tmp_path,omit=None,change=None):
    target=tmp_path/'candidate.whl'
    with zipfile.ZipFile(target,'w') as archive:
        for file in (ROOT/'src/gnd').rglob('*'):
            if file.is_file() and '__pycache__' not in file.parts:
                name=file.relative_to(ROOT/'src').as_posix()
                if name==omit:continue
                archive.writestr(name,b'changed' if name==change else file.read_bytes())
    return target


def test_candidate_resources_match_source(tmp_path):
    assert tool().verify_wheel_resources(wheel(tmp_path),ROOT)['resources']


@pytest.mark.parametrize('name',['gnd/examples/bookrec/tutorial-assets/eligibility.svg',
    'gnd/examples/expense/tutorial-assets/currency.svg','gnd/examples/expense/native_query.py',
    'gnd/examples/expense/project/cli/expense_cli.py','gnd/examples/bookrec/app.py',
    'gnd/examples/bookrec/rules_in_pyrel.py','gnd/examples/expense/stand_in_agent.py',
    'gnd/examples/expense/prepare_meal_cap.py',
    'gnd/examples/bookrec/tutorial-assets/checkpoints/omission-refusal.input.json'])
def test_missing_required_resource_refuses(tmp_path,name):
    with pytest.raises(ValueError,match='missing'):
        tool().verify_wheel_resources(wheel(tmp_path,omit=name),ROOT)


def test_changed_resource_refuses(tmp_path):
    with pytest.raises(ValueError,match='changed'):
        tool().verify_wheel_resources(wheel(tmp_path,change='gnd/examples/expense/native_query.py'),ROOT)


def test_malformed_wheel_refuses(tmp_path):
    path=tmp_path/'bad.whl';path.write_text('not zip')
    with pytest.raises(ValueError,match='wheel'):
        tool().verify_wheel_resources(path,ROOT)


def test_origin_rejects_checkout_and_sibling(tmp_path):
    module=tool();venv=tmp_path/'venv';checkout=tmp_path/'source'
    module.verify_origin(venv/'lib/gnd/__init__.py',venv,checkout)
    for origin in [checkout/'src/gnd/__init__.py',tmp_path/'venv-sibling/lib/gnd/__init__.py']:
        with pytest.raises(ValueError,match='origin'):
            module.verify_origin(origin,venv,checkout)


@pytest.mark.parametrize('group,total,native',[('bookrec',71,10),('expense',59,11)])
def test_native_learning_inventory_rejects_skips_and_missing_pages(group,total,native):
    module=tool();pages=7 if group=='bookrec' else 4
    rows=[{'page':str(i%pages),'lane':'pyrel' if i<native else 'offline','status':'passed'} for i in range(total)]
    module.verify_learning_paths({'count':total,'records':rows},group,'pyrel')
    for mutation in ['skip','drop']:
        bad=[dict(r) for r in rows]
        if mutation=='skip':bad[0]['status']='skipped'
        else:bad.pop()
        with pytest.raises(ValueError,match='tutorial'):
            module.verify_learning_paths({'count':total,'records':bad},group,'pyrel')


def test_payload_cap_is_inclusive(tmp_path):
    module = tool()
    target = wheel(tmp_path)
    with zipfile.ZipFile(target, "a", compression=zipfile.ZIP_DEFLATED) as archive:
        remaining = module.CAP - sum(item.file_size for item in archive.infolist())
        assert remaining >= 0
        archive.writestr("padding", b"x" * remaining)
    assert module.verify_wheel_resources(target, ROOT)["resources"]
    with zipfile.ZipFile(target, "a") as archive:
        archive.writestr("extra", b"x")
    with pytest.raises(ValueError, match="payload"):
        module.verify_wheel_resources(target, ROOT)


def test_archive_size_cap_refuses(tmp_path):
    module = tool()
    target = tmp_path / "large.whl"
    with target.open("wb") as stream:
        stream.truncate(module.CAP + 1)
    with pytest.raises(ValueError, match="compressed size"):
        module.verify_wheel_resources(target, ROOT)


@pytest.mark.parametrize('value',[None,[],{}, {'count':52,'records':[None]}])
def test_malformed_tutorial_receipt_is_refused(value):
    with pytest.raises(ValueError,match='tutorial'):
        tool().verify_learning_paths(value,'bookrec','pyrel')


@pytest.mark.parametrize('mutation',['offline-ran-native','count-mismatch'])
def test_learning_inventory_refuses_offline_native_and_count_drift(mutation):
    module=tool();total,native=71,10
    rows=[{'page':str(i%7),'lane':'pyrel' if i<native else 'offline',
           'status':'skipped' if i<native else 'passed'} for i in range(total)]
    module.verify_learning_paths({'count':total-native,'records':rows},'bookrec','offline')
    data={'count':total-native,'records':[dict(r) for r in rows]}
    if mutation=='offline-ran-native':data['records'][0]['status']='passed'
    else:data['count']+=1
    with pytest.raises(ValueError,match='tutorial'):
        module.verify_learning_paths(data,'bookrec','offline')
