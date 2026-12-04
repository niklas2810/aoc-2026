# Advent of Code 2026

Here we go again :) No clue how much I will do this year, just following a few basic goals I set for myself:

1. Have fun!
2. Don't care about code quality (if it works, it works) - Things *will* be ugly and unreadable.
3. Don't rely on Claude to solve things for me (Googling/Using AI for syntax help is fine)

## Running

I have a basic project setup with `uv`. 

```
$ uv sync
$ uv run aoc2026 --help           
usage: aoc2026 [-h] [--input {example,real}] day

positional arguments:
  day

options:
  -h, --help            show this help message and exit
  --input {example,real}
```

Input files are _not_ tracked in Git and should be placed in the `inputs` folder.

`ruff` and `ty` are installed as the only dependencies, let's see if I actually run them :)

I have them installed as VS Code extensions though, so I'll see warnings + errors there!
