from collections import defaultdict, deque
from fractions import Fraction
from typing import Literal

from lib.point2d import Point2D
from lib.types import PuzzleInput

type Instruction = (
    tuple[Literal["at"], int, int]
    | tuple[Literal["from"], int, int, str]
    | tuple[Literal["between"], str, str]
)


def prepare_input(file_content: list[str]) -> PuzzleInput:
    instructions: list[tuple[str, Instruction]] = []
    for line in file_content:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        name = parts[0]
        if parts[2] == "at":
            x_str, y_str = parts[3].split(",")
            instructions.append((name, ("at", int(x_str), int(y_str))))
        elif parts[2] == "between":
            instructions.append((name, ("between", parts[3], parts[5])))
        elif len(parts) == 5 and parts[3] == "from":
            dx_str, dy_str = parts[2].split(",")
            instructions.append((name, ("from", int(dx_str), int(dy_str), parts[4])))
        else:
            raise ValueError(f"Unrecognized instruction: {line}")
    return instructions


def _resolve_location(
    target: str, instructions_list: list[tuple[str, Instruction]]
) -> Point2D[int]:
    """Iteratively resolve the 2D coordinates of `target` with memoization."""
    instructions = dict(instructions_list)
    resolved: dict[str, Point2D[int]] = {}
    visiting: set[str] = set()
    stack: list[tuple[str, bool]] = [(target, False)]

    while stack:
        name, ready = stack.pop()
        if name in resolved:
            continue

        instr = instructions[name]
        kind = instr[0]

        if kind == "at":
            _, x, y = instr  # type: ignore[misc]
            resolved[name] = Point2D(int(x), int(y))
            continue

        if not ready:
            if name in visiting:
                raise ValueError(f"Cycle detected involving {name}")
            visiting.add(name)
            stack.append((name, True))
            if kind == "from":
                _, _, _, src = instr  # type: ignore[misc]
                if src not in resolved:
                    stack.append((str(src), False))
            else:  # between
                _, left, right = instr  # type: ignore[misc]
                if left not in resolved:
                    stack.append((str(left), False))
                if right not in resolved:
                    stack.append((str(right), False))
        else:
            visiting.remove(name)
            if kind == "from":
                _, dx, dy, src = instr  # type: ignore[misc]
                base = resolved[str(src)]
                resolved[name] = Point2D(base.x + int(dx), base.y + int(dy))
            else:  # between
                _, left, right = instr  # type: ignore[misc]
                p1 = resolved[str(left)]
                p2 = resolved[str(right)]
                resolved[name] = Point2D((p1.x + p2.x) // 2, (p1.y + p2.y) // 2)

    return resolved[target]


def part1(input: PuzzleInput) -> None:
    """Find the coordinates of the `SHOVEL` location.

    Objective & Logic:
    The puzzle input defines a dependency graph of named 2D locations, where
    each location is specified either directly (`X is at x,y`), as an offset
    from another location (`Y is dx,dy from X`), or as the exact midpoint
    between two other locations (`Z is between X and Y`). The input may
    contain extra unrelated instructions (including dangling references like
    `G is +0,-0 from H` in the example).

    Algorithmic Approach & Data Structures:
    - `prepare_input` parses each line into a dictionary mapping each location
      name to a tagged instruction tuple (`"at"`, `"from"`, or `"between"`).
    - `_resolve_location` performs an iterative post-order depth-first
      traversal starting from `"SHOVEL"`, using an explicit stack, a `visiting`
      set for cycle detection, and a `resolved` memoization dictionary mapping
      location names to `Point2D[int]`.

    Correctness & Edge Cases:
    Evaluating lazily from `"SHOVEL"` avoids touching unrelated or dangling
    instructions elsewhere in the input. Using an explicit stack instead of
    recursion prevents hitting Python's recursion limit on deep dependency
    chains, and memoization ensures each reachable location is computed once
    in O(V + E) time.
    """
    instructions: list[tuple[str, Instruction]] = input
    shovel = _resolve_location("SHOVEL", instructions)
    print(f"{shovel.x},{shovel.y}")


def _solve_gaussian(
    target: str,
    equations: list[tuple[dict[str, int], int, int]],
) -> Point2D[int]:
    """Solve a 2D linear system (same coefficient matrix for x and y) via RREF."""
    vars_set: set[str] = set()
    for coeffs, _, _ in equations:
        vars_set.update(coeffs.keys())
    var_list = sorted(vars_set)
    var_idx = {name: i for i, name in enumerate(var_list)}
    n_vars = len(var_list)

    # Build augmented matrix [A | bx | by] with exact Fractions.
    matrix: list[list[Fraction]] = []
    for coeffs, rhs_x, rhs_y in equations:
        row = [Fraction(0)] * (n_vars + 2)
        for name, c in coeffs.items():
            row[var_idx[name]] = Fraction(c)
        row[n_vars] = Fraction(rhs_x)
        row[n_vars + 1] = Fraction(rhs_y)
        matrix.append(row)

    pivot_row = 0
    pivot_cols: list[int] = []
    n_rows = len(matrix)
    for col in range(n_vars):
        if pivot_row >= n_rows:
            break
        sel = None
        for r in range(pivot_row, n_rows):
            if matrix[r][col] != 0:
                sel = r
                break
        if sel is None:
            continue
        matrix[pivot_row], matrix[sel] = matrix[sel], matrix[pivot_row]
        inv = Fraction(1) / matrix[pivot_row][col]
        matrix[pivot_row] = [val * inv for val in matrix[pivot_row]]
        for r in range(n_rows):
            if r != pivot_row and matrix[r][col] != 0:
                factor = matrix[r][col]
                matrix[r] = [
                    matrix[r][c] - factor * matrix[pivot_row][c]
                    for c in range(n_vars + 2)
                ]
        pivot_cols.append(col)
        pivot_row += 1

    t_col = var_idx[target]
    for r, col in enumerate(pivot_cols):
        if col == t_col:
            rx = matrix[r][n_vars]
            ry = matrix[r][n_vars + 1]
            assert rx.denominator == 1 and ry.denominator == 1
            return Point2D(int(rx), int(ry))
    raise ValueError(f"Location {target} is underdetermined")


def _resolve_bidirectionally(
    target: str, instructions: list[tuple[str, Instruction]]
) -> Point2D[int] | None:
    """Resolve `target` treating all instructions as bidirectional linear equations."""
    resolved: dict[str, Point2D[int]] = {}
    dependents: dict[str, list[int]] = defaultdict(list)
    all_vars: set[str] = set()

    for idx, (name, instr) in enumerate(instructions):
        all_vars.add(name)
        kind = instr[0]
        if kind == "at":
            _, x, y = instr  # type: ignore[misc]
            resolved[name] = Point2D(int(x), int(y))
        elif kind == "from":
            _, _, _, src = instr  # type: ignore[misc]
            all_vars.add(str(src))
            dependents[name].append(idx)
            dependents[str(src)].append(idx)
        else:
            _, left, right = instr  # type: ignore[misc]
            all_vars.add(str(left))
            all_vars.add(str(right))
            dependents[name].append(idx)
            dependents[str(left)].append(idx)
            dependents[str(right)].append(idx)

    if target not in all_vars:
        return None

    queue: deque[str] = deque(resolved.keys())
    while queue and target not in resolved:
        var = queue.popleft()
        for eq_idx in dependents[var]:
            eq_name, instr = instructions[eq_idx]
            kind = instr[0]
            if kind == "from":
                _, dx, dy, src = instr  # type: ignore[misc]
                src_s = str(src)
                dx_i, dy_i = int(dx), int(dy)
                if src_s in resolved and eq_name not in resolved:
                    p = resolved[src_s]
                    resolved[eq_name] = Point2D(p.x + dx_i, p.y + dy_i)
                    queue.append(eq_name)
                elif eq_name in resolved and src_s not in resolved:
                    p = resolved[eq_name]
                    resolved[src_s] = Point2D(p.x - dx_i, p.y - dy_i)
                    queue.append(src_s)
            elif kind == "between":
                _, left, right = instr  # type: ignore[misc]
                l_s, r_s = str(left), str(right)
                known = (eq_name in resolved) + (l_s in resolved) + (r_s in resolved)
                if known == 2:
                    if eq_name not in resolved:
                        pl, pr = resolved[l_s], resolved[r_s]
                        resolved[eq_name] = Point2D(
                            (pl.x + pr.x) // 2, (pl.y + pr.y) // 2
                        )
                        queue.append(eq_name)
                    elif l_s not in resolved:
                        pe, pr = resolved[eq_name], resolved[r_s]
                        resolved[l_s] = Point2D(2 * pe.x - pr.x, 2 * pe.y - pr.y)
                        queue.append(l_s)
                    else:
                        pe, pl = resolved[eq_name], resolved[l_s]
                        resolved[r_s] = Point2D(2 * pe.x - pl.x, 2 * pe.y - pl.y)
                        queue.append(r_s)

    if target in resolved:
        return resolved[target]

    # Fallback: collect the unsolved connected component of `target` and run Gaussian elimination.
    comp_eqs: set[int] = set()
    comp_vars: set[str] = {target}
    bfs: deque[str] = deque([target])
    while bfs:
        v = bfs.popleft()
        for eq_idx in dependents[v]:
            if eq_idx in comp_eqs:
                continue
            comp_eqs.add(eq_idx)
            eq_name, instr = instructions[eq_idx]
            neighbors = (
                [eq_name, str(instr[3])]
                if instr[0] == "from"
                else [eq_name, str(instr[1]), str(instr[2])]
            )
            for nb in neighbors:
                if nb not in resolved and nb not in comp_vars:
                    comp_vars.add(nb)
                    bfs.append(nb)

    equations: list[tuple[dict[str, int], int, int]] = []
    for eq_idx in comp_eqs:
        eq_name, instr = instructions[eq_idx]
        coeffs: dict[str, int] = defaultdict(int)
        rhs_x = 0
        rhs_y = 0
        if instr[0] == "from":
            _, dx, dy, src = instr  # type: ignore[misc]
            src_s = str(src)
            rhs_x, rhs_y = int(dx), int(dy)
            for var_name, c in ((eq_name, 1), (src_s, -1)):
                if var_name in resolved:
                    rhs_x -= c * resolved[var_name].x
                    rhs_y -= c * resolved[var_name].y
                else:
                    coeffs[var_name] += c
        else:
            _, left, right = instr  # type: ignore[misc]
            for var_name, c in (
                (eq_name, 2),
                (str(left), -1),
                (str(right), -1),
            ):
                if var_name in resolved:
                    rhs_x -= c * resolved[var_name].x
                    rhs_y -= c * resolved[var_name].y
                else:
                    coeffs[var_name] += c
        if coeffs:
            equations.append((dict(coeffs), rhs_x, rhs_y))

    return _solve_gaussian(target, equations)


def part2(input: PuzzleInput) -> None:
    """Find the coordinates of the `X` location.

    Objective & Logic:
    Part 2 asks for the coordinates of the location named `"X"` using the same
    location instruction set from Part 1. Unlike `"SHOVEL"`, `"X"` cannot be
    resolved purely by following forward definitions: some of its dependencies
    (e.g. `QDTF`) only appear on the right-hand side of other instructions such
    as `QVHRBV is between QDTF and RTF`, requiring backward or cyclic solving
    of the underlying linear equations.

    Algorithmic Approach & Data Structures:
    - Each instruction represents a linear constraint on 2D coordinates:
      - `A is at x,y` fixes `A = (x, y)`.
      - `A is dx,dy from B` means `A - B = (dx, dy)`, solvable in either
        direction (`A = B + (dx, dy)` or `B = A - (dx, dy)`).
      - `A is between B and C` means `2*A - B - C = (0, 0)`, solvable for any
        one of `{A, B, C}` once the other two are known.
    - `_resolve_bidirectionally` first runs a queue-based constraint propagation
      pass from all `"at"` locations, resolving any equation with one unknown.
    - If `"X"` remains unresolved (due to coupled/cyclic equations), it extracts
      the unsolved connected component of `"X"` and solves the resulting sparse
      2D linear system exactly using reduced row echelon form (`Fraction`) in
      `_solve_gaussian`.

    Correctness & Edge Cases:
    - If `"X"` does not appear anywhere in the instruction set (such as in the
      Part 1 example), the function returns without error.
    - Exact `Fraction` arithmetic in Gaussian elimination avoids floating-point
      rounding errors on integer coordinates.
    """
    instructions: list[tuple[str, Instruction]] = input
    target = _resolve_bidirectionally("X", instructions)
    if target is not None:
        print(f"{target.x},{target.y}")
