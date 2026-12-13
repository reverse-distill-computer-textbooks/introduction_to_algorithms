# Bubble Sort

## What it is
Problem 2-2 of CLRS asks you to prove that `BUBBLESORT` is correct (two loop invariants) and to compare its running time to insertion sort. Each pass "bubbles" the smallest remaining element to the front by swapping adjacent inverted pairs.

Bubble sort is a comparison sort that only ever exchanges **adjacent** elements. It is in place and stable (equal neighbours are never swapped). Its value for a student is as an exercise in nested loop invariants and in counting inversions.

## How it works
```mermaid
flowchart LR
  A["5 1 4 2 8"] -->|"pass 1"| B["1 5 2 4 8"]
  B -->|"pass 2"| C["1 2 5 4 8"]
  C -->|"pass 3"| D["1 2 4 5 8"]
```
Invariant of the inner loop: `A[j]` is the smallest element of `A[j..n]`. Invariant of the outer loop: `A[1..i]` is sorted and contains the `i` smallest elements.

### Pseudocode (0-indexed, the variant used by `bubble_sort`)
```text
BUBBLE-SORT(A[0..n-1])
  for i = 0 to n-1
      for j = n-1 downto i+1           # sweep right to left
          if A[j] < A[j-1]
              exchange A[j] and A[j-1]

BUBBLE-SORT-EARLY-EXIT(A[0..n-1])       # left-to-right passes, largest sinks right
  repeat
      swapped = false
      for j = 1 to n-1
          if A[j] < A[j-1]
              exchange A[j] and A[j-1]; swapped = true
  until not swapped
```

## Worked example
$A = [4, 1, 3, 9, 2]$ with BUBBLE-SORT. Within a pass, $j$ runs from 4 down to $i+1$.

| pass $i$ | comparisons ($j$ values) | swaps made | array after the pass |
|---|---|---|---|
| 0 | $j = 4,3,2,1$ | (9,2), (3,2), (4,1) — 3 swaps | `1 4 2 3 9` |
| 1 | $j = 4,3,2$ | (4,2) — 1 swap | `1 2 4 3 9` |
| 2 | $j = 4,3$ | (4,3) — 1 swap | `1 2 3 4 9` |
| 3 | $j = 4$ | none | `1 2 3 4 9` |
| 4 | none | none | `1 2 3 4 9` |

Totals: $4+3+2+1 = 10 = \binom{5}{2}$ comparisons and 5 swaps. The input's inversions are (4,1), (4,3), (4,2), (3,2), (9,2) — exactly 5. ✓ Note that after pass $i$ the prefix `A[0..i]` holds the $i+1$ smallest values in order, as the outer invariant says.

## Correctness
Stated 0-indexed (the 1-indexed versions above are the same statements shifted by one).

**Inner invariant.** At the start of each inner iteration with index $j$, `A[j]` is a smallest element of `A[j..n-1]`, and `A[i..n-1]` is a permutation of what it was when the inner loop started.
* *Initialization:* $j = n-1$; `A[n-1..n-1]` has one element.
* *Maintenance:* if `A[j-1] > A[j]` they are exchanged, so afterwards `A[j-1]` is the smaller of the two, hence a smallest element of `A[j-1..n-1]`; otherwise `A[j-1] ≤ A[j]` already gives this. Decrementing $j$ restores the invariant; exchanges only permute.
* *Termination:* the loop ends at $j = i$, so `A[i]` is a smallest element of `A[i..n-1]`.

**Outer invariant.** At the start of iteration $i$, `A[0..i-1]` contains the $i$ smallest elements of the array in sorted order, and the whole array is a permutation of the input.
* *Initialization:* $i = 0$, empty prefix.
* *Maintenance:* the inner loop only touches `A[i..n-1]`, so the prefix is unchanged, and it leaves in `A[i]` a smallest element of the rest — which is $\ge$ everything in the prefix. So `A[0..i]` holds the $i+1$ smallest elements in order.
* *Termination:* at $i = n$ the whole array is sorted. ∎

Proving sortedness alone is not enough: one must also show the output is a **permutation** of the input — trivial here, since the only operation is an exchange.

