"""Planar face tracking for the visualizer.

B2's phi() only returns a face count. This module rebuilds a planar
embedding, walks the faces, and lays the graph out in 2D so each face
can be drawn. The original B2 / B sources are left unchanged.
"""

from __future__ import annotations

from collections import defaultdict, deque

import numpy as np


FACE_COLORS = [
    "#7ee0d6",
    "#f0b36a",
    "#9aa7ff",
    "#ef8b9a",
    "#c6e27a",
    "#d2a6ff",
    "#6ec8ff",
    "#ffd36e",
    "#8fd3a8",
    "#f4efe4",
]


def _adj_from_matrix(matrix: np.ndarray) -> list[list[int]]:
    n = int(matrix.shape[0])
    adj = [[] for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if int(matrix[i, j]) or int(matrix[j, i]):
                adj[i].append(j)
                adj[j].append(i)
    return adj


def _edge_key(u: int, v: int) -> tuple[int, int]:
    return (u, v) if u < v else (v, u)


def _components(adj: list[list[int]]) -> list[list[int]]:
    n = len(adj)
    seen = [False] * n
    groups = []
    for start in range(n):
        if seen[start]:
            continue
        stack = [start]
        seen[start] = True
        group = []
        while stack:
            v = stack.pop()
            group.append(v)
            for w in adj[v]:
                if not seen[w]:
                    seen[w] = True
                    stack.append(w)
        groups.append(sorted(group))
    return groups


def _biconnected_blocks(adj: list[list[int]], vertices: list[int]) -> list[list[tuple[int, int]]]:
    allowed = set(vertices)
    n = len(adj)
    disc = [-1] * n
    low = [0] * n
    parent = [-1] * n
    time = 0
    stack: list[tuple[int, int]] = []
    blocks: list[list[tuple[int, int]]] = []

    def dfs(u: int) -> None:
        nonlocal time
        disc[u] = low[u] = time
        time += 1
        children = 0
        for v in adj[u]:
            if v not in allowed:
                continue
            if disc[v] == -1:
                parent[v] = u
                children += 1
                stack.append((u, v))
                dfs(v)
                low[u] = min(low[u], low[v])
                if (parent[u] == -1 and children > 1) or (parent[u] != -1 and low[v] >= disc[u]):
                    block = []
                    while stack:
                        edge = stack.pop()
                        block.append(edge)
                        if edge == (u, v):
                            break
                    blocks.append(block)
            elif v != parent[u] and disc[v] < disc[u]:
                low[u] = min(low[u], disc[v])
                stack.append((u, v))

    for start in vertices:
        if disc[start] == -1:
            dfs(start)
            if stack:
                blocks.append(stack[:])
                stack.clear()
            if not adj[start] or all(nb not in allowed for nb in adj[start]):
                blocks.append([])
    return blocks


def _block_vertices(block: list[tuple[int, int]], fallback: int | None = None) -> list[int]:
    verts = set()
    for u, v in block:
        verts.add(u)
        verts.add(v)
    if not verts and fallback is not None:
        verts.add(fallback)
    return sorted(verts)


def _find_cycle(adj: list[list[int]], vertices: list[int], edges: set[tuple[int, int]]) -> list[int] | None:
    allowed = set(vertices)
    parent = {v: -1 for v in vertices}
    seen = set()

    def dfs(u: int) -> list[int] | None:
        seen.add(u)
        for v in adj[u]:
            if v not in allowed or _edge_key(u, v) not in edges:
                continue
            if v not in seen:
                parent[v] = u
                found = dfs(v)
                if found:
                    return found
            elif parent[u] != v:
                cycle = [u]
                x = u
                while x != v:
                    x = parent[x]
                    if x == -1:
                        break
                    cycle.append(x)
                if cycle[-1] == v:
                    return cycle
        return None

    for start in vertices:
        if start not in seen:
            parent[start] = -1
            found = dfs(start)
            if found:
                return found
    return None


def _insert_after(order: list[int], after: int, value: int) -> None:
    if value in order:
        return
    if after not in order:
        order.append(value)
        return
    order.insert(order.index(after) + 1, value)


def _insert_before(order: list[int], before: int, value: int) -> None:
    if value in order:
        return
    if before not in order:
        order.append(value)
        return
    order.insert(order.index(before), value)


class _Embedding:
    def __init__(self) -> None:
        self.rot: dict[int, list[int]] = defaultdict(list)
        self.edges: set[tuple[int, int]] = set()

    def add_vertex(self, v: int) -> None:
        self.rot.setdefault(v, [])

    def neighbors(self, v: int) -> list[int]:
        return self.rot[v]

    def add_cycle(self, cycle: list[int]) -> None:
        k = len(cycle)
        for i, v in enumerate(cycle):
            prev = cycle[(i - 1) % k]
            nxt = cycle[(i + 1) % k]
            self.rot[v] = [prev, nxt]
            self.edges.add(_edge_key(v, nxt))

    def faces(self) -> list[list[int]]:
        unused = set()
        for u, nbrs in self.rot.items():
            for v in nbrs:
                unused.add((u, v))
        walks = []
        while unused:
            start = next(iter(unused))
            walk = []
            dart = start
            while dart in unused:
                unused.remove(dart)
                u, v = dart
                walk.append(u)
                nbrs = self.rot[v]
                idx = nbrs.index(u)
                nxt = nbrs[(idx - 1) % len(nbrs)]
                dart = (v, nxt)
            if walk:
                walks.append(walk)
        return walks

    def _insert_in_face_wedge(self, vertex: int, face: list[int], neighbor: int) -> None:
        pred = face[(face.index(vertex) - 1) % len(face)]
        order = self.rot[vertex]
        if neighbor in order:
            return
        if pred in order:
            # Face walk uses the predecessor in CCW order, so the wedge sits
            # immediately before `pred`.
            order.insert(order.index(pred), neighbor)
        else:
            order.append(neighbor)

    def add_path_in_face(self, face: list[int], path: list[int]) -> None:
        a, b = path[0], path[-1]
        if a not in face or b not in face:
            raise ValueError("Path endpoints must lie on the chosen face.")
        if len(path) < 2:
            raise ValueError("Path must contain at least one edge.")

        for i in range(len(path) - 1):
            u, v = path[i], path[i + 1]
            self.edges.add(_edge_key(u, v))
            self.add_vertex(u)
            self.add_vertex(v)

        self._insert_in_face_wedge(a, face, path[1])
        self._insert_in_face_wedge(b, face, path[-2])
        for i in range(1, len(path) - 1):
            self.rot[path[i]] = [path[i - 1], path[i + 1]]


def _unique(values: list[int]) -> list[int]:
    seen = set()
    out = []
    for value in values:
        if value not in seen:
            seen.add(value)
            out.append(value)
    return out


def _fragments(
    adj: list[list[int]],
    vertices: list[int],
    embedded_verts: set[int],
    embedded_edges: set[tuple[int, int]],
) -> list[dict]:
    allowed = set(vertices)
    fragments = []
    seen_chords = set()
    for u in embedded_verts:
        for v in adj[u]:
            if v not in allowed or v not in embedded_verts:
                continue
            key = _edge_key(u, v)
            if key in embedded_edges or key in seen_chords:
                continue
            seen_chords.add(key)
            fragments.append({"verts": set(), "edges": [key], "attach": {u, v}})

    leftover = [v for v in vertices if v not in embedded_verts]
    visited = set()
    for start in leftover:
        if start in visited:
            continue
        stack = [start]
        visited.add(start)
        verts = set()
        attach = set()
        edges = set()
        while stack:
            u = stack.pop()
            verts.add(u)
            for v in adj[u]:
                if v not in allowed:
                    continue
                edges.add(_edge_key(u, v))
                if v in embedded_verts:
                    attach.add(v)
                elif v not in visited:
                    visited.add(v)
                    stack.append(v)
        fragments.append({"verts": verts, "edges": list(edges), "attach": attach})
    return fragments


def _fragment_path(fragment: dict, adj: list[list[int]], embedded_verts: set[int]) -> list[int] | None:
    attach = list(fragment["attach"])
    if len(attach) < 2:
        return None
    if not fragment["verts"]:
        u, v = fragment["edges"][0]
        return [u, v]

    start = attach[0]
    attachments = set(fragment["attach"])
    frag_verts = set(fragment["verts"])
    parent = {start: -1}
    queue = deque([start])
    goal = None
    while queue:
        u = queue.popleft()
        for v in adj[u]:
            if v in parent:
                continue
            if u == start:
                if v not in frag_verts:
                    continue
            elif u in frag_verts:
                if v not in frag_verts and v not in attachments:
                    continue
            else:
                continue
            parent[v] = u
            if v in attachments and v != start:
                goal = v
                queue.clear()
                break
            if v in frag_verts:
                queue.append(v)
    if goal is None:
        return None
    path = [goal]
    while path[-1] != start:
        path.append(parent[path[-1]])
    path.reverse()
    return path


def _embed_block(adj: list[list[int]], vertices: list[int], block_edges: list[tuple[int, int]]) -> _Embedding | None:
    embedding = _Embedding()
    edges = {_edge_key(u, v) for u, v in block_edges}
    if not vertices:
        return embedding
    if len(vertices) == 1:
        embedding.add_vertex(vertices[0])
        return embedding
    if not edges:
        for v in vertices:
            embedding.add_vertex(v)
        return embedding

    cycle = _find_cycle(adj, vertices, edges)
    if cycle is None:
        # Tree / bridge block: embed a path-like rotation later by merging stars.
        root = vertices[0]
        embedding.add_vertex(root)
        used = {root}
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v in adj[u]:
                key = _edge_key(u, v)
                if key not in edges or v in used:
                    continue
                used.add(v)
                embedding.add_vertex(v)
                embedding.rot[u].append(v)
                embedding.rot[v].append(u)
                embedding.edges.add(key)
                queue.append(v)
        return embedding

    embedding.add_cycle(cycle)
    embedded_verts = set(cycle)

    guard = 0
    while True:
        guard += 1
        if guard > 4 * (len(vertices) + len(edges) + 3):
            return None
        fragments = _fragments(adj, vertices, embedded_verts, embedding.edges)
        fragments = [frag for frag in fragments if frag["edges"]]
        if not fragments:
            break
        faces = embedding.faces()
        chosen = None
        chosen_faces = None
        for frag in fragments:
            admissible = [face for face in faces if frag["attach"].issubset(set(face))]
            if not admissible:
                return None
            if chosen is None or len(admissible) < len(chosen_faces):
                chosen = frag
                chosen_faces = admissible
        path = _fragment_path(chosen, adj, embedded_verts)
        if path is None:
            return None
        embedding.add_path_in_face(chosen_faces[0], path)
        for v in path:
            embedded_verts.add(v)
    return embedding


def _merge_rotations(base: dict[int, list[int]], extra: dict[int, list[int]]) -> None:
    for v, order in extra.items():
        if v not in base or not base[v]:
            base[v] = list(order)
            continue
        if not order:
            continue
        # Glue the new block into one wedge of the cut vertex.
        insert_at = 0
        merged = base[v][:insert_at] + [nb for nb in order if nb not in base[v]] + base[v][insert_at:]
        base[v] = merged


def _embed_component(adj: list[list[int]], vertices: list[int]) -> dict[int, list[int]] | None:
    blocks = _biconnected_blocks(adj, vertices)
    rotation: dict[int, list[int]] = {v: [] for v in vertices}
    if not blocks:
        return rotation
    for block in blocks:
        block_verts = _block_vertices(block, vertices[0] if len(vertices) == 1 else None)
        if not block_verts:
            continue
        embedded = _embed_block(adj, block_verts, block)
        if embedded is None:
            return None
        _merge_rotations(rotation, embedded.rot)
    for v in vertices:
        rotation.setdefault(v, [])
        # Keep only actual neighbors, unique, and complete.
        wanted = [nb for nb in adj[v] if nb in set(vertices)]
        have = [nb for nb in rotation[v] if nb in wanted]
        for nb in wanted:
            if nb not in have:
                have.append(nb)
        rotation[v] = have
    return rotation


def _faces_from_rotation(rotation: dict[int, list[int]]) -> list[list[int]]:
    unused = {(u, v) for u, nbrs in rotation.items() for v in nbrs}
    walks = []
    while unused:
        start = next(iter(unused))
        dart = start
        walk = []
        guard = 0
        while dart in unused and guard < 4 * (len(unused) + 3):
            unused.remove(dart)
            u, v = dart
            walk.append(u)
            nbrs = rotation.get(v, [])
            if not nbrs:
                break
            idx = nbrs.index(u) if u in nbrs else 0
            nxt = nbrs[(idx - 1) % len(nbrs)]
            dart = (v, nxt)
            guard += 1
        if walk:
            walks.append(walk)
    return walks


def _signed_area(points: list[tuple[float, float]]) -> float:
    area = 0.0
    for i, (x1, y1) in enumerate(points):
        x2, y2 = points[(i + 1) % len(points)]
        area += x1 * y2 - x2 * y1
    return 0.5 * area


def _point_in_poly(point: tuple[float, float], poly: list[tuple[float, float]]) -> bool:
    x, y = point
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            at_x = (x2 - x1) * (y - y1) / ((y2 - y1) or 1e-12) + x1
            if x < at_x:
                inside = not inside
    return inside


def _segments_intersect(a, b, c, d) -> bool:
    def orient(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    def on_segment(p, q, r):
        return min(p[0], r[0]) - 1e-9 <= q[0] <= max(p[0], r[0]) + 1e-9 and min(p[1], r[1]) - 1e-9 <= q[1] <= max(p[1], r[1]) + 1e-9

    o1 = orient(a, b, c)
    o2 = orient(a, b, d)
    o3 = orient(c, d, a)
    o4 = orient(c, d, b)
    if o1 == 0 and on_segment(a, c, b):
        return False
    if o2 == 0 and on_segment(a, d, b):
        return False
    if o3 == 0 and on_segment(c, a, d):
        return False
    if o4 == 0 and on_segment(c, b, d):
        return False
    return (o1 > 0) != (o2 > 0) and (o3 > 0) != (o4 > 0)


def _has_crossing(positions: dict[int, tuple[float, float]], edges: list[tuple[int, int]]) -> bool:
    for i, (a, b) in enumerate(edges):
        for c, d in edges[i + 1 :]:
            if len({a, b, c, d}) < 4:
                continue
            if _segments_intersect(positions[a], positions[b], positions[c], positions[d]):
                return True
    return False


def _tutte_layout(
    vertices: list[int],
    adj: list[list[int]],
    outer: list[int],
) -> dict[int, tuple[float, float]]:
    positions: dict[int, tuple[float, float]] = {}
    outer_cycle = []
    for v in outer:
        if v not in outer_cycle:
            outer_cycle.append(v)
    if len(outer_cycle) >= 2 and outer_cycle[0] == outer_cycle[-1]:
        outer_cycle = outer_cycle[:-1]
    k = max(len(outer_cycle), 1)
    for i, v in enumerate(outer_cycle):
        angle = -2.0 * np.pi * i / k
        positions[v] = (float(np.cos(angle)), float(np.sin(angle)))

    interior = [v for v in vertices if v not in positions]
    if not interior:
        for v in vertices:
            positions.setdefault(v, (0.0, 0.0))
        return positions

    index = {v: i for i, v in enumerate(interior)}
    n = len(interior)
    matrix = np.zeros((n, n), dtype=float)
    bx = np.zeros(n, dtype=float)
    by = np.zeros(n, dtype=float)
    allowed = set(vertices)
    for v in interior:
        i = index[v]
        nbrs = [nb for nb in adj[v] if nb in allowed]
        deg = max(len(nbrs), 1)
        matrix[i, i] = deg
        for nb in nbrs:
            if nb in index:
                matrix[i, index[nb]] -= 1.0
            elif nb in positions:
                bx[i] += positions[nb][0]
                by[i] += positions[nb][1]
            else:
                matrix[i, i] -= 1.0
    try:
        xs = np.linalg.solve(matrix, bx)
        ys = np.linalg.solve(matrix, by)
    except np.linalg.LinAlgError:
        for i, v in enumerate(interior):
            angle = 2.0 * np.pi * i / max(len(interior), 1)
            positions[v] = (0.45 * float(np.cos(angle)), 0.45 * float(np.sin(angle)))
        return positions
    for v in interior:
        positions[v] = (float(xs[index[v]]), float(ys[index[v]]))
    return positions


def _circle_layout(vertices: list[int]) -> dict[int, tuple[float, float]]:
    positions = {}
    k = max(len(vertices), 1)
    for i, v in enumerate(vertices):
        angle = -2.0 * np.pi * i / k
        r = 0.0 if k == 1 else 1.0
        positions[v] = (r * float(np.cos(angle)), r * float(np.sin(angle)))
    return positions


def _path_layout(vertices: list[int], adj: list[list[int]]) -> dict[int, tuple[float, float]] | None:
    allowed = set(vertices)
    degrees = {v: sum(1 for nb in adj[v] if nb in allowed) for v in vertices}
    if any(deg > 2 for deg in degrees.values()):
        return None
    ends = [v for v in vertices if degrees[v] <= 1]
    start = ends[0] if ends else vertices[0]
    order = [start]
    prev = -1
    while len(order) < len(vertices):
        current = order[-1]
        nxt = [nb for nb in adj[current] if nb in allowed and nb != prev]
        if not nxt:
            break
        prev = current
        order.append(nxt[0])
    if len(order) != len(vertices):
        return None
    positions = {}
    if len(order) == 1:
        positions[order[0]] = (0.0, 0.0)
        return positions
    for i, v in enumerate(order):
        t = i / (len(order) - 1)
        positions[v] = (-1.0 + 2.0 * t, 0.18 * np.sin(np.pi * t))
    return positions


def _tree_layout(vertices: list[int], adj: list[list[int]]) -> dict[int, tuple[float, float]]:
    path_positions = _path_layout(vertices, adj)
    if path_positions is not None:
        return path_positions
    if not vertices:
        return {}
    root = max(vertices, key=lambda v: sum(1 for nb in adj[v] if nb in set(vertices)))
    children = {v: [] for v in vertices}
    queue = deque([root])
    seen = {root}
    allowed = set(vertices)
    while queue:
        u = queue.popleft()
        for v in adj[u]:
            if v in allowed and v not in seen:
                seen.add(v)
                children[u].append(v)
                queue.append(v)
    positions: dict[int, tuple[float, float]] = {}

    def place(v: int, depth: int, left: float, right: float) -> None:
        mid = 0.5 * (left + right)
        positions[v] = (mid, -0.7 * depth)
        kids = children[v]
        if not kids:
            return
        span = (right - left) / len(kids)
        for i, child in enumerate(kids):
            place(child, depth + 1, left + i * span, left + (i + 1) * span)

    place(root, 0, -1.0, 1.0)
    return positions


def _min_vertex_distance(positions: dict[int, tuple[float, float]]) -> float:
    verts = list(positions)
    best = float("inf")
    for i, u in enumerate(verts):
        for v in verts[i + 1 :]:
            dx = positions[u][0] - positions[v][0]
            dy = positions[u][1] - positions[v][1]
            best = min(best, (dx * dx + dy * dy) ** 0.5)
    return best if verts else 0.0


def _point_on_segment(point, a, b) -> bool:
    px, py = point
    ax, ay = a
    bx, by = b
    cross = (px - ax) * (by - ay) - (py - ay) * (bx - ax)
    if abs(cross) > 1e-6:
        return False
    dot = (px - ax) * (bx - ax) + (py - ay) * (by - ay)
    if dot <= 1e-9:
        return False
    length = (bx - ax) ** 2 + (by - ay) ** 2
    return dot < length - 1e-9


def _vertex_on_foreign_edge(
    positions: dict[int, tuple[float, float]],
    edges: list[tuple[int, int]],
) -> bool:
    for v, point in positions.items():
        for a, b in edges:
            if v in (a, b):
                continue
            if _point_on_segment(point, positions[a], positions[b]):
                return True
    return False


def _drawing_score(
    adj: list[list[int]],
    vertices: list[int],
    positions: dict[int, tuple[float, float]],
    edges: list[tuple[int, int]],
    expected_faces: int | None = None,
) -> float:
    if any(v not in positions for v in vertices):
        return -1.0
    if _has_crossing(positions, edges):
        return -1.0
    if _min_vertex_distance(positions) < 1e-3:
        return -1.0
    if _vertex_on_foreign_edge(positions, edges):
        return -1.0
    walks = _geometric_faces(adj, positions, vertices)
    if expected_faces is not None and len(walks) != expected_faces:
        return -1.0
    areas = [abs(_signed_area([positions[v] for v in walk])) for walk in walks if walk]
    positive = [area for area in areas if area > 1e-4]
    if walks and not positive and any(len(adj[v]) for v in vertices):
        # Trees have one degenerate face; keep them drawable.
        return 0.05 + _min_vertex_distance(positions)
    min_area = min(positive) if positive else 0.0
    if min_area < 1e-3:
        return -1.0
    return min_area + 0.15 * _min_vertex_distance(positions)


def _repair_positions(
    adj: list[list[int]],
    vertices: list[int],
    positions: dict[int, tuple[float, float]],
    edges: list[tuple[int, int]],
    expected_faces: int,
    pinned: set[int],
) -> dict[int, tuple[float, float]]:
    repaired = dict(positions)
    allowed = set(vertices)

    def candidates(v: int) -> list[tuple[float, float]]:
        nbrs = [nb for nb in adj[v] if nb in allowed and nb in repaired]
        cx, cy = repaired[v]
        options = [(cx, cy)]
        if len(nbrs) >= 1:
            ax = sum(repaired[nb][0] for nb in nbrs) / len(nbrs)
            ay = sum(repaired[nb][1] for nb in nbrs) / len(nbrs)
            options.append((ax, ay))
        if len(nbrs) == 2:
            (x1, y1), (x2, y2) = repaired[nbrs[0]], repaired[nbrs[1]]
            mx, my = 0.5 * (x1 + x2), 0.5 * (y1 + y2)
            dx, dy = x2 - x1, y2 - y1
            length = max((dx * dx + dy * dy) ** 0.5, 1e-6)
            px, py = -dy / length, dx / length
            for scale in (0.18, 0.32, 0.48):
                options.append((mx + px * scale, my + py * scale))
                options.append((mx - px * scale, my - py * scale))
        for radius in (0.12, 0.24):
            for k in range(8):
                angle = 2.0 * np.pi * k / 8.0
                options.append((cx + radius * float(np.cos(angle)), cy + radius * float(np.sin(angle))))
        return options

    for _ in range(3):
        moved = False
        for v in vertices:
            if v in pinned:
                continue
            current_score = _drawing_score(adj, vertices, repaired, edges, expected_faces)
            best_point = repaired[v]
            best_score = current_score
            for point in candidates(v):
                trial = dict(repaired)
                trial[v] = point
                score = _drawing_score(adj, vertices, trial, edges, expected_faces)
                if score > best_score:
                    best_score = score
                    best_point = point
            if best_point != repaired[v]:
                repaired[v] = best_point
                moved = True
        if not moved and _drawing_score(adj, vertices, repaired, edges, expected_faces) >= 0:
            break
    return repaired


def _layout_component(
    adj: list[list[int]],
    vertices: list[int],
    rotation: dict[int, list[int]] | None,
) -> dict[int, tuple[float, float]]:
    if len(vertices) <= 2:
        return _circle_layout(vertices)
    edges = [(u, v) for u in vertices for v in adj[u] if v in set(vertices) and u < v]
    if rotation is None:
        return _circle_layout(vertices)
    faces = _faces_from_rotation({v: rotation.get(v, []) for v in vertices})
    cyclic_faces = []
    for face in faces:
        unique = []
        for v in face:
            if v not in unique:
                unique.append(v)
        if len(unique) >= 3:
            cyclic_faces.append(unique)
    if not cyclic_faces:
        return _tree_layout(vertices, adj)

    expected_faces = len(faces)
    best_positions = None
    best_score = -1.0
    cyclic_faces.sort(key=len, reverse=True)
    for outer in cyclic_faces:
        positions = _tutte_layout(vertices, adj, outer)
        score = _drawing_score(adj, vertices, positions, edges, expected_faces)
        if score < 0:
            positions = _repair_positions(
                adj, vertices, positions, edges, expected_faces, set(outer)
            )
            score = _drawing_score(adj, vertices, positions, edges, expected_faces)
        if score > best_score:
            best_score = score
            best_positions = positions
        if best_score >= 0 and len(outer) == len(cyclic_faces[0]):
            # A valid drawing with a longest outer face is already clear enough.
            break
    if best_positions is not None and best_score >= 0:
        return best_positions
    tree_positions = _tree_layout(vertices, adj)
    if _drawing_score(adj, vertices, tree_positions, edges, expected_faces) >= 0:
        return tree_positions
    return best_positions or _circle_layout(vertices)


def _normalize_pack(
    component_positions: list[dict[int, tuple[float, float]]],
) -> dict[int, tuple[float, float]]:
    packed: dict[int, tuple[float, float]] = {}
    cursor = 0.0
    gap = 0.55
    for positions in component_positions:
        if not positions:
            continue
        xs = [p[0] for p in positions.values()]
        ys = [p[1] for p in positions.values()]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        width = max(max_x - min_x, 0.4)
        height = max(max_y - min_y, 0.4)
        scale = 1.6 / max(width, height)
        for v, (x, y) in positions.items():
            packed[v] = ((x - min_x) * scale + cursor, (y - min_y) * scale)
        cursor += width * scale + gap
    if not packed:
        return packed
    xs = [p[0] for p in packed.values()]
    ys = [p[1] for p in packed.values()]
    cx = 0.5 * (min(xs) + max(xs))
    cy = 0.5 * (min(ys) + max(ys))
    return {v: (x - cx, y - cy) for v, (x, y) in packed.items()}


def _geometric_faces(
    adj: list[list[int]],
    positions: dict[int, tuple[float, float]],
    vertices: list[int] | None = None,
) -> list[list[int]]:
    chosen = list(range(len(adj))) if vertices is None else vertices
    allowed = set(chosen)
    rotation: dict[int, list[int]] = {}
    for v in chosen:
        vx, vy = positions[v]
        nbrs = [nb for nb in adj[v] if nb in allowed]
        rotation[v] = sorted(
            nbrs,
            key=lambda nb: np.arctan2(positions[nb][1] - vy, positions[nb][0] - vx),
        )
    return _faces_from_rotation(rotation)


def _face_centroid(face: list[int], positions: dict[int, tuple[float, float]]) -> tuple[float, float]:
    pts = [positions[v] for v in face]
    if not pts:
        return (0.0, 0.0)
    area = _signed_area(pts)
    if abs(area) < 1e-9:
        return (
            sum(p[0] for p in pts) / len(pts),
            sum(p[1] for p in pts) / len(pts),
        )
    cx = 0.0
    cy = 0.0
    for i, (x1, y1) in enumerate(pts):
        x2, y2 = pts[(i + 1) % len(pts)]
        cross = x1 * y2 - x2 * y1
        cx += (x1 + x2) * cross
        cy += (y1 + y2) * cross
    return (cx / (6.0 * area), cy / (6.0 * area))


def trace_planar_faces(matrix: np.ndarray) -> dict:
    adj = _adj_from_matrix(matrix)
    n = len(adj)
    components = _components(adj)
    rotations: dict[int, list[int]] = {}
    planar = True
    layouts = []
    for group in components:
        rotation = _embed_component(adj, group)
        if rotation is None:
            planar = False
            layouts.append(_circle_layout(group))
            continue
        rotations.update(rotation)
        layouts.append(_layout_component(adj, group, rotation))

    positions = _normalize_pack(layouts)
    for v in range(n):
        positions.setdefault(v, (0.0, 0.0))

    edges = [(u, v) for u in range(n) for v in adj[u] if u < v]
    drawing_planar = planar and not _has_crossing(positions, edges)
    if drawing_planar and n >= 2 and _min_vertex_distance(positions) < 1e-4:
        drawing_planar = False
    walks = _geometric_faces(adj, positions) if drawing_planar else []

    faces = []
    if drawing_planar:
        bounded_walks = []
        outer_walks = []
        for walk in walks:
            area = _signed_area([positions[v] for v in walk]) if walk else 0.0
            if area > 1e-4:
                bounded_walks.append(walk)
            else:
                outer_walks.append(walk)
        if not walks:
            outer_walks = [[]]

        classified = [("outer", walk) for walk in [outer_walks[0] if outer_walks else []]]
        if len(outer_walks) > 1:
            classified = [("outer", [v for walk in outer_walks for v in walk])]
        classified.extend(("inner", walk) for walk in bounded_walks)

        for i, (kind, walk) in enumerate(classified):
            unique = []
            for v in walk:
                if v not in unique:
                    unique.append(v)
            color = FACE_COLORS[i % len(FACE_COLORS)]
            if kind == "outer":
                cx, cy = (0.0, 0.0)
                if positions:
                    cx = min(p[0] for p in positions.values()) - 0.35
                    cy = max(p[1] for p in positions.values()) + 0.28
            else:
                cx, cy = _face_centroid(walk, positions)
                poly = [positions[v] for v in walk]
                if len(poly) >= 3 and not _point_in_poly((cx, cy), poly):
                    cx = sum(positions[v][0] for v in unique) / max(len(unique), 1)
                    cy = sum(positions[v][1] for v in unique) / max(len(unique), 1)
            faces.append({
                "id": i + 1,
                "walk": walk,
                "vertices": unique,
                "outer": kind == "outer",
                "color": color,
                "label": f"F{i + 1}",
                "centroid": [cx, cy],
            })

    return {
        "planar": bool(drawing_planar),
        "positions": [[positions[v][0], positions[v][1]] for v in range(n)],
        "edges": [[u, v] for u, v in edges],
        "faces": faces,
        "face_count": len(faces) if drawing_planar else 0,
    }
