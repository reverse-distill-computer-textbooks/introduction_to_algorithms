# Matching Water Jugs

## What it is
A collection of `n` red and `n` blue water jugs; every red jug has a blue partner holding exactly the same volume, but the jugs look alike, so the **only** allowed operation is to pour: compare a *red* jug with a *blue* jug and learn whether the red one is smaller, equal or larger. There is no way to compare two jugs of the same colour. Problem 8-4 asks (a) for a brute-force matching, (b) for an `Ω(n lg n)` lower bound on comparisons, and (c) for a randomized algorithm with `O(n lg n)` expected comparisons.

**Problem.** Input: volumes $r_1, \dots, r_n$ (red) and $b_1, \dots, b_n$ (blue), the blue volumes a permutation of the red ones, all distinct within a colour. Output: the permutation π with $r_i = b_{\pi(i)}$ for every `i`. Cost: the number of red–blue comparisons, each with three possible outcomes `<`, `=`, `>`.

## How it works
* **Lower bound.** The decision tree must have at least `n!` leaves (one per matching), so its height is `Ω(lg n!) = Ω(n lg n)` — the same argument as for [comparison sorting](#/decision_tree_lower_bound).
* **Algorithm — a two-sided quicksort.** Pick a random red jug `r`. Compare it with every blue jug: this splits the blue jugs into smaller / equal / larger and finds `r`'s partner `b`. Now compare `b` with every other red jug to split the red jugs the same way. Recurse on the (smaller reds, smaller blues) and (larger reds, larger blues) halves, which have equal size on both sides.

```mermaid
flowchart TB
  R["reds R, blues B"] -->|"random red r vs all blues"| S["blue partner b; B< and B>"]
  S -->|"b vs all other reds"| T["R< and R>"]
  T --> L["recurse (R<, B<)"]
  T --> H["recurse (R>, B>)"]
```
The expected work is the same recurrence as [randomized quicksort](#/randomized_quicksort): `Θ(n lg n)`. A deterministic `O(n lg n)` algorithm exists but is far more complicated (Komlós–Ma–Szemerédi, via expanders); the worst case of the randomized one is `Θ(n²)`.

**Brute force.** For each red jug, pour it against the unmatched blue jugs until the partner turns up. With `k` blue jugs left, at most `k − 1` comparisons are needed (if none of the first `k − 1` match, the last one does), so the worst case is $\sum_{k=1}^{n}(k-1) = n(n-1)/2 = \Theta(n^2)$.

**The lower bound more carefully.** Each comparison has 3 outcomes, so the decision tree is ternary and a tree of height `h` has at most $3^h$ leaves. Every one of the `n!` matchings must reach a different leaf, so $h \ge \log_3 n! = \frac{\lg n!}{\lg 3} = \Omega(n \lg n)$. The base of the logarithm only changes the constant.

```text
MATCH(R, B)                         // |R| = |B|, same multiset of volumes
1  if R is empty: return
2  r = a uniformly random jug of R
3  B<, B> = empty; for each b in B:        // |B| comparisons
4      compare r with b: put b in B< (b < r), in B> (b > r), or set partner = b
5  output the pair (r, partner)
6  R<, R> = empty; for each r' in R, r' != r:   // |R| - 1 comparisons
7      compare r' with partner: put r' in R< or R>
8  MATCH(R<, B<); MATCH(R>, B>)
```

**Correctness.** `B<` holds exactly the blue jugs smaller than `r`, and `R<` exactly the red jugs smaller than `partner`, which has the same volume as `r`. So `R<` and `B<` contain the same volumes, and likewise `R>` and `B>`: each recursive call gets a valid, smaller instance, and every jug is matched exactly once, when it or its partner is the pivot.

## Expected number of comparisons
**Recurrence.** A call on `m` pairs makes `m + (m − 1) = 2m − 1` comparisons, and the pivot's rank is uniform, so with `J(0) = 0`

$$J(m) = 2m - 1 + \frac{2}{m}\sum_{k=0}^{m-1} J(k).$$

Quicksort's recurrence has `m − 1` in place of `2m − 1`, and `2m − 1 = 2(m − 1) + 1`; by linearity $J(m) = 2C(m) + m$, where $C(m) = 2(m+1)H_m - 4m$ is quicksort's expected count and the extra `m` counts one unit per call. Hence

$$J(n) = 4(n+1)H_n - 7n \approx 4n\ln n \approx 2.77\, n\lg n.$$

**Indicator view.** Name the volumes by rank $z_1 < \dots < z_n$. Red jug `i` and blue jug `j` with `i ≠ j` are compared exactly when the first pivot among ranks between `i` and `j` (inclusive) is `i` (red `i` is the pivot and meets every blue) or `j` (blue `j` is the partner and meets every red). That has probability $2/(|i-j|+1)$, so

$$E[\text{comparisons}] = n + \sum_{i \ne j}\frac{2}{|i-j|+1} = n + 2\,C(n),$$

the `n` counting the comparison of each red jug with its own partner. Both views agree.

## Worked example
Reds `30 10 40 20`, blues `20 40 10 30`; suppose the random pivots are 30, then 10.

```text
pivot red 30 vs blues 20 40 10 30 : 20 <, 40 >, 10 <, 30 =      4 comparisons
partner blue 30 vs reds 10 40 20  : 10 <, 40 >, 20 <            3 comparisons
  subproblems ({10,20}, {20,10}) and ({40}, {40})
pivot red 10 vs blues 20 10        : 20 >, 10 =                  2 comparisons
partner blue 10 vs red 20          : 20 >                        1 comparison
  subproblems ({}, {}) and ({20}, {20})
red 20 vs blue 20                  : =                           1 comparison
red 40 vs blue 40                  : =                           1 comparison
total 12 comparisons; pairs (30,30) (10,10) (20,20) (40,40)
```

The expected count for `n = 4` is `J(4) = 4·5·H₄ − 28 = 20·25/12 − 28 = 41/3 ≈ 13.7`; the lower bound is ⌈log₃ 24⌉ = 3, far smaller for such a tiny `n`.

## Complexity
Expected `Θ(n lg n)` comparisons (about `4 n ln n`, exactly `4(n+1)H_n − 7n`), worst case `Θ(n²)`; lower bound `Ω(n lg n)`.

| Method | Comparisons |
|---|---|
| brute force | `n(n−1)/2` worst case |
| randomized two-sided quicksort | `4(n+1)H_n − 7n` expected, `Θ(n²)` worst |
| any algorithm | at least `log₃ n! = Ω(n lg n)` |

Space: O(n) for the lists (an in-place version partitions the two arrays like quicksort and uses O(lg n) expected stack).

## When to use it
Matching objects that can only be compared across two groups: nuts and bolts, keys and locks, adapters and sockets.

## In this implementation
Tests verify on sizes 1…1000 that every returned pair has equal capacity, that each jug is used exactly once, and that the comparison count stays under `6 n lg n`.

`match_jugs(red, blue, rng)` returns the pairs as `(red index, blue index)` and the comparison count. It replaces recursion by an explicit stack, and it still pours a single remaining pair against each other (1 comparison), which the formula above counts.

## Exam traps
* You **cannot** sort the reds and the blues separately: same-colour comparisons are not allowed. That is what makes the problem interesting.
* The decision tree is **ternary**; the bound is $\log_3 n!$, still Θ(n lg n).
* The red pivot finds its partner first; the **partner**, not the red pivot, is used to split the reds. Using the red pivot on reds would be a same-colour comparison.
* Expected Θ(n lg n) is over the random choices, for every input; the worst case is Θ(n²).
* The constant is about twice quicksort's, because each level scans both colours.

## Practice problems
**1.** In the worst case, how many comparisons does brute force use for `n = 10`? What does the lower bound give?

**Solution.** `10·9/2 = 45`. The lower bound is $\lceil \log_3 10! \rceil = \lceil \log_3 3\,628\,800 \rceil = \lceil 13.75 \rceil = 14$.

**2.** Give a sequence of pivot choices that makes the randomized algorithm use Θ(n²) comparisons.

**Solution.** Always pick the red jug of largest volume. It is compared with all `m` blues, its partner with the other `m − 1` reds, and the next call has `m − 1` pairs on one side and none on the other. The total is $\sum_{m=1}^{n}(2m-1) = n^2$.

**3.** Compute `J(2)` and `J(3)` from the recurrence and check them against the closed form.

**Solution.** `J(1) = 1`. `J(2) = 3 + (2/2)(0 + 1) = 4`; closed form `4·3·(3/2) − 14 = 18 − 14 = 4`. `J(3) = 5 + (2/3)(0 + 1 + 4) = 5 + 10/3 = 25/3`; closed form `4·4·(11/6) − 21 = 88/3 − 21 = 25/3`.

**4.** Suppose same-colour comparisons *were* allowed. How would you match the jugs, and with how many comparisons?

**Solution.** Sort the reds and the blues separately with any optimal comparison sort, Θ(n lg n) each, and pair them by rank. The order of growth is the same as for the two-colour algorithm; the restriction costs no more than a constant factor in expectation.
