"""Day 8: Word Pass"""

from math import isqrt
from pathlib import Path


def solve_p1(seed: str, start: int, length: int) -> str:
    # Yes, this is terribly inefficient, you could theoretically use solve_p2 for p1 as well :)
    target = start + length + 1
    chars = [""] * target
    for i, c in enumerate(seed):
        chars[i] = c
    step = 1
    to_i = len(seed)
    while chars[-1] == "":
        diff = target - to_i
        for i in range(min(step, diff)):
            copy_i = (step - 1) * 2 - i

            chars[to_i + i] = chars[copy_i]
        to_i += step
        step += 1

    out = "".join([n for n in chars[start - 1 : start + length - 1]])
    return out


def calc_shifted_index(i: int, slen: int) -> int:
    if i < slen:
        return i  # We found our final index!

    # Largest step k with k*(k+1)/2 <= n, where n = i - slen
    # (floor of the root of k**2 + k - 2n = 0)
    n = i - slen
    d = 8 * n + 1  # discriminant of our quadratic function
    step = (isqrt(d) - 1) // 2

    step_start = slen + step * (step + 1) // 2
    offset = int(i - step_start)
    prev_i = 2 * step - offset
    return calc_shifted_index(prev_i, slen)


def solve_p2(seed: str, start: int, length: int) -> str:
    out = ""
    for i in range(start - 1, start + length - 1):
        rotated_i = calc_shifted_index(i, len(seed))
        out += seed[rotated_i]
    return out


def run(in_file: Path):
    with open(in_file, mode="r") as f:
        lines = [l.strip() for l in f if l.strip()]

    assert len(lines) == 3, "Unexpected input file format"
    seed = lines[0].split(" ")[1]
    start = int(lines[1].split(":")[1])
    length = int(lines[2].split(":")[1])

    p1 = solve_p1(seed, start, length)
    print("P1", p1)

    I_HATE_ELVES = 100000000000000
    p2 = solve_p2(seed, start + I_HATE_ELVES, length)
    print("P2", p2)
