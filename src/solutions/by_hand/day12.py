import heapq
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass
from itertools import count

from lib.direction import ORTHOGONAL_DIRS, Direction
from lib.grid2d import Grid2D


@dataclass
class Room:
    name: str
    recursive: Grid2D[str]
    direct: Grid2D[str]


PuzzleInput = dict[str, Room]
RoomRoutes = dict[tuple[Direction, Direction], int]
Connections = dict[str, RoomRoutes]


def _read_grid_block(lines: list[str], start: int) -> tuple[Grid2D[str], int]:
    """Skip blank lines starting at `start` and parse the next contiguous grid block."""
    i = start
    while i < len(lines) and not lines[i].strip():
        i += 1

    grid_lines: list[str] = []
    while i < len(lines) and lines[i].strip():
        grid_lines.append(lines[i])
        i += 1

    if not grid_lines:
        raise ValueError(f"Expected grid block at line {start + 1}")

    return Grid2D.from_data(grid_lines), i


def prepare_input(file_content: list[str]) -> PuzzleInput:
    rooms: PuzzleInput = {}
    i = 0
    while i < len(file_content):
        line = file_content[i].strip()
        if not line:
            i += 1
            continue

        if not (line.startswith('Room "') and line.endswith('":')):
            raise ValueError(f"Unexpected line {i + 1}: {line!r}")

        name = line.removeprefix('Room "').removesuffix('":')
        recursive, i = _read_grid_block(file_content, i + 1)
        direct, i = _read_grid_block(file_content, i)
        rooms[name] = Room(name=name, recursive=recursive, direct=direct)

    return rooms


def _entry_coords(grid: Grid2D[str]) -> dict[Direction, tuple[int, int]]:
    """Return the N, E, S, W border entry coordinates for a room grid."""
    cx = grid.width // 2
    cy = grid.height // 2
    return {
        Direction.N: (cx, 0),
        Direction.E: (grid.width - 1, cy),
        Direction.S: (cx, grid.height - 1),
        Direction.W: (0, cy),
    }


def _shortest_routes_from(
    grid: Grid2D[str],
    start: tuple[int, int],
    targets: dict[tuple[int, int], Direction],
) -> dict[Direction, int]:
    """BFS shortest path lengths from `start` to all reachable entry `targets`."""
    if grid[start] != ".":
        return {}

    routes: dict[Direction, int] = {}
    visited = {start}
    queue = deque([(start, 0)])

    while queue:
        (x, y), dist = queue.popleft()
        for direction in ORTHOGONAL_DIRS:
            nx, ny = direction.move(x, y)
            nxt = (nx, ny)
            if nxt in visited:
                continue
            try:
                cell = grid[nx, ny]
            except IndexError:
                continue
            if cell != ".":
                continue

            visited.add(nxt)
            next_dist = dist + 1
            if nxt in targets:
                routes[targets[nxt]] = next_dist
            queue.append((nxt, next_dist))

    return routes


def _collect_connections[S](
    rooms: PuzzleInput,
    get_grid: Callable[[Room], Grid2D[str]],
    make_entries: Callable[[Grid2D[str]], dict[Direction, S]],
    find_routes: Callable[[Grid2D[str], S, dict[S, Direction]], dict[Direction, int]],
) -> Connections:
    """Compute N/E/S/W shortest-path connection maps for every room."""
    connections: Connections = {}
    for room in rooms.values():
        grid = get_grid(room)
        entries = make_entries(grid)
        state_to_dir = {state: direction for direction, state in entries.items()}
        connections[room.name] = {
            (src_dir, dst_dir): length
            for src_dir, start in entries.items()
            for dst_dir, length in find_routes(grid, start, state_to_dir).items()
        }
    return connections


def find_direct_connections(rooms: PuzzleInput) -> Connections:
    """Find all possible N/E/S/W direct-map connections for every room."""
    return _collect_connections(
        rooms,
        lambda room: room.direct,
        _entry_coords,
        _shortest_routes_from,
    )


def _shortest_recursive_routes_from(
    grid: Grid2D[str],
    start: tuple[int, int, Direction],
    targets: dict[tuple[int, int, Direction], Direction],
    tile_connections: Connections,
) -> dict[Direction, int]:
    """Dijkstra shortest path lengths from `start` to all reachable outer exits."""
    distances: dict[tuple[int, int, Direction], int] = {start: 0}
    tie_breaker = count()
    pq: list[tuple[int, int, tuple[int, int, Direction]]] = [
        (0, next(tie_breaker), start)
    ]
    routes: dict[Direction, int] = {}

    def relax(nxt: tuple[int, int, Direction], next_dist: int) -> None:
        if next_dist < distances.get(nxt, float("inf")):
            distances[nxt] = next_dist
            heapq.heappush(pq, (next_dist, next(tie_breaker), nxt))

    while pq:
        dist, _, state = heapq.heappop(pq)
        if dist > distances[state]:
            continue

        if state in targets and state != start:
            routes[targets[state]] = dist

        x, y, edge = state
        tile_name = grid[x, y]
        assert tile_name is not None
        for (in_edge, out_edge), step_cost in tile_connections[tile_name].items():
            if in_edge == edge:
                relax((x, y, out_edge), dist + step_cost)

        nx, ny = edge.move(x, y)
        if 0 <= nx < grid.width and 0 <= ny < grid.height:
            relax((nx, ny, edge.opposite()), dist + 1)

    return routes


def find_recursive_connections(
    rooms: PuzzleInput,
    tile_connections: Connections,
) -> Connections:
    """Find shortest N/E/S/W routes across each room's recursive grid."""
    return _collect_connections(
        rooms,
        lambda room: room.recursive,
        lambda grid: {
            direction: (x, y, direction)
            for direction, (x, y) in _entry_coords(grid).items()
        },
        lambda grid, start, targets: _shortest_recursive_routes_from(
            grid, start, targets, tile_connections
        ),
    )


def part1(input: PuzzleInput) -> None:
    connections = find_direct_connections(input)
    for _ in range(9):
        connections = find_recursive_connections(input, connections)
    print(connections["T"][(Direction.W, Direction.E)])


def part2(input: PuzzleInput) -> None:
    print("There is no part 2!")
