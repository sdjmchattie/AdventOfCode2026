from collections import deque
from collections.abc import Generator, Iterable
from functools import reduce
from heapq import heappop, heappush
from itertools import groupby

from lib.grid2d import Grid2D

PuzzleInput = Iterable[Grid2D[str]]


def prepare_input(file_content: list[str]) -> PuzzleInput:
    regions = (list(g) for k, g in groupby(file_content, key=lambda x: x != "") if k)
    return (Grid2D.from_data(region) for region in regions)


def _find_in_row(
    find: str, row: int, region: Grid2D[str]
) -> Generator[tuple[int, int]]:
    for x in range(region.width):
        if region[x, row] == find:
            yield (x, row)


def _precompute_distances(
    goal: tuple[int, int], region: Grid2D[str]
) -> dict[tuple[int, int], int]:
    dists = {goal: 0}
    queue = deque([goal])

    while queue:
        x, y = queue.popleft()
        next_dist = dists[(x, y)] + 1

        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if region[nx, ny] != "#" and (nx, ny) not in dists:
                dists[(nx, ny)] = next_dist
                queue.append((nx, ny))

    return dists


def _shortest_path(
    starts: tuple[tuple[int, int], ...],
    goals: tuple[tuple[int, int], ...],
    region: Grid2D[str],
) -> int:
    dist_maps = [_precompute_distances(goal, region) for goal in goals]

    def heuristic(positions: tuple[tuple[int, int], ...]) -> int:
        return max(dist_map[pos] for dist_map, pos in zip(dist_maps, positions))

    start_h = heuristic(starts)
    heap = [(start_h, start_h, starts)]
    dists = {starts: 0}

    while heap:
        estimated_total, remaining, current = heappop(heap)
        steps = estimated_total - remaining

        if steps > dists[current]:
            continue

        if current == goals:
            return steps

        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            next_positions = tuple(
                (x, y) if region[x + dx, y + dy] == "#" else (x + dx, y + dy)
                for x, y in current
            )

            if next_positions == current:
                continue

            next_steps = steps + 1
            if next_steps < dists.get(next_positions, 10**9):
                dists[next_positions] = next_steps
                next_remaining = heuristic(next_positions)
                heappush(
                    heap, (next_steps + next_remaining, next_remaining, next_positions)
                )

    return -1


def _region_steps_individual_movements(region: Grid2D[str]) -> int:
    robot_locs = _find_in_row("@", 1, region)
    safety_locs = _find_in_row("S", region.height - 2, region)
    pairs = zip(robot_locs, safety_locs)

    return sum(_shortest_path((pair[0],), (pair[1],), region) for pair in pairs)


def part1(input: PuzzleInput) -> None:
    region_steps = [_region_steps_individual_movements(region) for region in input]
    print(reduce(lambda acc, x: int(acc) * x, region_steps, 1))


def _region_steps_combined_movements(region: Grid2D[str]) -> int:
    robot_locs = _find_in_row("@", 1, region)
    safety_locs = _find_in_row("S", region.height - 2, region)

    return _shortest_path(tuple(robot_locs), tuple(safety_locs), region)


def part2(input: PuzzleInput) -> None:
    region_steps = [_region_steps_combined_movements(region) for region in input]
    print(reduce(lambda acc, x: int(acc) * x, region_steps, 1))
