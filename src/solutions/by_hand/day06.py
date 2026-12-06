from collections import defaultdict, deque
from functools import reduce
from itertools import product

from lib.types import PuzzleInput


def prepare_input(file_content: list[str]) -> PuzzleInput:
    paths = defaultdict(list)
    for line in file_content:
        src, dests = line.split("-")
        dest_list = dests.split(",")
        for dest in dest_list:
            paths[src].append(dest)
            paths[dest].append(src)

    return paths


def _reachable_after(start: str, dist: int, paths: dict[str, list[str]]) -> list[str]:
    seen = set()
    next = {start}
    for step in range(dist):
        queue = deque(next)
        next = set()
        while queue:
            src = queue.popleft()
            seen.add(src)
            for dest in paths[src]:
                if dest in seen:
                    continue
                next.add(dest)

    return next


def part1(input: PuzzleInput) -> None:
    n = int(len(input) ** 0.5)
    corners = [f for f, t in input.items() if len(t) == 2]
    reachable = [_reachable_after(corner, n - 1, input) for corner in corners]

    print(next(iter(reduce(lambda acc, new: acc & new, reachable, set(input.keys())))))


def _distance_between(start: str, end: str, paths: dict[str, list[str]]) -> int:
    seen = set()
    next = {start}
    dist = 0
    while next:
        queue = deque(next)
        next = set()
        dist += 1
        while queue:
            src = queue.popleft()
            seen.add(src)
            for dest in paths[src]:
                if dest in seen:
                    continue
                next.add(dest)

                if dest == end:
                    return dist

    raise ValueError("End light cannot be reached from start light.")


def _coords_after(x: int, y: int, dist: int) -> set[tuple[int]]:
    coords = set()
    for dx in range(dist + 1):
        dy = dist - dx
        xs = {x - dx, x + dx}
        ys = {y - dy, y + dy}
        coords = coords | set(product(xs, ys))

    return coords


def part2(input: PuzzleInput) -> None:
    min_x = 20
    max_x = 60
    min_y = 26
    max_y = 66

    from_1 = _coords_after(47, 30, _distance_between("1", "2026", input))
    from_2 = _coords_after(29, 59, _distance_between("2", "2026", input))
    from_3 = _coords_after(56, 35, _distance_between("3", "2026", input))
    from_1461 = _coords_after(40, 46, _distance_between("1461", "2026", input))
    common = from_1 & from_2 & from_3 & from_1461

    print(common)
