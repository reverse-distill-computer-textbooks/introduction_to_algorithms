# Tridiagonal Systems (Thomas Algorithm)

## What it is
A **tridiagonal** matrix has non-zero entries only on the main diagonal and the diagonals directly above and below it. Such matrices appear whenever neighbours interact along a line: second-difference approximations of derivatives, cubic-spline interpolation, birth–death Markov chains. The exercises on LU decomposition in Chapter 28 point out that the LU factors of a tridiagonal matrix are **bidiagonal** — the band structure survives — so a system can be solved in **linear time** instead of the cubic time of general [LUP decomposition](#/lup_decomposition).

**Notation.** Row $i$ of the system reads
$$a_i x_{i-1} + b_i x_i + c_i x_{i+1} = d_i \qquad (0 \le i < n),$$
with $a_0 = 0$ and $c_{n-1} = 0$. The vectors are: $a$ the sub-diagonal, $b$ the diagonal, $c$ the super-diagonal, $d$ the right-hand side. Only these $4n$ numbers are stored, never the $n^2$ matrix.

**Strict diagonal dominance (by rows):** $|b_i| > |a_i| + |c_i|$ for every $i$.

## How it works
Gaussian elimination only has to remove the single sub-diagonal entry in each column (**forward elimination**), updating the modified super-diagonal `c'ᵢ = cᵢ / (bᵢ − aᵢ c'ᵢ₋₁)` and right-hand side `d'ᵢ = (dᵢ − aᵢ d'ᵢ₋₁) / (bᵢ − aᵢ c'ᵢ₋₁)`; then **back substitution** `xᵢ = d'ᵢ − c'ᵢ xᵢ₊₁`. This is the *Thomas algorithm*. It is stable without pivoting if the matrix is diagonally dominant or symmetric positive definite (compare [Cholesky](#/cholesky)).

```mermaid
flowchart LR
  M["tridiagonal A, rhs d"] --> F["forward sweep: i = 1 … n−1"] --> B["backward sweep: i = n−2 … 0"] --> X["x"]
```

### Pseudocode
```text
THOMAS(a, b, c, d)                     // arrays of length n; a[0], c[n-1] unused
  c'[0] = c[0] / b[0];  d'[0] = d[0] / b[0]
  for i = 1 to n-1
      m = b[i] - a[i]·c'[i-1]          // the i-th pivot (normalised elimination)
      if m == 0: error "zero pivot"
      c'[i] = c[i] / m                 // (not needed for i = n-1)
      d'[i] = (d[i] - a[i]·d'[i-1]) / m
  x[n-1] = d'[n-1]
  for i = n-2 downto 0
      x[i] = d'[i] - c'[i]·x[i+1]
  return x
```

### The same thing as an LU factorisation
For a tridiagonal $A$, plain elimination produces $A = LU$ with a unit **lower bidiagonal** $L$ (sub-diagonal entries $\ell_i$) and an **upper bidiagonal** $U$ (diagonal $u_i$, super-diagonal equal to the original $c_i$):
$$u_0 = b_0,\qquad \ell_i = a_i/u_{i-1},\qquad u_i = b_i - \ell_i c_{i-1}.$$
Thomas is this factorisation with each row divided by its pivot: $c'_i = c_i/u_i$ and $m_i = u_i$. There is **no fill-in**. Eliminating $a_i$ uses only row $i-1$, which has nonzeros only in columns $i-1$ and $i$, so row $i$ gains nothing outside the band.

## Correctness
**Invariant (forward sweep).** After processing row $i$, rows $0..i$ have been replaced by equivalent equations of the form
$$x_j + c'_j\,x_{j+1} = d'_j \qquad (j \le i).$$
- *Initialization*: divide row 0 by $b_0$.
- *Maintenance*: subtract $a_i$ times the new row $i-1$ from row $i$. This cancels $x_{i-1}$ and leaves $(b_i - a_ic'_{i-1})x_i + c_ix_{i+1} = d_i - a_id'_{i-1}$. Then divide by the pivot $m$.
- *Termination*: the system is unit upper bidiagonal, so back substitution from $x_{n-1} = d'_{n-1}$ solves it exactly.

**Why diagonal dominance guarantees nonzero pivots.** Claim: $|c'_i| < 1$ for all $i$.
- Base case: $|c'_0| = |c_0|/|b_0| < 1$.
- Inductive step: if $|c'_{i-1}| < 1$, then $|m| = |b_i - a_ic'_{i-1}| \ge |b_i| - |a_i| > |c_i| \ge 0$. So $m \ne 0$ and $|c'_i| = |c_i|/|m| < 1$.

The bound $|c'_i| < 1$ also stops errors from growing in the back sweep. SPD tridiagonal matrices are safe for the reason given in [Cholesky](#/cholesky): every pivot is positive.

## Worked examples
**Example 1.** Take $n = 4$, $a_i = c_i = -1$, $b_i = 2$, and $d = (1,1,1,1)$. This is the discrete Poisson matrix, which is weakly dominant and SPD.

```text
i=0: c'0 = −1/2                 d'0 = 1/2
i=1: m = 2 − (−1)(−1/2) = 3/2   c'1 = −2/3   d'1 = (1 + 1/2)/(3/2) = 1
i=2: m = 2 − (−1)(−2/3) = 4/3   c'2 = −3/4   d'2 = (1 + 1)/(4/3)   = 3/2
i=3: m = 2 − (−1)(−3/4) = 5/4                d'3 = (1 + 3/2)/(5/4) = 2
back: x3 = 2, x2 = 3/2 + (3/4)·2 = 3, x1 = 1 + (2/3)·3 = 3, x0 = 1/2 + (1/2)·3 = 2
```
So $x = (2,3,3,2)$, matching the closed form $x_i = i(n+1-i)/2$ (1-indexed) used by the tests. Check row 1: $-2 + 6 - 3 = 1$. ✓ The product of the pivots, $2\cdot\tfrac32\cdot\tfrac43\cdot\tfrac54 = 5 = n+1$, is $\det A$.

**Example 2: no pivoting can fail on a nonsingular matrix.** Take $A = \begin{pmatrix}1&1&0\\1&1&1\\0&1&1\end{pmatrix}$ and $d = (2,3,2)$. The second pivot is $m = 1 - 1\cdot1 = 0$, so THOMAS stops, and the repo returns `None`. Yet $\det A = 1(1-1) - 1(1-0) = -1 \ne 0$, and $x = (1,1,1)$ solves the system. The matrix is not diagonally dominant ($|b_1| = 1 < |a_1| + |c_1| = 2$). Such systems need row exchanges, as in [LUP](#/lup_decomposition).

## Complexity
`Θ(n)` time and `Θ(n)` space (about `8n` flops), versus `Θ(n³)` for a dense solve.

Per row, the forward sweep does about 6 flops: 2 multiplies, 2 subtractions, 2 divisions. The back sweep does 2. That gives about $8n$. Multiplying by the reciprocal of $m$ reduces the divisions to 1 per row.

Space is the 4 input arrays plus 2 work arrays. For $n = 10^6$ that is about 48 MB in doubles. A dense $n\times n$ matrix would need $8\times10^{12}$ bytes (8 TB).

## When to use it
Implicit time-stepping for the heat equation, spline construction, banded least-squares (a block variant handles banded matrices), and any chain-structured linear system.

Variants and extensions:
- **Several right-hand sides:** keep the $c'$ and pivot arrays (the factorisation) and redo only the $d'$ and back sweeps, at $\Theta(n)$ each.
- **General band of width $p$:** the same no-fill argument gives $\Theta(np^2)$.
- The [natural cubic spline](#/cubic_splines) system is symmetric and strictly diagonally dominant, so Thomas is always safe there.

## In this implementation
Zero pivots are reported with `None`. Tests compare with the dense LUP solver on 200 random diagonally dominant systems, verify the closed form `xᵢ = i(n+1−i)/2` for `tridiag(−1, 2, −1)` with `n = 50`, and detect a singular system. The demo solves a 200 000-unknown system instantly.

The Python signature is `solve_tridiagonal(sub, diag, sup, rhs)`. Here `sub` and `sup` have length $n-1$, and `sub[i-1]` is the entry $A_{i,i-1}$. A pivot with $|m| < 10^{-14}$ counts as zero.

## Exam traps
- Thomas does **no pivoting**. It is guaranteed only for diagonally dominant or SPD matrices; Example 2 fails while nonsingular.
- Off-by-one indexing: decide whether $a_i$ multiplies $x_{i-1}$ in row $i$ (as here) or is stored at index $i-1$ (as in the repo's `sub`).
- The back sweep runs from $n-2$ down to $0$, after setting $x_{n-1} = d'_{n-1}$.
- Converting to dense and calling LUP gives the right answer but costs $\Theta(n^3)$ time and $\Theta(n^2)$ memory.

## Practice problems
1. Solve $\begin{pmatrix}2&1&0\\1&2&1\\0&1&2\end{pmatrix}x = (3,4,3)$ with THOMAS.
   **Solution.** $c'_0 = \tfrac12$ and $d'_0 = \tfrac32$. Then $m_1 = 2 - \tfrac12 = \tfrac32$, giving $c'_1 = \tfrac23$ and $d'_1 = (4 - \tfrac32)/\tfrac32 = \tfrac53$. Then $m_2 = 2 - \tfrac23 = \tfrac43$, giving $d'_2 = (3 - \tfrac53)/\tfrac43 = 1$. Back: $x_2 = 1$, $x_1 = \tfrac53 - \tfrac23 = 1$, $x_0 = \tfrac32 - \tfrac12 = 1$. So $x = (1,1,1)$.
2. Show that the pivots $m_i$ satisfy $\det A = \prod_i m_i$ (with $m_0 = b_0$), and use this to find $\det$ of the $n\times n$ matrix $\operatorname{tridiag}(-1,2,-1)$.
   **Solution.** The pivots are the diagonal of $U$ in $A = LU$, and $\det L = 1$, so $\det A = \prod u_i$. For the Poisson matrix, induction shows $m_i = (i+2)/(i+1)$: $m_0 = 2$, and $m_i = 2 - 1/m_{i-1} = 2 - (i)/(i+1) = (i+2)/(i+1)$. The product telescopes to $n+1$.
3. Prove that row strict diagonal dominance implies every pivot satisfies $|m_i| > |c_i|$.
   **Solution.** This is the induction in the Correctness section. With $|c'_{i-1}| < 1$, the reverse triangle inequality gives $|m_i| \ge |b_i| - |a_i||c'_{i-1}| \ge |b_i| - |a_i| > |c_i|$.
4. How many floating-point operations does THOMAS need for $n = 10^6$, and how does that compare with dense LUP?
   **Solution.** About $8n = 8\times10^6$ flops. Dense LUP needs about $\tfrac23 n^3 \approx 6.7\times10^{17}$, which is more than $10^{10}$ times as many.
5. You must solve $Ax = d^{(k)}$ for 1000 right-hand sides with the same tridiagonal $A$. What should you precompute, and what is the total cost?
   **Solution.** Precompute the pivots $m_i$ and the $c'_i$ once, at $\Theta(n)$. Each right-hand side then needs only the $d'$ forward sweep and the back sweep, at $\Theta(n)$ each. The total is $\Theta(1000\,n)$.
