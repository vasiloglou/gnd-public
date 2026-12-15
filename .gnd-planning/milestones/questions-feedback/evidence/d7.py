"""Compare D7 failures with the detached PR 441 checkout. Run from the candidate root."""

import argparse
import hashlib
import io
import os
import shutil
import subprocess
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory, TemporaryFile
from unittest.mock import patch

from gnd import input_policy
from gnd.artifacts import ArtifactError, read_regular_file_bytes

PIN = "507ee843711a1874e13d95b96a9de3f4b17ac220"
ROOT = Path.cwd()
SCAFFOLD = Path("tests/test_development_scaffold.py")
CONFIG = {"pyproject.toml", ".ruff.toml", "ruff.toml", ".gitignore", ".ignore"}
CAP = 16 << 20


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def check_pin(base):
    def git(*args):
        result = subprocess.run(
            ["git", "--no-optional-locks", *args],
            cwd=base,
            capture_output=True,
            check=True,
            timeout=60,
        )
        require(not result.stderr, "Git inspection warning")
        return result.stdout.rstrip(b"\n")

    require(
        base != ROOT and git("rev-parse", "--show-toplevel") == os.fsencode(base),
        "expected separate base checkout",
    )
    require(
        git("rev-parse", "HEAD") == PIN.encode()
        and git("rev-parse", "--abbrev-ref", "HEAD") == b"HEAD",
        "wrong or attached base",
    )
    require(not git("status", "--porcelain", "--untracked-files=all"), "dirty base")


def read(root, path):
    return read_regular_file_bytes(root, str(path), label=str(path), max_bytes=CAP)


def inventory(root):
    """Independently check coverage because Path.rglob may suppress scan errors."""

    def fail(error):
        raise error

    definitions = {SCAFFOLD: read(root, SCAFFOLD)}
    documents = set()
    for directory, dirs, files in os.walk(root, onerror=fail):
        dirs[:] = sorted(set(dirs) - {".git", ".venv", "__pycache__"})
        parent = Path(directory).relative_to(root)
        for name in files:
            if name.endswith(".md"):
                documents.add(parent / name)
            if name in CONFIG and not {".pytest_cache", ".ruff_cache"}.intersection(parent.parts):
                definitions[parent / name] = read(root, parent / name)
    return definitions, documents


def links(root, scaffold, documents):
    missing = Counter()
    seen = set()

    def collect(root, path):
        relative = path.relative_to(root)
        seen.add(relative)
        raw = read(root, relative)
        origin = relative
        if relative in scaffold.RETAINED_DOCUMENT_ORIGINS:
            origin, digest = scaffold.RETAINED_DOCUMENT_ORIGINS[relative]
            require(hashlib.sha256(raw).hexdigest() == digest, f"changed snapshot {relative}")
        exceptions = scaffold.RETAINED_EXTERNAL_REFERENCES.get(relative, ())
        text = io.StringIO(raw.decode(), newline=None).read()
        for href in scaffold.DocumentLinks(text).hrefs:
            if "://" in href or href.startswith(("#", "<")) or href in exceptions:
                continue
            target = root / origin.parent / href.partition("#")[0]
            try:
                target.stat()
            except (FileNotFoundError, NotADirectoryError):
                missing[relative, href] += 1

    # Keep the scaffold's required inputs, traversal and bootstrap assertions.
    with patch.object(scaffold, "check_document_references", collect):
        scaffold.check_references(root)
    require(
        seen == documents and scaffold.RETAINED_DOCUMENT_ORIGINS.keys() <= seen,
        "incomplete scaffold inspection",
    )
    return missing


def diagnostics(root, ruff):
    with TemporaryFile() as output:
        result = subprocess.run(
            [ruff, "check", "--output-format", "json", "--no-cache", "--no-fix"],
            cwd=root,
            stdout=output,
            stderr=subprocess.PIPE,
            timeout=180,
            check=False,
        )
        require(not result.stderr and result.returncode in (0, 1), f"Ruff failed in {root}")
        output.seek(0)
        rows = input_policy.load(output, max_bytes=CAP)
    require(
        isinstance(rows, list) and result.returncode == int(bool(rows)), "inconsistent Ruff result"
    )

    @lru_cache(maxsize=1)
    def source(path):
        text = read(root, path).decode("utf-8-sig")
        return io.StringIO(text, newline=None).read().split("\n")

    def position(point, lines):
        row, column = point["row"], point["column"]
        require(
            type(row) is int
            and type(column) is int
            and 1 <= row <= len(lines)
            and 1 <= column <= len(lines[row - 1]) + 1,
            "invalid Ruff position",
        )
        return row, column

    counts = Counter()
    for item in rows:
        code, message = item["code"], item["message"]
        require(
            all(isinstance(s, str) and s for s in (code, message))
            and code != "E902"
            and item["cell"] is None,
            "uninspectable diagnostic",
        )
        path = Path(item["filename"]).relative_to(root)
        lines = source(path)
        start, left = position(item["location"], lines)
        end, right = position(item["end_location"], lines)
        require((start, left) <= (end, right), "reversed Ruff span")
        # Ruff ends are exclusive. Do not include an unrelated following line.
        stop = end - 1 if end > start and right == 1 else end
        excerpt = tuple(lines[start - 1 : stop])
        counts[path, code, message, excerpt, left, end - start, right] += 1
    return counts


