from dataclasses import dataclass
from fractions import Fraction

from lib.types import PuzzleInput


def prepare_input(file_content: list[str]) -> PuzzleInput:
    return file_content


@dataclass
class Instruction:
    name: str
    coord: tuple[int, ...] | None
    relative_to: str | None
    relative_coord: tuple[str, ...] | None
    between: tuple[str, str] | None

    @property
    def resolved(self) -> bool:
        return self.coord is not None


def _parse_instructions(input: list[str]) -> list[Instruction]:
    instructions = []
    for line in input:
        place, *rest = line.split(" ")
        if rest[1] == "at":
            instructions.append(
                Instruction(
                    name=place,
                    coord=tuple([int(i) for i in rest[2].split(",")]),
                    relative_to=None,
                    relative_coord=None,
                    between=None,
                )
            )
        elif rest[1] == "between":
            instructions.append(
                Instruction(
                    name=place,
                    coord=None,
                    relative_to=None,
                    relative_coord=None,
                    between=(rest[2], rest[4]),
                )
            )
        else:
            instructions.append(
                Instruction(
                    name=place,
                    coord=None,
                    relative_to=rest[3],
                    relative_coord=tuple(rest[1].split(",")),
                    between=None,
                )
            )

    return instructions


def _resolve_instructions(input) -> None:
    resolved = {i.name: i for i in input if i.resolved}
    unresolved = [i for i in input if not i.resolved]

    modified = True
    while modified:
        modified = False
        for instruction in unresolved:
            x = None
            y = None

            if instruction.relative_to in resolved:
                relative = resolved[instruction.relative_to]
                x = eval(f"{relative.coord[0]}{instruction.relative_coord[0]}")
                y = eval(f"{relative.coord[1]}{instruction.relative_coord[1]}")
            elif (
                instruction.between is not None
                and instruction.between[0] in resolved
                and instruction.between[1] in resolved
            ):
                between1 = resolved[instruction.between[0]]
                between2 = resolved[instruction.between[1]]

                if between1.coord is not None and between2.coord is not None:
                    x = (between1.coord[0] + between2.coord[0]) // 2
                    y = (between1.coord[1] + between2.coord[1]) // 2

            if x is not None and y is not None:
                instruction.coord = (x, y)
                unresolved.remove(instruction)
                resolved[instruction.name] = instruction
                modified = True


def part1(input: PuzzleInput) -> None:
    instructions = _parse_instructions(input)
    _resolve_instructions(instructions)
    shovel = next(i for i in instructions if i.name == "SHOVEL")

    if not shovel.coord:
        print("No shovel coordinates found!")
        return

    print(f"{shovel.coord[0]},{shovel.coord[1]}")


@dataclass(frozen=True)
class Equation:
    coefficients: dict[str, int]
    x: int
    y: int


def _parse_equations(input: PuzzleInput) -> list[Equation]:
    equations = []
    for line in input:
        parts = line.split(" ")
        if parts[2] == "at":
            coefficients = {parts[0]: 1}
            x, y = map(int, parts[3].split(","))
            equations.append(Equation(coefficients, x, y))
        elif parts[2] == "between":
            coefficients = {parts[0]: 2, parts[3]: -1, parts[5]: -1}
            x, y = 0, 0
            equations.append(Equation(coefficients, x, y))
        else:
            coefficients = {parts[0]: 1, parts[4]: -1}
            x, y = map(int, parts[2].split(","))
            equations.append(Equation(coefficients, x, y))

    return equations


def _solve_equations(
    equations: list[Equation],
) -> tuple[list[list[Fraction]], dict[str, int]]:
    # Identify the terms present across all equations.
    terms = sorted({c for e in equations for c in e.coefficients})
    n_terms = len(terms)
    index = {term: i for i, term in enumerate(terms)}

    # Create a matrix of the equations for a Gauss-Jordan elimination.
    matrix = []
    for equation in equations:
        row = [Fraction(0)] * (n_terms + 2)
        for name, value in equation.coefficients.items():
            row[index[name]] = Fraction(value)
        row[n_terms] = Fraction(equation.x)
        row[n_terms + 1] = Fraction(equation.y)
        matrix.append(row)

    # Apply the Gauss-Jordan elimination strategy to the matrix.
    pivot_row = 0
    for col in range(n_terms):
        # Find a row at or below the pivot row where this column is not zero.
        found = next(
            (i for i, row in enumerate(matrix[pivot_row:]) if row[col] != 0), None
        )

        # Skip the column if no rows contain the term.
        if found is None:
            continue

        # Add the pivot row back to the enumeration for the absolute row index.
        found_row = found + pivot_row

        # Swap the found row with the pivot row in the matrix.
        matrix[pivot_row], matrix[found_row] = matrix[found_row], matrix[pivot_row]

        # Divide every value in the row with the value of the column being eliminated.
        col_value = matrix[pivot_row][col]
        for c in range(len(matrix[pivot_row])):
            matrix[pivot_row][c] /= col_value

        # Subtract the pivot row values from the other rows containing this term in the matrix.
        for row in range(len(matrix)):
            if row == pivot_row:
                continue

            factor = matrix[row][col]
            for c in range(len(matrix[row])):
                matrix[row][c] -= factor * matrix[pivot_row][c]

        # Move the pivot row down one in the matrix.
        pivot_row += 1

    return matrix, index


def _extract_locations(
    matrix: list[list[Fraction]], index: dict[str, int]
) -> dict[str, tuple[Fraction, ...]]:
    locations = {}
    inverse_index = {v: k for k, v in index.items()}

    for row in matrix:
        term_cols = [i for i, v in enumerate(row[:-2]) if v != 0]
        if len(term_cols) == 1 and row[term_cols[0]] == 1:
            locations[inverse_index[term_cols[0]]] = tuple(row[-2:])

    return locations


def part2(input: PuzzleInput) -> None:
    equations = _parse_equations(input)
    matrix, index = _solve_equations(equations)
    locations = {
        k: f"{v[0]},{v[1]}" for k, v in _extract_locations(matrix, index).items()
    }
    print(locations["X"])
