from collections import defaultdict, deque
from functools import reduce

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


def part2(input: PuzzleInput) -> None:
    pass
