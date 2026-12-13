# Polynomial Evaluation & Lagrange Interpolation

## What it is
Section 30.1 introduces the two representations of a polynomial and the operations that convert between them. **Evaluation** (coefficients → point values) uses [Horner's rule](#/horner) in `Θ(n)` per point. **Interpolation** (point values → coefficients) is solved for arbitrary points by **Lagrange's formula**.

**Definitions.**
- $A(x) = \sum_{j=0}^{n-1} a_j x^j$ has **degree-bound** $n$ (its degree is at most $n - 1$; a polynomial of degree-bound $n$ also has degree-bound $n+1, n+2, \dots$).
- A **point-value representation** of $A$ is a set of $n$ pairs $\{(x_0, y_0), \dots, (x_{n-1}, y_{n-1})\}$ with distinct $x_k$ and $y_k = A(x_k)$.
- **Evaluation:** coefficients → point values. **Interpolation:** point values → coefficients.

## How it works
Theorem 30.1: for any `n` point-value pairs `(x₀,y₀),…,(x_{n−1},y_{n−1})` with distinct `xₖ` there is a *unique* polynomial of degree-bound `n` through them (the Vandermonde matrix is non-singular). Lagrange's formula writes it explicitly:

`A(x) = Σₖ yₖ · Π_{j≠k} (x − xⱼ)/(xₖ − xⱼ)`

Each product is 1 at `xₖ` and 0 at all other sample points. Building the coefficients by expanding each of the `n` basis polynomials separately costs `Θ(n²)` per basis polynomial, `Θ(n³)` in total; organising the work better (for example with Newton's divided differences below) brings interpolation down to `Θ(n²)`.

```mermaid
flowchart LR
  C["coefficients"] -->|"evaluation Θ(n²) for n points<br/>(FFT: Θ(n lg n) at roots of unity)"| V["point values"]
  V -->|"Lagrange interpolation Θ(n²)<br/>(inverse FFT: Θ(n lg n))"| C
```

### Evaluation: Horner's rule
Rewrite $A(x) = a_0 + x\big(a_1 + x(a_2 + \dots + x(a_{n-2} + x\,a_{n-1})\dots)\big)$ and evaluate from the inside out:

```text
HORNER(a, x)                 // a = (a_0, ..., a_{n-1})
  acc = 0
  for j = n-1 downto 0:
      acc = acc * x + a[j]
  return acc                 // n multiplications and n additions
```

Invariant: after processing $a_j$, $acc = \sum_{i=j}^{n-1} a_i x^{i-j}$; at $j = 0$ this is $A(x)$. Example, $A(x) = 2 - 3x + x^3$ at $x = 2$, coefficients from the top $(1, 0, -3, 2)$: $acc = 1 \to 1\cdot2 + 0 = 2 \to 2\cdot2 - 3 = 1 \to 1\cdot2 + 2 = 4$, so $A(2) = 4$.

### Uniqueness (why interpolation is well defined)
The conditions $A(x_k) = y_k$ form the linear system $V a = y$ with the **Vandermonde matrix** $V_{kj} = x_k^{\,j}$. Its determinant is $\prod_{0 \le j < k \le n-1}(x_k - x_j)$, which is non-zero exactly when the $x_k$ are distinct, so there is exactly one solution $a$. A second proof: if $A$ and $B$ both have degree-bound $n$ and agree at $n$ distinct points, then $A - B$ has degree at most $n - 1$ and $n$ roots, so $A - B = 0$.

Solving $Va = y$ by [LU decomposition](#/lup_decomposition) costs $\Theta(n^3)$; the formulas below exploit the structure of $V$.

### Lagrange's formula
The **Lagrange basis polynomials** are
$$L_k(x) = \prod_{j \ne k}\frac{x - x_j}{x_k - x_j}, \qquad L_k(x_i) = \begin{cases}1 & i = k\\ 0 & i \ne k,\end{cases}$$
each of degree exactly $n - 1$. Hence $A(x) = \sum_k y_k L_k(x)$ has degree-bound $n$ and passes through all the points; by uniqueness it is *the* interpolating polynomial.

### Newton's divided differences (companion material, $\Theta(n^2)$)
Define $f[x_i] = y_i$ and
$$f[x_i, \dots, x_{i+k}] = \frac{f[x_{i+1}, \dots, x_{i+k}] - f[x_i, \dots, x_{i+k-1}]}{x_{i+k} - x_i}.$$
Then $A(x) = \sum_{k=0}^{n-1} f[x_0, \dots, x_k]\prod_{j<k}(x - x_j)$ (Newton form). The triangular table has $n(n-1)/2$ entries, each $O(1)$, and the Newton form is converted to coefficients Horner-style — start with $p = f[x_0..x_{n-1}]$, then for $k = n-2$ down to 0 set $p \leftarrow p\cdot(x - x_k) + f[x_0..x_k]$, each step $O(n)$ — for $\Theta(n^2)$ total. Adding one more point adds one row to the table and one term to the sum.

## Worked example: Lagrange
Find the polynomial of degree-bound 3 through $(0, 1), (1, 3), (2, 7)$.

```text
L0(x) = (x-1)(x-2) / ((0-1)(0-2)) = (x^2 - 3x + 2) / 2
L1(x) = (x-0)(x-2) / ((1-0)(1-2)) = -(x^2 - 2x)
L2(x) = (x-0)(x-1) / ((2-0)(2-1)) = (x^2 - x) / 2

A(x) = 1*L0 + 3*L1 + 7*L2
  x^2: 1/2 - 3 + 7/2      = 1
  x^1: -3/2 + 6 - 7/2     = 1
  x^0: 1                  = 1
A(x) = x^2 + x + 1
```

Check: $A(0) = 1$, $A(1) = 3$, $A(2) = 7$ ✓.

## Worked example: Newton
Recover $P(x) = 2 - 3x + x^3$ from its values at $x = -2, -1, 0, 1$, namely $y = (0, 4, 2, 0)$.

```text
x     f[.]   1st         2nd              3rd
-2    0
             (4-0)/1 = 4
-1    4                  (-2-4)/2 = -3
             (2-4)/1 = -2                 (0-(-3))/3 = 1
 0    2                  (-2-(-2))/2 = 0
             (0-2)/1 = -2
 1    0

A(x) = 0 + 4(x+2) - 3(x+2)(x+1) + 1(x+2)(x+1)x
     = (4x + 8) - (3x^2 + 9x + 6) + (x^3 + 3x^2 + 2x)
     = x^3 - 3x + 2
```

This matches $P$ ✓ — four samples determine a cubic.

## Complexity
Evaluation of `n` points: `Θ(n²)` by Horner; interpolation: `Θ(n²)`. The [FFT](#/fft_recursive) improves both to `Θ(n lg n)` *only* for the special points = roots of unity.

| Task | Method | Cost |
|---|---|---|
| Evaluate at one point | Horner | $\Theta(n)$ |
| Evaluate at $n$ arbitrary points | Horner each | $\Theta(n^2)$ |
| | [subproduct tree](#/multipoint_eval_derivatives) | $O(n \lg^2 n)$ |
| Interpolate $n$ arbitrary points | Gaussian elimination on $V$ | $\Theta(n^3)$ |
| | Lagrange, each basis expanded separately | $\Theta(n^3)$ |
| | Newton divided differences, or Lagrange organised well | $\Theta(n^2)$ |
| Evaluate / interpolate at the $n$-th roots of unity | [FFT](#/fft_recursive) / inverse FFT | $\Theta(n \lg n)$ |

## When to use it
Secret sharing (Shamir), error-correcting codes (Reed–Solomon), curve fitting through exact data (beware Runge's phenomenon at high degree), numerical differentiation and quadrature formulas.

Over a finite field (secret sharing, codes) everything is exact. Over the reals, high-degree interpolation at equally spaced points oscillates wildly near the ends (Runge's phenomenon) and the Vandermonde system is badly conditioned; use Chebyshev points, piecewise polynomials ([cubic splines](#/cubic_splines)) or [least squares](#/least_squares) instead.

## In this implementation
Floating-point coefficients, building each basis polynomial incrementally; round-trip tests recover random polynomials up to degree 7.

Reading the Python mirror: `interpolate` multiplies the basis polynomial by $(x - x_j)$ one factor at a time ($O(n)$ per factor) for each of the $n$ basis polynomials, so it performs $\Theta(n^3)$ arithmetic operations — fine for the small degrees it is used on. `evaluate` is Horner's rule and `evaluate_many` applies it to each point ($\Theta(nm)$ for $m$ points). The demo samples $2 - 3x + x^3$ at $-2, \dots, 2$, getting $(0, 4, 2, 0, 4)$, and recovers the coefficients from the first four samples.

## Exam traps
- Forgetting that the $x_k$ must be distinct (the Vandermonde determinant vanishes otherwise, and $L_k$ divides by zero).
- "Degree-bound $n$" means degree at most $n - 1$; $n$ points determine a polynomial of degree at most $n-1$, possibly less (collinear points give a line).
- Assuming the FFT speeds up interpolation at arbitrary points: it needs the roots of unity.
- Expanding Lagrange naively and calling it $\Theta(n^2)$: separate expansion of all $n$ basis polynomials is $\Theta(n^3)$.
- Horner's loop runs from the highest coefficient down; starting from $a_0$ evaluates the reversed polynomial.

## Practice problems
1. Interpolate the points $(1, 2), (2, 3), (3, 6)$.
   **Solution.** Divided differences: first $3 - 2 = 1$, $6 - 3 = 3$; second $(3 - 1)/(3 - 1) = 1$. Newton form $2 + 1(x - 1) + 1(x-1)(x-2) = 2 + x - 1 + x^2 - 3x + 2 = x^2 - 2x + 3$. Check: $A(1) = 2$, $A(2) = 3$, $A(3) = 6$ ✓.
2. (Shamir secret sharing mod 11.) A secret $s = A(0)$ is hidden in a polynomial of degree 2 over $\mathbb{Z}_{11}$. Shares are $(1, 4), (2, 0), (3, 6)$. Recover $s$.
   **Solution.** $L_1(0) = \frac{(0-2)(0-3)}{(1-2)(1-3)} = \frac{6}{2} = 3$, $L_2(0) = \frac{(0-1)(0-3)}{(2-1)(2-3)} = \frac{3}{-1} = -3$, $L_3(0) = \frac{(0-1)(0-2)}{(3-1)(3-2)} = \frac{2}{2} = 1$. So $s = 4\cdot3 + 0\cdot(-3) + 6\cdot1 = 18 \equiv 7 \pmod{11}$. (Indeed the shares come from $7 + 3x + 5x^2$.)
3. Four points $(0, 1), (1, 3), (2, 5), (3, 7)$ are given. What is the interpolating polynomial of degree-bound 4?
   **Solution.** The first divided differences are all 2 and the higher ones are 0, so $A(x) = 1 + 2x$. Its degree is 1, which is allowed: degree-bound 4 only says degree $\le 3$, and uniqueness says no other polynomial of degree $\le 3$ fits.
4. Prove $\sum_k L_k(x) = 1$ for every $x$.
   **Solution.** $\sum_k L_k$ is the interpolating polynomial of degree-bound $n$ for the data $y_k = 1$ at all $x_k$. The constant polynomial 1 also fits that data, so by uniqueness they are equal.
