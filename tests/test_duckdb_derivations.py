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
    check_support,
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
    for invalid in ((None, "x"), ("only-one-column",), None, ("a", "b", "c")):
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
        malformed_aggregate = replace(
            _eligible(), kinds=("positive", "aggregate"),
            rule={**_eligible().rule, "aggregate": "count"},
        )
        with pytest.raises(BackendRefused) as error:
            session.run(_plan(_component("eligible", malformed_aggregate), base=base), 1000)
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



def _numeric_case(base, head, roles, rule, *, kind=("positive", "aggregate")):
    clause = Clause(head, 0, kind, rule, rule)
    return Plan((head,), (Component((head,), (clause,)),), {head: roles}, base)


@pytest.mark.derivation_oracle
def test_c2_native_distinct_aggregates_and_domain_count():
    import duckdb

    assert duckdb.__version__ == "1.5.5"
    source_roles = (("subject", "String"), ("sample", "String"), ("value", "Integer"))
    base = {
        "observation": _TypedRelation("observation", source_roles, (
            ("a", "one", 7), ("a", "two", 7),
        )),
        "proof": _TypedRelation(
            "proof", (("sample", "String"), ("path", "String")),
            (("one", "p1"), ("one", "p2"), ("two", "p3")),
        ),
        "catalogue": _TypedRelation(
            "catalogue", (("subject", "String"),), (("a",), ("b",))
        ),
    }
    session = DuckDBAdapter().prepare(base, {"result"})
    try:
        for function, answer in (
            ("count", 2), ("sum", 14), ("min", 7), ("max", 7),
        ):
            aggregate = {"fn": function, "of": "$v", "over": ["$sample"], "as": "$n"}
            if function == "count":
                aggregate["domain"] = _atom("catalogue", subject="$subject")
            rule = {
                "body": [
                    _atom("observation", subject="$subject",
                          sample="$sample", value="$v"),
                    _atom("proof", sample="$sample", path="$proof"),
                ],
                "aggregate": aggregate,
                "head": {"subject": "$subject", "n": "$n"},
            }
            if function == "count":
                rule["where"] = [{"left": "$n", "operator": "<=", "right": 2}]
            plan = _numeric_case(base, "result",
                                 (("subject", "String"), ("n", "Integer")), rule)
            actual = session.run(plan, 1000)
            expected = {("a", answer)}
            if function == "count":
                expected.add(("b", 0))
            assert {tuple(row) for row in actual["relations"]["result"]} == expected
            assert actual["intermediate_rows"] == 3
            session.reset()
            if function == "count":
                rule["where"][0]["right"] = 1
                assert session.run(plan, 1000)["relations"]["result"] == [["b", 0]]
                session.reset()
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_c2_candidate_budget_precedes_distinct():
    import duckdb

    assert duckdb.__version__ == "1.5.5"
    crowded = {
        "sample": _TypedRelation(
            "sample", (("sample", "String"),), (("same",),) * 318
        ),
        "value": _TypedRelation(
            "value", (("value", "Integer"),), ((7,),) * 318
        ),
    }
    rule = {
        "body": [_atom("sample", sample="$p"), _atom("value", value="$v")],
        "aggregate": {"fn": "count", "of": "$v", "over": ["$p"], "as": "$n"},
        "head": {"n": "$n"},
    }
    session = DuckDBAdapter().prepare(crowded, {"result"})
    try:
        with pytest.raises(BackendRefused) as error:
            session.run(
                _numeric_case(crowded, "result", (("n", "Integer"),), rule), 1000
            )
        assert error.value.reason == "resource-limit"
    finally:
        session.close()

    sparse_roles = (("subject", "String"), ("sample", "String"), ("value", "Integer"))
    sparse = {"observation": _TypedRelation(
        "observation", sparse_roles,
        tuple(("other", str(i), 7) for i in range(999))
        + (("chosen", "last", 7),),
    )}
    filtered = {
        "body": [_atom("observation", subject="chosen", sample="$p", value="$v")],
        "aggregate": {"fn": "count", "of": "$v", "over": ["$p"], "as": "$n"},
        "head": {"n": "$n"},
    }
    session = DuckDBAdapter().prepare(sparse, {"result"})
    try:
        actual = session.run(
            _numeric_case(sparse, "result", (("n", "Integer"),), filtered), 1000
        )
        assert actual["intermediate_rows"] == 1
        assert actual["relations"]["result"] == [[1]]
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_c2_reference_aggregate_limits_are_unavailable():
    import duckdb

    assert duckdb.__version__ == "1.5.5"
    decimal_roles = (("sample", "String"), ("value", "Decimal"))
    many = {"observation": _TypedRelation(
        "observation", decimal_roles, (("one", "0.1"),) * 10_001
    )}
    rule = {
        "body": [_atom("observation", sample="$p", value="$v")],
        "aggregate": {"fn": "sum", "of": "$v", "over": ["$p"], "as": "$n"},
        "head": {"n": "$n"},
    }
    plan = _numeric_case(many, "result", (("n", "Decimal"),), rule)
    session = DuckDBAdapter().prepare(many, {"result"})
    try:
        payload = session.run(plan, 1000)
        assert payload["relations"]["result"] == []
        assert payload["unavailable"] == {"result": "aggregate:contribution-limit"}
        assert validate_output(payload, plan, "duckdb").unavailable[
            "result"
        ].reason == "aggregate:contribution-limit"
    finally:
        session.close()

    domain = {
        "observation": _TypedRelation(
            "observation", (("sample", "String"), ("value", "Integer")),
            (("a", 7),),
        ),
        "catalogue": _TypedRelation(
            "catalogue", (("sample", "String"),), (("a",),) * 10_001
        ),
    }
    count = {
        "body": [_atom("observation", sample="$p", value="$v")],
        "aggregate": {"fn": "count", "of": "$v", "over": ["$p"], "as": "$n",
                      "domain": _atom("catalogue", sample="$p")},
        "head": {"sample": "$p", "n": "$n"},
    }
    plan = _numeric_case(
        domain, "result", (("sample", "String"), ("n", "Integer")), count
    )
    session = DuckDBAdapter().prepare(domain, {"result"})
    try:
        payload = session.run(plan, 1000)
        assert payload["relations"]["result"] == []
        assert payload["unavailable"] == {"result": "aggregate:domain-row-limit"}
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_c2_distinct_proof_fanout_matches_reference_limits():
    from gnd.extensions import _aggregate_bindings, _clause_bindings, _ExactJoinWork
    from gnd.model import analyze_aggregate

    paths = tuple(("one", f"path-{index}") for index in range(10_001))
    proof = _TypedRelation("proof", (("sample", "String"), ("path", "String")), paths)
    body = [
        _atom("observation", sample="$p", value="$v"),
        _atom("proof", sample="$p", path="$proof"),
    ]
    count_rule = {
        "body": body,
        "aggregate": {"fn": "count", "of": "$v", "over": ["$p"], "as": "$n",
                      "domain": _atom("catalogue", sample="$p")},
        "head": {"sample": "$p", "n": "$n"},
    }
    decimal_rule = {
        "body": body,
        "aggregate": {"fn": "sum", "of": "$v", "over": ["$p"], "as": "$n"},
        "head": {"n": "$n"},
    }
    for primitive, value, rule, expected in (
        ("Integer", 7, count_rule, "aggregate:domain-row-limit"),
        ("Decimal", "0.1", decimal_rule, "aggregate:contribution-limit"),
    ):
        base = {
            "observation": _TypedRelation(
                "observation", (("sample", "String"), ("value", primitive)),
                (("one", value),),
            ),
            "proof": proof,
            "catalogue": _TypedRelation(
                "catalogue", (("sample", "String"),), (("one",),)
            ),
        }
        roles = (("sample", "String"), ("n", "Integer")) if primitive == "Integer" else (
            ("n", "Decimal"),
        )
        plan = _numeric_case(base, "result", roles, rule)
        session = DuckDBAdapter().prepare(base, {"result"})
        try:
            payload = session.run(plan, 1000)
            assert payload["relations"]["result"] == []
            assert payload["unavailable"] == {"result": expected}
            if primitive == "Integer":
                session.reset()
                without_domain = {
                    **rule,
                    "aggregate": {key: item for key, item in rule["aggregate"].items()
                                  if key != "domain"},
                }
                complete = session.run(
                    _numeric_case(base, "result", roles, without_domain), 1000
                )
                assert complete["relations"]["result"] == [["one", 1]]
                assert complete["unavailable"] == {}
        finally:
            session.close()
        analysis = analyze_aggregate(
            rule, {"p": "String", "v": primitive, "proof": "String"}
        )
        assert analysis is not None and analysis.issue is None
        facts = {
            "observation": [{"sample": "one", "value": value}],
            "proof": [{"sample": sample, "path": path} for sample, path in paths],
            "catalogue": [{"sample": "one"}],
        }
        bindings = _clause_bindings(rule, facts, _ExactJoinWork(), analysis)
        assert bindings is None
        _, unavailable = _aggregate_bindings(
            rule, bindings, _ExactJoinWork(), analysis, facts
        )
        assert unavailable is not None and unavailable.reason == expected
        if primitive == "Integer":
            without_domain = {
                **rule,
                "aggregate": {key: item for key, item in rule["aggregate"].items()
                              if key != "domain"},
            }
            count_bindings = _clause_bindings(
                without_domain, facts, _ExactJoinWork(), analysis
            )
            assert count_bindings is not None and len(count_bindings) == 10_001
            collapsed, failure = _aggregate_bindings(
                without_domain, count_bindings, _ExactJoinWork(), analysis, facts
            )
            assert failure is None and collapsed == [{"p": "one", "n": 1}]


