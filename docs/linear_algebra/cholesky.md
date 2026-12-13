# Cholesky Decomposition (Symmetric Positive-Definite Matrices)

## What it is
A real symmetric matrix `A` is **positive definite** if `xᵀAx > 0` for every nonzero vector `x`. Section 28.5 proves such matrices have attractive properties: every leading submatrix is nonsingular, the Schur complement is again symmetric positive-definite, and consequently **Gaussian elimination needs no pivoting**. The **Cholesky decomposition** writes `A = L·Lᵀ` with `L` lower triangular and positive diagonal — it is the symmetric specialisation of the [LUP decomposition](#/lup_decomposition).

**Equivalent tests for SPD** (for symmetric $A$):
1. $x^TAx > 0$ for all $x \ne 0$ (the definition).
2. All eigenvalues are positive.
3. All leading principal minors are positive (Sylvester's criterion).
4. $A = B^TB$ for some nonsingular $B$.
5. $A$ has a Cholesky factorisation $LL^T$ with $l_{jj} > 0$.

**Useful consequences** (each is a one-line argument):
- *Diagonal entries are positive*: $a_{ii} = e_i^TAe_i > 0$.
- *Nonsingular*: if $Ax = 0$ with $x \ne 0$, then $x^TAx = 0$, a contradiction.
- *Leading block $B$ is SPD*: pad $y$ with zeros, $x = (y, 0)$, so $y^TBy = x^TAx > 0$.
- *Schur complement is SPD*: for $A = \begin{pmatrix}B & C^T\\ C & D\end{pmatrix}$, set $S = D - CB^{-1}C^T$. Given $z \ne 0$, choose $y = -B^{-1}C^Tz$. Then $x = (y,z)$ satisfies $x^TAx = z^TSz$, so $z^TSz > 0$.

## How it works
Compute `L` one row at a time:

`L[j][j] = √( A[j][j] − Σ_{k<j} L[j][k]² )`,
`L[i][j] = ( A[i][j] − Σ_{k<j} L[i][k]·L[j][k] ) / L[j][j]` for `i > j`.

If the radicand under the square root is not positive, `A` is not positive definite — this is the cheapest known **test for definiteness**. Solving `Ax = b` then takes two triangular solves (`Ly = b`, `Lᵀx = y`). The same Schur-complement idea is the basis of [matrix inversion](#/matrix_inversion) and [least squares](#/least_squares), whose normal equations `AᵀA x = Aᵀb` involve exactly an SPD matrix.

```mermaid
flowchart LR
  A["A (SPD)"] --> L["L (lower triangular)"] --> F["Ly = b (forward)"] --> B["Lᵀx = y (backward)"] --> X["x"]
```

**Where the formulas come from.** Compare entries of $A = LL^T$. For $i \ge j$,
$$a_{ij} = \sum_{k=0}^{j} l_{ik}\,l_{jk},$$
because $l_{jk} = 0$ for $k > j$. Pull out the $k = j$ term and solve for $l_{ij}$. When $i = j$ this gives $l_{jj}^2$; when $i > j$ it gives $l_{ij}\,l_{jj}$. Processing rows top to bottom, and columns left to right within a row, every quantity on the right-hand side is already known.

### Pseudocode
```text
CHOLESKY(A)                       // A symmetric n×n; returns L or "not SPD"
  for i = 0 to n-1
      for j = 0 to i
          s = Σ_{k<j} L[i][k]·L[j][k]
          if i == j
              d = A[i][i] - s
              if d <= 0: return "not SPD"
              L[i][i] = sqrt(d)
          else
              L[i][j] = (A[i][j] - s) / L[j][j]
  return L

CHOLESKY-SOLVE(L, b)
  forward:  y[i] = (b[i] - Σ_{k<i} L[i][k]·y[k]) / L[i][i]
  backward: x[i] = (y[i] - Σ_{k>i} L[k][i]·x[k]) / L[i][i]     // uses Lᵀ without forming it
```

## Correctness
**Connection to Gaussian elimination.** Eliminate the first column of an SPD matrix $A$: the pivot is $a_{11} > 0$, and the Schur complement $S$ is SPD by the lemma above, so by induction no pivot is ever $\le 0$ and no row swaps are needed. This gives $A = L_1 U$ with unit lower-triangular $L_1$. Symmetry forces $U = DL_1^T$, where $D$ is the diagonal matrix of pivots, all positive. Hence
$$A = L_1 D L_1^T = (L_1 D^{1/2})(L_1 D^{1/2})^T,$$
so the Cholesky factor is $L = L_1D^{1/2}$.

The radicand at step $j$ equals the $j$-th pivot of elimination, which is the ratio of consecutive leading principal minors. So the algorithm succeeds **iff** every pivot is positive, i.e. iff $A$ is SPD (by Sylvester's criterion).

**Uniqueness.** If $LL^T = MM^T$ with both factors having positive diagonals, then $M^{-1}L = M^T L^{-T}$. The left side is lower triangular and the right side is upper triangular, so both are diagonal; call it $\Delta$. Then $\Delta = \Delta^{-T} = \Delta^{-1}$, so $\Delta^2 = I$. Positive diagonals force $\Delta = I$, so $L = M$.

## Worked examples
**Example 1: factor and solve.** Take $A = \begin{pmatrix}4&2&-2\\2&10&2\\-2&2&6\end{pmatrix}$ and $b = (4, 14, 6)$.

```text
l00 = √4 = 2
l10 = 2/2 = 1            l11 = √(10 − 1²) = 3
l20 = −2/2 = −1          l21 = (2 − (−1)(1))/3 = 1          l22 = √(6 − 1 − 1) = 2
L = [[2,0,0],[1,3,0],[−1,1,2]]
```
Check row 2 of $LL^T$: entry $(2,0) = (-1)(2) = -2$, entry $(2,1) = (-1)(1) + (1)(3) = 2$, entry $(2,2) = 1 + 1 + 4 = 6$. That is $(-2, 2, 6)$, matching row 2 of $A$. ✓

- Forward solve $Ly = b$: $y_0 = 4/2 = 2$, then $y_1 = (14 - 1\cdot2)/3 = 4$, then $y_2 = (6 + 2 - 4)/2 = 2$.
- Back solve $L^Tx = y$: $x_2 = 2/2 = 1$, then $x_1 = (4 - 1)/3 = 1$, then $x_0 = (2 - 1 + 1)/2 = 1$.

So $x = (1,1,1)$, and indeed $A(1,1,1)^T = (4, 14, 6)$. ✓ As a bonus, $\det A = (\prod l_{ii})^2 = (2\cdot3\cdot2)^2 = 144$, which matches cofactor expansion: $4\cdot56 - 2\cdot16 - 2\cdot24 = 144$.

**Example 2: detecting indefiniteness.** Take $A = \begin{pmatrix}1&2\\2&1\end{pmatrix}$. Then $l_{00} = 1$ and $l_{10} = 2$, but the radicand for $l_{11}$ is $1 - 4 = -3 < 0$, so $A$ is not SPD. A witness is $x = (1,-1)$: $x^TAx = 1 - 4 + 1 = -2$.

The semidefinite matrix $\begin{pmatrix}1&1\\1&1\end{pmatrix}$ gives radicand exactly $0$. It is also rejected, because it is singular.

## Complexity
`n³/3` flops (≈ `n³/6` multiply–adds) — half of LU — and `n²/2` storage; numerically stable without pivoting.

**Derivation.** Entry $(i,j)$ costs $j$ multiply–adds, so the total is $\sum_{j=0}^{n-1}(n-j)\,j = \frac{(n-1)n(n+1)}{6} \approx n^3/6$. Add $n$ square roots and $\Theta(n^2)$ divisions. Each triangular solve costs about $n^2/2$ multiply–adds.

Stability: $l_{ij}^2 \le \sum_k l_{ik}^2 = a_{ii}$, so the entries of $L$ can never grow beyond $\sqrt{\max_i a_{ii}}$. This is why no pivoting is needed.

## When to use it
Solving normal equations in regression, Kalman filters, Gaussian processes, sampling from a multivariate normal (`x = μ + Lz`), and checking definiteness of Hessians in optimisation.

Related variants:
- **$LDL^T$** avoids square roots, and also works for symmetric indefinite matrices when combined with symmetric pivoting.
- **Banded Cholesky** of a matrix with bandwidth $p$ costs $\Theta(np^2)$. The tridiagonal case ($p = 1$) is the [Thomas algorithm](#/tridiagonal_solver).

## In this implementation
Tests reconstruct `A = LLᵀ` and verify residuals of the solves on 100 random SPD matrices (`BᵀB + I`), check the textbook example (`L = [[2,0,0],[6,1,0],[−8,5,3]]`), and make sure indefinite or singular inputs are rejected.

In the Python mirror, `cholesky` loops over rows $i$ and then columns $j \le i$, as in the pseudocode. It returns `None` when a radicand is $\le 10^{-12}$, so numerically singular matrices are rejected too. `cholesky_solve` performs the back solve by reading column $i$ of $L$, rather than building $L^T$.

## Exam traps
- Cholesky needs **symmetry** as well as positive pivots. For a non-symmetric $A$ the formulas silently use only the lower triangle.
- Positive diagonal entries do **not** imply SPD: $\begin{pmatrix}1&2\\2&1\end{pmatrix}$ is a counterexample.
- Flop count: LU ≈ $2n^3/3$ flops, Cholesky ≈ $n^3/3$ flops. Do not compare multiply–adds with flops.
- The back solve uses $L^T$: $x_i$ depends on $l_{ki}$ for $k > i$ (column $i$ of $L$).
- "No pivoting needed" is a theorem about SPD matrices. It is not a general licence to skip pivoting.

## Practice problems
1. Factor $\begin{pmatrix}9&3\\3&5\end{pmatrix}$.
   **Solution.** $l_{00} = 3$, $l_{10} = 3/3 = 1$, and $l_{11} = \sqrt{5-1} = 2$. So $L = \begin{pmatrix}3&0\\1&2\end{pmatrix}$. Check: $LL^T = \begin{pmatrix}9&3\\3&1+4\end{pmatrix}$. ✓
2. Use Cholesky to decide whether $T = \begin{pmatrix}2&-1&0\\-1&2&-1\\0&-1&2\end{pmatrix}$ is SPD.
   **Solution.** $l_{00} = \sqrt2$ and $l_{10} = -1/\sqrt2$, so $l_{11} = \sqrt{2 - \tfrac12} = \sqrt{3/2}$. Next, $l_{20} = 0$ and $l_{21} = -1/\sqrt{3/2} = -\sqrt{2/3}$, so $l_{22} = \sqrt{2 - \tfrac23} = \sqrt{4/3}$. Every radicand is positive, so $T$ is SPD, and $\det T = (\sqrt2\sqrt{3/2}\sqrt{4/3})^2 = 4$.
3. For which real $a$ is $\begin{pmatrix}1&a\\a&1\end{pmatrix}$ SPD?
   **Solution.** $l_{00} = 1$ and $l_{10} = a$, so the radicand is $1 - a^2$. This is positive iff $|a| < 1$.
4. Given the LU factorisation $A = L_1U$ (unit $L_1$) of an SPD matrix with pivots $u_{11}, \dots, u_{nn}$, write down the Cholesky factor.
   **Solution.** $U = DL_1^T$ with $D = \operatorname{diag}(u_{ii})$, so $L = L_1\,\operatorname{diag}(\sqrt{u_{ii}})$. That is, scale column $k$ of $L_1$ by $\sqrt{u_{kk}}$.
5. Show that the number of multiply–adds in CHOLESKY is $(n^3 - n)/6$, and evaluate it for $n = 3$.
   **Solution.** Entry $(i,j)$ with $j \le i$ uses $j$ products, and for fixed $j$ there are $n-j$ rows $i \ge j$. So the count is $\sum_{j}(n-j)j = n\frac{n(n-1)}{2} - \frac{(n-1)n(2n-1)}{6} = \frac{n(n-1)(n+1)}{6}$. For $n = 3$ this is $4$: $l_{11}$ and $l_{21}$ use one product each, and $l_{22}$ uses two.
