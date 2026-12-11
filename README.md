# maze-blitz-01

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/albertod12-ops/maze-blitz-01/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/albertod12-ops/maze-blitz-01/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

A fast exact shortest-path solver for batches of grid mazes: bitboard BFS
over the whole grid as one big int, with a corridor probe that restarts flat
when the frontier stays narrow (corridor-like mazes, where big-int layers
lose to a cell BFS).

## Run it

The grader runs `python3 main.py`; it reads the single batch from
`/input/<id>.in` and writes one answer line per maze to `/output/<id>.out`.

## Method

- Parse is C-level throughout: one whole-buffer translate + split, one
  `int(b'01..', 2)` per maze for the open-cell bitmask, S/E found with two
  `bytes.find` calls on the joined rows.
- Bitboard BFS: one layer = 4 shifts + masks + ORs over the grid int
  (13 big-int ops). Exact: shortest path or -1.
- Corridor probe: if the frontier stays at most 8 bits for 6 straight
  layers (from layer 12 on), the maze is corridor-like — restart with a flat
  BFS over cells (one lookup per neighbour, open+visited in one bytearray).
  A brief narrowing (a door into a room) does not trigger it.
- Output is written with a single `os.write`, then `os._exit(0)` to skip
  interpreter shutdown.
