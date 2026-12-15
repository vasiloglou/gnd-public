import io

import pytest
from ruamel.yaml import YAML
from ruamel.yaml.reader import Reader

from gnd.yaml_comments import BulkCommentScanner, BulkGuardScanner


class MeasuredBuffer(str):
    copied = 0

    def __getitem__(self, key):
        value = super().__getitem__(key)
        if isinstance(key, slice):
            type(self).copied += len(value)
        return value


class MeasuredReader(Reader):
    @Reader.stream.setter
    def stream(self, value):
        Reader.stream.fset(self, value)
        if isinstance(value, str):
            self.buffer = MeasuredBuffer(self.buffer)


@pytest.mark.parametrize('kind,scanner', [('safe', BulkGuardScanner), ('rt', BulkCommentScanner)])
def test_short_comment_scanning_keeps_buffer_copying_linear(kind, scanner):
    text = '# x\n' * 4096 + 'key: value\n'
    yaml = YAML(typ=kind)
    yaml.Reader = MeasuredReader
    yaml.Scanner = scanner
    MeasuredBuffer.copied = 0
    document = yaml.load(text)
    assert document['key'] == 'value'
    assert MeasuredBuffer.copied <= 3 * len(text)
    if kind == 'rt':
        output = io.StringIO()
        yaml.dump(document, output)
        assert output.getvalue() == text


def test_p3_guarded_decisions_comment_runs(tmp_path):
    import json
    import time

    from gnd import decisions

    request = tmp_path / "commented.yaml"
    entries = [{"proposal": "renewal", "decision": "reject"}]
    body = json.dumps({"format": decisions.DECISIONS_FORMAT, "root_sha256": "a" * 64, "decisions": entries}).encode()
    for size in (60 * 1024, 120 * 1024, 240 * 1024, 480 * 1024, decisions.MAX_BYTES):
        count, padding = divmod(size - len(body), 4)
        request.write_bytes(b"# x\n" * count + body + b" " * padding)
        started = time.monotonic()
        assert decisions.load_decisions(request)["decisions"] == entries
        elapsed = time.monotonic() - started
        print(f"{size // 1024} KiB {elapsed:.4f} s")
        assert elapsed < 20
    request.write_bytes(request.read_bytes() + b" ")
    with pytest.raises(decisions.DecisionsError, match="larger than"):
        decisions.load_decisions(request)
