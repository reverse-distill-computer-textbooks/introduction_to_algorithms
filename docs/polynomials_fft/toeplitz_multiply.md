# Toeplitz Matrix-Vector Product

## What it is
A **Toeplitz matrix** `T = (t_{i−j})` is constant along every diagonal:

```
| a  b  c |
| d  a  b |
| e  d  a |
```
It is described by just `2n − 1` numbers instead of `n²`. Toeplitz matrices model linear time-invariant filters, autocorrelation, and many structured systems. Problem 30-2 asks for an `O(n lg n)` matrix-vector product — faster than the generic `Θ(n²)`.

**Definition and indexing.** An $n \times n$ matrix $T$ is Toeplitz if $T_{ij} = T_{i+1,j+1}$ whenever both are defined, i.e. $T_{ij}$ depends only on $i - j \in \{-(n-1), \dots, n-1\}$. To store it in an ordinary array we shift the index by $n - 1$:
$$T_{ij} = t_{\,i-j+n-1}, \qquad t = (t_0, t_1, \dots, t_{2n-2}).$$
So $t_0 = T_{0,n-1}$ is the top-right corner, $t_{n-1}$ is the main diagonal, and $t_{2n-2} = T_{n-1,0}$ is the bottom-left corner. In the $3\times3$ picture above, $t = (c, b, a, d, e)$.

**Problem.** Given $t$ (length $2n - 1$) and $x$ (length $n$), compute $y = Tx$, i.e. $y_i = \sum_{j=0}^{n-1} t_{i-j+n-1}\,x_j$ for $0 \le i < n$.

## How it works
Matrix-vector multiplication is a **convolution** in disguise. Let `t(z) = Σ t_k z^k` (the `2n − 1` diagonal entries listed from the top-right corner to the bottom-left corner, as defined above) and `x(z) = Σ x_j z^j`. Then

`y_i = Σ_j t_{i−j+n−1} x_j` is the coefficient of `z^{i+n−1}` in `t(z)·x(z)`.