@pytest.mark.derivation_oracle
def test_c2_postfilter_scope_and_average_targets():
    from gnd.derivation_backend_duckdb_numeric import fold, project
    from gnd.exact_numbers import parse
    from gnd.model import analyze_aggregate

    integer = {"observation": _TypedRelation(
        "observation", (("sample", "String"), ("value", "Integer")),
        (("a", 0), ("b", 0), ("c", 1)),
    )}
    rule = {
        "body": [_atom("observation", sample="$p", value="$v")],
        "aggregate": {"fn": "avg", "of": "$v", "over": ["$p"], "as": "$n"},
        "head": {"n": "$n"},
    }
    analysis = analyze_aggregate(rule, {"p": "String", "v": "Integer"})
    assert analysis is not None
    assert analysis.issue == "semantic:aggregate-head-needs-round"
    plan = _numeric_case(integer, "result", (("n", "Rational"),), rule)
    session = DuckDBAdapter().prepare(integer, {"result"})
    try:
        payload = session.run(plan, 1000)
        assert payload["relations"]["result"] == []
        assert payload["unavailable"] == {"result": "term:head-non-integral"}
        mean, failure = fold("avg", "Integer", [0, 0, 1])
        assert failure is None
        assert project(rule, (("n", "Rational"),), {"n": mean})[1] == (
            "term:head-non-integral"
        )
        postfilter = {
            **rule,
            "where": [{"left": "$p", "operator": "=", "right": "a"}],
        }
        with pytest.raises(BackendRefused) as error:
            session.run(_numeric_case(
                integer, "result", (("n", "Rational"),), postfilter
            ), 1000)
        assert error.value.reason == "unsupported-feature"
    finally:
        session.close()

    decimal_analysis = analyze_aggregate(rule, {"p": "String", "v": "Decimal"})
    assert decimal_analysis is not None and decimal_analysis.issue is None
    assert decimal_analysis.result_primitive == "Rational"
    decimal = parse("Decimal", "0.15")
    assert str(decimal) == "0.15"
    value, failure = fold("avg", "Decimal", [
        parse("Decimal", "0.1"), parse("Decimal", "0.2")
    ])
    assert failure is None and str(value) == "3/20"
    assert project(rule, (("n", "Decimal"),), {"n": value})[1] == (
        "unsupported-feature"
    )


