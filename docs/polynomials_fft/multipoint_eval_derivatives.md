# All Derivatives & Fast Multipoint Evaluation

## What it is
Three classical applications extending [recursive FFT](#/fft_recursive) and [polynomial multiplication](#/polynomial_multiplication) (CLRS Chapter 30 problems):
1. **Multidimensional 2D FFT (`fft_2d`)**: Separable $M \times N$ transform computed by transforming rows and then columns in $O(MN \lg(MN))$ time.
2. **All Derivatives at a Point (`all_derivatives_at`)**: Evaluate $A(x_0), A'(x_0), \dots, A^{(n-1)}(x_0)$ simultaneously in $O(n \lg n)$ time instead of $O(n^2)$ repeated Horner passes.
3. **Fast Multipoint Evaluation (`multipoint_eval`)**: Evaluate degree-$n$ polynomial $A(x)$ at $m$ arbitrary points $x_0, \dots, x_{m-1}$ via a binary subproduct tree.

**Precise problems.**
1. *2D DFT.* Given an $M \times N$ array $a_{j_1 j_2}$ ($M, N$ powers of 2), compute
$$y_{k_1 k_2} = \sum_{j_1=0}^{M-1}\sum_{j_2=0}^{N-1} a_{j_1 j_2}\,\omega_M^{j_1k_1}\,\omega_N^{j_2k_2}, \qquad 0 \le k_1 < M,\ 0 \le k_2 < N.$$
2. *All derivatives.* Given the coefficients $a_0, \dots, a_{n-1}$ of $A$ and a point $x_0$, compute $A^{(t)}(x_0)$ for every $t = 0, \dots, n-1$ (higher derivatives are 0).
3. *Multipoint evaluation.* Given $A$ of degree-bound $n$ and $m$ arbitrary points (not necessarily roots of unity), compute $A(x_0), \dots, A(x_{m-1})$.

## How it works
* **All derivatives via convolution**: By Taylor expansion, $A^{(t)}(x_0) = \sum_{j=t}^{n-1} (a_j j!) \cdot \frac{x_0^{j-t}}{(j-t)!}$. Defining $f_j = a_j j!$ and reversed sequence $g_{n-1-k} = x_0^k / k!$, index $t + n - 1$ of the single FFT convolution $f * g$ yields $A^{(t)}(x_0)$ for every $t = 0, \dots, n-1$ at once!
* **Subproduct-tree multipoint eval**: Build a binary tree of monic polynomials $M_{l,r}(x) = \prod_{k=l}^{r-1} (x - x_k)$ bottom-up using `poly_mul_fft`. Then top-down reduce $A \bmod M_{\text{left}}$ and $A \bmod M_{\text{right}}$ recursively until leaves $(x - x_k)$ output $A(x_k) = A(x) \bmod (x - x_k)$.

```mermaid
flowchart TD
  Root["Subproduct tree M_{0..m}(x)"] -->|"A mod M_L"| L["Left half points"]
  Root -->|"A mod M_R"| R["Right half points"]
  L --> LeafL["Leaves: A(x) mod (x - x_k) = A(x_k)"]
```

### 1. The 2D FFT is separable
Group the double sum as
$$y_{k_1k_2} = \sum_{j_1}\omega_M^{j_1k_1}\Big(\sum_{j_2} a_{j_1j_2}\,\omega_N^{j_2k_2}\Big).$$
The inner sum is the 1D DFT of row $j_1$; the outer sum is a 1D DFT down each column of the result. So: FFT every row ($M$ transforms of length $N$), then FFT every column ($N$ transforms of length $M$). The order can be swapped, and the same idea gives a $d$-dimensional DFT by transforming along one axis at a time.

### 2. All derivatives from one convolution
Taylor's theorem around $x_0$ gives $A(x) = \sum_{t} \frac{A^{(t)}(x_0)}{t!}(x - x_0)^t$, and differentiating $x^j$ $t$ times gives $\frac{j!}{(j-t)!}x^{j-t}$. Therefore
$$A^{(t)}(x_0) = \sum_{j=t}^{n-1} a_j\,\frac{j!}{(j-t)!}\,x_0^{\,j-t} = \sum_{j=t}^{n-1} \underbrace{a_j\, j!}_{f_j}\cdot\underbrace{\frac{x_0^{\,j-t}}{(j-t)!}}_{h_{j-t}} .$$
This is a *correlation* (indices $j$ and $j - t$ move together). Reversing $h$ turns it into a convolution: with $g_{n-1-k} = h_k = x_0^k/k!$,
$$(f \otimes g)_{t+n-1} = \sum_j f_j\, g_{t+n-1-j} = \sum_j f_j\, h_{j-t},$$
where terms with $j < t$ vanish because $g$ has no index above $n - 1$. One FFT multiplication of two length-$n$ vectors therefore produces all $n$ derivatives.

### 3. Subproduct tree and remainder tree
Two facts make it work:
- **Remainder theorem:** $A(x) \bmod (x - c) = A(c)$, since $A(x) - A(c)$ is divisible by $x - c$.
- **Remainders pass down:** if $M_{\text{child}}$ divides $M_{\text{parent}}$ then $(A \bmod M_{\text{parent}}) \bmod M_{\text{child}} = A \bmod M_{\text{child}}$, because $A$ and $A \bmod M_{\text{parent}}$ differ by a multiple of $M_{\text{parent}}$, hence of $M_{\text{child}}$.

```text
BUILD(points)                       // subproduct tree
  if one point c: return leaf with poly (x - c)
  split points into halves; L = BUILD(left); R = BUILD(right)
  return node with poly = L.poly * R.poly   (FFT multiplication)

EVAL-DOWN(r, node, out)             // r = A mod (product above), initially A
  r = r mod node.poly
  if node is a leaf: append r (a constant) to out
  else: EVAL-DOWN(r, node.left, out); EVAL-DOWN(r, node.right, out)
```

Each remainder shrinks the degree to below that of the node's polynomial, so the polynomials being divided halve in degree at every level.

## Worked example: all derivatives
$A(x) = 1 + x + x^2$ ($n = 3$) at $x_0 = 2$.

```text
f_j = a_j * j!            = (1*1, 1*1, 1*2)          = (1, 1, 2)
h_k = 2^k / k!            = (1, 2, 4/2)              = (1, 2, 2)
g   = reverse(h)                                     = (2, 2, 1)
f (x) g:  c0 = 1*2                 = 2
          c1 = 1*2 + 1*2           = 4
          c2 = 1*1 + 1*2 + 2*2     = 7     -> t = 0: A(2)   = 7
          c3 = 1*1 + 2*2           = 5     -> t = 1: A'(2)  = 5
          c4 = 2*1                 = 2     -> t = 2: A''(2) = 2
```

Check: $A(2) = 1 + 2 + 4 = 7$, $A'(x) = 1 + 2x$ so $A'(2) = 5$, $A''(x) = 2$ ✓. (Only indices $n-1 \dots 2n-2$ are used.)

## Worked example: multipoint evaluation
$A(x) = x^3 + 2x + 1$ at the points $0, 1, 2, 3$.

```text
subproduct tree:  M01 = x(x-1)     = x^2 - x
                  M23 = (x-2)(x-3) = x^2 - 5x + 6
                  root = M01 * M23 (degree 4 > deg A, so A mod root = A)
left:   x^2 = x (mod x^2 - x)  =>  x^3 = x^2 = x
        A mod M01 = x + 2x + 1 = 3x + 1
        mod x     -> 1   = A(0)
        mod x-1   -> 4   = A(1)
right:  x^2 = 5x - 6 (mod M23)  =>  x^3 = 5x^2 - 6x = 5(5x - 6) - 6x = 19x - 30
        A mod M23 = 19x - 30 + 2x + 1 = 21x - 29
        mod x-2   -> 42 - 29 = 13 = A(2)
        mod x-3   -> 63 - 29 = 34 = A(3)
```

Direct check: $A(0) = 1$, $A(1) = 4$, $A(2) = 8 + 4 + 1 = 13$, $A(3) = 27 + 6 + 1 = 34$ ✓.

## Complexity
* **2D FFT**: $\Theta(MN \lg(MN))$ for power-of-two grid $M \times N$.
* **All derivatives**: $\Theta(n \lg n)$ for a single FFT convolution.
* **Multipoint evaluation**: $O(n \lg^2 n)$ with FFT polynomial division (or $O(n \lg^2 n)$ subproduct construction + remainder tree).

Derivations:
- *2D FFT:* $M \cdot \Theta(N \lg N) + N \cdot \Theta(M \lg M) = \Theta(MN(\lg N + \lg M)) = \Theta(MN \lg(MN))$, i.e. $\Theta(K \lg K)$ for $K = MN$ entries — the same as a 1D FFT of $K$ points.
- *All derivatives:* $\Theta(n)$ to form $f$ and $g$ (factorials and powers incrementally) plus one multiplication of length-$n$ vectors, $\Theta(n \lg n)$. Repeated differentiation and Horner would cost $\Theta(n^2)$.
- *Subproduct tree:* at depth $d$ there are $2^d$ nodes of degree $m/2^d$; multiplying their children costs $O\big(2^d \cdot (m/2^d)\lg(m/2^d)\big) = O(m \lg m)$ per level, and there are $\lg m$ levels: $O(m \lg^2 m)$.
- *Remainder tree:* dividing a polynomial of degree $< 2s$ by one of degree $s$ costs $O(s \lg s)$ with fast division (reverse the polynomials and compute a power-series inverse by Newton iteration, which costs a constant number of multiplications), so each level costs $O(m \lg m)$ and the descent is $O(m \lg^2 m)$. With schoolbook long division the same division costs $\Theta(s^2)$ and the levels cost $m^2/2, m^2/4, \dots$, so the descent is $\Theta(m^2)$ — no better than Horner. (For $\deg A = n > m$, first reduce $A$ modulo the root polynomial.)

## When to use it
Use 2D FFT for image filtering and PDE spectral solvers, Taylor-shift convolution for root-finding/series expansions, and subproduct trees when evaluating high-degree polynomials across many points.

The same subproduct tree also gives fast interpolation at arbitrary points ($O(n \lg^2 n)$), the inverse problem of [Lagrange interpolation](#/lagrange_interpolation). In floating point the subproduct-tree method is numerically fragile for large $n$ (the products $\prod(x - x_k)$ have huge coefficients), so it is mostly used with exact arithmetic, e.g. modulo a prime with the [NTT](#/number_theoretic_transform). The all-derivatives trick has the same caveat: $j!$ grows fast, so use it with moderate $n$ or exact arithmetic.

## In this implementation
`fft_2d`, `all_derivatives_at`, and `multipoint_eval` reuse `fft` from `fft_recursive` and verify exact roundtrips, explicit derivatives vs repeated differentiation, and multipoint values vs Horner's rule.

Details read from the source: `fft_2d` transforms every row and then every column and asserts power-of-two dimensions. `all_derivatives_at` forms $f_j = a_j\,j!$ and the reversed $g$ in floating point and reads entries $t + n - 1$ of `poly_mul_fft(f, g)`. `multipoint_eval` builds the subproduct tree with FFT multiplication but takes remainders with schoolbook long division (`poly_rem`), so as written the descent is quadratic; the $O(n \lg^2 n)$ bound needs fast division. The demo prints the derivatives of $1 - 2x + 3x^2 - x^3 + 2x^4$ at $x = 2$, namely $(33, 62, 90, 90, 48)$, and its values at $-2, \dots, 3$.

## Exam traps
- Computing $\sum_j f_j h_{j-t}$ as a convolution without reversing one sequence: it is a correlation; reverse $g$ and read the shifted indices $t + n - 1$.
- Forgetting the factorials: $A^{(t)}(x_0)$ is $t!$ times the Taylor coefficient, not the coefficient itself.
- Claiming the FFT alone evaluates at arbitrary points; it is the subproduct tree plus fast division that gives $O(n \lg^2 n)$.
- Quoting $O(n \lg^2 n)$ for a remainder tree that uses schoolbook division (that is $\Theta(n^2)$).
- 2D DFT cost: it is $\Theta(K \lg K)$ for $K = MN$ entries, not $\Theta(K^2)$ or $\Theta(MN \lg M \lg N)$.

## Practice problems
1. Compute the 2D DFT of the $2 \times 2$ array $\begin{pmatrix}1 & 2\\ 3 & 4\end{pmatrix}$ (row index $j_1$, column index $j_2$).
   **Solution.** With $\omega_2 = -1$, row transforms: $(1+2, 1-2) = (3, -1)$ and $(3+4, 3-4) = (7, -1)$. Column transforms: $(3+7, 3-7) = (10, -4)$ and $(-1-1, -1+1) = (-2, 0)$. So $y = \begin{pmatrix}10 & -2\\ -4 & 0\end{pmatrix}$. Check $y_{11} = 1 - 2 - 3 + 4 = 0$ ✓.
2. Use the convolution method to compute all derivatives of $A(x) = 3 - x + 2x^2$ at $x_0 = 1$.
   **Solution.** $f = (3\cdot1, -1\cdot1, 2\cdot2) = (3, -1, 4)$; $h = (1, 1, 1/2)$, $g = (1/2, 1, 1)$. Convolution entries 2, 3, 4: $c_2 = 3\cdot1 + (-1)\cdot1 + 4\cdot\tfrac12 = 4$, $c_3 = (-1)\cdot1 + 4\cdot1 = 3$, $c_4 = 4\cdot1 = 4$. So $A(1) = 4$, $A'(1) = 3$, $A''(1) = 4$. Check: $A(1) = 3 - 1 + 2 = 4$, $A' = -1 + 4x \Rightarrow 3$, $A'' = 4$ ✓.
3. Evaluate $A(x) = 2x^3 - x + 5$ at $x = 1$ and $x = -1$ with one remainder by $x^2 - 1$.
   **Solution.** $x^2 \equiv 1$, so $x^3 \equiv x$ and $A \equiv 2x - x + 5 = x + 5$. Then $A(1) = 6$ and $A(-1) = 4$. Check: $2 - 1 + 5 = 6$, $-2 + 1 + 5 = 4$ ✓.
4. An image is $1024 \times 1024$. Compare the operation counts (up to constants) of a direct 2D DFT and the row-column FFT.
   **Solution.** $K = 2^{20}$ entries. Direct: each output sums $K$ terms, $K^2 = 2^{40} \approx 10^{12}$. Row-column FFT: $\Theta(K \lg K) = 2^{20} \cdot 20 \approx 2 \cdot 10^7$, about $5 \cdot 10^4$ times fewer.
5. Why does the remainder tree divide by the *node's* polynomial rather than reduce $A$ directly modulo each $(x - x_k)$?
   **Solution.** Reducing $A$ (degree $n$) directly modulo each linear factor is Horner at each point, $\Theta(nm)$. Passing remainders down means that at depth $d$ only polynomials of degree $< m/2^{d-1}$ are divided, so the total work per level is bounded by a few multiplications of total size $m$, giving $O(m\lg^2 m)$ with fast division.
