# Merge Sort

## What it is
Merge sort is the canonical **divide-and-conquer** algorithm and the book's first example of a recurrence. It guarantees Θ(n lg n) time on every input.

**Problem.** Input: a sequence $\langle a_1, \dots, a_n \rangle$ of keys from a totally ordered set. Output: a permutation $\langle a'_1, \dots, a'_n \rangle$ with $a'_1 \le a'_2 \le \dots \le a'_n$. A sort is **stable** if equal keys keep their input order; merge sort is stable when ties are taken from the left half.

**Divide and conquer** in general: *divide* the problem into smaller instances of the same problem, *conquer* them recursively (solving tiny ones directly), *combine* their solutions. For merge sort the divide step is trivial (find the midpoint) and all the work is in the combine step.

## How it works
1. **Divide** the array into two halves.
2. **Conquer** by sorting each half recursively (an array of one element is already sorted).
3. **Combine** with `MERGE`: repeatedly take the smaller front element of the two sorted halves — linear time.

```mermaid
flowchart TB
  A["38 27 43 3 9 82 10"] --> B["38 27 43 3"]
  A --> C["9 82 10"]
  B --> D["38 27"]
  B --> E["43 3"]
  C --> F["9 82"]
  C --> G["10"]
  D --> H["27 38"]
  E --> I["3 43"]
  F --> J["9 82"]
  G --> K["10"]
  H --> L["3 27 38 43"]
  I --> L
  J --> M["9 10 82"]
  K --> M
  L --> N["3 9 10 27 38 43 82"]
  M --> N
```

