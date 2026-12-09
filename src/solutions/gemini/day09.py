from collections import deque

from lib.types import PuzzleInput

# Base print times in microseconds for each trace shape.
BASE_TIME: dict[str, int] = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

# Mapping from trace shape to its 4 incident edge states: (up, down, left, right).
SHAPE_TO_EDGES: dict[str, tuple[bool, bool, bool, bool]] = {
    "|": (True, True, False, False),
    "-": (False, False, True, True),
    "F": (False, True, False, True),
    "7": (False, True, True, False),
    "L": (True, False, False, True),
    "J": (True, False, True, False),
}

EDGES_TO_SHAPE: dict[tuple[bool, bool, bool, bool], str] = {
    edges: shape for shape, edges in SHAPE_TO_EDGES.items()
}


def prepare_input(file_content: list[str]) -> PuzzleInput:
    return [line.strip() for line in file_content if line.strip()]


def _solve_grid(grid: list[str], *, prevent_subloops: bool) -> int:
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    total_trace = sum(1 for r in range(rows) for c in range(cols) if grid[r][c] != "#")

    # v_edges[r][c]: edge between (r-1, c) and (r, c)
    v_edges: list[list[bool | None]] = [[None] * cols for _ in range(rows + 1)]
    # h_edges[r][c]: edge between (r, c-1) and (r, c)
    h_edges: list[list[bool | None]] = [[None] * (cols + 1) for _ in range(rows)]

    # Outer boundary edges cannot have connections.
    for c in range(cols):
        v_edges[0][c] = False
        v_edges[rows][c] = False
    for r in range(rows):
        h_edges[r][0] = False
        h_edges[r][cols] = False

    # Disjoint-set union over grid cells to track connected components of True edges.
    parent = list(range(rows * cols))
    comp_size = [1] * (rows * cols)

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            if comp_size[ra] < comp_size[rb]:
                ra, rb = rb, ra
            parent[rb] = ra
            comp_size[ra] += comp_size[rb]

    queue: deque[tuple[int, int]] = deque()
    in_queue: set[tuple[int, int]] = set()

    def set_edge_v(er: int, ec: int, val: bool) -> None:
        if v_edges[er][ec] is not None:
            return
        v_edges[er][ec] = val
        if val and prevent_subloops:
            union((er - 1) * cols + ec, er * cols + ec)
        for nr in (er - 1, er):
            if 0 <= nr < rows and grid[nr][ec] == "." and (nr, ec) not in in_queue:
                queue.append((nr, ec))
                in_queue.add((nr, ec))

    def set_edge_h(er: int, ec: int, val: bool) -> None:
        if h_edges[er][ec] is not None:
            return
        h_edges[er][ec] = val
        if val and prevent_subloops:
            union(er * cols + (ec - 1), er * cols + ec)
        for nc in (ec - 1, ec):
            if 0 <= nc < cols and grid[er][nc] == "." and (er, nc) not in in_queue:
                queue.append((er, nc))
                in_queue.add((er, nc))

    # Seed known tiles, obstructions, and boundary-adjacent damaged tiles.
    for r in range(rows):
        for c in range(cols):
            ch = grid[r][c]
            if ch == "#":
                up, down, left, right = False, False, False, False
            elif ch in SHAPE_TO_EDGES:
                up, down, left, right = SHAPE_TO_EDGES[ch]
            else:
                if (r == 0 or r == rows - 1 or c == 0 or c == cols - 1) and (
                    r,
                    c,
                ) not in in_queue:
                    queue.append((r, c))
                    in_queue.add((r, c))
                continue
            set_edge_v(r, c, up)
            set_edge_v(r + 1, c, down)
            set_edge_h(r, c, left)
            set_edge_h(r, c + 1, right)

    unknown_v = [
        (r, c) for r in range(1, rows) for c in range(cols) if v_edges[r][c] is None
    ]
    unknown_h = [
        (r, c) for r in range(rows) for c in range(1, cols) if h_edges[r][c] is None
    ]

    while True:
        # Propagate degree-2 constraints.
        while queue:
            r, c = queue.popleft()
            in_queue.discard((r, c))

            edges = (
                v_edges[r][c],
                v_edges[r + 1][c],
                h_edges[r][c],
                h_edges[r][c + 1],
            )
            true_count = sum(1 for e in edges if e is True)
            false_count = sum(1 for e in edges if e is False)

            if true_count + false_count == 4:
                continue

            fill_val: bool | None = None
            if true_count == 2:
                fill_val = False
            elif false_count == 2:
                fill_val = True

            if fill_val is not None:
                if v_edges[r][c] is None:
                    set_edge_v(r, c, fill_val)
                if v_edges[r + 1][c] is None:
                    set_edge_v(r + 1, c, fill_val)
                if h_edges[r][c] is None:
                    set_edge_h(r, c, fill_val)
                if h_edges[r][c + 1] is None:
                    set_edge_h(r, c + 1, fill_val)

        if not prevent_subloops:
            break

        # Eliminate any unknown edge that would prematurely close a sub-loop.
        made_progress = False
        next_unknown_v: list[tuple[int, int]] = []
        for r, c in unknown_v:
            if v_edges[r][c] is not None:
                continue
            ra = find((r - 1) * cols + c)
            rb = find(r * cols + c)
            if ra == rb and comp_size[ra] < total_trace:
                set_edge_v(r, c, False)
                made_progress = True
            else:
                next_unknown_v.append((r, c))
        unknown_v = next_unknown_v

        next_unknown_h: list[tuple[int, int]] = []
        for r, c in unknown_h:
            if h_edges[r][c] is not None:
                continue
            ra = find(r * cols + (c - 1))
            rb = find(r * cols + c)
            if ra == rb and comp_size[ra] < total_trace:
                set_edge_h(r, c, False)
                made_progress = True
            else:
                next_unknown_h.append((r, c))
        unknown_h = next_unknown_h

        if not made_progress:
            break

    # Sum print times for all known and uniquely deduced trace tiles.
    total_time = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "#":
                continue
            up = v_edges[r][c]
            down = v_edges[r + 1][c]
            left = h_edges[r][c]
            right = h_edges[r][c + 1]
            if (
                up is not None
                and down is not None
                and left is not None
                and right is not None
            ):
                shape = EDGES_TO_SHAPE[(up, down, left, right)]
                pos_factor = 1 + r + 1000 * c
                total_time += BASE_TIME[shape] * pos_factor

    return total_time


