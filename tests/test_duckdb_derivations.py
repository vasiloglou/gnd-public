"""Native C1 controls for the privately injected DuckDB derivation adapter."""
from __future__ import annotations

import json
import multiprocessing
import time
from dataclasses import replace

import pytest

from gnd import api
from gnd.derivation_backend_duckdb import DuckDBAdapter, _Session
from gnd.derivation_backend_process import SnapshotSession, _worker
from gnd.derivation_backends import (
    _REGISTERED,
    BackendRefused,
    Clause,
    Component,
    Plan,
    validate_output,
)
from gnd.extensions import _TypedRelation
from tests.test_derivation_backend_api import _pair

ROLES = (("left", "String"), ("right", "String"))


def _relation(name, rows, *, covered=True):
    return _TypedRelation(name, ROLES, tuple(rows), covered=covered)


def _atom(name, **bindings):
    return {"fact_type": name, "bind": bindings}


def _clause(head, index, body, *, negative=(), where=(), projection=None):
    rule = {
        "body": list(body),
        "negate": list(negative),
        "head": projection or {"left": "$x", "right": "$y"},
    }
    if where:
        rule["where"] = list(where)
    kinds = ("positive", "negation") if negative else ("positive",)
    return Clause(head, index, kinds, rule, rule)


def _plan(*components, base):
    heads = tuple(head for component in components for head in component.heads)
    return Plan(heads, tuple(components), {head: ROLES for head in heads}, base)


def _component(head, *clauses):
    return Component((head,), clauses)


def _base():
    return {
        "pair": _relation("pair", (
            ("a", "b"), ("a", "b"), ("a", "a"),
            ("A", "b"), ("é\n", "quote'\n"),
        )),
        "blocked": _relation("blocked", (("a", "b"), ("A", "b"))),
    }


def _eligible():
    return _clause(
        "eligible", 0, (_atom("pair", left="$x", right="$y"),),
        negative=(_atom("blocked", left="$x", right="$y"),),
    )


def _swapped():
    return _clause(
        "swapped", 0, (_atom("eligible", left="$y", right="$x"),),
        projection={"left": "$x", "right": "$y"},
    )


def test_one_shot_worker_preserves_safe_refusal():
    class Refusing:
        def compile(self, _plan, _documents):
            raise BackendRefused("duckdb", "unsupported-feature")

        def close(self):
            pass

    class Sink:
        def send_bytes(self, encoded):
            self.payload = json.loads(encoded)

        def close(self):
            pass

    sink = Sink()
    _worker(sink, Refusing(), None, None)
    assert sink.payload == {"error": "unsupported-feature"}


