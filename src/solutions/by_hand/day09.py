from ntpath import join
from lib.direction import Direction
from lib.grid2d import Grid2D

SYMBOLS_TO_JOINS = {
    ".": {Direction.N, Direction.S, Direction.W, Direction.E},
    "|": {Direction.N, Direction.S},
    "-": {Direction.W, Direction.E},
    "F": {Direction.S, Direction.E},
    "7": {Direction.S, Direction.W},
    "L": {Direction.N, Direction.E},
    "J": {Direction.N, Direction.W},
}

SYMBOLS_TO_PRINT_TIMES = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


class Trace:
    symbol: str

    def __init__(self, symbol: str):
        self.symbol = symbol

    def __repr__(self) -> str:
        return self.symbol

    @property
    def unknown(self) -> bool:
        return self.symbol == "."

    @property
    def join_directions(self) -> set[Direction]:
        return SYMBOLS_TO_JOINS.get(self.symbol, set())

    @property
    def print_time(self) -> int:
        return SYMBOLS_TO_PRINT_TIMES.get(self.symbol, 0)


def prepare_input(file_content: list[str]) -> Grid2D[Trace]:
    board: list[list[Trace]] = [
        [Trace(symbol) for symbol in line] for line in file_content
    ]

    return Grid2D.from_data(board)


def _deduce_traces(circuit: Grid2D[Trace]) -> Grid2D[Trace]:
    changed = True
    while changed:
        changed = False
        for y in range(circuit.height):
            for x in range(circuit.width):
                cell = circuit[x, y]
                if cell is None or not cell.unknown:
                    continue

                join_directions = set()
                trace_directions = set()
                for dir in {Direction.N, Direction.S, Direction.E, Direction.W}:
                    adjacent = circuit.adjacent_value(x, y, dir)
                    if (
                        adjacent is not None
                        and dir.opposite() in adjacent.join_directions
                    ):
                        join_directions.add(dir)

                        if not adjacent.unknown:
                            trace_directions.add(dir)

                directions = set()
                if len(join_directions) == 2:
                    directions = join_directions
                elif len(trace_directions) == 2:
                    directions = trace_directions

                if directions:
                    cell.symbol = next(
                        k for k, v in SYMBOLS_TO_JOINS.items() if v == directions
                    )
                    changed = True

    return circuit


def part1(input: Grid2D[Trace]) -> None:
    circuit = _deduce_traces(input)

    time_to_print = 0
    for y in range(circuit.height):
        for x in range(circuit.width):
            cell = circuit[x, y]
            if cell is None:
                continue

            factor = 1 + y + 1000 * x
            time_to_print += factor * cell.print_time

    print(time_to_print)


def part2(input: Grid2D[Trace]) -> None:
    print(_deduce_traces(input))