The running time satisfies `T(n) = 2T(n/2) + Θ(n)`, which the [master theorem](#/master_theorem) solves to `Θ(n lg n)`.

### Pseudocode
```text
MERGE(A, p, q, r)               // A[p..q] and A[q+1..r] are sorted
  L = copy of A[p..q] ; R = copy of A[q+1..r]
  i = 1 ; j = 1                  // next unused element of L and of R
  for k = p to r
      if j > |R| or (i ≤ |L| and L[i] ≤ R[j])   // "≤" keeps the sort stable
          A[k] = L[i] ; i = i + 1
      else
          A[k] = R[j] ; j = j + 1

MERGE-SORT(A, p, r)
  if p < r                       // zero or one element: already sorted
      q = ⌊(p + r) / 2⌋
      MERGE-SORT(A, p, q)
      MERGE-SORT(A, q+1, r)
      MERGE(A, p, q, r)
```
The 2nd and 3rd editions write `MERGE` with a sentinel value $\infty$ appended to both `L` and `R`, so the test "is this pile empty?" disappears; the 4th edition, like this repository, copies the leftover pile when one runs out. Both do exactly $r - p + 1$ copies into `A`.

### Worked merge
Merge $L = [2, 5, 7]$ and $R = [1, 3, 8, 9]$:
```text
compare 2 vs 1 → take 1      output 1
compare 2 vs 3 → take 2      output 1 2
compare 5 vs 3 → take 3      output 1 2 3
compare 5 vs 8 → take 5      output 1 2 3 5
compare 7 vs 8 → take 7      output 1 2 3 5 7
L is empty → copy 8, 9       output 1 2 3 5 7 8 9     (5 comparisons)
```
Merging piles of sizes $a$ and $b$ takes $\Theta(a + b)$ time and between $\min(a,b)$ and $a + b - 1$ key comparisons. Merging $[1, 2, 3]$ with $[4, 5, 6, 7]$ needs only 3.

## Correctness
**Loop invariant for MERGE.** At the start of each iteration of the `for` loop, $A[p..k-1]$ holds the $k - p$ smallest elements of $L$ and $R$ in sorted order, and $L[i]$ and $R[j]$ are the smallest elements of their arrays not yet copied.
- *Initialization:* $k = p$, the prefix is empty, $i = j = 1$ point at the minima of the sorted arrays.
- *Maintenance:* the branch copies the smaller of $L[i]$ and $R[j]$ (or the only one left). It is no smaller than anything already placed and no larger than anything remaining, so the prefix grows by one and stays the smallest elements in order; advancing $i$ or $j$ restores the second clause.
- *Termination:* $k = r + 1$, so $A[p..r]$ holds all $r - p + 1$ elements in sorted order.

**MERGE-SORT** is correct by strong induction on $n = r - p + 1$: for $n \le 1$ nothing needs doing; otherwise both halves are smaller (sizes $\lceil n/2 \rceil$ and $\lfloor n/2 \rfloor$, both $< n$ when $n \ge 2$), so they come back sorted and MERGE combines them correctly.

## Complexity
Θ(n lg n) time in all cases; Θ(n) auxiliary space; stable.

**Recurrence.** Dividing costs $\Theta(1)$, merging $\Theta(n)$:
$$T(n) = \begin{cases} \Theta(1) & n = 1 \\ T(\lceil n/2 \rceil) + T(\lfloor n/2 \rfloor) + \Theta(n) & n > 1. \end{cases}$$

**Recursion tree** (for $n = 2^k$, writing the merge cost as $cn$): the root costs $cn$; level 1 has two nodes of cost $cn/2$; level $d$ has $2^d$ nodes of cost $cn/2^d$, i.e. $cn$ per level. There are $\lg n$ levels of merging plus $n$ leaves of constant cost $d$:
```text
T(n) = cn·lg n + d·n = Θ(n lg n)
check n = 8, c = d = 1:  T(8) = 2T(4) + 8 = 2(2T(2) + 4) + 8 = 2(2(2·1 + 2) + 4) + 8 = 32 = 8·3 + 8 ✓
```
For general $n$ the depth is $\lceil \lg n \rceil$ and each level still costs at most $cn$, so the bound is unchanged. Unlike [insertion sort](#/insertion_sort), merge sort does **not** speed up on sorted input: best, average and worst cases are all $\Theta(n \lg n)$.

**Comparisons.** For $n = 2^k$ the worst case is $n \lg n - n + 1$ (17 for $n = 8$) and the best case $\frac{n}{2} \lg n$ (12 for $n = 8$, e.g. on sorted input). For any $n$ the worst case is $n\lceil \lg n \rceil - 2^{\lceil \lg n \rceil} + 1$ (11 for $n = 6$, 14 for $n = 7$), close to the lower bound $\lg(n!) \approx n \lg n - 1.44n$ for any [comparison sort](#/decision_tree_lower_bound).

**Space.** The two copies in MERGE use $\Theta(n)$ extra words at the top level (freed before the next merge), plus a $\Theta(\lg n)$ recursion stack. The procedure makes $2n - 1$ calls in total.

## When to use it
* Guaranteed worst-case bounds and stability (e.g. sorting records by several keys).
* External sorting and linked lists, where sequential access matters.
* It underlies [counting inversions](#/inversions) and [parallel merge sort](#/p_merge_sort).

Its weak points are the $\Theta(n)$ extra memory for arrays and a larger constant than [quicksort](#/quicksort) in RAM. Real libraries cut over to insertion sort on short runs (see [insertion/merge hybrids](#/insertion_merge_hybrids)) and exploit runs that are already sorted ("natural" merge sort, as in Timsort). On a linked list, MERGE just relinks nodes, so no extra array is needed.

## In this implementation
`merge` implements MERGE(A,p,q,r) with auxiliary vectors (the 3rd/4th-edition style, without sentinels). `merge_sort` is the recursive version, `merge_sort_bottom_up` the iterative one from Section 2.3's discussion.

In `python/algorithms/foundations/merge_sort.py` indices are 0-based and inclusive (`merge(a, p, q, r)` merges `a[p..=q]` and `a[q+1..=r]`), ties go to the left pile (`left[i] <= right[j]`), and the bottom-up version merges runs of width 1, 2, 4, … with `r = min(p + 2w − 1, n − 1)`, so a final short run is merged as is. It makes $\lceil \lg n \rceil$ passes.

## Exam traps
- "Merge sort is $O(n)$ on sorted input" is false; it always splits and merges.
- Using `<` instead of `≤` in MERGE makes it **unstable** (equal keys from the right overtake those on the left).
- The recursion stops at $p \ge r$ (size 0 or 1), not at size 2; and $q = \lfloor (p + r)/2 \rfloor$, which makes the left half the larger one when the size is odd.
- Merge sort is not in place for arrays: $\Theta(n)$ extra space, versus $\Theta(1)$ for [heapsort](#/heapsort).
- In the recurrence, the $\Theta(n)$ term is the *merge*, not the split. If someone splits in $\Theta(1)$ and merges in $\Theta(n^2)$, the total becomes $\Theta(n^2)$.

## Practice problems
**1.** How many key comparisons does MERGE make on $L = [4, 9]$, $R = [1, 2, 3, 10]$? Which elements are copied without a comparison?

**Solution.** $4$ vs $1$ → 1; $4$ vs $2$ → 2; $4$ vs $3$ → 3; $4$ vs $10$ → 4; $9$ vs $10$ → 9; $L$ is empty, so $10$ is copied without a comparison. Total 5 $= a + b - 1$, the maximum for sizes 2 and 4.

**2.** Show that merge sort makes 17 comparisons on $[1, 5, 3, 7, 2, 6, 4, 8]$ and explain why this is a worst case.

**Solution.** Bottom level: four merges of single elements, 1 comparison each: 4. Middle level: $[1,5]+[3,7]$ alternates and needs 3; $[2,6]+[4,8]$ also 3: total 6. Top: $[1,3,5,7]+[2,4,6,8]$ alternates all the way and needs 7. Sum $4 + 6 + 7 = 17$. Every merge used the maximum $a + b - 1$, which happens when the two piles interleave perfectly, so no input does worse; $17 = 8 \cdot 3 - 8 + 1$.

**3.** Prove that MERGE-SORT on $n \ge 1$ elements makes exactly $2n - 1$ calls (counting the first).

**Solution.** Let $C(n)$ be the number of calls. $C(1) = 1$. For $n \ge 2$, $C(n) = 1 + C(\lceil n/2 \rceil) + C(\lfloor n/2 \rfloor)$. By strong induction, $C(n) = 1 + (2\lceil n/2 \rceil - 1) + (2\lfloor n/2 \rfloor - 1) = 2n - 1$. Equivalently, the recursion tree is a full binary tree with $n$ leaves, so it has $n - 1$ internal nodes. (Checked by simulation: 13 elements give 25 calls.)

**4.** A three-way merge sort splits into thirds, sorts each recursively and merges the three lists by repeatedly taking the smallest of the three fronts. Give its recurrence and running time, and the worst-case comparisons per output element in the merge.

**Solution.** $T(n) = 3T(n/3) + \Theta(n)$. With $a = 3$, $b = 3$, $n^{\log_3 3} = n$ matches $f(n)$, so $T(n) = \Theta(n \lg n)$, the same order. Choosing the minimum of three fronts takes 2 comparisons, so the merge uses up to about $2n$ comparisons per level over $\log_3 n$ levels: $2 n \log_3 n \approx 1.26\, n \lg n$, more than the $n \lg n$ of the two-way version. Splitting more ways does not help comparison counts.

**5.** Records $(3,a), (1,b), (3,c), (2,d), (1,e)$ are sorted by their number. What does a stable merge sort output? What could go wrong with `<` in MERGE?

**Solution.** Stable output: $(1,b), (1,e), (2,d), (3,a), (3,c)$, with equal keys in input order. With `<`, equal fronts are taken from the right pile. The left part $[(3,a),(1,b),(3,c)]$ already becomes $[(1,b),(3,c),(3,a)]$, and the final merge with $[(1,e),(2,d)]$ outputs $(1,e), (1,b), (2,d), (3,c), (3,a)$: sorted by number, but both pairs of equal keys are reversed.

**6.** How many passes does the bottom-up version make on $n = 13$, and what run widths are merged?

**Solution.** Widths 1, 2, 4, 8, giving 4 $= \lceil \lg 13 \rceil$ passes. In the last pass the runs are $a[0..7]$ and the short run $a[8..12]$, merged as is. Each pass moves every element once, so the total time is $\Theta(n \lceil \lg n \rceil)$.
