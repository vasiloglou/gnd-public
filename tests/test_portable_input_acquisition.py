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
