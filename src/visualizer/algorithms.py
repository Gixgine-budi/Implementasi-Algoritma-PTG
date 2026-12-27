"""Trace helpers for the visualizer.

B1 DSATUR functions return only the final coloring. The coloring order cannot
be recovered uniquely from those colors, so this module re-runs the same
decision process and records the order. A/B1 sources are left unchanged.
"""

from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np

SRC_DIR = Path(__file__).resolve().parents[1]
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import A  # noqa: E402
import B  # noqa: E402
from faces import trace_planar_faces  # noqa: E402


def _as_matrix(matrix) -> np.ndarray:
    graph = np.array(matrix, dtype=int)
    if graph.ndim != 2 or graph.shape[0] != graph.shape[1]:
        raise ValueError("Adjacency matrix must be square.")
    if graph.shape[0] == 0:
        raise ValueError("Graph must contain at least one vertex.")
    if np.any(graph < 0):
        raise ValueError("Adjacency matrix entries must be nonnegative.")
    return graph


def _silence_stdout():
    return contextlib.redirect_stdout(io.StringIO())


def _to_int_list(values) -> list[int]:
    if values is None:
        return []
    return [int(v) for v in list(values)]


def graph_facts(matrix, directed: bool) -> dict:
    graph = _as_matrix(matrix)
    if directed:
        return {
            "kind": "facts",
            "directed": True,
            "weakly_connected": bool(A.check_weakly_connected(graph, False)),
            "strongly_connected": bool(A.check_strongly_connected(graph, False)),
        }
    if not A.check_symmetric(graph):
        raise ValueError("Undirected graphs need a symmetric adjacency matrix.")
    matrix_list = graph.astype(int).tolist()
    drawing = trace_planar_faces(graph)
    return {
        "kind": "facts",
        "directed": False,
        "connected": bool(A.graf_terhubung(matrix_list)),
        "tree": bool(A.graf_pohon(matrix_list)),
        "planar": bool(drawing["planar"]),
        "faces": int(B.count_faces(graph)),
    }


def run_euler(matrix, directed: bool) -> dict:
    graph = _as_matrix(matrix)
    if not directed and not A.check_symmetric(graph):
        raise ValueError("Undirected graphs need a symmetric adjacency matrix.")

    with _silence_stdout():
        if directed:
            eulerian = bool(A.check_eulerian_directed(graph, True))
            circuit = A.heirholzer_directed(graph, True) if eulerian else None
        else:
            eulerian = bool(A.check_eulerian_undirected(graph, True))
            circuit = A.heirholzer_undirected(graph, True) if eulerian else None

    circuit_list = _to_int_list(circuit) if circuit is not None else []
    return {
        "kind": "euler",
        "directed": directed,
        "eulerian": eulerian and len(circuit_list) >= 2,
        "circuit": circuit_list,
        "message": (
            "Eulerian circuit found."
            if eulerian and len(circuit_list) >= 2
            else "This graph has no Eulerian circuit."
        ),
    }


def _greedy_steps(graph: np.ndarray, ordering: np.ndarray) -> tuple[list[int], list[dict]]:
    colors = B.greedy_coloring(graph, ordering)
    steps = []
    partial = np.full(graph.shape[0], -1, dtype=int)
    for vertex in _to_int_list(ordering):
        partial[vertex] = int(colors[vertex])
        steps.append({
            "vertex": vertex,
            "color": int(colors[vertex]),
            "colors": _to_int_list(partial),
        })
    return _to_int_list(colors), steps


def _dsatur_trace(graph: np.ndarray) -> tuple[list[int], list[int], list[dict]]:
    n = graph.shape[0]
    colors = np.full(n, -1, dtype=int)
    saturation = np.zeros(n, dtype=int)
    degree = np.array([int(np.sum(graph[i])) for i in range(n)], dtype=int)
    ordering = []
    steps = []

    for _ in range(n):
        best_vertex = None
        for i in range(n):
            if colors[i] != -1:
                continue
            if best_vertex is None or (
                saturation[i] > saturation[best_vertex]
                or (
                    saturation[i] == saturation[best_vertex]
                    and degree[i] > degree[best_vertex]
                )
            ):
                best_vertex = i

        used = set()
        for neighbor in B.get_neighbors(graph, best_vertex):
            if colors[neighbor] != -1:
                used.add(int(colors[neighbor]))
        color = 0
        while color in used:
            color += 1
        colors[best_vertex] = color
        ordering.append(int(best_vertex))

        neighbors = B.get_neighbors(graph, best_vertex)
        for neighbor in neighbors:
            used_colors = set()
            for other in B.get_neighbors(graph, neighbor):
                if colors[other] != -1:
                    used_colors.add(int(colors[other]))
            saturation[neighbor] = len(used_colors)

        steps.append({
            "vertex": int(best_vertex),
            "color": int(color),
            "colors": _to_int_list(colors),
        })

    official = _to_int_list(B.dsatur_coloring(graph))
    if official != _to_int_list(colors):
        colors = np.array(official, dtype=int)
    return _to_int_list(colors), ordering, steps


