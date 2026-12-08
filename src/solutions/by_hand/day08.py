from lib.types import PuzzleInput


def prepare_input(file_content: list[str]) -> PuzzleInput:
    return [line.split(": ")[1] for line in file_content]


def part1(input: PuzzleInput) -> None:
    pass_start = int(input[1])
    pass_end = int(input[2]) + pass_start

    step = 0
    key = input[0]
    while len(key) < pass_end:
        append = key[step:2 * step + 1]
        key += append[::-1]
        step += 1

    print(key[pass_start - 1:pass_end - 1])


def part2(input: PuzzleInput) -> None:
    pass
