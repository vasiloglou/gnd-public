from itertools import pairwise, permutations

import pytest

from gnd.graphs import GraphInputError, count_simple_paths

DIAMOND = [("a", 1, 2), ("b", 1, 3), ("c", 2, 4), ("d", 3, 4)]


def test_diamond_and_budget_boundary():
    for edges in (DIAMOND, reversed(DIAMOND)):
        exact = count_simple_paths(edges, 1, 4, max_hops=2, max_work=4)
        assert exact == {"status":"exact", "reason":None, "work_used":4, "count":2, "shortest_edge_ids":["a","c"]}
    missing = count_simple_paths(DIAMOND, 1, 4, max_hops=2, max_work=3)
    assert missing == {"status":"indeterminate", "reason":"work-limit", "work_used":3,
                       "count":None, "shortest_edge_ids":None}
    assert count_simple_paths(DIAMOND, 1, 4, max_hops=1)["count"] == 0
    assert count_simple_paths(DIAMOND, 1, 1, max_hops=0, max_work=0)["count"] == 0
    assert count_simple_paths(DIAMOND, "absent", 4, max_work=0)["status"] == "exact"


def test_cycles_parallel_and_last_edge():
    edges = [("a", 1, 2), ("b", 1, 2), ("c", 2, 1)]
    assert count_simple_paths(edges, 1, 2)["count"] == 2
    assert count_simple_paths(edges, 1, 1)["count"] == 0
    assert count_simple_paths(edges, 1, 1, terminal_edges=[("x", 2, 1)])["count"] == 2
    terminal = [("x", 1, 1)]
    assert count_simple_paths(edges, 1, 1, terminal_edges=terminal)["shortest_edge_ids"] == ["x"]
    assert count_simple_paths(edges, 1, 2, terminal_edges=[("z",2,2)])["count"] == 4


def test_mixed_identities_shortest_and_preflight():
    edges = [(True, 0, 1), (1, 0, 1), ("a", False, 1)]
    assert count_simple_paths(edges, 0.0, 1)["count"] == 2
    assert count_simple_paths(edges, 0, 1)["shortest_edge_ids"] == [True]
    assert count_simple_paths(edges, False, 1)["shortest_edge_ids"] == ["a"]
    assert count_simple_paths([*DIAMOND, ("z",1,4)], 1, 4)["shortest_edge_ids"] == ["z"]
    for more in ([(1.0, 3, 1)], [(1, 0, 1)]):
        with pytest.raises(GraphInputError, match="duplicate-edge-id"):
            count_simple_paths(edges, 0, 1, max_hops=0, terminal_edges=more)
    for invalid in (float("nan"), {}, 2**4096, "a" * 4097):
        with pytest.raises(GraphInputError, match="invalid-scalar"):
            count_simple_paths([], invalid, 1)
    for invalid in (-1, True, 65):
        with pytest.raises(GraphInputError, match="invalid-limit"):
            count_simple_paths([], {}, 1, max_hops=invalid)


def test_independent_edge_permutation_oracle():
    edges = [("c", 1, 2), ("a", 1, 2), ("b", 2, 3), ("d", 3, 1), ("e", 2, 1)]
    terminals = [("p", 3, 2), ("q", 1, 1)]
    for target in (1, 2, 3, 4):
        for hops in range(5):
            answers = []
            for length in range(1, hops + 1):
                for path in permutations(edges + terminals, length):
                    if path[0][1] != 1 or path[-1][2] != target:
                        continue
                    if any(a[2] != b[1] for a,b in pairwise(path)):
                        continue
                    if any(edge in terminals for edge in path[:-1]):
                        continue
                    prefix = path[:-1] if path[-1] in terminals else path
                    nodes = [1, *(edge[2] for edge in prefix)]
                    if len(nodes) == len(set(nodes)):
                        answers.append([edge[0] for edge in path])
            actual = count_simple_paths(edges, 1, target, max_hops=hops, terminal_edges=terminals)
            assert actual["count"] == len(answers)
            assert actual["shortest_edge_ids"] == min(answers, key=lambda ids:(len(ids),ids), default=None)


def test_normalization_limits_and_invalid_shapes():
    from gnd.graphs import MAX_GRAPH_EDGES

    def edges(n):
        return ((i, 0, 1) for i in range(n))

    assert count_simple_paths(edges(MAX_GRAPH_EDGES), 2, 3)["count"] == 0
    with pytest.raises(GraphInputError, match="edge-input-limit"):
        count_simple_paths(edges(MAX_GRAPH_EDGES + 1), 2, 3)
    long_node = "q" * 4096
    with pytest.raises(GraphInputError, match="edge-input-limit"):
        count_simple_paths(((i, long_node, long_node) for i in range(2500)), 1, 2)
    for invalid in ({}, "123", None):
        with pytest.raises(GraphInputError, match="invalid-edge-collection"):
            count_simple_paths(invalid, 0, 1)
    with pytest.raises(GraphInputError, match="invalid-edge"):
        count_simple_paths([(1, 2)], 0, 1)


def test_input_shape_precedes_duplicate_ids():
    repeated = [("edge", 1, 2)] * 2
    for extra, reason in ((("x", 1), "invalid-edge"), (("x", 1, None), "invalid-scalar")):
        with pytest.raises(GraphInputError, match=reason):
            count_simple_paths([*repeated, extra], 1, 2)
    with pytest.raises(GraphInputError, match="invalid-edge-collection"):
        count_simple_paths(repeated, 1, 2, terminal_edges="rows")


def test_longest_accepted_chain_and_scalar_width():
    edges = [(i, i, i + 1) for i in range(64)]
    result = count_simple_paths(edges, 0, 64, max_hops=64, max_work=64)
    assert result["shortest_edge_ids"] == list(range(64))
    assert result["count"] == 1 and result["work_used"] == 64
    assert count_simple_paths(edges, 0, 64, max_hops=63)["count"] == 0
    for identifier in ("é" * 2048, 1 << 4095):
        assert count_simple_paths([(identifier, 0, 1)], 0, 1)["shortest_edge_ids"] == [identifier]
    with pytest.raises(GraphInputError, match="invalid-scalar"):
        count_simple_paths([("é" * 2049, 0, 1)], 0, 1)


def test_work_ceiling_is_inclusive():
    assert count_simple_paths([], 0, 1, max_work=1_000_000)["status"] == "exact"
    with pytest.raises(GraphInputError, match="invalid-limit"):
        count_simple_paths([], 0, 1, max_work=1_000_001)
