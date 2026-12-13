# Simultaneous Minimum and Maximum

## What it is
Section 9.1 asks how many comparisons are needed to find both the smallest and largest of `n` elements. Doing two independent scans costs `2(n−1)`; a smarter scheme needs only about **3n/2**, and this is optimal.

**Warm-up: the minimum alone.** Scanning once and keeping the smallest seen so far uses exactly `n − 1` comparisons. No comparison-based algorithm can do better: think of each comparison as a match in which the larger element loses. To know that `m` is the minimum, every other element must have lost at least once (an element that never lost could still be smaller than `m`), and each comparison produces only one loser. So `n − 1` comparisons are necessary and sufficient. The same holds for the maximum.

## How it works
Process elements in **pairs**:
1. Compare the two elements of the pair with each other (1 comparison).
2. Compare the *smaller* with the current minimum and the *larger* with the current maximum (2 comparisons).

That is 3 comparisons per 2 elements instead of 4. If `n` is odd, initialise both min and max with the first element; if even, initialise from the first pair (1 comparison).

```mermaid
flowchart LR
  P["pair (x, y)"] --> C["x < y ?"]
  C --> S["small → compare with min"]
  C --> L["large → compare with max"]
```

```text
MIN-AND-MAX(A[1..n])
1  if n is odd
2      mn = mx = A[1]; s = 2
3  else
4      if A[1] < A[2]  mn = A[1]; mx = A[2]
5      else            mn = A[2]; mx = A[1]
6      s = 3
7  for i = s to n - 1 step 2         // the remaining elements, in pairs
8      if A[i] < A[i+1]  small = A[i];   large = A[i+1]
9      else              small = A[i+1]; large = A[i]
10     if small < mn  mn = small
11     if large > mx  mx = large
12 return (mn, mx)
```

**Why it is correct.** Invariant: after each pair, `mn` and `mx` are the minimum and maximum of the elements processed so far. A pair's larger element cannot be a new minimum unless its smaller element is an even smaller one, so the larger element never needs to be compared with `mn`; symmetrically, the smaller never needs to be compared with `mx`.

**Counting comparisons.**
* `n` odd: `(n − 1)/2` pairs, 3 comparisons each: $3(n-1)/2 = 3\lfloor n/2 \rfloor$.
* `n` even: 1 for the first pair, then `(n − 2)/2` pairs at 3 each: $1 + 3(n-2)/2 = 3n/2 - 2$.

Both cases equal $\lceil 3n/2 \rceil - 2$. (For odd `n`, $\lceil 3n/2\rceil - 2 = \frac{3n+1}{2} - 2 = \frac{3n-3}{2}$.)

**Another way to see it.** Split the elements into `⌊n/2⌋` pairs and compare within each pair: winners (larger) and losers (smaller). The maximum is among the winners and the minimum among the losers. Finding the max of `n/2` winners and the min of `n/2` losers costs `n/2 − 1` each, so the total for even `n` is `n/2 + 2(n/2 − 1) = 3n/2 − 2`.

**Optimality.** $\lceil 3n/2\rceil - 2$ comparisons are also *necessary* for any comparison-based algorithm (a classical result proved by an adversary argument, due to Pohl). Intuition: each element except the eventual minimum must lose a comparison and each except the maximum must win one, `2n − 2` "facts" in all, and only a comparison between two elements that have never been compared before can establish two new facts at once.

## Worked example
**n = 7:** `A = [5, 9, 2, 8, 6, 1, 7]` (odd, so start from `A[1]`).

```text
init                mn = mx = 5                       comparisons 0
pair (9, 2)   9 > 2: small 2, large 9; 2 < 5 -> mn = 2; 9 > 5 -> mx = 9   3
pair (8, 6)   8 > 6: small 6, large 8; 6 < 2? no; 8 > 9? no              6
pair (1, 7)   1 < 7: small 1, large 7; 1 < 2 -> mn = 1; 7 > 9? no        9
result (1, 9) with 9 = 3·floor(7/2) comparisons; two scans would use 12
```

