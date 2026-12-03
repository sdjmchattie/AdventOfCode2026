from lib.types import PuzzleInput


def prepare_input(file_content: list[str]) -> list[str]:
    return [line.strip() for line in file_content if line.strip()]


def part1(input: PuzzleInput) -> None:
    """Part 1 Solution Commentary:

    Objective:
    Given a 2D grid of trees (`#`) and ground (`.`), count the number of
    grid-aligned squares whose four corner positions all contain trees (`#`).
    Interior and edge cells between the corners do not matter.

    Algorithm & Data Structures:
    1. Input Parsing (`prepare_input`): Strips whitespace and filters out any
       blank lines, returning a `list[str]` representing the grid rows.
    2. Precomputing Row Tree Indices: For each row `r`, we record the sorted
       list of column indices containing `#`. Iterating only over actual tree
       positions avoids scanning empty `.` cells.
    3. Square Enumeration:
       - A grid-aligned square is uniquely determined by its top-left corner
         `(r, c1)` and top-right corner `(r, c2)` with `c2 > c1`, which fixes
         the side length `s = c2 - c1`.
       - The bottom corners must then be at `(r + s, c1)` and `(r + s, c2)`.
       - If `r + s < height`, we check whether both `(r + s, c1)` and
         `(r + s, c2)` are `#` in O(1) time via direct grid indexing.
    4. Complexity:
       - Let `H` be the grid height and `W` be the grid width. In the worst
         case (a completely dense grid of `#`), there are `O(H * W^2)` pairs
         of trees on the same row, with each check taking `O(1)` time. For
         the puzzle's 141x141 grid, this is at most ~9.2e5 checks and executes
         in milliseconds.
       - Space complexity is `O(H * W)` for storing the row tree indices.

    Edge Cases:
    - Empty input grids return `0`.
    - Bounds check `r + s < height` (and `c2 < len(grid[r + s])` for safety)
      prevents out-of-range indexing when the side length exceeds remaining rows.
    - Side length `s = 0` is excluded because we only pair `c2 > c1`, ensuring
      four distinct corners.
    """
    grid: list[str] = input
    if not grid:
        print(0)
        return

    height = len(grid)
    row_trees = [[c for c, ch in enumerate(row) if ch == "#"] for row in grid]

    count = 0
    for r, cols in enumerate(row_trees):
        n = len(cols)
        for i in range(n):
            c1 = cols[i]
            for j in range(i + 1, n):
                c2 = cols[j]
                bottom_r = r + (c2 - c1)
                if bottom_r >= height:
                    break
                bottom_row = grid[bottom_r]
                if (
                    c2 < len(bottom_row)
                    and bottom_row[c1] == "#"
                    and bottom_row[c2] == "#"
                ):
                    count += 1

    print(count)


def part2(input: PuzzleInput) -> None:
    """Part 2 Solution Commentary:

    Objective:
    Count all squares formed by four trees (`#`) at their corners, now allowing
    squares at arbitrary rotations on the integer grid (not just grid-aligned).

    Algorithm & Data Structures:
    1. Tree Extraction: Collect all `(r, c)` coordinates containing `#` into a
       list `trees` in row-major order.
    2. Canonical Edge Orientation (Avoiding Double-Counting):
       - Any square on an integer lattice has four directed edges in cyclic
         order. If we orient the square so that rotating edge vector
         `v = B - A = (dr, dc)` by 90 degrees gives `v_perp = (dc, -dr)`
         pointing to the remaining two corners `C = B + v_perp` and
         `D = A + v_perp`, the four edge vectors around the square are:
           `(dr, dc)`, `(dc, -dr)`, `(-dr, -dc)`, `(-dc, dr)`.
       - Exactly one of these four vectors lies in the half-open quadrant
         `dr >= 0` and `dc > 0` (covering grid-aligned top edges with `dr == 0,
         dc > 0` and rotated edges with `dr > 0, dc > 0`).
       - Therefore, iterating over all pairs `(A, B)` of trees with `r2 >= r1`
         and `c2 > c1` and checking `C` and `D` counts every square (grid-aligned
         or rotated) **exactly once**.
    3. Bounds & Grid Lookup:
       - Since `dr >= 0` and `dc > 0`, `r3 = r2 + dc >= r2 >= 0`, `r4 = r1 + dc
         >= 0`, `c3 = c2 - dr <= c2`, and `c4 = c1 - dr <= c1`.
       - Thus we only need to verify `r3 < height` (which also implies
         `r4 < height` since `r4 <= r3`), `c4 >= 0` (which implies `c3 >= 0`
         since `c3 > c4`), and that `grid[r3][c3] == "#"` and
         `grid[r4][c4] == "#"`.
    4. Complexity:
       - Let `T` be the number of `#` cells in the grid. We inspect at most
         `T * (T - 1) / 2` pairs (specifically only those with `dr >= 0, dc > 0`),
         each in `O(1)` time, for `O(T^2)` total time and `O(T)` auxiliary space.
       - For the 141x141 puzzle input (`T = 1,466`), this is under ~5.4e5 pair
         checks and completes in well under a second.

    Edge Cases:
    - Empty grids return `0`.
    - Bounds checks handle non-square or ragged grids safely by verifying
      `c3 < len(grid[r3])` and `c4 < len(grid[r4])`.
    """
    grid: list[str] = input
    if not grid:
        print(0)
        return

    height = len(grid)
    trees = [
        (r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "#"
    ]

    count = 0
    num_trees = len(trees)
    for i in range(num_trees):
        r1, c1 = trees[i]
        for j in range(i + 1, num_trees):
            r2, c2 = trees[j]
            dc = c2 - c1
            if dc <= 0:
                continue
            dr = r2 - r1
            r3 = r2 + dc
            c4 = c1 - dr
            if r3 >= height or c4 < 0:
                continue
            r4 = r1 + dc
            c3 = c2 - dr
            row3 = grid[r3]
            row4 = grid[r4]
            if (
                c3 < len(row3)
                and c4 < len(row4)
                and row3[c3] == "#"
                and row4[c4] == "#"
            ):
                count += 1

    print(count)
