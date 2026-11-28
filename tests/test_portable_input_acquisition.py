"""EP2 public intake budgets, counted physical reads and refusal precedence."""

import io
import os

import pytest

from gnd import input_policy, safefs
from gnd.codegen import manifest as codegen
from gnd.coverage import CoverageInputError, read_json_document
from gnd.exp import frontmatter
from gnd.extract import manifest as extract
from gnd.synth.corpus_service import IndexValidationError, _read_index_json


def test_descriptor_budget_and_short_reads(tmp_path, monkeypatch):
    source = tmp_path / "source"
    source.write_bytes("é\r\nx".encode())
    link = tmp_path / "ref"
    link.symlink_to(source)
    read = os.read
    acquired = []

    def short_read(fd, size):
        data = read(fd, min(size, 2))
        acquired.append(len(data))
        return data

    monkeypatch.setattr(safefs.os, "read", short_read)
    assert safefs.read_utf8_bounded(link, max_bytes=5) == "é\nx"
    assert sum(acquired) == 5
    acquired.clear()
    with pytest.raises(ValueError, match="3-byte cap"):
        safefs.read_utf8_bounded(source, max_bytes=3)
    assert sum(acquired) == 4
    source.write_bytes(b"\xff")
    with pytest.raises(UnicodeDecodeError):
        safefs.read_utf8_bounded(source, max_bytes=1)
    source.unlink()
    os.mkfifo(source)
    with pytest.raises(safefs.NotRegularFileError):
        safefs.read_utf8_bounded(source, max_bytes=5)


def test_frontmatter_physical_header_and_body_limits(tmp_path, monkeypatch):
    path = tmp_path / "SPEC.md"
    header = "title: é\r\n".encode()
    raw = b"---\r\n" + header + b"---\r\nbody\r\n"
    path.write_bytes(raw)
    monkeypatch.setattr(frontmatter, "MAX_DOCUMENT_BYTES", len(raw))
    monkeypatch.setattr(frontmatter, "MAX_HEADER_BYTES", len(header))
    assert frontmatter.read_frontmatter(path) == ({"title": "é"}, "body\n")
    monkeypatch.setattr(frontmatter, "MAX_HEADER_BYTES", len(header) - 1)
    with pytest.raises(frontmatter.FrontmatterError, match="header cap"):
        frontmatter.read_frontmatter(path)
    path.write_bytes(raw + b"x")
    with pytest.raises(frontmatter.FrontmatterError, match="document|untrusted frontmatter input"):
        frontmatter.read_frontmatter(path)


def test_frontmatter_near_cap_and_first_crossing(tmp_path):
    path = tmp_path / "front.md"
    header = b"k: 0\n#" + b"a" * (frontmatter.MAX_HEADER_BYTES - 7) + b"\n"
    assert len(header) == frontmatter.MAX_HEADER_BYTES
    path.write_bytes(b"---\n" + header + b"---\n")
    assert frontmatter.read_frontmatter(path) == ({"k": 0}, "")
    def nested(n):
        return "x: " + "[" * n + "0" + "]" * n + "\n"
    path.write_text("---\n" + nested(63) + "---\n")
    assert "x" in frontmatter.read_frontmatter(path)[0]
    for block, message in (
        (nested(64) + "y: &a 1\nz: *a\n", "depth cap"),
        ("y: &a 1\nz: *a\n" + nested(64), "alias"),
    ):
        path.write_text("---\n" + block + "---\n")
        with pytest.raises(frontmatter.FrontmatterError, match=message):
            frontmatter.read_frontmatter(path)


@pytest.mark.parametrize(("reader", "error"), [
    (codegen.read_manifest, codegen.CodegenManifestError),
    (extract.read_document_manifest, extract.ManifestError),
    (lambda p: read_json_document(p, kind="check"), CoverageInputError),
    (_read_index_json, IndexValidationError),
])
def test_validator_reports_invalid_utf8_locally(tmp_path, reader, error):
    path = tmp_path / "document.json"
    path.write_bytes(b"\xff")
    with pytest.raises(error):
        reader(path)


def test_json_handle_honors_callers_byte_budget():
    raw = io.BytesIO(b"{} 123456789")
    with pytest.raises(ValueError, match="byte cap"):
        input_policy.load(raw, max_bytes=3)
    assert raw.tell() == 4
    assert input_policy.load(io.BytesIO(b"{} "), max_bytes=3) == {}


