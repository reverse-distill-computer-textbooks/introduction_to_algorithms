# Symmetric Positive-Definite Matrices & Least Squares

## What it is
Section 28.3 studies **symmetric positive-definite (SPD)** matrices (`A = Aᵀ` and `xᵀAx > 0` for all `x ≠ 0`) and uses them to solve the **least-squares approximation** problem: given `m` data points `(xᵢ, yᵢ)` and `n < m` basis functions, find the coefficients `c` of the combination `F(x) = Σⱼ cⱼ fⱼ(x)` minimising the sum of squared errors.

**Precise problem.** Given an $m\times n$ matrix $A$ with $m \ge n$ and a vector $y \in \mathbb{R}^m$, find
$$c^\ast = \arg\min_{c\in\mathbb{R}^n} \lVert Ac - y\rVert^2 = \arg\min_c \sum_{i=1}^m \big(F(x_i) - y_i\big)^2 .$$
The system $Ac = y$ is *overdetermined*: more equations than unknowns, so usually no exact solution exists. The vector $\eta = Ac - y$ is the **residual** (or approximation error).

## How it works
Let `A` be the `m × n` design matrix `Aᵢⱼ = fⱼ(xᵢ)`. The error is `‖Ac − y‖²`; its gradient vanishes when

`AᵀA c = Aᵀ y`  (the **normal equations**).

