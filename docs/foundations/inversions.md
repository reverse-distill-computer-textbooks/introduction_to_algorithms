# Counting Inversions

## What it is
An **inversion** in `A` is a pair `i < j` with `A[i] > A[j]`. Problem 2-4 shows that the number of inversions measures how far an array is from sorted (it is exactly the number of swaps [bubble sort](#/bubble_sort) performs and governs [insertion sort](#/insertion_sort)'s running time). An array of distinct elements has at most n(n−1)/2 inversions.

**Facts worth memorising** (write $I(A)$ for the inversion count of an array of $n$ distinct keys):
* $0 \le I(A) \le \binom{n}{2}$; $I = 0$ iff $A$ is sorted, $I = \binom{n}{2}$ iff it is sorted in reverse.
* Exchanging two **adjacent** elements changes $I$ by exactly $\pm 1$ (only that pair's order changes).
* For a uniformly random permutation, $E[I] = \binom{n}{2}/2 = n(n-1)/4$ (each pair is inverted with probability $1/2$; add up indicator variables).
* Insertion sort runs in $\Theta(n + I)$ time; bubble sort makes exactly $I$ swaps.

**Problem.** Given $A[0..n-1]$, compute $I(A)$. Brute force checks all $\binom{n}{2}$ pairs in $\Theta(n^2)$; divide and conquer does it in $\Theta(n \lg n)$.

## How it works
Modify [merge sort](#/merge_sort): during `MERGE`, whenever an element of the **right** half is placed before the remaining `m` elements of the **left** half, it forms `m` inversions with them. Summing over all merges counts every inversion exactly once.

```mermaid
flowchart TB
  A["[2 3 8 | 6 1]"] --> L["left sorted [2 3 8]"]
  A --> R["right sorted [1 6]"]
  L --> M["merge: 1 jumps over 3 → +3, 6 jumps over 8 → +1"]
  R --> M
  M --> T["cross inversions = 4, plus 1 inside the right half (6,1) → 5"]
```

### Pseudocode
```text
SORT-AND-COUNT(A, lo, hi)              # sorts A[lo..hi-1], returns its inversions
  if hi - lo < 2: return 0
  mid = ⌊(lo + hi)/2⌋
  inv = SORT-AND-COUNT(A, lo, mid) + SORT-AND-COUNT(A, mid, hi)
  L = copy of A[lo..mid-1];  R = copy of A[mid..hi-1]     # both sorted
  i = 0; j = 0
  for k = lo to hi-1
      if j == |R| or (i < |L| and L[i] <= R[j])
          A[k] = L[i]; i = i + 1                 # left element first: no new inversion
      else
          inv = inv + (|L| - i)                  # R[j] is smaller than L[i..]
          A[k] = R[j]; j = j + 1
  return inv
```

## Correctness
Every inversion $(p, q)$ with $p < q$ in the range $[lo, hi)$ is of exactly one kind: both in the left half, both in the right half, or **split** ($p$ left, $q$ right). The recursive calls count the first two kinds (by induction on the range length). For split inversions: when $R[j]$ is output, the left elements still waiting are $L[i..|L|-1]$. Since $L$ is sorted and the test $L[i] \le R[j]$ failed, all of them are $> R[j]$, and each of them came from an earlier position in the original array. Conversely, every left element greater than $R[j]$ is still waiting at that moment (it would only have been output if it were $\le$ some right element $\le R[j]$). So $|L| - i$ is exactly the number of split inversions whose right end is $R[j]$. Sorting the halves does not change which split pairs are inversions, because it only reorders elements *within* a half.

The tie rule matters: equal keys are not an inversion, so on a tie the **left** element must go first (`<=`); otherwise equal pairs would be counted.

## Worked example
$A = [3, 7, 1, 8, 2, 6]$.

| subproblem | sorted halves | split inversions added | subtotal |
|---|---|---|---|
| `[7, 1]` | `[7]` · `[1]` | 1 placed before 7: +1 | 1 |
| `[3, 7, 1]` | `[3]` · `[1, 7]` | 1 before 3: +1; 7: +0 | 0 + 1 + 1 = 2 |
| `[2, 6]` | `[2]` · `[6]` | none | 0 |
| `[8, 2, 6]` | `[8]` · `[2, 6]` | 2 before 8: +1; 6 before 8: +1 | 0 + 0 + 2 = 2 |
| whole | `[1, 3, 7]` · `[2, 6, 8]` | 2 before 3, 7: +2; 6 before 7: +1; 8: +0 | 2 + 2 + 3 = **7** |

Brute-force check: (3,1), (3,2), (7,1), (7,2), (7,6), (8,2), (8,6) — 7 inversions. ✓

## Complexity
Θ(n lg n) time, Θ(n) space (versus Θ(n²) brute force).

The extra work per merge is one addition per output element, so the recurrence is merge sort's, $T(n) = 2T(n/2) + \Theta(n)$, which is $\Theta(n \lg n)$ by case 2 of the [master theorem](#/master_theorem). Space: $\Theta(n)$ for the temporary halves plus $\Theta(\lg n)$ recursion stack. The count can reach $\binom{n}{2}$, so it needs a $2\lg n$-bit counter (fine in a word for any realistic $n$).

A companion alternative: process elements left to right and ask a Fenwick tree (binary indexed tree) "how many seen values exceed this one"; also $\Theta(n \lg n)$ after compressing values to ranks.

## When to use it
Measuring rank correlation (Kendall's τ distance), comparing two rankings (collaborative filtering), and analysing sorting algorithms.

**Kendall tau distance.** For two rankings of the same items, write the second ranking as positions in the first and count inversions. Rankings `A B C D E` and `C A E B D` give the sequence of first-ranking positions $[2, 0, 4, 1, 3]$, which has 4 inversions — 4 pairs of items are ordered differently.

## Exam traps
* Count split inversions when an element of the **right** half is output (add the number of remaining left elements) — or, equivalently, when a left element is output add the number of right elements already output. Doing both double-counts.
* Use `<=` on ties; `<` counts equal pairs as inversions.
* An adjacent swap changes $I$ by exactly one; a non-adjacent swap of $A[p]$ and $A[q]$ changes it by an **odd** number (useful for permutation parity), not necessarily by one.
* "Maximum $\binom{n}{2}$" holds for distinct keys; it is attained only by the strictly decreasing order.

## Practice problems
1. Count the inversions of $[5, 2, 4, 1, 3]$.
   **Solution.** 5 precedes 2, 4, 1, 3 (4); 2 precedes 1 (1); 4 precedes 1, 3 (2); 1 precedes nothing smaller; total $4 + 1 + 2 = 7$.
2. How many permutations of $\{1, \dots, n\}$ have exactly one inversion? Exactly two?
   **Solution.** One inversion: exactly one adjacent pair of the sorted order is exchanged, so $n - 1$ permutations. Two inversions: either two exchanges of *non-overlapping* adjacent pairs — $\binom{n-1}{2} - (n-2)$ ways, since $n-2$ of the $\binom{n-1}{2}$ pairs of adjacent positions overlap — or three consecutive values rotated as $\ldots 2\,3\,1 \ldots$ or $\ldots 3\,1\,2 \ldots$ (relative order), $2(n-2)$ ways. Total $\binom{n-1}{2} + n - 2 = (n^2 - n - 2)/2$; for $n = 4$ that is 5, matching a brute-force count.
3. Prove that any sorting algorithm that only exchanges adjacent elements makes at least $I(A)$ exchanges on input $A$, and give the expected minimum over random inputs.
   **Solution.** Each adjacent exchange lowers $I$ by at most 1 and the sorted output has $I = 0$, so $\ge I(A)$ exchanges are needed. On a random permutation this is $n(n-1)/4$ in expectation — so such algorithms (insertion, bubble) are $\Omega(n^2)$ on average.
4. Run the merge step on halves `L = [2, 2]`, `R = [2]` with the tie rule `L[i] < R[j]` instead of `<=`. What is counted, and what should be?
   **Solution.** With `<`, the test $2 < 2$ fails, so $R[0]$ is output first and $|L| - 0 = 2$ is added. There are no inversions among equal keys, so the correct count is 0. With `<=` both left 2s go first and nothing is added.
5. A *significant inversion* is a pair $i < j$ with $A[i] > 2A[j]$. Adapt the algorithm to count them in $O(n \lg n)$, and check it on $[6, 1, 5, 2]$.
   **Solution.** After the recursive calls (both halves sorted), count split pairs **before** merging with a separate two-pointer pass: for each $R[j]$ in increasing order, advance a pointer $i$ over $L$ while $L[i] \le 2R[j]$; then $|L| - i$ left elements exceed $2R[j]$. The pointer only moves forward, so the pass is $\Theta(n)$ and the recurrence is unchanged. Then merge normally. Example: halves `[6, 1]` → pair (6, 1) counts (6 > 2); `[5, 2]` → 5 > 4 counts; split pass with $L = [1, 6]$, $R = [2, 5]$: for 2, skip 1 (≤ 4), 6 > 4 so +1; for 5, threshold 10, $i$ advances past 6, +0. Total $1 + 1 + 1 = 3$; brute force: (6,1), (6,2), (5,2). ✓

## In this implementation
`count_inversions` (merge-sort based) is verified against `count_inversions_naive` on random inputs.
