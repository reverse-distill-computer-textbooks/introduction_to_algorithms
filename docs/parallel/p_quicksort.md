# Parallel Randomized Quicksort

## What it is
[Randomized quicksort](#/randomized_quicksort) is naturally parallel: after partitioning around a pivot the two sub-arrays are independent, so the two recursive calls can be `spawn`ed. The chapter on multithreaded algorithms uses this to illustrate how the **span** of an algorithm can be dominated by a serial component.

**Problem.** Sort $A[p..r]$ in place, choosing each pivot uniformly at random. We want to know how much parallelism comes from spawning the recursive calls alone, and what it takes to get more.

## How it works
```
P-QUICKSORT(A, p, r):
  if p < r:
      q = RANDOMIZED-PARTITION(A, p, r)
      spawn P-QUICKSORT(A, p, q-1)
      P-QUICKSORT(A, q+1, r)
      sync
```
There is no race: the sub-arrays are disjoint (here enforced by Rust's `split_at_mut`).
* **Work:** `Θ(n lg n)` expected, the same as the serial algorithm.
* **Span:** the recursion tree has expected depth `Θ(lg n)`, but each level's partition is serial, so the first partition alone costs `Θ(n)`: `T∞(n) = T∞(n/2) + Θ(n) = Θ(n)` in the typical case. Parallelism is therefore only `Θ(lg n)`.
* **Better:** a parallel partition built from a [parallel prefix](#/parallel_prefix) (to compute where each element goes) has span `Θ(lg n)`, giving total span `Θ(lg² n)` and parallelism `Θ(n/lg n)`. Compare [parallel merge sort](#/p_merge_sort), whose merge is parallelised.

```mermaid
flowchart TB
  A["A[0..n)"] -->|"partition (serial)"| P["pivot"]
  P -->|spawn| L["sort left"]
  P --> R["sort right"]
  L & R -->|sync| D["done"]
```

## Span analysis with a serial partition
Let $S(n)$ be the span on $n$ elements and $M$ the size of the larger side after partitioning. The two calls are parallel, so
$$S(n) = \Theta(n) + S(M).$$
* **Lower bound.** The first partition makes $n - 1$ comparisons in series: $S(n) \ge n - 1$.
* **Expected upper bound.** With a uniform pivot, $\Pr[M \le 3n/4] \ge 1/2$ (the pivot's rank falls in the middle half). Charging $cn$ per level, the sizes along the critical path shrink geometrically in expectation: $E[M] \le 3n/4$, and an induction with $S(m) \le c' m$ gives $E[S(n)] \le cn + c'\,E[M] \le cn + \tfrac34 c' n \le c' n$ for $c' \ge 4c$. So $E[S(n)] = \Theta(n)$.
* **Worst case.** If every pivot is extreme (as with a fixed last-element pivot on sorted input), the levels form a chain: $S(n) = \Theta(n) + S(n-1) = \Theta(n^2)$, parallelism $\Theta(1)$. Randomization makes this exponentially unlikely.

Since $E[T_1] = \Theta(n\lg n)$, the parallelism is about $\Theta(\lg n)$: on a million keys, roughly 20.

## Parallel partition
Partition around pivot $v$ with three scans, each $\Theta(n)$ work and $\Theta(\lg n)$ span:

```text
P-PARTITION(A, n, v)                    // returns a new array: < v, then = v, then > v
  parallel for i: less[i] = (A[i] < v);  eq[i] = (A[i] == v);  more[i] = (A[i] > v)
  L = EXCLUSIVE-SCAN(less);  E = EXCLUSIVE-SCAN(eq);  G = EXCLUSIVE-SCAN(more)
  nl = total of less;  ne = total of eq
  parallel for i:
      if less[i]: B[L[i]] = A[i]
      elif eq[i]: B[nl + E[i]] = A[i]
      else:       B[nl + ne + G[i]] = A[i]
  return B
```
Every element gets a distinct destination, so the scatter has no race. With this partition, $S(n) = \Theta(\lg n) + S(M)$; the recursion depth is $O(\lg n)$ with high probability, so the span is $O(\lg^2 n)$ w.h.p. and the expected work stays $\Theta(n\lg n)$. The scan itself is in [Parallel Scan, Stencil & LU](#/p_scan_stencil_lu).

## Worked example
**Serial-partition trace** on $[5,3,8,1,9,2,7]$ with the last element as pivot (deterministic for the trace; the algorithm picks random pivots):

```text
level 0: partition [5,3,8,1,9,2,7], pivot 7, 6 comparisons -> [5,3,1,2] 7 [8,9]
level 1: spawn  [5,3,1,2], pivot 2, 3 comparisons -> [1] 2 [5,3]
         and    [8,9],     pivot 9, 1 comparison  -> [8] 9 []
level 2: [5,3], pivot 3, 1 comparison -> [] 3 [5]
result: [1,2,3,5,7,8,9]
```
Work = $6 + 3 + 1 + 1 = 11$ comparisons. Span = the heaviest root-to-leaf chain $= 6 + 3 + 1 = 10$ comparisons. Parallelism $11/10 = 1.1$: almost all the work is the top-level partition, which is serial. (Both counts were reproduced by a short Python script.)

**Parallel-partition example** on $A = [5,3,8,1,9,2,7]$ with $v = 5$:

| i | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| A[i] | 5 | 3 | 8 | 1 | 9 | 2 | 7 |
| less | 0 | 1 | 0 | 1 | 0 | 1 | 0 |
| scan L | 0 | 0 | 1 | 1 | 2 | 2 | 3 |
| more | 0 | 0 | 1 | 0 | 1 | 0 | 1 |
| scan G | 0 | 0 | 0 | 1 | 1 | 2 | 2 |

$n_l = 3$, $n_e = 1$. Elements $3,1,2$ go to positions $0,1,2$; the pivot to $3$; $8,9,7$ to $4,5,6$: $B = [3,1,2,5,8,9,7]$. The partition is stable, a bonus over in-place schemes.

## Complexity
Work `Θ(n lg n)`; span `Θ(n)` with a serial partition, `Θ(lg² n)` with a parallel one.

| partition | expected work | span | parallelism |
|---|---|---|---|
| serial (in place) | $\Theta(n\lg n)$ | $\Theta(n)$ expected, $\Theta(n^2)$ worst | $\Theta(\lg n)$ |
| parallel (scans) | $\Theta(n\lg n)$ | $O(\lg^2 n)$ w.h.p. | $\Theta(n/\lg n)$ |

Space: in place with a serial partition (plus recursion stack); $\Theta(n)$ extra for the scan-based partition.

## When to use it
Shared-memory sorting where memory bandwidth is not the bottleneck; the pattern of "parallel recursion + serial cutoff" appears in every fork-join runtime.

With a few cores, parallelism $\Theta(\lg n)$ (about 20 to 30) is often enough, which is why simple parallel quicksorts are common in practice; for many cores, use the parallel partition or [parallel merge sort](#/p_merge_sort).

## In this implementation
Sub-problems below a cutoff are sorted serially to bound the thread count; the function returns the recursion depth. Tests sort random (duplicate-heavy), sorted and reversed inputs and check the depth stays logarithmic for 50 000 random keys.

The partition is a serial Lomuto partition around a uniformly random element (keys equal to the pivot go to the right part); each recursive call derives its own seed, so runs are reproducible.

## Exam traps
* Spawning the recursive calls does **not** make quicksort highly parallel: the serial partition puts $\Theta(n)$ on the critical path.
* Expected span $\Theta(n)$ but **worst-case** span $\Theta(n^2)$ with a serial partition.
* The parallel partition costs extra space and a constant factor more work; it improves span, not work.
* Do not confuse recursion depth ($\Theta(\lg n)$ expected) with span (depth weighted by partition cost).

## Practice problems
1. With a serial partition, give exact work and span (in comparisons) when every pivot is the median of an array of $n = 2^k - 1$ keys.
   **Solution.** A call on $m$ keys makes $m-1$ comparisons and leaves two calls on $(m-1)/2$ keys. Span: $S(m) = (m-1) + S((m-1)/2)$ with $S(1) = 0$, so $S(2^k - 1) = \sum_{j=1}^{k}(2^j - 2) = 2^{k+1} - 2k - 2$. Work: level $j$ has $2^j$ calls of $2^{k-j}-2$ comparisons each, so $W = \sum_{j=0}^{k-1}(2^k - 2^{j+1}) = k2^k - 2^{k+1} + 2$. For $k = 3$ ($n=7$): span $16 - 6 - 2 = 8$, work $24 - 16 + 2 = 10$.

2. Why is the scatter in P-PARTITION race-free?
   **Solution.** The three exclusive scans give each element of its class a distinct index, and the classes go to disjoint ranges $[0,n_l)$, $[n_l, n_l+n_e)$, $[n_l+n_e, n)$. No two strands write the same cell.

3. Estimate the parallelism of serial-partition P-QUICKSORT for $n = 10^6$ if work $\approx 1.39\,n\lg n$ and span $\approx 4n$ comparisons.
   **Solution.** $1.39 \cdot 10^6 \cdot 19.93 / (4\cdot 10^6) \approx 6.9$. Even generous constants leave only single-digit parallelism.

4. Show $\Pr[M \le 3n/4] \ge 1/2$ for a uniformly random pivot (distinct keys, $n$ divisible by 4).
   **Solution.** If the pivot has rank between $n/4 + 1$ and $3n/4$ (there are $n/2$ such ranks), each side has fewer than $3n/4$ elements. That happens with probability $(n/2)/n = 1/2$.

5. With the parallel partition, why is the span $O(\lg^2 n)$ only with high probability rather than always?
   **Solution.** The span is (recursion depth) × $\Theta(\lg n)$. The depth is $O(\lg n)$ with high probability but can reach $n$ for unlucky pivot sequences, which would give span $\Theta(n\lg n)$.