@pytest.mark.derivation_oracle
def test_c2_native_exact_values_widths_and_cancellation():
    import duckdb

    assert duckdb.__version__ == "1.5.5"
    roles = (("subject", "String"), ("sample", "String"), ("value", "Decimal"))
    base = {"observation": _TypedRelation("observation", roles, (
        ("a", "one", "0.1"), ("a", "two", "0.2"),
    ))}
    rule = {
        "body": [_atom("observation", subject="$s", sample="$p", value="$v")],
        "aggregate": {"fn": "sum", "of": "$v", "over": ["$p"], "as": "$n"},
        "head": {"subject": "$s", "n": "$n"},
    }
    plan = _numeric_case(base, "result", (("subject", "String"), ("n", "Decimal")), rule)
    session = DuckDBAdapter().prepare(base, {"result"})
    try:
        payload = session.run(plan, 1000)
        assert payload["relations"]["result"] == [["a", "0.3"]]
        decoded = validate_output(payload, plan, "duckdb")["result"].rows
        assert str(decoded[0][1]) == "0.3"
        assert type(decoded[0][1]).__name__ == "DecimalScalar"
    finally:
        session.close()

    pair_roles = (("left", "Decimal"), ("right", "Decimal"))
    pair = {"terms": _TypedRelation("terms", pair_roles, (("0.1", "0.2"),))}
    addition = {
        "body": [_atom("terms", left="$a", right="$b")],
        "head": {"total": {"fn": "add", "args": ["$a", "$b"]}},
    }
    session = DuckDBAdapter().prepare(pair, {"result"})
    try:
        assert session.run(
            _numeric_case(pair, "result", (("total", "Decimal"),),
                          addition, kind=("positive",)), 1000
        )["relations"]["result"] == [["0.3"]]
    finally:
        session.close()

    rational_roles = (("sample", "String"), ("value", "Rational"))
    rational = {"observation": _TypedRelation("observation", rational_roles, (
        ("one", "0/1"), ("two", "0/1"), ("three", "1/1"),
    ))}
    mean_rule = {
        "body": [_atom("observation", sample="$p", value="$v")],
        "aggregate": {"fn": "avg", "of": "$v", "over": ["$p"], "as": "$n"},
        "head": {"n": "$n"},
    }
    mean = _numeric_case(rational, "result", (("n", "Rational"),), mean_rule)
    session = DuckDBAdapter().prepare(rational, {"result"})
    try:
        assert session.run(mean, 1000)["relations"]["result"] == [["1/3"]]
    finally:
        session.close()

    integer_roles = (("sample", "String"), ("value", "Integer"))
    rule["body"] = [_atom("observation", sample="$p", value="$v")]
    rule["head"] = {"n": "$n"}
    for values, expected in (
        (((1 << 53) + 1,), (1 << 53) + 1),
        (((1 << 63) - 1,), (1 << 63) - 1),
        ((-((1 << 63) - 1), (1 << 63) - 1), 0),
    ):
        source = {"observation": _TypedRelation(
            "observation", integer_roles,
            tuple((str(index), value) for index, value in enumerate(values))
        )}
        numeric = _numeric_case(source, "result", (("n", "Integer"),), rule)
        session = DuckDBAdapter().prepare(source, {"result"})
        try:
            assert session.run(numeric, 1000)["relations"]["result"] == [[expected]]
        finally:
            session.close()
    minimum = {"observation": _TypedRelation(
        "observation", integer_roles, (("one", -(1 << 63)),)
    )}
    session = DuckDBAdapter().prepare(minimum, {"result"})
    try:
        assert session.run(
            _numeric_case(minimum, "result", (("n", "Integer"),), rule), 1000
        )["relations"]["result"] == [[-(1 << 63)]]
    finally:
        session.close()
    below_minimum = {"observation": _TypedRelation(
        "observation", integer_roles, (("one", -(1 << 63) - 1),)
    )}
    with pytest.raises(BackendRefused) as error:
        DuckDBAdapter().prepare(below_minimum, {"result"})
    assert error.value.reason == "unsupported-feature"
    over = {"observation": _TypedRelation("observation", integer_roles, (
        ("one", (1 << 63) - 1), ("two", 1),
    ))}
    session = DuckDBAdapter().prepare(over, {"result"})
    try:
        with pytest.raises(BackendRefused) as error:
            session.run(_numeric_case(over, "result", (("n", "Integer"),), rule), 1000)
        assert error.value.reason == "unsupported-precision"
    finally:
        session.close()
    exact_limit = {"observation": _TypedRelation("observation", roles, (
        ("a", "one", "9" * 38),
    ))}
    decimal_plan = _numeric_case(
        exact_limit, "result", (("subject", "String"), ("n", "Decimal")),
        {"body": [_atom("observation", subject="$s", sample="$p", value="$v")],
         "aggregate": {"fn": "sum", "of": "$v", "over": ["$p"], "as": "$n"},
         "head": {"subject": "$s", "n": "$n"}},
    )
    session = DuckDBAdapter().prepare(exact_limit, {"result"})
    try:
        assert session.run(decimal_plan, 1000)["relations"]["result"] == [
            ["a", "9" * 38]
        ]
    finally:
        session.close()
    too_precise = {"observation": _TypedRelation("observation", roles, (
        ("a", "one", "1" * 39),
    ))}
    with pytest.raises(BackendRefused) as error:
        DuckDBAdapter().prepare(too_precise, {"result"})
    assert error.value.reason == "unsupported-precision"
    rational_limit = {"observation": _TypedRelation(
        "observation", rational_roles, (("one", "9" * 38 + "/1"),)
    )}
    session = DuckDBAdapter().prepare(rational_limit, {"result"})
    try:
        assert session.run(
            _numeric_case(rational_limit, "result", (("n", "Rational"),),
                          mean_rule), 1000
        )["relations"]["result"] == [["9" * 38 + "/1"]]
    finally:
        session.close()
    over_rational = {"observation": _TypedRelation(
        "observation", rational_roles, (("one", "1" * 39 + "/1"),)
    )}
    with pytest.raises(BackendRefused) as error:
        DuckDBAdapter().prepare(over_rational, {"result"})
    assert error.value.reason == "unsupported-precision"


