from collections.abc import Generator, Iterable
from functools import reduce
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


def _shortest_path_single(
    start: tuple[int, int], goal: tuple[int, int], region: Grid2D[str]
) -> int:
    dists = {start: 0}
    targets = {start}

    while targets:
        target = min(targets, key=lambda x: dists[x])
        targets -= {target}
        if target == goal:
            return dists[target]

        for nx, ny in (
            (target[0] + 1, target[1]),
            (target[0] - 1, target[1]),
            (target[0], target[1] + 1),
            (target[0], target[1] - 1),
        ):
            new_target = (nx, ny)
            if (
                region[nx, ny] != "#"
                and dists.get(new_target, 10**9) > dists[target] + 1
            ):
                dists[new_target] = dists[target] + 1
                targets.add(new_target)

    return -1


def _region_steps_individual_movements(region: Grid2D[str]) -> int:
    robot_locs = _find_in_row("@", 1, region)
    safety_locs = _find_in_row("S", region.height - 2, region)
    pairs = zip(robot_locs, safety_locs)

    return sum(_shortest_path_single(pair[0], pair[1], region) for pair in pairs)


def part1(input: PuzzleInput) -> None:
    region_steps = [_region_steps_individual_movements(region) for region in input]
    print(reduce(lambda acc, x: int(acc) * x, region_steps, 1))


def _shortest_path_grouped(
    starts: tuple[tuple[int, int], ...], goals: tuple[tuple[int, int], ...], region: Grid2D[str]
) -> int:
    dists = {starts: 0}
    targets = {starts}

    while targets:
        target = min(targets, key=lambda x: dists[x])
        targets -= {target}
        if target == goals:
            return dists[target]

        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            new_target = []
            for x, y in target:
                nx = x + dx
                ny = y + dy
                if region[nx, ny] == "#":
                    new_target.append((x, y))
                else:
                    new_target.append((nx, ny))

            tuple_target = tuple(new_target)

            if dists.get(tuple_target, 10**9) > dists[target] + 1:
                dists[tuple_target] = dists[target] + 1
                targets.add(tuple_target)

    return -1


def _region_steps_combined_movements(region: Grid2D[str]) -> int:
    robot_locs = _find_in_row("@", 1, region)
    safety_locs = _find_in_row("S", region.height - 2, region)

    return _shortest_path_grouped(tuple(robot_locs), tuple(safety_locs), region)


def part2(input: PuzzleInput) -> None:
    region_steps = [_region_steps_combined_movements(region) for region in input]
    print(reduce(lambda acc, x: int(acc) * x, region_steps, 1))
