# Matrix Operations

## Introduction
Matrices show up everywhere in computer science: solving physics simulations, fitting machine-learning regression lines, rendering 3D camera transforms, finding shortest paths/triangles in graphs, and drawing smooth animation curves. CLRS Ch. 28 (`Ch. 31` in 1e) strips away guesswork and focuses on **how to solve linear systems $Ax = b$ and related matrix problems accurately, stably, and fast** without getting wrecked by floating-point rounding error or singular matrices.

## What Problem Is It Solving?
- **Solving linear systems $Ax = b$ & inverting matrices:** Factor $A$ once so solving for many right-hand sides takes $O(n^2)$ instead of $O(n^3)$ ([LU & LUP Decomposition](#/lup_decomposition), [Matrix Inversion](#/matrix_inversion)).
- **Exploiting special matrix structure:** Cut $O(n^3)$ work down to $O(n)$ or faster constants when $A$ is tridiagonal or symmetric positive definite ([Cholesky Decomposition](#/cholesky), [Tridiagonal Thomas Solver](#/tridiagonal_solver)).
- **Data fitting & smooth curves:** Find the best-fit curve for noisy measurements ([Least Squares](#/least_squares)) or thread a smooth $C^2$ curve through exact control points ([Cubic Splines](#/cubic_splines)).
- **Boolean & finite-field algebra:** Fast transitive closure/triangle detection over `{0,1}` ([Boolean Matrix Multiplication](#/boolean_matrix_multiply)) and error-correcting / cryptographic linear maps ([Vandermonde & GF(2)](#/vandermonde_gf2)).

```mermaid
flowchart TD
  M{"Matrix A properties?"} -->|General invertible n×n| LUP["LUP Decomposition: O(n³)\nPartial pivoting keeps floats stable"]
  M -->|Symmetric Positive Definite| CH["Cholesky L Lᵀ: O(n³), 2× faster\nUsed in Least Squares"]
  M -->|Tridiagonal only| TR["Thomas Solver: Θ(n) time & space!\nUsed in Natural Cubic Splines"]
  M -->|Boolean OR-AND| BM["Z-embedded Strassen O(n^2.81)\nor Four-Russians bit packing"]
```

## Algorithms & Trade-Offs

| Method | Time Complexity | Stability / Condition | Key Trade-Off |
|---|---|---|---|
| **Plain LU** vs. [LUP Decomposition](#/lup_decomposition) | $\Theta(n^3)$ factor, $\Theta(n^2)$ solve | Plain LU fails if any pivot $= 0$; LUP needs only invertibility | Always prefer **LUP (with partial pivoting)** over naive Gaussian elimination without row swaps: dividing by tiny pivots magnifies floating-point errors catastrophically. |
| **Solve $Ax = b$ via LUP** vs. [Matrix Inversion](#/matrix_inversion) | Both $\Theta(n^3)$ | LUP is faster and more numerically accurate | Textbooks warn: **never compute $A^{-1} b$ to solve $Ax = b$**! Inverting $A$ does more arithmetic, accumulates more rounding error, and breaks sparsity compared to LUP forward/back substitution. |
| [Cholesky Decomposition](#/cholesky) vs. LUP | $\Theta(n^3)$ (~half the FLOPs of LU) | Requires Symmetric Positive-Definite (SPD) $A = A^T \succ 0$ | Needs zero pivoting (always stable!) and half the memory/work of LU, **but** only applies to SPD systems (such as $A^T A$ in [Least Squares](#/least_squares)). |
| [Tridiagonal Thomas Solver](#/tridiagonal_solver) vs. Dense LUP | **$\Theta(n)$** vs. $\Theta(n^3)$ | Diagonally dominant / SPD tridiagonal | Ignoring banded structure wastes $O(n^2)$ factor in time and space—crucial for PDE grids and [Cubic Spline Interpolation](#/cubic_splines). |
| **Polynomial Fit** ([Least Squares](#/least_squares)) vs. [Cubic Splines](#/cubic_splines) | $O(mk^2 + k^3)$ vs. $\Theta(n)$ | Noisy measurements vs. exact interpolation | Least squares approximates noisy data with a low-degree curve; splines pass *through* every knot smoothly ($C^2$ continuous) without high-degree polynomial wiggle (Runge's phenomenon). |
| [Boolean Matrix Multiply](#/boolean_matrix_multiply): Strassen vs. Four Russians | $O(n^{\lg 7})$ vs. $O(n^3 / \lg n)$ | Binary `{0,1}` matrices | Because `{0,1}` Boolean OR-AND lacks subtraction (`-`), Strassen fails directly over Boolean ops—you embed into $\mathbb{Z}$ first! Four Russians skips Strassen recursion overhead by packing bit rows into machine words. |

## Quick Rules of Thumb for CS Students
- **Factor once, solve many:** Computing `L, U, P` takes $O(n^3)$, after which solving $Ax = b_1, b_2, \dots$ takes only $O(n^2)$ per vector.
- **Avoid explicit inverses (`inv(A) * b`):** In numerical computing, `LUP_solve(A, b)` is both faster and noticeably more accurate than `inv(A) * b`.
- **Look for matrix shape before coding:** Tridiagonal? $\Theta(n)$ Thomas solver! Symmetric & positive definite? Cholesky! Dense general? LUP!

## Learning outcomes
After working through this chapter you should be able to:
- Factor a matrix as $PA = LU$ by hand, solve $Ax = b$ with forward and back substitution, and read off $\det A$.
- Explain why pivoting is needed, both for exactness (zero pivots) and for floating-point accuracy (tiny pivots). State when it can be skipped (SPD and diagonally dominant matrices).
- Prove the basic SPD lemmas (nonsingular, leading blocks SPD, Schur complement SPD) and use them to justify Cholesky and the normal equations.
- Derive the least-squares normal equations $A^TA\,c = A^Ty$ and solve a small fitting problem.
- State and prove both directions of "inversion is as hard as multiplication".
- Recognise structure (tridiagonal, banded, boolean, $\mathbb{F}_2$) and pick the asymptotically right algorithm. Explain the $\Theta(n)$ Thomas algorithm and the spline system it solves.

## The unifying theory

### 1. Vocabulary you must know
| Term | Definition | Why it matters |
|---|---|---|
| Transpose, symmetric | $(A^T)_{ij} = A_{ji}$; symmetric means $A = A^T$ | $A^TA$ is always symmetric |
| Triangular | $L$: zeros above the diagonal; $U$: zeros below | $Lx = b$ solves in $\Theta(n^2)$ by substitution |
| Unit triangular | triangular with all diagonal entries 1 | the $L$ of an LU factorisation |
| Permutation matrix $P$ | exactly one 1 per row and per column | $P^{-1} = P^T$, $\det P = \pm 1$; stored as an array $\pi$ |
| Nonsingular | $Ax = 0 \Rightarrow x = 0$; equivalently $\det A \ne 0$, or $A^{-1}$ exists | exactly when $Ax = b$ has a unique solution for every $b$ |
| Rank | the number of linearly independent rows (equivalently, columns) | full column rank makes least squares unique |
| SPD | $A = A^T$ and $x^TAx > 0$ for all $x \ne 0$ | no pivoting, Cholesky, normal equations |
| Schur complement | $S = D - CB^{-1}C'$ for $\begin{pmatrix}B&C'\\C&D\end{pmatrix}$ | what remains after eliminating the block $B$ |

### 2. Gaussian elimination is LU factorisation
Eliminating column 1 writes $A = \begin{pmatrix}1&0\\ v/a_{11}&I\end{pmatrix}\begin{pmatrix}a_{11}&w^T\\0&S\end{pmatrix}$, where $S = A' - vw^T/a_{11}$. Recursing on $S$ produces a unit lower-triangular $L$ (the multipliers) and an upper-triangular $U$ (the successive pivot rows).

**Plain LU exists iff the leading principal minors are nonzero.** The $k$-th pivot is $\det A_{1..k}/\det A_{1..k-1}$.

**LUP exists for every nonsingular matrix.** Some row of the current column must be nonzero, otherwise the matrix would be singular. Row swaps keep the Schur complement nonsingular because $\det A = \pm a_{k'1}\det S$.

**Partial pivoting** chooses the entry of largest magnitude, so every multiplier satisfies $|l_{ik}| \le 1$. This bounds the growth of entries and therefore of rounding errors. See [LUP](#/lup_decomposition).

### 3. Costs worth memorising
| Task | Leading cost | Notes |
|---|---|---|
| LU / LUP factorisation | $\tfrac23 n^3$ flops ($\approx n^3/3$ multiply–adds) | $\sum_k (n-k)^2$ |
| Forward + back substitution | $n^2$ multiply–adds | one right-hand side |
| Solve $k$ right-hand sides | $\tfrac23 n^3 + 2kn^2$ flops | factor once |
| Cholesky | $\tfrac13 n^3$ flops + $n$ square roots | half of LU |
| Inversion via LUP | $\approx 2n^3$ flops (skipping the zeros of each $e_j$) | about 3× one solve |
| Thomas (tridiagonal) | $\approx 8n$ flops | no fill-in |
| Normal equations | $mn^2 + \tfrac13 n^3$ flops | forming $A^TA$ dominates when $m \gg n$ |
| Strassen / boolean via $\mathbb{Z}_{n+1}$ | $\Theta(n^{\lg 7})$ | $T(n) = 7T(n/2) + \Theta(n^2)$ |
| Four Russians (boolean) | $O(n^3/(w\lg n))$ word operations | block width $b = \lg n$ |

### 4. Symmetric positive-definite matrices
These four lemmas carry the SPD half of the chapter. Each proof is a single choice of test vector $x$.
1. **SPD ⇒ nonsingular.** If $Ax = 0$ with $x \ne 0$, then $x^TAx = 0$, a contradiction.
2. **Leading blocks of an SPD matrix are SPD.** Test with $x = (y, 0)$.
3. **The Schur complement of an SPD matrix is SPD.** Test with $x = (-B^{-1}C^Tz,\; z)$, which gives $x^TAx = z^TSz$.
4. **Elimination on an SPD matrix never meets a zero (or negative) pivot.** Apply lemmas 1 and 3 by induction. So LU exists without pivoting, and $A = L_1DL_1^T = (L_1D^{1/2})(L_1D^{1/2})^T$, which is [Cholesky](#/cholesky).

Where SPD matrices come from: $A^TA$ with full column rank (least squares), $B^TB + \lambda I$ (regularisation), covariance matrices, Hessians at strict minima, and the spline and Poisson matrices.

### 5. Least squares
To minimise $\lVert Ac - y\rVert^2$, require the residual to be orthogonal to the column space: $A^T(Ac - y) = 0$. Pythagoras shows this $c$ is the global minimum, and full column rank makes it unique. [Least squares](#/least_squares) then solves the SPD system by Cholesky (or LUP).

Geometrically, $\hat y = A(A^TA)^{-1}A^Ty$ is the orthogonal projection of $y$. Numerically, the normal equations square the condition number; QR avoids this.

### 6. Inversion ≡ multiplication
- **$M(n) \le I(3n)$.** Invert $\begin{pmatrix}I&A&0\\0&I&B\\0&0&I\end{pmatrix}$ and read $AB$ from the top-right block.
- **$I(n) = O(M(n))$.** For SPD matrices, invert block-recursively with the Schur complement: $I(n) \le 2I(n/2) + O(M(n))$, which master-theorem case 3 solves to $O(M(n))$. For general $A$, use $A^{-1} = (A^TA)^{-1}A^T$.
- Both directions need mild regularity assumptions on $M$ and $I$. See [Matrix Inversion](#/matrix_inversion).

### 7. Exploiting structure
- **Tridiagonal.** LU has no fill-in, so the [Thomas algorithm](#/tridiagonal_solver) solves in $\Theta(n)$. It is safe when the matrix is strictly diagonally dominant ($|c'_i| < 1$ by induction) or SPD.
- **Cubic splines.** Using the second derivatives $D_i$ as unknowns makes $C^0$ and $C^2$ automatic. $C^1$ at each interior knot gives one tridiagonal, diagonally dominant equation, so fitting costs $\Theta(n)$. See [Cubic Splines](#/cubic_splines).
- **Other algebras.** Gaussian elimination works over any *field*, for example $\mathbb{Q}$ (exact determinants) or $\mathbb{F}_2$ (XOR elimination, [GF(2) maps](#/vandermonde_gf2)). Strassen needs only a *ring*. The boolean semiring has neither subtraction nor division, so [boolean products](#/boolean_matrix_multiply) are embedded in $\mathbb{Z}_{n+1}$.
- **Vandermonde.** $\det V = \prod_{j<k}(x_k - x_j)$, so interpolation at distinct points is unique. This links to [Lagrange interpolation](#/lagrange_interpolation) and the FFT.

```mermaid
flowchart LR
  GE["Gaussian elimination = LU"] --> LUP["LUP (pivoting)"]
  LUP --> INV["Inversion: n solves"]
  GE --> SPD["SPD lemmas"] --> CH["Cholesky"] --> LS["Least squares"]
  GE --> TRI["Banded: no fill-in → Thomas"] --> SPL["Natural splines"]
  INV <--> MM["Matrix multiplication (Strassen)"]
  MM --> BMM["Boolean product via Z_(n+1)"]
  GE --> F2["Elimination over GF(2), Q"]
```

## Common mistakes / exam traps
- **Using $b_i$ instead of $b_{\pi[i]}$** in forward substitution after pivoting.
- **Assuming nonsingular ⇒ plain LU exists.** Counterexample: $\begin{pmatrix}0&1\\1&0\end{pmatrix}$.
- **Computing $A^{-1}b$ to solve a system.** It costs about 3–4× more and is less accurate.
- **Mixing flops and multiply–adds.** LU is $\tfrac23n^3$ flops, which is $\tfrac13n^3$ multiply–adds. Cholesky is half of each.
- **Assuming positive diagonal ⇒ SPD.** Counterexample: $\begin{pmatrix}1&2\\2&1\end{pmatrix}$.
- **Forgetting full column rank** in least squares. With dependent columns, $A^TA$ is singular.
- **Running Thomas without checking dominance or SPD.** A nonsingular tridiagonal matrix can still hit a zero pivot.
- **Applying Strassen over $(\lor,\land)$** directly, or reducing modulo $n$ instead of $n+1$.
- **Mishandling the inversion reduction.** The recursive block inversion is done on the SPD matrix $A^TA$, not on $A$, and the result is $(A^TA)^{-1}A^T$.
- **Expecting a natural spline to reproduce a quadratic.** It does not; it does reproduce straight lines.
- **Confusing invertibility over $\mathbb{R}$ with invertibility over $\mathbb{F}_2$.** A real determinant of 2 is singular mod 2.

## Cheat sheet
```text
LUP:        PA = LU;  y_i = b_{π[i]} − Σ_{j<i} l_ij y_j;  x_i = (y_i − Σ_{j>i} u_ij x_j)/u_ii
            det A = (−1)^{parity(π)} · Π u_ii;  cost ~ n³/3 multiply–adds; solve ~ n²
Schur:      [[a, wᵀ],[v, A']] = [[1,0],[v/a, I]] · [[a, wᵀ],[0, A' − v wᵀ/a]]
Cholesky:   l_jj = √(a_jj − Σ_{k<j} l_jk²);  l_ij = (a_ij − Σ_{k<j} l_ik l_jk)/l_jj;  ~n³/6 multiply–adds
SPD tests:  xᵀAx>0  ⇔  all eigenvalues>0  ⇔  leading minors>0  ⇔  Cholesky succeeds
Least sq.:  AᵀA c = Aᵀy;  residual ⟂ columns of A;  cost Θ(mn² + n³)
Inverse:    A x_j = e_j for each j;  block: S = D − C B⁻¹ Cᵀ;  I(n) = Θ(M(n))
Thomas:     c'_i = c_i/(b_i − a_i c'_{i−1});  d'_i = (d_i − a_i d'_{i−1})/(b_i − a_i c'_{i−1});
            x_i = d'_i − c'_i x_{i+1};  Θ(n)
Spline:     h_{i−1}D_{i−1} + 2(h_{i−1}+h_i)D_i + h_i D_{i+1} = 6(Δ_i − Δ_{i−1}),  D_0 = D_n = 0
Boolean:    C = A·B over Z_{n+1}, then threshold > 0;  Four Russians O(n³/(w lg n))
Vandermonde det V = Π_{j<k}(x_k − x_j);   GF(2): bijection ⇔ rank b;  |image| = 2^rank
```

## Practice problems
1. **LUP by hand.** Factor $A = \begin{pmatrix}2&1&1\\4&3&3\\8&7&9\end{pmatrix}$ with partial pivoting, solve $Ax = (4, 10, 24)$, and compute $\det A$.
   **Solution.**
   - $k=0$: the pivot is 8 (row 2). Swap rows 0 and 2, so $\pi = [2,1,0]$. The multipliers are $\tfrac12$ (for the row $4,3,3$) and $\tfrac14$ (for the row $2,1,1$). The Schur rows are $(3 - \tfrac72,\, 3 - \tfrac92) = (-\tfrac12, -\tfrac32)$ and $(1 - \tfrac74,\, 1 - \tfrac94) = (-\tfrac34, -\tfrac54)$.
   - $k=1$: $|-\tfrac34| > |-\tfrac12|$, so swap rows 1 and 2, giving $\pi = [2,0,1]$. The multiplier is $(-\tfrac12)/(-\tfrac34) = \tfrac23$, and $u_{22} = -\tfrac32 - \tfrac23(-\tfrac54) = -\tfrac23$.
   - Factors: $L = \begin{pmatrix}1&0&0\\ \frac14&1&0\\ \frac12&\frac23&1\end{pmatrix}$ and $U = \begin{pmatrix}8&7&9\\0&-\frac34&-\frac54\\0&0&-\frac23\end{pmatrix}$.
   - Forward substitution with $Pb = (24, 4, 10)$: $y = (24,\; 4 - 6,\; 10 - 12 + \tfrac43) = (24, -2, -\tfrac23)$.
   - Back substitution: $x_2 = 1$, $x_1 = (-2 + \tfrac54)/(-\tfrac34) = 1$, $x_0 = (24 - 7 - 9)/8 = 1$.
   - $\pi$ is a 3-cycle (even), so $\det A = 8\cdot(-\tfrac34)(-\tfrac23) = 4$. Cofactor expansion agrees: $2\cdot6 - 1\cdot12 + 1\cdot4 = 4$.
2. **Factor once or invert?** You need $A^{-1}b_j$ for $k$ vectors, with $n = 1000$. Compare the costs of (a) LUP plus $k$ solves and (b) forming $A^{-1}$ and then $k$ matrix–vector products, for $k = 10$ and $k = 10^6$.
   **Solution.** In multiply–adds: (a) is $n^3/3 + kn^2$ and (b) is about $\tfrac43n^3 + kn^2$, since a product $A^{-1}b$ also costs $n^2$. With $n^3 = 10^9$:
   - $k = 10$: (a) $\approx 3.3\times10^8 + 10^7$, (b) $\approx 1.3\times10^9 + 10^7$.
   - $k = 10^6$: both are dominated by $kn^2 = 10^{12}$ and nearly equal.

   LUP is never worse, and it is more accurate, so there is no reason to invert.
3. **Cholesky and a solve.** Show that $A = \begin{pmatrix}1&2&3\\2&8&10\\3&10&22\end{pmatrix}$ is SPD, solve $Ax = (-2,-8,-19)$, and give $\det A$.
   **Solution.**
   - Factor: $l_{00} = 1$, $l_{10} = 2$, $l_{11} = \sqrt{8-4} = 2$, $l_{20} = 3$, $l_{21} = (10 - 6)/2 = 2$, $l_{22} = \sqrt{22 - 9 - 4} = 3$. All radicands are positive, so $A$ is SPD.
   - $Ly = b$: $y = (-2,\; (-8+4)/2,\; (-19+6+4)/3) = (-2,-2,-3)$.
   - $L^Tx = y$: $x_2 = -1$, $x_1 = (-2+2)/2 = 0$, $x_0 = -2 - 0 + 3 = 1$. So $x = (1,0,-1)$. Check row 2: $3 - 22 = -19$ ✓.
   - $\det A = (1\cdot2\cdot3)^2 = 36$.
4. **A regression line.** Fit $c_0 + c_1x$ to $(1,2), (2,2), (3,4), (4,5)$. Give the SSE and verify the orthogonality conditions.
   **Solution.**
   - $A^TA = \begin{pmatrix}4&10\\10&30\end{pmatrix}$ and $A^Ty = (13, 38)$, with determinant $20$.
   - $c_0 = (30\cdot13 - 10\cdot38)/20 = 0.5$ and $c_1 = (4\cdot38 - 10\cdot13)/20 = 1.1$.
   - Residuals $y - F$: $0.4, -0.7, 0.2, 0.1$. They sum to 0, and $\sum x_ir_i = 0.4 - 1.4 + 0.6 + 0.4 = 0$.
   - SSE $= 0.16 + 0.49 + 0.04 + 0.01 = 0.70$.
5. **Inversion versus multiplication.** Suppose $M(n) = \Theta(n^{\omega})$ for some $2 \le \omega \le 3$. Show $I(n) = \Theta(n^{\omega})$.
   **Solution.**
   - Upper bound: $I(n) \le 2I(n/2) + c\,n^\omega$. Since $\omega > 1 = \log_2 2$ and $2(n/2)^\omega = 2^{1-\omega}n^\omega$ with $2^{1-\omega} < 1$, master-theorem case 3 gives $O(n^\omega)$. Non-SPD inputs add two multiplications ($A^TA$ and the final product with $A^T$).
   - Lower bound: $M(n) \le I(3n) + O(n^2)$, so $I(n) = \Omega(M(n/3)) = \Omega(n^\omega)$.
6. **Thomas trace.** Solve $\begin{pmatrix}4&-1&0\\-1&4&-1\\0&-1&4\end{pmatrix}x = (3,2,3)$ and justify that no pivoting is needed.
   **Solution.** Each row is strictly dominant ($4 > 1$ and $4 > 2$), so every pivot is safe.
   - Forward: $c'_0 = -\tfrac14$, $d'_0 = \tfrac34$. Then $m_1 = 4 - \tfrac14 = \tfrac{15}4$, $c'_1 = -\tfrac4{15}$, $d'_1 = (2 + \tfrac34)/\tfrac{15}4 = \tfrac{11}{15}$. Then $m_2 = 4 - \tfrac4{15} = \tfrac{56}{15}$, $d'_2 = (3 + \tfrac{11}{15})/\tfrac{56}{15} = 1$.
   - Back: $x_2 = 1$, $x_1 = \tfrac{11}{15} + \tfrac4{15} = 1$, $x_0 = \tfrac34 + \tfrac14 = 1$.
7. **A tiny spline.** Find the natural cubic spline through $(0,1), (1,2), (2,0)$ and evaluate $S(0.5)$.
   **Solution.**
   - With $h = 1$ the single equation is $4D_1 = 6\big((0-2) - (2-1)\big) = -18$, so $D_1 = -4.5$.
   - On $[0,1]$: $b_0 = \Delta_0 - (2D_0 + D_1)/6 = 1 + 0.75 = 1.75$, $c_0 = D_0/2 = 0$, $e_0 = (D_1 - D_0)/6 = -0.75$.
   - $S(0.5) = 1 + 1.75(0.5) - 0.75(0.125) = 1.78125$, which matches the repo's `CubicSpline`.
8. **Transitive closure by boolean squaring.** For the path digraph $0\to1\to2\to3$, compute the reflexive transitive closure by repeated squaring of $R = I\lor A$. How many squarings are needed?
   **Solution.**
   - $R$ has ones on the diagonal and at $(0,1), (1,2), (2,3)$.
   - $R^2$ adds $(0,2)$ and $(1,3)$, i.e. all paths of length at most 2.
   - $R^4$ adds $(0,3)$, giving the full upper triangle.
   - The longest shortest path has 3 edges, so $\lceil\lg3\rceil = 2$ squarings suffice, for a total cost of $O(M(n)\lg n)$.
9. **Inverting over GF(2).** Invert $M = \begin{pmatrix}1&1&1\\0&1&1\\0&0&1\end{pmatrix}$ over $\mathbb{F}_2$ and interpret it as an operation on 3-bit words.
   **Solution.**
   - $M$ is upper triangular with unit diagonal, so it is invertible. Back elimination: row1 ⊕= row2 gives $(0,1,0)$, then row0 ⊕= row1 ⊕ row2 gives $(1,0,0)$. Applying the same operations to $I$ gives $M^{-1} = \begin{pmatrix}1&1&0\\0&1&1\\0&0&1\end{pmatrix}$.
   - Check row 0 of $MM^{-1}$: $(1,\; 1\oplus1,\; 1\oplus1) = (1,0,0)$ ✓.
   - Interpretation: with $y = Mx$, $y_i$ is the XOR of the bits $x_j$ for $j \ge i$, which is Gray decoding. $M^{-1}$ computes $x_i = y_i\oplus y_{i+1}$, which is Gray *encoding*.
10. **Choose the method.** For each matrix, name the best solver and its cost: (a) a dense $500\times500$ covariance matrix; (b) a $10^6$-unknown heat-equation step with a $\operatorname{tridiag}(-r, 1+2r, -r)$ matrix, $r > 0$; (c) a general dense nonsymmetric $2000\times2000$ system with 50 right-hand sides; (d) reachability among 4096 vertices of a dense graph.
    **Solution.**
    - (a) Covariance matrices are SPD, so use Cholesky: about $n^3/3 \approx 4\times10^7$ flops.
    - (b) The matrix is strictly diagonally dominant ($1 + 2r > 2r$), so use Thomas: $\Theta(n) \approx 8\times10^6$ flops.
    - (c) Use LUP once ($\tfrac23 n^3 \approx 5.3\times10^9$ flops) plus 50 solves ($50\cdot 2n^2 = 4\times10^8$).
    - (d) Use the boolean transitive closure via fast matrix multiplication, $O(M(n)\lg n)$, or BFS from every vertex, $O(n(n+m))$. On dense graphs BFS costs $\Theta(n^3)$, while Four Russians or the $\mathbb{Z}_{n+1}$ embedding win by a $\lg n$ factor or more.
