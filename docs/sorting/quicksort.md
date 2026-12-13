# Quicksort

## What it is
Quicksort is the workhorse sort of practice. Worst-case time is Θ(n²), yet its expected time is Θ(n lg n) with very small constants, and it sorts in place.

**Problem.** Given an array $A[p..r]$ of keys from a totally ordered set, permute it so that $A[p] \le A[p+1] \le \dots \le A[r]$. Quicksort is a *comparison sort* (it learns about keys only by comparing them). It is *in place*: besides the recursion stack it uses only O(1) extra cells. It is **not stable**: equal keys can change their relative order.

## How it works
Divide-and-conquer on the subarray `A[p..r]`:
1. **Partition** around the pivot `x = A[r]` so that elements `≤ x` come first, then `x`, then elements `> x` (the Lomuto scheme the book uses from the 2nd edition on).
2. **Recurse** on the two sides. There is no combine step.

```mermaid
flowchart TB
  A["2 8 7 1 3 5 6 4"] -->|"PARTITION, pivot 4"| B["2 1 3 | 4 | 8 7 5 6"]
  B --> L["quicksort [2 1 3]"]
  B --> R["quicksort [8 7 5 6]"]
```
Partition loop invariant: `A[p..i]` ≤ pivot, `A[i+1..j-1]` > pivot, `A[r]` = pivot.

### Pseudocode

```text
QUICKSORT(A, p, r)
1  if p < r
2      q = PARTITION(A, p, r)        // A[q] is now in its final place
3      QUICKSORT(A, p, q - 1)
4      QUICKSORT(A, q + 1, r)

PARTITION(A, p, r)                    // Lomuto scheme
1  x = A[r]                           // pivot
2  i = p - 1                          // A[p..i] is the "<= x" region
3  for j = p to r - 1
4      if A[j] <= x
5          i = i + 1
6          exchange A[i] with A[j]
7  exchange A[i + 1] with A[r]        // put the pivot between the regions
8  return i + 1
```

The first call is `QUICKSORT(A, 1, n)`. PARTITION makes exactly `r − p` key comparisons, one for each value of `j`, and runs in Θ(r − p + 1) time. The other classic scheme, Hoare's two-pointer partition, is covered in [Hoare quicksort](#/hoare_quicksort).

## Worked example
Partition `A = [6, 3, 8, 1, 9, 2, 5]` (positions 1..7, pivot `x = 5`). Brackets mark the `≤ 5` region `A[1..i]`.

```text
start           i=0                     6 3 8 1 9 2 | 5
j=1  6 > 5      no change               6 3 8 1 9 2 | 5
j=2  3 <= 5     i=1, swap A[1],A[2]     [3] 6 8 1 9 2 | 5
j=3  8 > 5      no change               [3] 6 8 1 9 2 | 5
j=4  1 <= 5     i=2, swap A[2],A[4]     [3 1] 8 6 9 2 | 5
j=5  9 > 5      no change               [3 1] 8 6 9 2 | 5
j=6  2 <= 5     i=3, swap A[3],A[6]     [3 1 2] 6 9 8 | 5
final           swap A[4],A[7]          3 1 2 [5] 9 8 6     return q = 4
```

The whole recursion:

```text
PARTITION A[1..7] (6 comparisons)          -> 3 1 2 | 5 | 9 8 6
  PARTITION [3 1 2], pivot 2 (2 comparisons) -> 1 | 2 | 3
  PARTITION [9 8 6], pivot 6 (2 comparisons) -> (empty) | 6 | 8 9
    PARTITION [8 9], pivot 9 (1 comparison)  -> 8 | 9 | (empty)
result 1 2 3 5 6 8 9 after 6 + 2 + 2 + 1 = 11 comparisons
```

## Correctness
**PARTITION.** Loop invariant: at the start of each iteration of the `for` loop, for every index `k`,
1. if `p ≤ k ≤ i` then `A[k] ≤ x`;
2. if `i + 1 ≤ k ≤ j − 1` then `A[k] > x`;
3. if `k = r` then `A[k] = x`.

