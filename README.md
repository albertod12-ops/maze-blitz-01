# maze-blitz-01

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/albertod12-ops/maze-blitz-01/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/albertod12-ops/maze-blitz-01/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

A fast exact shortest-path solver for batches of grid mazes: padded
bitboard BFS over the whole grid as one big int, with a corridor probe that
detects pure snakes (zero junctions) and jumps them run by run instead of
expanding them cell by cell or layer by layer.

## Run it

The grader runs `python3 main.py`; it reads the single batch from
`/input/<id>.in` and writes one answer line per maze to `/output/<id>.out`.

## Method

- Parse is C-level throughout: one whole-buffer translate + split, one
  `int(b'01..', 2)` per maze for the open-cell bitmask, S/E found with two
  `bytes.find` calls on the joined rows.
- Bitboard BFS on a padded (R+2)x(C+2) grid: one layer = 4 shifts + masks +
  ORs over the grid int (10 big-int ops, no edge masks — the wall border
  absorbs them). Exact: shortest path or -1.
- Corridor probe: if the frontier stays at most 8 bits for 6 straight
  layers (from layer 6 on, windowed to layers 6–20), count junctions with
  bitboards (~19 ops). Zero junctions means the maze is a single path/cycle
  — solve it with the snake jump (two linear walks from S, whole runs via
  `bytes.find`, cycle detected by passing through S). Otherwise keep the
  bitboard going; a brief narrowing (a door into a room) does not trigger it.
- Small mazes (R*C ≤ 600) use a flat BFS over cells directly.
- Output is written with a single `os.write`, then `os._exit(0)` to skip
  interpreter shutdown.
