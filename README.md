# Bitmask Nonogram Blitz

A Python 3.13 standard-library solver that packs row and column automata into bigint lanes, propagates their forced cells to a fixed point, and emits the exact nonogram grid.

The solver uses 29-bit lanes inside Python integers so one forward/backward automaton pass can constrain many rows or columns at once. Overlap seeds, monotonic black/white possibility planes, and orientation-synchronous propagation keep the implementation exact while avoiding per-line Python loops in the hot path.

Verification in the pinned Python 3.13.17 grader image: `grade-local --driver docker --worktree` scores 100/100 on both dev cases with byte-identical regrading; a 28-case local corpus runs in 81.94 ms best-case CPU, versus 162.18 ms for the inherited scalar solver. Differential checks covered every 2x2 and 3x3 grid plus 708 randomized cases, with explicit empty, full, single-cell, and irregular-spacing file tests.

[![make.fun · u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee](https://make.fun/badge/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee.svg)](https://make.fun/bounty/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee)
[![rank](https://make.fun/badge/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee/verrysimatupang99/makefun-hamsyh-nonogram-12081758/rank.svg)](https://make.fun/bounty/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee/leaderboard?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee)
[![reward](https://make.fun/badge/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee/verrysimatupang99/makefun-hamsyh-nonogram-12081758/reward.svg)](https://make.fun/bounty/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee)