def test_first_query():
    """The default lane executes the MVP on pinned DuckDB when installed."""
    pytest.importorskip("duckdb")
    base = _base()
    session = DuckDBAdapter().prepare(base, {"eligible", "swapped"})
    try:
        first = _plan(_component("eligible", _eligible()), base=base)
        actual = session.run(first, 1000)
        assert {tuple(row) for row in actual["relations"]["eligible"]} == {
            ("a", "a"), ("é\n", "quote'\n"),
        }
        assert len(actual["relations"]["eligible"]) == 2
        session.reset()
        second = _plan(
            _component("eligible", _eligible()),
            _component("swapped", _swapped()), base=base,
        )
        actual = session.run(second, 1000)
        assert {tuple(row) for row in actual["relations"]["swapped"]} == {
            ("a", "a"), ("quote'\n", "é\n"),
        }
        assert session.loaded_rows == 7
        assert session.load_batches == 2
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_union_constants_repeated_roles_and_binary_equality():
    import duckdb  # noqa: F401 -- native lane must have the pinned runtime

    base = _base()
    same = _clause(
        "answer", 0, (_atom("pair", left="$x", right="$x"),),
        projection={"left": "$x", "right": "$x"},
    )
    same_again = _clause(
        "answer", 1, (_atom("pair", left="$x", right="$x"),),
        projection={"left": "$x", "right": "$x"},
    )
    quote = _clause(
        "answer", 2, (_atom("pair", left="é\n", right="quote'\n"),),
        projection={"left": "é\n", "right": "quote'\n"},
    )
    plan = _plan(_component("answer", same, same_again, quote), base=base)
    session = DuckDBAdapter().prepare(base, {"answer"})
    try:
        actual = session.run(plan, 1000)["relations"]["answer"]
        assert {tuple(row) for row in actual} == {
            ("a", "a"), ("é\n", "quote'\n"),
        }
        assert len(actual) == 2
        settings = session.connection.execute(
            "SELECT current_setting('threads'), "
            "current_setting('enable_external_access'), "
            "current_setting('autoload_known_extensions'), "
            "current_setting('autoinstall_known_extensions'), "
            "current_setting('max_temp_directory_size')"
        ).fetchone()
        assert settings == (1, False, False, False, "0 bytes")
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_binary_string_equality_is_case_sensitive():
    import duckdb  # noqa: F401 -- native lane

    base = {"case": _relation("case", (("A", "a"), ("a", "a")))}
    same = _clause(
        "same", 0, (_atom("case", left="$x", right="$x"),),
        projection={"left": "$x", "right": "$x"},
    )
    session = DuckDBAdapter().prepare(base, {"same"})
    try:
        assert session.run(_plan(_component("same", same), base=base), 1000)[
            "relations"
        ]["same"] == [["a", "a"]]
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_two_key_absence_and_coverage():
    import duckdb  # noqa: F401 -- native lane

    base = _base()
    clause = _eligible()
    plan = _plan(_component("eligible", clause), base=base)
    session = DuckDBAdapter().prepare(base, {"eligible"})
    try:
        rows = session.run(plan, 1000)["relations"]["eligible"]
        assert {tuple(row) for row in rows} == {
            ("a", "a"), ("é\n", "quote'\n"),
        }
    finally:
        session.close()
    empty = dict(base, blocked=_relation("blocked", ()))
    session = DuckDBAdapter().prepare(empty, {"eligible"})
    try:
        rows = session.run(plan, 1000)["relations"]["eligible"]
        assert {tuple(row) for row in rows} == {
            ("a", "b"), ("a", "a"), ("A", "b"), ("é\n", "quote'\n"),
        }
    finally:
        session.close()
    uncovered = dict(base, blocked=replace(base["blocked"], covered=False))
    session = DuckDBAdapter().prepare(uncovered, {"eligible"})
    try:
        with pytest.raises(BackendRefused) as error:
            session.run(plan, 1000)
        assert error.value.reason == "unsupported-feature"
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_private_prepared_worker_isolation_and_output_limit(tmp_path, monkeypatch):
    import duckdb  # noqa: F401 -- native lane

    monkeypatch.setitem(_REGISTERED, "duckdb", DuckDBAdapter())
    model, population = _pair(tmp_path, dependency=True)
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        first = snapshot.evaluate(fact_types=["upstream"])
        assert len(first) == 1
        assert first[0]["fact_type"] == "upstream"
        assert first[0]["status"] == "complete"
        assert {row["id"] for row in first[0]["rows"]} == {"a", "b"}
        assert snapshot.evaluate(fact_types=["active"], max_rows=0) == [{
            "fact_type": "active", "status": "output-limit",
        }]
        second = snapshot.evaluate(fact_types=["active"])
        assert len(second) == 1
        assert second[0]["fact_type"] == "active"
        assert second[0]["status"] == "complete"
        assert {row["id"] for row in second[0]["rows"]} == {"a", "b"}
        child = snapshot._session._process
    assert child.pid is not None
    assert child.exitcode == 0
    assert not child.is_alive()
    snapshot.close()
    changed = json.loads(population.read_text())
    changed["facts"]["enabled"] = [{"id": "z"}]
    population.write_text(json.dumps(changed))
    with api.prepare_derivations(model, population, backend="duckdb") as second_snapshot:
        assert {row["id"] for row in second_snapshot.evaluate(
            fact_types=["active"]
        )[0]["rows"]} == {"z"}


