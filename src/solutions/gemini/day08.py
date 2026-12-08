import math
from dataclasses import dataclass


@dataclass(frozen=True)
class WordPassInput:
    seed: str
    password_start: int
    password_length: int


def prepare_input(file_content: list[str]) -> WordPassInput:
    values: dict[str, str] = {}
    for line in file_content:
        if not line.strip():
            continue
        key, value = line.split(":", maxsplit=1)
        values[key.strip()] = value.strip()

    return WordPassInput(
        seed=values["Seed"],
        password_start=int(values["Password start"]),
        password_length=int(values["Password length"]),
    )


def part1(input: WordPassInput) -> None:
    """Solve Part 1 by simulating the anticryptographic string extension algorithm.

    Objective and Logic:
    We are given an initial seed string, a 1-based starting position (`password_start`),
    and a `password_length`. Starting from step N = 1, each step takes the N
    characters beginning at the Nth character (1-based) of the current string,
    reverses them, and appends them to the end of the string. Once the string is
    at least `password_start - 1 + password_length` characters long, we extract
    the substring of length `password_length` beginning at the 1-based
    `password_start` position.

    Algorithmic Approach & Data Structures:
    - Convert 1-based indexing to Python's 0-based indexing:
      - At step `n` (1, 2, 3, ...), the Nth character is at index `n - 1`, so
        the slice of `n` characters is `text[n - 1 : 2 * n - 1]`.
      - Reversing that slice is `text[n - 1 : 2 * n - 1][::-1]`.
      - The target password slice is `text[start_idx : end_idx]` where
        `start_idx = input.password_start - 1` and
        `end_idx = start_idx + input.password_length`.
    - Because string length grows quadratically as `len(seed) + N * (N + 1) / 2`,
      reaching ~1,350 characters takes only ~52 steps, so direct simulation
      using a list of characters or string concatenation runs in microseconds.

    Edge Cases:
    - If the seed itself is already at least `end_idx` characters long, the
      `while len(chars) < end_idx` loop executes 0 times and slices directly.
    - Uses 1-based to 0-based offset (`password_start - 1`) consistently.
    """
    end_idx = input.password_start - 1 + input.password_length
    chars = list(input.seed)
    step = 1
    while len(chars) < end_idx:
        start = step - 1
        chars.extend(reversed(chars[start : start + step]))
        step += 1

    password = "".join(chars[input.password_start - 1 : end_idx])
    print(password)


def _char_at(seed: str, pos: int) -> str:
    """Return the character at 0-based index `pos` in the extended string."""
    seed_len = len(seed)
    while pos >= seed_len:
        k = pos - seed_len
        n = (1 + math.isqrt(1 + 8 * k)) // 2
        j = k - (n - 1) * n // 2
        pos = (2 * n - 2) - j
    return seed[pos]


def part2(input: WordPassInput) -> None:
    """Solve Part 2 by tracing each target character backwards to the seed.

    How Part 2 Modifies Part 1:
    Part 2 adds `100_000_000_000_000` (`10**14`) to `password_start`. Directly
    simulating the string extension to length ~10^14 would require ~10^14 bytes
    of memory and ~1.4 * 10^7 steps, which is completely infeasible.

    Algorithmic Approach & Mathematical Reasoning:
    Instead of building the string forward, we trace each of the
    `password_length` target indices backwards to its origin in `seed`.
    Let `L0 = len(seed)`. Using 0-based indexing:
    - Before step `n` (`n >= 1`), the string has length `L0 + (n - 1) * n // 2`.
    - Step `n` copies the `n` characters at indices `[n - 1, 2 * n - 2]` in
      reverse order to `[L0 + (n - 1) * n // 2, L0 + n * (n + 1) // 2 - 1]`.
    - For any index `pos >= L0`, let `k = pos - L0`. The unique step `n >= 1`
      that produced `pos` satisfies `(n - 1) * n // 2 <= k < n * (n + 1) // 2`,
      which solves exactly in integer arithmetic via:
          `n = (1 + math.isqrt(1 + 8 * k)) // 2`.
      Since `(2n - 1)^2 <= 1 + 8k < (2n + 1)^2` for all `0 <= k - (n-1)n/2 < n`,
      `isqrt` gives `2n - 1` or `2n`, so `(1 + isqrt(...)) // 2` is exact with
      zero floating-point error.
    - Within step `n`'s appended block, `pos` is at offset
      `j = k - (n - 1) * n // 2`, which came from `(2 * n - 2) - j`.

    Complexity & Edge Cases:
    - Each backward jump reduces `pos` from `~n^2 / 2` to `< 2n = O(sqrt(pos))`.
      Starting at `10^14`, `pos` drops below `L0` in ~6 iterations per character,
      making total runtime O(password_length * log(log(password_start))).
    - Works identically for any `pos >= 0`, including positions already inside
      `seed` (`pos < L0`).
    """
    start_idx = input.password_start + 100_000_000_000_000 - 1
    password = "".join(
        _char_at(input.seed, start_idx + offset)
        for offset in range(input.password_length)
    )
    print(password)