* *Initialization.* `i = p − 1` and `j = p`, so both ranges are empty, and line 1 set `x = A[r]`.
* *Maintenance.* If `A[j] > x`, incrementing `j` extends range 2 by a valid element. If `A[j] ≤ x`, `i` is incremented and `A[i]` is swapped with `A[j]`. `A[i]` was the first element of range 2, which is `> x` (or `A[j]` itself if range 2 was empty). After the swap `A[i] ≤ x`, and the element now at position `j` is `> x`, so both ranges are correct once `j` increases.
* *Termination.* `j = r`, so every element is in one of the three sets. The final swap moves the pivot to position `i + 1`, the first `> x` slot, giving `A[p..q−1] ≤ A[q] < A[q+1..r]`.

**QUICKSORT.** By strong induction on `n = r − p + 1`. Arrays of size ≤ 1 are sorted. Otherwise both recursive calls are on smaller arrays and sort them. Every left element is `≤ A[q]` and every right element is `> A[q]`, so the concatenation is sorted.

## Complexity
| Case | Time |
|---|---|
| Best / balanced split | Θ(n lg n) — `T(n)=2T(n/2)+Θ(n)` |
| Worst (sorted input with last-element pivot) | Θ(n²) — `T(n)=T(n−1)+Θ(n)` |
| Expected (random pivots) | Θ(n lg n) |

