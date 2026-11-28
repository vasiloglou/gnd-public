"""Graph algorithms shared across layers; imports nothing from gnd."""

from __future__ import annotations

from collections.abc import Hashable, Iterable, Mapping, Sequence
from typing import TypeVar

N = TypeVar("N", bound=Hashable)


def strongly_connected_components(
    nodes: Iterable[N], successors: Mapping[N, Sequence[N]]
) -> list[list[N]]:
    """Every strongly connected component, in Tarjan completion order.

    Iterative, so a long chain cannot exhaust the Python stack. Roots are
    tried in ``nodes`` order and each node's successors in the order given, so
    the result is deterministic for deterministic inputs. A component is
    emitted before any component that reaches it (dependencies first), and its
    members are in stack-pop order. Singletons are included; callers filter.
    A successor missing from ``successors`` is treated as having none.
    """
    index: dict[N, int] = {}
    low: dict[N, int] = {}
    on_stack: set[N] = set()
    stack: list[N] = []
    components: list[list[N]] = []
    for root in nodes:
        if root in index:
            continue
        work: list[tuple[N, int]] = [(root, 0)]
        while work:
            node, position = work[-1]
            if position == 0:
                index[node] = low[node] = len(index)
                stack.append(node)
                on_stack.add(node)
            children = successors.get(node, ())
            descended = False
            while position < len(children):
                child = children[position]
                position += 1
                if child not in index:
                    work[-1] = (node, position)
                    work.append((child, 0))
                    descended = True
                    break
                if child in on_stack:
                    low[node] = min(low[node], index[child])
            if descended:
                continue
            if low[node] == index[node]:
                component: list[N] = []
                while True:
                    member = stack.pop()
                    on_stack.discard(member)
                    component.append(member)
                    if member == node:
                        break
                components.append(component)
            work.pop()
            if work:
                parent = work[-1][0]
                low[parent] = min(low[parent], low[node])
    return components


MAX_GRAPH_EDGES = 16_384
MAX_GRAPH_BYTES = 16 * 1024 * 1024
MAX_GRAPH_HOPS = 64
MAX_GRAPH_WORK = 1_000_000


class GraphInputError(ValueError):
    """Fixed reason; it never contains a supplied node or edge identifier."""


def path_limits(max_hops, max_work):
    for value, ceiling in ((max_hops, MAX_GRAPH_HOPS), (max_work, MAX_GRAPH_WORK)):
        if type(value) is not int or not 0 <= value <= ceiling:
            raise GraphInputError("invalid-limit")


def graph_scalar(value):
    """Stable sorting key and normalized-input byte charge for a native scalar."""
    import math

    if type(value) is bool:
        return (0, value), 1
    if type(value) is int and value.bit_length() <= 4096:
        return (1, value), max(1, (value.bit_length() + 7) // 8)
    if type(value) is float and math.isfinite(value):
        return (1, value), 8
    if type(value) is str and len(value) <= 4096:
        try:
            size = len(value.encode("utf-8"))
        except UnicodeEncodeError:
            raise GraphInputError("invalid-scalar") from None
        if size <= 4096:
            return (2, value), size
    raise GraphInputError("invalid-scalar")


def count_simple_paths(edges, source, target, *, max_hops=16, max_work=100_000, terminal_edges=()):
    """Count bounded edge sequences and return the first shortest witness under typed ID order."""
    path_limits(max_hops, max_work)
    start, start_size = graph_scalar(source)
    stop, stop_size = graph_scalar(target)
    input_size = start_size + stop_size
    adjacency = {}
    ids = {}
    rows_seen = 0
    duplicate = False
    collections = ((edges, False), (terminal_edges, True))
    for collection, _ in collections:
        if isinstance(collection, (str, bytes, Mapping)) or not isinstance(collection, Iterable):
            raise GraphInputError("invalid-edge-collection")
    for collection, terminal in collections:
        for row in collection:
            rows_seen += 1
            if rows_seen > MAX_GRAPH_EDGES:
                raise GraphInputError("edge-input-limit")
            if not isinstance(row, (list, tuple)) or len(row) != 3:
                raise GraphInputError("invalid-edge")
            edge_id, origin, destination = row
            key, id_size = graph_scalar(edge_id)
            left, left_size = graph_scalar(origin)
            right, right_size = graph_scalar(destination)
            input_size += id_size + left_size + right_size
            if input_size > MAX_GRAPH_BYTES:
                raise GraphInputError("edge-input-limit")
            if key in ids:
                duplicate = True
                continue
            ids[key] = edge_id
            adjacency.setdefault(left, []).append((key, right, terminal))
    if duplicate:
        raise GraphInputError("duplicate-edge-id")
    for outgoing in adjacency.values():
        outgoing.sort(key=lambda item: item[0])

    count = work = 0
    best = None
    path = []
    visited = {start}
    stack = [(start, iter(adjacency.get(start, ())))] if max_hops else []
    while stack:
        node, outgoing = stack[-1]
        candidate = next(outgoing, None)
        if candidate is None:
            stack.pop()
            if path:
                path.pop()
                visited.remove(node)
            continue
        if work == max_work:
            return {"status": "indeterminate", "reason": "work-limit", "work_used": work,
                    "count": None, "shortest_edge_ids": None}
        work += 1
        key, destination, terminal = candidate
        if not terminal and destination in visited:
            continue
        if destination == stop:
            count += 1
            # Sorted depth-first order visits paths of a given length in lexicographic order.
            if best is None or len(path) + 1 < len(best):
                best = [*path, key]
        if not terminal and len(path) + 1 < max_hops:
            visited.add(destination)
            path.append(key)
            stack.append((destination, iter(adjacency.get(destination, ()))))
    return {"status": "exact", "reason": None, "work_used": work, "count": count,
            "shortest_edge_ids": None if best is None else [ids[key] for key in best]}