def test_contract_budget_after_inspection(tmp_path, monkeypatch):
    from contextlib import contextmanager

    from gnd.exp import session_contract as contracts

    path = tmp_path / "session.contract.json"
    document = b'{"schema_version":6}'
    path.write_bytes(document)
    monkeypatch.setattr(contracts, "MAX_SESSION_CONTRACT_BYTES", len(document))
    assert contracts._read_contract_document(path, tmp_path)[0] == {"schema_version": 6}
    opened = contracts.open_manifest_relative_path

    @contextmanager
    def grow_during_read(*args, **kwargs):
        with opened(*args, **kwargs) as (resolved, stream):
            class GrowingFile:
                fileno = stream.fileno

                def read(self, limit):
                    with path.open("ab") as writer:
                        writer.write(b" ")
                    return stream.read(limit)

            yield resolved, GrowingFile()

    monkeypatch.setattr(contracts, "open_manifest_relative_path", grow_during_read)
    with pytest.raises(contracts.SessionContractError, match="byte cap"):
        contracts._read_contract_document(path, tmp_path)


@pytest.mark.parametrize("kind", ["codegen", "extract", "coverage", "index"])
def test_exact_and_growing_json_files_keep_validator_contract(tmp_path, monkeypatch, kind):
    import json

    from test_extract_manifest import _manifest_doc

    from gnd import coverage

    path = tmp_path / "source.json"
    examples = {
        "codegen": (
            codegen, "MAX_CODEGEN_MANIFEST_BYTES", codegen.read_manifest, codegen.CodegenManifestError,
            {"manifest_version": codegen.CODEGEN_MANIFEST_VERSION, "gnd_version": "0.0.0",
             "model": {"path": "sample.yaml", "sha256": "0" * 64}, "files": []},
        ),
        "extract": (
            extract, "MAX_MANIFEST_BYTES", extract.read_document_manifest, extract.ManifestError,
            _manifest_doc(),
        ),
        "coverage": (
            coverage, "MAX_EVIDENCE_BYTES", lambda p: read_json_document(p, kind="check"),
            CoverageInputError, {"schema_version": coverage.PAYLOAD_SCHEMA_VERSION},
        ),
        "index": (input_policy, "MAX_BYTES", _read_index_json, IndexValidationError, {"x": 1}),
    }
    module, key, reader, error, document = examples[kind]
    raw = json.dumps(document).encode()
    monkeypatch.setattr(module, key, len(raw))
    path.write_bytes(raw)
    assert reader(path) is not None
    open_regular = safefs.open_regular

    def grow_before_open(source):
        with path.open("ab") as stream:
            stream.write(b" ")
        return open_regular(source)

    monkeypatch.setattr(safefs, "open_regular", grow_before_open)
    with pytest.raises(error, match="cap"):
        reader(path)


def test_standalone_model_and_schema_budgets(tmp_path, monkeypatch):
    import sys
    from importlib.util import module_from_spec, spec_from_file_location

    from test_review_fixes import FALLBACK

    spec = spec_from_file_location("standalone_ep2_validator", FALLBACK)
    validator = module_from_spec(spec)
    with monkeypatch.context() as patch:
        patch.setattr(sys, "dont_write_bytecode", True)
        spec.loader.exec_module(validator)
    path = tmp_path / "model.yaml"
    schema = tmp_path / "schema.json"
    schema.write_text("{}")
    path.write_text("a: 1")
    args = [str(path), "--schema", str(schema)]
    monkeypatch.setattr(validator, "MAX_DOCUMENT_BYTES", 4)
    assert validator.main(args) == 0
    path.write_text("a: 1 ")
    assert validator.main(args) == 1
    path.write_text("a: 1")
    schema.write_text("{}   ")
    assert validator.main(args) == validator.EX_DATAERR
    monkeypatch.setattr(validator, "MAX_DOCUMENT_BYTES", 1024)
    path.write_text("a: " + "[" * 64 + "0" + "]" * 64)
    assert validator.main(args) == validator.EX_DATAERR


def test_review_synthesis_size_band_when_file_grows(tmp_path, monkeypatch, capsys):
    from gnd import artifacts
    from gnd.review import runner, service

    run = tmp_path / "run"
    run.mkdir()
    source = tmp_path / "synthesis.json"
    source.write_bytes(b"{}")
    report = tmp_path / "review.md"
    monkeypatch.setattr(runner, "MAX_RUN_MARKER_BYTES", 2)
    monkeypatch.setattr(runner, "load_panel_run", lambda path: object())
    read = artifacts.read_regular_bounded

    def grow_after_preflight(*args, **kwargs):
        with source.open("ab") as handle:
            handle.write(b" ")
        return read(*args, **kwargs)

    monkeypatch.setattr(artifacts, "read_regular_bounded", grow_after_preflight)
    assert service._cmd_review_finalize(str(run), str(source), str(report)) == 3
    assert "2-byte cap" in capsys.readouterr().out
    assert not report.exists()
