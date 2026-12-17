"""Interruptible process boundary for privately registered derivation adapters."""
from __future__ import annotations

import json
import multiprocessing
import os
import select
import signal
import tempfile
import time

from gnd import input_policy
from gnd.derivation_backends import (
    CLEANUP_SECONDS,
    DEADLINE_SECONDS,
    MAX_OUTPUT_BYTES,
    BackendRefused,
    validate_output,
)

_WORKER_REFUSALS = frozenset({
    "unsupported-feature", "resource-limit", "malformed-result", "timeout",
    "execution-failure", "close-failure", "unsupported-closure",
})


def _worker(connection, adapter, plan, documents, root, deadline, group_ready):
    if root is not None:
        os.setsid()
        group_ready.set()
        adapter.configure_worker(root, deadline)
    failure = None
    answer = None
    try:
        compiled = adapter.compile(plan, documents)
        answer = adapter.execute(compiled, plan.base)
    except BackendRefused as error:
        failure = error.reason if error.reason in _WORKER_REFUSALS else "execution-failure"
    except BaseException:  # noqa: BLE001 -- worker output is deliberately value-free
        failure = "execution-failure"
    finally:
        try:
            adapter.close()
        except BaseException:  # noqa: BLE001 -- never publish a result after failed cleanup
            failure = "close-failure"
    try:
        payload = {"error": failure} if failure else {"result": answer}
        parts = []
        total = 0
        for segment in json.JSONEncoder(
            ensure_ascii=False, allow_nan=False, separators=(",", ":")
        ).iterencode(payload):
            chunk = segment.encode("utf-8")
            total += len(chunk)
            if total > MAX_OUTPUT_BYTES:
                parts = [b'{"error":"resource-limit"}']
                break
            parts.append(chunk)
        connection.send_bytes(b"".join(parts))
    except BaseException:  # noqa: BLE001 -- parent maps absent output to a safe code
        return
    finally:
        connection.close()


def _receive(reader, end: float, backend: str) -> bytes:
    """Read a complete multiprocessing frame within the request deadline."""
    def exact(length: int) -> bytes:
        chunks = []
        while length:
            remaining = end - time.monotonic()
            if remaining <= 0 or not select.select([reader.fileno()], [], [], remaining)[0]:
                raise BackendRefused(backend, "timeout")
            part = os.read(reader.fileno(), min(length, 65536))
            if not part:
                raise BackendRefused(backend, "execution-failure")
            chunks.append(part)
            length -= len(part)
        return b"".join(chunks)

    length = int.from_bytes(exact(4), "big", signed=True)
    if length < 0 or length > MAX_OUTPUT_BYTES:
        raise BackendRefused(backend, "malformed-result")
    return exact(length)


def execute(adapter, plan, documents, backend: str, *, deadline: float | None = None):
    """Run compile, execute and close within one deadline; always reap the worker."""
    if deadline is None:
        deadline = DEADLINE_SECONDS
    deadline = min(deadline, DEADLINE_SECONDS)
    context = multiprocessing.get_context("spawn")
    reader, writer = context.Pipe(duplex=False)
    end = time.monotonic() + deadline
    private = (
        tempfile.TemporaryDirectory(prefix="gnd-derivation-souffle-")
        if getattr(adapter, "supervise_group", False) else None
    )
    root = private.name if private is not None else None
    group_ready = context.Event() if private is not None else None
    process = context.Process(
        target=_worker, args=(writer, adapter, plan, documents, root, end, group_ready)
    )
    try:
        try:
            process.start()
        except Exception:  # noqa: BLE001 -- process startup diagnostics stay private
            raise BackendRefused(backend, "execution-failure") from None
        finally:
            writer.close()
        encoded = _receive(reader, end, backend)
        process.join(max(0.0, end - time.monotonic()))
        if process.is_alive() or time.monotonic() >= end:
            raise BackendRefused(backend, "timeout")
        if process.exitcode != 0:
            raise BackendRefused(backend, "execution-failure")
        try:
            payload = input_policy.loads(encoded, max_bytes=MAX_OUTPUT_BYTES)
        except (TypeError, ValueError):
            raise BackendRefused(backend, "malformed-result") from None
        if not isinstance(payload, dict):
            raise BackendRefused(backend, "malformed-result")
        if set(payload) == {"error"} and payload["error"] in _WORKER_REFUSALS:
            raise BackendRefused(backend, payload["error"])
        if set(payload) != {"result"}:
            raise BackendRefused(backend, "malformed-result")
        result = validate_output(payload["result"], plan, backend)
        if time.monotonic() >= end:
            raise BackendRefused(backend, "timeout")
        return result
    finally:
        reader.close()
        cleanup_end = time.monotonic() + CLEANUP_SECONDS
        try:
            if process.pid is not None:
                # Reap a worker that exited before its first response. Darwin
                # can report EPERM for killpg while that leader is a zombie.
                process.join(0)
            group = (
                process.pid if group_ready is not None and group_ready.is_set()
                else None
            )
            if group is not None:
                try:
                    os.killpg(group, signal.SIGTERM)
                except (ProcessLookupError, PermissionError):
                    pass
            if process.is_alive():
                process.terminate()
                process.join(max(0.0, min(CLEANUP_SECONDS / 2, cleanup_end - time.monotonic())))
            # The leader may already be reaped while descendants remain in its group.
            if group is not None:
                try:
                    os.killpg(group, signal.SIGKILL)
                except (ProcessLookupError, PermissionError):
                    pass
            if process.is_alive():
                process.kill()
            if process.pid is not None:
                process.join(max(0.0, cleanup_end - time.monotonic()))
        finally:
            if private is not None:
                private.cleanup()
