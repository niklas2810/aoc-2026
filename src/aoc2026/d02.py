"""Day 2: Fulminating Farmland"""
import sys
from collections import Counter
from pathlib import Path

ORDER = ['r', 'o', 'y', 'g', 'b', 'v']

def run_program(prg: str):
    
    distance = 0
    
    i = 0
    for c in prg:
        if c not in ORDER:
            print("UNRECOGNIZED", c)
            sys.exit(1)
        target = ORDER.index(c)
        
        if i < target:
            diff = target - i
        else:
            diff = len(ORDER) - i + target

        #print(f"{c} ({i} -> {target}): {diff}")
        distance += diff
        i = target
    print("=>", distance)

def char_counts(s: str) -> dict[str, int]:
    return dict(Counter(s))

def optimize_program(prg: str) -> str:
    keys = char_counts(prg)
    for k in keys:
        if k not in ORDER:
            print("UNRECOGNIZED", k)
            sys.exit(1)
    print(keys)
    

    out= ""
    # We *always* want to maximize r (index 0) first, then go back.
    ii = 0
    for di in range(len(ORDER)):
        i = (ii - di) % len(ORDER)
        c = ORDER[i]
        if c not in keys:
            continue
        out += c * keys[c]

    return out


def run(in_file: Path):
    with open(in_file, mode='r') as f:
        programs = [l for l in f if l.strip()]
    

    print("============ P01 =================")
    for program in programs:
        run_program(program.strip())

    print("============ P02 ================")
    for program in programs:
        prg = optimize_program(program.strip())
        print(prg)
        run_program(prg)