def _dsatur_fast_trace(graph: np.ndarray) -> tuple[list[int], list[int], list[dict]]:
    import heapq

    n = graph.shape[0]
    adj = B.to_adjacency_list(graph)
    degree = np.array([len(adj[v]) for v in range(n)], dtype=int)
    saturation = np.zeros(n, dtype=int)
    colors = np.full(n, -1, dtype=int)
    seen_colors = [set() for _ in range(n)]
    heap = []
    for v in range(n):
        heapq.heappush(heap, (0, -int(degree[v]), v))

    ordering = []
    steps = []
    for _ in range(n):
        best_vertex = None
        while heap:
            neg_sat, neg_deg, candidate = heapq.heappop(heap)
            if colors[candidate] != -1:
                continue
            if -neg_sat != saturation[candidate] or -neg_deg != degree[candidate]:
                continue
            best_vertex = candidate
            break
        if best_vertex is None:
            break

        used = set()
        for neighbor in adj[best_vertex]:
            if colors[neighbor] != -1:
                used.add(int(colors[neighbor]))
        color = 0
        while color in used:
            color += 1
        colors[best_vertex] = color
        ordering.append(int(best_vertex))

        for neighbor in adj[best_vertex]:
            if colors[neighbor] != -1:
                continue
            if color not in seen_colors[neighbor]:
                seen_colors[neighbor].add(color)
                saturation[neighbor] += 1
                heapq.heappush(
                    heap,
                    (-int(saturation[neighbor]), -int(degree[neighbor]), neighbor),
                )

        steps.append({
            "vertex": int(best_vertex),
            "color": int(color),
            "colors": _to_int_list(colors),
        })

    return _to_int_list(colors), ordering, steps


def run_coloring(matrix, method: str) -> dict:
    graph = _as_matrix(matrix)
    if not B.check_symmetric(graph):
        raise ValueError("Vertex coloring expects an undirected graph.")
    if B.check_loop(graph):
        raise ValueError("Vertex coloring expects a graph without loops.")

    method = method.lower()
    if method == "welsh_powell":
        ordering = B.welsh_powell_ordering(graph)
        colors, steps = _greedy_steps(graph, ordering)
        order_list = _to_int_list(ordering)
        label = "Welsh-Powell"
    elif method == "smallest_last":
        ordering = B.smallest_last_ordering(graph)
        colors, steps = _greedy_steps(graph, ordering)
        order_list = _to_int_list(ordering)
        label = "Smallest-last"
    elif method == "random":
        ordering = B.random_ordering(graph)
        colors, steps = _greedy_steps(graph, ordering)
        order_list = _to_int_list(ordering)
        label = "Random order"
    elif method == "dsatur":
        colors, order_list, steps = _dsatur_trace(graph)
        label = "DSATUR"
    elif method == "dsatur_fast":
        colors, order_list, steps = _dsatur_fast_trace(graph)
        label = "DSATUR (heap)"
    else:
        raise ValueError(f"Unknown coloring method: {method}")

    used = 0 if not colors else max(colors) + 1
    return {
        "kind": "coloring",
        "method": method,
        "label": label,
        "ordering": order_list,
        "colors": colors,
        "steps": steps,
        "color_count": int(used),
        "message": f"{label} used {used} color{'s' if used != 1 else ''}.",
    }


def run_planar(matrix, directed: bool) -> dict:
    if directed:
        raise ValueError("Face counting uses an undirected graph.")
    graph = _as_matrix(matrix)
    if not B.check_symmetric(graph):
        raise ValueError("Face counting expects an undirected graph.")
    vertices = int(graph.shape[0])
    edges = int(B.count_edges(graph))
    faces = int(B.count_faces(graph))
    euler = vertices - edges + faces
    holds = euler == 2
    drawing = trace_planar_faces(graph)
    if drawing["planar"]:
        message = (
            f"Faces: {faces}. Euler formula {vertices} - {edges} + {faces} = {euler}. "
            + ("Euler formula holds." if holds else "Euler formula does not hold.")
        )
    else:
        message = (
            f"Faces: {faces}. Euler formula {vertices} - {edges} + {faces} = {euler}. "
            + ("Euler formula holds." if holds else "Euler formula does not hold.")
            + " This graph has no crossing-free plane drawing, so the faces cannot be filled in 2D."
        )
    return {
        "kind": "planar",
        "vertices": vertices,
        "edges": edges,
        "faces": faces,
        "euler": euler,
        "holds": holds,
        "planar": drawing["planar"],
        "positions": drawing["positions"],
        "drawing_edges": drawing["edges"],
        "face_regions": drawing["faces"],
        "message": message,
    }
