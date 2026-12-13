# Monge Arrays

## What it is
An `m × n` array `A` is **Monge** if for all `i < k` and `j < l`: `A[i,j] + A[k,l] ≤ A[i,l] + A[k,j]`. Equivalently every adjacent 2×2 block satisfies the inequality. Monge arrays arise in geometry and dynamic programming (distance arrays, optimal-transport costs). Problem 4-6 develops an algorithm for their row minima as a divide-and-conquer exercise.

**Reading the inequality.** Pick two rows $i < k$ and two columns $j < l$. The "parallel" pairing (top-left with bottom-right) never costs more than the "crossing" pairing (top-right with bottom-left). The adjacent form is
$$A[i,j] + A[i+1,j+1] \le A[i,j+1] + A[i+1,j] \quad \text{for all } i < m,\ j < n,$$
a discrete version of "the mixed second difference is $\le 0$". Checking it costs $(m-1)(n-1)$ tests instead of $\binom{m}{2}\binom{n}{2}$.

**Typical Monge arrays** (each follows directly from the definition):
- $A[i,j] = a_i + b_j$ (equality holds everywhere); adding such an array to a Monge array keeps it Monge, and so does adding two Monge arrays.
- $A[i,j] = (x_i - y_j)^2$ with $x_1 \le \dots \le x_m$ and $y_1 \le \dots \le y_n$ sorted: the only term that does not cancel is $-2x_i y_j$.
- $A[i,j] = f(j - i)$ for a convex function $f$, e.g. $|j - i|$.

**Row-minimum problem.** For each row $i$, find $f(i)$, the column of the **leftmost** minimum of row $i$. Brute force reads all $mn$ entries.

## How it works
**Key lemma:** let `f(i)` be the column of the leftmost minimum in row `i`. Then `f(1) ≤ f(2) ≤ … ≤ f(m)` — the minima move monotonically rightwards.

1. Solve the **middle row** `m/2` by scanning its allowed column range (`O(n)`).
2. Recurse on the rows above, restricted to columns `≤ f(mid)`, and on the rows below, restricted to columns `≥ f(mid)`.

Each level of recursion scans in total `O(n + m)` entries (ranges overlap only at the split columns), and there are `lg m` levels: `T(m, n) = O(m + n lg m)`. (The SMAWK algorithm refines this to `O(m + n)`.)

```mermaid
flowchart TB
  M["rows 0..m, columns 0..n"] --> Mid["scan middle row → minimum at column c"]
  Mid --> Up["rows above: columns 0..c"]
  Mid --> Down["rows below: columns c..n"]
```

Proving the adjacent-block equivalence and the key lemma is the subject of the book's end-of-chapter problem, so this page states both and checks them on examples rather than writing out the proofs. Intuition for the lemma: if a lower row preferred a column strictly left of an upper row's choice, the Monge inequality on those two rows and two columns would make the lower row's choice at least as good for the upper row, contradicting "leftmost".

### Pseudocode (the divide-and-conquer used here)
```text
ROW-MINIMA(rows lo..hi-1, columns cl..ch)      // f(r) known to lie in [cl, ch] for these rows
  if lo ≥ hi: return
  mid = ⌊(lo + hi) / 2⌋
  best = cl
  for j = cl+1 to ch
      if A[mid, j] < A[mid, best]: best = j    // strict "<" keeps the leftmost minimum
  f(mid) = best
  ROW-MINIMA(rows lo..mid-1,  columns cl..best)
  ROW-MINIMA(rows mid+1..hi-1, columns best..ch)
```
Called as `ROW-MINIMA(rows 0..m-1, columns 0..n-1)`. Correctness follows from the lemma: every row above `mid` has its leftmost minimum at a column $\le f(mid)$, every row below at a column $\ge f(mid)$, so no candidate is ever discarded.

## Worked example
$A[i,j] = (3j - 2i)^2 + j$ for $0 \le i \le 6$, $0 \le j \le 5$ (Monge: the cross term is $-12ij$, and $+j$ is a column term).
```text
        j=0   1    2    3    4    5
i=0  [   0,  10,  38,  84, 148, 230]
i=1  [   4,   2,  18,  52, 104, 174]
i=2  [  16,   2,   6,  28,  68, 126]
i=3  [  36,  10,   2,  12,  40,  86]
i=4  [  64,  26,   6,   4,  20,  54]
i=5  [ 100,  50,  18,   4,   8,  30]
i=6  [ 144,  82,  38,  12,   4,  14]
```
Trace (rows, column range scanned → leftmost minimum):
```text
rows 0..6, mid 3, columns 0..5 → f(3) = 2     (6 reads)
  rows 0..2, mid 1, columns 0..2 → f(1) = 1   (3 reads)
    row 0, columns 0..1 → f(0) = 0            (2 reads)
    row 2, columns 1..2 → f(2) = 1            (2 reads)
  rows 4..6, mid 5, columns 2..5 → f(5) = 3   (4 reads)
    row 4, columns 2..3 → f(4) = 3            (2 reads)
    row 6, columns 3..5 → f(6) = 4            (3 reads)
```
Result $f = (0, 1, 1, 2, 3, 3, 4)$, non-decreasing as the lemma promises, using 22 reads instead of 42; brute force agrees. This array has no ties; when a row has several minima, the strict `<` keeps the leftmost one, which is the one the lemma speaks about.

## Complexity
`O(m + n lg m)` array accesses versus `Θ(mn)` brute force.

