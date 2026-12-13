# Selection Sort

## What it is
Exercise 2.2-2 of CLRS: find the smallest element of `A`, swap it into position 1, then the second smallest into position 2, and so on. The book uses it to practise loop invariants and to show that an algorithm can have the **same** Θ(n²) running time in every case.

Selection sort is the simplest member of the **selection** family of sorts: build the output one position at a time by repeatedly extracting the minimum of what is left. [Heapsort](#/heapsort) follows the same plan but keeps the unsorted part in a heap, so each extraction costs $O(\lg n)$ instead of $\Theta(n)$.

## How it works
```mermaid
flowchart TB
  A["[64 25 12 22 11]"] -->|min=11 ↔ pos 0| B["[11 | 25 12 22 64]"]
  B -->|min=12 ↔ pos 1| C["[11 12 | 25 22 64]"]
  C -->|min=22 ↔ pos 2| D["[11 12 22 | 25 64]"]
  D -->|min=25 ↔ pos 3| E["[11 12 22 25 64]"]
```
Invariant: `A[1..i-1]` contains the `i-1` smallest elements in sorted order. Only the first `n-1` elements need to be selected — the last is then automatically in place.

```text
SELECTION-SORT(A[1..n])
  for i = 1 to n − 1
      m = i                              // index of the smallest element seen so far
      for j = i + 1 to n
          if A[j] < A[m]: m = j
      swap A[i] with A[m]                // may swap an element with itself
```

### Worked trace
$A = [29, 10, 14, 37, 13]$ (0-based positions, as in the code):
```text
i = 0: scan 10,14,37,13 → min 10 at 1;   swap → [10 | 29, 14, 37, 13]   4 comparisons
i = 1: scan 14,37,13    → min 13 at 4;   swap → [10, 13 | 14, 37, 29]   3 comparisons
i = 2: scan 37,29       → min 14 at 2;   self-swap → unchanged          2 comparisons
i = 3: scan 29          → min 29 at 4;   swap → [10, 13, 14, 29 | 37]   1 comparison
```
Total $4 + 3 + 2 + 1 = 10 = \binom{5}{2}$ comparisons and 4 swaps (one of them a self-swap). The last element, 37, was never selected: once the four smallest are in place, the remaining one must be the largest.

## Complexity
Θ(n²) comparisons in best, average and worst case, but only Θ(n) swaps (at most `n-1`). O(1) space; not stable in this form.

**Exact counts.** Pass $i$ (1-based) compares $A[m]$ with each of the $n - i$ elements after position $i$, whatever the data:
$$C(n) = \sum_{i=1}^{n-1} (n - i) = \frac{n(n-1)}{2}.$$
So the running time is $\Theta(n^2)$ on **every** input, sorted or not. The only data-dependent work is the assignment `m = j`, executed between 0 times (sorted input) and $\lfloor n^2/4 \rfloor$ times; on random input it is only $\Theta(n \lg n)$ on average (a simulation on random arrays of 200 elements gives about 780), which does not change the quadratic total.

**Why the comparisons cannot be reduced within this strategy.** Finding the minimum of $k$ elements needs at least $k - 1$ comparisons: every element except the winner must lose at least one comparison. Selection sort re-finds a minimum from scratch on $n, n-1, \dots, 2$ elements and keeps no information between passes, so $n(n-1)/2$ comparisons are inherent to it. Heapsort beats this by remembering the outcomes of earlier comparisons in the heap.

**Data movement.** At most $n - 1$ swaps, i.e. $O(n)$ writes, versus up to $n(n-1)/2$ element shifts for [insertion sort](#/insertion_sort) on reversed input.

| | selection sort | insertion sort |
|---|---|---|
| comparisons | $n(n-1)/2$ always | $n - 1$ (sorted) to $n(n-1)/2$ (reversed) |
| writes | $\le n - 1$ swaps | up to $n(n-1)/2$ shifts |
| stable | no (as written) | yes |
| adaptive to sorted input | no | yes |

**Stability.** The long-distance swap can jump an element over an equal one. Sorting by key $[2_a, 2_b, 1]$: pass 1 swaps $2_a$ with $1$, giving $[1, 2_b, 2_a]$, and pass 2 finds no smaller element, so the result has $2_b$ before $2_a$. A stable version inserts the minimum at position $i$ by shifting the block $A[i..m-1]$ right instead of swapping, at the price of $\Theta(n^2)$ writes.

## When to use it
When writes are far more expensive than reads (e.g. flash memory) because it performs the minimum number of swaps. Otherwise prefer insertion sort or an O(n lg n) algorithm.

It is also a useful model answer for exam questions on loop invariants and on line-by-line cost counting in the [RAM model](#/ram_model), because its cost does not depend on the input order.

## In this implementation
Generic over `PartialOrd`; tested against `slice::sort`.

In `python/algorithms/foundations/selection_sort.py`, `selection_sort(a)` sorts in place with 0-based indices, uses strict `<` (so among equal minima the first one is selected), returns immediately for $n < 2$, and always performs the swap at the end of a pass, even when $m = i$.

## Exam traps
- The outer loop runs $n - 1$ times, not $n$; the inner loop starts at $i + 1$.
- Selection sort's best case is **not** linear: sorted input still costs $n(n-1)/2$ comparisons. (Insertion sort's best case is linear.)
- "Few swaps" does not mean "fast": comparisons dominate the running time.
- It is not stable as usually written, even though it uses strict `<`; the instability comes from the swap, not the comparison.
- Do not confuse it with insertion sort: selection sort chooses *which element* goes into position $i$; insertion sort chooses *which position* the next element goes into.

## Practice problems
**1.** Trace selection sort on $[5, 4, 3, 2, 1]$. How many comparisons, swaps and `m = j` assignments occur?

**Solution.** Pass 0: the minimum is updated four times (to 4, 3, 2, 1), swap 5↔1: $[1, 4, 3, 2, 5]$. Pass 1: updated to 3 then 2, swap 4↔2: $[1, 2, 3, 4, 5]$. Passes 2 and 3: no updates, self-swaps. Comparisons $4 + 3 + 2 + 1 = 10$, swaps 4 (two of them self-swaps), assignments $4 + 2 = 6$. Six is $\lfloor 5^2/4 \rfloor$, the largest number of assignments any 5-element input can cause.

**2.** How many comparisons does selection sort make on 1000 elements that are already sorted, and how many does insertion sort make?

**Solution.** Selection sort: $1000 \cdot 999/2 = 499\,500$ regardless of order. Insertion sort on sorted input compares each new key once with its left neighbour: $999$.

**3.** Records $(3,x), (1,y), (3,z), (1,w)$ are sorted by number. What does the swap-based selection sort output, and is it stable here?

**Solution.** Pass 1: the minimum key 1 is first found at $(1,y)$ (strict `<` keeps the first), swap with position 1: $[(1,y), (3,x), (3,z), (1,w)]$. Pass 2: the minimum of the rest is $(1,w)$, swapped with $(3,x)$: $[(1,y), (1,w), (3,z), (3,x)]$. Pass 3: $(3,z)$ is not beaten by $(3,x)$, self-swap. Output $(1,y), (1,w), (3,z), (3,x)$: the 1s kept their order but the 3s did not, so it is not stable.

**4.** Suppose a comparison costs 1 unit and a swap costs 50 units (writes to slow memory). For $n = 100$, compare the worst-case cost of selection sort with insertion sort, counting each insertion-sort shift as one third of a swap.

**Solution.** Selection sort: $4950$ comparisons $+ 99 \times 50 = 4950 + 4950 = 9900$. Insertion sort on reversed input: about $4950$ comparisons and $4950$ shifts costing $50/3$ each: $4950 + 82\,500 = 87\,450$. Selection sort is almost 9 times cheaper in this cost model, which is its one practical niche.

**5.** Explain why any algorithm that, like selection sort, finds each next-smallest element by scanning the remaining elements without reusing earlier comparisons must make at least $n(n-1)/2$ comparisons.

**Solution.** Finding the minimum of $k$ elements requires $k - 1$ comparisons, because each of the $k - 1$ non-minimum elements must lose at least once, and a comparison produces only one loser. Doing this for $k = n, n-1, \dots, 2$ without reuse costs $\sum_{k=2}^{n}(k-1) = n(n-1)/2$. Sorting in $O(n \lg n)$ requires reusing information, as heapsort and merge sort do.
