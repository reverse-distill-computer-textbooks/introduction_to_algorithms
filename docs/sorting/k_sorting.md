# Average Sorting (k-Sorted Arrays)

## What it is
An array $A[0..n]$ is **$k$-sorted** if the average of every contiguous window of length $k$ is nondecreasing:
$$\frac{1}{k}\sum_{j=i}^{i+k-1} A[j] \le \frac{1}{k}\sum_{j=i+1}^{i+k} A[j] \quad \text{for all } 0 \le i \le n - k - 1.$$
Canceling the shared $k-1$ terms shows that $A$ is $k$-sorted if and only if $A[i] \le A[i+k]$ for every $i$.

**Unpacking the definition.** The two windows $A[i..i+k-1]$ and $A[i+1..i+k]$ share $A[i+1..i+k-1]$; multiplying by $k$ and subtracting the common part leaves $A[i] \le A[i+k]$. So:
- $1$-sorted means $A[i] \le A[i+1]$: ordinary sorted order.
- $k$-sorted means each **residue class** $A[r], A[r+k], A[r+2k], \dots$ ($0 \le r < k$) is sorted — the classes are independent of each other.
- Every sorted array is $k$-sorted for every $k$, but not conversely: `[5, 1, 6, 2, 7, 3]` is 2-sorted (classes 5,6,7 and 1,2,3) with window sums 6, 7, 8, 9, 10, yet far from sorted.
- $n$-sorted (or $k \ge n$) imposes no condition.