@pytest.mark.derivation_oracle
def test_c2_native_terms_unavailability_and_wire():
    import duckdb

    assert duckdb.__version__ == "1.5.5"
    source_roles = (("n", "Integer"),)
    base = {"number": _TypedRelation("number", source_roles, ((-5,),))}
    mod_rule = {
        "body": [_atom("number", n="$n")],
        "head": {"n": {"fn": "mod", "args": ["$n", 3]}},
    }
    good = _numeric_case(base, "good", source_roles, mod_rule, kind=("positive",))
    session = DuckDBAdapter().prepare(base, {"good", "bad", "dependent"})
    try:
        assert session.run(good, 1000)["relations"]["good"] == [[1]]
        session.reset()
        mod_rule["head"]["n"]["args"][1] = -3
        assert session.run(good, 1000)["relations"]["good"] == [[-2]]
        session.reset()
        mod_rule["head"]["n"]["args"][1] = 3
        bad_rule = {
            "body": [_atom("number", n="$n")],
            "head": {"n": {"fn": "mod", "args": ["$n", 0]}},
        }
        dependent_rule = {
            "body": [_atom("bad", n="$n")], "head": {"n": "$n"},
        }
        clauses = tuple(
            Component((head,), (Clause(head, 0, kinds, rule, rule),))
            for head, kinds, rule in (
                ("bad", ("positive",), bad_rule),
                ("dependent", ("positive",), dependent_rule),
                ("good", ("positive",), mod_rule),
            )
        )
        plan = Plan(("bad", "dependent", "good"), clauses,
                    {head: source_roles for head in ("bad", "dependent", "good")}, base)
        payload = session.run(plan, 1000)
        assert payload["unavailable"] == {
            "bad": "term:mod-zero", "dependent": "term:mod-zero",
        }
        assert payload["relations"] == {
            "bad": [], "dependent": [], "good": [[1]],
        }
        decoded = validate_output(payload, plan, "duckdb")
        assert decoded.unavailable["dependent"].reason == "term:mod-zero"
        session.reset()
        division = {
            "body": [_atom("number", n="$n")],
            "head": {"n": {"fn": "div", "args": ["$n", 2]}},
        }
        with pytest.raises(BackendRefused) as error:
            session.run(_numeric_case(base, "good", source_roles, division,
                                      kind=("positive",)), 1000)
        assert error.value.reason == "unsupported-feature"
    finally:
        session.close()

    mean_roles = (("sample", "String"), ("value", "Integer"))
    for values, expected in (((0, 1), 0.0), ((1, 2), 2.0)):
        source = {"observation": _TypedRelation(
            "observation", mean_roles,
            tuple((str(index), value) for index, value in enumerate(values))
        )}
        rule = {
            "body": [_atom("observation", sample="$p", value="$v")],
            "aggregate": {"fn": "avg", "of": "$v", "over": ["$p"], "as": "$mean"},
            "head": {"rounded": {"fn": "round", "args": ["$mean", 0]}},
        }
        plan = _numeric_case(source, "result", (("rounded", "Float"),), rule)
        session = DuckDBAdapter().prepare(source, {"result"})
        try:
            assert session.run(plan, 1000)["relations"]["result"] == [[expected]]
        finally:
            session.close()

    exact_roles = (("value", "Decimal"),)
    empty = Plan(("exact",), (), {"exact": exact_roles}, {})
    for invalid in ("+0.3", "1e-1", "0.300"):
        with pytest.raises(BackendRefused) as error:
            validate_output({
                "relations": {"exact": [[invalid]]},
                "intermediate_rows": 1, "unavailable": {},
            }, empty, "duckdb")
        assert error.value.reason == "malformed-result"
    rational = Plan(("exact",), (), {"exact": (("value", "Rational"),)}, {})
    accepted = validate_output({
        "relations": {"exact": [["1/3"]]},
        "intermediate_rows": 1, "unavailable": {},
    }, rational, "duckdb")
    assert type(accepted["exact"].rows[0][0]).__name__ == "RationalScalar"
    for invalid in ("2/0", "2/4"):
        with pytest.raises(BackendRefused) as error:
            validate_output({
                "relations": {"exact": [[invalid]]},
                "intermediate_rows": 1, "unavailable": {},
            }, rational, "duckdb")
        assert error.value.reason == "malformed-result"
    from gnd.derivation_backend_process import _accepted_error, _worker_reason

    for reason in ([], {}, 1):
        with pytest.raises(BackendRefused) as error:
            validate_output({
                "relations": {"exact": []},
                "intermediate_rows": 0,
                "unavailable": {"exact": reason},
            }, rational, "duckdb")
        assert error.value.reason == "malformed-result"
        assert not _accepted_error({"error": reason}, "duckdb")
        assert _worker_reason(BackendRefused("duckdb", reason)) == "execution-failure"
    assert _worker_reason(BackendRefused("pyrel", "unsupported-precision")) == (
        "execution-failure"
    )
    assert _worker_reason(BackendRefused("duckdb", "unsupported-precision")) == (
        "unsupported-precision"
    )


