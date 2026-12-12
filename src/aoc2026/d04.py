"""Day 4: Perilous Pier"""

from pathlib import Path

PLACERHOLDER = "?"


def test_options(barcode: str, length: int) -> str | None:
    options = []
    for i in range(length):
        # We can be greedy here: we can check the alphabet at each i and find distinct mathces
        indeces = list(range(i, len(barcode), length))
        chars = {barcode[j] for j in indeces}
        chars.discard(PLACERHOLDER)
        if len(chars) > 1:
            return None  # This is now impossible; two chars must be at the same place => impossible length!

        options.append(chars.pop() if chars else "r")
    return "".join(options)


def solve(barcode: str) -> str:
    unique_chars = set(barcode)
    unique_chars.discard(PLACERHOLDER)
    if len(unique_chars) == 0:
        return "r"

    min_length = len(
        unique_chars
    )  # We must have *at least* as many characters as the barcode has unique characters.
    for i in range(min_length, len(barcode)):
        result = test_options(barcode, i)
        if result is not None:
            return result

    return barcode.replace(PLACERHOLDER, unique_chars.pop())


def run(in_file: Path):
    with open(in_file, mode="r") as f:
        barcodes = [l.strip() for l in f if l.strip()]

    p1 = 0
    for barcode in barcodes:
        instructions = solve(barcode)
        # print(f"{barcode} => {instructions} ({len(instructions)})")
        p1 += len(instructions)
    print("P1", p1)

    long_barcode = "".join(barcodes)
    instructions = solve(long_barcode)
    print("P2", len(instructions))
