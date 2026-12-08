from lib.types import PuzzleInput


def prepare_input(file_content: list[str]) -> PuzzleInput:
    return [line.split(": ")[1] for line in file_content]


def _create_key(seed: str, min_length: str) -> str:
    step = 0
    key = seed
    while len(key) < min_length:
        append = key[step : 2 * step + 1]
        key += append[::-1]
        step += 1

    return key


def part1(input: PuzzleInput) -> None:
    start = int(input[1])
    end = int(input[2]) + start
    key = _create_key(input[0], end)

    print(key[start - 1 : end - 1])


def part2(input: PuzzleInput) -> None:
    start = int(input[1]) + 10**14
    end = int(input[2]) + start
    initial_key = input[0]

    pos = len(initial_key)
    step = 0
    while pos < end:
        last = ((pos, pos + step + 1), (2 * step + 1, step))
        step += 1
        pos += step

    key_start = last[1][0] - start + last[0][0]
    key_end = key_start - int(input[2])

    key = _create_key(initial_key, last[1][0])
    print(key[key_start:key_end:-1])
