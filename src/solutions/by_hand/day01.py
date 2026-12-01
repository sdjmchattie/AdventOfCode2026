from math import prod

from collections import defaultdict
from lib.types import PuzzleInput


def prepare_input(file_content: list[str]) -> PuzzleInput:
    return file_content


def sorted_counts(input: PuzzleInput) -> List[Tuple[int, int]]:
    counts = defaultdict(int)
    for line in input:
        counts[int(line)] += 1
    return sorted(counts.items(), key=lambda x: x[1])


def part1(input: PuzzleInput) -> None:
    print(prod([x[0] for x in sorted_counts(input)[-3:]]))


def part2(input: PuzzleInput) -> None:
    print(prod([x[0] for x in sorted_counts(input)[:3]]))
