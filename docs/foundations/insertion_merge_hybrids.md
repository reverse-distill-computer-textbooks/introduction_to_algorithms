# Binary Insertion Sort & Insertion/Merge Hybrid

## What it is
Two small refinements of the Chapter 2 sorts. **Exercise 2.3-6** asks whether the insertion point in [insertion sort](#/insertion_sort) can be found with [binary search](#/binary_search). **Problem 2-1** asks how much faster [merge sort](#/merge_sort) gets if subarrays of length ≤ k are sorted by insertion sort instead of recursing down to single elements — the trick used by real library sorts such as Timsort.

Both are lessons in **what a cost measure hides**: binary insertion sort improves one cost (comparisons) while another (data movement) still dominates; the hybrid accepts *more* comparisons in exchange for much smaller constant factors.

## How it works
* **Binary insertion sort** locates where `A[j]` belongs in the sorted prefix with `⌈lg j⌉` comparisons, then shifts. Comparisons drop to `Θ(n lg n)`, but the shifting still costs `Θ(n²)` element moves, so the worst-case *time* stays `Θ(n²)`.
* **Hybrid:** the `n/k` sublists of length `k` cost `Θ(nk)` total with insertion sort; merging them takes `Θ(n lg(n/k))`. Total worst case `Θ(nk + n lg(n/k))`; the best `k` is `Θ(lg n)` in theory and ≈ 16–64 in practice because insertion sort has tiny constants.

```mermaid
flowchart TB
  A["n elements"] --> B["split until length ≤ k"]
  B --> C["insertion sort each block: Θ(nk)"]
  C --> D["merge levels: Θ(n lg(n/k))"]
```

(In the bullet above `A[j]` is 1-indexed, so the prefix has $j-1$ elements and $j$ possible insertion points: $\lceil \lg j \rceil$ comparisons suffice.)

### Pseudocode
```text
BINARY-INSERTION-SORT(A[0..n-1])
  for j = 1 to n-1
      key = A[j]
      lo = 0; hi = j                 # find first position whose value is > key
      while lo < hi
          mid = ⌊(lo + hi)/2⌋
          if A[mid] <= key then lo = mid + 1 else hi = mid
      shift A[lo..j-1] one place right   # j - lo moves
      A[lo] = key

HYBRID-MERGE-SORT(A, lo, hi, k)      # sorts A[lo..hi-1]
  if hi - lo <= k
      INSERTION-SORT(A[lo..hi-1]); return
  mid = ⌊(lo + hi)/2⌋
  HYBRID-MERGE-SORT(A, lo, mid, k)
  HYBRID-MERGE-SORT(A, mid, hi, k)
  MERGE(A, lo, mid, hi)              # stable: ties taken from the left
```
Searching for the first element **greater than** the key (`<=` goes right) places the key after equal elements, so binary insertion sort stays **stable**.

## Worked example
**One binary-insertion step.** Prefix `[1, 3, 5, 8, 9]`, key 2: (lo, hi, mid) = (0, 5, 2): 5 ≤ 2? no → hi = 2; (0, 2, 1): 3 ≤ 2? no → hi = 1; (0, 1, 0): 1 ≤ 2 → lo = 1. Insert at 1 after **3 comparisons** ($= \lceil \lg 6 \rceil$), shifting 4 elements. Linear insertion would make 5 comparisons (9, 8, 5, 3, 1) and the same 4 shifts — the moves are unchanged.

**Hybrid with $k = 2$** on `[8, 3, 5, 1, 9, 2, 7, 4]`:

| step | work | comparisons |
|---|---|---|
| insertion-sort blocks `[8,3]`, `[5,1]`, `[9,2]`, `[7,4]` | → `[3,8] [1,5] [2,9] [4,7]` | 1 each = 4 |
| merge `[3,8]+[1,5]` | `[1,3,5,8]` | 3 |
| merge `[2,9]+[4,7]` | `[2,4,7,9]` | 3 |
| merge the two halves | `[1,2,3,4,5,7,8,9]` | 7 |

Total 17 comparisons (the implementation reports 17 for $k = 1$ and $k = 2$, 19 for $k = 4$, 20 for $k = 8$ on this input).

## Analysis
### Binary insertion sort
Inserting into a prefix of $j$ elements has $j+1$ outcomes, so the search makes at most $\lceil \lg(j+1) \rceil$ comparisons. Worst-case total:
$$\sum_{m=2}^{n} \lceil \lg m \rceil = n\lceil \lg n \rceil - 2^{\lceil \lg n \rceil} + 1 = \Theta(n \lg n),$$
e.g. 17 for $n = 8$ and 45057 for $n = 4096$; it is within $O(n)$ of the information-theoretic minimum $\lg(n!) \approx n\lg n - 1.44n$. But inserting at position $lo$ moves $j - lo$ elements, which on reverse-sorted input is $j$: $\sum j = \Theta(n^2)$ moves. Time $= \Theta(\text{comparisons} + \text{moves}) = \Theta(n^2)$ worst case, $\Theta(n \lg n)$ best case (sorted input: about $\lg j$ comparisons, no moves).

### Hybrid merge sort (cutoff $k$)
* **Leaves:** recursion stops at blocks of size between $k/2$ and $k$; there are $\Theta(n/k)$ of them, each insertion-sorted in $O(k^2)$ worst case: $\Theta(n/k)\cdot O(k^2) = O(nk)$ (and $\Theta(nk)$ for reverse-sorted input).
* **Merging:** the recursion tree above the leaves has $\lg(n/k) + O(1)$ levels, each merging $n$ elements in total in $\Theta(n)$: $\Theta(n \lg(n/k))$.
* **Total:** $\Theta(nk + n \lg(n/k))$.

**Choosing $k$.** For the hybrid to stay $\Theta(n \lg n)$ we need $nk = O(n \lg n)$, i.e. $k = O(\lg n)$; any $k = \Theta(\lg n)$ achieves it, while $k = \omega(\lg n)$ makes $nk$ dominate. Asymptotics alone never say a hybrid is *faster*; the gain is in constants. Insertion sort on a small block has no recursion, no copying into temporary arrays, and sequential memory access, so per comparison it is much cheaper than a merge step.

**Measured comparisons are not time.** The demo sorts 4096 random keys: plain merge sort ($k = 1$) uses 43942 comparisons, $k = 4$ uses 44195, $k = 16$ uses 50757, $k = 64$ uses 91285 and $k = 256$ uses 281327. Comparisons rise with $k$; the practical speed-up of moderate $k$ comes from cheaper operations, which a comparison count cannot see. (Binary insertion sort on the same input: 43485 comparisons versus about 4.1 million for plain insertion sort — but it still moves $\Theta(n^2)$ elements.)

## Complexity
Binary insertion: Θ(n lg n) comparisons, Θ(n²) moves. Hybrid: Θ(nk + n lg(n/k)).

Space: binary insertion sort $O(1)$ extra; the hybrid $\Theta(n)$ for merge buffers plus $\Theta(\lg(n/k))$ stack.

## When to use it
Binary insertion is good when comparisons are expensive but moves are cheap. The hybrid is how production sorts get their speed on small runs.

Examples: sorting records by a costly comparison (long strings, user-defined comparators) with cheap pointer moves; Timsort uses binary insertion sort to extend short runs to a minimum length before merging; introsort-style quicksorts finish small partitions with insertion sort (see [quicksort](#/quicksort)).

## Exam traps
* Binary insertion sort is still $\Theta(n^2)$ in the worst case — $\Theta(n \lg n)$ *comparisons* is not $\Theta(n \lg n)$ *time* on an array.
* On a linked list the moves are $O(1)$, but binary search is impossible (no random access) — you cannot have both.
* The hybrid bound is $\Theta(nk + n\lg(n/k))$, **not** $\Theta(nk + n \lg n)$: there are only $\lg(n/k)$ merge levels.
* "Best $k$" in theory means the largest $k$ that keeps $\Theta(n \lg n)$, i.e. $\Theta(\lg n)$; the actual best constant is found by measurement.

## Practice problems
1. What is the worst-case number of comparisons of binary insertion sort for $n = 8$ and $n = 100$?
   **Solution.** Formula $n\lceil \lg n\rceil - 2^{\lceil \lg n \rceil} + 1$. $n = 8$: $24 - 8 + 1 = 17$. $n = 100$: $\lceil \lg 100 \rceil = 7$, so $700 - 128 + 1 = 573$.
2. For $n = 2^{20}$ and $k = 20$, compare the two terms of the hybrid bound (ignoring constants).
   **Solution.** $nk = 20n$; $n \lg(n/k) = n(20 - \lg 20) \approx 15.68\,n$. Both are $\Theta(n \lg n)$, as predicted for $k = \Theta(\lg n)$.
3. What is the running time if the cutoff is $k = \sqrt n$?
   **Solution.** $\Theta(n\sqrt n + n \lg \sqrt n) = \Theta(n^{3/2})$ — worse than merge sort, because the insertion-sort term dominates.
4. Model the cost of insertion-sorting a block of size $k$ as $c_1 k^2/4$ (average case) and the cost of merging $k$ elements as $c_2 k$. When is it better to insertion-sort a block of size $k$ directly than to split it once and insertion-sort the two halves before merging? Evaluate for $c_2 = 4c_1$.
   **Solution.** Direct: $c_1k^2/4$. Split: $2\cdot c_1(k/2)^2/4 + c_2 k = c_1k^2/8 + c_2 k$. Direct is no worse iff $c_1k^2/8 \le c_2 k$, i.e. $k \le 8c_2/c_1$. With $c_2 = 4c_1$: $k \le 32$, in line with the cutoffs used in practice.
5. Is BINARY-INSERTION-SORT stable if the search condition is `A[mid] < key`? Show on `[2a, 2b]`.
   **Solution.** No. With `<`, the search finds the first position whose value is $\ge$ key. Inserting $2_b$: $2_a < 2_b$ is false, so $hi = 0$ and $2_b$ is placed before $2_a$, giving `[2b, 2a]`.

## In this implementation
Both functions count comparisons; the demo tabulates counts for several cutoffs, and tests check correctness, stability and the `n lg n` comparison bound.
