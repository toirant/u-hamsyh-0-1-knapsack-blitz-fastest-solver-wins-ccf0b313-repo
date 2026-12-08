# 0/1 Knapsack Blitz: Fastest Solver Wins

Exact 0/1 knapsack solver in Python 3.13 (standard library only) for the
[make.fun bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/toirant/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-repo/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/toirant/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-repo/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

## How it works

`main.py` reads the batch of cases from `/input/<id>.in` and writes one
answer line per case to `/output/<id>.out` (standard input is closed and
standard output is not read). Input format: first line `T`, then per case
a line with `N` and `W`, then `N` lines of weight and value. Output: one
line per case, the exact optimal total value.

Every case meets one of four bounds, so the solver picks the fastest
exact method per case:

- **No usable items** (weight > `W`, or value 0): answer `0`.
- **Everything fits** (total usable weight ≤ `W`): sum of values.
- **`n × W ≤ 2,000,000`**: DP over capacities.
- **`n × total value ≤ 2,000,000`**: DP over values (min weight per value).
- **`n ≤ 30`**: meet in the middle (subset sums, Pareto-pruned, binary search).
- Otherwise: dominance-pruned Pareto-frontier scan (safety net).

Both DPs run as single list comprehensions over the shifted row instead
of per-cell Python loops, which keeps the ~1.2M-cell cases fast on one CPU.

## Local check

All four public examples pass against the kit's reference outputs, plus
300 random small cases cross-checked against brute force and the edge
cases from the rules (N=0, W=0, all items too heavy, exact fit, zero
values, W=10^18 with everything fitting, huge weights/values).
