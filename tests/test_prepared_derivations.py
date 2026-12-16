"""C1 population byte bounds and inherited parser refusals."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from gnd import input_policy
from gnd import population as population_module
from gnd.model import load_model
from gnd.population import (
    PopulationLoadError,
    PopulationValidationError,
    load_population,
    load_population_bytes,
    read_population_bytes,
)

FIXTURES = Path(__file__).parent / "fixtures" / "skeleton"
MODEL = FIXTURES / "model.orm.yaml"
SOURCES = (
    FIXTURES / "population.good.json",
    FIXTURES / "population.good.yaml",
)
DEFAULT = 10 * 1024 * 1024
CEILING = 256 * 1024 * 1024


def _document(path: Path) -> bytes:
    """Use the committed small corpus and put a multibyte value in the header."""
    if path.suffix == ".json":
        doc = json.loads(path.read_text(encoding="utf-8"))
        doc["population"]["model"] = "café.orm.yaml"
        return json.dumps(doc, ensure_ascii=False).encode("utf-8")
    return path.read_bytes().replace(b"model.orm.yaml", "café.orm.yaml".encode())


def _padded_json(size: int) -> bytes:
    raw = _document(SOURCES[0])
    assert len(raw) < size
    return raw + b" " * (size - len(raw))


@pytest.mark.parametrize("source", SOURCES, ids=["json", "yaml"])
def test_encoded_bound_at_and_across_limit(tmp_path, source):
    raw = _document(source)
    bound = len(raw)
    assert bound > len(raw.decode("utf-8"))
    path = tmp_path / source.name
    path.write_bytes(raw)
    for limit in (bound - 1, bound, bound + 1):
        if limit < bound:
            for load in (
                lambda limit=limit: load_population(path, max_input_bytes=limit),
                lambda limit=limit: load_population_bytes(
                    raw, source=path, max_input_bytes=limit
                ),
                lambda limit=limit: read_population_bytes(path, max_input_bytes=limit),
            ):
                with pytest.raises(PopulationLoadError, match="byte cap"):
                    load()
        else:
            assert load_population(path, max_input_bytes=limit).model == "café.orm.yaml"
            assert load_population_bytes(
                raw, source=path, max_input_bytes=limit
            ).model == "café.orm.yaml"
            assert read_population_bytes(path, max_input_bytes=limit) == raw


def test_zero_bytes_and_lowest_legal_limit(tmp_path):
    path = tmp_path / "empty.json"
    path.write_bytes(b"")
    assert read_population_bytes(path, max_input_bytes=1) == b""
    for load in (
        lambda: load_population(path, max_input_bytes=1),
        lambda: load_population_bytes(b"", source=path, max_input_bytes=1),
    ):
        with pytest.raises((PopulationLoadError, ValueError)):
            load()
    path.write_bytes(b"{}")
    with pytest.raises(PopulationLoadError, match="byte cap"):
        read_population_bytes(path, max_input_bytes=1)


def test_raised_json_limit(tmp_path):
    original_limits = (population_module.MAX_POPULATION_BYTES, input_policy.MAX_BYTES)
    raw = _padded_json(DEFAULT + 1)
    path = tmp_path / "large.json"
    path.write_bytes(raw)
    with pytest.raises(PopulationLoadError, match="10485760-byte cap"):
        load_population(path)
    for size in (len(raw), CEILING):
        assert load_population(path, max_input_bytes=size).source == "fixture"
        assert load_population_bytes(
            raw, source=path, max_input_bytes=size
        ).source == "fixture"
        assert read_population_bytes(path, max_input_bytes=size) == raw
    with pytest.raises(PopulationLoadError, match="10485760-byte cap"):
        load_population(path)
    assert (population_module.MAX_POPULATION_BYTES, input_policy.MAX_BYTES) == original_limits


def test_independent_decoder_default_and_explicit_bound(tmp_path, monkeypatch):
    raw = _document(SOURCES[0])
    path = tmp_path / "population.json"
    path.write_bytes(raw)
    monkeypatch.setattr(input_policy, "MAX_BYTES", len(raw) - 1)
    with pytest.raises(PopulationLoadError, match="byte cap") as error:
        load_population(path)
    assert "invalid number" not in str(error.value)
    with pytest.raises(PopulationLoadError, match="byte cap"):
        load_population_bytes(raw, source=path)
    assert load_population(path, max_input_bytes=len(raw)).source == "fixture"
    assert load_population_bytes(
        raw, source=path, max_input_bytes=len(raw)
    ).source == "fixture"
    with pytest.raises(PopulationLoadError, match="byte cap"):
        load_population(path)


@pytest.mark.parametrize("bad", [0, -1, True, False, 1.5, "100", CEILING + 1])
def test_bad_option_before_io_and_syntax(tmp_path, bad, monkeypatch):
    missing = tmp_path / "missing.json"
    monkeypatch.setattr(
        population_module, "_parse_document_bytes",
        lambda *args, **kwargs: pytest.fail("syntax inspected before option"),
    )
    for load in (
        lambda: load_population(missing, max_input_bytes=bad),
        lambda: read_population_bytes(missing, max_input_bytes=bad),
        lambda: load_population_bytes(
            b"{", source=missing, max_input_bytes=bad
        ),
    ):
        with pytest.raises(ValueError, match="max_input_bytes"):
            load()


def test_nonregular_and_growth_after_small_stat(tmp_path, monkeypatch):
    with pytest.raises(PopulationLoadError, match="regular file"):
        read_population_bytes(tmp_path, max_input_bytes=1)
    path = tmp_path / "growing.json"
    path.write_bytes(b"{}")
    original_fstat = population_module.os.fstat
    monkeypatch.setattr(
        population_module.os, "fstat",
        lambda fd: SimpleNamespace(st_mode=original_fstat(fd).st_mode, st_size=1),
    )
    original_fdopen = population_module.os.fdopen
    requests = []

    class ObservedStream:
        def __init__(self, stream):
            self.stream = stream

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return self.stream.__exit__(*args)

        def fileno(self):
            return self.stream.fileno()

        def read(self, size):
            requests.append(size)
            return self.stream.read(size)

    monkeypatch.setattr(
        population_module.os, "fdopen",
        lambda fd, mode: ObservedStream(original_fdopen(fd, mode)),
    )
    with pytest.raises(PopulationLoadError, match="2 bytes"):
        read_population_bytes(path, max_input_bytes=1)
    assert requests == [2]


@pytest.mark.parametrize(
    ("raw", "suffix", "message"),
    [
        (b'{"population":{"model":"m","source":"fixture","source":"fixture"}}', ".json", "duplicate"),
        (b'{"population":{"model":"m","source":"fixture"},"facts":NaN}', ".json", "NaN"),
        (b'{"population":{"model":"m","source":"fixture"},"facts":Infinity}', ".json", "Infinity"),
        (b'{"population":{"model":"m","source":"fixture"},"facts":1e999}', ".json", "invalid number"),
        (b'{"population":{"model":"m","source":"fixture"},"facts":' + b"[" * 65 + b"0" + b"]" * 65 + b"}", ".json", "invalid number"),
        (b"\xff", ".json", "utf"),
        (b"\xff", ".yaml", "utf"),
        (b"population: &p {model: m, source: fixture}\nfacts: *p\n", ".yaml", "alias"),
        (b"population: {model: m, source: fixture}\nfacts: " + b"[" * 65 + b"0" + b"]" * 65, ".yaml", "depth"),
        (b"population: {model: m, source: fixture}\nfacts: []\n", ".yaml", "shape"),
    ],
)
def test_parser_and_schema_refusals(raw, suffix, message):
    with pytest.raises((PopulationLoadError, PopulationValidationError, UnicodeError)) as error:
        load_population_bytes(raw, source="case" + suffix)
    if message == "shape":
        assert isinstance(error.value, PopulationValidationError)
        assert error.value.issues
    else:
        assert message.lower() in str(error.value).lower()


def test_yaml_event_guard_and_validation_order(monkeypatch):
    raw = b"population: {model: m, source: fixture}\nfacts: {}\n"
    monkeypatch.setattr(population_module, "MAX_YAML_EVENTS", 3)
    monkeypatch.setattr(
        population_module, "_schema_issues",
        lambda doc: pytest.fail("schema ran before YAML guard"),
    )
    with pytest.raises(PopulationLoadError, match="parse-event"):
        load_population_bytes(raw, source="case.yaml")


def test_schema_before_model_validation(monkeypatch):
    monkeypatch.setattr(
        population_module, "population_validate",
        lambda doc, model: pytest.fail("model validation ran before schema"),
    )
    with pytest.raises(PopulationValidationError):
        load_population_bytes(
            b'{"population":{"model":"m","source":"fixture"},"facts":[]}',
            source="case.json",
            model=load_model(MODEL),
        )


def test_model_role_validation_and_marker(tmp_path):
    model = load_model(MODEL)
    raw = _document(SOURCES[0])
    path = tmp_path / "good.json"
    path.write_bytes(raw)
    loaded = load_population(path, model=model, max_input_bytes=len(raw))
    assert loaded.validated_against is model
    assert loaded.matches_validation_marker(model)
    assert loaded.warnings == load_population_bytes(
        raw, source=path, model=model, max_input_bytes=len(raw)
    ).warnings
    loaded.facts["movie_has_title"][0]["title"] = "changed"
    assert not loaded.matches_validation_marker(model)
    bad = json.loads(raw)
    bad["facts"]["movie_has_title"][0].pop("title")
    with pytest.raises(PopulationValidationError) as error:
        load_population_bytes(
            json.dumps(bad).encode(), source=path, model=model
        )
    assert any(issue.rule_id == "population:missing-role" for issue in error.value.issues)


def test_cli_default_size_band(tmp_path, capsys):
    from gnd.cli import main

    path = tmp_path / "large.json"
    path.write_bytes(_padded_json(DEFAULT + 1))
    assert main(["check", str(MODEL), str(path), "--format", "json"]) == 3
    capsys.readouterr()


def test_ossie_bound_remains_independent():
    from gnd.ossie_import import plan_ossie_import

    bundle = Path(".gnd-planning/milestones/ossie-interchange/evidence/OS3/flights.ontology.yaml")
    with pytest.raises(ValueError, match="max_input_bytes"):
        plan_ossie_import(bundle, max_input_bytes=0)
    assert plan_ossie_import(bundle).model


@pytest.mark.parametrize("size", [1024 * 1024, 12 * 1024 * 1024])
def test_fresh_process_bounded_read_and_decode(tmp_path, size):
    path = tmp_path / "padded.json"
    path.write_bytes(_padded_json(size))
    script = (
        "import sys, time\n"
        "from gnd.population import load_population, read_population_bytes\n"
        "path, size = sys.argv[1], int(sys.argv[2])\n"
        "start = time.monotonic()\n"
        "assert len(read_population_bytes(path, max_input_bytes=size)) == size\n"
        "assert load_population(path, max_input_bytes=size).source == 'fixture'\n"
        "assert time.monotonic() - start < 30\n"
    )
    subprocess.run(
        [sys.executable, "-B", "-c", script, str(path), str(size)],
        check=True,
        timeout=30,
    )
