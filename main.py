"""0/1 Knapsack Blitz -- exact solver, fastest method per case.

Reads one batch of knapsack cases from /input/<id>.in and writes one
answer line per case to /output/<id>.out. Standard input is closed and
standard output is not read, so this program never touches either.

Per case, with n = number of usable items (weight <= W, value > 0):
  * no usable items            -> 0
  * total usable weight <= W   -> sum of values (they all fit)
  * n * W <= 2,000,000         -> DP over capacities (cheapest of the two DPs)
  * n * total value <= 2e6     -> DP over values
  * n <= 30                    -> meet in the middle
  * otherwise                  -> Pareto-frontier scan (safety net; the
                                  rules guarantee one of the above holds)
Both DPs use C-speed list operations (slice + map) instead of per-cell
Python loops, which is what makes the 1.2M-cell cases fast.
"""

import os
import sys
from bisect import bisect_right

INF = 10 ** 30
CELL_LIMIT = 2_000_000


def dp_capacity(items, W):
    """Max value with capacity W. items: list of (weight, value)."""
    dp = [0] * (W + 1)
    for w, v in items:
        # dp[c] = max(dp[c], dp[c - w] + v) for c >= w, as one comprehension
        # over the shifted row (fastest of the shapes benchmarked).
        dp[w:] = [a if a >= b else b
                  for a, b in zip(dp[w:], (x + v for x in dp[:W + 1 - w]))]
    return dp[W]


def dp_value(items, total_v, W):
    """Max value: dp[v] = min weight achieving value v, then best v with
    weight <= W."""
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        cand = [x + w for x in dp[:total_v + 1 - v]]
        dp[v:] = [a if a <= b else b for a, b in zip(dp[v:], cand)]
    for val in range(total_v, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def solve_case(raw_items, W):
    """Exact optimum for one case. raw_items: list of (weight, value)."""
    # Drop items that can never be taken (too heavy) and items worth
    # nothing (they can never raise the total value).
    items = [(w, v) for w, v in raw_items if w <= W and v > 0]
    if not items:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    n = len(items)
    cap_cost = n * W
    val_cost = n * total_v
    if cap_cost <= CELL_LIMIT and cap_cost <= val_cost:
        return dp_capacity(items, W)
    if val_cost <= CELL_LIMIT:
        return dp_value(items, total_v, W)
    if n <= 30:
        return meet_in_middle(items, W)
    return pareto(items, W)


def _subsets_pruned(part, W):
    """All (weight, value) subset sums of part with weight <= W, pruned
    to the Pareto frontier: increasing weight, strictly increasing value."""
    res = [(0, 0)]
    for w, v in part:
        res += [(sw + w, sv + v) for sw, sv in res if sw + w <= W]
    res.sort()
    pruned = []
    best = -1
    for sw, sv in res:
        if sv > best:
            best = sv
            pruned.append((sw, sv))
    return pruned


def meet_in_middle(items, W):
    """Exact optimum for n <= 30 via meet in the middle."""
    half = len(items) // 2
    left = _subsets_pruned(items[:half], W)
    right = _subsets_pruned(items[half:], W)
    r_weights = [sw for sw, _ in right]
    r_values = [sv for _, sv in right]
    ans = 0
    for sw, sv in left:
        i = bisect_right(r_weights, W - sw) - 1
        if i >= 0:
            tot = sv + r_values[i]
            if tot > ans:
                ans = tot
    return ans


def pareto(items, W):
    """Exact optimum via the dominance-pruned (weight, value) frontier.
    Safety net for cases meeting none of the other bounds."""
    frontier = [(0, 0)]
    for w, v in items:
        cand = [(sw + w, sv + v) for sw, sv in frontier if sw + w <= W]
        merged = sorted(frontier + cand)
        new = []
        best = -1
        for sw, sv in merged:
            if sv > best:
                best = sv
                new.append((sw, sv))
        frontier = new
    return frontier[-1][1] if frontier else 0


def main(argv):
    if len(argv) > 2:
        in_path, out_path = argv[1], argv[2]
    else:
        in_dir = "/input"
        out_dir = "/output"
        name = os.listdir(in_dir)[0]
        in_path = os.path.join(in_dir, name)
        base = name[:-3] if name.endswith(".in") else name
        out_path = os.path.join(out_dir, base + ".out")
        os.makedirs(out_dir, exist_ok=True)
    with open(in_path, "rb") as f:
        nums = list(map(int, f.read().split()))
    it = iter(nums)
    t = next(it)
    answers = []
    for _ in range(t):
        n = next(it)
        W = next(it)
        raw = [(next(it), next(it)) for _ in range(n)]
        answers.append(str(solve_case(raw, W)))
    with open(out_path, "w") as f:
        f.write("\n".join(answers))
        f.write("\n")


if __name__ == "__main__":
    main(sys.argv)
