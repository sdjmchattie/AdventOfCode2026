import operator

PuzzleInput = list[tuple[str, int, str | None, int | None]]


def prepare_input(file_content: list[str]) -> PuzzleInput:
    steps = []
    for line in file_content:
        parts = line.split(" ")
        op, if_op, if_val = parts[3], None, None

        if op == "+":
            val = int(parts[4])
        else:
            val = int(parts[2])

        if parts[-2] in (">", "<"):
            if_op = parts[-2]
            if_val = int(parts[-1])

        steps.append((op, val, if_op, if_val))

    return steps


def part1(input: PuzzleInput) -> None:
    acc = 2026
    for op, val, if_op, if_val in input:
        if if_op and if_val:
            cmp = operator.lt if if_op == "<" else operator.gt
            if not cmp(acc, if_val):
                continue

        if op == "+":
            acc += val
        else:
            acc = val - acc

    print(acc)


def _merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not intervals:
        return []
    intervals.sort()
    merged = [intervals[0]]
    for lo, hi in intervals[1:]:
        prev_lo, prev_hi = merged[-1]
        if lo <= prev_hi + 1:
            merged[-1] = (prev_lo, max(prev_hi, hi))
        else:
            merged.append((lo, hi))
    return merged


def _clip(
    lo: int, hi: int, cond_op: str, threshold: int, taken: bool
) -> tuple[int, int] | None:
    if (cond_op == "<" and taken) or (cond_op == ">" and not taken):
        hi = min(hi, threshold - 1 if taken else threshold)
    else:
        lo = max(lo, threshold + 1 if taken else threshold)
    return (lo, hi) if lo <= hi else None


def part2(input: PuzzleInput) -> None:
    intervals = [(2026, 2026)]

    for op, val, if_op, if_val in reversed(input):
        next_intervals = []
        for low, high in intervals:
            inv_low, inv_high = (
                (low - val, high - val) if op == "+" else (val - high, val - low)
            )

            if if_op is None or if_val is None:
                next_intervals.append((inv_low, inv_high))
            else:
                if taken := _clip(inv_low, inv_high, if_op, if_val, taken=True):
                    next_intervals.append(taken)
                if skipped := _clip(low, high, if_op, if_val, taken=False):
                    next_intervals.append(skipped)

        intervals = _merge_intervals(next_intervals)

    sizes = [int_high - int_low + 1 for int_low, int_high in intervals]
    print(sum(sizes))