**Derivation for this version.** Look at all calls at recursion depth $d$. There are at most $2^d$ of them, and their column ranges are consecutive intervals that share only endpoints (a split column $f(mid)$ is passed to both children). So the ranges at depth $d$ cover at most $n + 2^d - 1$ columns, and each call reads one row of its range. Rows are halved at each depth, so there are about $\lg m + 1$ depths, and $\sum_d 2^d = O(m)$. Total reads:
$$\sum_{d=0}^{\lfloor \lg m \rfloor} (n + 2^d) = O(n \lg m + m).$$
Space: $O(\lg m)$ recursion plus the output. The book's own algorithm (recursing on half of the rows and filling in the others with a linear sweep) reaches the same bound; SMAWK gets $O(m + n)$ by also discarding columns.

## When to use it
Speeding up dynamic programs with the Monge/quadrangle-inequality property (the optimisation of [optimal BST](#/optimal_bst) by Knuth is of this kind), nearest-neighbour searches in sorted point sets, and line-breaking problems like [printing neatly](#/printing_neatly).

The general pattern: a DP of the form $D[i] = \min_j (\ldots)$ whose cost array is Monge has monotone optimal choices, so the "argmin pointer" only moves one way. That turns $\Theta(n^2)$ scans into $O(n \lg n)$ or $O(n)$. The recursion itself is the same "solve the middle, split the rest" pattern as [binary search](#/binary_search), applied to a whole family of rows.

## In this implementation
The array is accessed through an oracle `f(i, j)` so evaluation counts can be measured (the demo shows ≈ 11 000 evaluations for 10⁶ entries). Tests use random Monge arrays built from non-negative second differences.

In `python/algorithms/foundations/monge_arrays.py`: `row_minima(m, n, f)` is exactly the pseudocode above with 0-based half-open row ranges; `is_monge` checks only the adjacent 2×2 condition; `row_minima_brute` is the $\Theta(mn)$ oracle. The demo's $1000 \times 1000$ run makes 10 969 evaluations, matching $m + n \lg m \approx 11\,000$.

## Exam traps
- The inequality direction matters. For row **minima** you need $A[i,j] + A[k,l] \le A[i,l] + A[k,j]$; the reversed ("inverse Monge") arrays have monotone row maxima instead.
- The lemma is about the **leftmost** minimum. With ties, a different tie-breaking rule can make the positions non-monotone.
- Monotone minima do **not** imply Monge (see problem 4). The algorithm needs only monotonicity, a weaker property sometimes called *monotone* (or, if it holds for every submatrix, *totally monotone*).
- When recursing, the split column belongs to **both** halves. Excluding it can drop the true minimum of a neighbouring row.
- The bound is $O(m + n \lg m)$, not $O(n + m \lg n)$: the recursion halves the rows.

## Practice problems
**1.** Is $A = \begin{pmatrix} 3 & 5 & 9 \\ 4 & 4 & 7 \\ 8 & 6 & 6 \end{pmatrix}$ Monge? Find its leftmost row minima.

**Solution.** Adjacent blocks: $3 + 4 \le 5 + 4$ ($7 \le 9$); $5 + 7 \le 9 + 4$ ($12 \le 13$); $4 + 6 \le 4 + 8$ ($10 \le 12$); $4 + 6 \le 7 + 6$ ($10 \le 13$). All hold, so yes. Minima: row 0 at column 0; row 1 has $4, 4$, leftmost is column 0; row 2 at column 1. $f = (0, 0, 1)$, monotone.

**2.** Prove from the definition that if $A$ and $B$ are Monge then $A + B$ is Monge, and that $C[i,j] = a_i + b_j$ is Monge.

**Solution.** For $i < k$, $j < l$, add the two inequalities $A[i,j] + A[k,l] \le A[i,l] + A[k,j]$ and the same for $B$; the result is the inequality for $A + B$. For $C$: $C[i,j] + C[k,l] = a_i + b_j + a_k + b_l = C[i,l] + C[k,j]$, so it holds with equality.

**3.** Show that $A[i,j] = (x_i - y_j)^2$ is Monge when both sequences are sorted increasingly, and compute its row minima for $x = (0, 1, 3, 4)$, $y = (0, 2, 3, 5)$.

**Solution.** Expand: $x_i^2 + y_j^2 - 2x_i y_j$. The first two terms form a row-plus-column array (equality), so only $-2x_i y_j$ matters: $-2(x_i y_j + x_k y_l - x_i y_l - x_k y_j) = -2(x_k - x_i)(y_l - y_j) \le 0$ since both factors are $\ge 0$. Rows: $(0,4,9,25)$, $(1,1,4,16)$, $(9,1,0,4)$, $(16,4,1,1)$; leftmost minima $f = (0, 0, 2, 2)$: each $x$ is matched to its nearest $y$, and the matches never cross.

**4.** Change one entry of the array in problem 1 so that it is no longer Monge but its leftmost row minima are still $(0, 0, 1)$.

**Solution.** Set $A[0,2] = 5$. The block on rows 0–1, columns 1–2 now gives $5 + 7 = 12 > 5 + 4 = 9$, so the array is not Monge. Row minima are unchanged: row 0 is $(3, 5, 5)$ with minimum at column 0. So monotone minima do not certify the Monge property.

**5.** Give an array whose leftmost row minima move left, and check that it violates the Monge condition.

**Solution.** $\begin{pmatrix} 1 & 0 \\ 0 & 1 \end{pmatrix}$ has $f = (1, 0)$. The only block gives $1 + 1 = 2 > 0 + 0 = 0$: not Monge, consistent with the lemma.
