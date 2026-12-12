"""Day 6: Obscured Airfield"""

from dataclasses import dataclass
from fractions import Fraction
from math import isqrt
from pathlib import Path


def build_neighbors(raw_instructions: list[str]) -> dict[int, set[int]]:
    result: dict[int, set[int]] = {}
    for line in raw_instructions:
        assert "-" in line
        left_str, right_str = line.split("-", 1)
        left = int(left_str)
        right = [int(r) for r in right_str.split(",")]
        result.setdefault(left, set())
        for r in right:
            result[left].add(r)
            result.setdefault(r, set()).add(left)

    return result


def build_grid(field: dict[int, set[int]]) -> dict[int, tuple[int, int]]:
    size = isqrt(len(field))
    assert size**2 == len(field)  # Otherwise this isn't a square.
    coords: dict[int, tuple[int, int]] = {}

    # First off, build the first row (any corner works here).
    x = 0
    current = next(i for i in field if len(field[i]) == 2)  # any corner works here.
    row = []
    while True:
        coords[current] = (x, 0)
        row.append(current)
        if x > 0 and len(field[current]) == 2:
            break  # we found the next corner!
        neighbors = [
            n for n in field[current] if len(field[n]) < 4 and n not in coords
        ]  # Only keep ones in the row that aren't registered yet.
        if x > 0:
            assert len(neighbors) == 1  # Otherwise, we have an ambigous match.
        current = neighbors[0]
        x += 1
    assert x == size - 1  # Otherwise, we have an incomplete row.
    rows: list[list[int]] = [row]

    # Then, build each row after it.
    for i_row in range(1, size):
        last = rows[-1]
        current_row = []

        for x in range(size):
            above = last[x]
            neighbors = [n for n in field[above] if n not in coords]
            assert len(neighbors) == 1  # Otherwise, we have an ambigous match.
            current_row.append(neighbors[0])
            coords[neighbors[0]] = (x, i_row)

        rows.append(current_row)
    assert len(coords) == size**2  # Make sure we mapped everything.
    return coords


@dataclass(frozen=True)
class Mat2:
    """2x2 matrix, row-major:  [[a, b],
    [c, d]]"""

    a: Fraction
    b: Fraction
    c: Fraction
    d: Fraction

    @classmethod
    def from_columns(cls, col1: tuple[int, int], col2: tuple[int, int]) -> Mat2:
        return cls(
            Fraction(col1[0]), Fraction(col2[0]), Fraction(col1[1]), Fraction(col2[1])
        )

    def det(self) -> Fraction:
        return self.a * self.d - self.b * self.c

    def inverse(self) -> Mat2:
        det = self.det()
        if det == 0:
            raise ValueError("Singular matrix => Point 1,2,3 are weird")
        return Mat2(self.d / det, -self.b / det, -self.c / det, self.a / det)

    def __matmul__(self, other):
        if isinstance(other, Mat2):  # matrix @ matrix
            return Mat2(
                self.a * other.a + self.b * other.c,
                self.a * other.b + self.b * other.d,
                self.c * other.a + self.d * other.c,
                self.c * other.b + self.d * other.d,
            )
        x, y = other  # matrix @ vector
        return (self.a * x + self.b * y, self.c * x + self.d * y)


def solve_p1(field: dict[int, set[int]]) -> int:
    # Simple BFS to calculate min. distance from an edge.
    distance_from_corner: dict[int, int] = {}
    seen: set[int] = set()

    i = 0
    todo = {i for i in field if len(field[i]) == 2}
    while len(todo) > 0:
        current = [i for i in todo]
        todo = set()
        for c in current:
            seen.add(c)
            distance_from_corner[c] = i
        i += 1
        for c in current:
            new_neighbors = [n for n in field[c] if n not in seen]
            for n in new_neighbors:
                todo.add(n)
    # In theory, build_grid would work here too, but I like my BFS so I'm keeping it :)
    return max(distance_from_corner, key=lambda k: distance_from_corner[k])


def sub(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
    return (a[0] - b[0], a[1] - b[1])


def solve_p2(field: dict[int, set[int]]) -> tuple[int, int]:
    grid = build_grid(field)
    # g denominates our grid, t the target grid.
    g1 = grid[1]
    g2 = grid[2]
    g3 = grid[3]
    t1 = (47, 30)
    t2 = (29, 59)
    t3 = (56, 35)

    u = sub(g2, g1)
    w = sub(g3, g1)
    U = sub(t2, t1)
    W = sub(t3, t1)

    # Calculate a transformation matrix to apply.
    M = Mat2.from_columns(U, W) @ Mat2.from_columns(u, w).inverse()

    assert 2026 in grid
    g_2026 = grid[2026]
    d_to_t1: tuple[Fraction, Fraction] = M @ sub(g_2026, g1)
    # These should still be ints!
    assert d_to_t1[0].denominator == 1
    assert d_to_t1[1].denominator == 1
    return (int(t1[0] + d_to_t1[0]), int(t1[1] + d_to_t1[1]))


def run(in_file: Path):
    with open(in_file, mode="r") as f:
        raw_instructions = [l.strip() for l in f if l.strip()]
    field = build_neighbors(raw_instructions)

    p1 = solve_p1(field)
    print("P1", p1)
    p2 = solve_p2(field)
    print("P2", f"{p2[0]},{p2[1]}")
