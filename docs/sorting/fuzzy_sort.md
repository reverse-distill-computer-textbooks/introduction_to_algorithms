# Fuzzy Sorting of Intervals

## What it is
Instead of exact numbers we are given `n` closed **intervals** `[aᵢ, bᵢ]`. They are **fuzzy-sorted** if we can choose points `cᵢ ∈ [aᵢ, bᵢ]` so that `c₁ ≤ c₂ ≤ … ≤ cₙ`. Overlapping intervals can appear in any relative order, which gives room for speed: the algorithm of Problem 7-6 runs in expected `Θ(n lg n)` in general and `Θ(n)` when all intervals overlap.

**Problem.** Input: intervals $I_1, \dots, I_n$ with $a_i \le b_i$. Output: a permutation $\pi$ such that $I_{\pi(1)}, \dots, I_{\pi(n)}$ is fuzzy-sorted. A permutation always exists (sort by left endpoint and take $c_i = a_i$), so the question is only speed. Two intervals **overlap** if they share a point ($a_i \le b_j$ and $a_j \le b_i$); disjoint intervals must appear in their natural order, overlapping ones may appear in either order.

## How it works
A modified [randomized quicksort](#/randomized_quicksort):
1. Pick a random **pivot interval** and compute (`FIND-INTERSECTION`) the intersection `[lo, hi]` of the pivot with every interval that still overlaps the growing intersection; every interval examined this way contains the final `[lo, hi]`.
2. Partition into **left** (entirely before `lo`), **right** (entirely after `hi`) and **middle** (everything that contains `[lo, hi]`).
3. Recurse on left and right; the middle intervals all share a point so they may stay in any order.

If all intervals overlap, one pass puts everything in the middle: `Θ(n)`. If they are disjoint the algorithm degenerates to ordinary quicksort.

```mermaid
flowchart LR
  A["intervals"] --> P["pivot + intersection [lo,hi]"]
  P --> L["entirely left → recurse"]
  P --> M["contain [lo,hi] → done"]
  P --> R["entirely right → recurse"]
```

```text
FUZZY-SORT(S)
  if |S| <= 1: return S
  [lo, hi] = a uniformly random interval of S
  for each [x, y] in S:                       // FIND-INTERSECTION, one pass
      if x <= hi and y >= lo:                 // overlaps the current intersection
          lo = max(lo, x) ; hi = min(hi, y)
  L = { [x,y] in S : y < lo }                 // entirely left
  R = { [x,y] in S : x > hi }                 // entirely right
  M = S \ (L ∪ R)                             // all contain [lo, hi]
  return FUZZY-SORT(L) ++ M ++ FUZZY-SORT(R)

IS-FUZZY-SORTED(I_1..I_n)                     // greedy check
  c = -infinity
  for each [x, y] in order:
      c = max(c, x)                           // smallest feasible point
      if c > y: return false
  return true
```

## Worked example
$S = [5,7], [1,3], [2,6], [8,10], [4,9], [0,1], [11,12]$, and suppose the pivot is $[2,6]$.

```text
FIND-INTERSECTION (one pass, current [lo,hi] starts at [2,6]):
 [5,7]  overlaps -> [5,6]      [1,3]  3 < 5: no      [2,6]  overlaps -> [5,6]
 [8,10] 8 > 6: no              [4,9]  overlaps -> [5,6]
 [0,1]  no                     [11,12] no
partition around [5,6]:
 L = [1,3], [0,1]      M = [5,7], [2,6], [4,9]      R = [8,10], [11,12]
recurse on L with pivot [1,3]: intersection [1,3] then [0,1] overlaps -> [1,1];
 both intervals contain point 1, so L is all "middle": [1,3], [0,1]
recurse on R: disjoint intervals, ordinary quicksort -> [8,10], [11,12]
output: [1,3], [0,1], [5,7], [2,6], [4,9], [8,10], [11,12]
```
Greedy check: $c = 1, 1, 5, 5, 5, 8, 11$ — non-decreasing and each $c_i$ lies in its interval, so the output is fuzzy-sorted (the repo's `is_fuzzy_sorted` returns `True`). Note that $[1,3]$ precedes $[0,1]$ and $[5,7]$ precedes $[2,6]$: overlaps let the algorithm skip work.

## Correctness
1. **Invariant of FIND-INTERSECTION:** $[lo, hi]$ is non-empty and is contained in the pivot and in every interval merged so far (merging takes a max of left ends and a min of right ends of overlapping intervals, which stays non-empty).
2. **Middle intervals contain $[lo,hi]$:** an interval not merged did not overlap the then-current intersection, hence does not overlap the smaller final one, so it lies in $L$ or $R$. Thus every interval in $M$ was merged and contains $[lo, hi]$; choosing $c = lo$ for all of $M$ works.
3. **Order between parts:** every interval of $L$ ends before $lo$ and every interval of $R$ starts after $hi$. By induction the recursive outputs are fuzzy-sorted with all their points $< lo$ (for $L$) and $> hi$ (for $R$), so concatenating $L$, $M$ (points $= lo$), $R$ gives a non-decreasing choice of points.
4. **Termination:** the pivot itself is in $M$, so $L$ and $R$ are strictly smaller.

**Greedy check correctness:** if any feasible choice exists, taking each $c_i$ as small as possible ($\max(c_{i-1}, a_i)$) keeps all later options open (exchange argument: a smaller $c_i$ never forbids a later point). So the check fails only if no choice exists.

## Complexity
Expected `Θ(n lg n)`; `Θ(n)` when intervals overlap heavily (the middle part is never recursed on).

- Each call does Θ(|S|) work (one intersection pass plus one partition pass), exactly like a quicksort partition.
- **Disjoint intervals:** $M$ holds only the pivot, so the algorithm *is* randomized quicksort on the intervals: expected Θ(n lg n), worst case Θ(n²). Since disjoint intervals must be fully sorted, Ω(n lg n) comparisons are necessary in this case ([lower bound](#/decision_tree_lower_bound)).
- **Common point:** if all intervals contain a point $z$, then the running intersection always contains $z$, every interval overlaps it and is merged, so $L = R = \emptyset$ after one call: Θ(n) regardless of the pivot.
- **General case:** overlap can only move intervals into $M$, where they drop out of the recursion; the expected cost stays $O(n \lg n)$, and the more intervals share points, the smaller the subproblems.
- Space: Θ(n) for the lists ($O(\lg n)$ expected recursion depth).

## When to use it
Sorting uncertain measurements (tolerance intervals, time windows) where only a consistent ordering is required, and as a template for exploiting ties in quicksort ([three-way partitioning](#/quicksort_variants)).

## In this implementation
`is_fuzzy_sorted` checks the definition greedily (take the smallest feasible point each time); 500 random instances confirm correctness and permutation preservation. In the Python mirror `fuzzy_sort(a, rng)` takes the repo's seeded `Rng` for the pivot choice, does the intersection in a single pass over the list (as in the pseudocode), and returns a new list `left + mid + right`.

## Exam traps
- The middle part is **not** recursed on — that is where the speed-up comes from. Recursing on it gives plain quicksort.
- "Overlap the pivot" is not the test: an interval must overlap the *shrinking* intersection; otherwise middle intervals need not share a common point.
- Fuzzy-sorted is weaker than sorted by left endpoints or by right endpoints; many orders qualify.
- The Θ(n) bound needs all intervals to share **one** point; pairwise overlap of consecutive intervals (a chain) is not enough.

## Practice problems
1. Is the order $[3,5], [1,4], [0,2]$ fuzzy-sorted? And $[3,5], [1,4], [4,6]$?

   **Solution.** Greedy: $c = 3$; next $[1,4]$: $c = 3 \le 4$ ok; next $[0,2]$: $c = 3 > 2$ — fail. Not fuzzy-sorted. Second: $3, 3, 4$ — all fit, so yes.

2. Intervals $[1,10], [2,9], [3,8], [4,7]$: how many recursive calls does FUZZY-SORT make, whatever the pivot?

   **Solution.** They are nested, so all contain $[4,7]$. Whatever the pivot, every interval overlaps the running intersection and is merged, so the intersection ends as $[4,7]$, every interval goes to $M$, and both recursive calls are on empty sets: one non-trivial call, Θ(n) work.

3. Give the output for $[6,7], [1,2], [3,4]$ (pairwise disjoint) and explain the cost.

   **Solution.** Disjoint intervals must appear in natural order: $[1,2], [3,4], [6,7]$. Each partition puts only the pivot in $M$, so this is randomized quicksort: expected Θ(n lg n) on such inputs.

4. Explain why a chain $[0,2], [1,3], [2,4], \dots, [k, k+2]$ is not solved in a single call.

   **Solution.** Neighbouring intervals overlap, but no point lies in all of them once $k \ge 3$ (e.g. $[0,2]$ and $[3,5]$ are disjoint). The intersection shrinks to a small range around the pivot; intervals far away end up in $L$ or $R$ and are recursed on. Only intervals overlapping the final $[lo,hi]$ are settled.
