# Parallel Scan, 2D Stencil & Parallel LU

## What it is
Three canonical divide-and-conquer parallel algorithms from the multithreaded algorithms chapter (extending [parallel matrix multiplication](#/p_matrix_multiply)):
1. **`P-SCAN` (`p_scan`)**: Work-efficient two-pass parallel prefix sum in $\Theta(n)$ work and $\Theta(\lg n)$ span.
2. **2D Stencil Wavefront (`p_stencil_lcs`)**: Quadrant-recursive dynamic programming for grid dependencies like [longest common subsequence](#/lcs) in $\Theta(n^2)$ work and $\Theta(n^{\lg 3})$ span.
3. **Parallel Block LU (`p_block_lu`)**: Recursive Schur-complement block factoring of [LU decomposition](#/lup_decomposition) in $\Theta(n^3)$ work and $\Theta(n \lg n)$ (or $\Theta(n \lg^2 n)$) span.

**Definitions.** For an associative operator $\otimes$ and input $x_1, \dots, x_n$, the *inclusive scan* is $y_k = x_1 \otimes \dots \otimes x_k$; the *exclusive scan* is $y_k = x_1 \otimes \dots \otimes x_{k-1}$ (identity for $k = 1$). A *stencil* computation fills a grid where each cell depends on fixed neighbours; LCS-style DP needs the cells above, to the left and diagonally above-left.

## How it works
* **`p_scan`**: Builds a balanced binary reduction tree (`up`) computing subtree totals in parallel, then propagates left-sibling prefix offsets downward (`down`) in parallel to write every inclusive prefix in $2 \lg n$ span.
* **`p_stencil_lcs`**: Splits an $m \times n$ DP rectangle into quadrants `(NW, NE, SW, SE)`. First computes `NW`, then launches **`NE` and `SW` in parallel** (neither reads the other's outputs), and finally computes `SE`.
* **`p_block_lu`**: Factors $A_{11} = L_{11} U_{11}$, solves $L_{11} U_{12} = A_{12}$ and $L_{21} U_{11} = A_{21}$ concurrently, updates Schur complement $S = A_{22} - L_{21} U_{12}$, and recurses on $S$.

```mermaid
flowchart LR
  NW["Quadrant NW"] --> Par["Parallel: NE || SW"]
  Par --> SE["Quadrant SE"]
```

## P-SCAN in detail
```text
UP(x, lo, hi)                      // builds a tree node for x[lo..hi-1]
  if hi - lo == 1: return leaf(sum = x[lo])
  mid = floor((lo + hi) / 2)
  L = spawn UP(x, lo, mid);  R = UP(x, mid, hi);  sync
  return node(sum = L.sum ⊗ R.sum, left = L, right = R)

DOWN(node, before, y, lo, hi)      // before = x[0] ⊗ ... ⊗ x[lo-1]
  if node is a leaf: y[lo] = before ⊗ node.sum; return
  mid = floor((lo + hi) / 2)
  spawn DOWN(node.left,  before,                  y, lo,  mid)
        DOWN(node.right, before ⊗ node.left.sum,  y, mid, hi)
  sync
```
**Correctness.** Invariant: when `DOWN` reaches a node covering $x[lo..hi-1]$, `before` is the combination of everything to its left. It holds at the root (empty prefix). If it holds at a node, the left child has the same left boundary, so the same `before`; the right child's left part is "everything left of the node" followed by the left child's range, i.e. `before ⊗ left.sum`. At a leaf, `before ⊗ x[lo]` is the inclusive prefix. The order `before ⊗ ...` matters for non-commutative operators.
**Cost.** The tree has $n$ leaves and $n-1$ internal nodes, so each pass does $\Theta(n)$ work; each pass has depth $\lceil \lg n \rceil$, so the span is $\Theta(\lg n)$. Compare doubling scans with $\Theta(n\lg n)$ work in [parallel prefix](#/parallel_prefix).

**Trace** on $x = [3,1,4,1,5,9,2,6]$:

```text
UP:   leaves 3 1 4 1 5 9 2 6 ; pairs 4 5 14 8 ; quads 9 22 ; root 31
DOWN: root before 0 ; quads get 0 and 0+9 = 9 ; pairs get 0, 0+4 = 4, 9, 9+14 = 23
      leaves: 0+3, 3+1, 4+4, 8+1, 9+5, 14+9, 23+2, 25+6
y = [3, 4, 8, 9, 14, 23, 25, 31]
```

## 2D stencil (LCS) in detail
Cell $(i,j)$ depends only on $(i-1,j)$, $(i,j-1)$, $(i-1,j-1)$. Split the table into quadrants. NE needs cells to its left (in NW) and above (already computed); SW needs cells above (in NW) and to its left; SE needs NE, SW and NW. NE and SW never read each other, so after NW they run in parallel, and SE runs last.
For an $n \times n$ table:
$$W(n) = 4W(n/2) + \Theta(1) = \Theta(n^2), \qquad S(n) = 3S(n/2) + \Theta(1) = \Theta(n^{\lg 3}) \approx \Theta(n^{1.585}),$$
because three of the four quadrant computations lie on every path (NW, then NE or SW, then SE). Parallelism $\Theta(n^{2-\lg 3}) \approx \Theta(n^{0.415})$. A simple alternative (companion material) is the **anti-diagonal wavefront**: all cells with the same $i + j$ are independent, so process the $2n-1$ anti-diagonals in order, each as a `parallel for`: work $\Theta(n^2)$, span $\Theta(n\lg n)$, better than $n^{1.585}$. For $n = 1024$: $n^{\lg 3} = 3^{10} = 59\,049$ versus about $2047 \cdot 10$.
**Example.** LCS of `GATTACA` and `TACGTA` has length 4 (for instance `TACA`); the quadrant recursion computes exactly the serial table.

## Block LU in detail
Write $A = LU$ in $2 \times 2$ block form ($L$ unit lower triangular, $U$ upper triangular):
$$\begin{pmatrix}A_{11}&A_{12}\\A_{21}&A_{22}\end{pmatrix} = \begin{pmatrix}L_{11}&0\\L_{21}&L_{22}\end{pmatrix}\begin{pmatrix}U_{11}&U_{12}\\0&U_{22}\end{pmatrix} \Rightarrow \begin{cases}A_{11} = L_{11}U_{11}\\ A_{12} = L_{11}U_{12}\\ A_{21} = L_{21}U_{11}\\ A_{22} = L_{21}U_{12} + L_{22}U_{22}\end{cases}$$

```text
P-BLOCK-LU(A, n)                         // no pivoting: requires nonzero pivots
  if n is small: serial LU; return
  (L11, U11) = P-BLOCK-LU(A11, n/2)
  spawn U12 = TRIANGULAR-SOLVE(L11, A12)   // L11 * U12 = A12
        L21 = TRIANGULAR-SOLVE-RIGHT(U11, A21)  // L21 * U11 = A21
  sync
  S = A22 - L21 * U12                    // parallel matrix multiply (Schur complement)
  (L22, U22) = P-BLOCK-LU(S, n/2)
```
Work: $LU_1(n) = 2LU_1(n/2) + \Theta(n^3) = \Theta(n^3)$. Span: the two recursive factorizations are in series, so $LU_\infty(n) = 2LU_\infty(n/2) + T^{\text{solve}}_\infty(n/2) + M_\infty(n/2)$. With recursive triangular solves of span $\Theta(n)$ this is $\Theta(n\lg n)$; with row-by-row substitution whose inner sums are reduction trees ($\Theta(n\lg n)$ per solve) it is $\Theta(n\lg^2 n)$.

**Example.** $A = \begin{pmatrix}2&1&0&1\\4&3&1&2\\2&4&5&2\\0&1&5&5\end{pmatrix}$, $2\times2$ blocks.

* $A_{11} = \begin{pmatrix}2&1\\4&3\end{pmatrix} = \begin{pmatrix}1&0\\2&1\end{pmatrix}\begin{pmatrix}2&1\\0&1\end{pmatrix}$.
* $U_{12} = L_{11}^{-1}A_{12}$: rows $[0,1]$ and $[1,2] - 2[0,1] = [1,0]$.
* $L_{21} = A_{21}U_{11}^{-1}$: row $[2,4] \to [2/2,\ 4-1] = [1,3]$; row $[0,1] \to [0,1]$.
* $S = \begin{pmatrix}5&2\\5&5\end{pmatrix} - \begin{pmatrix}1&3\\0&1\end{pmatrix}\begin{pmatrix}0&1\\1&0\end{pmatrix} = \begin{pmatrix}2&1\\4&5\end{pmatrix} = \begin{pmatrix}1&0\\2&1\end{pmatrix}\begin{pmatrix}2&1\\0&3\end{pmatrix}.$
* So $L$ has rows $[1,0,0,0],[2,1,0,0],[1,3,1,0],[0,1,2,1]$ and $U$ rows $[2,1,0,1],[0,1,1,0],[0,0,2,1],[0,0,0,3]$; multiplying back gives $A$ (checked with `p_block_lu` and by direct multiplication).

## Complexity
| Algorithm | Work $T_1$ | Span $T_\infty$ |
|---|---|---|
| `p_scan` | $\Theta(n)$ | $\Theta(\lg n)$ |
| `p_stencil_lcs` | $\Theta(mn)$ | $\Theta(n^{\lg 3})$ |
| `p_block_lu` | $\Theta(n^3)$ | $O(n \lg n)$–$O(n \lg^2 n)$ |

(For the stencil, the span bound is for an $n \times n$ table.) Space: $\Theta(n)$ for the scan tree, $\Theta(mn)$ for the DP table, $\Theta(n^2)$ for LU.

## When to use it
Whenever multithreaded shared-memory runtimes need prefix reductions without quadratic span, parallel DP tables, or dense factorizations decomposed into independent block matrix operations.

Scans drive the parallel partition of [parallel quicksort](#/p_quicksort), stream compaction and radix sort. The stencil pattern covers [edit distance](#/edit_distance) and other grid DPs. Block LU is the structure of high-performance dense solvers (with pivoting added in practice).

## In this implementation
`p_scan`, `p_stencil_lcs`, and `p_block_lu` record explicit deterministic `WorkSpan` metrics alongside scoped threads and verify bit-exact agreement with sequential prefix sums, LCS DP, and `lu_decomposition`.

Details checked in the Python mirror: the scan spawns threads only for ranges of at least 64 elements and counts one unit per tree node, so $n = 8$ reports work 30 and span 8; the stencil switches to a serial loop when a block has at most 8 rows or columns; block LU uses no pivoting, returns `None` on a near-zero pivot, and solves for $U_{12}$ on a second thread while computing $L_{21}$.

## Exam traps
* The stencil's span is $n^{\lg 3}$, not $n\lg n$ or $n$: count how many quadrants lie on a path (3), and the recurrence is $3S(n/2)$.
* In block LU the two half-size factorizations are **in series** ($2LU_\infty(n/2)$); only the two triangular solves run in parallel.
* Block LU without pivoting fails when a leading block is singular, even if $A$ is not.
* A scan's down-sweep must combine `before ⊗ left.sum` in that order for non-commutative operators.

## Practice problems
1. Run P-SCAN on $[2,7,1,8,2,8]$ (split at $\lfloor (lo+hi)/2 \rfloor$) and give the output.
   **Solution.** Prefix sums $[2, 9, 10, 18, 20, 28]$. The root splits into $[2,7,1]$ (sum 10) and $[8,2,8]$ (sum 18); the right half receives `before` = 10.

2. Solve $S(n) = 3S(n/2) + 1$ with $S(1) = 1$ for $n = 2^k$.
   **Solution.** $S(2^k) = 3^k + (3^{k-1} + \dots + 1) = 3^k + (3^k - 1)/2 = (3^{k+1} - 1)/2 = \Theta(n^{\lg 3})$.

3. In the stencil recursion, why may NE and SW run in parallel but not NE and SE?
   **Solution.** NE's cells depend on rows above and NW; SW's on columns to the left and NW. Neither reads the other. SE's top row reads NE's bottom row, so SE must wait for NE.

4. Suppose the triangular solves and the Schur product could each be done with span only $\Theta(\lg^2 n)$. Would block LU then have polylogarithmic span?
   **Solution.** No. $LU_\infty(n) = 2LU_\infty(n/2) + \Theta(\lg^2 n) = \Theta(n)$ (master theorem case 1: $n^{\log_2 2} = n$ dominates $\lg^2 n$). The two half-size factorizations are in series, so this recursion alone forces linear span.
