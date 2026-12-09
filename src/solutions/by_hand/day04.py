from functools import reduce

from lib.types import PuzzleInput


def prepare_input(file_content: list[str]) -> PuzzleInput:
    return file_content


def _pattern_satisfied_by_seq_length(seq_length: int, pattern: str) -> bool:
    chr_map = [""] * seq_length
    for i, chr in enumerate(pattern):
        if chr == "?":
            continue

        rep_pos = i % seq_length
        if chr_map[rep_pos] not in ["", chr]:
            return False

        chr_map[rep_pos] = chr

    return True


def _required_instructions(pattern: str) -> int:
    seq_length_validity = [
        _pattern_satisfied_by_seq_length(l, pattern) for l in range(1, len(pattern) + 1)
    ]
    return next(i + 1 for i, v in enumerate(seq_length_validity) if v is True)


def part1(input: PuzzleInput) -> None:
    print(reduce(lambda acc, val: _required_instructions(val) + int(acc), input, 0))


def part2(input: PuzzleInput) -> None:
    big_pattern = "".join(input)
    print(_required_instructions(big_pattern))
