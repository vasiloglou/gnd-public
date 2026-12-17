"""Interruptible process boundary for privately registered derivation adapters."""
from __future__ import annotations

import json
import multiprocessing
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


def _worker(connection, adapter, plan, documents):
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


def execute(adapter, plan, documents, backend: str, *, deadline: float | None = None):
    """Run compile, execute and close within one deadline; always reap the worker."""
    if deadline is None:
        deadline = DEADLINE_SECONDS
    context = multiprocessing.get_context("spawn")
    reader, writer = context.Pipe(duplex=False)
    process = context.Process(target=_worker, args=(writer, adapter, plan, documents))
    end = time.monotonic() + deadline
    try:
        try:
            process.start()
        except Exception:  # noqa: BLE001 -- process startup diagnostics stay private
            raise BackendRefused(backend, "execution-failure") from None
        finally:
            writer.close()
        if not reader.poll(max(0.0, end - time.monotonic())):
            raise BackendRefused(backend, "timeout")
        try:
            encoded = reader.recv_bytes(maxlength=MAX_OUTPUT_BYTES)
        except EOFError:
            raise BackendRefused(backend, "execution-failure") from None
        except (OSError, ValueError):
            raise BackendRefused(backend, "malformed-result") from None
        process.join(max(0.0, end - time.monotonic()))
        if process.is_alive() or time.monotonic() > end:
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
        if time.monotonic() > end:
            raise BackendRefused(backend, "timeout")
        return result
    finally:
        reader.close()
        if process.is_alive():
            cleanup_end = time.monotonic() + CLEANUP_SECONDS
            process.terminate()
            process.join(max(0.0, CLEANUP_SECONDS / 2))
            if process.is_alive():
                process.kill()
                process.join(max(0.0, cleanup_end - time.monotonic()))
        if process.pid is not None:
            process.join(0)