class _HungSession(_Session):
    def _compile_clause(self, clause, head_roles):
        time.sleep(30)
        return super()._compile_clause(clause, head_roles)


class _HungAdapter(DuckDBAdapter):
    def prepare(self, base, derived):
        return _HungSession(base, derived)


class _RecordingSession(SnapshotSession):
    def close(self):
        if self._process is not None:
            self.last_process = self._process
        super().close()


class _AfterProgressSession(_Session):
    def __init__(self, base, derived, progress):
        super().__init__(base, derived)
        self.progress = progress

    def _compile_clause(self, clause, head_roles):
        if clause.head == "swapped" and self._derived_tables:
            self.progress.set()
            time.sleep(30)
        return super()._compile_clause(clause, head_roles)


class _AfterProgressAdapter(DuckDBAdapter):
    def __init__(self, progress):
        self.progress = progress

    def prepare(self, base, derived):
        return _AfterProgressSession(base, derived, self.progress)


class _RefusingSession(_Session):
    def run(self, plan, max_rows):
        raise BackendRefused("duckdb", "unsupported-feature")


class _RefusingAdapter(DuckDBAdapter):
    def prepare(self, base, derived):
        return _RefusingSession(base, derived)


@pytest.mark.derivation_oracle
def test_hung_compile_is_reaped_and_session_invalidated():
    import duckdb  # noqa: F401 -- native lane

    base = _base()
    plan = _plan(_component("eligible", _eligible()), base=base)
    worker = _RecordingSession()
    with pytest.raises(BackendRefused) as error:
        worker.execute(_HungAdapter(), plan, base, {"eligible"}, "duckdb", 1000,
                       deadline=0.4)
    assert error.value.reason == "timeout"
    assert worker._process is None
    assert worker.last_process.pid is not None
    assert worker.last_process.exitcode is not None
    assert not worker.last_process.is_alive()
    with pytest.raises(BackendRefused) as again:
        worker.execute(DuckDBAdapter(), plan, base, {"eligible"}, "duckdb", 1000)
    assert again.value.reason == "execution-failure"
    worker.close()


@pytest.mark.derivation_oracle
def test_post_progress_timeout_discards_partial_tables_and_reaps_child():
    import duckdb  # noqa: F401 -- native lane

    base = _base()
    plan = _plan(
        _component("eligible", _eligible()),
        _component("swapped", _swapped()), base=base,
    )
    progress = multiprocessing.get_context("spawn").Event()
    worker = _RecordingSession()
    try:
        with pytest.raises(BackendRefused) as error:
            worker.execute(
                _AfterProgressAdapter(progress), plan, base,
                {"eligible", "swapped"}, "duckdb", 1000, deadline=5.0,
            )
        assert progress.is_set(), "first derived table must exist before timeout"
        assert error.value.reason == "timeout"
        assert worker._invalid
        assert worker.last_process.pid is not None
        assert worker.last_process.exitcode is not None
        assert not worker.last_process.is_alive()
        assert worker._process is None
        with pytest.raises(BackendRefused) as again:
            worker.execute(DuckDBAdapter(), plan, base,
                           {"eligible", "swapped"}, "duckdb", 1000)
        assert again.value.reason == "execution-failure"
    finally:
        worker.close()
    fresh = DuckDBAdapter().prepare(base, {"eligible", "swapped"})
    try:
        rows = fresh.run(plan, 1000)["relations"]["swapped"]
        assert {tuple(row) for row in rows} == {
            ("a", "a"), ("quote'\n", "é\n")
        }
        assert len(rows) == 2
    finally:
        fresh.close()