def self_test(scaffold, ruff):
    import pytest

    with TemporaryDirectory() as directory:
        root = Path(directory).resolve()
        (root / "pyproject.toml").write_bytes(read(ROOT, Path("pyproject.toml")))
        source = root / "sample.py"
        source.write_text("print(missing)\nprint(missing)\nprint(other)\nprint(other)\n")
        before = diagnostics(root, ruff)
        source.write_text("\nprint(missing)\nprint(missing)\n")
        moved = diagnostics(root, ruff)
        assert moved.total() == 2 and not moved - before
        source.write_text("print(missing)\n" * 3)
        assert (diagnostics(root, ruff) - before).total() == 1
        source.write_text("print(missing)\ntuple(missing)\n")
        after = diagnostics(root, ruff)
        assert after.total() < before.total() and (after - before).total() == 1

        for name in scaffold.REQUIRED:
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        boot = root / "docs/development/bootstrap.md"
        boot.write_text("No source-checkout bootstrap is required. Phase 3 is historical.")
        page = root / "README.md"
        snapshot = Path("snapshot.md")
        raw = b"[relative](bootstrap.md) [external](elsewhere)"
        (root / snapshot).write_bytes(raw)
        origins = {snapshot: (boot.relative_to(root), hashlib.sha256(raw).hexdigest())}
        (root / SCAFFOLD).parent.mkdir(exist_ok=True)
        (root / SCAFFOLD).write_bytes(read(ROOT, SCAFFOLD))
        definitions, documents = inventory(root)
        (root / ".ruff.toml").write_text("exclude = ['sample.py']")
        assert inventory(root)[0] != definitions
        with (
            patch.dict(scaffold.RETAINED_DOCUMENT_ORIGINS, origins, clear=True),
            patch.dict(scaffold.RETAINED_EXTERNAL_REFERENCES, {snapshot: {"elsewhere"}}),
        ):
            page.write_text("[a](gone) [b](gone) [c](old) [d](old)\n")
            before = links(root, scaffold, documents)
            assert before.total() == 4
            page.write_text("[a](gone) [b](gone) [c](new)\n")
            after = links(root, scaffold, documents)
            assert after.total() < before.total()
            assert after - before == {(Path("README.md"), "new"): 1}
            page.write_text("[a](gone) [b](gone) [c](gone)\n")
            assert (links(root, scaffold, documents) - before).total() == 1
            with pytest.raises(ValueError, match="incomplete"):
                links(root, scaffold, documents - {snapshot})
            (root / snapshot).write_bytes(raw + b"\n")
            with pytest.raises(ValueError, match="changed snapshot"):
                links(root, scaffold, documents)
            (root / snapshot).write_bytes(raw)
            boot.write_text("historical Phase 3")
            with pytest.raises(AssertionError):
                links(root, scaffold, documents)
            boot.unlink()
            with pytest.raises(AssertionError):
                links(root, scaffold, documents)
    print("D7 controls passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", nargs="?", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    require(__debug__, "scaffold assertions must be enabled")
    require(args.self_test != bool(args.base), "supply BASE or --self-test")
    ruff = shutil.which("ruff")
    require(ruff, "Ruff unavailable")
    if args.base:
        base = args.base.resolve(strict=True)
        check_pin(base)
        definitions, original = inventory(base)
        candidate, current = inventory(ROOT)
        require(definitions == candidate, "changed D7 check definitions")
        require(original <= current, "missing baseline documents")

    sys.path.insert(0, str(ROOT / "tests"))
    import test_development_scaffold as scaffold

    if args.self_test:
        return self_test(scaffold, ruff)
    failed = False
    for label, before, after in [
        ("Ruff", diagnostics(base, ruff), diagnostics(ROOT, ruff)),
        ("links", links(base, scaffold, original), links(ROOT, scaffold, current)),
    ]:
        added = after - before
        print(f"{label} base={before.total()} candidate={after.total()} added={added.total()}")
        for key, count in added.items():
            print(f"  {count} × {key[0]} {key[1]}")
        failed |= bool(added)
    check_pin(base)
    return int(failed)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (
        ArtifactError,
        AssertionError,
        OSError,
        ValueError,
        subprocess.SubprocessError,
    ) as error:
        sys.exit(f"D7 inspection failed ({type(error).__name__}) {error}")
