"""Interruptible process boundary for privately registered derivation adapters."""
from __future__ import annotations

import json
import multiprocessing
import tempfile
import time
from pathlib import Path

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
    "execution-failure", "close-failure",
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


def _compile_pyrel_worker(adapter, plan, documents, output_path):
    """Compile bounded source without starting or importing the native runtime."""
    failure = None
    program = None
    try:
        compiled = adapter.compile(plan, documents)
        program = {
            "source": compiled.source, "base": compiled.base,
            "heads": compiled.heads, "work_bound": compiled.work_bound,
        }
    except BackendRefused as error:
        failure = error.reason if error.reason in _WORKER_REFUSALS else "execution-failure"
    except BaseException:  # noqa: BLE001 -- private compiler emits no diagnostics
        failure = "execution-failure"
    finally:
        try:
            adapter.close()
        except BaseException:  # noqa: BLE001 -- failed cleanup overrides an answer
            failure = "close-failure"
    payload = {"error": failure} if failure else {"program": program}
    try:
        encoded = json.dumps(
            payload, ensure_ascii=False, allow_nan=False,
            separators=(",", ":"),
        ).encode("utf-8")
        if len(encoded) > MAX_OUTPUT_BYTES:
            encoded = b'{"error":"resource-limit"}'
        Path(output_path).write_bytes(encoded)
    except (OSError, TypeError, ValueError):
        return


def _compile_pyrel_bounded(adapter, plan, documents, backend: str, end: float):
    """Finish the serial compiler before the parent launches the native worker."""
    context = multiprocessing.get_context("spawn")
    with tempfile.TemporaryDirectory(prefix="gnd-pyrel-compile-") as directory:
        output_path = Path(directory) / "program.json"
        process = context.Process(
            target=_compile_pyrel_worker,
            args=(adapter, plan, documents, str(output_path)),
        )
        try:
            if time.monotonic() >= end:
                raise BackendRefused(backend, "timeout")
            try:
                process.start()
            except Exception:  # noqa: BLE001 -- private spawn diagnostics stay private
                raise BackendRefused(backend, "execution-failure") from None
            process.join(max(0.0, end - time.monotonic()))
            if process.is_alive() or time.monotonic() >= end:
                raise BackendRefused(backend, "timeout")
            if process.exitcode != 0:
                raise BackendRefused(backend, "execution-failure")
            try:
                with output_path.open("rb") as stream:
                    encoded = stream.read(MAX_OUTPUT_BYTES + 1)
            except OSError:
                raise BackendRefused(backend, "malformed-result") from None
            if len(encoded) > MAX_OUTPUT_BYTES:
                raise BackendRefused(backend, "resource-limit")
            try:
                payload = input_policy.loads(encoded, max_bytes=MAX_OUTPUT_BYTES)
            except (TypeError, ValueError):
                raise BackendRefused(backend, "malformed-result") from None
            if time.monotonic() >= end:
                raise BackendRefused(backend, "timeout")
            if not isinstance(payload, dict):
                raise BackendRefused(backend, "malformed-result")
            if set(payload) == {"error"} and payload["error"] in _WORKER_REFUSALS:
                raise BackendRefused(backend, payload["error"])
            if set(payload) != {"program"}:
                raise BackendRefused(backend, "malformed-result")
            program = payload["program"]
            if (not isinstance(program, dict)
                    or set(program) != {"source", "base", "heads", "work_bound"}
                    or not isinstance(program["source"], str)
                    or not isinstance(program["base"], dict)
                    or not isinstance(program["heads"], list)
                    or type(program["work_bound"]) is not int):
                raise BackendRefused(backend, "malformed-result")
            return program
        finally:
            if process.is_alive():
                cleanup_end = time.monotonic() + CLEANUP_SECONDS
                process.terminate()
                process.join(max(0.0, CLEANUP_SECONDS / 2))
                if process.is_alive():
                    process.kill()
                    process.join(max(0.0, cleanup_end - time.monotonic()))
            if process.pid is not None:
                process.join(0)


def _execute_pyrel(adapter, plan, documents, backend: str, deadline: float):
    """Keep compilation bounded and the native worker under the request owner."""
    end = time.monotonic() + deadline
    failure = None
    answer = None
    try:
        program = _compile_pyrel_bounded(adapter, plan, documents, backend, end)
        if time.monotonic() >= end:
            raise BackendRefused(backend, "timeout")
        answer = adapter.execute_compiled_projection(program, plan, deadline=end)
    except BackendRefused as error:
        failure = (
            "timeout" if time.monotonic() >= end
            else error.reason if error.reason in _WORKER_REFUSALS else "execution-failure"
        )
    except BaseException:  # noqa: BLE001 -- preserve the closed private refusal boundary
        failure = "execution-failure"
    finally:
        try:
            adapter.close()
        except BaseException:  # noqa: BLE001 -- failed cleanup overrides an answer
            failure = "close-failure"
    if failure is not None:
        raise BackendRefused(backend, failure)
    try:
        result = validate_output(answer, plan, backend)
    except BackendRefused:
        if time.monotonic() >= end:
            raise BackendRefused(backend, "timeout") from None
        raise
    if time.monotonic() >= end:
        raise BackendRefused(backend, "timeout")
    return result


def execute(adapter, plan, documents, backend: str, *, deadline: float | None = None):
    """Run compile, execute and close within one deadline; always reap the worker."""
    if deadline is None:
        deadline = DEADLINE_SECONDS
    if backend == "pyrel" and callable(
        getattr(adapter, "execute_compiled_projection", None)
    ):
        return _execute_pyrel(adapter, plan, documents, backend, deadline)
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