def test_exact_primitive_preflight_requires_adapter_opt_in():
    from tests.support.derivation_backend_spy import SpyAdapter

    for primitive in ("Decimal", "Rational"):
        roles = (("value", primitive),)
        plan = Plan(
            ("exact",), (), {"exact": roles},
            {"source": _TypedRelation("source", roles, ())},
        )
        check_support(DuckDBAdapter(), plan, "duckdb")
        with pytest.raises(BackendRefused) as error:
            check_support(SpyAdapter(), plan, "duckdb")
        assert error.value.reason == "unsupported-feature"
        with pytest.raises(BackendRefused) as error:
            check_support(DuckDBAdapter(), plan, "pyrel")
        assert error.value.reason == "unsupported-feature"

    for primitive in ("Number", "Binary", "Date", "DateTime"):
        roles = (("value", primitive),)
        plan = Plan(("existing",), (), {"existing": roles}, {})
        check_support(SpyAdapter(), plan, "duckdb")


@pytest.mark.derivation_oracle
def test_c2_private_prepared_matches_independent_answers(tmp_path, monkeypatch):
    from pathlib import Path

    from ruamel.yaml import YAML

    document = YAML(typ="safe").load(
        (Path(__file__).parent / "fixtures/v62-phase4/models/aggregates.orm.yaml").read_text()
    )
    document["fact_types"] = [
        fact for fact in document["fact_types"]
        if fact["id"] in {
            "observation", "scenario_catalog", "scenario_count",
            "scenario_sum", "scenario_min", "scenario_max",
        }
    ]
    document["object_types"] = [
        item for item in document["object_types"]
        if item["primitive"] in {"String", "Integer"}
    ]
    document["operations"] = []
    document["constraints"] = []
    observation = next(
        fact for fact in document["fact_types"] if fact["id"] == "observation"
    )
    value_role = next(role for role in observation["roles"] if role["role_name"] == "rb")
    assert value_role.pop("redact") is True
    domain = json.loads(json.dumps(next(
        fact for fact in document["fact_types"] if fact["id"] == "scenario_count"
    )))
    domain["id"] = "scenario_domain_count"
    domain["derivation_rule"]["aggregate"]["domain"] = _atom(
        "scenario_catalog", scenario="$scenario"
    )
    document["fact_types"].append(domain)
    model = tmp_path / "model.orm.json"
    population = tmp_path / "population.json"
    model.write_text(json.dumps(document))
    population.write_text(json.dumps({
        "population": {"model": model.name, "source": "fixture",
                       "covers": ["observation", "scenario_catalog"]},
        "facts": {
            "observation": [
                {"scenario": "a", "sample": "one", "rb": 7},
                {"scenario": "a", "sample": "one", "rb": 7},
                {"scenario": "a", "sample": "two", "rb": 7},
            ],
            "scenario_catalog": [{"scenario": "a"}, {"scenario": "b"}],
        },
    }))
    requested = [
        "scenario_count", "scenario_sum", "scenario_min",
        "scenario_max", "scenario_domain_count",
    ]
    hand = {
        "scenario_count": {("a", 2)},
        "scenario_sum": {("a", 14)},
        "scenario_min": {("a", 7)},
        "scenario_max": {("a", 7)},
        "scenario_domain_count": {("a", 2), ("b", 0)},
    }
    with api.prepare_derivations(model, population) as snapshot:
        reference = snapshot.evaluate(fact_types=requested)
    monkeypatch.setitem(_REGISTERED, "duckdb", DuckDBAdapter())
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        native = snapshot.evaluate(fact_types=requested)
    for expected, actual in zip(reference, native, strict=True):
        head = actual["fact_type"]
        assert actual["status"] == expected["status"] == "complete"
        roles = tuple(actual["rows"][0])
        native_rows = {tuple(row[role] for role in roles) for row in actual["rows"]}
        python_rows = {tuple(row[role] for role in roles) for row in expected["rows"]}
        assert native_rows == python_rows == hand[head]
