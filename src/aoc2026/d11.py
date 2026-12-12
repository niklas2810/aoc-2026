"""Day 11: Sprawling Warehouse"""

from collections.abc import Callable
from pathlib import Path


def instr(a: str, op: str, b: str) -> Callable[[int], int]:
    match op:
        case "+":
            return lambda x: x + int(b) if a == "acc" else x + int(a)
        case "-":
            return lambda x: x - int(b) if a == "acc" else int(a) - x
        case _:
            raise ValueError(f"Unsupported operator {op}")


def cond_instr(a: str, op: str, b: str, comp: str, c: str) -> Callable[[int], int]:
    base_op = instr(a, op, b)
    match comp:
        case "<":
            return lambda x: base_op(x) if x < int(c) else x
        case ">":
            return lambda x: base_op(x) if x > int(c) else x
        case _:
            raise ValueError(f"Unsupported comparator {comp}")


def solve_p1(instrs) -> int:
    acc = 2026
    for i in instrs:
        acc = i(acc)
    return acc


def run(in_file: Path):
    instructions = []
    for line in in_file.read_text().splitlines():
        match line.split():
            case []:
                continue
            case ["acc", "=", a, op, b]:
                instructions.append(instr(a, op, b))
            case ["acc", "=", a, op, b, "if", "acc", comp, c]:
                instructions.append(cond_instr(a, op, b, comp, c))
            case _:
                raise ValueError(f"Unsupported operation {line}")

    p1 = solve_p1(instructions)
    print("P1", p1)

    # I'm not doing part 2. In theory, I'd have to do a reverse expansion, find possible solution intervals..#
    # But that it a big hustle I have no motivation for right now :)
