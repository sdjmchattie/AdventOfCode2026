from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class Instruction:
    op: Literal["add", "sub_from"]
    operand: int
    cond_op: Literal["<", ">"] | None = None
    cond_val: int | None = None

    def execute(self, acc: int) -> int:
        if (
            self.cond_op == "<"
            and self.cond_val is not None
            and not (acc < self.cond_val)
        ):
            return acc
        if (
            self.cond_op == ">"
            and self.cond_val is not None
            and not (acc > self.cond_val)
        ):
            return acc

        if self.op == "add":
            return acc + self.operand
        return self.operand - acc


def prepare_input(file_content: list[str]) -> list[Instruction]:
    instructions: list[Instruction] = []
    for raw_line in file_content:
        line = raw_line.strip()
        if not line:
            continue

        cond_op: Literal["<", ">"] | None = None
        cond_val: int | None = None
        if " if " in line:
            op_part, cond_part = line.split(" if ", 1)
            cond_tokens = cond_part.split()
            # Format: acc < Y or acc > Y
            if cond_tokens[1] == "<":
                cond_op = "<"
            elif cond_tokens[1] == ">":
                cond_op = ">"
            else:
                raise ValueError(f"Unsupported condition operator: {cond_part}")
            cond_val = int(cond_tokens[2])
        else:
            op_part = line

        # Format: acc = acc + X  OR  acc = X - acc
        _, rhs = op_part.split(" = ", 1)
        rhs_tokens = rhs.split()
        if rhs_tokens[0] == "acc" and rhs_tokens[1] == "+":
            op: Literal["add", "sub_from"] = "add"
            operand = int(rhs_tokens[2])
        elif rhs_tokens[1] == "-" and rhs_tokens[2] == "acc":
            op = "sub_from"
            operand = int(rhs_tokens[0])
        else:
            raise ValueError(f"Unsupported operation: {op_part}")

        instructions.append(
            Instruction(op=op, operand=operand, cond_op=cond_op, cond_val=cond_val)
        )

    return instructions


def part1(input: list[Instruction]) -> None:
    """Solve Part 1: Execute the warehouse logistics software for item 2026.

    Objective & Logic:
        The warehouse logistics program operates on a single integer register,
        the accumulator (`acc`), initialized to the target item number `2026`.
        Each instruction in the program is executed sequentially from top to
        bottom, updating `acc` either unconditionally or when a comparison
        against `acc` (`acc < Y` or `acc > Y`) holds true.

    Algorithmic Approach & Data Structures:
        Each line of the input is parsed into an immutable `Instruction`
        dataclass storing:
        - `op`: `"add"` for `acc = acc + X`, or `"sub_from"` for `acc = X - acc`.
        - `operand`: the integer literal `X`.
        - `cond_op` / `cond_val`: optional comparison operator (`"<"` or `">"`)
          and threshold `Y`.

        Simulation is a single linear pass over the instruction list (`O(N)`
        time and `O(N)` space where `N` is the number of instructions), using
        Python's arbitrary-precision integers so large operands cannot overflow.

    Correctness & Edge Cases:
        - Negative operands (e.g., `acc + -8`, `-3604367718832 - acc`) are
          parsed directly with `int(...)`.
        - Strict inequalities (`<` and `>`) leave `acc` unchanged when equal
          to the threshold `Y`.
    """
    acc = 2026
    for instr in input:
        acc = instr.execute(acc)
    print(acc)


def _shift(intervals: list[tuple[int, int]], delta: int) -> list[tuple[int, int]]:
    return [(lo + delta, hi + delta) for lo, hi in intervals]


def _reflect(intervals: list[tuple[int, int]], target: int) -> list[tuple[int, int]]:
    return [(target - hi, target - lo) for lo, hi in reversed(intervals)]


def _intersect_le(
    intervals: list[tuple[int, int]], bound: int
) -> list[tuple[int, int]]:
    result: list[tuple[int, int]] = []
    for lo, hi in intervals:
        if lo > bound:
            break
        result.append((lo, min(hi, bound)))
    return result


def _intersect_ge(
    intervals: list[tuple[int, int]], bound: int
) -> list[tuple[int, int]]:
    result: list[tuple[int, int]] = []
    for lo, hi in intervals:
        if hi < bound:
            continue
        result.append((max(lo, bound), hi))
    return result


def _union(a: list[tuple[int, int]], b: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not a:
        return b
    if not b:
        return a
    merged: list[tuple[int, int]] = []
    i = 0
    j = 0
    while i < len(a) or j < len(b):
        if j >= len(b) or (i < len(a) and a[i][0] <= b[j][0]):
            lo, hi = a[i]
            i += 1
        else:
            lo, hi = b[j]
            j += 1
        if merged and lo <= merged[-1][1] + 1:
            prev_lo, prev_hi = merged[-1]
            merged[-1] = (prev_lo, max(prev_hi, hi))
        else:
            merged.append((lo, hi))
    return merged


def part2(input: list[Instruction]) -> None:
    """Solve Part 2: Count all starting location IDs that yield item 2026.

    Objective & Logic:
        In Part 2, the logistics program maps an arbitrary integer location ID
        to an item number. We must count how many integer inputs `acc_0`
        result in `acc == 2026` after executing all instructions top to bottom.

    Algorithmic Approach & Data Structures:
        We invert the program by propagating the set of valid accumulator values
        backward from the final state `S = {[2026, 2026]}` to the beginning.
        Because every instruction is piecewise-affine with slope +1 or -1, the
        preimage of a finite union of closed integer intervals under any
        instruction is again a finite union of closed integer intervals.

        We represent the valid set as a sorted list of disjoint, non-adjacent
        closed intervals `(lo, hi)` (where `hi_k + 1 < lo_{k+1}`). For each
        instruction in reverse order:
        - `acc = acc + X`: preimage of `S` is `S - X`.
        - `acc = X - acc`: preimage of `S` is `X - S`.
        - Unconditional instructions directly transform `S`.
        - Conditional instructions (`if acc < Y` or `if acc > Y`) partition
          the preimage into two branches:
          * Taken branch: transformed `S` intersected with `acc < Y` (`<= Y-1`)
            or `acc > Y` (`>= Y+1`).
          * Not-taken branch: unchanged `S` intersected with `acc >= Y` or
            `acc <= Y`.
          The preimage is the coalesced union of both branches.

    Correctness & Edge Cases:
        - Starting from the bounded singleton `[2026, 2026]`, all intermediate
          and final sets remain bounded, so all integer solutions (including
          negative ones) are captured exactly without needing search bounds.
        - Merging overlapping and adjacent intervals (`lo <= prev_hi + 1`)
          prevents double-counting when both branches of a conditional map
          distinct inputs to the same output.
    """
    valid: list[tuple[int, int]] = [(2026, 2026)]
    for instr in reversed(input):
        if instr.op == "add":
            transformed = _shift(valid, -instr.operand)
        else:
            transformed = _reflect(valid, instr.operand)

        if instr.cond_op is None or instr.cond_val is None:
            valid = transformed
        elif instr.cond_op == "<":
            taken = _intersect_le(transformed, instr.cond_val - 1)
            not_taken = _intersect_ge(valid, instr.cond_val)
            valid = _union(taken, not_taken)
        else:  # instr.cond_op == ">"
            taken = _intersect_ge(transformed, instr.cond_val + 1)
            not_taken = _intersect_le(valid, instr.cond_val)
            valid = _union(taken, not_taken)

    print(sum(hi - lo + 1 for lo, hi in valid))
