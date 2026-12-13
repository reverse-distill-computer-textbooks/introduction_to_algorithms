# Matrix Inversion

## What it is
The inverse `A⁻¹` of a square matrix satisfies `AA⁻¹ = I`. In practice one rarely needs the inverse itself — solving `Ax = b` directly with [LUP](#/lup_decomposition) is faster and more accurate — but Section 28.2 shows how to compute it and proves a deep equivalence.

**Definitions and facts.**
- $A$ ($n\times n$) is *invertible* (nonsingular) if some $X$ has $AX = XA = I$. Such an $X$ is unique, and $\det A \ne 0$ exactly when it exists.
- $(AB)^{-1} = B^{-1}A^{-1}$ (order reverses), $(A^T)^{-1} = (A^{-1})^T$, and $\det(A^{-1}) = 1/\det A$.
- For a $2\times2$ matrix, $\begin{pmatrix}a&b\\c&d\end{pmatrix}^{-1} = \frac{1}{ad-bc}\begin{pmatrix}d&-b\\-c&a\end{pmatrix}$.

## How it works
Write `AX = I` column by column: `A xⱼ = eⱼ` where `eⱼ` is the `j`-th unit vector. Perform **one** LUP decomposition of `A` (Θ(n³)) and then `n` forward/back substitutions (Θ(n²) each), for Θ(n³) total.

**Equivalence with multiplication** (Theorem 28.7): inversion is no harder than matrix multiplication, and vice versa. If you can multiply `n×n` matrices in `M(n)` time you can invert in `O(M(n))`, using the block formula with the Schur complement `S = D − CA⁻¹B`; conversely the inverse of the `3n × 3n` block matrix

```
| I  A  0 |⁻¹   | I  −A   AB |
| 0  I  B |   = | 0   I   −B |
| 0  0  I |     | 0   0    I |
```
contains the product `AB`, so multiplication reduces to inversion. With [Strassen](#/strassen), inversion takes `O(n^2.81)`.

```mermaid
flowchart LR
  A["A"] --> L["LUP(A)"]
  L --> S1["solve A x1 = e1"] & S2["solve A x2 = e2"] & Sn["solve A xn = en"]
  S1 & S2 & Sn --> I["A⁻¹ = [x1 … xn]"]
```

### Pseudocode
```text
INVERT(A)
  (LU, π) = LUP-DECOMPOSITION(A)          // fails => A singular
  for j = 0 to n-1
      e = unit vector with e[j] = 1
      column j of X = LUP-SOLVE(LU, π, e)
  return X
```

### Multiplication reduces to inversion
Let $D = \begin{pmatrix} I & A & 0\\ 0 & I & B\\ 0&0&I\end{pmatrix}$. Multiplying $D$ by the claimed inverse block by block gives $I$. For example, the top-right block is $I\cdot AB + A\cdot(-B) + 0 = 0$. So one inversion of a $3n\times3n$ matrix yields $AB$ in its top-right block, plus $O(n^2)$ copying. This gives $M(n) = O(I(3n)) = O(I(n))$, assuming the *regularity condition* $I(3n) = O(I(n))$. That condition holds for any polynomial bound $I(n) = \Theta(n^c)$.

### Inversion reduces to multiplication
**Step 1: SPD matrices.** Let $A$ be symmetric positive-definite (SPD), with $n$ a power of 2 (pad with an identity block otherwise). Split
$$A = \begin{pmatrix} B & C^T\\ C & D\end{pmatrix},\qquad S = D - C B^{-1} C^T.$$
Then
$$A^{-1} = \begin{pmatrix} B^{-1} + B^{-1}C^T S^{-1} C B^{-1} & -B^{-1}C^T S^{-1}\\ -S^{-1} C B^{-1} & S^{-1}\end{pmatrix}.$$
The recursion is well defined because $B$ (a leading submatrix of an SPD matrix) and $S$ (its Schur complement) are both SPD, hence invertible. Each level needs two recursive inversions ($B^{-1}$ and $S^{-1}$), a constant number of $n/2$-size multiplications, and $O(n^2)$ additions:
$$I(n) \le 2I(n/2) + O(M(n)) \;\Rightarrow\; I(n) = O(M(n)).$$
This follows from master-theorem case 3, since $M(n) = \Omega(n^2)$ grows faster than $n^{\log_2 2} = n$ and satisfies the regularity $M(n/2) \le c\,M(n)$ with $c < 1/2$.

**Step 2: any nonsingular $A$.** $A^TA$ is SPD, so $A^{-1} = (A^TA)^{-1}A^T$. That is two multiplications plus one SPD inversion.

Why not recurse on $A$ directly? For $A = \begin{pmatrix}0&1\\1&0\end{pmatrix}$ the block $B = (0)$ is singular even though $A$ is invertible.

## Worked examples
**Example 1: one column via LUP.** Take $A = \begin{pmatrix}1&2&2\\4&4&2\\4&6&4\end{pmatrix}$. Its LUP factors (computed in [LUP](#/lup_decomposition)) are $\pi = [1,2,0]$, $L = \begin{pmatrix}1&0&0\\1&1&0\\ \frac14&\frac12&1\end{pmatrix}$ and $U = \begin{pmatrix}4&4&2\\0&2&2\\0&0&\frac12\end{pmatrix}$.

Column 0 solves $Ax = e_0$:
- $Pe_0 = (e_{0,1}, e_{0,2}, e_{0,0}) = (0,0,1)$.
- Forward substitution: $y = (0, 0, 1)$.
- Back substitution: $x_2 = 1/\tfrac12 = 2$, then $x_1 = (0 - 2\cdot 2)/2 = -2$, then $x_0 = (0 - 4(-2) - 2\cdot2)/4 = 1$.

Repeating for $e_1$ and $e_2$ gives
$$A^{-1} = \begin{pmatrix}1&1&-1\\-2&-1&\tfrac32\\2&\tfrac12&-1\end{pmatrix}.$$
Check the first row of $AA^{-1}$: $(1\cdot1 + 2(-2) + 2\cdot2,\; 1 + 2(-1) + 2\cdot\tfrac12,\; -1 + 3 - 2) = (1, 0, 0)$. ✓ The other rows check the same way (verified exactly with rational arithmetic).

**Example 2: the $3n$ trick.** Take $A = \begin{pmatrix}1&2\\3&4\end{pmatrix}$ and $B = \begin{pmatrix}0&1\\1&1\end{pmatrix}$. Inverting the $6\times6$ matrix $D$ gives the top-right $2\times2$ block $\begin{pmatrix}2&3\\4&7\end{pmatrix}$, and indeed $AB = \begin{pmatrix}0+2 & 1+2\\ 0+4 & 3+4\end{pmatrix}$. ✓

**Example 3: the Schur-complement formula on an SPD $2\times2$.** Take $A = \begin{pmatrix}4&2\\2&3\end{pmatrix}$, so $B = 4$, $C = 2$, $D = 3$.
- $S = 3 - 2\cdot\tfrac14\cdot 2 = 2$.
- Top-left: $\tfrac14 + \tfrac14\cdot2\cdot\tfrac12\cdot2\cdot\tfrac14 = \tfrac38$.
- Off-diagonal: $-\tfrac14\cdot 2\cdot \tfrac12 = -\tfrac14$.
- Bottom-right: $\tfrac12$.

The $2\times2$ formula agrees: $\frac{1}{8}\begin{pmatrix}3&-2\\-2&4\end{pmatrix}$. ✓

## Complexity
Θ(n³) with LUP; `Θ(M(n))` asymptotically.

- **Via LUP.** The factorisation costs about $n^3/3$ multiply–adds, and the $n$ solves cost about $n^2$ each, so about $\tfrac43 n^3$ in total (fewer if you skip the leading zeros of each $e_j$). This is roughly 3–4 times the work of solving a single system.
- **Space.** $\Theta(n^2)$.
- **Asymptotically.** $I(n) = \Theta(M(n))$. Any speed-up for multiplication (Strassen's $n^{\lg 7}$, or better) transfers to inversion, and vice versa.

## When to use it
Computing covariance inverses, 3-D graphics transforms, small system identification. For large systems, prefer factorisations and solves. The condition number `‖A‖‖A⁻¹‖` indicates how errors are amplified.

Rule of thumb: with condition number $\kappa(A) = \lVert A\rVert\lVert A^{-1}\rVert$, expect to lose about $\log_{10}\kappa$ decimal digits of accuracy. If you only need $A^{-1}b$ or $A^{-1}B$, call the solver instead. Forming $A^{-1}$ costs more and is less accurate, and the inverse of a sparse or banded matrix is usually dense.

## In this implementation
`invert` factors once and solves for each unit vector; tests verify `‖AA⁻¹ − I‖` and `‖A⁻¹A − I‖` on random matrices, and that a singular matrix returns `None`.

The Python mirror has its own private LUP routines (`_lup_decomposition` with pivot threshold `1e-12`, and `_lup_solve`). `identity_error` reports the max-norm of $AB - I$.

## Exam traps
- Order reverses: $(AB)^{-1} = B^{-1}A^{-1}$.
- "Inversion is as hard as multiplication" needs **both** reductions, and each needs a regularity assumption on the running-time function.
- The divide-and-conquer inversion is applied to $A^TA$ (SPD), not to $A$. Leading blocks of a general matrix may be singular.
- To solve $Ax = b$, do **not** compute $A^{-1}$. One LUP plus one solve costs about $n^3/3$ multiply–adds against about $\tfrac43 n^3$ for the inverse (≈4× cheaper), and it is more accurate.
- A matrix with a zero pivot in plain elimination may still be invertible. Pivoting decides this, not the first pivot.

## Practice problems
1. Invert $A = \begin{pmatrix}2&1\\5&3\end{pmatrix}$ using LUP, and check with the $2\times2$ formula.
   **Solution.** The pivot is 5, in row 1, so $\pi = [1,0]$, $l_{10} = 2/5$, and $U = \begin{pmatrix}5&3\\0&-\frac15\end{pmatrix}$.
   - Column 0: $Pe_0 = (0,1)$ gives $y = (0,1)$, so $x_1 = 1/(-\tfrac15) = -5$ and $x_0 = (0 - 3(-5))/5 = 3$.
   - Column 1: $Pe_1 = (1,0)$ gives $y = (1, -\tfrac25)$, so $x_1 = 2$ and $x_0 = (1-6)/5 = -1$.

   So $A^{-1} = \begin{pmatrix}3&-1\\-5&2\end{pmatrix}$. The formula agrees: $\det A = 6 - 5 = 1$, giving $\begin{pmatrix}3&-1\\-5&2\end{pmatrix}$. ✓
2. Suppose someone inverts $n\times n$ matrices in $O(n^2\lg n)$ time. What does that imply for multiplication?
   **Solution.** By the $3n\times3n$ construction, $M(n) = O(I(3n)) = O((3n)^2\lg(3n)) = O(n^2\lg n)$. The regularity condition holds for this function.
3. Prove $(AB)^{-1} = B^{-1}A^{-1}$ for invertible $A, B$.
   **Solution.** $(AB)(B^{-1}A^{-1}) = A(BB^{-1})A^{-1} = AA^{-1} = I$, and similarly $(B^{-1}A^{-1})(AB) = I$. Inverses are unique, so the claim follows.
4. Derive the recurrence for the SPD block inversion if each level uses 2 recursive inversions and 4 multiplications of size $n/2$, with Strassen ($M(n) = \Theta(n^{\lg 7})$). Solve it.
   **Solution.** $I(n) = 2I(n/2) + 4\,\Theta((n/2)^{\lg 7}) + \Theta(n^2) = 2I(n/2) + \Theta(n^{\lg 7})$. Since $\lg 7 \approx 2.81 > \log_2 2 = 1$ and the regularity condition holds ($2\,(n/2)^{\lg 7} = \tfrac27 n^{\lg 7}$), master-theorem case 3 gives $I(n) = \Theta(n^{\lg 7})$.
5. Why does $A^{-1} = (A^TA)^{-1}A^T$ hold, and why is $A^TA$ SPD when $A$ is nonsingular?
   **Solution.** $(A^TA)^{-1}A^T A = I$, so $(A^TA)^{-1}A^T$ is a left inverse of $A$. For a square matrix, a left inverse is the inverse. $A^TA$ is symmetric. For $x \ne 0$, $x^TA^TAx = \lVert Ax\rVert^2 > 0$, because $Ax \ne 0$ when $A$ is nonsingular.
