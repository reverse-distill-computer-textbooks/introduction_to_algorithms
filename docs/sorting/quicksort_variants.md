# Quicksort Variants

## What it is
Three improvements to [quicksort](#/quicksort) that the book develops as problems.

| Variant | Fixes | Key guarantee |
|---|---|---|
| Three-way partition | Θ(n²) on many equal keys | all-equal input in Θ(n) |
| Tail recursion on the smaller side | Θ(n) recursion stack | stack depth ≤ ⌊lg n⌋ + 1 |
| Median-of-3 pivot | bad splits from unlucky pivots | good-split probability up from 1/3 to about 13/27 |

## How it works
**Problem 7-2 — equal elements (three-way partition).** Partition into `< x`, `= x`, `> x` and recurse only on the strict sides. Inputs with many duplicate keys then run in Θ(n) instead of Θ(n²).

```mermaid
flowchart LR
  A["a[0..lt) < x"] --- B["a[lt..gt) = x (done)"] --- C["a[gt..n) > x"]
```

**Problem 7-4 — stack depth.** `TAIL-RECURSIVE-QUICKSORT` recurses on the *smaller* side and loops on the larger side. The stack depth is then at most `⌊lg n⌋ + 1` even when the partitions are lopsided (the naive version needs Θ(n) stack on sorted input).

**Problem 7-5 — median-of-3.** Use the median of three sampled elements as pivot. This makes the bad-split probability smaller and improves the constant in the expected number of comparisons (the analysis uses order-statistic probabilities `6(i−1)(n−i)/(n(n−1)(n−2))`).

### Three-way partition (Dutch national flag)

```text
PARTITION-3(A, lo, hi)          // half-open range A[lo..hi), pivot value x
1  x = some element of A[lo..hi)
2  lt = lo; i = lo; gt = hi
3  while i < gt
4      if A[i] < x:  exchange A[lt], A[i]; lt = lt + 1; i = i + 1
5      elif A[i] > x: gt = gt - 1; exchange A[i], A[gt]   // do not advance i
6      else:          i = i + 1
7  return (lt, gt)              // A[lt..gt) all equal x

QUICKSORT-3(A, lo, hi)
1  if hi - lo > 1
2      (lt, gt) = PARTITION-3(A, lo, hi)
3      QUICKSORT-3(A, lo, lt); QUICKSORT-3(A, gt, hi)
```

Invariant at the top of the loop: `A[lo..lt) < x`, `A[lt..i) = x`, `A[i..gt)` unexamined, `A[gt..hi) > x`. Each iteration shrinks the unexamined zone by one, so PARTITION-3 makes at most two comparisons per element and runs in Θ(hi − lo). Line 5 does not advance `i` because the element swapped in from `gt` has not been examined yet.

### Tail-recursive quicksort on the smaller side

```text
TAIL-RECURSIVE-QUICKSORT(A, p, r)
1  while p < r
2      q = PARTITION(A, p, r)
3      if q - p < r - q
4          TAIL-RECURSIVE-QUICKSORT(A, p, q - 1)    // smaller side: real call
5          p = q + 1                                // larger side: loop
6      else
7          TAIL-RECURSIVE-QUICKSORT(A, q + 1, r)
8          r = q - 1
```

**Why depth ≤ ⌊lg n⌋ + 1.** A subarray of size `m` splits into sides of sizes `a + b = m − 1`, and the recursive call goes to the smaller, of size at most `(m − 1)/2 < m/2`. So the size at least halves with each stack frame: after `d` nested calls the size is below $n/2^d$, and a call on size < 1 does nothing. Hence at most ⌊lg n⌋ + 1 frames are live at once. The loop handles the larger side in the same frame, so the total work is unchanged.

The book's starting version always recurses on the left side and loops on the right. On sorted input with the last-element pivot the left side has `n − 1` elements every time, so that version reaches depth Θ(n).

### Median-of-3: the numbers
Pick 3 distinct elements at random and use their median as pivot. With the keys named by rank, the median is $z_i$ when one sample is below $z_i$ (`i − 1` ways), one is $z_i$ and one is above (`n − i` ways), out of $\binom{n}{3}$ samples:

$$p_i = \frac{(i-1)(n-i)}{\binom n3} = \frac{6(i-1)(n-i)}{n(n-1)(n-2)}.$$

* **Exact median** (`n` odd, `i = (n+1)/2`): $p_i = \frac{3(n-1)}{2n(n-2)} \to \frac{3}{2n}$, 1.5 times the uniform pivot's 1/n.
* **Good split** (pivot rank in `[n/3, 2n/3]`): as `n → ∞`, $\sum p_i \to \int_{1/3}^{2/3} 6x(1-x)\,dx = \big[3x^2 - 2x^3\big]_{1/3}^{2/3} = \frac{13}{27} \approx 0.48$, against 1/3 for a uniform pivot.
* **Comparisons.** The expected number of partition comparisons drops from about $2n\ln n$ to about $\frac{12}{7} n\ln n$, roughly 14% fewer, plus at most 3 comparisons per call to find the median. The gain in running time is smaller than the gain in comparisons, because the sampling and extra swaps cost time too. The order of growth is unchanged: still Θ(n lg n) expected and Θ(n²) worst case.

## Worked example
**Three-way partition** of `[2, 3, 1, 2, 3, 2, 1]` with `x = 2` (0-based, half-open):

```text
action               array               lt  i  gt
start                2 3 1 2 3 2 1        0  0  7
A[0]=2 equal         2 3 1 2 3 2 1        0  1  7
A[1]=3 > x  swap A[6] 2 1 1 2 3 2 3       0  1  6
A[1]=1 < x  swap A[0] 1 2 1 2 3 2 3       1  2  6
A[2]=1 < x  swap A[1] 1 1 2 2 3 2 3       2  3  6
A[3]=2 equal         1 1 2 2 3 2 3        2  4  6
A[4]=3 > x  swap A[5] 1 1 2 2 2 3 3       2  4  5
A[4]=2 equal         1 1 2 2 2 3 3        2  5  5   stop (i = gt)
```

Result: `[1 1 | 2 2 2 | 3 3]`. The three 2s are finished; only `[1, 1]` and `[3, 3]` are recursed on, and each of those is a single equal block that finishes in one pass.

**Stack depth.** Sorting 1 000 000 sorted keys with plain recursion and a last-element pivot nests 999 999 calls (an overflow in most languages). The smaller-side version nests at most ⌊lg 10⁶⌋ + 1 = 20 frames, whatever the splits.

## Complexity
Expected Θ(n lg n) as for quicksort; three-way is Θ(n + n·H) where `H` is the entropy of the key distribution; tail-recursive uses O(lg n) stack.

For three-way partitioning with `k` distinct key values and random pivots, the expected time is O(n(1 + lg k)) (so Θ(n) when `k` is constant); with all keys equal one pass finishes the job. The tail-recursive version does exactly the same partitions as plain quicksort, so its time is unchanged; only the space improves from Θ(n) to O(lg n).

## When to use it
Production sorters combine all three ideas (introsort adds a heapsort fallback; `pdqsort` uses pattern detection). Three-way partitioning matters whenever keys repeat.

## In this implementation
`quicksort_three_way`, `quicksort_tail_recursive` (returns the maximum stack depth, tested ≤ 20 for 50 000 sorted keys), and `quicksort_median_of_three`.

The three-way version uses the middle element as pivot and the half-open `lt / i / gt` scheme shown above. The median-of-3 version takes the median of the first, middle and last elements (a deterministic sample, not a random one), swaps it to the end and runs Lomuto's PARTITION.

## Exam traps
* In PARTITION-3, **do not advance `i`** after swapping with `gt`: the incoming element is unexamined.
* Recursing on the smaller side bounds the **stack depth**, not the running time: sorted input is still Θ(n²) with the last-element pivot.
* "Tail recursion" only helps if the remaining call is the **last** action; the loop replaces the larger-side call, never the smaller one.
* Median-of-3 with a *fixed* sample (first, middle, last) still has Θ(n²) inputs; it only makes them less natural. A random sample gives the probabilities above for every input.
* Median-of-3 does not change the asymptotic bound; it improves constants.

## Practice problems
**1.** Run PARTITION-3 on `[5, 5, 5, 5]` with `x = 5`. How many comparisons and swaps are made, and what are the recursive calls?

**Solution.** Every element compares equal, so `i` advances four times; with the test order of line 4 then 5, each element costs 2 comparisons (8 total) and there are no swaps. The result is `lt = 0`, `gt = 4`, and both recursive calls get empty ranges. Plain Lomuto would make `3 + 2 + 1 = 6` comparisons on this input, and Θ(n²) on `n` equal keys.

**2.** On sorted input of size `n = 1000`, what maximum stack depth do the left-recursive and the smaller-side versions reach?

**Solution.** The pivot is the maximum, so the left side has `m − 1` elements. The left-recursive version calls itself on sizes 999, 998, …, 1, nesting about 1000 frames. The smaller-side version recurses on the empty right side (one frame that returns at once) and loops on the left, so its depth is 2 (the top frame plus one empty call), far below the bound ⌊lg 1000⌋ + 1 = 10.

**3.** For `n = 7`, compute the probability that a random median-of-3 pivot is the true median $z_4$, and compare it with a uniform pivot.

**Solution.** $p_4 = 6\cdot 3\cdot 3/(7\cdot 6\cdot 5) = 54/210 = 9/35 \approx 0.257$, against 1/7 ≈ 0.143. Check that the $p_i$ sum to 1: the numerators $6(i-1)(7-i)$ for `i = 1..7` are 0, 30, 48, 54, 48, 30, 0, which sum to 210.

**4.** Give an input of size 6 on which the three-way algorithm, choosing the middle element `A[lo + ⌊(hi−lo)/2⌋]` as pivot, makes only one partitioning pass in total.

**Solution.** Any array of six equal keys, e.g. `[7, 7, 7, 7, 7, 7]`: one pass puts everything in the `= x` zone and both recursive ranges are empty. More generally, an input with only one distinct value is the best case.
