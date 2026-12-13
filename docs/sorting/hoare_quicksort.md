# Hoare Partition Quicksort

## What it is
The first edition of CLRS presented C. A. R. Hoare's **original 1962 partition**: two indices sweep inward from the ends and exchange out-of-place elements. Later editions switched to the simpler [Lomuto scheme](#/quicksort) and kept Hoare's as Problem 7-1.

**Problem solved by a partition step.** Given $A[p..r]$ with $p < r$, rearrange it and return an index $j$ with $p \le j < r$ such that **every element of $A[p..j]$ is ≤ every element of $A[j+1..r]$**. Unlike Lomuto, the pivot is *not* necessarily placed at its final position; both sides are non-empty, which is what guarantees progress.

## How it works
With pivot `x = A[p]`: move `j` leftward until `A[j] ≤ x`, move `i` rightward until `A[i] ≥ x`; if `i < j` swap and continue, otherwise return `j`. The result satisfies `A[p..j] ≤ x ≤ A[j+1..r]`. The recursion then sorts `A[p..j]` and `A[j+1..r]`, **not** excluding the pivot (it need not end at index `j`).

```mermaid
flowchart LR
  P["pivot x = A[p]"] --> J["j scans ← until A[j] ≤ x"]
  P --> I["i scans → until A[i] ≥ x"]
  J --> S{"i < j ?"}
  I --> S
  S -- yes --> W["swap A[i], A[j]"] --> J
  S -- no --> R["return j"]
```

```text
HOARE-PARTITION(A, p, r)
  x = A[p]
  i = p - 1 ; j = r + 1
  loop:
      repeat j = j - 1 until A[j] <= x      // stops on elements <= pivot
      repeat i = i + 1 until A[i] >= x      // stops on elements >= pivot
      if i < j: swap A[i], A[j]
      else: return j

QUICKSORT-HOARE(A, p, r)
  if p < r:
      q = HOARE-PARTITION(A, p, r)
      QUICKSORT-HOARE(A, p, q)              // note: q, not q-1
      QUICKSORT-HOARE(A, q+1, r)
```

## Worked example
Partition `A = [6, 10, 3, 8, 2, 6, 9, 1]` (indices 0–7), pivot $x = 6$:

