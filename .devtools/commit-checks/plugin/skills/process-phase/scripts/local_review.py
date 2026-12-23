"""Offline MLX packet transport for the installed milestone grant dispatcher.

The operator authenticates the OS, Python distribution and sealed trees before
pinning them. No client discovery, network fallback, CLI or output in a checkout.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import selectors
import stat
import subprocess
import sys
import tempfile
import time


PROFILE = "(version 1)(allow default)(deny network*)"
MODEL = "Qwen3.6-35B-A3B-4bit"
INPUT_LIMIT = 128 * 1024
OUTPUT_LIMIT = 64 * 1024
TIMEOUT = 300
REFUSAL = "local review refused"


def require(condition):
    if not condition:
        raise ValueError(REFUSAL)


def system_sandbox():
    require(sys.platform == "darwin")
    binary = Path("/usr/bin/sandbox-exec")
    require(binary.lstat().st_uid == 0)
    return binary


def sealed_tree(root, checks):
    """Hash the complete read-only materialization, including imported code and weights."""
    checks.directory(root)
    checks.outside_git(root)
    payload = {}

    def visit(folder):
        before = folder.lstat()
        checks.safe_mode(before, directory=True)
        require(not before.st_mode & 0o222 and not (folder / ".git").exists())
        for path in folder.iterdir():
            info = path.lstat()
            if stat.S_ISDIR(info.st_mode):
                visit(path)
            else:
                require(not info.st_mode & 0o7222 and info.st_nlink == 1)
                with checks.reader(path, checked_parent=True) as stream:
                    payload[path.relative_to(root).as_posix()] = hashlib.file_digest(stream, "sha256").hexdigest()
        after = folder.lstat()
        require(os.path.samestat(before, after) and before.st_ctime_ns == after.st_ctime_ns)

    visit(root)
    require(payload)
    return checks.digest(checks.canonical(payload))


def verify_runtime(host, approved, checks):
    """Bind the entire private configuration digest to one signed reviewer identity."""
    raw = checks.read(host.state / "local-review.json", private=True)
    config = checks.decode(raw)
    checks.fields(config, "version uid sandbox python runtime model")
    checks.version(config)
    checks.number(config["uid"])
    require(config["uid"] == os.getuid())
    reviewer = approved["reviewer"]
    require(reviewer["route"] == "mlx-local" and reviewer["recipient"] == f"uid:{os.getuid()}"
            and reviewer["model"] == MODEL + "@" + checks.digest(raw) and reviewer["effort"] == "fixed")
    require(approved["data"] == dict(read=["packet"], send=[], private_paths=[], retention_days=0))
    sandbox = checks.pinned_binary(config["sandbox"], host.forbidden)
    require(Path(sandbox) == system_sandbox())
    python = checks.pinned_binary(config["python"], host.forbidden)
    runtime, model = (checks.executable(config[key]) for key in ("runtime", "model"))
    checks.separate(runtime, (*host.forbidden, model))
    checks.separate(model, host.forbidden)
    require(Path(python) == runtime / "bin/python3.12")
    for key, root in (("runtime", runtime), ("model", model)):
        require(sealed_tree(root, checks) == config[key]["sha256"])
    return sandbox, python, str(model)


def verdict(raw):
    """Keep valid UTF-8 verbatim. No Markdown decoration, second verdict or trailing prose."""
    require(type(raw) is bytes and 0 < len(raw) <= OUTPUT_LIMIT and b"\0" not in raw)
    try:
        text = raw.decode("utf-8")
    except UnicodeError:
        raise ValueError(REFUSAL) from None
    body = text[:-2] if text.endswith("\r\n") else text.removesuffix("\n")
    last = body.rsplit("\n", 1)[-1]
    require(last in ("VERDICT: APPROVE", "VERDICT: CHANGES_REQUESTED") and text.count("VERDICT:") == 1)
    return text


def _bounded_output(child, deadline):
    raw = bytearray()
    with selectors.DefaultSelector() as selector:
        selector.register(child.stdout, selectors.EVENT_READ)
        while True:
            require(selector.select(max(0, deadline - time.monotonic())))
            chunk = os.read(child.stdout.fileno(), OUTPUT_LIMIT + 1 - len(raw))
            if not chunk:
                break
            raw.extend(chunk)
            require(len(raw) <= OUTPUT_LIMIT)
    require(child.wait(timeout=max(0, deadline - time.monotonic())) == 0)
    return verdict(bytes(raw))


def _generate(host, approved, checks, packet, recheck):
    """Only the locked dispatcher supplies verified values and the final live check."""
    sandbox, python, model = verify_runtime(host, approved, checks)
    require(type(packet) is bytes and 0 < len(packet) <= INPUT_LIMIT)
    command = [sandbox, "-p", PROFILE, python, "-I", "-B", "-m", "mlx_lm", "generate",
               "--model", model, "--prompt", "-", "--max-tokens", "1024", "--temp", "0",
               "--chat-template-config", '{"enable_thinking":false}', "--verbose", "false"]
    # A private unlinked input avoids blocking on a full pipe while enforcing the output bound.
    with tempfile.TemporaryDirectory(dir=host.state) as home, tempfile.TemporaryFile(dir=home) as source:
        source.write(packet)
        source.seek(0)
        env = dict(HOME=home, PATH="/usr/bin:/bin", HF_HUB_OFFLINE="1",
                   TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
        recheck()
        deadline = time.monotonic() + TIMEOUT
        with subprocess.Popen(command, cwd=home, env=env, stdin=source, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, start_new_session=True) as child:
            try:
                return _bounded_output(child, deadline)
            finally:
                if child.poll() is None:
                    child.kill()
