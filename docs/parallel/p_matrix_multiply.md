# Parallel Matrix Multiplication

## What it is
Section 27.2 (26.2 in the 4th edition) applies the work/span model to matrix algorithms, using the keyword **`parallel for`** (loop iterations may run concurrently) in addition to `spawn` and `sync`.

**Problem.** Given $n \times n$ matrices $A$ and $B$, compute $C = AB$, where $c_{ij} = \sum_{k=1}^{n} a_{ik} b_{kj}$. The serial algorithms are the triple loop and the divide-and-conquer method of [matrix multiplication](#/matrix_multiply), both $\Theta(n^3)$, and [Strassen](#/strassen), $\Theta(n^{\lg 7})$. The goal is to keep that work and make the span small.

## How it works
* **P-MAT-VEC** — compute `y = Ax`; the iterations of the outer loop are independent, so they run as a `parallel for`. Work `Θ(n²)`, span `Θ(lg n)` for the loop control plus `Θ(n)` for each serial inner loop ⇒ `Θ(n)` unless the inner summation is also parallelised.
* **P-SQUARE-MATRIX-MULTIPLY** — parallelise the two outer loops over `i` and `j`; keeping the innermost `k` loop serial avoids a *determinacy race* on `c[i][j]`. Work `Θ(n³)`, span `Θ(n)`, parallelism `Θ(n²)`.
* **P-MATRIX-MULTIPLY-RECURSIVE** — the divide-and-conquer algorithm of [Chapter 4](#/matrix_multiply) with `spawn`ed half-size products. Two ways to avoid two strands updating the same quadrant of `C` at once:
  * *with a temporary matrix* (the 3rd edition's formulation): spawn all eight products at once, four writing into `C` and four into a fresh matrix `T`, `sync`, then add `T` into `C` with a doubly nested `parallel for`. Work `Θ(n³)`, span `Θ(lg² n)`, parallelism `Θ(n³/lg² n)` — more than the loop version.
  * *in place, in two waves*: first four products, `sync`, then the other four, each accumulating into its quadrant of `C`. No temporary storage, but span `Θ(n)` and parallelism `Θ(n²)`, no better than the loop version.

```mermaid
flowchart TB
  M["C = A·B"] --> P1["spawn A11·B11"] & P2["spawn A11·B12"] & P3["spawn A21·B11"] & P4["spawn A21·B12"]
  P1 & P2 & P3 & P4 --> S1["sync"]
  S1 --> Q1["spawn A12·B21"] & Q2["spawn A12·B22"] & Q3["spawn A22·B21"] & Q4["spawn A22·B22"]
  Q1 & Q2 & Q3 & Q4 --> S2["sync"]
```
*The diagram shows the in-place two-wave schedule: each wave writes four different quadrants of `C`.*

**Pseudocode** (own formulation; $n$ a power of 2):

```text
P-SQUARE-MATRIX-MULTIPLY(A, B, n)
  let C be a new n x n matrix
  parallel for i = 1 to n
      parallel for j = 1 to n
          c[i][j] = 0
          for k = 1 to n                     // serial: only strand (i,j) writes c[i][j]
              c[i][j] = c[i][j] + a[i][k] * b[k][j]
  return C

P-MM-REC(C, A, B, n)                         // C = C + A*B   (temporary-matrix version)
  if n == 1: c11 = c11 + a11 * b11; return
  let T be a new n x n zero matrix
  partition A, B, C, T into n/2 x n/2 quadrants
  spawn P-MM-REC(C11, A11, B11, n/2);  spawn P-MM-REC(C12, A11, B12, n/2)
  spawn P-MM-REC(C21, A21, B11, n/2);  spawn P-MM-REC(C22, A21, B12, n/2)
  spawn P-MM-REC(T11, A12, B21, n/2);  spawn P-MM-REC(T12, A12, B22, n/2)
  spawn P-MM-REC(T21, A22, B21, n/2);        P-MM-REC(T22, A22, B22, n/2)
  sync
  parallel for i = 1 to n
      parallel for j = 1 to n
          c[i][j] = c[i][j] + t[i][j]
```

## Analysis
**Loop version.** Work: $n^2$ iterations of a $\Theta(n)$ serial loop, $\Theta(n^3)$. Span: $\Theta(\lg n)$ (outer loop control) $+\ \Theta(\lg n)$ (inner loop control) $+\ \Theta(n)$ (serial $k$ loop) $= \Theta(n)$. Parallelism $\Theta(n^3)/\Theta(n) = \Theta(n^2)$.

**Recursive, temporary matrix.** The eight calls run in parallel and the final addition is a doubly nested parallel loop with $\Theta(n^2)$ work and $\Theta(\lg n)$ span:
$$M_1(n) = 8M_1(n/2) + \Theta(n^2) = \Theta(n^3) \quad(\text{master theorem case 1: } n^{\log_2 8} = n^3),$$
$$M_\infty(n) = M_\infty(n/2) + \Theta(\lg n).$$
Unrolling the span: $\sum_{k=0}^{\lg n} \Theta(\lg(n/2^k)) = \Theta\big(\sum_{m=1}^{\lg n} m\big) = \Theta(\lg^2 n)$. Parallelism $\Theta(n^3/\lg^2 n)$.

**Recursive, two waves in place.** Each wave's four calls run in parallel, waves in series, no addition step:
$$M_\infty(n) = 2M_\infty(n/2) + \Theta(1) = \Theta(n) \quad(\text{case 1: } n^{\log_2 2} = n).$$

**Space.** The temporary-matrix version allocates $T$ at every level. In a serial execution only one root-to-leaf path is live: $n^2 + (n/2)^2 + \dots = \Theta(n^2)$. With all branches active at once the temporaries total $\sum_k 8^k (n/2^k)^2 = n^2 \sum_k 2^k = \Theta(n^3)$. This space-for-span trade is the real difference between the two recursive versions.

**Strassen in parallel.** Spawn the seven half-size products together and do the $\Theta(n^2)$ matrix additions and subtractions with parallel loops: work $\Theta(n^{\lg 7})$, span $S(n) = S(n/2) + \Theta(\lg n) = \Theta(\lg^2 n)$, parallelism $\Theta(n^{\lg 7}/\lg^2 n) \approx \Theta(n^{2.81}/\lg^2 n)$.

## Worked example
$A = \begin{pmatrix}1&2\\3&4\end{pmatrix}$, $B = \begin{pmatrix}5&6\\7&8\end{pmatrix}$, quadrants are scalars.

| product | value | written to (temporary version) | wave (in-place version) |
|---|---|---|---|
| $A_{11}B_{11}$ | 5 | $C_{11}$ | 1 |
| $A_{11}B_{12}$ | 6 | $C_{12}$ | 1 |
| $A_{21}B_{11}$ | 15 | $C_{21}$ | 1 |
| $A_{21}B_{12}$ | 18 | $C_{22}$ | 1 |
| $A_{12}B_{21}$ | 14 | $T_{11}$ | 2 |
| $A_{12}B_{22}$ | 16 | $T_{12}$ | 2 |
| $A_{22}B_{21}$ | 28 | $T_{21}$ | 2 |
| $A_{22}B_{22}$ | 32 | $T_{22}$ | 2 |

After the addition (or the second wave): $C = \begin{pmatrix}5+14 & 6+16\\ 15+28 & 18+32\end{pmatrix} = \begin{pmatrix}19&22\\43&50\end{pmatrix}$. Check: row 1 times column 1 is $1\cdot5 + 2\cdot7 = 19$; row 2 times column 2 is $3\cdot6 + 4\cdot8 = 50$. Note $A_{11}B_{11}$ and $A_{12}B_{21}$ both contribute to $c_{11}$: running them at the same time *into the same cell* would be a race; that is exactly why one goes to $T$ or into the second wave.

**Size of the numbers for $n = 1024$** ($\lg n = 10$): work $n^3 = 1\,073\,741\,824$. Loop version span $\approx n = 1024$, parallelism $\approx n^2 \approx 10^6$. Temporary-matrix recursion span $\approx \lg^2 n = 100$, parallelism $\approx 2^{30}/100 \approx 1.07 \times 10^7$.

## Complexity
Work Θ(n³) for all versions (Strassen's variant has work `Θ(n^lg 7)` and span `Θ(lg² n)`); the span differs as stated.

| version | work | span | parallelism | extra space |
|---|---|---|---|---|
| parallel loops, serial $k$ | $\Theta(n^3)$ | $\Theta(n)$ | $\Theta(n^2)$ | none |
| recursive, temporary $T$ | $\Theta(n^3)$ | $\Theta(\lg^2 n)$ | $\Theta(n^3/\lg^2 n)$ | up to $\Theta(n^3)$ |
| recursive, two waves | $\Theta(n^3)$ | $\Theta(n)$ | $\Theta(n^2)$ | none |
| parallel Strassen | $\Theta(n^{\lg 7})$ | $\Theta(\lg^2 n)$ | $\Theta(n^{\lg 7}/\lg^2 n)$ | $\Theta(n^2)$ serially |

## When to use it
Dense linear algebra on multicore CPUs; the same decomposition drives cache-oblivious and GPU tiled kernels. Avoid *determinacy races* — two logically parallel strands accessing the same location with at least one write.

For realistic $n$ every version has parallelism far beyond the core count, so practical choices are driven by memory: the loop and two-wave versions need no temporaries, and the recursive layout is cache-friendly. Coarsen the recursion to a serial kernel at a block size of tens of elements.

## In this implementation
Row blocks go to `std::thread::scope` workers (disjoint `chunks_mut` ⇒ safe Rust prevents races by construction); the recursive version spawns eight tasks and combines. All variants equal the serial product.

Details checked in the code: the loop version splits rows among at most 8 workers and uses the cache-friendly $i$-$k$-$j$ loop order inside a row; the recursive version (for $n$ a power of 2) runs all eight half-size products as parallel tasks returning fresh matrices, then adds them into $C$ serially, and switches to the serial algorithm for $n \le 32$. Tests compare every version with the serial product for $n \in \{1, 3, 8, 33, 64\}$ (recursive version on the powers of 2).

## Exam traps
* Making the $k$ loop a `parallel for` that updates `c[i][j]` directly is a race; it needs a reduction (then span $\Theta(\lg n)$, parallelism $\Theta(n^3/\lg n)$).
* $M_\infty(n) = M_\infty(n/2) + \Theta(\lg n)$ solves to $\Theta(\lg^2 n)$, **not** $\Theta(\lg n)$.
* The two-wave version's span recurrence has a factor **2**: waves are in series.
* Higher parallelism bought with $\Theta(n^3)$ temporary space is rarely a good deal in practice.

## Practice problems
1. Solve $M_\infty(n) = M_\infty(n/2) + c\lg n$, $M_\infty(1) = c$, exactly for $n = 2^m$.
   **Solution.** $M_\infty(2^m) = c + c\sum_{k=1}^{m} k = c\,(1 + m(m+1)/2) = \Theta(\lg^2 n)$.

2. Why can't the temporary-matrix version simply spawn all eight products straight into $C$?
   **Solution.** $C_{11} \mathrel{+}= A_{11}B_{11}$ and $C_{11} \mathrel{+}= A_{12}B_{21}$ would read and write the same cells logically in parallel, a determinacy race that can lose updates.

3. Give work, span and parallelism if the $k$ loop of P-SQUARE-MATRIX-MULTIPLY is replaced by a reduction tree.
   **Solution.** Work stays $\Theta(n^3)$ (reduction trees are linear-work). Span $\Theta(\lg n) + \Theta(\lg n) + \Theta(\lg n) = \Theta(\lg n)$. Parallelism $\Theta(n^3/\lg n)$.

4. A parallel Strassen coarsened at size 64 is used for $n = 4096$. How many levels of recursion are there, and how many base-case multiplications?
   **Solution.** $4096/64 = 64 = 2^6$, so 6 levels and $7^6 = 117\,649$ base multiplications of $64 \times 64$ matrices (versus $8^6 = 262\,144$ for the standard recursion).

5. On $P = 16$ processors with $n = 1024$, estimate $T_P$ for the loop version, counting one multiply-add as a unit.
   **Solution.** $T_1 \approx 2^{30}$, $T_\infty \approx 1024 + 2\cdot 10 = 1044$. Greedy bound: $2^{30}/16 + 1044 \approx 67\,108\,864 + 1044$; the span term is negligible, so speedup $\approx 16$.