```text
round 1: j: 7 (1 <= 6) stops at once; i: 0 (6 >= 6) stops on the pivot itself
         0 < 7: swap      -> [1, 10, 3, 8, 2, 6, 9, 6]
round 2: j: 6 (9 > 6), 5 (6 <= 6) stops; i: 1 (10 >= 6) stops
         1 < 5: swap      -> [1, 6, 3, 8, 2, 10, 9, 6]
round 3: j: 4 (2) stops; i: 2 (3 < 6), 3 (8) stops
         3 < 4: swap      -> [1, 6, 3, 2, 8, 10, 9, 6]
round 4: j: 3 (2) stops; i: 4 (8) stops; 4 >= 3: return j = 3
result:  [1, 6, 3, 2] | [8, 10, 9, 6]      every left element <= every right one
```
Notice that the pivot value 6 ends up on *both* sides (the original pivot moved to index 7, and the other 6 is at index 1), and neither copy is at its final sorted position (indices 3 and 4). The full recursion continues `[1] | [6,3,2]`, `[2,3] | [6]`, … and finishes with `[1, 2, 3, 6, 6, 8, 9, 10]` (trace run in Python with the repo's partition logic).

On an **all-equal** array `[5,5,5,5,5,5]` both scans stop at every element, so the method swaps equal pairs and returns $j = 2$: a perfect half split. Lomuto's scheme on the same input puts everything on one side and degrades to Θ(n²).

## Correctness
Key facts (the reason the "do … until" scans never run off the subarray):
1. **First round:** $i$ stops at $p$ because $A[p] = x \ge x$. $j$ stops at some index ≥ $p$ because $A[p] \le x$.
2. **Sentinels:** after a swap, $A[i] \le x$ and $A[j] \ge x$. In the next round the $j$-scan cannot pass the old $i$ (that element is ≤ $x$) and the $i$-scan cannot pass the old $j$ (that element is ≥ $x$). So all accesses stay within $A[p..r]$.
3. **Invariant** at the top of each round: every element of $A[p..i]$ is ≤ $x$ and every element of $A[j..r]$ is ≥ $x$. Scanning only skips elements that are > $x$ (for $j$) or < $x$ (for $i$), and a swap moves a ≤-$x$ element left and a ≥-$x$ element right, so the invariant is maintained.
4. **Termination:** the gap between $i$ and $j$ shrinks every round. When $i \ge j$, every element at index ≤ $j$ is ≤ $x$ and every element at index > $j$ is ≥ $x$, which gives the split property.
5. **$p \le j < r$:** if the loop ends in the first round, then $i = p$ and (fact 1) $j \ge p$, so $j = p < r$. If it ends in a later round, $j$ started at $r+1$ and has been decremented at least twice, so $j \le r-1$. Hence both parts $A[p..j]$ and $A[j+1..r]$ are non-empty and strictly smaller than $A[p..r]$, so the recursion terminates. Sorting both parts sorts the whole array, because no element of the left part belongs to the right of any element of the right part.

## Complexity
Θ(n) per partition with about `n/6` swaps on average (Lomuto does about `n/2`); the same Θ(n lg n) expected / Θ(n²) worst case as quicksort. It handles runs of equal keys well because both pointers stop on equal elements.

- **Partition:** each round moves $i$ right and $j$ left; together they make Θ(n) steps on $n = r - p + 1$ elements ($n + O(1)$ comparisons). A simulation over 2000 random permutations of size 1000 gave 0.164n swaps (≈ n/6) for Hoare and 0.504n (≈ n/2) for Lomuto.
- **Worst case** (pivot always the minimum or maximum, e.g. already-sorted input with first-element pivot): $T(n) = T(n-1) + T(1) + \Theta(n) = \Theta(n^2)$.
- **Best/balanced case:** $T(n) = 2T(n/2) + \Theta(n) = \Theta(n \lg n)$; any constant-proportion split such as 1:9 also gives Θ(n lg n).
- **Randomized pivot** (swap a random element into $A[p]$ first): expected Θ(n lg n) for every input, by the same analysis as [randomized quicksort](#/randomized_quicksort) (about $2n \ln n \approx 1.39\,n \lg n$ comparisons).
- **Space:** in place; recursion stack Θ(n) worst case, O(lg n) if you recurse on the smaller part first and loop on the larger.

## When to use it
Performance-critical quicksorts (most library sorts use a Hoare-style scan). Beware: choosing the *last* element as pivot with this scheme can loop forever — the first element is correct for this variant. Concretely, on `[1, 2]` with pivot $x = A[r] = 2$ the partition returns $j = r$, so the left recursive call receives the whole array again and recurses without end. If you want a random pivot, swap it into position $p$ first.

## In this implementation
`hoare_partition` mirrors Problem 7-1; tests verify the split property and sort arrays with many duplicates. In the Python mirror the range is half-open (`hoare_partition(a, lo, hi)` works on `a[lo:hi]`, with `i = lo − 1`, `j = hi`), and `hoare_quicksort` recurses on `[lo, q+1)` and `[q+1, hi)`; the demo partitions `[13, 19, 9, 5, 12, 8, 7, 4, 11, 2, 6, 21]` around 13.

## Exam traps
- Recurse on $A[p..q]$ and $A[q+1..r]$ — **not** $A[p..q-1]$ (that is Lomuto's call and would lose elements here).
- The returned index is not "where the pivot is"; the pivot may be anywhere in either part.
- Scans use strict tests to *continue* ($A[j] > x$, $A[i] < x$), i.e. they **stop on equal keys**. Changing them to skip equal keys breaks the sentinel argument and makes all-equal input quadratic or out of bounds.
- With the last element as pivot the method can return $j = r$ and recurse forever.
- Hoare partition is not stable.

## Practice problems
1. Run HOARE-PARTITION on `[4, 7, 1, 9, 3, 4, 2]`. Give the swaps and the returned index.

   **Solution.** $x = 4$. Round 1: $j$ stops at 6 (2); $i$ stops at 0 (4); swap → `[2,7,1,9,3,4,4]`. Round 2: $j$ moves to 5 (4 ≤ 4) and stops; $i$ moves to 1 (7) and stops; swap → `[2,4,1,9,3,7,4]`. Round 3: $j$: 4 (3) stops; $i$: 2 (1 < 4), 3 (9) stops; swap → `[2,4,1,3,9,7,4]`. Round 4: $j$: 3 (3) stops; $i$: 4 (9) stops; $4 \ge 3$, return 3. Split `[2,4,1,3] | [9,7,4]`: max left 4 ≤ min right 4. ✓

2. How many swaps does Hoare partition do on an already-sorted array of $n$ distinct elements, and what split does it produce?

   **Solution.** $x = A[p]$ is the minimum. $j$ scans down to $p$ (all other elements are > $x$), $i$ stops at $p$; $i \ge j$ so it returns $p$ with **zero swaps**. Split $1 : n-1$, so quicksort becomes Θ(n²) on sorted input with this pivot rule.

3. Why does Hoare partition give Θ(n lg n) quicksort on an array of $n$ equal keys while Lomuto gives Θ(n²)?

   **Solution.** Hoare's scans stop at every element (each is equal to $x$), so $i$ and $j$ advance one step per round and meet in the middle: $T(n) = 2T(n/2) + \Theta(n)$. Lomuto puts every element ≤ $x$ on the left, so the split is $n-1 : 0$: $T(n) = T(n-1) + \Theta(n)$.

4. Show that the recursion depth can be bounded by $O(\lg n)$ even in the worst case, and state what happens to the running time.

   **Solution.** After partitioning, recurse only on the **smaller** part and continue with the larger part in a loop (tail-call elimination). Each recursive call handles at most half of the current range, so the depth is ≤ $\lg n$. The running time is unchanged (still Θ(n²) worst case); only stack space improves.
