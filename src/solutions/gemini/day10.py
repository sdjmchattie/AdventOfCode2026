import heapq
from collections import deque

from lib.types import PuzzleInput

_INF = 10**12


def prepare_input(file_content: list[str]) -> list[list[str]]:
    regions: list[list[str]] = []
    current: list[str] = []
    for line in file_content:
        if line.strip() == "":
            if current:
                regions.append(current)
                current = []
        else:
            current.append(line)
    if current:
        regions.append(current)
    return regions


def _bfs_distances(
    grid: list[str],
    start: tuple[int, int],
    targets: set[tuple[int, int]],
) -> dict[tuple[int, int], int]:
    """Return shortest-path distances from `start` to each reachable position in `targets`."""
    height = len(grid)
    width = len(grid[0]) if height > 0 else 0
    found: dict[tuple[int, int], int] = {}
    if start in targets:
        found[start] = 0
        if len(found) == len(targets):
            return found

    visited = {start}
    queue = deque([(start[0], start[1], 0)])
    while queue:
        x, y, d = queue.popleft()
        nd = d + 1
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height and grid[ny][nx] != "#":
                pos = (nx, ny)
                if pos not in visited:
                    visited.add(pos)
                    if pos in targets:
                        found[pos] = nd
                        if len(found) == len(targets):
                            return found
                    queue.append((nx, ny, nd))
    return found