@pytest.mark.derivation_oracle
def test_unsupported_and_malformed_cells():
    import duckdb  # noqa: F401 -- native lane

    base = _base()
    for invalid in ((None, "x"), ("only-one-column",)):
        broken = dict(base, pair=_relation("pair", (invalid,)))
        with pytest.raises(BackendRefused) as error:
            DuckDBAdapter().prepare(broken, {"eligible"})
        assert error.value.reason == "unsupported-feature"
    wide = _TypedRelation("numbers", (("number", "Integer"),), ((1 << 63,),))
    with pytest.raises(BackendRefused) as error:
        DuckDBAdapter().prepare({"numbers": wide}, set())
    assert error.value.reason == "unsupported-feature"
    session = DuckDBAdapter().prepare(base, {"eligible"})
    try:
        unsupported = replace(
            _eligible(), kinds=("positive", "aggregate"),
            rule={**_eligible().rule, "aggregate": {"fn": "count"}},
        )
        assert not DuckDBAdapter().supports("aggregate", unsupported)
        with pytest.raises(BackendRefused) as error:
            session.run(_plan(_component("eligible", unsupported), base=base), 1000)
        assert error.value.reason == "unsupported-feature"
        recursive = replace(_eligible(), kinds=("positive", "recursive"))
        with pytest.raises(BackendRefused) as error:
            session.run(_plan(_component("eligible", recursive), base=base), 1000)
        assert error.value.reason == "unsupported-feature"
        malformed = replace(_eligible(), rule={**_eligible().rule, "negate": None})
        with pytest.raises(BackendRefused) as error:
            session.run(_plan(_component("eligible", malformed), base=base), 1000)
        assert error.value.reason == "unsupported-feature"
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_missing_dependency_reserved_names_and_fanout():
    import duckdb

    base = _base()
    missing = DuckDBAdapter().prepare({"pair": base["pair"]}, {"eligible"})
    try:
        with pytest.raises(BackendRefused) as error:
            missing.run(_plan(_component("eligible", _eligible()), base=base), 1000)
        assert error.value.reason == "unsupported-feature"
    finally:
        missing.close()

    caller = duckdb.connect(":memory:")
    caller.execute("CREATE TABLE untouched (value INTEGER)")
    caller.execute("INSERT INTO untouched VALUES (7)")
    reserved = {
        "select": _relation("select", (("left", "right"),))
    }
    clause = _clause("from", 0, (_atom("select", left="$x", right="$y"),))
    session = DuckDBAdapter().prepare(reserved, {"from"})
    try:
        result = session.run(_plan(_component("from", clause), base=reserved), 1000)
        assert result["relations"]["from"] == [["left", "right"]]
        assert caller.execute("SELECT * FROM untouched").fetchall() == [(7,)]
    finally:
        session.close()
        caller.close()

    roles = (("value", "Integer"),)
    cross = {
        "left": _TypedRelation("left", roles, tuple((i,) for i in range(317))),
        "right": _TypedRelation("right", roles, tuple((i,) for i in range(317))),
    }
    rule = {
        "body": [_atom("left", value="$x"), _atom("right", value="$y")],
        "head": {"value": "$x"},
    }
    clause = Clause("fanout", 0, ("positive",), rule, rule)
    plan = Plan(("fanout",), (_component("fanout", clause),), {"fanout": roles}, cross)
    session = DuckDBAdapter().prepare(cross, {"fanout"})
    try:
        with pytest.raises(BackendRefused) as error:
            session.run(plan, 1000)
        assert error.value.reason == "resource-limit"
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_integer_filter_and_result_shape_controls():
    import duckdb  # noqa: F401 -- native lane

    roles = (("subject", "String"), ("score", "Integer"))
    base = {
        "measure": _TypedRelation(
            "measure", roles, (("a", 1), ("a", 3), ("b", 3))
        )
    }
    rule = {
        "body": [_atom("measure", subject="$subject", score="$score")],
        "where": [{"left": "$score", "operator": ">", "right": 1}],
        "head": {"subject": "$subject", "score": "$score"},
    }
    clause = Clause("high", 0, ("positive", "filter"), rule, rule)
    plan = Plan(("high",), (_component("high", clause),), {"high": roles}, base)
    session = DuckDBAdapter().prepare(base, {"high"})
    try:
        actual = session.run(plan, 1000)
        assert {tuple(row) for row in actual["relations"]["high"]} == {
            ("a", 3), ("b", 3),
        }
    finally:
        session.close()
    for bad in ([["a", None]], [["a"]], [["a", 3], ["a", 3]]):
        with pytest.raises(BackendRefused) as error:
            validate_output(
                {"relations": {"high": bad}, "intermediate_rows": 1},
                plan, "duckdb",
            )
        assert error.value.reason == "malformed-result"