## How it works
1. **Constructing a $k$-sorted array (`k_sort`)**: Partition the indices into $k$ strided residue classes $\{r, r+k, r+2k, \dots\}$ for $r = 0, \dots, k-1$. Each class has length $\le \lceil n/k \rceil$ and can be sorted independently in $O((n/k)\lg(n/k))$ time.
2. **Completely sorting a $k$-sorted array (`merge_k_sorted`)**: Because each residue class is already sorted, a $k$-way min-heap merge (like [heap priority queue](#/heap_priority_queue)) merges all $k$ streams into sorted order in $O(n \lg k)$ time. A counting argument (below) shows that $\Omega(n \lg(n/k))$ comparisons are needed to $k$-sort and $\Omega(n \lg k)$ to finish sorting, so both steps are optimal.

```mermaid
flowchart LR
  A["Input array A[0..n]"] -->|"Split into k strides r mod k"| B["Sort each stride in O((n/k) lg(n/k))"]
  B --> C["k-sorted: A[i] <= A[i+k]"]
  C -->|"k-way min-heap merge"| D["Fully sorted in O(n lg k)"]
```

```text
K-SORT(A, k)
  for r = 0 to k-1:
      sort the subsequence A[r], A[r+k], A[r+2k], ... in place    // any O(m lg m) sort

MERGE-K-SORTED(A, k)                      // A is k-sorted
  H = min-heap of pairs (A[r], r) for r = 0..k-1
  while H not empty:
      (v, i) = EXTRACT-MIN(H) ; output v
      if i + k < n: INSERT(H, (A[i+k], i+k))   // next element of the same class
```

## Worked example
$n = 10$, $k = 3$, `A = [9, 4, 7, 1, 8, 2, 6, 0, 5, 3]`.

```text
class r=0 (indices 0,3,6,9): 9 1 6 3 -> 1 3 6 9
class r=1 (indices 1,4,7)  : 4 8 0   -> 0 4 8
class r=2 (indices 2,5,8)  : 7 2 5   -> 2 5 7
3-sorted array: [1, 0, 2, 3, 4, 5, 6, 8, 7, 9]
check A[i] <= A[i+3]: 1<=3, 0<=4, 2<=5, 3<=6, 4<=8, 5<=7, 6<=9   ok
window sums (length 3): 3, 5, 9, 12, 15, 19, 21, 24              nondecreasing
merge: heap starts {1 (r0), 0 (r1), 2 (r2)}; extract 0, push 4; extract 1, push 3; ...
sorted: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
```
The array after `k_sort` is not sorted (0 after 1, 8 before 7) but satisfies the definition. Values produced by the repo's `k_sort` and `merge_k_sorted`.

## Correctness
- **k_sort:** after sorting class $r$, consecutive members $A[i]$ and $A[i+k]$ of that class satisfy $A[i] \le A[i+k]$; every pair $(i, i+k)$ lies in one class, so the array is $k$-sorted. Sorting one class touches no other class.
- **merge_k_sorted:** invariant — the heap holds, for each class not yet exhausted, its smallest not-yet-output element. Since each class is sorted, the overall smallest remaining element is the minimum of the class heads, which is what EXTRACT-MIN returns; pushing the class's next element restores the invariant.

## Complexity
* **`k_sort`**: $O(n \lg(n/k))$ time, which drops to $O(n)$ when $k = \Theta(n)$ and matches $O(n \lg n)$ when $k = 1$.
* **`merge_k_sorted`**: $O(n \lg k)$ time and $O(k)$ heap workspace (plus output vector).
* **`is_k_sorted`**: $\Theta(n)$ linear verification.

**k_sort derivation:** $k$ classes of size $m \approx n/k$, each sorted in $O(m \lg m)$: total $k \cdot \frac nk \lg\frac nk = n \lg\frac nk$.

**Lower bound for $k$-sorting** (decision-tree counting, distinct keys). How many inputs can one fixed output rearrangement $\sigma$ $k$-sort? Exactly as many as there are $k$-sorted arrangements of the $n$ values: choose which values go into each class (each class is then forced into sorted order), i.e. the multinomial
$$M = \frac{n!}{\big((n/k)!\big)^k}.$$
(For $n = 6$, $k = 2$: $720/36 = 20$, confirmed by enumerating all 720 permutations.) A correct algorithm needs a leaf for enough rearrangements to cover all $n!$ inputs, so it has at least $n!/M = ((n/k)!)^k$ leaves and height
$$\ge k \lg\big((n/k)!\big) = k\cdot\Theta\!\left(\frac nk \lg\frac nk\right) = \Theta\!\left(n \lg\frac nk\right).$$
For constant $k$ this is $\Omega(n \lg n)$: $k$-sorting is as hard as sorting. **Lower bound for finishing:** sorting a $k$-sorted array must distinguish all $M$ arrangements, so it needs $\lg M = \lg n! - k\lg((n/k)!) \approx n \lg k$ comparisons; the heap merge is optimal.

## When to use it
Whenever partial ordering with bounded sliding-window monotonicity suffices — or as a two-phase sorting pipeline splitting $n$ items into $k$ sorted arithmetic progressions before $k$-way merging. The same structure appears in Shellsort, whose passes produce $h$-sorted arrays for decreasing gaps $h$.

## In this implementation
`k_sort`, `merge_k_sorted`, and `is_k_sorted` validate both the elementwise $A[i] \le A[i+k]$ condition and the sliding-window sum monotonicity invariant against `slice::sort` across randomized $(n, k)$ pairs. In the Python mirror `k_sort` sorts the slice `a[r:n:k]` for each $r$, `merge_k_sorted` uses `heapq` with `(value, index)` pairs and pushes index $i + k$ after popping $i$, and `is_k_sorted(a, 0)` returns `False`.

## Exam traps
- $k$-sorted does **not** mean "each element is within $k$ positions of its sorted place" (that is a different notion, sometimes called $k$-nearly-sorted).
- The equivalence with $A[i] \le A[i+k]$ needs the window-sum cancellation; do not compare *all* elements $k$ apart in a window.
- The bound for $k$-sorting is $\Theta(n \lg(n/k))$, so it gets *easier* as $k$ grows; finishing the sort costs $\Theta(n \lg k)$, which gets *harder*. Their sum is $\Theta(n \lg n)$, as it must be.
- Merging needs a heap of size $k$; scanning all $k$ heads per output gives $O(nk)$.

## Practice problems
1. Is `[2, 1, 4, 3, 6, 5]` 2-sorted? Is `[3, 1, 2, 4]`?

   **Solution.** First: classes $2,4,6$ and $1,3,5$ are sorted, so yes. Second: class $r=0$ is $3, 2$ — not sorted ($A[0] = 3 > A[2] = 2$), so no.

2. 4-sort `[8, 3, 5, 1, 2, 7, 6, 4]`.

   **Solution.** Classes: indices 0,4: (8,2) → (2,8); 1,5: (3,7) unchanged; 2,6: (5,6) unchanged; 3,7: (1,4) unchanged. Result `[2, 3, 5, 1, 8, 7, 6, 4]`; check $A[i] \le A[i+4]$: 2≤8, 3≤7, 5≤6, 1≤4.

3. How many comparisons does any algorithm need, at least, to 2-sort 8 distinct numbers?

   **Solution.** Leaves ≥ $((8/2)!)^2 = 24^2 = 576$, so height ≥ $\lceil \lg 576 \rceil = 10$ (since $2^9 = 512 < 576 \le 1024$). Sorting each class of 4 needs at least $\lceil \lg 24\rceil = 5$ comparisons, $2 \times 5 = 10$, so the bound is achieved.

4. Explain why $k$-sorting with $k = \sqrt n$ followed by merging still costs Θ(n lg n) in total.

   **Solution.** $k$-sort: $n \lg(n/\sqrt n) = \tfrac12 n\lg n$. Merge: $n \lg \sqrt n = \tfrac12 n \lg n$. Total $n \lg n$ — the work is just split between the phases, consistent with the sorting lower bound.
