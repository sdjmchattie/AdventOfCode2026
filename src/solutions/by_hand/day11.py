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


def part2(input: PuzzleInput) -> None:
    candidates = {2026}
    step_count = 1
    for op, val, if_op, if_val in reversed(input):
        print(f"Starting step {step_count} with {len(candidates)} candidates")
        step_count += 1
        next_candidates = set()
        for c in candidates:
            if op == "+":
                prev_value = c - val
            else:
                prev_value = val - c

            if not if_op or not if_val:
                next_candidates.add(prev_value)
            else:
                cmp = operator.lt if if_op == "<" else operator.gt
                if cmp(prev_value, if_val):
                    next_candidates.add(prev_value)
                if not cmp(c, if_val):
                    next_candidates.add(c)

        candidates = next_candidates

    print(len(candidates))
