"""Interruptible process boundary for privately registered derivation adapters."""
from __future__ import annotations

import json
import multiprocessing
import os
import select
import signal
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
    "execution-failure", "close-failure", "unsupported-closure", "unsupported-precision",
})


def _worker_reason(error):
    reason = error.reason
    if type(reason) is not str or reason not in _WORKER_REFUSALS:
        return "execution-failure"
    if reason == "unsupported-precision" and error.backend != "duckdb":
        return "execution-failure"
    if reason == "unsupported-closure" and error.backend != "souffle":
        return "execution-failure"
    return reason


def _accepted_error(payload, backend):
    return (isinstance(payload, dict) and set(payload) == {"error"}
            and type(payload["error"]) is str and payload["error"] in _WORKER_REFUSALS
            and (payload["error"] != "unsupported-precision" or backend == "duckdb")
            and (payload["error"] != "unsupported-closure" or backend == "souffle"))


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
        failure = _worker_reason(error)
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


def _group_exists(group: int) -> bool:
    """A transient Darwin EPERM does not prove group disappearance."""
    try:
        os.killpg(group, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _cleanup_worker(process, group_ready, private) -> bool:
    """Reap the leader and wait for the supervised group before deleting its root."""
    cleanup_end = time.monotonic() + CLEANUP_SECONDS
    failed = False
    group = (
        process.pid if group_ready is not None and group_ready.is_set()
        else None
    )
    try:
        if process.pid is not None:
            # Darwin may report EPERM while the leader is still a zombie.
            process.join(0)
        if group is not None and _group_exists(group):
            try:
                os.killpg(group, signal.SIGTERM)
            except ProcessLookupError:
                group = None
            except PermissionError:
                pass
        else:
            group = None
        if process.is_alive():
            process.terminate()
            process.join(max(0.0, min(CLEANUP_SECONDS / 2, cleanup_end - time.monotonic())))
        # The reaped leader does not prove its descendants have exited.
        if group is not None:
            if _group_exists(group):
                try:
                    os.killpg(group, signal.SIGKILL)
                except ProcessLookupError:
                    group = None
                except PermissionError:
                    pass
            else:
                group = None
        if process.is_alive():
            process.kill()
        if process.pid is not None:
            process.join(max(0.0, cleanup_end - time.monotonic()))
        if process.is_alive():
            failed = True
    except Exception:  # noqa: BLE001 -- cleanup must preserve an earlier refusal
        failed = True
    finally:
        if group is not None:
            try:
                while _group_exists(group):
                    remaining = cleanup_end - time.monotonic()
                    if remaining <= 0:
                        failed = True
                        break
                    time.sleep(min(0.01, remaining))
            except Exception:  # noqa: BLE001 -- unknown group state is cleanup failure
                failed = True
        if private is not None:
            try:
                private.cleanup()
            except Exception:  # noqa: BLE001 -- report private cleanup failure
                failed = True
    return failed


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
        failure = _worker_reason(error)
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
            if _accepted_error(payload, backend):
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
        reason = _worker_reason(error)
        failure = (
            "timeout" if time.monotonic() >= end
            else reason if _accepted_error({"error": reason}, backend) else "execution-failure"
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
    completed = False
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
        if _accepted_error(payload, backend):
            raise BackendRefused(backend, payload["error"])
        if set(payload) != {"result"}:
            raise BackendRefused(backend, "malformed-result")
        result = validate_output(payload["result"], plan, backend)
        if time.monotonic() >= end:
            raise BackendRefused(backend, "timeout")
        completed = True
        return result
    finally:
        try:
            reader.close()
            close_failed = False
        except Exception:  # noqa: BLE001 -- close failure stays value-free
            close_failed = True
        cleanup_failed = _cleanup_worker(process, group_ready, private)
        if (close_failed or cleanup_failed) and completed:
            raise BackendRefused(backend, "close-failure")


def _send_payload(connection, payload):
    try:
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
    except BaseException:  # noqa: BLE001 -- absent output is safely refused
        return False
    return True


def _session_worker(connection, adapter, base, derived):
    session = None
    try:
        try:
            session = adapter.prepare(base, derived)
        except BackendRefused as error:
            _send_payload(connection, {"error": _worker_reason(error)})
            return
        except BaseException:  # noqa: BLE001 -- private startup diagnostics
            _send_payload(connection, {"error": "execution-failure"})
            return
        if not _send_payload(connection, {"ready": True}):
            return
        while True:
            try:
                command = connection.recv()
            except EOFError:
                return
            if command == "close":
                try:
                    session.close()
                    session = None
                    _send_payload(connection, {"closed": True})
                except BaseException:  # noqa: BLE001 -- no result after cleanup failure
                    _send_payload(connection, {"error": "close-failure"})
                return
            try:
                if not isinstance(command, tuple) or len(command) != 3 or command[0] != "run":
                    raise ValueError("protocol")
                answer = session.run(command[1], command[2])
            except BackendRefused as error:
                reason = _worker_reason(error)
                if reason in {"unsupported-feature", "unsupported-precision", "resource-limit"}:
                    try:
                        session.reset()
                    except BaseException:  # noqa: BLE001 -- failed cleanup invalidates the worker
                        _send_payload(connection, {"error": "execution-failure"})
                        return
                    if not _send_payload(connection, {"error": reason}):
                        return
                    continue
                _send_payload(connection, {"error": reason})
                return
            except BaseException:  # noqa: BLE001 -- private execution diagnostics
                _send_payload(connection, {"error": "execution-failure"})
                return
            try:
                session.reset()
            except BaseException:  # noqa: BLE001 -- no result after failed cleanup
                _send_payload(connection, {"error": "execution-failure"})
                return
            if not _send_payload(connection, {"result": answer}):
                return
    finally:
        if session is not None:
            try:
                session.close()
            except BaseException:  # noqa: BLE001 -- process exit discards the session
                connection.close()
        connection.close()


class SnapshotSession:
    """One worker per snapshot, started only for the first eligible request."""

    def __init__(self):
        self._process = None
        self._connection = None
        self._invalid = False

    def _receive(self, backend, end):
        connection = self._connection
        if not connection.poll(max(0.0, end - time.monotonic())):
            raise BackendRefused(backend, "timeout")
        try:
            encoded = connection.recv_bytes(maxlength=MAX_OUTPUT_BYTES)
        except EOFError:
            raise BackendRefused(backend, "execution-failure") from None
        except (OSError, ValueError):
            raise BackendRefused(backend, "malformed-result") from None
        try:
            payload = input_policy.loads(encoded, max_bytes=MAX_OUTPUT_BYTES)
        except (TypeError, ValueError):
            raise BackendRefused(backend, "malformed-result") from None
        if not isinstance(payload, dict):
            raise BackendRefused(backend, "malformed-result")
        if time.monotonic() > end:
            raise BackendRefused(backend, "timeout")
        return payload

    def execute(self, adapter, plan, base, derived, backend, max_rows, *, deadline=None):
        if self._invalid:
            raise BackendRefused(backend, "execution-failure")
        if deadline is None:
            deadline = DEADLINE_SECONDS
        end = time.monotonic() + deadline
        reusable_refusal = False
        try:
            if self._process is None:
                context = multiprocessing.get_context("spawn")
                reader, writer = context.Pipe(duplex=True)
                process = context.Process(
                    target=_session_worker, args=(writer, adapter, dict(base), frozenset(derived))
                )
                self._connection = reader
                self._process = process
                try:
                    process.start()
                except Exception:  # noqa: BLE001 -- startup diagnostics are private
                    raise BackendRefused(backend, "execution-failure") from None
                finally:
                    writer.close()
                ready = self._receive(backend, end)
                if _accepted_error(ready, backend):
                    raise BackendRefused(backend, ready["error"])
                if ready != {"ready": True}:
                    raise BackendRefused(backend, "malformed-result")
            self._connection.send(("run", plan, max_rows))
            payload = self._receive(backend, end)
            if _accepted_error(payload, backend):
                reusable_refusal = (
                    payload["error"] in {
                        "unsupported-feature", "unsupported-precision", "resource-limit"
                    }
                    and self._process.is_alive()
                )
                raise BackendRefused(backend, payload["error"])
            if set(payload) != {"result"}:
                raise BackendRefused(backend, "malformed-result")
            result = validate_output(payload["result"], plan, backend)
            if time.monotonic() > end:
                raise BackendRefused(backend, "timeout")
            return result
        except BackendRefused:
            if not reusable_refusal:
                self._invalid = True
                self.close()
            raise
        except Exception:  # noqa: BLE001 -- protocol and pickling errors stay private
            self._invalid = True
            self.close()
            raise BackendRefused(backend, "execution-failure") from None

    def close(self):
        connection, process = self._connection, self._process
        self._connection = None
        self._process = None
        try:
            if process is None or process.pid is None:
                return
            cleanup_end = time.monotonic() + CLEANUP_SECONDS
            if process.is_alive() and connection is not None and not self._invalid:
                try:
                    connection.send("close")
                    if connection.poll(max(0.0, cleanup_end - time.monotonic()) / 2):
                        connection.recv_bytes(maxlength=MAX_OUTPUT_BYTES)
                except (EOFError, OSError, ValueError):
                    pass
            process.join(max(0.0, cleanup_end - time.monotonic()) / 2)
            if process.is_alive():
                process.terminate()
                process.join(max(0.0, cleanup_end - time.monotonic()))
            if process.is_alive():
                process.kill()
                process.join(max(0.0, cleanup_end - time.monotonic()))
        finally:
            if connection is not None:
                connection.close()
