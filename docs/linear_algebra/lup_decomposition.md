# LU and LUP Decomposition

## What it is
Solving a system of linear equations `Ax = b` is one of the most important numerical tasks. Chapter 28 (Chapter 31 in the first edition) presents **LUP decomposition**: factor the matrix as `PA = LU`, where `L` is unit lower-triangular, `U` is upper-triangular and `P` is a permutation matrix. Then the system reduces to two *triangular* solves that cost only `Θ(n²)` each.

**Problem statement.** Input: a nonsingular $n \times n$ real matrix $A$ and a vector $b \in \mathbb{R}^n$. Output: the unique $x$ with $Ax = b$.

**Definitions.**
- $L$ is *unit lower-triangular*: $l_{ij} = 0$ for $j > i$ and $l_{ii} = 1$.
- $U$ is *upper-triangular*: $u_{ij} = 0$ for $i > j$. Its diagonal entries $u_{kk}$ are the **pivots**.
- A *permutation matrix* $P$ has exactly one 1 in each row and each column. It is stored as an array $\pi[0..n-1]$ meaning "row $i$ of $PA$ is row $\pi[i]$ of $A$", so $(Pb)_i = b_{\pi[i]}$. Also $P^{-1} = P^T$.
- **LU decomposition** is the special case $P = I$ (no row exchanges).

## How it works
1. **Gaussian elimination** zeroes the entries below each pivot. The multipliers form `L`; the reduced matrix is `U`. Each step subtracts a multiple of the pivot row — equivalently, forms the **Schur complement** of the remaining submatrix.
2. **Pivoting**: choose the entry of largest absolute value in the column as the pivot and swap rows. This avoids division by zero (plain LU fails for `[[0,1],[1,0]]`) and keeps rounding errors small. The permutation is stored compactly in an array `π`.
3. **LUP-SOLVE**: solve `Ly = Pb` by *forward substitution*, then `Ux = y` by *back substitution*.

```mermaid
flowchart LR
  A["A x = b"] --> P["P A = L U"]
  P --> F["forward-substitute L y = P b"]
  F --> B["back-substitute U x = y"]
  B --> X["x"]
```
The determinant falls out for free: `det A = (−1)^{#swaps} · Π Uᵢᵢ`.

**Why two triangular solves suffice.** $Ax = b \iff PAx = Pb \iff L(Ux) = Pb$. Put $y = Ux$: first solve $Ly = Pb$, then $Ux = y$.

### Pseudocode (0-indexed, in place)
```text
LUP-DECOMPOSITION(A)            // A is overwritten by L (strictly below diagonal) and U
  n = rows(A); π = [0, 1, ..., n-1]
  for k = 0 to n-1
      k' = index i in k..n-1 maximising |A[i][k]|
      if A[k'][k] == 0: error "singular matrix"
      swap π[k], π[k'];  swap rows k and k' of A (whole rows)
      for i = k+1 to n-1
          A[i][k] = A[i][k] / A[k][k]                 // multiplier l_ik
          for j = k+1 to n-1
              A[i][j] = A[i][j] - A[i][k] * A[k][j]   // Schur complement update
  return A, π

LUP-SOLVE(LU, π, b)
  for i = 0 to n-1:      y[i] = b[π[i]] - Σ_{j<i} LU[i][j]·y[j]          // forward
  for i = n-1 downto 0:  x[i] = (y[i] - Σ_{j>i} LU[i][j]·x[j]) / LU[i][i] // backward
  return x
```
Swap the *whole* rows, including the multipliers already stored to their left. That is what keeps the stored $L$ consistent with the final $P$.

## Correctness
**Block view of one elimination step.** Write $A = \begin{pmatrix} a_{11} & w^T \\ v & A' \end{pmatrix}$ with $a_{11} \ne 0$. Then
$$A = \begin{pmatrix} 1 & 0 \\ v/a_{11} & I_{n-1} \end{pmatrix} \begin{pmatrix} a_{11} & w^T \\ 0 & A' - v w^T / a_{11} \end{pmatrix}.$$
The block $S = A' - v w^T/a_{11}$ is the **Schur complement**. To check the identity, multiply out the right-hand side: its lower-right block is $(v/a_{11})w^T + S = A'$. If $S = P'^{-1}L'U'$ recursively, the pieces assemble into $PA = LU$ for $A$.

**Pivoting never gets stuck when $A$ is nonsingular.** Suppose the unprocessed part of column $k$ were all zero at step $k$. Then the first $k+1$ columns of the current matrix would be linearly dependent, so its determinant would be 0. But row swaps and subtracting multiples of rows only change the determinant's sign. Formally, $\det A = \pm\, a_{k'1} \det S$, so a nonsingular $A$ has a nonsingular Schur complement, and induction applies.

