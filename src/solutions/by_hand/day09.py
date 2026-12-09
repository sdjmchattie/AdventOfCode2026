from enum import Enum, auto

from lib.direction import ORTHOGONAL_DIRS, Direction
from lib.grid2d import Grid2D


class State(Enum):
    UNKNOWN = auto()
    OFF = auto()
    ON = auto()


SYMBOLS_TO_ON_EDGES = {
    "|": (Direction.N, Direction.S),
    "-": (Direction.W, Direction.E),
    "F": (Direction.S, Direction.E),
    "7": (Direction.S, Direction.W),
    "L": (Direction.N, Direction.E),
    "J": (Direction.N, Direction.W),
}

SYMBOLS_TO_OFF_EDGES = {
    "#": tuple(ORTHOGONAL_DIRS),
    "|": (Direction.W, Direction.E),
    "-": (Direction.N, Direction.S),
    "F": (Direction.N, Direction.W),
    "7": (Direction.N, Direction.E),
    "L": (Direction.S, Direction.W),
    "J": (Direction.S, Direction.E),
}

ON_EDGES_TO_PRINT_TIMES = {
    (Direction.N, Direction.S): 2,
    (Direction.W, Direction.E): 3,
    (Direction.S, Direction.E): 5,
    (Direction.S, Direction.W): 7,
    (Direction.N, Direction.E): 11,
    (Direction.N, Direction.W): 13,
}


class Segment:
    def __init__(self, symbol: str):
        self.edges = {
            Direction.N: State.UNKNOWN,
            Direction.E: State.UNKNOWN,
            Direction.S: State.UNKNOWN,
            Direction.W: State.UNKNOWN,
        }

        on_edges = SYMBOLS_TO_ON_EDGES.get(symbol, set())
        for on_edge in on_edges:
            self.edges[on_edge] = State.ON

        off_edges = SYMBOLS_TO_OFF_EDGES.get(symbol, set())
        for off_edge in off_edges:
            self.edges[off_edge] = State.OFF

    def __str__(self):
        if not self.resolved:
            return "."

        on_edges = self.on_edges
        if on_edges == {Direction.N, Direction.S}:
            return "│"
        elif on_edges == {Direction.E, Direction.W}:
            return "─"
        elif on_edges == {Direction.S, Direction.E}:
            return "╭"
        elif on_edges == {Direction.S, Direction.W}:
            return "╮"
        elif on_edges == {Direction.N, Direction.E}:
            return "╰"
        elif on_edges == {Direction.N, Direction.W}:
            return "╯"

        return "●"

    @property
    def resolved(self) -> bool:
        return not any(edge == State.UNKNOWN for edge in self.edges.values())

    @property
    def on_edges(self) -> set[Direction]:
        return {k for k, v in self.edges.items() if v == State.ON}

    @property
    def print_time(self) -> int:
        on_edges = self.on_edges
        if on_edges == {Direction.N, Direction.S}:
            return 2
        elif on_edges == {Direction.E, Direction.W}:
            return 3
        elif on_edges == {Direction.S, Direction.E}:
            return 5
        elif on_edges == {Direction.S, Direction.W}:
            return 7
        elif on_edges == {Direction.N, Direction.E}:
            return 11
        elif on_edges == {Direction.N, Direction.W}:
            return 13

        return 0


def prepare_input(file_content: list[str]) -> Grid2D[Segment]:
    board: list[list[Segment]] = [
        [Segment(symbol) for symbol in line] for line in file_content
    ]
    grid = Grid2D.from_data(board)
    for x in range(grid.width):
        for y in range(grid.height):
            if (segment := grid[x, y]) is None or segment.resolved:
                continue

            if x == 0:
                segment.edges[Direction.W] = State.OFF
            elif x == grid.width - 1:
                segment.edges[Direction.E] = State.OFF

            if y == 0:
                segment.edges[Direction.N] = State.OFF
            elif y == grid.height - 1:
                segment.edges[Direction.S] = State.OFF

            for dir in ORTHOGONAL_DIRS:
                opp = dir.opposite()
                adjacent = grid.adjacent_value(x, y, dir)
                if adjacent and adjacent.edges[opp] != State.UNKNOWN:
                    segment.edges[dir] = adjacent.edges[opp]

    return grid


def _apply_pair_rules(circuit: Grid2D[Segment]) -> bool:
    return_val = False
    changed = True
    while changed:
        changed = False
        for x in range(circuit.width):
            for y in range(circuit.height):
                if (segment := circuit[x, y]) is None or segment.resolved:
                    continue

                for two_state, opp_state in (
                    (State.ON, State.OFF),
                    (State.OFF, State.ON),
                ):
                    two_edges = {d for d, s in segment.edges.items() if s == two_state}
                    if len(two_edges) == 2:
                        for dir in ORTHOGONAL_DIRS - two_edges:
                            segment.edges[dir] = opp_state
                            adjacent = circuit.adjacent_value(x, y, dir)
                            if adjacent:
                                adjacent.edges[dir.opposite()] = opp_state
                        changed = True
                        return_val = True

    return return_val


def _find_loop(circuit: Grid2D[Segment], x: int, y: int) -> set[tuple]:
    processed = set()
    loop = {(x, y)}

    # Return early if this is not an unknown starting location
    if (start := circuit[x, y]) is not None and start.resolved:
        return loop

    while coords := next(iter(loop - processed), None):
        processed.add(coords)
        sx, sy = coords
        if (segment := circuit[sx, sy]) is None:
            continue

        for dir in {k for k, v in segment.edges.items() if v == State.ON}:
            loop.add(dir.move(sx, sy))

    return loop


def _apply_loop_rule(circuit: Grid2D[Segment]) -> bool:
    return_val = False

    # Check for horizontal loop end pairs
    for x in range(circuit.width - 1):
        for y in range(circuit.height):
            if (left := circuit[x, y]) is None or (right := circuit[x + 1, y]) is None:
                continue

            left_loop = _find_loop(circuit, x, y)
            right_loop = _find_loop(circuit, x + 1, y)
            if len(left_loop) > 1 and left_loop == right_loop:
                left.edges[Direction.E] = State.OFF
                right.edges[Direction.W] = State.OFF
                return_val = True

    # Check for vertical loop end pairs
    for x in range(circuit.width):
        for y in range(circuit.height - 1):
            if (top := circuit[x, y]) is None or (bottom := circuit[x, y + 1]) is None:
                continue

            top_loop = _find_loop(circuit, x, y)
            bottom_loop = _find_loop(circuit, x, y + 1)
            if len(top_loop) > 1 and top_loop == bottom_loop:
                top.edges[Direction.S] = State.OFF
                bottom.edges[Direction.N] = State.OFF
                return_val = True

    return return_val


def _solve(circuit: Grid2D[Segment], short_loop_rule: bool = False):
    while True:
        pair_rule = _apply_pair_rules(circuit)
        if short_loop_rule:
            loop_rule = _apply_loop_rule(circuit)
        else:
            loop_rule = False

        if not pair_rule and not loop_rule:
            break


def _time_to_print(circuit: Grid2D[Segment]) -> int:
    time_to_print = 0
    for y in range(circuit.height):
        for x in range(circuit.width):
            if (segment := circuit[x, y]) is None:
                continue

            factor = 1 + y + 1000 * x
            time_to_print += factor * segment.print_time

    return time_to_print


def part1(circuit: Grid2D[Segment]):
    _solve(circuit, short_loop_rule=False)
    print(_time_to_print(circuit))


def part2(circuit: Grid2D[Segment]):
    _solve(circuit, short_loop_rule=True)
    print(circuit)
    print(_time_to_print(circuit))