So compute the product with the [FFT-based polynomial multiplication](#/polynomial_multiplication) (here exactly, with the [number-theoretic transform](#/number_theoretic_transform)) and read off coefficients `n−1 … 2n−2`. Circulant matrices are a special case, diagonalised directly by the DFT.

```mermaid
flowchart LR
  T["diagonals t₀…t₂ₙ₋₂"] --> M["t(z) · x(z) via FFT"] --> S["keep coefficients n−1 … 2n−2"] --> Y["y = T x"]
```

**Why the coefficients line up.** The product $c(z) = t(z)x(z)$ has coefficients $c_m = \sum_j t_{m-j}\,x_j$ (terms with $m - j$ outside $0..2n-2$ are zero). Put $m = i + n - 1$: $c_{i+n-1} = \sum_j t_{i+n-1-j}\,x_j = y_i$. Moreover, for $0 \le i < n$ and $0 \le j < n$ the index $i + n - 1 - j$ lies in $[i, i + n - 1] \subseteq [0, 2n-2]$, so no term of $y_i$ is missing: the middle $n$ coefficients of $c$ are exactly $Tx$. The other coefficients ($c_0..c_{n-2}$ and $c_{2n-1}..c_{3n-3}$) are partial sums that we discard.

```text
TOEPLITZ-MULTIPLY(t, x)          // len(t) = 2n - 1, len(x) = n
  c = POLY-MULTIPLY(t, x)        // FFT or NTT, length 3n - 2
  return (c[n-1], c[n], ..., c[2n-2])
```

### Circulant matrices
A **circulant** matrix is the Toeplitz matrix whose diagonals wrap around: $C_{ij} = c_{(i-j) \bmod n}$, determined by its first column $c$. Then $(Cx)_i = \sum_j c_{(i-j) \bmod n}\,x_j$ is the **cyclic** convolution of $c$ and $x$, so
$$Cx = \mathrm{DFT}_n^{-1}\big(\mathrm{DFT}_n(c)\cdot\mathrm{DFT}_n(x)\big)$$
with no padding at all. Equivalently, the columns of the DFT matrix are eigenvectors of every circulant, and its eigenvalues are the entries of $\mathrm{DFT}_n(c)$ (column $k$ goes with entry $(n-k) \bmod n$ under the $e^{+2\pi i/n}$ convention). An $n\times n$ Toeplitz matrix embeds in a $2n \times 2n$ circulant, which gives a second $O(n \lg n)$ method (companion material).

## Worked example
The implementation's demo uses $t = (5, 4, 1, 2, 3)$ and $x = (1, 10, 100)$, $n = 3$. With $T_{ij} = t_{i-j+2}$:

```text
T = | t2 t1 t0 |   | 1 4 5 |
    | t3 t2 t1 | = | 2 1 4 |
    | t4 t3 t2 |   | 3 2 1 |

direct:  y0 = 1*1 + 4*10 + 5*100 = 541
         y1 = 2*1 + 1*10 + 4*100 = 412
         y2 = 3*1 + 2*10 + 1*100 = 123

polynomial route: (5 + 4z + z^2 + 2z^3 + 3z^4)(1 + 10z + 100z^2)
  c0 = 5
  c1 = 4 + 50                 = 54
  c2 = 1 + 40 + 500           = 541   <- y0
  c3 = 2 + 10 + 400           = 412   <- y1
  c4 = 3 + 20 + 100           = 123   <- y2
  c5 = 30 + 200               = 230
  c6 = 300
```

Coefficients $n-1 = 2$ through $2n - 2 = 4$ give $y = (541, 412, 123)$ ✓.

## Worked example: circulant
First column $c = (1, 2, 3)$, so $C = \begin{pmatrix}1&3&2\\2&1&3\\3&2&1\end{pmatrix}$, and $x = (1, 0, 2)$.

```text
direct:          Cx = (1 + 0 + 4, 2 + 0 + 6, 3 + 0 + 2) = (5, 8, 5)
cyclic conv:     y_i = sum_j c[(i-j) mod 3] * x_j
  y0 = c0 x0 + c2 x1 + c1 x2 = 1 + 0 + 4 = 5
  y1 = c1 x0 + c0 x1 + c2 x2 = 2 + 0 + 6 = 8
  y2 = c2 x0 + c1 x1 + c0 x2 = 3 + 0 + 2 = 5
```

Both give $(5, 8, 5)$ ✓; with $n$ a power of two this would be one length-$n$ FFT multiplication without padding.

## Correctness
The coefficient identity above shows $c_{i+n-1} = y_i$ for every $i$; correctness of the fast product then follows from correctness of FFT/NTT polynomial multiplication (with padding to length $\ge 3n - 2$, so no wraparound touches the middle coefficients). With the NTT, results are exact mod $p$; they equal the integer answer when all true values lie in $[0, p)$.

## Complexity
`Θ(n lg n)` time versus `Θ(n²)` for the straightforward product.

The polynomial product has $(2n - 1) + n - 1 = 3n - 2$ coefficients, so the transform length is the next power of two $\ge 3n - 2$ (at most $6n$): three transforms of that length, $\Theta(n \lg n)$, plus $\Theta(n)$ for pointwise products and extraction. Storage is $\Theta(n)$ for $t$, $x$ and the transforms, versus $\Theta(n^2)$ to store a general matrix.

## When to use it
Signal-processing filters and autocorrelation, fast solvers for Toeplitz systems (Levinson–Durbin, preconditioned conjugate gradients with circulant preconditioners), and pattern matching by correlation.

A finite impulse response filter applied to a block of samples is a Toeplitz product; so is multiplying by a polynomial truncated to its first $n$ coefficients (a *lower-triangular* Toeplitz matrix). Solving $Tx = b$ directly is a different problem: Levinson–Durbin takes $\Theta(n^2)$ (versus $\Theta(n^3)$ for [LUP](#/lup_decomposition)), and iterative solvers use the fast product at every step.

## In this implementation
Arithmetic is modulo `998 244 353` through the NTT module. Tests compare the fast product with the `O(n²)` definition on 100 random matrices with full-range entries and check that a single `1` on the main diagonal gives the identity; the demo verifies `n = 2000`.

`toeplitz_multiply(t, x)` asserts `len(t) == 2n - 1`, calls the NTT multiplication and returns coefficients `n-1 … 2n-2`; `toeplitz_multiply_naive` evaluates $\sum_j t_{i+n-1-j}x_j$ directly. Note that with this indexing the demo's $t = (5, 4, 1, 2, 3)$ is the matrix shown in the worked example, $\begin{pmatrix}1&4&5\\2&1&4\\3&2&1\end{pmatrix}$; the demo's printed label shows its transpose, but both computed results agree with each other and with the hand calculation $(541, 412, 123)$.

## Exam traps
- Reading the wrong coefficients: the answer is the middle block $c_{n-1}, \dots, c_{2n-2}$, not $c_0, \dots, c_{n-1}$.
- Listing the diagonals in the wrong direction (getting $T^{\mathsf T}$ instead of $T$); check one entry, e.g. that $t_{2n-2}$ is the bottom-left corner.
- Padding only to $2n$: the product has $3n - 2$ coefficients; wraparound from a too-short cyclic transform corrupts the middle block.
- Treating a Toeplitz matrix as circulant: the direct length-$n$ DFT diagonalisation works only when the diagonals wrap around.

## Practice problems
1. Write the vector $t$ for $T = \begin{pmatrix}2&-1&0\\3&2&-1\\1&3&2\end{pmatrix}$ and compute $T(1,1,1)^{\mathsf T}$ by the polynomial method.
   **Solution.** $t_0 = T_{02} = 0$, $t_1 = T_{01} = -1$, $t_2 = 2$, $t_3 = T_{10} = 3$, $t_4 = T_{20} = 1$, so $t = (0, -1, 2, 3, 1)$. Multiplying by $1 + z + z^2$: $c = (0, -1, 1, 4, 6, 4, 1)$. The middle block $c_2, c_3, c_4 = (1, 4, 6)$. Direct check: $(2 - 1 + 0, 3 + 2 - 1, 1 + 3 + 2) = (1, 4, 6)$ ✓.
2. What transform length does a radix-2 FFT need for a $1000 \times 1000$ Toeplitz product, and roughly how many butterflies per transform?
   **Solution.** $3n - 2 = 2998$ coefficients, next power of two $4096$. One transform has $(4096/2)\cdot 12 = 24\,576$ butterflies; three transforms about $74\,000$, versus $10^6$ multiplications for the direct product.
3. Show that multiplying the lower-triangular Toeplitz matrix with first column $(a_0, \dots, a_{n-1})$ by $x$ gives the first $n$ coefficients of $a(z)x(z)$.
   **Solution.** Its entries are $L_{ij} = a_{i-j}$ for $i \ge j$ and 0 above the diagonal, so $(Lx)_i = \sum_{j \le i} a_{i-j}x_j$, which is exactly the coefficient of $z^i$ in $a(z)x(z)$ for $i < n$. So $Lx = a(z)x(z) \bmod z^n$.
4. Using the DFT, find the eigenvalues of the circulant with first column $(2, 1, 0, 1)$.
   **Solution.** They are $\mathrm{DFT}_4(2, 1, 0, 1)$: $C(z) = 2 + z + z^3$ at $1, i, -1, -i$ gives $4$, $2 + i - i = 2$, $2 - 1 - 1 = 0$, $2 - i + i = 2$. Eigenvalues $4, 2, 0, 2$ (so this matrix is singular).
