"""Day 7: Lava Flows"""
from pathlib import Path

import z3


def run(in_file: Path) -> None:
    """
    Sigh.... Using z3 feels like cheating, but I don't really have the nerves to code up my own equation solver right now.

    This is now basically just a parser for the input file, which puts this into a z3 solver, and then solves for unknowns (SHOVEL/X).
    """
    solver = z3.Solver()
    pos: dict[str, tuple[z3.ArithRef, z3.ArithRef]] = {}

    def p(name: str) -> tuple[z3.ArithRef, z3.ArithRef]:
        if name not in pos:
            pos[name] = (z3.Real(f"{name}_x"), z3.Real(f"{name}_y"))
        return pos[name]

    for line in in_file.read_text().splitlines():
        match line.split():
            case []:
                continue
            case [name, "is", "at", coords]:
                x, y = map(int, coords.split(","))
                solver.add(p(name)[0] == x, p(name)[1] == y)
            case [name, "is", delta, "from", rel]:
                dx, dy = map(int, delta.split(","))
                solver.add(p(name)[0] == p(rel)[0] + dx,
                           p(name)[1] == p(rel)[1] + dy)
            case [name, "is", "between", a, "and", b]:
                for i in (0, 1):
                    solver.add(2 * p(name)[i] == p(a)[i] + p(b)[i])
            case _:
                raise ValueError(f"Unknown statement: {line}")

        result = solver.check()
    
    assert result == z3.sat, (result, solver.reason_unknown())
    model = solver.model()

    for part, name in (("P1", "SHOVEL"), ("P2", "X")):
        if name not in pos:
            raise ValueError(f"Unknown location: {name}")
        px, py = pos[name]
        fx = model.eval(px).as_fraction()
        fy = model.eval(py).as_fraction()
        assert fx.denominator == fy.denominator == 1, f"{name} at {fx},{fy}"
        x, y = int(fx), int(fy)

        solver.push()
        solver.add(z3.Or(px != x, py != y))
        assert solver.check() == z3.unsat, f"{name} is not unique"
        solver.pop()

        print(part, f"{x},{y}")