from collections import Counter

from lib.types import PuzzleInput

SEQUENCE = "roygbv"
SEQ_LENGTH = len(SEQUENCE)


def prepare_input(file_content: list[str]) -> PuzzleInput:
    return file_content[0]


def _distance_between(cur_loc: int, next_loc: int) -> int:
    dist_delta = next_loc - cur_loc
    if dist_delta <= 0:
        dist_delta += SEQ_LENGTH
    return dist_delta


def part1(input: PuzzleInput) -> None:
    distance = 0
    cur_loc = 0
    for char in input:
        next_loc = SEQUENCE.index(char)
        distance += _distance_between(cur_loc, next_loc)
        cur_loc = next_loc

    print(distance)


def part2(input: PuzzleInput) -> None:
    counts = Counter(input)
    pref_seq = SEQUENCE[:1] + "".join(reversed(SEQUENCE[1:]))
    distance = 0
    cur_loc = 0
    for char in pref_seq:
        if char not in counts:
            continue
        next_loc = SEQUENCE.index(char)
        distance += _distance_between(cur_loc, next_loc)
        distance += 6 * (counts[char] - 1)
        cur_loc = next_loc

    print(distance)