## Complexity
Θ(n²) comparisons; swaps equal the number of [inversions](#/inversions). The book's point: its worst case matches insertion sort, but it does more swaps in practice.

**Comparisons.** Pass $i$ makes $n-1-i$ comparisons regardless of the data: $\sum_{i=0}^{n-1}(n-1-i) = n(n-1)/2$. So BUBBLE-SORT is $\Theta(n^2)$ in **every** case, even on sorted input — unlike [insertion sort](#/insertion_sort), whose best case is $\Theta(n)$.

**Swaps = inversions.** Exchanging an adjacent inverted pair $(A[j-1], A[j])$ removes exactly that one inversion and changes no other pair's relative order. The array is sorted iff it has no inversions, so the number of swaps is exactly $I(A)$: $0$ best, $n(n-1)/2$ worst, $n(n-1)/4$ expected on a random permutation. Insertion sort performs the same number of element moves ($I(A)$ shifts), but a swap costs three assignments versus one per shift, which is why bubble sort is slower in practice.

**Early exit.** With left-to-right passes, an element that has at least one larger element to its left moves exactly one place left per pass. If $L$ is the largest number of larger elements to the left of any single element, the early-exit version makes exactly $L + 1$ passes (the last one confirms no swaps; the formula was verified on all permutations of up to 7 elements). Sorted input: 1 pass, $n-1$ comparisons — $\Theta(n)$. A small element near the end (a "turtle") forces many passes: $[2,3,4,5,1]$ needs 5 passes, while $[5,1,2,3,4]$ needs only 2.

**Space:** $O(1)$.

## When to use it
Almost never in practice — it is a teaching algorithm. The early-exit version is Θ(n) on sorted data.

Its one structural virtue — only adjacent compare-exchanges in a fixed pattern — makes it a [sorting network](#/comparison_network) (the odd–even transposition variant), and the "swaps = inversions" fact is a handy lemma.

## Variants
* **Cocktail-shaker sort:** alternate left-to-right and right-to-left passes so both large and small out-of-place elements move quickly; still $\Theta(n^2)$ worst case.
* **Shrinking range:** after a left-to-right pass, everything beyond the last swap position is final; restricting the next pass there saves comparisons.
* **Odd–even transposition sort:** compare pairs (0,1),(2,3),… then (1,2),(3,4),…; $n$ rounds suffice and each round is fully parallel.

## Exam traps
* Plain BUBBLE-SORT is $\Theta(n^2)$ even on sorted input; only the early-exit version has a $\Theta(n)$ best case.
* "Same worst case as insertion sort" ≠ "same speed": same number of moves, but more comparisons on average and costlier moves.
* Testing `A[j] ≤ A[j-1]` instead of `<` makes the fixed-loop version **unstable**, and makes the early-exit version loop forever on any input containing duplicates (once equal keys become neighbours they are swapped back and forth on every pass).
* A correctness proof must cover both sortedness and the permutation property.

## Practice problems
1. How many comparisons and swaps does BUBBLE-SORT make on $[3, 1, 2, 1]$?
   **Solution.** Comparisons $= \binom{4}{2} = 6$ (data-independent). Swaps = inversions: 3 > 1, 2, 1 (3 pairs); 1 > 1? no; 2 > 1 (1 pair). Total 4.
2. Prove that any algorithm that sorts using only exchanges of adjacent elements needs at least $n(n-1)/2$ exchanges in the worst case.
   **Solution.** An adjacent exchange changes the inversion count by exactly $\pm 1$. Reverse-sorted input of distinct keys has $n(n-1)/2$ inversions and the sorted output has 0, so at least $n(n-1)/2$ exchanges are needed.
3. How many passes does BUBBLE-SORT-EARLY-EXIT make on $[6, 2, 7, 1, 5]$?
   **Solution.** Larger-to-the-left counts: 6: 0; 2: 1 (6); 7: 0; 1: 3 (6, 2, 7); 5: 2 (6, 7). $L = 3$, so $3 + 1 = 4$ passes. Check: after pass 1 `2 6 1 5 7`, pass 2 `2 1 5 6 7`, pass 3 `1 2 5 6 7`, pass 4 no swaps.
4. What is the expected number of swaps on a uniformly random permutation of 10 distinct keys?
   **Solution.** Swaps = inversions, whose expectation is $\binom{10}{2}/2 = 45/2 = 22.5$.
5. Keep the outer loop of BUBBLE-SORT but run the inner loop left to right (`for j = i+1 to n-1`). Is the result still a sorting algorithm? Test it on $[2, 3, 1]$.
   **Solution.** No. A left-to-right sweep over `A[i..n-1]` carries the **largest** element of that range to the end; it does not put the smallest at position $i$, so the outer invariant breaks. On $[2,3,1]$: $i = 0$: $j = 1$ (3 < 2? no), $j = 2$ (1 < 3, swap) → `2 1 3`; $i = 1$: $j = 2$ (3 < 1? no); $i = 2$: nothing. Output `2 1 3` — not sorted. (Shrinking the range from the right instead, `for j = 1 to n-1-i`, would be correct.)

## In this implementation
`bubble_sort` follows the pseudocode; `bubble_sort_early_exit` returns the number of passes performed.
