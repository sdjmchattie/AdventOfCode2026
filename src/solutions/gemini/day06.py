from collections import defaultdict, deque
from fractions import Fraction
from math import isqrt

from lib.types import PuzzleInput

AdjacencyList = dict[int, set[int]]


def prepare_input(file_content: list[str]) -> AdjacencyList:
    adj: AdjacencyList = defaultdict(set)
    for line in file_content:
        line = line.strip()
        if not line:
            continue
        node_str, neighbors_str = line.split("-", 1)
        node = int(node_str)
        for neighbor_str in neighbors_str.split(","):
            neighbor = int(neighbor_str)
            adj[node].add(neighbor)
            adj[neighbor].add(node)
    return dict(adj)


def _bfs_distances(adj: AdjacencyList, start: int) -> dict[int, int]:
    """Compute shortest-path distances from `start` to all reachable nodes."""
    distances: dict[int, int] = {start: 0}
    queue: deque[int] = deque([start])
    while queue:
        current = queue.popleft()
        next_dist = distances[current] + 1
        for neighbor in adj[current]:
            if neighbor not in distances:
                distances[neighbor] = next_dist
                queue.append(neighbor)
    return distances


def part1(input: PuzzleInput) -> None:
    """Find the ID of the light in the exact center of the square grid.

    Objective and Logic:
    The input describes an undirected graph forming an N x N square grid of lights
    (where N is odd so that a unique center light exists). Each node is connected
    only to its orthogonal grid neighbors.

    Algorithmic Approach:
    1. Identify the four corner nodes of the grid. In any N x N grid graph with
       N >= 2, the four corners are the unique nodes with degree 2 (boundary
       non-corner nodes have degree 3, and interior nodes have degree 4).
    2. Compute N = isqrt(|V|), where |V| is the total number of lights.
    3. Run Breadth-First Search (BFS) from each of the four corners to obtain
       shortest-path (Manhattan) distances from every corner to every node.
    4. For an N x N grid with odd N = 2m + 1, the center node (m, m) is at
       Manhattan distance 2m = N - 1 from every corner:
       - From (0, 0): (m - 0) + (m - 0) = 2m
       - From (0, 2m): (m - 0) + (2m - m) = 2m
       - From (2m, 0): (2m - m) + (m - 0) = 2m
       - From (2m, 2m): (2m - m) + (2m - m) = 2m
       Moreover, (m, m) is the unique node at distance N - 1 from all four
       corners simultaneously (since r + c = 2m and r + (2m - c) = 2m already
       force r = c = m).

    Complexity and Edge Cases:
    Running four BFS traversals takes O(|V| + |E|) time and O(|V|) space, which
    is linear in the grid size. We assert that |V| is an odd perfect square and
    that four degree-2 corners and a unique center exist.
    """
    adj: AdjacencyList = input
    num_nodes = len(adj)
    side = isqrt(num_nodes)
    if side * side != num_nodes or side % 2 == 0:
        raise ValueError(f"Expected an odd-sized square grid, got {num_nodes} nodes")

    corners = [node for node, neighbors in adj.items() if len(neighbors) == 2]
    if len(corners) != 4:
        raise ValueError(f"Expected 4 corners with degree 2, found {len(corners)}")

    target_dist = side - 1
    all_distances = [_bfs_distances(adj, corner) for corner in corners]
    centers = [
        node
        for node in adj
        if all(dists.get(node) == target_dist for dists in all_distances)
    ]
    if len(centers) != 1:
        raise ValueError(f"Expected a unique center node, found {centers}")

    print(centers[0])


def _embed_grid(adj: AdjacencyList, side: int) -> dict[int, tuple[int, int]]:
    """Embed the N x N grid graph onto integer coordinates (r, c) in [0, N)^2."""
    corners = [node for node, neighbors in adj.items() if len(neighbors) == 2]
    if len(corners) != 4:
        raise ValueError(f"Expected 4 corners with degree 2, found {len(corners)}")

    grid = [[-1] * side for _ in range(side)]
    visited: set[int] = set()

    c00 = corners[0]
    grid[0][0] = c00
    visited.add(c00)

    n0, n1 = sorted(adj[c00])
    grid[1][0] = n0
    grid[0][1] = n1
    visited.add(n0)
    visited.add(n1)

    for c in range(1, side - 1):
        curr = grid[0][c]
        nxt = [nb for nb in adj[curr] if nb not in visited and len(adj[nb]) <= 3]
        if len(nxt) != 1:
            raise ValueError(f"Ambiguous top boundary step from {curr}: {nxt}")
        grid[0][c + 1] = nxt[0]
        visited.add(nxt[0])

    for r in range(1, side - 1):
        curr = grid[r][0]
        nxt = [nb for nb in adj[curr] if nb not in visited and len(adj[nb]) <= 3]
        if len(nxt) != 1:
            raise ValueError(f"Ambiguous left boundary step from {curr}: {nxt}")
        grid[r + 1][0] = nxt[0]
        visited.add(nxt[0])

    for r in range(1, side):
        for c in range(1, side):
            candidates = (adj[grid[r - 1][c]] & adj[grid[r][c - 1]]) - visited
            if len(candidates) != 1:
                raise ValueError(f"Ambiguous interior node at ({r}, {c}): {candidates}")
            node = next(iter(candidates))
            grid[r][c] = node
            visited.add(node)

    return {grid[r][c]: (r, c) for r in range(side) for c in range(side)}


