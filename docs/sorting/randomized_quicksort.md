# Randomized Quicksort

## What it is
Deterministic quicksort has a Θ(n²) worst case on inputs such as already-sorted arrays. Section 7.3 fixes that with randomisation: choose the pivot uniformly at random, so no *input* is bad — only unlucky coin flips are.

The guarantee changes character. For deterministic [quicksort](#/quicksort), "average Θ(n lg n)" means averaged over inputs, assuming every input order is equally likely. For randomized quicksort the **expected running time is O(n lg n) for every fixed input**, and the expectation is over the algorithm's own random choices. An adversary who knows the code but not the coin flips cannot force bad behaviour.

## How it works
`RANDOMIZED-PARTITION` swaps `A[r]` with a random `A[i]`, `p ≤ i ≤ r`, and calls the ordinary [`PARTITION`](#/quicksort).

```text
RANDOMIZED-PARTITION(A, p, r)
1  i = RANDOM(p, r)                 // uniform over p..r
2  exchange A[r] with A[i]
3  return PARTITION(A, p, r)

RANDOMIZED-QUICKSORT(A, p, r)
1  if p < r
2      q = RANDOMIZED-PARTITION(A, p, r)
3      RANDOMIZED-QUICKSORT(A, p, q - 1)
4      RANDOMIZED-QUICKSORT(A, q + 1, r)
```

Correctness is exactly that of quicksort: the swap only changes which element plays the pivot.

**Expected-time analysis (Section 7.4.2).** Let `X` be the total number of comparisons and `Xᵢⱼ` indicate that the `i`-th and `j`-th smallest elements are ever compared. They are compared iff one of them is the first pivot chosen from `{zᵢ,…,zⱼ}`, which happens with probability `2/(j−i+1)`. Hence

`E[X] = Σᵢ Σⱼ 2/(j−i+1) = O(n lg n)`.

```mermaid
flowchart LR
  I["any input"] --> R["random pivot"] --> E["expected 2n ln n ≈ 1.39 n lg n comparisons"]
```

## The analysis step by step
Assume distinct keys and name them by rank: $z_1 < z_2 < \dots < z_n$. Let $Z_{ij} = \{z_i, z_{i+1}, \dots, z_j\}$.

**Step 1: time is governed by comparisons.** There are at most `n` calls to PARTITION, because each one fixes a pivot that is never in a later call. Each call does O(1) work plus O(1) per comparison in its loop. So the running time is $O(n + X)$, and it suffices to bound $E[X]$.

**Step 2: each pair is compared at most once.** Elements are compared only with the current pivot, and a pivot never takes part in a later call. So $X = \sum_{i<j} X_{ij}$ with $X_{ij} \in \{0, 1\}$, and by linearity of expectation $E[X] = \sum_{i<j} \Pr[z_i \text{ compared with } z_j]$.

**Step 3: when are $z_i$ and $z_j$ compared?** As long as no element of $Z_{ij}$ has been chosen as a pivot, all of $Z_{ij}$ stays in the same subarray (a pivot outside the range sends the whole range to the same side). Consider the first pivot chosen from $Z_{ij}$:
* if it is $z_i$ or $z_j$, the two are compared (the pivot is compared with everything in its subarray);
* if it is some $z_k$ with $i < k < j$, then $z_i$ goes left and $z_j$ goes right, and they are never compared.

The pivot is uniform over the current subarray, which contains all of $Z_{ij}$, so each of its $j - i + 1$ elements is equally likely to be first. Hence $\Pr[X_{ij} = 1] = \frac{2}{j-i+1}$.

**Step 4: sum it.** Put $k = j - i$:

$$E[X] = \sum_{i=1}^{n-1}\sum_{k=1}^{n-i}\frac{2}{k+1} < \sum_{i=1}^{n-1}\sum_{k=1}^{n}\frac{2}{k} = \sum_{i=1}^{n-1} 2H_n = O(n \lg n),$$

using the harmonic number $H_n = \sum_{k=1}^n 1/k = \ln n + O(1)$. The exact value is

$$E[X] = 2(n+1)H_n - 4n \approx 2n\ln n - 2.85n \approx 1.39\, n\lg n.$$

The sum is also Ω(n lg n) (for `i ≤ n/2` the inner sum is at least $2(H_{n/2+1} - 1)$), so the expected time is Θ(n lg n).

**Alternative: the recurrence.** The pivot's rank is uniform over 1..n, so the expected comparison count satisfies $C(n) = n - 1 + \frac{2}{n}\sum_{k=0}^{n-1} C(k)$ with $C(0) = C(1) = 0$. Multiplying by `n`, subtracting the same identity for `n − 1` and dividing by `n(n+1)` telescopes to the closed form above.

## Worked example
**Expected comparisons for n = 4.** By pairs, using $2/(j-i+1)$:

```text
gap 1: (1,2) (2,3) (3,4)   each 2/2 = 1      -> 3
gap 2: (1,3) (2,4)         each 2/3          -> 4/3
gap 3: (1,4)                    2/4          -> 1/2
E[X] = 3 + 4/3 + 1/2 = 29/6 ≈ 4.83
```

Check with the recurrence: `C(2) = 1`, `C(3) = 2 + (2/3)(0 + 0 + 1) = 8/3`, `C(4) = 3 + (2/4)(0 + 0 + 1 + 8/3) = 3 + 11/6 = 29/6`. Check with the closed form: `2·5·H₄ − 16 = 10·(25/12) − 16 = 29/6`. Deterministic quicksort on sorted input of size 4 uses `3 + 2 + 1 = 6`.

**Comparisons involving the minimum.** $z_1$ is compared with $z_j$ with probability $2/j$, so the expected number of comparisons involving $z_1$ is $\sum_{j=2}^n 2/j = 2(H_n - 1)$, about 2 ln n. For n = 10 that is 2(2.929 − 1) ≈ 3.86. An adjacent pair $z_i, z_{i+1}$ is *always* compared: no element lies strictly between them, and a sort must distinguish them.

## Complexity
Expected Θ(n lg n) for every input; the worst case remains Θ(n²) but occurs with negligible probability.

| Measure | Value |
|---|---|
| Expected comparisons | $2(n+1)H_n - 4n \approx 1.39\, n \lg n$ |
| Worst case | $n(n-1)/2$ comparisons (every pivot the min or max) |
| Probability of the worst case | $2^{n-1}/n!$ for distinct keys (each of the `n − 1` partitions must pick one of the 2 extremes) |
| Extra space | O(lg n) expected stack depth; O(lg n) worst case if the smaller side is recursed first |
| Random numbers | one `RANDOM` call per PARTITION, at most `n − 1` in all |

As companion material: the running time is also O(n lg n) **with high probability** (probability at least $1 - n^{-c}$ for a constant `c` of your choice, with the constant in the O depending on `c`), because each element's subarray shrinks by a constant factor with constant probability at every level.

## When to use it
Whenever inputs may be adversarial or pre-sorted. The same idea gives [randomized select](#/randomized_select) for order statistics.

## In this implementation
Uses the deterministic project RNG; `comparisons` counts comparisons so the run log can show sorted input costing about `2n ln n`. The sort itself uses an explicit stack instead of recursion and pushes the larger side first, so the smaller side is processed first and the stack stays shallow.

## Exam traps
* The probability is over the **pivot choices**, not the input. "Expected" here does not mean "on a random input".
* $\Pr[z_i, z_j \text{ compared}] = 2/(j-i+1)$ depends on the **rank gap**, not on `n` and not on positions in the array.
* Two elements are compared **at most once**; that is what makes the indicator sum valid.
* Equal keys break the analysis: with Lomuto partitioning, an all-equal array is still Θ(n²) whatever the random choices, because every split is `n−1 : 0`. Randomization does not fix duplicates; [three-way partitioning](#/quicksort_variants) does.
* Shuffling the input once and then running deterministic quicksort gives the same expected bound; both are "randomized algorithms".
* The expected comparison count is about **1.39 n lg n**, not `n lg n`: quicksort makes more comparisons than merge sort, but its inner loop is cheaper.

## Practice problems
**1.** In an array of 20 distinct keys, what is the probability that the 5th smallest and the 9th smallest are ever compared? The 1st and 20th?

**Solution.** The gap formula gives $2/(9-5+1) = 2/5$ and $2/(20-1+1) = 2/20 = 1/10$. The extremes are compared only if one of them is the very first pivot.

**2.** Compute the expected number of comparisons for `n = 3` from the pair formula and confirm it with the recurrence.

**Solution.** Pairs (1,2) and (2,3) contribute 1 each, and (1,3) contributes 2/3: $E[X] = 8/3$. Recurrence: $C(3) = 2 + \frac{2}{3}(C(0) + C(1) + C(2)) = 2 + \frac23 = \frac83$. Directly: if the median is picked (probability 1/3) there are 2 comparisons; otherwise (probability 2/3) there are 2 and then 1 more, so $\frac13 \cdot 2 + \frac23 \cdot 3 = 8/3$.

**3.** What is the probability that randomized quicksort makes the maximum possible number of comparisons on `n = 4` distinct keys?

**Solution.** The worst case needs each partition to pick the minimum or maximum of its subarray: probability `2/4` for the first, `2/3` for the second, and the size-2 call always makes 1 comparison (`2/2`). Product $\frac24\cdot\frac23\cdot 1 = \frac13 = 2^3/4!$. That run makes `3 + 2 + 1 = 6` comparisons.

**4.** Prove that the expected number of comparisons is at least $\frac{1}{2}\, n\ln n - O(n)$ (so Θ(n lg n), not smaller).

**Solution.** Keep only the pairs with $i \le n/2$. For such `i`, the inner sum $\sum_{k=1}^{n-i} 2/(k+1) \ge \sum_{k=1}^{n/2} 2/(k+1) = 2(H_{n/2+1} - 1)$. There are `n/2` such `i`, so $E[X] \ge n(H_{n/2+1} - 1) \ge n(\ln(n/2) - 1) = n\ln n - O(n)$, which is even stronger than claimed.

**5.** Suppose the random pivot were guaranteed to have rank between `n/4` and `3n/4` in its subarray (for example by resampling until it does). Bound the running time in the worst case over the coin flips.

**Solution.** Every split is then at worst 1 : 3, so every subarray at depth `d` has at most $(3/4)^d n$ elements and the recursion depth is at most $\log_{4/3} n = O(\lg n)$. The subarrays at one depth are disjoint, so each level costs O(n) for partitioning, and the total is O(n lg n) for every run, not just in expectation. (Resampling costs an expected 2 tries per call, since half the ranks qualify, but checking a candidate's rank costs a linear scan, which only changes the constant.)
