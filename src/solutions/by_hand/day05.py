from collections import deque
from collections.abc import Callable

from lib.types import PuzzleInput


def _append_func(val: str) -> Callable[[str], str]:
    def func(x: str) -> str:
        if x == "0":
            return val

        return x + val

    return func


def _prod_func(val: str) -> Callable[[str], str]:
    def func(x: str) -> str:
        return str(int(x) * int(val))

    return func


def _div_func(val: str) -> Callable[[str], str]:
    def func(x: str) -> str:
        return str(int(x) // int(val))

    return func


def _oct_func() -> Callable[[str], str]:
    def func(x: str) -> str:
        return oct(int(x))[2:]

    return func


def _bksp_func() -> Callable[[str], str]:
    def func(x: str) -> str:
        if len(x) == 1:
            return "0"

        return x[:-1]

    return func


def _replace_func(find: str, replace: str):
    def func(x: str):
        return x.replace(find, replace)

    return func


def prepare_input(file_content: list[str]) -> PuzzleInput:
    functions = []
    for button_spec in file_content[0].split(" "):
        button_spec = button_spec.replace("[", "").replace("]", "")

        if len(button_spec) == 1:
            functions.append(_append_func(button_spec))
        elif button_spec[0] == "*":
            functions.append(_prod_func(button_spec[1]))
        elif button_spec[0] == "/":
            functions.append(_div_func(button_spec[1]))
        elif button_spec == "oct":
            functions.append(_oct_func())
        elif button_spec == "bksp":
            functions.append(_bksp_func())
        else:
            functions.append(_replace_func(button_spec[0], button_spec[3]))

    return functions


def reachable_values(
    button_funcs: list[Callable], max_presses: int = 9**10, max_digits: int = 9**10
) -> set[int]:
    reachable = {0}
    queue = deque((("0", max_presses),))
    while queue:
        val, remaining = queue.pop()
        remaining -= 1
        for func in button_funcs:
            new_val = func(val)
            if len(new_val) > max_digits:
                continue

            new_val_int = int(new_val)
            if new_val_int in reachable:
                continue

            reachable.add(new_val_int)
            if remaining > 0:
                queue.append((new_val, remaining))

    return reachable


def part1(input: PuzzleInput) -> None:
    print(sum(reachable_values(input, max_presses=3)))


def part2(input: PuzzleInput) -> None:
    print(sum(reachable_values(input, max_digits=4)))
