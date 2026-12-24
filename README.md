# exact-set-cover-makefun

[![make.fun · u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918) [![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/lings-andreycho/exact-set-cover-makefun/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard) [![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/lings-andreycho/exact-set-cover-makefun/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

Entry for the make.fun bounty [Exact Set Cover Benchmark (Python)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918).

## Approach

Exact minimum set cover, Python stdlib only, no network. Subsets become int bitmasks with duplicates and dominated subsets removed. A greedy cover (retried with several forced first picks) gives an upper bound; then an iterative-deepening decision search asks "coverable within B subsets?" for B from a lower bound upward. The decision search branches on the uncovered element held by the fewest subsets, prunes with width and packing (pairwise-incompatible elements) lower bounds, and memoises failed `(uncovered, budget)` pairs. The first feasible B is the optimum; `-1` if the universe cannot be covered at all.

## Run

```bash
python3 main.py <<'EOF'
2
5 4
3 0 1 2
2 2 3
2 3 4
3 0 2 4
4 3
2 0 1
2 1 2
1 0
EOF
# 2
# -1
```

Input: `T` cases; each case `U M` then `M` lines `k i1 ... ik`. Output: minimum subsets per case, one per line.

## License

MIT