Even a constant-proportion split such as 9-to-1 gives Θ(n lg n). See [randomized quicksort](#/randomized_quicksort) for how randomness removes bad inputs.

**Worst case, derived.** In general $T(n) = \max_{0 \le q \le n-1}(T(q) + T(n-q-1)) + \Theta(n)$. Guess $T(n) \le cn^2$. Then $T(n) \le c \max_q (q^2 + (n-1-q)^2) + \Theta(n)$. The expression $q^2 + (n-1-q)^2$ is convex in `q`, so its maximum over `0 ≤ q ≤ n−1` is at an endpoint, where it equals $(n-1)^2$. Hence $T(n) \le cn^2 - c(2n-1) + \Theta(n) \le cn^2$ once `c` is large enough. The bound is attained: on sorted input (also reverse-sorted input, and all-equal keys) every PARTITION produces sides of sizes `n − 1` and 0, so the comparisons number $(n-1) + (n-2) + \dots + 1 = n(n-1)/2$.

**Best case.** If every split is even, $T(n) = 2T(n/2) + \Theta(n) = \Theta(n \lg n)$ by case 2 of the [master theorem](#/master_theorem).

**Any constant-proportion split.** If every split is at worst 9-to-1, every level of the recursion tree costs at most `cn`. The shallowest leaf is at depth $\log_{10} n$ and the deepest at $\log_{10/9} n = \Theta(\lg n)$, so the total is $O(n \lg n)$. A 99-to-1 split is also Θ(n lg n); the ratio only changes the constant.

**Why the average is good (intuition).** Suppose bad and good splits alternate: a worst split (`0 : n−1`) followed by an even one. The two levels cost Θ(n) + Θ(n − 1) = Θ(n) and leave two halves, which is what one good split would have produced for the same Θ(n). A bad split is absorbed into the next good one. The rigorous analysis (about 2n ln n ≈ 1.39 n lg n expected comparisons) is on the [randomized quicksort](#/randomized_quicksort) page.

**Space.** In place apart from the recursion stack, whose depth is Θ(n) in the worst case. Recursing on the smaller side and looping on the larger one bounds it by O(lg n) (see [quicksort variants](#/quicksort_variants)).

## When to use it
General-purpose in-memory sorting. Use [heapsort](#/heapsort) or [merge sort](#/merge_sort) if you need a hard worst-case guarantee or stability.

Library sorts in the introsort style run quicksort with a median-of-three or random pivot, switch to [insertion sort](#/insertion_sort) on tiny subarrays, and fall back to heapsort when the recursion gets too deep. That keeps quicksort's speed with an O(n lg n) worst case.

## In this implementation
Slice-based recursion with `split_at_mut`; `partition` returns the pivot's final index. The book's Figure 7.1 example is a test.

## Exam traps
* **All-equal keys are a worst case for Lomuto.** `A[j] ≤ x` holds for every `j`, so `q = r` every time and the time is Θ(n²). Three-way partitioning fixes this ([variants](#/quicksort_variants)).
* **Reverse-sorted input is also Θ(n²)** with the last-element pivot.
* PARTITION does `r − p` comparisons, not `r − p + 1`: the pivot is never compared with itself.
* Quicksort is in place but **not stable**: `[2a, 2b, 1]` partitions to `[1, 2b, 2a]`.
* "Expected Θ(n lg n)" for deterministic quicksort assumes every input order is equally likely. For randomized quicksort it holds for **every** input. Keep the two statements apart.
* The worst-case recurrence has a **max over q**. Writing `T(n) = T(n−1) + Θ(n)` describes one bad input; it is not by itself a proof that nothing is worse.

## Practice problems
**1.** Show the array after `PARTITION` on `[4, 7, 1, 6, 2, 5, 3]` and give the returned index (1-based).

**Solution.** Pivot `x = 3`. `j=1`: 4 > 3. `j=2`: 7 > 3. `j=3`: 1 ≤ 3, so `i=1` and swapping `A[1],A[3]` gives `[1,7,4,6,2,5,3]`. `j=4`: 6 > 3. `j=5`: 2 ≤ 3, so `i=2` and swapping `A[2],A[5]` gives `[1,2,4,6,7,5,3]`. `j=6`: 5 > 3. The final swap of `A[3],A[7]` gives `[1, 2, 3, 6, 7, 5, 4]`, and `q = 3`. Check: `{1, 2} ≤ 3 < {6, 7, 5, 4}`.

**2.** Exactly how many comparisons does QUICKSORT make on the sorted array `1, 2, …, 10`?

**Solution.** Each pivot is the maximum of its subarray, so the sizes are 10, 9, …, 2, and partitioning a subarray of size `m` costs `m − 1`. Total `9 + 8 + … + 1 = 45 = 10·9/2`.

**3.** Suppose PARTITION always leaves exactly 2 elements on one side (for `n ≥ 3`). What is the running time?

**Solution.** $T(n) = T(n-3) + T(2) + \Theta(n)$. There are about `n/3` levels, of sizes `n, n−3, n−6, …`, and their costs sum to about n²/6, which is Θ(n²). A constant-*size* split is bad; only a constant-*proportion* split guarantees Θ(n lg n).

**4.** Show that QUICKSORT takes Θ(n²) on distinct keys in decreasing order.

**Solution.** The pivot `A[r]` is the minimum, so no `A[j] ≤ x`, `i` stays `p − 1` and the pivot is swapped to position `p`: a `0 : n−1` split. The old `A[p]`, the maximum, now sits at position `r`, so the next call on `A[p+1..r]` has the maximum as pivot: an `n−2 : 0` split, after which the remainder is again decreasing. Every split is maximally unbalanced, so the cost is $\sum_{m=2}^{n}(m-1) = n(n-1)/2 = \Theta(n^2)$. (For `[5,4,3,2,1]`: 4 + 3 + 2 + 1 = 10 comparisons.)

**5.** Prove that the best-case number of comparisons is Ω(n lg n).

**Solution.** Let `B(n)` be the minimum, with `B(0) = B(1) = 0`. A call on `n ≥ 2` elements costs `n − 1` plus its two subcalls, so $B(n) = \min_q (B(q) + B(n-1-q)) + n - 1$. Claim: $B(n) \ge f(n) = (n+1)\lg(n+1) - 2n$. The base cases hold since `f(0) = f(1) = 0`. For the step, `f` is convex, so $f(q) + f(n-1-q)$ is smallest at `q = (n−1)/2`, where it equals $2\cdot\frac{n+1}{2}\lg\frac{n+1}{2} - 2(n-1) = (n+1)\lg(n+1) - 3n + 1$. Adding `n − 1` gives exactly `f(n)`, so $B(n) \ge f(n) = \Omega(n \lg n)$. (Check: `B(7) = 10 = f(7)`, reached by perfectly balanced splits 7 → 3 + 3 → 1 + 1.)