**n = 8:** `A = [4, 3, 10, 0, 7, 7, 2, 11]`. The first pair gives `mn = 3`, `mx = 4` (1 comparison). Pairs (10, 0), (7, 7), (2, 11) each cost 3: after them `mn = 0`, `mx = 11`. Total `1 + 9 = 10 = 3·8/2 − 2`, against `2·7 = 14` for two scans. The tied pair (7, 7) needs no special care.

## Complexity
At most `3⌊n/2⌋` comparisons (`3n/2 − 2` for even n). Also Θ(n) time, O(1) space.

| Task | Comparisons (worst case) | Optimal? |
|---|---|---|
| minimum (or maximum) | `n − 1` | yes |
| min and max, two scans | `2n − 2` | no |
| min and max, pairing | `⌈3n/2⌉ − 2` | yes |
| second smallest | `n + ⌈lg n⌉ − 2` | yes, see [tournament](#/tournament_selection) |

## When to use it
A neat example of a lower-bound-matching algorithm; the same pairing idea speeds up tournament-style selection and min/max in streaming data. For order statistics in general see [randomized select](#/randomized_select) and [worst-case linear select](#/select_linear_time).

## In this implementation
`min_and_max` returns the comparison count so the tests can assert the bound; `minimum` is the single-extreme `n−1` baseline.

The Python `min_and_max` returns `(min, max, comparisons)` and follows the odd/even initialisation above exactly; it returns `None` on an empty list.

## Exam traps
* Even and odd `n` start differently; the count is `3n/2 − 2` for even `n` and `3(n−1)/2` for odd `n`. Both are $\lceil 3n/2\rceil - 2$.
* The saving comes from comparing the pair **first**; comparing each element with both `mn` and `mx` is still `2n − 2`.
* The `n − 1` lower bound for the minimum is a counting-losers argument, not a decision-tree argument (a decision tree only gives `lg n`).
* All this counts **comparisons**; the running time of every method here is Θ(n).

## Practice problems
**1.** How many comparisons does MIN-AND-MAX make for `n = 100` and `n = 101`?

**Solution.** `n = 100` (even): `3·100/2 − 2 = 148`. `n = 101` (odd): `3·50 = 150`. Check with $\lceil 3n/2\rceil - 2$: `150 − 2 = 148` and `⌈151.5⌉ − 2 = 150`.

**2.** Trace MIN-AND-MAX on `[6, 2, 8, 4]` and count comparisons.

**Solution.** Even `n`: first pair 6 vs 2 gives `mn = 2`, `mx = 6` (1). Pair (8, 4): 8 > 4, small 4, large 8; 4 < 2? no; 8 > 6? yes, `mx = 8` (3 more). Result `(2, 8)` with 4 comparisons `= 3·4/2 − 2`.

**3.** A stream delivers numbers one at a time and you may keep only O(1) values. Adapt the method so that the comparisons are still about `3n/2`.

**Solution.** Buffer one number. When the second arrives, compare the two, then compare the smaller with `mn` and the larger with `mx`, and clear the buffer. At the end, if one number is left in the buffer, compare it with both `mn` and `mx` (2 comparisons). The space is three values plus the buffer, and the count is at most `3⌊n/2⌋ + 2`.

**4.** Using the winners/losers view, how many comparisons are needed to find the maximum, the minimum *and* the second largest of `n = 8` distinct elements, if you reuse the pairing round?

**Solution.** Pairing: 4 comparisons. Minimum of the 4 losers: 3. The maximum and second largest among the winners: run a knockout tournament on the 4 winners (3 comparisons), then the second largest overall is the larger of the champion's opponents, which are its 2 tournament opponents plus its own pairing partner (2 more comparisons). Total `4 + 3 + 3 + 2 = 12`.
