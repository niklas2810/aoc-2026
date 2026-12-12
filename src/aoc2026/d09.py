"""Day 9: Peaceful Parlor"""

import sys
from collections.abc import Generator
from pathlib import Path

COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
DIRECTIONS = [(-1, 0), (0, -1), (0, 1), (1, 0)]
NEIGHBORS = {
    "|": [(0, -1), (0, 1)],
    "-": [(-1, 0), (1, 0)],
    "L": [(1, 0), (0, -1)],
    "7": [(-1, 0), (0, 1)],
    "J": [(-1, 0), (0, -1)],
    "F": [(1, 0), (0, 1)],
}

Grid = list[list[str]]
Pos = tuple[int, int]


def calc_score(lines: Grid) -> int:
    out = 0

    for y, line in enumerate(lines):
        for x, c in enumerate(line):
            if c not in COST:
                continue
            factor = 1 + y + x * 1000
            out += COST[c] * factor
    return out


def constraints_for(lines: Grid, pos: Pos) -> Generator[bool | None]:
    # yields in consistent order: left, up, down, right; None means no info; True means must connect; False means must not connect
    x, y = pos

    for dx, dy in DIRECTIONS:
        cx, cy = x + dx, y + dy
        # print(f"{pos} => {(cx, cy)}")
        if not (0 <= cx < len(lines[0]) and 0 <= cy < len(lines)):
            yield False
            continue

        n = lines[cy][cx]
        if n == ".":
            yield None
        else:
            yield (-dx, -dy) in NEIGHBORS.get(n, [])


def get_loop_length(lines: Grid, pos: Pos) -> int | None:
    """
    Returns int if it is a closed loop (=loop length), otherwise None.
    """
    seen = set()
    todo = {pos}

    while todo:
        x, y = todo.pop()
        seen.add((x, y))
        symbol = lines[y][x]

        if symbol not in NEIGHBORS:  # We landed on an empty/blocked field.
            return None
        neighbors = [(x + dx, y + dy) for dx, dy in NEIGHBORS[symbol]]
        for n in neighbors:
            if n not in seen:
                todo.add(n)

    return len(seen)


def is_allowed(constraints: list[bool | None], symbol: str) -> bool:
    neighbors = NEIGHBORS[symbol]
    # if True constraint, the direction MUST be in neighbors.
    # if False constraint, the direction MUST NOT be in neighbors.
    return all(
        required is None or required == (direction in neighbors)
        for direction, required in zip(DIRECTIONS, constraints, strict=True)
    )


def options_for(lines: Grid, pos: Pos) -> list[str]:
    constraints = list(constraints_for(lines, pos))
    return [c for c in COST if is_allowed(constraints, c)]


def get_char_for(lines: Grid, pos: Pos) -> str | None:
    options = options_for(lines, pos)
    if not options:
        raise ValueError("Invalid grid state")  # Not possible to place
    if len(options) > 1:
        return None  # We don't fully know what to place here.
    return options[0]


def auto_place(lines: Grid) -> bool:
    changed = False
    for y, line in enumerate(lines):
        for x, c in enumerate(line):
            if c != ".":
                continue  # Already taken
            required = get_char_for(lines, (x, y))
            if required is not None:
                # print(f"{(x,y)} => {required}")
                lines[y][x] = required
                changed = True

    return changed


def solve_p1(lines: Grid) -> int:
    while auto_place(lines):
        continue
    return calc_score(lines)


def get_next(lines: Grid) -> Pos | None:
    for y in range(len(lines)):
        for x in range(len(lines[y])):
            if lines[y][x] == ".":
                return (x, y)
    return None


def solve_recursive(lines: Grid, target_loop_length: int) -> bool:
    pos = get_next(lines)
    if pos is None:
        return True
    options = options_for(lines, pos)
    for option in options:
        lines[pos[1]][pos[0]] = option
        loop_length = get_loop_length(lines, pos)
        if loop_length and loop_length < target_loop_length:
            continue  # We have created a closed loop; this is now impossible!
        if solve_recursive(lines, target_loop_length):
            return True

    lines[pos[1]][pos[0]] = "."
    return False


def solve_p2(lines: Grid) -> int:
    empty_count = sum(c == "." for row in lines for c in row)
    if (
        empty_count > sys.getrecursionlimit()
    ):  # The large example has roughly 2k unknowns, which would hit Pythons default recursion limit.
        # Yes, that's ugly :)
        sys.setrecursionlimit(empty_count + 10)

    loop_length = sum(c != "#" for row in lines for c in row)
    done = solve_recursive(lines, loop_length)
    if not done:
        raise ValueError("Could not solve mainboard.")

    return calc_score(lines)


def run(in_file: Path):
    with open(in_file, mode="r") as f:
        lines = [[c for c in line.strip()] for line in f if line.strip()]

    for i in range(1, len(lines)):
        assert len(lines[i]) == len(lines[0]), "Non-uniform mainboard"

    p1 = solve_p1(lines)
    print("P1", p1)

    # We can save some work by re-using the p1 result, since that filled out obvious picks already.
    p2 = solve_p2(lines)
    print("P2", p2)
