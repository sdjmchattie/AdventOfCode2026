from collections.abc import Callable

from lib.types import PuzzleInput

ButtonOp = Callable[[int], int]


def _parse_button(token: str) -> ButtonOp:
    """Parse a single microwave button token like '[*6]' or '[1->9]' into an operation."""
    label = token.strip()[1:-1]
    if label == "oct":
        return lambda v: int(format(v, "o"))
    if label == "bksp":
        return lambda v: v // 10
    if label.startswith("*"):
        factor = int(label[1:])
        return lambda v: v * factor
    if label.startswith("/"):
        divisor = int(label[1:])
        return lambda v: v // divisor
    if "->" in label:
        old, new = label.split("->", 1)
        return lambda v: int(str(v).replace(old, new))
    return lambda v: int(f"{v}{label}")


def prepare_input(file_content: list[str]) -> list[ButtonOp]:
    """Parse the space-separated button tokens into callable state transitions."""
    tokens = " ".join(file_content).split()
    return [
        _parse_button(token)
        for token in tokens
        if token.startswith("[") and token.endswith("]")
    ]


def _reachable_values(
    buttons: list[ButtonOp],
    *,
    max_presses: int | None,
    max_value: int | None = None,
) -> set[int]:
    """Return all distinct display values reachable from 0 under press and display limits."""
    visited = {0}
    frontier = {0}
    steps = 0
    while frontier and (max_presses is None or steps < max_presses):
        next_frontier: set[int] = set()
        for value in frontier:
            for op in buttons:
                nxt = op(value)
                if max_value is not None and nxt > max_value:
                    continue
                if nxt not in visited:
                    visited.add(nxt)
                    next_frontier.add(nxt)
        frontier = next_frontier
        steps += 1
    return visited


def part1(input: PuzzleInput) -> None:
    """Part 1 Solution Commentary:

    Objective:
    Starting from a microwave display showing `0`, determine every distinct
    integer reachable using at most 3 button presses from the given set of
    fancy microwave buttons, and print their sum.

    Algorithm & Data Structures:
    1. Input Parsing (`prepare_input`): Each `[label]` token is compiled into a
       pure `int -> int` transition function:
       - `[A]`: `int(f"{v}{A}")` (appends `A`, and naturally replaces `0` with `A`).
       - `[*A]`: `v * A`.
       - `[/A]`: `v // A` (floor division for non-negative integers).
       - `[A->B]`: `int(str(v).replace(A, B))` (replaces all occurrences of `A`
         with `B`, stripping any resulting leading zeros via `int(...)`).
       - `[oct]`: `int(format(v, "o"))` (reinterprets octal digits as decimal).
       - `[bksp]`: `v // 10` (drops the rightmost digit, yielding `0` for 1-digit
         numbers).
    2. Breadth-First Search (`_reachable_values`): Performs a level-by-level BFS
       for 3 layers starting from `{0}`. Maintaining a `visited` set ensures
       each distinct number is counted once and avoids re-expanding values
       already reached in fewer presses.
    3. Summation: Sums all values in `visited` and prints the total.

    Complexity & Edge Cases:
    - With B buttons and depth D = 3, at most 1 + B + B^2 + B^3 transitions are
      evaluated (e.g., <= 820 for 9 buttons), running in well under a millisecond.
    - All operations keep values non-negative integers; `0` is always included
      since 0 presses is <= 3 presses.
    """
    print(sum(_reachable_values(input, max_presses=3)))


def part2(input: PuzzleInput) -> None:
    """Part 2 Solution Commentary:

    Objective:
    Instead of limiting the user to 3 button presses, Part 2 allows any number
    of button presses, subject to the microwave's 4-digit display limit: any
    button press that would produce a value > 9999 instead does nothing
    (leaving the current display value unchanged). Find the sum of all distinct
    numbers reachable from `0`.

    Algorithm & Complexity:
    Reuses the exact same `_reachable_values` BFS with `max_presses=None` and
    `max_value=9999`. Because a transition that exceeds `9999` leaves the
    state unchanged—and the current state is already in `visited`—we simply
    ignore any `nxt > 9999`.

    Since the state space is strictly bounded to `[0, 9999]`, the BFS visits at
    most 10,000 states and evaluates at most `10,000 * B` transitions (under
    100,000 operations for 9 buttons), completing in a few milliseconds without
    risk of infinite loops or cycles.
    """
    print(sum(_reachable_values(input, max_presses=None, max_value=9999)))
