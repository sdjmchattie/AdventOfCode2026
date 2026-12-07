from dataclasses import dataclass

from lib.types import PuzzleInput


@dataclass
class Instruction:
    name: str
    coord: tuple[int] | None
    relative_to: str | None
    relative_coord: tuple[int] | None
    between: tuple[str] | None

    @property
    def resolved(self) -> bool:
        return self.coord is not None


def prepare_input(file_content: list[str]) -> PuzzleInput:
    instructions = []
    for line in file_content:
        place, *rest = line.split(" ")
        if rest[1] == "at":
            instructions.append(
                Instruction(
                    name=place,
                    coord=tuple([int(i) for i in rest[2].split(",")]),
                    relative_to=None,
                    relative_coord=None,
                    between=None,
                )
            )
        elif rest[1] == "between":
            instructions.append(
                Instruction(
                    name=place,
                    coord=None,
                    relative_to=None,
                    relative_coord=None,
                    between=(rest[2], rest[4]),
                )
            )
        else:
            instructions.append(
                Instruction(
                    name=place,
                    coord=None,
                    relative_to=rest[3],
                    relative_coord=tuple(rest[1].split(",")),
                    between=None,
                )
            )

    return instructions


def resolve_instructions(input) -> None:
    resolved = {i.name: i for i in input if i.resolved}
    unresolved = list([i for i in input if not i.resolved])

    modified = True
    while modified:
        modified = False
        for instruction in unresolved:
            x = None
            y = None

            if instruction.relative_to in resolved.keys():
                relative = resolved[instruction.relative_to]
                x = eval(f"{relative.coord[0]}{instruction.relative_coord[0]}")
                y = eval(f"{relative.coord[1]}{instruction.relative_coord[1]}")
            elif instruction.between is not None and instruction.between[0] in resolved.keys() and instruction.between[1] in resolved.keys():
                between1 = resolved[instruction.between[0]]
                between2 = resolved[instruction.between[1]]

                if between1.coord is not None and between2.coord is not None:
                    x = (between1.coord[0] + between2.coord[0]) // 2
                    y = (between1.coord[1] + between2.coord[1]) // 2

            if x is not None and y is not None:
                instruction.coord = (x, y)
                unresolved.remove(instruction)
                resolved[instruction.name] = instruction
                modified = True


def part1(input: PuzzleInput) -> None:
    resolve_instructions(input)
    shovel = next(i for i in input if i.name == "SHOVEL")
    print(f"{shovel.coord[0]},{shovel.coord[1]}")


def part2(input: PuzzleInput) -> None:
    pass