Because `A` has full column rank, `AᵀA` is symmetric positive definite, so the system is solvable by [LUP](#/lup_decomposition) — or by **Cholesky** `AᵀA = L Lᵀ`, which needs no pivoting and half the work. For polynomial fitting `fⱼ(x) = xʲ⁻¹`; the book fits a quadratic to five points and obtains `F(x) = 1.2 − 0.757x + 0.214x²`.

```mermaid
flowchart LR
  D["data (xᵢ, yᵢ)"] --> A["design matrix A (m×n)"]
  A --> N["normal equations AᵀA c = Aᵀy"]
  N --> C["Cholesky / LUP"] --> F["coefficients c"]
```
Geometrically, `Ac` is the orthogonal projection of `y` onto the column space of `A` (the pseudo-inverse `A⁺ = (AᵀA)⁻¹Aᵀ`).

### Pseudocode
```text
LEAST-SQUARES(A, y)                   // A is m×n, full column rank
  G = Aᵀ A                            // n×n, symmetric:  Θ(m n²)
  r = Aᵀ y                            // Θ(m n)
  L = CHOLESKY(G)  (or LUP(G))        // Θ(n³)
  return CHOLESKY-SOLVE(L, r)         // Θ(n²)

POLYNOMIAL-FIT(xs, ys, d)
  A[i][j] = xs[i]^j for j = 0..d      // Vandermonde design matrix
  return LEAST-SQUARES(A, ys)
```

## Correctness
**Derivation via calculus.** Write $E(c) = \lVert Ac - y\rVert^2 = c^TA^TAc - 2c^TA^Ty + y^Ty$. Its gradient is $\nabla E = 2A^TAc - 2A^Ty$. Setting it to zero gives the normal equations. The Hessian $2A^TA$ is positive definite, so this stationary point is the unique minimum.

**Derivation via orthogonality (no calculus).** Let $c$ satisfy $A^T(Ac - y) = 0$, meaning the residual is orthogonal to every column of $A$. For any other $c'$, write $Ac' - y = A(c'-c) + (Ac - y)$. The cross term $2(c'-c)^TA^T(Ac-y)$ vanishes, so
$$\lVert Ac' - y\rVert^2 = \lVert A(c'-c)\rVert^2 + \lVert Ac - y\rVert^2 \ge \lVert Ac-y\rVert^2.$$
Equality holds only when $A(c'-c) = 0$, which forces $c' = c$ under full column rank.

**Why $A^TA$ is SPD.** It is symmetric because $(A^TA)^T = A^TA$. For $x \ne 0$, $x^TA^TAx = \lVert Ax\rVert^2 > 0$, because full column rank means $Ax \ne 0$. If the columns are dependent, $A^TA$ is only positive *semi*definite and singular, and the minimiser is not unique.

**Projection view.** $\hat y = Ac^\ast = A(A^TA)^{-1}A^Ty = Py$. The matrix $P$ is symmetric and idempotent ($P^2 = P$): it is the orthogonal projector onto the column space of $A$. Two consequences:
- $y - \hat y \perp \hat y$.
- Pythagoras: $\lVert y\rVert^2 = \lVert\hat y\rVert^2 + \lVert y - \hat y\rVert^2$.

## Worked examples
**Example 1: fitting a line $F(x) = c_0 + c_1x$** to $(0,1), (1,3), (2,4), (3,4)$.
$$A = \begin{pmatrix}1&0\\1&1\\1&2\\1&3\end{pmatrix},\quad A^TA = \begin{pmatrix}4&6\\6&14\end{pmatrix},\quad A^Ty = \begin{pmatrix}1+3+4+4\\0+3+8+12\end{pmatrix} = \begin{pmatrix}12\\23\end{pmatrix}.$$
Solve by Cholesky.
- Factor: $l_{00} = 2$, $l_{10} = 3$, $l_{11} = \sqrt{14 - 9} = \sqrt5$.
- Forward: $z_0 = 12/2 = 6$, then $z_1 = (23 - 3\cdot 6)/\sqrt5 = \sqrt5$.
- Back: $c_1 = \sqrt5/\sqrt5 = 1$, then $c_0 = (6 - 3\cdot1)/2 = 1.5$.

So $F(x) = 1.5 + x$. The residuals $y_i - F(x_i)$ are $-0.5, 0.5, 0.5, -0.5$. They sum to $0$, which is orthogonal to the column of ones. Their dot product with $x = (0,1,2,3)$ is $0 + 0.5 + 1 - 1.5 = 0$, which is orthogonal to the $x$ column. The minimum SSE is $4 \cdot 0.25 = 1$.

**Example 2: fitting a quadratic** $c_0 + c_1x + c_2x^2$ to $(-2,5), (-1,1), (0,0), (1,2), (2,4)$.

Column sums give $A^TA = \begin{pmatrix}5&0&10\\0&10&0\\10&0&34\end{pmatrix}$ and $A^Ty = (12, -1, 39)$. Because the $x$-values are symmetric about 0, the odd power sums vanish and the system decouples:
- $c_1 = -1/10$.
- $\begin{pmatrix}5&10\\10&34\end{pmatrix}\begin{pmatrix}c_0\\c_2\end{pmatrix} = \begin{pmatrix}12\\39\end{pmatrix}$, with determinant $70$. So $c_0 = (34\cdot12 - 10\cdot39)/70 = 9/35$ and $c_2 = (5\cdot39 - 10\cdot12)/70 = 15/14$.

Result: $F(x) = \tfrac{9}{35} - 0.1x + \tfrac{15}{14}x^2 \approx 0.257 - 0.1x + 1.071x^2$. The residuals are $\tfrac{1}{35}(9, -15, -9, 27, -12)$. They sum to 0, and the SSE is $36/35 \approx 1.029$. The repo's `polynomial_fit` returns the same coefficients.

## Complexity
Forming `AᵀA`: Θ(mn²); solving: Θ(n³). For ill-conditioned problems QR factorisation is more accurate.

- **Total:** $\Theta(mn^2 + n^3) = \Theta(mn^2)$, since $m \ge n$.
- **Space:** $\Theta(mn)$ for $A$ and $\Theta(n^2)$ for $A^TA$.
- **Conditioning:** $\kappa(A^TA) = \kappa(A)^2$. Forming the normal equations squares the condition number, so you can lose twice as many digits as necessary. QR or SVD methods avoid this.

## When to use it
Regression, polynomial and spline fitting, calibration, signal processing (Wiener filters), and as the inner step of Gauss–Newton optimisation.

Least squares *approximates* noisy data with few parameters. To pass exactly through every point smoothly, use [cubic splines](#/cubic_splines). For very large $m$, [gradient descent](#/gradient_descent) or SGD minimises the same objective iteratively.

## In this implementation
`polynomial_fit` builds the Vandermonde design matrix; `cholesky` returns `None` for matrices that are not SPD. Tests recover an exact cubic and reproduce the book's quadratic coefficients.

In the Python mirror, `least_squares(a, y)` forms $A^TA$ and $A^Ty$ explicitly and solves them with an internal LUP routine (`_lup_solve_system`). It returns `None` if $A^TA$ is numerically singular. The separate `cholesky` function is available, but the solver does not use it.

## Exam traps
- The normal equations need **full column rank** of $A$, not $m \ge n$ alone. For example, fitting a line when all $x_i$ are equal makes $A^TA$ singular.
- $A^TA$ is $n\times n$ (small), not $m\times m$.
- Least squares minimises *vertical* squared distances $\sum(F(x_i) - y_i)^2$, not perpendicular distances.
- The fitted curve generally passes through **none** of the data points. Interpolation is a different problem.
- The residual is orthogonal to the columns of $A$: $A^T\eta = 0$. Use this to check a hand computation.

## Practice problems
1. With the single basis function $f_1(x) = 1$, show that the least-squares constant is the mean of the $y_i$.
   **Solution.** $A$ is a column of ones, so $A^TA = m$ and $A^Ty = \sum y_i$. Hence $c = \frac1m\sum y_i$.
2. Fit $F(x) = cx$ (a line through the origin) to $(1,2), (2,3), (3,7)$.
   **Solution.** $A^TA = 1 + 4 + 9 = 14$ and $A^Ty = 2 + 6 + 21 = 29$, so $c = 29/14 \approx 2.071$.
3. Explain why fitting $c_0 + c_1x$ to the points $(2,1), (2,3), (2,5)$ fails, using $A^TA$.
   **Solution.** $A = \begin{pmatrix}1&2\\1&2\\1&2\end{pmatrix}$ has dependent columns, and $A^TA = \begin{pmatrix}3&6\\6&12\end{pmatrix}$ has determinant $36 - 36 = 0$. Every line through $(2,3)$ achieves the minimum SSE of $8$, so the solution is not unique.
4. Prove $\lVert y\rVert^2 = \lVert Ac^\ast\rVert^2 + \lVert y - Ac^\ast\rVert^2$.
   **Solution.** By the normal equations, $(Ac^\ast)^T(y - Ac^\ast) = c^{\ast T}A^T(y - Ac^\ast) = 0$. Expanding $\lVert Ac^\ast + (y - Ac^\ast)\rVert^2$, the cross term vanishes.
5. Data: $m = 10^6$ points, $n = 20$ basis functions. Estimate the work of the normal-equations method.
   **Solution.** Forming $A^TA$ takes $mn^2 = 4\times10^8$ multiply–adds, which dominates. The $20\times20$ solve costs about $20^3/6 \approx 1.3\times10^3$. So the total is $\Theta(mn^2)$, linear in the number of data points.
