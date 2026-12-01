import heapq
from collections import Counter
from math import prod

from lib.types import PuzzleInput


def prepare_input(file_content: list[str]) -> list[int]:
    return [int(line.strip()) for line in file_content if line.strip()]


def _product_of_top_k_by_frequency(
    items: list[int], k: int, *, most_common: bool
) -> int:
    """Multiply the `k` most or least frequent IDs in `items`."""
    counts = Counter(items)
    selector = heapq.nlargest if most_common else heapq.nsmallest
    selected = selector(k, counts.items(), key=lambda pair: pair[1])
    return prod(item_id for item_id, _ in selected)


def part1(input: PuzzleInput) -> None:
    """Part 1 Solution Commentary:

    Objective:
    Given a list of integer container IDs, identify the three IDs that appear
    most frequently in the list and compute their product.

    Algorithm & Data Structures:
    1. Input Parsing (`prepare_input`): Converts each non-empty line into an
       integer, producing a `list[int]`. Filtering empty lines guards against
       trailing newlines in input files.
    2. Frequency Counting: Uses `collections.Counter` to tally occurrences of
       each ID in a single linear pass (O(N) time, O(U) space where U is the
       number of unique IDs).
    3. Top-K Selection: Uses `heapq.nlargest` over `(id, count)` pairs keyed by
       frequency to retrieve the three most common IDs in O(U log 3) = O(U) time.
    4. Product Calculation: Multiplies the three selected IDs together using
       `math.prod` and prints the result to stdout.

    Edge Cases:
    - Trailing or blank lines in the input are ignored during parsing.
    - Assumes the input contains at least three distinct IDs with a unique
      top-three frequency set, as guaranteed by the puzzle specification.
    """
    print(_product_of_top_k_by_frequency(input, 3, most_common=True))


def part2(input: PuzzleInput) -> None:
    """Part 2 Solution Commentary:

    Objective:
    Instead of the three most common container IDs, Part 2 asks for the
    product of the three least common IDs in the list.

    Algorithm & Complexity:
    Reuses the exact same O(N) frequency-counting pass via `collections.Counter`
    and swaps the selection step from `heapq.nlargest` to `heapq.nsmallest`
    (keyed by frequency) via `_product_of_top_k_by_frequency`. This avoids
    sorting all U unique IDs (O(U log U)) and keeps selection at O(U log 3) = O(U)
    time with O(U) space.

    Edge Cases:
    - Assumes at least three distinct IDs exist with a uniquely determined
      bottom-three frequency set, as guaranteed by the puzzle specification.
    """
    print(_product_of_top_k_by_frequency(input, 3, most_common=False))
