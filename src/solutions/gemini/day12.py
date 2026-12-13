import heapq
from collections import deque

from lib.types import PuzzleInput

RoomGrid = list[str]
RoomSpec = tuple[RoomGrid, RoomGrid]
RoomsMap = dict[str, RoomSpec]
Port = tuple[str, int]
PortGraph = dict[Port, dict[Port, int]]


def prepare_input(file_content: list[str]) -> PuzzleInput:
    rooms: RoomsMap = {}
    i = 0
    n = len(file_content)
    while i < n:
        line = file_content[i]
        if line.startswith("Room "):
            name = line.split('"')[1]
            i += 2
            recursive_grid: RoomGrid = []
            while i < n and file_content[i] != "":
                recursive_grid.append(file_content[i])
                i += 1
            i += 1
            mundane_grid: RoomGrid = []
            while i < n and file_content[i] != "":
                mundane_grid.append(file_content[i])
                i += 1
            rooms[name] = (recursive_grid, mundane_grid)
        else:
            i += 1
    return rooms


def _bfs_mundane_distances(
    grid: RoomGrid, start: tuple[int, int]
) -> dict[tuple[int, int], int]:
    size = len(grid)
    dist: dict[tuple[int, int], int] = {start: 0}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        d = dist[(r, c)]
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if (
                0 <= nr < size
                and 0 <= nc < size
                and grid[nr][nc] == "."
                and (nr, nc) not in dist
            ):
                dist[(nr, nc)] = d + 1
                queue.append((nr, nc))
    return dist


def _build_level0_graphs(rooms: RoomsMap, size: int) -> dict[str, PortGraph]:
    mid = size // 2
    door_positions = {
        "N": (0, mid),
        "S": (size - 1, mid),
        "W": (mid, 0),
        "E": (mid, size - 1),
    }
    graphs: dict[str, PortGraph] = {}
    for name, (_, mundane_grid) in rooms.items():
        adj: PortGraph = {}
        for side1, pos1 in door_positions.items():
            if mundane_grid[pos1[0]][pos1[1]] != ".":
                continue
            dists = _bfs_mundane_distances(mundane_grid, pos1)
            for side2, pos2 in door_positions.items():
                if side1 != side2 and pos2 in dists:
                    adj.setdefault((side1, 0), {})[(side2, 0)] = dists[pos2]
        graphs[name] = adj
    return graphs


def _expand_level(
    rooms: RoomsMap,
    prev_graphs: dict[str, PortGraph],
    size: int,
    stride: int,
) -> dict[str, PortGraph]:
    next_graphs: dict[str, PortGraph] = {}
    for name, (rec_grid, _) in rooms.items():
        external_ports: list[tuple[tuple[int, int, str, int], Port]] = []
        for r in range(size):
            for c in range(size):
                sub_graph = prev_graphs[rec_grid[r][c]]
                for side, idx in sub_graph:
                    if r == 0 and side == "N":
                        external_ports.append(
                            ((r, c, "N", idx), ("N", c * stride + idx))
                        )
                    elif r == size - 1 and side == "S":
                        external_ports.append(
                            ((r, c, "S", idx), ("S", c * stride + idx))
                        )
                    elif c == 0 and side == "W":
                        external_ports.append(
                            ((r, c, "W", idx), ("W", r * stride + idx))
                        )
                    elif c == size - 1 and side == "E":
                        external_ports.append(
                            ((r, c, "E", idx), ("E", r * stride + idx))
                        )

        adj: PortGraph = {}
        for start_node, start_ext in external_ports:
            dist: dict[tuple[int, int, str, int], int] = {start_node: 0}
            pq: list[tuple[int, tuple[int, int, str, int]]] = [(0, start_node)]
            while pq:
                du, u = heapq.heappop(pq)
                if du > dist[u]:
                    continue
                r, c, side, idx = u
                for (nside, nidx), weight in (
                    prev_graphs[rec_grid[r][c]].get((side, idx), {}).items()
                ):
                    v = (r, c, nside, nidx)
                    nd = du + weight
                    if nd < dist.get(v, 10**18):
                        dist[v] = nd
                        heapq.heappush(pq, (nd, v))

                neighbor: tuple[int, int, str, int] | None = None
                if side == "N" and r > 0:
                    neighbor = (r - 1, c, "S", idx)
                elif side == "S" and r < size - 1:
                    neighbor = (r + 1, c, "N", idx)
                elif side == "W" and c > 0:
                    neighbor = (r, c - 1, "E", idx)
                elif side == "E" and c < size - 1:
                    neighbor = (r, c + 1, "W", idx)

                if neighbor is not None and du + 1 < dist.get(neighbor, 10**18):
                    dist[neighbor] = du + 1
                    heapq.heappush(pq, (du + 1, neighbor))

            for end_node, end_ext in external_ports:
                if end_node != start_node and end_node in dist:
                    adj.setdefault(start_ext, {})[end_ext] = dist[end_node]
        next_graphs[name] = adj
    return next_graphs


def part1(input: PuzzleInput) -> None:
    """
    Find the fewest steps from any empty space in the leftmost column to any
    empty space in the rightmost column of room 'T' after 8 recursive
    expansions followed by mundane deployment.

    Methodology & Reasoning:
    - Each room type has a square K x K recursive template and a K x K mundane
      grid (K = 5 in the example, K = 19 in the puzzle input).
    - Every mundane room has a single doorway ('.') on each of its four outer
      walls, located at the exact center index (K // 2). Because there are no
      other openings on the outer walls, any path entering or leaving a room
      at any level of expansion must pass through these boundary ports.
    - At level 0 (mundane mode), each room is reduced to a small weighted graph
      over its 4 boundary ports {('N', 0), ('S', 0), ('W', 0), ('E', 0)}, where
      edge weights are the shortest-path distances inside the mundane grid
      computed via BFS.
    - For each expansion level d = 1..9 (where level 1 is 0 recursive expansions
      deployed in mundane mode, and level 9 is 8 recursive expansions deployed
      in mundane mode), a level-d room is a K x K grid of level-(d-1) rooms.
      Adjacent sub-rooms connect across their shared boundary ports with step
      cost 1 (e.g., (r, c, 'E', idx) <-> (r, c + 1, 'W', idx)).
    - Crucially, we only retain "active" external ports—those that can reach at
      least one other external port of the same room. Any port that is a dead
      end internally can never be part of a path traversing through the room.
      In both the example and the full input, this pruning keeps the number of
      active boundary ports per room tiny (at most 4 at every level, instead of
      growing as 4 * K^d), allowing exact all-pairs shortest paths between
      active boundary ports to be computed via Dijkstra's algorithm at each
      level in milliseconds.
    - Finally, at level 9, the answer is the minimum distance in room 'T' from
      any active West ('W') port to any active East ('E') port.
    """
    rooms: RoomsMap = input
    size = len(next(iter(rooms.values()))[0])
    graphs = _build_level0_graphs(rooms, size)

    expansions = 8
    for d in range(1, expansions + 2):
        stride = size ** (d - 1)
        graphs = _expand_level(rooms, graphs, size, stride)

    t_graph = graphs["T"]
    min_steps = min(
        dist
        for p1, targets in t_graph.items()
        if p1[0] == "W"
        for p2, dist in targets.items()
        if p2[0] == "E"
    )
    print(min_steps)


def part2(input: PuzzleInput) -> None:
    pass
