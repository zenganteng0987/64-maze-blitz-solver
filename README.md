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

The batch is parsed by byte offsets, so each maze stays one block of
the original input and its newline bytes double as the wall column
that keeps left/right steps from wrapping between rows. Two measured
searches, chosen per maze by sampled wall density:

- **Bit-parallel BFS (default).** Translating the block to `0`/`1`
  bytes and parsing it as a binary number gives one Python int, one
  bit per cell. Each BFS layer is `(f<<1)|(f>>1)|(f<<w)|(f>>w)`
  masked by the unvisited bits — a few big-int operations in C per
  layer, however wide the frontier is. If the search is still going
  after 256 layers with a narrow frontier (a long corridor the
  density sample missed), the unvisited bits are converted back to a
  flat grid and the search finishes cell by cell.
- **Flat BFS (dense corridors).** Perfect and serpentine mazes have
  answers in the thousands and a frontier of a cell or two, so
  thousands of big-int layers lose to walking cells directly. Mazes of
  at least 3,000 cells whose sampled wall density (two blocks of four
  consecutive rows) is at least 46% use a layer BFS over the block as
  a flat list grid, newline column turned to walls.

## Measured locally (this machine, best of repeats, CPU time)

Held-out synthetic sets shaped like the hidden families (open,
random, dense, rooms, pocket, serpentine/spiral, perfect/braided,
small, plus the kit practice and edge examples), V2 against the
previous submitted version: ≈ 111.5 ms total against ≈ 126.4 ms
(≈ 12% faster), winning or tying on nearly every family; kit
practice test ≈ 8.6 ms.

Answers were verified against the kit's three public examples and
against a plain reference BFS on hundreds of random batches
(including 2×120 / 120×2 shapes, no trailing newline, and CRLF).
