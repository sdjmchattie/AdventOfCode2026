from lib.types import PuzzleInput


def prepare_input(file_content: list[str]) -> PuzzleInput:
    return [line.strip() for line in file_content if line.strip()]


def _min_period(barcode: str) -> int:
    n = len(barcode)
    for k in range(1, n + 1):
        valid = True
        for r in range(k):
            seen: str | None = None
            for i in range(r, n, k):
                ch = barcode[i]
                if ch == "?":
                    continue
                if seen is None:
                    seen = ch
                elif seen != ch:
                    valid = False
                    break
            if not valid:
                break
        if valid:
            return k
    return n


def part1(input: PuzzleInput) -> None:
    """Solve Day 4 Part 1: minimum total barcode printer instructions.

    Objective:
    Each line of the input is a damaged barcode of length ``n`` containing color
    characters (``r``, ``o``, ``y``, ``g``, ``b``, ``v``) and illegible positions
    marked ``?``. The printer repeats a chosen instruction sequence of length ``k``
    until it reaches length ``n`` (truncating any trailing excess). We must find
    the minimum ``k`` for each barcode such that the repeated sequence matches all
    known (non-``?``) characters, and sum these minimums across all barcodes.

    Algorithm & Reasoning:
    An instruction sequence of length ``k`` produces character ``p[i % k]`` at
    index ``i``. Because each residue class ``r = i % k`` (for ``0 <= r < k``)
    maps to an independent position in ``p``, a valid instruction sequence of
    length ``k`` exists if and only if for every residue ``r``, all non-``?``
    characters at indices ``r, r + k, r + 2k, ...`` are identical. If a residue
    class contains only ``?``, any color can be chosen for ``p[r]``.

    Testing ``k`` in increasing order from ``1`` to ``n`` guarantees that the
    first valid ``k`` found is the minimum possible length. Even if a barcode
    consists entirely of ``?``, ``k = 1`` succeeds immediately. Each check takes
    at most ``O(n)`` time, so finding the minimum ``k`` per barcode takes
    ``O(n^2)`` worst-case time, which is negligible for short barcode strings.
    """
    total = sum(_min_period(barcode) for barcode in input)
    print(total)


def part2(input: PuzzleInput) -> None:
    """Solve Day 4 Part 2: minimum instructions for the single concatenated barcode.

    Objective:
    In Part 2, the input lines are not separate barcodes, but rather a single
    long barcode split across lines by stray newlines. Concatenating all lines
    in order yields one giant barcode, and we must find the minimum instruction
    sequence length ``k`` that can reproduce it.

    Algorithm & Reasoning:
    The validity condition for a candidate period ``k`` is identical to Part 1:
    for each residue class ``r`` modulo ``k``, all known (non-``?``) characters
    at positions ``r, r + k, r + 2k, ...`` must agree. Testing ``k`` in
    increasing order from ``1`` to ``len(barcode)`` via ``_min_period`` returns
    the smallest valid ``k`` as soon as all residue classes are conflict-free,
    while invalid ``k`` values fail fast on the first conflicting residue class.
    """
    full_barcode = "".join(input)
    print(_min_period(full_barcode))
