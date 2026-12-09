# Bitmask Nonogram Blitz

A Python 3.13 standard-library solver that packs row and column line automata into bigint lanes, propagates forced cells to an exact fixed point, and writes the required `#`/`.` grid.

The v3 solver uses the smallest safe lane width for each orientation instead of fixed 29-bit lanes. It starts the fixed point directly from the packed automata rather than computing a separate overlap-seed pass: the first row and column sweeps are already full-line exact deductions, so the seed work is not duplicated. Forced black/white cells are extracted in the backward pass with lane-local sentinel subtraction, then propagated through monotonic possibility planes and dirty-orientation activation masks.

Verification performed on this worktree:

- `grade-local --driver docker --worktree` run twice: 100/100, both public cases passed, L1 regrade reproduced byte for byte both times.
- Correctness differential against the validated v2 solver: every 2x2 and 3x3 grid (528 cases) plus 180 randomized larger puzzles; no mismatches or invalid solutions. Explicit checks covered N=1 empty/full, all-empty, all-full, tightly packed, and alternating clues.
- In the pinned Python 3.13.17 image, the 28-case local corpus ran in 87.97 ms best / 98.09 ms mean CPU in-process, versus 91.29 ms best / 116.83 ms mean for the v2 solver and 174.17 ms best for the original scalar solver.
- In the same pinned image, a repeated compile + solve + file-I/O probe on corpus case `c00` (excluding interpreter startup) measured 7.31 ms best / 8.84 ms median for v3 versus 8.02 ms best / 9.55 ms median for v2.

The implementation has no dependencies outside the Python standard library. Its entrypoint is root `main.py`; it reads `/input/<id>.in` and writes `/output/<id>.out` exactly as the pack requires.

[![make.fun · u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee](https://make.fun/badge/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee.svg)](https://make.fun/bounty/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee)
[![rank](https://make.fun/badge/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee/verrysimatupang99/makefun-hamsyh-nonogram-12081758/rank.svg)](https://make.fun/bounty/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee/leaderboard?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee)
[![reward](https://make.fun/badge/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee/verrysimatupang99/makefun-hamsyh-nonogram-12081758/reward.svg)](https://make.fun/bounty/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee)
