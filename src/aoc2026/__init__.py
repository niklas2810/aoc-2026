import argparse
import importlib
import importlib.util
from pathlib import Path


def validate(module: str, in_file: Path) -> str | None:
    """Return an error message if the day module or input file is missing."""
    if importlib.util.find_spec(module) is None:
        return f"module {module} does not exist"
    if not in_file.is_file():
        return f"input file {in_file} does not exist"
    return None


def main():
    parser = argparse.ArgumentParser(prog="aoc2026")
    parser.add_argument("day", type=int)
    parser.add_argument("--input", choices=["example", "real"], default="real")
    args = parser.parse_args()

    folder = "examples" if args.input == "example" else "real"
    module = f"aoc2026.d{args.day:02d}"
    in_file = Path("inputs") / folder / f"{args.day:02d}.txt"
    if error := validate(module, in_file):
        parser.error(error)
    importlib.import_module(module).run(in_file)
