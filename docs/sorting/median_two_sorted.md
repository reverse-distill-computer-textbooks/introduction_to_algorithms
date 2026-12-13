# Median of Two Sorted Arrays

## What it is
Two sorted arrays `X` and `Y` of `n` elements each hold `2n` numbers in total. Exercise 9.3-8 asks for their **median** in `O(lg n)` time — far less than merging (`Θ(n)`), because both inputs are already sorted.

**Definitions.** The $k$-th **order statistic** of a multiset is its $k$-th smallest element (1-based). For $2n$ elements there are two medians: the **lower median** (rank $n$) and the **upper median** (rank $n+1$); this page, like CLRS, reports the lower one. With duplicates, "rank" means position in some merged sorted order — the value is well defined even if positions are not.

## How it works
Generalise to the **k-th smallest** of the union. Compare the `⌊k/2⌋`-th element of each array (`x = X[k/2]`, `y = Y[k/2]`). If `x ≤ y`, the first `k/2` elements of `X` are all among the `k − 1` smallest elements of the union (fewer than `k − 1` elements can precede `x`), so none of them can be the `k`-th smallest and they can be **discarded**, after which we look for the `(k − k/2)`-th smallest of the remainder. Symmetric if `y < x`. Each step removes about `k/2` elements, and `k` halves, so `O(lg k)` steps.

```mermaid
flowchart LR
  S["k-th of X ∪ Y"] --> C{"X[k/2] ≤ Y[k/2] ?"}
  C -- yes --> DX["drop X[1..k/2]; k ← k − k/2"] --> S
  C -- no --> DY["drop Y[1..k/2]; k ← k − k/2"] --> S
```
Base cases: one array empty (index directly) or `k = 1` (smaller of the two heads). The median is the `n`-th smallest (lower median) of the union.

**Unequal lengths.** If the shorter array $A$ has fewer than $\lfloor k/2 \rfloor$ elements, probe position $i = \min(\lfloor k/2\rfloor, |A|)$ in $A$ and $j = k - i$ in the longer array $B$; the rule is the same with "drop $i$ from $A$" or "drop $j$ from $B$".

```text
KTH-OF-TWO(A, B, k)                        // 1 <= k <= |A| + |B|, both sorted
  loop:
      if |A| > |B|: swap A, B               // keep A the shorter one
      if |A| == 0: return B[k]
      if k == 1:  return min(A[1], B[1])
      i = min(floor(k/2), |A|) ; j = k - i
      if A[i] <= B[j]: A = A[i+1..] ; k = k - i     // A[1..i] all have rank < k
      else:            B = B[j+1..] ; k = k - j     // B[1..j] all have rank < k

MEDIAN-OF-TWO(X, Y)  = KTH-OF-TWO(X, Y, n)  // lower median, |X| = |Y| = n
```

## Worked example
`X = [1, 4, 7, 9, 12]`, `Y = [2, 3, 8, 10, 15]`, $n = 5$; we want rank $k = 5$.

```text
k=5: i=2, j=3: compare X[2]=4 with Y[3]=8.  4 <= 8 -> drop X[1..2] = {1,4}; k=3
     A=[7,9,12]  B=[2,3,8,10,15]
k=3: i=1, j=2: compare A[1]=7 with B[2]=3.  7 > 3  -> drop B[1..2] = {2,3}; k=1
     A=[7,9,12]  B=[8,10,15]
k=1: answer min(7, 8) = 7
```
Check: merged order `1 2 3 4 7 8 9 10 12 15`, 5th = **7** (lower median), 6th = 8 (upper median; the same procedure with $k = 6$ also returns 8). Three probes instead of a 10-element merge. More traces, all matching a full sort: `kth([3], [1,2,4,5,6,7], 4) = 4` (the short array empties after one step) and `kth([5,6,7,8], [1,2,3,4], 4) = 4`.

