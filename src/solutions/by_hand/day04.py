import re
from functools import reduce

from lib.types import PuzzleInput


def prepare_input(file_content: list[str]) -> PuzzleInput:
    return file_content


def _value_from_index(digits, index) -> str:
    value = []
    final = False

    while not final:
        index, digit_index = divmod(index, len(digits))
        value.append(digits[digit_index])
        final = index == 0
        index -= 1

    return "".join(value)


def _sequence_matches_pattern(sequence: str, pattern: re.Pattern) -> bool:
    repeats = len(pattern.pattern) // len(sequence) + 2
    repeated_sequence = sequence * repeats
    return bool(pattern.match(repeated_sequence))


def _instruction_count(pattern: str) -> int:
    char_seqs = [ch for ch in pattern.split("?") if len(ch) > 0]
    uniq_chars = list(set("".join(char_seqs)))
    n_chars = len(uniq_chars)

    if n_chars < 2:
        return 1

    re_pattern = re.compile(pattern.replace("?", "."))
    combos = sum(n_chars**k for k in range(1, len(pattern) + 1))
    for index in range(combos):
        sequence = _value_from_index(uniq_chars, index)
        if _sequence_matches_pattern(sequence, re_pattern):
            return len(sequence)


def part1(input: PuzzleInput) -> None:
    print(reduce(lambda acc, val: _instruction_count(val) + acc, input, 0))


def part2(input: PuzzleInput) -> None:
    pass