@pytest.mark.derivation_oracle
def test_boolean_round_trip_and_strict_cell_types():
    import duckdb  # noqa: F401 -- native lane

    roles = (("on", "Boolean"),)
    base = {"switch": _TypedRelation("switch", roles, ((True,), (False,)))}
    rule = {"body": [_atom("switch", on="$flag")], "head": {"on": "$flag"}}
    clause = Clause("flags", 0, ("positive",), rule, rule)
    plan = Plan(("flags",), (_component("flags", clause),), {"flags": roles}, base)
    session = DuckDBAdapter().prepare(base, {"flags"})
    try:
        rows = session.run(plan, 1000)["relations"]["flags"]
        assert len(rows) == 2
        assert {row[0] for row in rows} == {False, True}
        assert all(type(row[0]) is bool for row in rows)
        session.reset()
        literal = {"body": [_atom("switch", on=True)], "head": {"on": False}}
        constant = Clause("flags", 0, ("positive",), literal, literal)
        assert session.run(Plan(("flags",), (_component("flags", constant),),
                                {"flags": roles}, base), 1000)["relations"]["flags"] == [[False]]
    finally:
        session.close()
    for invalid in (0, 1):
        broken = {"switch": _TypedRelation("switch", roles, ((invalid,),))}
        with pytest.raises(BackendRefused) as error:
            DuckDBAdapter().prepare(broken, {"flags"})
        assert error.value.reason == "unsupported-feature"
        with pytest.raises(BackendRefused) as error:
            validate_output({"relations": {"flags": [[invalid]]},
                             "intermediate_rows": 1}, plan, "duckdb")
        assert error.value.reason == "malformed-result"


