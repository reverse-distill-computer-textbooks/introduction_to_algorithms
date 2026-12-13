# Bucket Sort

## What it is
Bucket sort assumes the input is drawn from a **uniform distribution** on `[0, 1)` and sorts it in expected linear time — another way to beat the Ω(n lg n) comparison bound.

**Problem and assumption.** Input: $n$ real numbers $A[0..n-1]$ with $0 \le A[i] < 1$, generated independently and uniformly at random. Output: the numbers in nondecreasing order. The algorithm is correct for *any* input in $[0, 1)$; only the **running-time** guarantee needs the uniformity assumption. This is an *average-case* (input-distribution) analysis, unlike randomized quicksort's analysis, where the randomness is inside the algorithm.

## How it works
1. Create `n` empty buckets; put `A[i]` in bucket `⌊n·A[i]⌋`.
2. Sort each bucket with [insertion sort](#/insertion_sort).
3. Concatenate the buckets in order.

```mermaid
flowchart TB
  A["0.78 0.17 0.39 0.26 0.72 0.94 0.21 0.12 0.23 0.68"] --> B1["[1]: 0.17 0.12"]
  A --> B2["[2]: 0.26 0.21 0.23"]
  A --> B3["[3]: 0.39"]
  A --> B6["[6]: 0.68"]
  A --> B7["[7]: 0.78 0.72"]
  A --> B9["[9]: 0.94"]
  B1 --> R["concatenate sorted buckets"]
  B2 --> R
  B3 --> R
  B6 --> R
  B7 --> R
  B9 --> R
```
Let `nᵢ` be the size of bucket `i`. Expected cost is `Θ(n) + Σ E[nᵢ²] = Θ(n) + n·(2 − 1/n) = Θ(n)`.

```text
BUCKET-SORT(A)
  n = length(A)
  let B[0..n-1] be empty lists
  for i = 0 to n-1:  append A[i] to B[floor(n * A[i])]   // bucket j covers [j/n, (j+1)/n)
  for j = 0 to n-1:  INSERTION-SORT(B[j])
  return B[0] ++ B[1] ++ ... ++ B[n-1]
```

## Worked example
$n = 8$, `A = [0.42, 0.07, 0.91, 0.35, 0.58, 0.39, 0.12, 0.95]`; bucket $j$ holds $[j/8, (j+1)/8)$.

```text
0.42 -> floor(3.36) = 3     0.07 -> 0     0.91 -> 7     0.35 -> floor(2.8) = 2
0.58 -> 4                   0.39 -> 3     0.12 -> 0     0.95 -> 7
buckets: 0:[0.07,0.12]  1:[]  2:[0.35]  3:[0.42,0.39]  4:[0.58]  5:[]  6:[]  7:[0.91,0.95]
insertion sort per bucket: only bucket 3 changes -> [0.39, 0.42]
concatenate: [0.07, 0.12, 0.35, 0.39, 0.42, 0.58, 0.91, 0.95]
```
Here $\sum n_j^2 = 4+0+1+4+1+0+0+4 = 14$, close to the expected value $n(2 - 1/n) = 15$. (Run in Python.)

## Correctness
Take $x \le y$ in the input. If they land in the same bucket, insertion sort orders them. If not, then $\lfloor nx \rfloor \le \lfloor ny \rfloor$ and the buckets differ, so $x$'s bucket has the smaller index and is output first. Hence every pair is output in order. If the per-bucket sort is stable (insertion sort is) and elements are appended in input order, bucket sort is **stable**.

## Complexity
Expected Θ(n) under uniformity; worst case Θ(n²) (all keys in one bucket) or Θ(n lg n) if buckets are sorted with a better algorithm.

**Derivation.** Everything except the insertion sorts takes Θ(n). Insertion sort on $n_j$ items costs $O(n_j^2)$, so
$$T(n) = \Theta(n) + \sum_{j=0}^{n-1} O(n_j^2), \qquad E[T(n)] = \Theta(n) + \sum_{j} O\big(E[n_j^2]\big).$$
Fix bucket $j$ and let $X_{i} = 1$ if $A[i]$ falls in bucket $j$ (probability $p = 1/n$), so $n_j = \sum_i X_i$ is binomial$(n, 1/n)$:
$$E[n_j] = np = 1,\quad \operatorname{Var}[n_j] = np(1-p) = 1 - \tfrac1n,\quad E[n_j^2] = \operatorname{Var}[n_j] + E[n_j]^2 = 2 - \tfrac1n.$$
(Equivalently, expand $E[(\sum_i X_i)^2] = \sum_i E[X_i^2] + \sum_{i \ne k} E[X_i X_k] = n\cdot\frac1n + n(n-1)\frac1{n^2}$, using independence for $i \ne k$.) Summing over $n$ buckets: $E[\sum_j n_j^2] = n(2 - 1/n) = 2n - 1$, so $E[T(n)] = \Theta(n)$. For $n = 4$ an exhaustive check over all $4^4$ bucket assignments gives average $\sum n_j^2 = 7 = 2\cdot 4 - 1$.

More generally, the expected time is linear whenever $E[\sum_j n_j^2] = O(n)$, which holds for other inputs too (e.g. any distribution with a bounded density, after enough buckets). Space: Θ(n) for the buckets.

## When to use it
Floating-point data known to be roughly uniform, or any data whose distribution you can map to uniform (e.g. by a CDF). Related to hashing with chaining ([hash tables](#/chained_hash_table)): $n$ keys hashed into $n$ chains have expected chain length 1, the same calculation. For integer keys use [counting](#/counting_sort) or [radix sort](#/radix_sort) instead.

## In this implementation
`bucket_sort` works on `f64` in `[0,1)`; `max_bucket` measures load balance. The Python mirror uses exactly $n$ buckets indexed by `int(n * x)`, sorts each list with an inline insertion sort, and returns a new list; `max_bucket` returns the largest bucket size (the dominant term of the insertion-sort work).

## Exam traps
- The **algorithm** is always correct; only the **expected time** depends on uniformity. Claiming bucket sort fails on non-uniform input is wrong — it just gets slow.
- $E[n_j^2] \ne E[n_j]^2$: the latter is 1, the former is $2 - 1/n$. Using $E[n_j]^2$ is a classic derivation error.
- Worst case is Θ(n²) with insertion sort (everything in one bucket, e.g. all keys in $[0, 1/n)$).
- The analysis is over the **input distribution**, not over random choices of the algorithm; an adversary who knows the input can always hit the worst case.
- Using fewer than Θ(n) buckets (say a constant number) gives Θ(n²) expected time with insertion sort.

## Practice problems
1. With $n = 5$, into which buckets do 0.19, 0.2, 0.61, 0.99, 0.6 go? What is the output?

   **Solution.** Bucket $\lfloor 5x \rfloor$: 0.19 → 0 (0.95), 0.2 → 1 (1.0), 0.61 → 3 (3.05), 0.99 → 4 (4.95), 0.6 → 3 (3.0). Bucket 3 holds 0.61, 0.6 and is sorted to 0.6, 0.61. Output `[0.19, 0.2, 0.6, 0.61, 0.99]`.

2. Give an input of size $n$ that forces Θ(n²) time, and change the algorithm so that its worst case is $O(n \lg n)$ while the expected time stays Θ(n).

   **Solution.** All keys in $[0, 1/n)$ in decreasing order, e.g. $A[i] = (n - i)/(n^2 + 1)$: everything lands in bucket 0 in reverse order, so insertion sort does $n(n-1)/2$ shifts. Fix: sort each bucket with [merge sort](#/merge_sort) or [heapsort](#/heapsort). Then bucket $j$ costs $O(n_j \lg n_j) \le O(n_j^2)$, so the expected bound still holds, and the worst case is $O(n \lg n)$.

3. Keys are uniform on $[20, 70)$. How do you bucket-sort them?

   **Solution.** Map $x \mapsto (x - 20)/50$, which is uniform on $[0, 1)$, i.e. use bucket $\lfloor n (x - 20)/50 \rfloor$. The mapping is increasing, so bucket order is still key order.

4. Show that $E[\sum_j n_j^2] = 2n - 1$ and explain why this is the quantity that matters.

   **Solution.** Each $n_j$ is binomial$(n, 1/n)$, so $E[n_j^2] = \operatorname{Var} + \text{mean}^2 = (1 - 1/n) + 1$. Multiply by $n$ buckets: $2n - 1$. The total insertion-sort work is proportional to $\sum_j n_j^2$ (quadratic per bucket), so its expectation, $2n - 1$, bounds the expected sorting work.
