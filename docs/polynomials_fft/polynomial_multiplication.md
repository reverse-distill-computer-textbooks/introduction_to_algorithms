# Polynomial Multiplication via FFT

## What it is
Multiplying two polynomials `A(x)·B(x)` of degree `n−1` by the schoolbook method costs `Θ(n²)` coefficient products. The product's coefficient vector is the **convolution** `c_j = Σ_k a_k b_{j−k}`. Chapter 30 shows how the [FFT](#/fft_recursive) reduces it to `Θ(n lg n)`.

**Problem.** Input: coefficient vectors $a = (a_0, \dots, a_{n_a-1})$ and $b = (b_0, \dots, b_{n_b-1})$. Output: $c = a \otimes b$, the vector of length $n_a + n_b - 1$ with
$$c_j = \sum_{k=\max(0,\, j-n_b+1)}^{\min(j,\, n_a-1)} a_k\, b_{j-k}, \qquad 0 \le j \le n_a + n_b - 2,$$
which are exactly the coefficients of $C(x) = A(x)B(x)$. If both inputs have degree-bound $n$, the product has degree-bound $2n - 1$ (degree at most $2n-2$).

**Two representations.**

| Operation | Coefficient form | Point-value form (same $2n$ points) |
|---|---|---|
| Add $A + B$ | $\Theta(n)$ | $\Theta(n)$ |
| Multiply $A \cdot B$ | $\Theta(n^2)$ schoolbook | $\Theta(n)$ pointwise |
| Evaluate at a new point | $\Theta(n)$ by [Horner](#/horner) | $\Theta(n^2)$ via [Lagrange](#/lagrange_interpolation) |

The idea is to get the best of both: convert to point values, multiply pointwise, convert back — and use the FFT so that both conversions cost only $\Theta(n \lg n)$.

## How it works
```mermaid
flowchart LR
  A["coefficients a, b<br/>(pad to 2n, power of two)"] -->|"FFT: Θ(n lg n)"| P["point-value form<br/>A(ωᵏ), B(ωᵏ)"]
  P -->|"pointwise product: Θ(n)"| C["C(ωᵏ) = A(ωᵏ)B(ωᵏ)"]
  C -->|"inverse FFT: Θ(n lg n)"| R["coefficients of C"]
```
Key fact: the product of polynomials of degree-bound `n` has degree-bound `2n−1`, so `2n` sample points are needed — we pad to the next power of two. Point-value multiplication is `Θ(n)` because `C(xₖ) = A(xₖ)B(xₖ)`.

**Big-integer multiplication** is the same thing: an integer is a polynomial evaluated at the base (10 or 2¹⁶…); convolve the digit vectors and propagate carries (the Schönhage–Strassen algorithm uses exact number-theoretic transforms to avoid rounding).

### Pseudocode

```text
FFT-MULTIPLY(a, b)
  L = len(a) + len(b) - 1            // number of product coefficients
  N = smallest power of 2 with N >= L
  pad a and b with zeros to length N
  ya = FFT(a);  yb = FFT(b)          // values at the N-th roots of unity
  for k = 0 to N-1: yc[k] = ya[k] * yb[k]
  c = INVERSE-FFT(yc)                // includes the division by N
  return c[0 .. L-1]                 // round to integers if inputs were integers
```

### Why it is correct: the convolution theorem
For vectors of length $N$ (a power of 2) with zero padding such that $\deg A + \deg B < N$,
$$a \otimes b = \mathrm{DFT}_N^{-1}\big(\mathrm{DFT}_N(a) \cdot \mathrm{DFT}_N(b)\big),$$
where $\cdot$ is componentwise multiplication. Proof: $\mathrm{DFT}_N(a)_k \cdot \mathrm{DFT}_N(b)_k = A(\omega_N^k)B(\omega_N^k) = C(\omega_N^k)$, so the pointwise product is the vector of values of $C$ at the $N$ roots of unity. $C$ has degree $< N$, and a polynomial of degree-bound $N$ is uniquely determined by its values at $N$ distinct points (uniqueness of interpolation), so the inverse DFT returns exactly the coefficients of $C$, followed by zeros.

**What goes wrong without enough padding.** If $N$ is too small, $x^N$ and $1$ take the same value at every $N$-th root of unity, so the inverse DFT returns $C(x) \bmod (x^N - 1)$: coefficient $c_{j+N}$ is added onto $c_j$. This **cyclic convolution** (wraparound, aliasing) is sometimes exactly what you want (circular filters, [circulant matrices](#/toeplitz_multiply)), but for a polynomial product it is a bug.

## Worked example
Multiply $A(x) = 2 + x$ and $B(x) = 1 + 3x$. Product length $L = 3$, so $N = 4$ and $\omega_4 = i$.

```text
a = (2, 1, 0, 0)        b = (1, 3, 0, 0)
DFT(a) = (A(1), A(i), A(-1), A(-i)) = (3, 2+i, 1, 2-i)
DFT(b) = (4, 1+3i, -2, 1-3i)
pointwise:  3*4 = 12
            (2+i)(1+3i) = 2 + 6i + i + 3i^2 = -1 + 7i
            1*(-2) = -2
            (2-i)(1-3i) = -1 - 7i
inverse:  c_j = (1/4) * sum_k yc_k * i^(-kj)
  c0 = (12 + (-1+7i) + (-2) + (-1-7i)) / 4            = 8/4  = 2
  c1 = (12 + (-1+7i)(-i) + (-2)(-1) + (-1-7i)(i)) / 4
     = (12 + (7+i) + 2 + (7-i)) / 4                   = 28/4 = 7
  c2 = (12 + (1-7i) - 2 + (1+7i)) / 4                 = 12/4 = 3
  c3 = (12 + (-7-i) + 2 + (-7+i)) / 4                 = 0
C(x) = 2 + 7x + 3x^2
```

Check: $(2+x)(1+3x) = 2 + 6x + x + 3x^2 = 2 + 7x + 3x^2$ ✓. The padded coefficient $c_3 = 0$ confirms that no wraparound occurred.

**Same product with too little padding ($N = 2$).** With $\omega_2 = -1$: $\mathrm{DFT}_2(2,1) = (3, 1)$, $\mathrm{DFT}_2(1,3) = (4, -2)$, product $(12, -2)$, inverse $\big((12-2)/2, (12+2)/2\big) = (5, 7)$. That is $(2 + 3) + 7x$: the $3x^2$ term wrapped onto the constant, as predicted by $C \bmod (x^2 - 1)$.

## Worked example: integers
Multiply $47 \times 38$ in base 10. Digits, least significant first: $(7, 4)$ and $(8, 3)$.

```text
convolution:  c0 = 7*8 = 56
              c1 = 7*3 + 4*8 = 21 + 32 = 53
              c2 = 4*3 = 12
carries:      56        -> digit 6, carry 5
              53 + 5=58 -> digit 8, carry 5
              12 + 5=17 -> digit 7, carry 1
              1         -> digit 1
result: 1786
```

$47 \times 38 = 1786$ ✓. For $d$-digit numbers the convolution is an FFT multiplication of length $\ge 2d - 1$, and carrying is a $\Theta(d)$ pass.

## Complexity
Θ(n lg n) versus Θ(n²) (and Θ(n^1.585) for Karatsuba). Floating-point FFT is exact only while rounding errors stay below ½ — fine for moderate coefficients and sizes.

- **Count.** Two forward FFTs and one inverse FFT of length $N < 2(n_a + n_b)$, plus $N$ pointwise products: $3 \cdot \Theta(N \lg N) + \Theta(N) = \Theta(n \lg n)$ for inputs of length $n$. Padding at most doubles $N$, which changes only the constant.
- **Space.** $\Theta(N)$ for the transformed vectors.
- **Precision rule of thumb.** If coefficients are bounded by $M$ in absolute value, each true $c_j$ is at most $n M^2$; the result is reliable after rounding when the floating-point error is well under $1/2$. With 64-bit floats this is comfortable while $n M^2$ stays far below about $2^{53}$; beyond that, split coefficients into smaller pieces or use the exact [NTT](#/number_theoretic_transform).
- **Big integers.** $d$-digit integers cost $\Theta(d \lg d)$ word operations at fixed precision; in bit complexity, Schönhage–Strassen gives $O(d \lg d \lg\lg d)$ and Harvey–van der Hoeven (2019) $O(d \lg d)$ (companion material).

## When to use it
Huge-integer arithmetic (GMP, computer algebra), string matching with wildcards, convolution in signal/image processing, counting problems (generating functions), Bluestein/Rader reductions of other transforms.

Use schoolbook multiplication for very short inputs (no setup, best constants), [Karatsuba](#/karatsuba) in the middle range or over rings without suitable roots of unity, and FFT/NTT for long inputs. Every "sliding sum" $c_j = \sum_k a_k b_{j-k}$ — sums of pairs, histogram of sums, filtering, the [Toeplitz product](#/toeplitz_multiply), the [all-derivatives trick](#/multipoint_eval_derivatives) — is this problem.

## In this implementation
`multiply_fft` rounds the real parts of the inverse transform; it is verified against `multiply_naive` on random polynomials, and the demo multiplies 12345 × 6789 by convolving digit vectors.

Details from the Python mirror: the transform length is the next power of two that is at least `len(a) + len(b) - 1`, the FFT is the recursive one with $\omega = e^{+2\pi i/N}$, and only the first `len(a) + len(b) - 1` entries are returned, each as `int(round(re))`. Empty input gives an empty product. The demo prints $(1 + 2x + 3x^2)(4 + 5x + 6x^2 + 7x^3) = 4 + 13x + 28x^2 + 34x^3 + 32x^4 + 21x^5$ and $12345 \times 6789 = 83810205$.

## Exam traps
- Padding to $n$ instead of $\ge 2n - 1$: the result is the cyclic convolution, with high coefficients wrapped onto low ones.
- Forgetting the $1/N$ in the inverse transform (results come out $N$ times too large).
- Rounding: the inverse FFT returns values like $6.999999999$; integer inputs need rounding, and negative values must round to the nearest integer, not toward zero.
- Claiming FFT multiplication is "exact": with floats it is exact only after rounding and only while the error stays below $1/2$.
- Big integers: carrying is required after the convolution because coefficients can exceed the base.

## Practice problems
1. You multiply a degree-5 polynomial by a degree-7 polynomial with a radix-2 FFT. What transform length do you use?
   **Solution.** The product has degree 12, i.e. 13 coefficients. The smallest power of two $\ge 13$ is $N = 16$.
2. Compute $(1 + x)(1 - x)$ by FFT with $N = 4$ and show the intermediate vectors.
   **Solution.** $\mathrm{DFT}_4(1,1,0,0) = (2, 1+i, 0, 1-i)$, $\mathrm{DFT}_4(1,-1,0,0) = (0, 1-i, 2, 1+i)$. Pointwise: $(0, (1+i)(1-i), 0, (1-i)(1+i)) = (0, 2, 0, 2)$. Inverse: $c_j = \frac14(2i^{-j} + 2i^{-3j})$, giving $c_0 = 1$, $c_1 = \frac14(2(-i) + 2i) = 0$, $c_2 = \frac14(-2 - 2) = -1$, $c_3 = \frac14(2i - 2i) = 0$. So $1 - x^2$ ✓.
3. Two arrays $a$ and $b$ of length $n$ hold integers in $[0, n]$. Show how to count, for every $s$, the number of pairs $(i, j)$ with $a_i + b_j = s$, in $O(n \lg n)$ total (the naive method takes $\Theta(n^2)$).
   **Solution.** Build $P(x) = \sum_i x^{a_i}$ and $Q(x) = \sum_j x^{b_j}$ (degree $\le n$, the coefficient of $x^u$ counts how often $u$ occurs). The coefficient of $x^s$ in $PQ$ is $\sum_{u+v=s}(\#\{i: a_i = u\})(\#\{j: b_j = v\})$, exactly the number of pairs with sum $s$. Building $P$ and $Q$ costs $O(n)$ and one FFT multiplication of degree-$n$ polynomials costs $O(n \lg n)$; all $2n+1$ answers are read off the product.
4. What does an FFT multiplication with transform length $N = 4$ return for $(1 + x + x^2)(1 + x + x^2)$?
   **Solution.** The true product is $1 + 2x + 3x^2 + 2x^3 + x^4$ (5 coefficients), so $N = 4$ is too small. The result is the product mod $x^4 - 1$: $x^4 \equiv 1$, giving $(1+1) + 2x + 3x^2 + 2x^3 = 2 + 2x + 3x^2 + 2x^3$.
5. Coefficients are 16-bit unsigned integers and $n = 2^{20}$. Is a plain double-precision FFT multiplication safe?
   **Solution.** Coefficients of the product can reach about $n M^2 = 2^{20} \cdot 2^{32} = 2^{52}$, right at the limit of double precision (53-bit significand) and well beyond the point where accumulated rounding error stays below $1/2$. It is not safe; split each coefficient into two 8-bit halves (four smaller products, or three with a Karatsuba-style trick), or use an exact NTT with CRT.
