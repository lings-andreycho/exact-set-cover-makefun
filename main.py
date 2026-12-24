# SPDX-License-Identifier: MIT
"""Exact set cover via iterative-deepening decision search.

Stdin:  T cases; each case is "U M" then M lines "k i1 ... ik".
Stdout: smallest number of subsets whose union is {0..U-1}, or -1.

Instead of tracking a best-so-far cover, this solver asks a yes/no
question -- "can the rest be covered with at most B subsets?" -- for
B = lower bound, lower bound + 1, ... until the answer is yes.  A
greedy cover caps B from above, so the loop is short.  Inside the
decision search, failed (uncovered, budget) pairs are remembered and
never retried, and two cheap lower bounds cut hopeless branches:
a width bound and an incompatibility (packing) bound.
"""

import sys

sys.setrecursionlimit(10000)


try:
    bits = int.bit_count  # Python 3.10+, much faster than bin().count()
except AttributeError:  # pragma: no cover
    def bits(mask):
        return bin(mask).count("1")


def clean(raw_masks, full):
    """Mask off stray bits, drop empties/dupes/dominated subsets."""
    pool = sorted({m & full for m in raw_masks if m & full},
                  key=bits, reverse=True)
    survivors = []
    for cand in pool:
        if any(cand & keep == cand for keep in survivors):
            continue  # an earlier, wider subset already contains cand
        survivors.append(cand)
    return survivors


def greedy_cap(full, subsets):
    """Upper bound: greedy, retried with each of the widest subsets first."""
    def run(start):
        left, used = full, 0
        if start is not None:
            left &= ~start
            used = 1
        while left:
            pick = max(subsets, key=lambda s: bits(s & left))
            if not pick & left:
                return None
            left &= ~pick
            used += 1
        return used

    caps = [run(None)]
    caps += [run(s) for s in subsets[:6]]
    caps = [c for c in caps if c is not None]
    return min(caps) if caps else None


class Decider:
    """Answers 'coverable within B subsets?' for one case."""

    def __init__(self, universe, subsets):
        self.subsets = subsets
        self.widest = max(bits(s) for s in subsets)
        self.holders = [[] for _ in range(universe)]
        for s in subsets:
            rest = s
            while rest:
                low = rest & -rest
                self.holders[low.bit_length() - 1].append(s)
                rest ^= low
        # neighbours[e]: elements that can share a subset with e
        self.neighbours = []
        for e in range(universe):
            merged = 0
            for s in self.holders[e]:
                merged |= s
            self.neighbours.append(merged)
        # packing tries scarce elements first: they block the least
        self.scarce_first = sorted(
            range(universe), key=lambda e: bits(self.neighbours[e]))

    def floor(self, left):
        """Lower bound on subsets still needed to cover `left`."""
        width = -(-bits(left) // self.widest)
        blocked = 0
        packing = 0
        for e in self.scarce_first:
            bit = 1 << e
            if left & bit and not blocked & bit:
                packing += 1
                blocked |= self.neighbours[e]
        return width if width > packing else packing

    def coverable(self, left, budget, failed):
        if not left:
            return True
        if budget <= 0 or self.floor(left) > budget:
            return False
        if budget == 1:
            return any(s & left == left for s in self.subsets)
        key = (left, budget)
        if key in failed:
            return False

        # branch on the uncovered element held by the fewest subsets
        pivot_options = None
        rest = left
        while rest:
            low = rest & -rest
            options = self.holders[low.bit_length() - 1]
            if pivot_options is None or len(options) < len(pivot_options):
                pivot_options = options
                if len(options) == 1:
                    break
            rest ^= low

        for s in sorted(pivot_options, key=lambda s: bits(s & left),
                        reverse=True):
            if self.coverable(left & ~s, budget - 1, failed):
                return True
        failed.add(key)
        return False


def optimum(universe, raw_masks):
    full = (1 << universe) - 1
    if universe == 0:
        return 0
    subsets = clean(raw_masks, full)
    covered = 0
    for s in subsets:
        covered |= s
    if covered != full:
        return -1
    cap = greedy_cap(full, subsets)
    decider = Decider(universe, subsets)
    budget = decider.floor(full)
    while budget < cap:
        if decider.coverable(full, budget, set()):
            return budget
        budget += 1
    return cap


def main():
    numbers = [int(tok) for tok in sys.stdin.buffer.read().split()]
    if not numbers:
        return
    cursor = 1
    answers = []
    for _ in range(numbers[0]):
        if cursor >= len(numbers):
            break
        universe, count = numbers[cursor], numbers[cursor + 1]
        cursor += 2
        raw = []
        for _ in range(count):
            size = numbers[cursor]
            cursor += 1
            mask = 0
            for elem in numbers[cursor:cursor + size]:
                mask |= 1 << elem
            cursor += size
            raw.append(mask)
        answers.append(str(optimum(universe, raw)))
    sys.stdout.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