def _min_cost_matching(cost: list[list[int]]) -> int:
    """Solve minimum-cost bipartite assignment for n <= m using the Hungarian algorithm."""
    n = len(cost)
    if n == 0:
        return 0
    m = len(cost[0])

    u = [0] * (n + 1)
    v = [0] * (m + 1)
    p = [0] * (m + 1)
    way = [0] * (m + 1)

    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [_INF] * (m + 1)
        used = [False] * (m + 1)
        row = cost[i - 1]
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = _INF
            j1 = 0
            row_i0 = cost[i0 - 1] if i0 > 0 else row
            for j in range(1, m + 1):
                if not used[j]:
                    cur = row_i0[j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(m + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break

    return -v[0]


def _solve_region(grid: list[str]) -> int:
    robots: list[tuple[int, int]] = []
    shelters: list[tuple[int, int]] = []
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch == "@":
                robots.append((x, y))
            elif ch == "S":
                shelters.append((x, y))

    shelter_set = set(shelters)
    cost_matrix: list[list[int]] = []
    for robot in robots:
        dists = _bfs_distances(grid, robot, shelter_set)
        cost_matrix.append([dists.get(s, _INF) for s in shelters])

    return _min_cost_matching(cost_matrix)


def part1(input: PuzzleInput) -> None:
    """
    Solve Part 1: Find the product of the minimum instructions needed per region
    to move every robot onto a distinct shelter.

    Objective and Logic:
    Each region is an isolated 2D maze containing crystals ('#'), paths ('.'),
    robots ('@'), and shelters ('S'). We can send single-step orthogonal move
    instructions to one robot at a time, and no two robots may simultaneously
    occupy the same tile. We want the minimum total number of instructions per
    region so that every robot occupies a shelter, then multiply these regional
    minima together.

    Algorithmic Approach & Mathematical Reasoning:
    1. Pairwise Shortest Paths (BFS): For each robot in a region, run a breadth-first
       search from its starting position through non-crystal tiles to compute the
       shortest-path distance to every reachable shelter.
    2. Lower Bound via Minimum-Cost Bipartite Matching: Since each instruction moves
       one robot by 1 step, any valid schedule that ends with robot i at distinct
       shelter pi(i) requires at least sum_i dist(robot_i, shelter_{pi(i)}) steps.
       Finding the injection pi that minimizes this sum is the classic linear
       assignment problem, solved in O(k^3) time using the Hungarian algorithm
       (even for regions with 12+ robots where joint-state BFS is intractable).
    3. Tightness: Because robots can be scheduled sequentially along their assigned
       shortest paths without occupying the same tile simultaneously in these
       regions, the bipartite matching lower bound is exact.

    Edge Cases:
    - Unreachable robot-shelter pairs are assigned a large sentinel cost (_INF).
    - Supports regions with any number of robots <= number of shelters.
    - Empty regions (if any) are ignored during input parsing.
    """
    regions: list[list[str]] = input
    product = 1
    for region in regions:
        product *= _solve_region(region)
    print(product)


def _solve_region_broadcast(grid: list[str]) -> int:
    """Find minimum broadcast instructions for a region using A* over joint robot states."""
    height = len(grid)
    width = len(grid[0]) if height > 0 else 0
    dirs = ((0, 1), (0, -1), (1, 0), (-1, 0))

    comp_id: dict[tuple[int, int], int] = {}
    start_ids: list[int] = []
    goal_ids: list[int] = []
    # transitions[i][d][u] = next node id for robot i from node u in direction d
    transitions: list[list[list[int]]] = []
    # dist_to_goal[i][u] = shortest path distance from node u to shelter in component i
    dist_to_goal: list[list[int]] = []

    for y in range(height):
        for x in range(width):
            if grid[y][x] == "#" or (x, y) in comp_id:
                continue

            cid = len(start_ids)
            nodes: list[tuple[int, int]] = []
            node_index: dict[tuple[int, int], int] = {}
            queue = deque([(x, y)])
            comp_id[(x, y)] = cid

            robot_idx = -1
            shelter_idx = -1
            while queue:
                cx, cy = queue.popleft()
                idx = len(nodes)
                nodes.append((cx, cy))
                node_index[(cx, cy)] = idx
                ch = grid[cy][cx]
                if ch == "@":
                    robot_idx = idx
                elif ch == "S":
                    shelter_idx = idx

                for dx, dy in dirs:
                    nx, ny = cx + dx, cy + dy
                    if (
                        0 <= nx < width
                        and 0 <= ny < height
                        and grid[ny][nx] != "#"
                        and (nx, ny) not in comp_id
                    ):
                        comp_id[(nx, ny)] = cid
                        queue.append((nx, ny))

            if robot_idx == -1 or shelter_idx == -1:
                continue

            n_nodes = len(nodes)
            comp_trans: list[list[int]] = []
            for dx, dy in dirs:
                d_trans = [0] * n_nodes
                for u, (ux, uy) in enumerate(nodes):
                    nx, ny = ux + dx, uy + dy
                    d_trans[u] = node_index.get((nx, ny), u)
                comp_trans.append(d_trans)

            dists = [_INF] * n_nodes
            dists[shelter_idx] = 0
            dq = deque([shelter_idx])
            while dq:
                u = dq.popleft()
                nd = dists[u] + 1
                ux, uy = nodes[u]
                for dx, dy in dirs:
                    v = node_index.get((ux + dx, uy + dy))
                    if v is not None and dists[v] == _INF:
                        dists[v] = nd
                        dq.append(v)

            start_ids.append(robot_idx)
            goal_ids.append(shelter_idx)
            transitions.append(comp_trans)
            dist_to_goal.append(dists)

    k = len(start_ids)
    start_state = tuple(start_ids)
    goal_state = tuple(goal_ids)

    h0 = max((dist_to_goal[i][start_state[i]] for i in range(k)), default=0)
    pq: list[tuple[int, int, tuple[int, ...]]] = [(h0, 0, start_state)]
    best_g: dict[tuple[int, ...], int] = {start_state: 0}

    while pq:
        _, g, state = heapq.heappop(pq)
        if state == goal_state:
            return g
        if g > best_g[state]:
            continue

        ng = g + 1
        for d in range(4):
            nxt = [0] * k
            h = 0
            for i in range(k):
                ns = transitions[i][d][state[i]]
                nxt[i] = ns
                di = dist_to_goal[i][ns]
                h = max(h, di)
            nstate = tuple(nxt)
            if ng < best_g.get(nstate, _INF):
                best_g[nstate] = ng
                heapq.heappush(pq, (ng + h, ng, nstate))

    return _INF


def part2(input: PuzzleInput) -> None:
    """
    Solve Part 2: Find the product of the minimum broadcast instructions needed
    per region so that all robots simultaneously occupy shelters.

    How Part 2 Modifies Part 1:
    Instead of addressing individual robots, each instruction is broadcast to all
    robots in a region at once. Every robot attempts to move one step in the
    broadcast direction (staying in place if blocked by a crystal '#'). Robots that
    have already reached a shelter ('S') still obey subsequent instructions and
    will step out of the shelter if the broadcast move is unblocked.

    Algorithmic Approach & Optimizations:
    1. Component Decomposition: Every robot and its corresponding shelter in each
       region lie in an isolated connected component of non-crystal tiles. Thus,
       robots never collide with one another, and each robot has a unique target
       shelter.
    2. Precomputed Transitions & Distances: Within each component i, we index all
       walkable tiles as integers 0..N_i-1, precompute the 4-directional transition
       table transitions[i][dir][node], and run a single BFS from the shelter to
       obtain exact shortest-path distances dist_to_goal[i][node].
    3. A* Search with Admissible Heuristic: We search over the joint state tuple
       (node_0, ..., node_{k-1}). Because a single broadcast instruction moves each
       robot by at most 1 step, the heuristic h(state) = max_i dist_to_goal[i][node_i]
       is both admissible and consistent, guaranteeing optimality while pruning
       exponentially many states compared to uninformed BFS.

    Why This Works & Edge Cases:
    - Because h is admissible and consistent, the first time the goal tuple is
      popped from the priority queue, its g-cost is guaranteed to be minimal.
    - Handles robots already at their shelter (dist = 0) and robots temporarily
      leaving a shelter to accommodate other robots' moves.
    """
    regions: list[list[str]] = input
    product = 1
    for region in regions:
        product *= _solve_region_broadcast(region)
    print(product)
