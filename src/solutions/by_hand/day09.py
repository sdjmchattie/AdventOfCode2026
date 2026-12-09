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
            segment = grid[x, y]
            if segment is None:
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
                segment = circuit[x, y]
                if segment is None or segment.resolved:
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


def _apply_loop_rule(circuit: Grid2D[Segment]) -> bool:
    return False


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
            segment = circuit[x, y]
            if segment is None:
                continue

            factor = 1 + y + 1000 * x
            time_to_print += factor * segment.print_time

    return time_to_print


def part1(circuit: Grid2D[Segment]):
    _solve(circuit, short_loop_rule=False)
    print(_time_to_print(circuit))


def part2(circuit: Grid2D[Segment]):
    _solve(circuit, short_loop_rule=True)
    print(_time_to_print(circuit))