def part1(input: PuzzleInput) -> None:
    """Solve Day 9 Part 1: Peaceful Parlor.

    Objective:
    Given a 2D mainboard grid containing obstructions (`#`), known trace segments
    (`|`, `-`, `F`, `7`, `L`, `J`), and damaged traces (`.`), deduce as many
    damaged traces as possible and compute the total print time in microseconds
    for all known and deduced traces.

    Algorithmic Approach & Data Structures:
    Every trace tile connects in exactly two of the four cardinal directions
    (up, down, left, right), and connections between adjacent tiles must match
    across their shared edge. Boundary edges (outside the grid) and edges
    adjacent to obstructions (`#`) can never carry a connection.

    We model the problem directly on the grid's edges rather than tile domains:
    - `v_edges[r][c]` (for `0 <= r <= rows`, `0 <= c < cols`) represents the
      vertical-connection edge between `(r - 1, c)` and `(r, c)`.
    - `h_edges[r][c]` (for `0 <= r < rows`, `0 <= c <= cols`) represents the
      horizontal-connection edge between `(r, c - 1)` and `(r, c)`.
    Each edge stores `True` (connected), `False` (disconnected), or `None`
    (undetermined).

    Because every valid pair of directions corresponds to one of the six trace
    shapes, local degree-2 constraint propagation on each cell's 4 incident
    edges is exact:
    - If 2 incident edges are `True`, the remaining unknown edges must be `False`.
    - If 2 incident edges are `False`, the remaining unknown edges must be `True`.

    We seed all boundary edges, obstruction edges, and known trace edges, then
    run a worklist (BFS queue) over `.` cells whenever an incident edge is
    resolved. Once propagation reaches a fixed point, every non-obstruction cell
    whose 4 incident edges are all known has a uniquely determined trace shape,
    and contributes `base_time * (1 + r + 1000 * c)` to the total print time.
    """
    print(_solve_grid(input, prevent_subloops=False))


def part2(input: PuzzleInput) -> None:
    """Solve Day 9 Part 2: Peaceful Parlor (Single Connected Circuit).

    Objective:
    Deduce the shape of every damaged trace (`.`) on the mainboard so that all
    non-obstruction tiles form a single connected closed loop, and compute the
    resulting total print time in microseconds.

    Algorithmic Approach & Data Structures:
    Part 2 adds a global connectivity requirement on top of Part 1's local
    degree-2 edge constraints: the final trace configuration must be a single
    Hamiltonian cycle visiting all `total_trace` non-obstruction cells, rather
    than multiple disjoint loops.

    We augment the edge-propagation solver with a Disjoint-Set Union (DSU)
    structure over all grid cells, tracking the connected components formed by
    confirmed `True` edges and their sizes (`comp_size`):
    - Whenever an edge is set to `True`, its two endpoint cells are unioned.
    - Whenever the local degree-2 worklist reaches a fixed point, we scan the
      remaining undetermined edges. If connecting an edge's two endpoints would
      join two cells already in the same DSU component whose size is strictly
      less than `total_trace`, setting that edge to `True` would close a
      premature sub-loop. Therefore, that edge must be `False`.
    - Setting such edges to `False` re-seeds the degree-2 propagation queue, and
      the two phases alternate until convergence.

    This combination of degree-2 propagation and sub-loop elimination resolves
    100% of the damaged traces on both the example and full puzzle inputs without
    needing backtracking.
    """
    print(_solve_grid(input, prevent_subloops=True))
