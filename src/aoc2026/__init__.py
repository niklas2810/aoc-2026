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


DAY_TEMPLATE = '''"""Day {day}: {title}"""

from pathlib import Path


def run(in_file: Path):
    pass
'''


def setup():
    parser = argparse.ArgumentParser(prog="setup")
    parser.add_argument("day", type=int)
    parser.add_argument("title")
    args = parser.parse_args()

    day_file = Path(__file__).parent / f"d{args.day:02d}.py"
    if day_file.exists():
        parser.error(f"{day_file} already exists")
    day_file.write_text(
        DAY_TEMPLATE.format(day=args.day, title=args.title), encoding="utf-8"
    )
    print(f"created {day_file}")
