# Randomized Select

## What it is
The **i-th order statistic** of a set is its i-th smallest element (the minimum is the 1st, the median about the `n/2`-th). Sorting solves the problem in Θ(n lg n); `RANDOMIZED-SELECT` solves it in **expected Θ(n)** by partitioning like [randomized quicksort](#/randomized_quicksort) but recursing into only one side.

**Selection problem.** Input: a set `A` of `n` (distinct, for the analysis) numbers and an integer `i` with `1 ≤ i ≤ n`. Output: the element `x ∈ A` larger than exactly `i − 1` other elements. The **lower median** is the order statistic `i = ⌊(n+1)/2⌋` and the upper median is `i = ⌈(n+1)/2⌉`; they coincide when `n` is odd.

## How it works
1. Partition around a random pivot; let `k` be the pivot's rank.
2. If `i = k` return the pivot; if `i < k` recurse on the left part; otherwise recurse on the right part looking for rank `i − k`.

```mermaid
flowchart TB
  A["A[1..n], find rank i"] --> P["random partition → pivot rank k"]
  P --> E{"i vs k"}
  E -- "i = k" --> R(["return pivot"])
  E -- "i < k" --> L["recurse on left side"]
  E -- "i > k" --> Rt["recurse on right side (rank i−k)"]
```
Expected running time: `T(n) ≤ (2/n) Σ_{k ≥ n/2} T(k) + O(n)` solves to `O(n)`.

```text
RANDOMIZED-SELECT(A, p, r, i)        // i-th smallest of A[p..r], 1 <= i <= r-p+1
1  if p == r
2      return A[p]
3  q = RANDOMIZED-PARTITION(A, p, r)
4  k = q - p + 1                       // rank of the pivot within A[p..r]
5  if i == k
6      return A[q]
7  elseif i < k
8      return RANDOMIZED-SELECT(A, p, q - 1, i)
9  else
10     return RANDOMIZED-SELECT(A, q + 1, r, i - k)
```

**Correctness.** By induction on the subarray size. After partitioning, the `k − 1` elements of `A[p..q−1]` are smaller than the pivot and the elements of `A[q+1..r]` are larger. So the pivot has rank `k`; if `i < k` the answer is the `i`-th smallest of the left part; if `i > k`, the `k` elements up to and including the pivot are all smaller than the answer, which is therefore the `(i − k)`-th smallest of the right part. The call on line 8 or 10 is on a non-empty, strictly smaller subarray with a valid rank, so the induction hypothesis applies.

## Worked example
Find the 3rd smallest of `A = [7, 2, 9, 4, 1, 8, 5]` when the random pivots happen to be 8, then 2, then 5.

```text
call A[1..7], i=3   pivot 8: 7 2 4 1 5 | 8 | 9    k=6 > 3  -> left part, i stays 3   (6 comparisons)
call A[1..5], i=3   pivot 2: 1 | 2 | 4 7 5        k=2 < 3  -> right part, i = 3-2 = 1 (4 comparisons)
call A[3..5], i=1   pivot 5: 4 | 5 | 7            k=2 > 1  -> left part, i stays 1   (2 comparisons)
call A[3..3], i=1   one element: return 4
```

Check: sorted, the set is `1 2 4 5 7 8 9`, and the 3rd smallest is 4. The run used 12 comparisons; sorting by quicksort would need more on average (`2(n+1)H_n − 4n ≈ 13.5` for `n = 7`), and the gap grows with `n`.

## Why the expected time is linear
**Recurrence.** With a uniform pivot, the pivot's rank `k` is uniform on 1..n. In the worst case the answer is in the larger part, of size `max(k − 1, n − k)`. Each value from `⌈n/2⌉` to `n − 1` occurs as this maximum for at most two values of `k`, so

$$E[T(n)] \le \frac{2}{n}\sum_{k=\lfloor n/2\rfloor}^{n-1} E[T(k)] + an.$$

**Substitution.** Guess $E[T(n)] \le cn$. Using $\sum_{k=\lfloor n/2\rfloor}^{n-1} k \le \frac{3n^2}{8} + \frac n4$ (subtract $\sum_{k<\lfloor n/2\rfloor}$ from $\sum_{k<n}$),

$$E[T(n)] \le \frac{2c}{n}\Big(\frac{3n^2}{8} + \frac n4\Big) + an = cn - \Big(\frac{cn}{4} - \frac c2 - an\Big).$$

The bracket is non-negative when `c > 4a` and $n \ge 2c/(c - 4a)$; smaller `n` are handled by choosing `c` large enough for the base cases. So $E[T(n)] = O(n)$, and it is Ω(n) because the first partition alone reads every element.

**Intuition (geometric series).** Call a pivot *good* if its rank is in the middle half, `n/4 ≤ k ≤ 3n/4`. That happens with probability about 1/2, so a good pivot arrives after 2 tries on average, and after a good pivot the subarray has at most `3n/4` elements. Grouping the calls into phases, where phase `j` handles sizes between $(3/4)^{j+1}n$ and $(3/4)^j n$, each phase costs an expected $2a(3/4)^j n$, and the total is at most $2an\sum_j (3/4)^j = 8an$.

**Exact constants (for reference).** The expected number of comparisons to find the minimum is $2n - 2H_n$ (e.g. 23/6 for `n = 4`). For the median it tends to $2(1 + \ln 2)\,n \approx 3.39n$.

## Complexity
Expected Θ(n); worst case Θ(n²) with unlucky pivots (the deterministic [linear-time SELECT](#/select_linear_time) removes this).

The worst case happens when, say, we look for the minimum and every pivot is the current maximum: comparisons $(n-1) + (n-2) + \dots + 1 = n(n-1)/2$. The algorithm works in place with O(1) extra space apart from the recursion, and since only one recursive call is made it is tail-recursive and easily written as a loop with O(1) stack.

## When to use it
Medians, percentiles, top-k thresholds, and as the core of `nth_element` in many standard libraries.

To get the `k` smallest elements, not just the `k`-th, select the `k`-th and then take everything to its left: after the final partition the array is already split around it.

## In this implementation
Reuses `randomized_partition` from the quicksort module. The tests check every rank 1…n against a sorted copy.

The Python version writes the recursion as a `while` loop that narrows `lo..hi` and adjusts `i` exactly as lines 7–10 above do.

## Exam traps
* When recursing right, the rank becomes **`i − k`**, not `i − q` or `i`; `k` counts the pivot itself.
* Use the **subarray-relative** rank `k = q − p + 1`, not the absolute index `q`.
* Expected Θ(n) is over the random choices for every input; the **worst case is still Θ(n²)**.
* Selection is not bounded below by Ω(n lg n): that bound is for sorting. Any selection algorithm needs Ω(n) because it must look at every element.
* The recurrence has `2/n` (two values of `k` give each subarray size), and the sum starts at `⌊n/2⌋`.

## Practice problems
**1.** Trace RANDOMIZED-SELECT for the 5th smallest of `[3, 8, 6, 1, 9, 4]` if the pivots come out as 4 and then 9.

**Solution.** Pivot 4: partition gives `3 1 | 4 | 8 9 6` (5 comparisons, `k = 3`). Since `5 > 3`, recurse on `[8, 9, 6]` with `i = 2`. Pivot 9: partition gives `8 6 | 9` (2 comparisons, `k = 3`). Since `2 < 3`, recurse on `[8, 6]` with `i = 2`. Whatever the pivot, the 2nd smallest of `{6, 8}` is 8. Check: sorted `1 3 4 6 8 9`, 5th is 8.

**2.** How many comparisons does RANDOMIZED-SELECT make in the worst case when asked for the minimum of 8 elements? Describe a run that achieves it.

**Solution.** If each pivot is the maximum of its subarray, the answer is always on the left and the sizes are 8, 7, …, 2, costing `7 + 6 + … + 1 = 28 = 8·7/2` comparisons.

**3.** Compute the exact expected number of comparisons to find the minimum of 3 distinct elements, and check it against $2n - 2H_n$.

**Solution.** Partitioning 3 elements costs 2 comparisons. If the pivot is the minimum (probability 1/3) we stop. If it is the median (1/3), the left part has 1 element: stop. If it is the maximum (1/3), we must find the minimum of 2 elements: 1 more comparison. Expected total `2 + 1/3 = 7/3`. Formula: `6 − 2·(1 + 1/2 + 1/3) = 6 − 11/3 = 7/3`.

**4.** Show how to find the median *and* every element within 10 ranks of it in expected O(n) time.

**Solution.** Select the element of rank `m − 10` and then the element of rank `m + 10`, where `m` is the median's rank (two expected-linear calls). One linear scan then collects all elements whose values lie between these two, inclusive: exactly 21 elements. Sort those 21 in O(1) time (21 is a constant). Total expected O(n).

**5.** Suppose RANDOMIZED-PARTITION were replaced by a deterministic partition around `A[r]`. Give an input of size `n` on which finding the median takes Θ(n²).

**Solution.** A sorted array. The pivot is always the maximum, so the left side has `m − 1` elements and the median stays on the left until the subarray has shrunk to about the median's rank. That takes about `n/2` partitions on sizes `n, n − 1, …, n/2`, costing about $\frac{3}{8}n^2 = \Theta(n^2)$ comparisons.
