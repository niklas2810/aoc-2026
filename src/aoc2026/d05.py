"""Day 5: Rhythmic Factory"""

import sys
from collections.abc import Callable, Generator
from pathlib import Path

type Button = Callable[[int], int]


def parse_button(btn: str) -> Button:
    if btn == "oct":
        return lambda x: int(format(x, "o"))
    if btn == "bksp":
        return lambda x: int(x / 10)
    if btn.isdigit():
        app = int(btn)
        return lambda x: x * 10 + app
    if btn.startswith("*") and btn[1:].isdigit():
        mul = int(btn[1:])
        return lambda x: x * mul
    if btn.startswith("/") and btn[1:].isdigit():
        div = int(btn[1:])
        return lambda x: int(x / div)
    if "->" in btn:
        left = btn[: btn.index("->")]
        right = btn[btn.index("->") + 2 :]
        if not left.isdigit() or not right.isdigit():
            raise RuntimeError(f"Invalid button: {btn}")
        return lambda x: int(str(x).replace(left, right))

    raise RuntimeError(f"Invalid button: {btn}")


def parse_buttons(program: str) -> list[Button]:
    btns = program.replace("[", "").replace("]", "").split(" ")
    return [parse_button(btn) for btn in btns]


def generate_options(buttons: list[Button], curr=0, i=0) -> Generator[int]:
    if i >= 3:
        return
    for btn in buttons:
        new_curr = btn(curr)
        yield new_curr
        yield from generate_options(buttons, new_curr, i + 1)


def generate_options_p2(
    buttons: list[Button], seen: set[int], limit=9999, curr=0
) -> Generator[int]:
    for btn in buttons:
        new_curr = btn(curr)
        if new_curr > limit or new_curr in seen:
            continue
        seen.add(new_curr)
        yield new_curr
        yield from generate_options_p2(buttons, seen, limit, new_curr)


def solve_p1(buttons: list[Button]) -> int:
    return sum(set(generate_options(buttons)))


def solve_p2(buttons: list[Button]) -> int:
    sys.setrecursionlimit(5_000)  # Yes, I'm serious.
    return sum(generate_options_p2(buttons, {0}))


def run(in_file: Path):
    with open(in_file, mode="r") as f:
        program = f.read().strip()

    buttons = parse_buttons(program)
    print("P1", solve_p1(buttons))
    print("p2", solve_p2(buttons))
