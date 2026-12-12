"""Day 3: Foggy Forest"""

from pathlib import Path


def count_squares_basic(pos: tuple[int, int], candidates: list[tuple[int, int]]) -> int:
    out = 0
    px, py = pos
    for c in candidates:
        cx, cy = c
        if cx != px:  # Need to share one axis
            continue
        d = cy - py
        # Now check if the other two square point exist
        if (px + d, py) not in candidates or (px + d, cy) not in candidates:
            continue
        out += 1
    return out


def count_squares_rotated(
    pos: tuple[int, int], candidates: list[tuple[int, int]]
) -> int:
    out = 0
    px, py = pos

    for c in candidates:  # There's probably some fancy optimization I can do here, but I don't care enough :)
        # Our next candidate will *always* be to right (cx>=px) and below (cy>=py)
        cx, cy = c
        if cx < px or cy < py:
            continue
        dx = cx - px
        dy = cy - py

        other_a: tuple[int, int] = (cx - dy, cy + dx)
        if other_a not in candidates:
            continue
        other_b = (px - dy, py + dx)
        if other_b not in candidates:
            continue
        out += 1
    return out


def run(in_file: Path):
    with open(in_file, mode="r") as f:
        lines = [l.strip() for l in f if l.strip()]

    trees = []
    for y, row in enumerate(lines):
        for x, c in enumerate(row):
            if c != "#":
                continue
            trees.append((x, y))

    p1 = 0

    for i in range(len(trees) - 3):  # the last 3 trees cannot build a square
        # We are always evaluating the *top left* of a possible square, which means we cannot count a square twice.
        ix, iy = trees[i]
        candidates = []
        for jx, jy in trees[(i + 1) :]:
            if jx < ix:  # jy < iy can never happen, since we build based on rows.
                continue
            candidates.append((jx, jy))

        if len(candidates) < 3:  # Not enough to build a square!
            continue
        square_count = count_squares_basic((ix, iy), candidates)
        p1 += square_count

    p2 = 0
    for i in range(len(trees) - 3):  # the last 3 trees cannot build a square
        square_count = count_squares_rotated(trees[i], trees[(i + 1) :])
        p2 += square_count
    print("P1:", p1)
    print("P2:", p2)