**Loop invariant (outer loop).** At the start of iteration $k$:
- the first $k$ rows hold the final rows $0..k-1$ of $U$;
- columns $0..k-1$ below the diagonal hold the multipliers of $L$;
- the lower-right $(n-k)\times(n-k)$ block is the Schur complement still to be factored.

Together these satisfy $P_k A = L_k \cdot (\text{current matrix})$.
- *Initialization*: $k = 0$, nothing processed, $P_0 = I$.
- *Maintenance*: the block identity above performs exactly one step.
- *Termination*: at $k = n$ the block is empty, so $PA = LU$.

**When plain LU exists.** For nonsingular $A$, an LU decomposition with unit $L$ exists, and is unique, iff every leading principal submatrix $A_{1..k,1..k}$ with $k < n$ is nonsingular. The reason is that pivot $u_{kk} = \det A_{1..k}/\det A_{1..k-1}$. Symmetric positive-definite matrices always qualify (see [Cholesky](#/cholesky)).

## Worked example
Solve $Ax = b$ with $A = \begin{pmatrix}1&2&2\\4&4&2\\4&6&4\end{pmatrix}$ and $b = (3, 6, 10)$.

```text
k=0: column 0 = (1, 4, 4); largest |.| = 4, first at row 1 -> swap rows 0,1; π = [1,0,2]
     rows: [4 4 2] [1 2 2] [4 6 4]
     multipliers 1/4 and 1; Schur complement:
       row1: [2 - 4/4, 2 - 2/4] = [1, 3/2]      row2: [6 - 4, 4 - 2] = [2, 2]
k=1: column 1 of the block = (1, 2) -> pivot 2 at row 2 -> swap rows 1,2; π = [1,2,0]
     multiplier 1/2; last entry 3/2 - (1/2)·2 = 1/2
k=2: pivot 1/2
in-place result:  [4    4    2  ]      L = [1   0   0]   U = [4 4  2 ]
                  [1    2    2  ]          [1   1   0]       [0 2  2 ]
                  [1/4  1/2  1/2]          [1/4 1/2 1]       [0 0 1/2]
```
Check: $PA$ has rows $A_1, A_2, A_0 = (4,4,2), (4,6,4), (1,2,2)$, and multiplying $LU$ out gives the same rows.

Forward substitution with $Pb = (b_1, b_2, b_0) = (6, 10, 3)$:
- $y_0 = 6$
- $y_1 = 10 - 1\cdot 6 = 4$
- $y_2 = 3 - \tfrac14\cdot 6 - \tfrac12 \cdot 4 = -\tfrac12$

Back substitution:
- $x_2 = (-\tfrac12)/\tfrac12 = -1$
- $x_1 = (4 - 2\cdot(-1))/2 = 3$
- $x_0 = (6 - 4\cdot 3 - 2\cdot(-1))/4 = -1$

So $x = (-1, 3, -1)$. Check: $-1 + 6 - 2 = 3$, $-4 + 12 - 2 = 6$, $-4 + 18 - 4 = 10$. ✓

Determinant: $\pi = [1,2,0]$ is a 3-cycle, which is 2 transpositions (even). So $\det A = +4 \cdot 2 \cdot \tfrac12 = 4$. Cofactor expansion agrees: $1(16-12) - 2(16-8) + 2(24-16) = 4$.

**Why pivot on the largest entry, not just any nonzero one.** Take $A = \begin{pmatrix}\varepsilon & 1\\ 1 & 1\end{pmatrix}$ with $\varepsilon = 10^{-17}$ and $b = (1, 2)$. The true solution is $x \approx (1, 1)$.
- Without pivoting, the multiplier is $10^{17}$ and $u_{22} = 1 - 10^{17}$ rounds to $-10^{17}$. Double precision then returns $x = (0, 1)$, so $x_0$ is completely wrong.
- With the rows swapped first, the multiplier is $\varepsilon$ and the computed result is $(1, 1)$.

Partial pivoting keeps every multiplier at $|l_{ik}| \le 1$.

## Complexity
Decomposition Θ(n³) (≈ 2n³/3 flops); each solve Θ(n²), so many right-hand sides share one factorisation. It is numerically stable in practice with partial pivoting.

**Derivation.** Step $k$ updates an $(n-k-1)\times(n-k-1)$ block with one multiply–add per entry. The total is $\sum_{k=0}^{n-1}(n-k-1)^2 = \sum_{m=0}^{n-1} m^2 = \frac{(n-1)n(2n-1)}{6} \approx n^3/3$ multiply–adds, which is about $2n^3/3$ flops. The pivot search adds $\Theta(n^2)$. Forward substitution uses $\sum_i i = n(n-1)/2$ multiply–adds; back substitution uses the same plus $n$ divisions.

**Space.** The factorisation is in place: $\Theta(n^2)$ for the combined LU array plus $\Theta(n)$ for $\pi$.

**Many right-hand sides.** $k$ systems cost $\Theta(n^3 + kn^2)$, not $\Theta(kn^3)$.

## When to use it
Dense linear systems of moderate size, determinants, [matrix inversion](#/matrix_inversion), [least squares](#/least_squares) via the normal equations, circuit simulation (SPICE), and as the reference algorithm inside LAPACK (`dgetrf`).

When the matrix has special structure, use a cheaper method:
- [Cholesky](#/cholesky) for symmetric positive-definite $A$: half the work and no pivoting.
- The [Thomas algorithm](#/tridiagonal_solver) for tridiagonal $A$: $\Theta(n)$.

Variants of LUP itself:
- *Complete pivoting* searches the whole remaining block for the pivot. It is more stable but costs $\Theta(n^3)$ comparisons.
- *Blocked LU* reorganises the same arithmetic for cache efficiency.

## In this implementation
`lup_decomposition` follows the book's in-place algorithm; `split_lu` extracts explicit factors; tests check `PA = LU` and the residual `‖Ax − b‖` on random matrices, and the book's LUP-SOLVE worked example `x = (−1.4, 2.2, 0.6)`.

Details from the Python mirror:
- `lu_decomposition` (no pivoting) returns `None` as soon as a pivot has magnitude below `1e-12`.
- `lup_decomposition` takes the *first* row that reaches the maximum $|a_{ik}|$ on ties. It returns `None` for a (numerically) singular matrix.
- `determinant` gets the sign of $P$ from the cycles of `π`: a cycle of length $\ell$ contributes $\ell-1$ swaps. It returns `0.0` when the factorisation fails.

## Exam traps
- $\pi[i]$ names the **original** row that sits in position $i$. Forward substitution therefore reads $b_{\pi[i]}$, not $b_i$.
- Swap entire rows, including stored multipliers. Swapping only columns $k..n-1$ corrupts $L$.
- "Nonsingular" does not guarantee that plain LU exists. It guarantees that **LUP** exists.
- The determinant's sign comes from the parity of the permutation. It is not the number of loop iterations: swapping a row with itself does not count.
- Factor once, solve many. Never refactor for each new $b$.

## Practice problems
1. Compute the LUP decomposition of $\begin{pmatrix}0&2\\3&1\end{pmatrix}$, solve for $b = (4,5)$, and give $\det A$.
   **Solution.** The largest entry in column 0 is 3, in row 1, so swap: $\pi = [1,0]$. The multiplier is $0/3 = 0$, so $L = I$ and $U = \begin{pmatrix}3&1\\0&2\end{pmatrix}$. Then $Pb = (5,4)$ gives $y = (5,4)$, so $x_1 = 2$ and $x_0 = (5-2)/3 = 1$. Check: $0+4 = 4$ and $3+2 = 5$ ✓. There was one swap, so $\det A = -(3\cdot 2) = -6$; directly, $0 - 6 = -6$.
2. Show that $A = \begin{pmatrix}1&1&1\\1&1&2\\1&2&3\end{pmatrix}$ is nonsingular but has no LU decomposition without pivoting. What does LUP choose?
   **Solution.** $\det A = 1(3-4) - 1(3-2) + 1(2-1) = -1 \ne 0$, but the leading $2\times2$ minor is $1 - 1 = 0$. Concretely, after eliminating column 0 the $(1,1)$ entry is $1-1 = 0$, so plain LU divides by zero. LUP keeps row 0 at $k=0$ (all three candidates equal 1). At $k=1$ the block column is $(0, 1)$, so it swaps rows 1 and 2, giving $\pi = [0,2,1]$.
3. Exactly how many multiplications (not counting divisions) do forward and back substitution perform together on an $n\times n$ system?
   **Solution.** Row $i$ of forward substitution multiplies $i$ known $y_j$'s, so it uses $\sum_{i=0}^{n-1} i = n(n-1)/2$ multiplications. Back substitution uses the same number, plus $n$ divisions. The total is $n(n-1)$ multiplications, which is $\Theta(n^2)$.
4. You must solve $Ax = b_j$ for $j = 1..n$ with the same dense $A$. Compare (a) refactoring each time with (b) one LUP plus $n$ solves.
   **Solution.** (a) costs $n \cdot \Theta(n^3) = \Theta(n^4)$. (b) costs $\Theta(n^3) + n\cdot\Theta(n^2) = \Theta(n^3)$. Option (b) is exactly how [matrix inversion](#/matrix_inversion) computes $A^{-1}$.
5. Why does partial pivoting guarantee $|l_{ik}| \le 1$, and why does that help?
   **Solution.** The pivot $a_{kk}$ is the largest entry in magnitude in its column, so every multiplier $a_{ik}/a_{kk}$ has magnitude at most 1. Bounded multipliers limit how much the entries of the Schur complement can grow, and that bounds the amplification of rounding errors. The $\varepsilon$ example above shows what goes wrong when multipliers are huge.