def _embed_grid(adj: AdjacencyList, side: int) -> dict[int, tuple[int, int]]:
    """Embed the N x N grid graph onto integer coordinates (r, c) in [0, N)^2."""
    corners = [node for node, neighbors in adj.items() if len(neighbors) == 2]
    if len(corners) != 4:
        raise ValueError(f"Expected 4 corners with degree 2, found {len(corners)}")

    grid = [[-1] * side for _ in range(side)]
    visited: set[int] = set()

    c00 = corners[0]
    grid[0][0] = c00
    visited.add(c00)

    n0, n1 = sorted(adj[c00])
    grid[1][0] = n0
    grid[0][1] = n1
    visited.add(n0)
    visited.add(n1)

    for c in range(1, side - 1):
        curr = grid[0][c]
        nxt = [nb for nb in adj[curr] if nb not in visited and len(adj[nb]) <= 3]
        if len(nxt) != 1:
            raise ValueError(f"Ambiguous top boundary step from {curr}: {nxt}")
        grid[0][c + 1] = nxt[0]
        visited.add(nxt[0])

    for r in range(1, side - 1):
        curr = grid[r][0]
        nxt = [nb for nb in adj[curr] if nb not in visited and len(adj[nb]) <= 3]
        if len(nxt) != 1:
            raise ValueError(f"Ambiguous left boundary step from {curr}: {nxt}")
        grid[r + 1][0] = nxt[0]
        visited.add(nxt[0])

    for r in range(1, side):
        for c in range(1, side):
            candidates = (adj[grid[r - 1][c]] & adj[grid[r][c - 1]]) - visited
            if len(candidates) != 1:
                raise ValueError(
                    f"Ambiguous interior node at ({r}, {c}): {candidates}"
                )
            node = next(iter(candidates))
            grid[r][c] = node
            visited.add(node)

    return {grid[r][c]: (r, c) for r in range(side) for c in range(side)}


def part2(input: PuzzleInput) -> None:
    """Orient the unfolded grid using 3 anchor lights and find light 2026's position.

    Objective and Logic:
    Part 2 reveals that the grid of lights is positioned in a 2D Cartesian
    coordinate system with uniform spacing between orthogonally adjacent lights,
    potentially rotated, reflected, and translated. We are given the target
    (x, y) coordinates of three anchor lights (IDs 1, 2, and 3) and must find
    the resulting (x, y) coordinates of light 2026 (or light 7 in the 3x3
    example).

    Algorithmic Approach:
    1. Reconstruct an exact canonical 2D grid embedding (r, c) in [0, N)^2 from
       the adjacency list using `_embed_grid`:
       - Place an arbitrary degree-2 corner at (0, 0) and its two neighbors at
         (1, 0) and (0, 1).
       - Walk along the top boundary (0, c) -> (0, c + 1) and left boundary
         (r, 0) -> (r + 1, 0) by picking the unique unvisited neighbor with
         degree <= 3 (interior neighbors have degree 4).
       - Fill every interior and remaining boundary cell (r, c) as the unique
         unvisited common neighbor of (r - 1, c) and (r, c - 1).
    2. Because any rigid motion (rotation + reflection + translation) with
       uniform scaling maps canonical grid coordinates (r, c) affinely to
       world coordinates (x, y) via:
           P(r, c) = P_1 + (r - r_1) * u + (c - c_1) * v
       where u and v are orthogonal basis vectors of equal length, the three
       non-collinear anchor points (IDs 1, 2, 3) uniquely determine u and v via
       a 2x2 linear system:
           [dr2, dc2; dr3, dc3] * [u; v] = [dP2; dP3].
    3. Solve this 2x2 system using exact `Fraction` arithmetic (verifying
       orthogonality u . v == 0 and equal length |u|^2 == |v|^2), then
       evaluate P(r_target, c_target) and print "x,y".

    Complexity and Edge Cases:
    Grid embedding is O(|V|) time and space, and solving the 2x2 system is O(1).
    Exact Fraction arithmetic avoids floating-point rounding errors.
    """
    adj: AdjacencyList = input
    num_nodes = len(adj)
    side = isqrt(num_nodes)
    if side * side != num_nodes:
        raise ValueError(f"Expected a square grid, got {num_nodes} nodes")

    coords = _embed_grid(adj, side)

    if num_nodes == 9:
        anchors = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
        target_id = 7
    else:
        anchors = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
        target_id = 2026

    r1, c1 = coords[anchors_id := 1]
    r2, c2 = coords[2]
    r3, c3 = coords[3]
    x1, y1 = anchors[anchors_id]
    x2, y2 = anchors[2]
    x3, y3 = anchors[3]

    dr2, dc2 = r2 - r1, c2 - c1
    dr3, dc3 = r3 - r1, c3 - c1
    det = dr2 * dc3 - dr3 * dc2
    if det == 0:
        raise ValueError("Anchor lights are collinear in the grid")

    dx2, dy2 = x2 - x1, y2 - y1
    dx3, dy3 = x3 - x1, y3 - y1

    ux = Fraction(dx2 * dc3 - dx3 * dc2, det)
    uy = Fraction(dy2 * dc3 - dy3 * dc2, det)
    vx = Fraction(dr2 * dx3 - dr3 * dx2, det)
    vy = Fraction(dr2 * dy3 - dr3 * dy2, det)

    if ux * vx + uy * vy != 0 or ux * ux + uy * uy != vx * vx + vy * vy:
        raise ValueError(
            f"Basis vectors are not orthogonal/equal-length: u=({ux}, {uy}), v=({vx}, {vy})"
        )

    rt, ct = coords[target_id]
    xt = x1 + (rt - r1) * ux + (ct - c1) * vx
    yt = y1 + (rt - r1) * uy + (ct - c1) * vy

    if xt.denominator != 1 or yt.denominator != 1:
        raise ValueError(f"Non-integer target coordinates: ({xt}, {yt})")

    print(f"{xt.numerator},{yt.numerator}")