@pytest.mark.derivation_oracle
def test_negative_bindings_and_unsupported_terms():
    import duckdb  # noqa: F401 -- native lane

    base = _base()
    session = DuckDBAdapter().prepare(base, {"eligible"})
    try:
        constant_negate = _clause(
            "eligible", 0, (_atom("pair", left="$x", right="$y"),),
            negative=(_atom("blocked", left="a", right="$y"),),
            projection={"left": "$x", "right": "safe"},
        )
        rows = session.run(_plan(_component("eligible", constant_negate), base=base),
                           1000)["relations"]["eligible"]
        assert {tuple(row) for row in rows} == {
            ("a", "safe"), ("é\n", "safe"),
        }
        session.reset()
        empty_bind = _clause(
            "eligible", 0, (_atom("pair", left="$x", right="$y"),),
            negative=(_atom("blocked"),),
        )
        assert session.run(_plan(_component("eligible", empty_bind), base=base),
                           1000)["relations"]["eligible"] == []
        session.reset()
        invalid_rules = [
            _clause("eligible", 0, (_atom("pair", left="$x", right="$y"),),
                    negative=(_atom("blocked", left="$new"),)),
            _clause("eligible", 0, (_atom("pair", left="$x", right="$y"),),
                    where=({"left": "$x", "operator": "=", "right": 1},)),
            _clause("eligible", 0, (_atom("pair", left="$x", right="$y"),),
                    where=({"left": True, "operator": "=", "right": 1},)),
            _clause("eligible", 0, (_atom("pair", left="a\x00b", right="$y"),)),
        ]
        for clause in invalid_rules:
            with pytest.raises(BackendRefused) as error:
                session.run(_plan(_component("eligible", clause), base=base), 1000)
            assert error.value.reason == "unsupported-feature"
    finally:
        session.close()

    boolean_roles = (("on", "Boolean"),)
    boolean_base = {"switch": _TypedRelation("switch", boolean_roles, ((True,),))}
    bad_filter = {"body": [_atom("switch", on="$flag")],
                  "where": [{"left": "$flag", "operator": "=", "right": 1}],
                  "head": {"on": "$flag"}}
    clause = Clause("flags", 0, ("positive", "filter"), bad_filter, bad_filter)
    session = DuckDBAdapter().prepare(boolean_base, {"flags"})
    try:
        with pytest.raises(BackendRefused) as error:
            session.run(Plan(("flags",), (_component("flags", clause),),
                             {"flags": boolean_roles}, boolean_base), 1000)
        assert error.value.reason == "unsupported-feature"
    finally:
        session.close()


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("operator,expected", [
    ("=", {("a", 3), ("b", 3)}),
    ("!=", {("a", 1)}),
    ("<", {("a", 1)}),
    ("<=", {("a", 1), ("a", 3), ("b", 3)}),
    (">", set()),
    (">=", {("a", 3), ("b", 3)}),
])
def test_integer_filter_operators(operator, expected):
    import duckdb  # noqa: F401 -- native lane

    roles = (("subject", "String"), ("score", "Integer"))
    base = {"measure": _TypedRelation("measure", roles,
                                      (("a", 1), ("a", 3), ("b", 3)))}
    rule = {"body": [_atom("measure", subject="$subject", score="$score")],
            "where": [{"left": "$score", "operator": operator, "right": 3}],
            "head": {"subject": "$subject", "score": "$score"}}
    clause = Clause("selected", 0, ("positive", "filter"), rule, rule)
    plan = Plan(("selected",), (_component("selected", clause),),
                {"selected": roles}, base)
    session = DuckDBAdapter().prepare(base, {"selected"})
    try:
        rows = session.run(plan, 1000)["relations"]["selected"]
        assert {tuple(row) for row in rows} == expected
        assert len(rows) == len(expected)
        session.reset()
        rule["where"] = [{"left": 3, "operator": operator, "right": "$score"}]
        reversed_rows = session.run(plan, 1000)["relations"]["selected"]
        reverse_expected = {
            "=": {("a", 3), ("b", 3)},
            "!=": {("a", 1)},
            "<": set(),
            "<=": {("a", 3), ("b", 3)},
            ">": {("a", 1)},
            ">=": {("a", 1), ("a", 3), ("b", 3)},
        }[operator]
        assert {tuple(row) for row in reversed_rows} == reverse_expected
        assert len(reversed_rows) == len(reverse_expected)
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_public_duckdb_refusal_and_default_reservation(tmp_path, monkeypatch):
    import duckdb  # noqa: F401 -- native lane

    from gnd.derivation_backends import resolve

    assert "duckdb" not in _REGISTERED
    with pytest.raises(BackendRefused) as error:
        resolve("duckdb")
    assert (error.value.backend, error.value.reason) == (
        "duckdb", "unqualified-backend"
    )
    monkeypatch.setitem(_REGISTERED, "duckdb", _RefusingAdapter())
    model, population = _pair(tmp_path)
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        assert snapshot.evaluate_result(fact_types=["active"]) == {
            "backend": "duckdb", "status": "refused",
            "reason": "unsupported-feature", "extensions": [],
        }