## Correctness
**Discard lemma.** Suppose $i + j = k$ and $A[i] \le B[j]$. Any element of the union strictly before $A[i]$ in merged order lies in $A[1..i-1]$ or in $B[1..j-1]$ (everything from $B[j]$ on is ≥ $A[i]$; break ties by placing $A$'s copy first). So $A[i]$ has rank at most $(i-1) + (j-1) + 1 = k - 1$, and so do $A[1..i-1]$. Hence none of $A[1..i]$ is the $k$-th smallest, and removing these $i$ elements, all of which rank below the target, turns "rank $k$" into "rank $k - i$" in the remaining union. The case $A[i] > B[j]$ is symmetric with the roles exchanged.

**Loop invariant:** the answer equals the $k$-th smallest of the current $A \cup B$. It holds initially, the lemma maintains it, and the base cases compute it directly ($k = 1$: the smaller head; $A$ empty: $B[k]$).

## Complexity
`O(lg n)` comparisons and `O(1)` extra space (the slices are views, no copying).

Each iteration either empties $A$ (then the next iteration returns) or removes at least $\lfloor k/2 \rfloor$ elements, so $k$ shrinks to at most $\lceil k/2\rceil$. Starting from $k = n$ that is $O(\lg n)$ iterations, each with one comparison: $T(k) = T(\lceil k/2\rceil) + O(1) = O(\lg k)$. In general the cost is $O(\lg k)$, and also $O(\lg \min(|X|, |Y|) )$ with the classic "binary search on the cut in the shorter array" variant.

## When to use it
Merging two statistics from partitions or shards (combine sorted samples), database `LIMIT/OFFSET` over two sorted indexes, and as a gateway to selection over sorted rows/columns (cf. [Monge arrays](#/monge_arrays)). For one unsorted array use [randomized select](#/randomized_select).

## In this implementation
`kth_of_two` handles unequal lengths; tests compare **every** rank against the merged array for 300 random pairs, plus the equal-length median for `n < 60`. The Python mirror keeps index windows `[a_lo, a_hi)` and `[b_lo, b_hi)` instead of slicing, swaps the roles so that the first array is the shorter one, and `median_of_two(a, b)` asserts equal lengths and returns `kth_of_two(a, b, n)`.

## Exam traps
- Discarding the *larger* probe's prefix is wrong: only the prefix ending at the **smaller** probe is safe.
- With $i + j = k$ the discarded elements all have rank ≤ $k - 1$; with $i = j = \lfloor k/2\rfloor$ for odd $k$ you must use $j = k - i$ (or argue separately), otherwise you may skip the answer.
- Probing past the end of a short array: clamp $i$ to its length.
- "Median of $2n$ elements" — specify lower or upper; an average of the two is a different (numeric) definition.
- Merging takes Θ(n); a correct answer in Θ(n) does not meet the $O(\lg n)$ requirement.

## Practice problems
1. Find the 4th smallest of `X = [2, 6, 11]` and `Y = [1, 3, 5, 9, 14]` with KTH-OF-TWO, showing each probe.

   **Solution.** $A = X$ (shorter). $k=4$: $i = 2$, $j = 2$: $X[2] = 6$ vs $Y[2] = 3$; $6 > 3$, drop $\{1, 3\}$, $k = 2$, $B = [5, 9, 14]$. $k = 2$: $i = 1$, $j = 1$: $2$ vs $5$; drop $\{2\}$, $k = 1$, $A = [6, 11]$. $k = 1$: $\min(6, 5) = 5$. Merged: `1 2 3 5 6 9 11 14` → 4th is 5. ✓

2. Why is it enough to compare just two elements per step, rather than the two medians of the arrays?

   **Solution.** The discard lemma only needs two probes whose positions add up to $k$; comparing them tells us which prefix lies entirely below rank $k$. Comparing medians is a different (also correct) scheme for equal lengths, but the $k$-th-element version handles unequal lengths and arbitrary ranks uniformly.

3. Prove that $\Omega(\lg n)$ comparisons are necessary in the worst case to find the lower median of two sorted arrays of length $n$.

   **Solution.** Fix the answer structure: the median can be any of the $n$ elements of $X$, depending on how $X$ and $Y$ interleave (e.g. if exactly $t$ elements of $Y$ precede the block of $X$ for suitable inputs, the median is $X[n - t]$). Each of these $n$ outcomes must reach a different leaf of the decision tree, so its height is at least $\lg n$.

4. Extend the method to find the median of three sorted arrays of length $n$ using $O(\lg n)$ steps.

   **Solution.** Generalise the probe: choose positions $i_1 + i_2 + i_3 = k$ (about $k/3$ each, clamped to the lengths), and discard the prefix of the array whose probe is smallest: all of its probed prefix has rank at most $(i_1 - 1) + (i_2 - 1) + (i_3 - 1) + 1 \le k - 1$. Each step removes about $k/3$ elements, so $O(\lg n)$ steps with $O(1)$ comparisons each.
