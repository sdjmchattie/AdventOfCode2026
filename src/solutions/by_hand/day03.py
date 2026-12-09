from lib.grid2d import Grid2D
from lib.types import PuzzleInput


def prepare_input(file_content: list[list[str]]) -> PuzzleInput:
    return Grid2D.from_data(file_content)


def part1(input: PuzzleInput) -> None:
    square_count = 0

    for x in range(input.width - 1):
        for y in range(input.height - 1):
            cell = input[x, y]
            if cell != "#":
                continue

            max_right = input.width - x
            max_down = input.width - y
            max_size = min(max_right, max_down)

            for d in range(1, max_size):
                right = input[x + d, y]
                down = input[x, y + d]
                diag = input[x + d, y + d]
                if right == "#" and down == "#" and diag == "#":
                    square_count += 1

    print(square_count)


def part2(input: PuzzleInput) -> None:
    square_count = 0

    for x in range(input.width - 1):
        for y in range(input.height - 1):
            cell = input[x, y]
            if cell != "#":
                continue

            max_size = min(input.width, input.height)

            for d1 in range(1, max_size):
                for d2 in range(max_size):
                    try:
                        if (
                            input[x + d1, y + d2] == "#"
                            and input[x + d1 - d2, y + d1 + d2] == "#"
                            and input[x - d2, y + d1] == "#"
                        ):
                            square_count += 1
                    except IndexError:
                        continue

    print(square_count)
