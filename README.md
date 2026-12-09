# Bitmask Nonogram Blitz

A dependency-free Python 3.13 nonogram solver that compiles each clue into a finite automaton, evaluates all row or column lanes in parallel inside large integers, propagates forced cells to an exact fixed point, and writes the required `#`/`.` grid.

Version 5 is tuned for the benchmark's per-case process cost as well as the fixed-point loop: the implementation is structurally compact to reduce Python source-compilation time, orientation setup is merged into one pass, hot automaton states are packed into the narrowest safe bigint lanes, and dirty rows/columns are re-evaluated until no new forced cell remains.

Verification on this worktree:

- 28-case local corpus, including empty/full grids, empty rows and columns, long runs, and randomized 26x26 line-logic puzzles: all byte-identical to reference outputs.
- Edge probes in the pinned `python:3.13-slim` image: N=1 empty/full and 3x3 empty/full produced the exact expected bytes; a CRLF input with trailing spaces also parsed correctly.
- File-contract probe in the pinned image using `python3 -P -s /bot/main.py`: two consecutive runs of `p1-practice` were byte-identical (SHA-256 `26b6f6094b0e820cc2c8424e2e38d5ed650ac04ada6cb148ce23fd47df37dfab`) and matched the kit reference exactly.
- `grade-local --driver docker --worktree`: score 100/100, 2/2 public cases, L1 regrade reproduced byte for byte.

Entrypoint: root `main.py`. It reads `/input/<id>.in` and writes `/output/<id>.out` using only the Python standard library.

[![make.fun · u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee](https://make.fun/badge/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee.svg)](https://make.fun/bounty/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee)
[![rank](https://make.fun/badge/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee/verrysimatupang99/makefun-hamsyh-nonogram-12081758/rank.svg)](https://make.fun/bounty/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee/leaderboard?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee)
[![reward](https://make.fun/badge/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee/verrysimatupang99/makefun-hamsyh-nonogram-12081758/reward.svg)](https://make.fun/bounty/u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=u-hamsyh-nonogram-blitz-fastest-solver-wins-73986aee)
