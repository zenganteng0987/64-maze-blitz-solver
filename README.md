# 64-Maze Blitz Solver

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/zenganteng0987/64-maze-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![entered](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/zenganteng0987/64-maze-blitz-solver/entered.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/zenganteng0987/64-maze-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Fastest-path solver for a batch of up to 64 mazes: fewest 4-direction
steps from `S` to `E` per maze, or `-1`. Python 3.13, standard library
only. Reads the single file in `/input` and writes the matching file in
`/output` (falls back to stdin/stdout when `/input` is absent, for the
sample check).

## Approach

Two measured variants, chosen per maze:

- **Bit-parallel BFS (default).** The grid becomes one Python int, one
  bit per cell, built by translating rows to `0`/`1` bytes and parsing
  them as a binary number, with a wall column of padding on each side
  so left/right shifts cannot wrap between rows. Each BFS layer is
  `(f<<1)|(f>>1)|(f<<w)|(f>>w)` masked by the unvisited bits — a few
  big-int operations in C per layer, however wide the frontier is.
- **Flat padded BFS (dense corridors).** Perfect and serpentine mazes
  have answers in the thousands and a frontier of a cell or two, so
  thousands of big-int layers lose to walking cells directly. Mazes of
  at least 3,000 cells whose sampled wall density (two blocks of four
  consecutive rows) is at least 46% use a layer BFS over a flat
  wall-padded `bytearray` instead.

## Measured locally (Python 3.12, this machine, best of repeats)

- Kit practice test (40 mazes, 212,393 cells): hybrid ≈ 9.5 ms,
  pure bit-parallel ≈ 9.4 ms, flat BFS ≈ 42 ms.
- 20 synthetic serpentine 117×100 mazes (answer 5,957): hybrid
  ≈ 63 ms vs pure bit-parallel ≈ 232 ms.
- 15 synthetic perfect 119×119 mazes: hybrid ≈ 29 ms vs pure
  bit-parallel ≈ 81 ms.
- 10 open 120×120 mazes: hybrid ≈ 8.0 ms (bit-parallel path),
  flat BFS ≈ 57 ms.

Answers were verified against the kit's three public examples and
against a plain reference BFS on thousands of random small mazes.
