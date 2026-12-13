# Insertion Sort

## What it is
Insertion sort is the first algorithm in CLRS and the model for how the book analyses algorithms. It sorts the way many people sort a hand of playing cards: keep the left part sorted, pick up the next card, and slide it left until it sits in the right place.

**The sorting problem.** Input: a sequence of $n$ keys $\langle a_1, \dots, a_n \rangle$ from a totally ordered set. Output: a permutation $\langle a'_1, \dots, a'_n \rangle$ of the input with $a'_1 \le a'_2 \le \dots \le a'_n$. Insertion sort solves it **in place** (only $O(1)$ extra memory) and **stably** (equal keys keep their input order).

## How it works
For `j = 2 … n`, take `A[j]` as the **key** and shift every larger element of the sorted prefix `A[1..j-1]` one slot to the right, then drop the key into the gap.

```mermaid
flowchart LR
  A["5 2 4 6 1 3"] --> B["2 5 | 4 6 1 3"]
  B --> C["2 4 5 | 6 1 3"]
  C --> D["2 4 5 6 | 1 3"]
  D --> E["1 2 4 5 6 | 3"]
  E --> F["1 2 3 4 5 6"]
```

**Loop invariant** (the book's proof technique): at the start of each iteration of the outer loop, `A[1..j-1]` holds the original first `j-1` elements in sorted order.

### Pseudocode (0-indexed "moving hole" form, as in the implementation)
```text
INSERTION-SORT(A[0..n-1])
  for j = 1 to n-1
      key  = A[j]
      hole = j                        # A[hole] is a free slot
      while hole > 0 and A[hole-1] > key
          A[hole] = A[hole-1]         # shift a larger element right
          hole = hole - 1
      A[hole] = key
```
The strict test `A[hole-1] > key` is what makes the sort **stable**: an equal element already in the prefix is never jumped over.

## Worked example
Sort $A = [6, 3, 8, 2, 5]$. The bar separates the sorted prefix from the rest; a "shift" is one execution of the inner-loop body.

| $j$ | key | array after inserting the key | shifts | key comparisons |
|---|---|---|---|---|
| — | — | `6 ‖ 3 8 2 5` | — | — |
| 1 | 3 | `3 6 ‖ 8 2 5` | 1 (6) | 1 (then `hole = 0` stops the loop) |
| 2 | 8 | `3 6 8 ‖ 2 5` | 0 | 1 (`6 > 8` fails) |
| 3 | 2 | `2 3 6 8 ‖ 5` | 3 (8, 6, 3) | 3 (then `hole = 0`) |
| 4 | 5 | `2 3 5 6 8` | 2 (8, 6) | 3 (`3 > 5` fails) |

Totals: 6 shifts, 8 comparisons. Check: the inversions of the input are (6,3), (6,2), (6,5), (3,2), (8,2), (8,5) — exactly **6**, equal to the shift count, as the analysis below predicts.

## Correctness (loop invariant)
**Invariant.** At the start of the iteration with index $j$, `A[0..j-1]` consists of the elements originally in positions $0..j-1$, in sorted order.

* **Initialization.** Before the first iteration ($j = 1$), `A[0..0]` is one original element — trivially sorted.
* **Maintenance.** The inner loop moves each element of the prefix that is greater than `key` one place right (keeping their relative order) and stops at the first `hole` with `hole = 0` or `A[hole-1] ≤ key`. Everything left of `hole` is $\le$ key (untouched, and the prefix was sorted); everything right of it is $>$ key. Writing `key` into `A[hole]` leaves `A[0..j]` sorted and holding exactly the original first $j+1$ elements; incrementing $j$ restores the invariant. (A fully formal proof gives the inner loop its own invariant: "`A[hole+1..j]` holds, in order, the prefix elements greater than key seen so far".)
* **Termination.** The loop exits with $j = n$, so `A[0..n-1]` — the whole array — is the original multiset in sorted order. ∎

## Complexity
| Case | Time |
|---|---|
| Best (already sorted) | Θ(n) |
| Worst (reverse sorted) | Θ(n²) |
| Average | Θ(n²) |
| Extra space | O(1) — in place, stable |

### Deriving the bounds
Let $s_j$ be the number of shifts made while inserting the key from position $j$. Each outer iteration costs a constant plus a constant per shift, so
$$T(n) = \Theta\Big(n + \sum_{j=1}^{n-1} s_j\Big).$$

**Key fact: $\sum_j s_j = I(A)$, the number of inversions** (pairs $i < j$ with $A[i] > A[j]$). When the key from position $j$ is inserted, the prefix holds exactly the original elements to its left, and the key moves past precisely the larger ones — one shift per inversion whose right end is $j$. Hence $T(n) = \Theta(n + I(A))$.

* **Best case:** sorted input has $I = 0$: $n-1$ comparisons, no shifts, $T(n) = \Theta(n)$.
* **Worst case:** reverse-sorted distinct keys invert every pair: $I = \binom{n}{2} = n(n-1)/2$, so $T(n) = \Theta(n^2)$. Charging a constant $c_\ell$ to each pseudocode line, as CLRS does, gives a quadratic $an^2 + bn + c$.
* **Average case:** for a uniformly random permutation let $X_{ij}$ indicate that pair $i<j$ is inverted. By symmetry $\Pr\{X_{ij} = 1\} = 1/2$, so by linearity of expectation $E[I] = \binom{n}{2}\cdot\tfrac12 = n(n-1)/4$ — still $\Theta(n^2)$, half the worst case.

**Exact comparisons** (key vs. element) $= I + (n-1) - z$, where $z$ is the number of keys that travel all the way to position 0 (their loop ends on `hole > 0`, not on a failed comparison). Example above: $6 + 4 - 2 = 8$. ✓

**Space:** $O(1)$ extra — one `key` and one index.

## When to use it
* Small inputs or nearly sorted data (cost is Θ(n + inversions)).
* As the base case of faster hybrid sorts (e.g. quicksort/merge sort cut over below ~16 elements; also used in bucket sort).
* Online setting: it can sort elements as they arrive.

Related: [selection sort](#/selection_sort) also makes $\Theta(n^2)$ comparisons but always, even on sorted input; [bubble sort](#/bubble_sort) makes the same number of swaps ($= I$) but more comparisons; [merge sort](#/merge_sort) is $\Theta(n \lg n)$ in every case; [binary insertion sort and the merge hybrid](#/insertion_merge_hybrids) refine it directly. The $\Omega(n \lg n)$ [comparison-sort lower bound](#/decision_tree_lower_bound) does not contradict the $\Theta(n)$ best case: the lower bound is about the worst case.

## Variants and edge cases
* **Non-increasing order:** flip the test to `A[hole-1] < key`.
* **Sentinel:** if $-\infty$ is stored in front of the array, the `hole > 0` test can be dropped.
* **Linked lists:** insertion needs no shifting, but finding the place is still a linear scan; the bound is unchanged.
* **Nearly sorted input:** if every element is at most $k$ places from its sorted position, then $I < 2nk$ (practice problem 3), so the time is $O(nk)$.
* Arrays of length 0 or 1: the outer loop never runs.

## Exam traps
* "Best case $\Theta(n)$" does **not** make insertion sort $O(n)$; its worst case is $\Theta(n^2)$. Always say which case you mean.
* Average case means a **uniformly random permutation**; the expected number of inversions is $n(n-1)/4$, not $n(n-1)/2$.
* Binary-searching the insertion point cuts *comparisons* to $O(n \lg n)$ but not *time* — the shifts stay $\Theta(n^2)$ in the worst case.
* Testing `≥` instead of `>` in the inner loop loses stability.
* In a loop-invariant proof, the termination step must use the loop variable's value at exit ($j = n$) — that is what turns the invariant into the correctness claim.

## Practice problems
1. How many shifts does insertion sort make on $[4, 1, 3, 9, 7, 2]$?
   **Solution.** Shifts = inversions. 4 precedes the smaller 1, 3, 2 (3); 1: none; 3 > 2 (1); 9 > 7, 2 (2); 7 > 2 (1). Total $3+1+2+1 = 7$.
2. Give exact counts of shifts and key comparisons on a reverse-sorted array of $n$ distinct keys.
   **Solution.** Every pair is inverted, so shifts $= n(n-1)/2$. Every key ends at position 0, so $z = n-1$ and comparisons $= n(n-1)/2 + (n-1) - (n-1) = n(n-1)/2$. For $n = 6$: 15 and 15.
3. An array is *$k$-sorted* if each element is at most $k$ positions from its sorted position. Show insertion sort runs in $O(nk)$ on it.
   **Solution.** Let $y$ precede $x$ with $y > x$ (an inversion). In sorted order $y$ comes after $x$. Writing $\mathrm{pos}$ for current and $\mathrm{fin}$ for final positions: $\mathrm{pos}(x) - \mathrm{pos}(y) = (\mathrm{pos}(x) - \mathrm{fin}(x)) + (\mathrm{fin}(x) - \mathrm{fin}(y)) + (\mathrm{fin}(y) - \mathrm{pos}(y)) < k + 0 + k$. So every such $y$ lies within the $2k-1$ positions before $x$: each $x$ is the right end of fewer than $2k$ inversions, $I < 2nk$, and $T = \Theta(n + I) = O(nk)$.
4. Show that on a uniformly random permutation of $n$ distinct keys the expected number of key comparisons is $n(n-1)/4 + n - H_n$, where $H_n = \sum_{i=1}^n 1/i$.
   **Solution.** Comparisons $= I + (n-1) - z$ and $E[I] = n(n-1)/4$. The key from 0-indexed position $j$ reaches position 0 iff it is the minimum of the first $j+1$ elements, probability $1/(j+1)$; so $E[z] = \sum_{j=1}^{n-1} \frac{1}{j+1} = H_n - 1$. Total $n(n-1)/4 + (n-1) - (H_n - 1) = n(n-1)/4 + n - H_n$. Check $n = 3$: $1.5 + 3 - 11/6 = 8/3$, which matches averaging the comparison counts of all 6 permutations.
5. Is the sort still stable if the inner test is `A[hole-1] >= key`? Run it on $[2_a, 2_b]$.
   **Solution.** No. At $j = 1$ the key is $2_b$; `2_a >= 2_b` holds, so $2_a$ shifts right and the output is $[2_b, 2_a]$ — equal keys exchanged. It still sorts correctly, just unstably (and with more shifts).

## In this implementation
`insertion_sort` and the non-increasing variant `insertion_sort_desc` (Exercise 2.1-2) work on any `PartialOrd + Clone` slice; a test checks stability.
