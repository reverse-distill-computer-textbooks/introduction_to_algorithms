# Karatsuba Multiplication

## What it is
The schoolbook method multiplies two `n`-term polynomials (or `n`-digit numbers) with `n²` scalar multiplications. In 1960 Karatsuba noticed that three half-size products are enough. Problem 30-1 develops this divide-and-conquer multiplication before Chapter 30's FFT (its recurrence is a standard instance of the [master theorem](#/master_theorem)'s first case, where the leaves dominate, and it parallels [Strassen's algorithm](#/strassen), which saves one product in the same spirit).

**Problem.** Given coefficient vectors $a, b$ of length $n$ (polynomials of degree-bound $n$) over any commutative ring — integers, rationals, integers mod $m$ — compute the $2n - 1$ coefficients of $C(x) = A(x)B(x)$. For integers, the "coefficients" are digits (or machine words) in some base $\beta$, and $X = \sum_i x_i \beta^i$ is the polynomial evaluated at $x = \beta$.

**The key identity, on two terms.** For linear polynomials $(a_0 + a_1x)(b_0 + b_1x) = a_0b_0 + (a_0b_1 + a_1b_0)x + a_1b_1x^2$, and
$$a_0b_1 + a_1b_0 = (a_0 + a_1)(b_0 + b_1) - a_0b_0 - a_1b_1 .$$
So three multiplications ($a_0b_0$, $a_1b_1$, $(a_0+a_1)(b_0+b_1)$) replace four, at the price of extra additions. Additions are cheaper than multiplications, and when the "coefficients" are themselves long polynomials or numbers, the saving compounds through recursion.

## How it works
Split `A(x) = A₀(x) + x^{n/2} A₁(x)` and `B(x) = B₀(x) + x^{n/2} B₁(x)`. Then

`A·B = A₀B₀ + x^{n/2}(A₀B₁ + A₁B₀) + x^n A₁B₁`.

Instead of computing the middle term with two products, use

`A₀B₁ + A₁B₀ = (A₀ + A₁)(B₀ + B₁) − A₀B₀ − A₁B₁`.

Three recursive products — `A₀B₀`, `A₁B₁`, `(A₀+A₁)(B₀+B₁)` — plus `Θ(n)` additions and subtractions: `T(n) = 3T(n/2) + Θ(n) = Θ(n^{lg 3}) = Θ(n^{1.585})`. For numbers, treat digits as coefficients and propagate carries at the end (Problem 30-1(c)).

```mermaid
flowchart TB
  P["A·B  (n)"] --> Z0["A₀·B₀  (n/2)"]
  P --> Z2["A₁·B₁  (n/2)"]
  P --> Z1["(A₀+A₁)(B₀+B₁)  (n/2)"]
  Z0 & Z1 & Z2 --> C["combine: middle = Z1 − Z0 − Z2, shift and add"]
```

### Pseudocode

```text
KARATSUBA(a, b)                     // len(a) = len(b) = n, a power of 2
  if n == 1: return [a[0] * b[0]]
  h = n / 2
  a0 = a[0..h-1];  a1 = a[h..n-1]   // A = A0 + x^h A1
  b0 = b[0..h-1];  b1 = b[h..n-1]
  z0 = KARATSUBA(a0, b0)            // length 2h - 1
  z2 = KARATSUBA(a1, b1)
  z1 = KARATSUBA(a0 + a1, b0 + b1)  // coefficientwise sums
  r = zeros(2n - 1)
  for i = 0 to 2h - 2:
      r[i]      += z0[i]
      r[i + h]  += z1[i] - z0[i] - z2[i]
      r[i + 2h] += z2[i]
  return r
```

Lengths that are not powers of two are padded with zeros (or split as $\lceil n/2 \rceil$ and $\lfloor n/2 \rfloor$); in practice the recursion stops at a threshold of a few dozen terms and switches to schoolbook multiplication.

## Worked example
Multiply $A = 1 + 2x + 3x^2 + 4x^3$ by $B = 5 + 6x + 7x^2 + 8x^3$ ($n = 4$, $h = 2$).

```text
A0 = 1 + 2x   A1 = 3 + 4x   B0 = 5 + 6x   B1 = 7 + 8x

z0 = A0*B0 = (1+2x)(5+6x)      = 5 + 16x + 12x^2
z2 = A1*B1 = (3+4x)(7+8x)      = 21 + 52x + 32x^2
z1 = (A0+A1)(B0+B1) = (4+6x)(12+14x) = 48 + 128x + 84x^2
middle = z1 - z0 - z2          = 22 + 60x + 40x^2

combine  z0 + x^2*middle + x^4*z2:
  x^0: 5
  x^1: 16
  x^2: 12 + 22      = 34
  x^3: 60
  x^4: 40 + 21      = 61
  x^5: 52
  x^6: 32
A*B = 5 + 16x + 34x^2 + 60x^3 + 61x^4 + 52x^5 + 32x^6
```

Each of the three half-size products is itself done with three scalar products (e.g. $z_0$: $1 \cdot 5 = 5$, $2 \cdot 6 = 12$, $(1+2)(5+6) = 33$, middle $33 - 5 - 12 = 16$), so the total is $3^2 = 9$ scalar multiplications instead of $16$. Check by schoolbook: the $x^3$ coefficient is $1\cdot8 + 2\cdot7 + 3\cdot6 + 4\cdot5 = 8 + 14 + 18 + 20 = 60$ ✓.

## Worked example: integers
Compute $1234 \times 5678$ with base $100$: $1234 = 12 \cdot 100 + 34$, $5678 = 56 \cdot 100 + 78$.

```text
z0 = 34 * 78 = 2652
z2 = 12 * 56 = 672
z1 = (12 + 34)(56 + 78) = 46 * 134 = 6164
middle = 6164 - 2652 - 672 = 2840
product = 672 * 100^2 + 2840 * 100 + 2652
        = 6 720 000 + 284 000 + 2 652 = 7 006 652
```

$1234 \times 5678 = 7\,006\,652$ ✓. Note that the middle "digit" $2840$ exceeds the base; the shifted additions perform the carries.

## Correctness
By induction on $n$. For $n = 1$ the product is one scalar product. For $n > 1$, the recursive calls return the exact products $A_0B_0$, $A_1B_1$ and $(A_0 + A_1)(B_0 + B_1)$ (they are polynomials of degree-bound $h$). Expanding,
$$(A_0 + A_1)(B_0 + B_1) - A_0B_0 - A_1B_1 = A_0B_1 + A_1B_0,$$
which uses only commutativity and distributivity, so it holds in any commutative ring. Substituting into $AB = A_0B_0 + x^h(A_0B_1 + A_1B_0) + x^{2h}A_1B_1$ is exactly what the combine loop computes.

## Complexity
`Θ(n^{lg 3})` multiplications, versus `Θ(n²)` schoolbook and `Θ(n lg n)` with the [FFT](#/polynomial_multiplication); Karatsuba wins for medium sizes (tens to a few thousand words) and is used by big-integer libraries below the FFT cut-off.

- **Recurrence.** $T(n) = 3T(n/2) + cn$. Here $n^{\log_2 3} \approx n^{1.585}$ grows polynomially faster than $f(n) = cn$, so master-theorem case 1 gives $T(n) = \Theta(n^{\lg 3})$.
- **Recursion tree.** Level $i$ has $3^i$ subproblems of size $n/2^i$, costing $3^i \cdot c\,n/2^i = cn(3/2)^i$. The sum over $i = 0, \dots, \lg n$ is geometric with ratio $3/2 > 1$, so it is dominated by the last level: $\Theta\big(n (3/2)^{\lg n}\big) = \Theta(3^{\lg n}) = \Theta(n^{\lg 3})$.
- **Exact counts.** For $n = 2^k$ the number of scalar multiplications is $M(n) = 3M(n/2)$, $M(1) = 1$, so $M(n) = 3^k = n^{\lg 3}$. With $T(1) = 1$ and $T(n) = 3T(n/2) + n$ the exact solution is $T(n) = 3n^{\lg 3} - 2n$ (check: $T(2) = 5$, $T(4) = 19$).
- **Space.** $\Theta(n)$ for temporaries along a recursion path (each level allocates $\Theta(\text{size})$, a geometric series), with recursion depth $\lg n$.
- **Integers.** The sums $a_0 + a_1$ can be one bit longer than the halves; this does not change the asymptotics.

## When to use it
Big-integer multiplication in cryptography libraries, polynomial arithmetic over exact rings where the FFT's rounding or root-of-unity requirements are inconvenient.

**Variants (companion material).** The subtractive form $A_0B_1 + A_1B_0 = A_0B_0 + A_1B_1 - (A_0 - A_1)(B_0 - B_1)$ avoids the extra carry bit at the cost of handling signs. **Toom–Cook** generalizes the idea: split into $k$ parts, evaluate at $2k - 1$ points, multiply pointwise, interpolate; Toom-3 uses 5 products of size $n/3$, giving $\Theta(n^{\log_3 5}) \approx \Theta(n^{1.465})$. Letting the number of points grow and choosing roots of unity as evaluation points is exactly the FFT approach.

## In this implementation
Inputs are padded to a power of two; `karatsuba` returns the product and the multiplication count, which equals exactly `3^k` for length `2^k`. `multiply_decimal` multiplies digit strings with carries. Tests compare with schoolbook multiplication on 200 random signed polynomials of different lengths and with `u128` arithmetic for decimal numbers.

The recursion goes all the way down to single coefficients (no schoolbook threshold), padding is to the next power of two above the longer input, and the result is truncated to `len(a) + len(b) - 1` coefficients. The demo prints the worked example above with its 9 multiplications.

## Exam traps
- Classifying $T(n) = 3T(n/2) + \Theta(n)$ as master case 2: it is case 1 ($n^{\lg 3}$ dominates $n$), result $\Theta(n^{\lg 3})$, not $\Theta(n \lg n)$.
- Writing four recursive calls ($A_0B_0, A_0B_1, A_1B_0, A_1B_1$): that recurrence $4T(n/2) + \Theta(n)$ gives $\Theta(n^2)$, no gain.
- Forgetting to subtract both $z_0$ and $z_2$ from $z_1$.
- Shifting the middle term by $x^n$ instead of $x^{n/2}$ (or by $\beta^{n}$ instead of $\beta^{n/2}$ for integers).
- $\lg 3 \approx 1.585$, not $1.5$.

## Practice problems
1. Multiply $(1 + 2x)(3 + 4x)$ with the three-product identity.
   **Solution.** $z_0 = 1 \cdot 3 = 3$, $z_2 = 2 \cdot 4 = 8$, $z_1 = (1+2)(3+4) = 21$, middle $= 21 - 3 - 8 = 10$. Product $3 + 10x + 8x^2$; check $(1+2x)(3+4x) = 3 + 4x + 6x + 8x^2$ ✓.
2. Solve $T(n) = 3T(n/2) + n$, $T(1) = 1$, exactly for $n = 2^k$.
   **Solution.** Unrolling, $T(n) = \sum_{i=0}^{k-1} 3^i (n/2^i) + 3^k = n\sum_{i=0}^{k-1}(3/2)^i + 3^k = n \cdot 2\big((3/2)^k - 1\big) + 3^k = 2 \cdot 3^k - 2n + 3^k = 3n^{\lg 3} - 2n$. Check: $T(4) = 3 \cdot 9 - 8 = 19 = 3T(2) + 4 = 3 \cdot 5 + 4$ ✓.
3. Suppose a split into three parts allowed $A \cdot B$ with 6 products of size $n/3$. Would that beat Karatsuba?
   **Solution.** $T(n) = 6T(n/3) + \Theta(n)$ gives $\Theta(n^{\log_3 6}) \approx \Theta(n^{1.631})$, worse than $n^{1.585}$. To beat Karatsuba with three parts you need at most 5 products ($\log_3 5 \approx 1.465$), which is Toom-3.
4. Compute $31 \times 27$ with base-10 Karatsuba and show the middle term.
   **Solution.** $z_0 = 1 \cdot 7 = 7$, $z_2 = 3 \cdot 2 = 6$, $z_1 = (3+1)(2+7) = 36$, middle $= 36 - 7 - 6 = 23$. Product $= 6 \cdot 100 + 23 \cdot 10 + 7 = 837$; indeed $31 \times 27 = 837$ ✓.
