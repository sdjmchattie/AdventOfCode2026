from collections import Counter

from lib.types import PuzzleInput

COLOR_INDEX = {color: idx for idx, color in enumerate("roygbv")}
CYCLE_LENGTH = len(COLOR_INDEX)


def prepare_input(file_content: list[str]) -> str:
    return "".join(line.strip() for line in file_content if line.strip())


def part1(input: PuzzleInput) -> None:
    """Part 1 Solution Commentary:

    Objective:
    Calculate the total distance traveled by a robot following a sequence of
    color waypoint instructions (`r`, `o`, `y`, `g`, `b`, `v`), starting from a
    red (`r`) waypoint. The waypoints repeat in the fixed 6-color cycle
    `roygbv`.

    Algorithm & Data Structures:
    1. Color Indexing: Maps each of the 6 colors to its zero-based position in
       the repeating cycle (`r`: 0, `o`: 1, `y`: 2, `g`: 3, `b`: 4, `v`: 5).
    2. Modular Step Calculation: Starting at `current = 0` (`r`), for each
       instruction color `target`:
       - Compute the forward modular offset `step = (target - current) % 6`.
       - Because the robot must always move forward to the *next* matching
         waypoint (never staying in place), a modular offset of `0` (when the
         target color equals the current color) corresponds to a full cycle of
         distance `6` (`step = 6 if step == 0 else step`, or equivalently
         `((target - current - 1) % 6) + 1`).
       - Accumulate `step` into `total_distance` and update `current = target`.
    3. Complexity: Runs in O(N) time and O(1) auxiliary space for a program of
       length N.

    Edge Cases:
    - Whitespace or multiple lines in the input are stripped and concatenated in
      `prepare_input`.
    - An empty program yields a total distance of `0`.
    """
    current = COLOR_INDEX["r"]
    total_distance = 0
    for color in input:
        target = COLOR_INDEX[color]
        total_distance += ((target - current - 1) % CYCLE_LENGTH) + 1
        current = target
    print(total_distance)


def part2(input: PuzzleInput) -> None:
    """Part 2 Solution Commentary:

    Objective:
    Rearrange the multiset of color instructions in the robot's program to
    maximize the total distance traveled, starting from a red (`r`) waypoint.
    At every step, the Elves greedily select an available instruction that
    yields the largest single-step distance from the robot's current waypoint.

    Algorithm & Data Structures:
    1. Frequency Counting: Uses `collections.Counter` to count how many
       instructions of each color remain, running in O(N) time where N is the
       program length.
    2. Greedy Cycle Selection:
       - From any `current` color index (0..5), the possible forward distances
         are `6, 5, 4, 3, 2, 1`, corresponding to target indices
         `(current + step) % 6` in decreasing order of `step`.
       - Once the greedy choice selects a color `target` with `count > 0` at
         distance `step`, the robot moves to `target`. Because `target` is now
         the current color, any remaining `count - 1` copies of `target`
         yield the maximum possible distance of `6` each, so they are all
         immediately consumed in a batch (`step + (count - 1) * 6`).
       - Consequently, each distinct color present in the input is visited at
         most once, reducing the simulation after counting to O(K^2) = O(1)
         time (at most 6 * 6 = 36 checks, where K = 6 is the cycle length).

    Edge Cases:
    - An empty input has no non-zero counts, so the loop terminates
      immediately and prints `0`.
    - Colors absent from the input are skipped cleanly.
    """
    raw_counts = Counter(input)
    counts = [raw_counts[color] for color in "roygbv"]
    current = COLOR_INDEX["r"]
    total_distance = 0

    while True:
        for step in range(CYCLE_LENGTH, 0, -1):
            target = (current + step) % CYCLE_LENGTH
            count = counts[target]
            if count > 0:
                total_distance += step + (count - 1) * CYCLE_LENGTH
                counts[target] = 0
                current = target
                break
        else:
            break

    print(total_distance)
