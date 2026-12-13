# Polynomials & FFT

## Introduction
Multiplying two $n$-digit numbers or two degree-$n$ polynomials the way you learned in elementary school takes $\Theta(n^2)$ steps. **Chapter 30 of CLRS** (`Ch. 32` in 1e) shows one of the cleanest "magic tricks" in all of algorithms: the **Fast Fourier Transform (FFT)**. By switching briefly from **coefficient representation** to **point-value representation** at the complex roots of unity, FFT slashes polynomial multiplication (convolution) from $\Theta(n^2)$ down to $\Theta(n \lg n)$—powering audio/image compression, signal processing, big-integer arithmetic, and fast algebra.

**Learning outcomes.** After this chapter you should be able to:
- convert between coefficient and point-value representations, state the costs of each operation in each form, and prove that interpolation is unique;
- state and prove the cancellation, halving and summation lemmas, and use them to derive the FFT, its butterfly, its recurrence and the inverse DFT;
- multiply polynomials and big integers with the FFT, choosing the transform length correctly and explaining what goes wrong without padding;
- run the iterative (bit-reversal) FFT by hand and explain its loop invariant and circuit depth;
- carry the FFT over to $\mathbb{Z}_p$ (NTT) and decide when the result is the exact integer answer;
- recognise convolutions in disguise (Toeplitz products, all derivatives, pair-sum counting, correlation) and compare schoolbook, Karatsuba and FFT methods.

## What Problem Is It Solving?
- **Fast polynomial & integer multiplication:** Multiply degree-$n$ polynomials or huge integers faster than $\Theta(n^2)$ ([Karatsuba Multiplication](#/karatsuba), [Polynomial Multiplication via FFT](#/polynomial_multiplication)).
- **Evaluating & interpolating at $n$ points fast:** Convert between coefficients and values at $n$ points in $O(n \lg n)$ instead of $O(n^2)$ ([Recursive FFT](#/fft_recursive), [Iterative FFT](#/fft_iterative), [Lagrange Interpolation](#/lagrange_interpolation)).
- **Exact integer convolution without floating-point error:** Replace complex sines/cosines with modular arithmetic over a prime field ([Number-Theoretic Transform (NTT)](#/number_theoretic_transform)).
- **Fast structured linear algebra & calculus:** Multiply Toeplitz matrices in $O(n \lg n)$ ([Toeplitz Multiply](#/toeplitz_multiply)), compute all $n$ derivatives at a point in $O(n \lg n)$, or evaluate at *arbitrary* points in $O(n \lg^2 n)$ ([Multipoint Evaluation & Derivatives](#/multipoint_eval_derivatives)).

```mermaid
flowchart LR
  COEFF["Coefficient Form A(x), B(x)\nO(n²) multiply"] -->|"FFT: O(n lg n)"| PV["Point-Value Form at ω_n^k\nO(n) pointwise multiply!"]
  PV -->|"Inverse FFT: O(n lg n)"| PROD["Product C(x) = A(x)·B(x)\nTotal: O(n lg n)"]
```

## Representing polynomials
A polynomial $A(x) = \sum_{j=0}^{n-1} a_j x^j$ over a field (usually $\mathbb{C}$) has **degree-bound** $n$ when its degree is at most $n - 1$. Two representations matter:

- **Coefficient form** $a = (a_0, \dots, a_{n-1})$.
- **Point-value form** $\{(x_0, y_0), \dots, (x_{n-1}, y_{n-1})\}$ with distinct $x_k$ and $y_k = A(x_k)$.

**Uniqueness of interpolation.** For any $n$ pairs with distinct $x_k$ there is exactly one polynomial of degree-bound $n$ through them. Proof: the conditions form the system $Va = y$ with the Vandermonde matrix $V_{kj} = x_k^{\,j}$, whose determinant $\prod_{j<k}(x_k - x_j)$ is non-zero. (Or: two such polynomials differ by a polynomial of degree $< n$ with $n$ roots, hence by zero.)

| Operation | Coefficient form | Point-value form (common points) |
|---|---|---|
| Addition | $\Theta(n)$ | $\Theta(n)$ |
| Multiplication | $\Theta(n^2)$ (convolution) | $\Theta(n)$, but needs $2n - 1$ points |
| Evaluation at a new point | $\Theta(n)$ ([Horner](#/horner)) | $\Theta(n^2)$ (Lagrange) |
| Conversion to the other form | $\Theta(n^2)$ at arbitrary points; $\Theta(n\lg n)$ at roots of unity | $\Theta(n^2)$ at arbitrary points (Lagrange / Newton); $\Theta(n\lg n)$ at roots of unity |

The product $C = AB$ of two degree-bound-$n$ polynomials has degree-bound $2n - 1$, so to multiply in point-value form both inputs must be **extended** to $2n$ (or $2n-1$) points first. The whole chapter is about making the two conversions cheap by choosing the points cleverly: the complex roots of unity.

## Roots of unity and the DFT
The $n$ complex $n$-th roots of unity are $\omega_n^k$, $k = 0..n-1$, where $\omega_n = e^{2\pi i/n} = \cos\frac{2\pi}{n} + i\sin\frac{2\pi}{n}$ (the **principal** root). They form a cyclic group under multiplication: $\omega_n^j\omega_n^k = \omega_n^{(j+k) \bmod n}$, and $\omega_n^{-1} = \overline{\omega_n}$.

| Lemma | Statement | One-line reason |
|---|---|---|
| Cancellation | $\omega_{dn}^{dk} = \omega_n^k$; in particular $\omega_n^{n/2} = -1$ | $e^{2\pi i\,dk/(dn)} = e^{2\pi i k/n}$ |
| Halving | for even $n$, squaring maps the $n$ roots of order $n$ two-to-one onto the $n/2$ roots of order $n/2$; $\omega_n^{k+n/2} = -\omega_n^k$ | $(\omega_n^k)^2 = \omega_{n/2}^k$ |
| Summation | $\sum_{j=0}^{n-1}(\omega_n^k)^j = 0$ if $n \nmid k$ (and $= n$ if $n \mid k$) | geometric series $\frac{\omega_n^{kn}-1}{\omega_n^k-1}$ |

The **discrete Fourier transform** of $a$ is $y = \mathrm{DFT}_n(a)$, $y_k = A(\omega_n^k) = \sum_j a_j\omega_n^{kj}$; in matrix form $y = V_n a$ with $(V_n)_{kj} = \omega_n^{kj}$. By the summation lemma $(V_n^{-1})_{jk} = \omega_n^{-kj}/n$, so
$$a_j = \frac1n\sum_{k=0}^{n-1} y_k\,\omega_n^{-kj} \qquad (\text{inverse DFT}),$$
which is a DFT with $\omega_n^{-1}$ followed by division by $n$. One algorithm therefore serves both directions.

## The FFT
For $n$ a power of 2, split $A(x) = A^{[0]}(x^2) + x A^{[1]}(x^2)$ into even- and odd-indexed coefficients. By the halving lemma, evaluating $A$ at the $n$ roots of order $n$ needs $A^{[0]}$ and $A^{[1]}$ only at the $n/2$ roots of order $n/2$ — two half-size DFTs — and then the **butterfly**
$$y_k = y^{[0]}_k + \omega_n^k y^{[1]}_k,\qquad y_{k+n/2} = y^{[0]}_k - \omega_n^k y^{[1]}_k,\qquad 0 \le k < n/2 .$$
Cost: $T(n) = 2T(n/2) + \Theta(n) = \Theta(n\lg n)$ (master theorem case 2), with exactly $(n/2)\lg n$ butterflies. See [Recursive FFT](#/fft_recursive) for the proof by induction and a full trace.

**Unrolling the recursion.** The leaves of the recursion tree hold the coefficients in **bit-reversed** order ($a_k$ sits at position $\mathrm{rev}_{\lg n}(k)$), because the recursion splits on the lowest index bit first. Permuting once and then doing $\lg n$ passes of $n/2$ independent butterflies gives the in-place [Iterative FFT](#/fft_iterative). As a circuit this is a network of depth $\lg n$ with $(n/2)\lg n$ butterfly elements, which is why FFT hardware is a pipeline of $\lg n$ stages.

## Convolution theorem
For $N$ a power of two with $N > \deg A + \deg B$,
$$a \otimes b = \mathrm{DFT}_N^{-1}\big(\mathrm{DFT}_N(a)\cdot\mathrm{DFT}_N(b)\big)$$
(componentwise product in the middle, both inputs zero-padded to length $N$). Pointwise products are the values $C(\omega_N^k)$, and uniqueness of interpolation recovers $C$. If $N$ is too small, you get $C \bmod (x^N - 1)$: the **cyclic convolution**, in which $c_{j+N}$ is added onto $c_j$. Total cost of multiplication: three transforms plus $N$ products, $\Theta(n\lg n)$ — see [Polynomial Multiplication via FFT](#/polynomial_multiplication), which also covers big integers (digits are coefficients; carry afterwards) and the precision limits of floating point.

**Correlation** $r_s = \sum_j a_{j+s}b_j$ (sliding one sequence along another without flipping) is a convolution of $a$ with the *reversed* $b$; this is how the FFT counts matches in string matching with wildcards and how the [all-derivatives trick](#/multipoint_eval_derivatives) works.

## Beyond the complex numbers
The FFT proof only uses three properties of $\omega$: it has order exactly $n$, the summation lemma, and halving. Any commutative ring element with these properties (a **principal $n$-th root of unity**) works, as long as $n$ is invertible for the inverse transform. In $\mathbb{Z}_p$ with $p$ prime and $n \mid p - 1$, $\omega = g^{(p-1)/n}$ for a primitive root $g$ qualifies. The resulting [NTT](#/number_theoretic_transform) is exact; it returns the true integer convolution whenever all true coefficients lie in $[0, p)$, and otherwise several primes are combined by the [Chinese remainder theorem](#/chinese_remainder). Typical prime: $998\,244\,353 = 119\cdot2^{23} + 1$, $g = 3$.

## Other routes to fast multiplication and evaluation
- **Karatsuba** ([page](#/karatsuba)): three half-size products instead of four, $T(n) = 3T(n/2) + \Theta(n) = \Theta(n^{\lg 3})$, in any commutative ring, no roots of unity needed. Toom–Cook splits into $k$ parts and evaluates at $2k - 1$ points; the FFT is the limit where the points are roots of unity and evaluation itself is fast.
- **Arbitrary points** ([page](#/multipoint_eval_derivatives)): a subproduct tree of $\prod (x - x_k)$ and a remainder tree give $O(n\lg^2 n)$ multipoint evaluation (with fast division), versus $\Theta(n^2)$ by Horner; the same tree gives fast interpolation.
- **Structured matrices** ([page](#/toeplitz_multiply)): a Toeplitz matrix-vector product is the middle block of one polynomial product; a circulant one is a cyclic convolution, diagonalised by the DFT.
- **Higher dimensions**: the 2D DFT is separable (rows, then columns), $\Theta(K\lg K)$ for $K$ entries.

```mermaid
flowchart TD
  H["Horner / Lagrange<br/>Θ(n²) at arbitrary points"] --> RU["choose points = roots of unity"]
  RU --> FR["Recursive FFT<br/>T(n)=2T(n/2)+Θ(n)"]
  FR --> FI["Iterative FFT<br/>bit reversal + lg n passes"]
  FR --> PM["Convolution theorem<br/>polynomial & integer multiplication"]
  FI --> NTT["NTT: same loops in Z_p<br/>exact"]
  PM --> TO["Toeplitz / circulant products"]
  PM --> DER["All derivatives (correlation)"]
  PM --> MP["Subproduct tree<br/>multipoint evaluation O(n lg² n)"]
  K["Karatsuba Θ(n^1.585)<br/>no roots of unity needed"] -.-> PM
```

## Algorithms & Trade-Offs

| Method | Complexity | Domain / Arithmetic | Key Trade-Off |
|---|---|---|---|
| **Schoolbook Multiplication** vs. [Karatsuba](#/karatsuba) vs. [FFT](#/polynomial_multiplication) | $\Theta(n^2)$ vs. $\Theta(n^{\lg 3}) \approx \Theta(n^{1.585})$ vs. $\Theta(n \lg n)$ | Any ring vs. $\mathbb{C}$ / NTT prime | Schoolbook wins for tiny polynomials ($n < 32$); Karatsuba wins at medium sizes with simple integer arithmetic and zero roots-of-unity setup; FFT wins asymptotically for large $n$. |
| [Recursive FFT](#/fft_recursive) vs. [Iterative FFT](#/fft_iterative) | Both $\Theta(n \lg n)$ | Complex floats $\mathbb{C}$, $n = 2^k$ | Recursive FFT is ~15 lines and crystal clear to read, **but** allocates temporary half-arrays at every level; Iterative FFT swaps into bit-reversed order in place for cache-friendly, zero-allocation butterfly loops (dropped in 4e, kept here!). |
| **Complex FFT** vs. [Number-Theoretic Transform (NTT)](#/number_theoretic_transform) | Both $\Theta(n \lg n)$ | `f64` complex vs. exact `mod p` integers | Complex FFT suffers rounding error (`1e-12` noise requiring rounding back to ints), **whereas** NTT gives 100% exact integer results by using a primitive $n$-th root modulo a prime $p = c \cdot 2^k + 1$ (e.g., `998244353`). |
| [Lagrange / Horner](#/lagrange_interpolation) vs. [Subproduct-Tree Multipoint Eval](#/multipoint_eval_derivatives) | $\Theta(n^2)$ vs. $O(n \lg^2 n)$ | Arbitrary distinct $x_0, \dots, x_{n-1}$ | FFT only evaluates at *roots of unity*. If you need $A(x)$ at $n$ arbitrary points, Horner takes $\Theta(n^2)$ while subproduct-tree remaindering achieves $O(n \lg^2 n)$ (worth it only for larger $n$ due to poly-division constants). |
| [Toeplitz Matrix-Vector](#/toeplitz_multiply) vs. Dense Mat-Vec | $O(n \lg n)$ vs. $\Theta(n^2)$ | Constant-diagonal matrices | Rewriting a Toeplitz product as a padded polynomial convolution lets FFT multiply an $n \times n$ matrix by a vector in quasi-linear time! |

**Editions.** The material is Chapter 30 in the 2nd–4th editions and Chapter 32 in the 1st. The iterative, bit-reversal FFT and its circuit view appear in the 1st–3rd editions only; the recursive FFT, the representations and the convolution theorem are in all four.

## Quick Rules of Thumb for CS Students
- **Convolution = Polynomial Multiplication = Signal Filtering:** Whenever two sequences slide past each other (`c[k] = sum_j a[j] b[k-j]`), you're staring at polynomial multiplication—use FFT!
- **Power-of-two padding:** Standard radix-2 FFT expects length $n$ to be a power of 2; to multiply two degree-$d$ polynomials without wraparound aliasing, pad both arrays with zeros to length $\ge 2d + 1$ rounded up to the next power of 2.
- **Exact integers? Reach for NTT:** Any time exact integer polynomial coefficients matter (big-int libraries, competitive programming, lattices), [NTT](#/number_theoretic_transform) beats complex floating-point FFT on precision.
- **Sliding without flipping is correlation:** reverse one sequence, convolve, and read the shifted indices.

## Common mistakes / exam traps
- **Too little padding.** Two degree-bound-$n$ polynomials need $N \ge 2n - 1$ points; with $N = n$ the result is the cyclic convolution.
- **Inverse transform.** It uses $\omega_n^{-1}$ *and* divides by $n$; forgetting either gives wrong coefficients (conjugated/reversed order, or scaled by $n$).
- **Roots of unity facts.** $\omega_n^{n/2} = -1$; $\omega_n^{k+n/2} = -\omega_n^k$; the sum of all $n$-th roots is 0 (for $n > 1$).
- **"The FFT evaluates anywhere."** It evaluates only at roots of unity (or principal roots in a ring). Arbitrary points cost $\Theta(n^2)$ by Horner, $O(n\lg^2 n)$ by the subproduct tree.
- **Master theorem cases.** FFT: $2T(n/2) + \Theta(n)$ is case 2, $\Theta(n\lg n)$. Karatsuba: $3T(n/2) + \Theta(n)$ is case 1, $\Theta(n^{\lg 3})$. Naive split: $4T(n/2) + \Theta(n)$ is case 1, $\Theta(n^2)$.
- **Bit reversal uses $\lg n$ bits.** $\mathrm{rev}(1) = n/2$, not 1.
- **Floating point.** FFT products of integers must be rounded; the result is trustworthy only while the true coefficients (about $nM^2$) are far below $2^{53}$ for doubles.
- **NTT applicability.** The length must divide $p - 1$, and results are mod $p$; bound the true coefficients before claiming exactness.
- **Lagrange cost.** Expanding all basis polynomials separately is $\Theta(n^3)$; $\Theta(n^2)$ needs a better organisation (e.g. Newton divided differences).
- **Toeplitz indexing.** The product $t(z)x(z)$ has $3n - 2$ coefficients and the answer is the middle block $c_{n-1..2n-2}$.

## Cheat sheet

| Item | Formula / cost |
|---|---|
| Principal root | $\omega_n = e^{2\pi i/n}$; $\omega_n^{n} = 1$, $\omega_n^{n/2} = -1$ |
| DFT | $y_k = \sum_{j=0}^{n-1} a_j\,\omega_n^{kj}$ |
| Inverse DFT | $a_j = \frac1n\sum_{k=0}^{n-1} y_k\,\omega_n^{-kj}$ |
| Butterfly | $y_k = e_k + \omega_n^k o_k$, $y_{k+n/2} = e_k - \omega_n^k o_k$ |
| FFT cost | $T(n) = 2T(n/2) + \Theta(n) = \Theta(n\lg n)$; $(n/2)\lg n$ butterflies; depth $\lg n$ |
| Bit reversal | $\mathrm{rev}_{\lg n}(k)$; $n = 8$: $0,4,2,6,1,5,3,7$ |
| Convolution | $c_j = \sum_k a_k b_{j-k}$; $a\otimes b = \mathrm{DFT}^{-1}(\mathrm{DFT}(a)\cdot\mathrm{DFT}(b))$, $N \ge n_a + n_b - 1$ |
| Cyclic convolution | result $= C \bmod (x^N - 1)$ |
| Horner | $\Theta(n)$ per point |
| Interpolation, arbitrary points | $\Theta(n^2)$ (Newton / well-organised Lagrange); unique for distinct $x_k$ |
| Karatsuba | $\Theta(n^{\lg 3}) \approx \Theta(n^{1.585})$; $3^k$ products for $n = 2^k$ |
| Toom-3 | $\Theta(n^{\log_3 5}) \approx \Theta(n^{1.465})$ |
| NTT | $p = c\cdot2^k + 1$, $\omega = g^{(p-1)/n}$, $n \mid p-1$; exact if true values $< p$ |
| Toeplitz $Tx$ | $T_{ij} = t_{i-j+n-1}$; $y_i = [z^{i+n-1}]\,t(z)x(z)$; $\Theta(n\lg n)$ |
| All derivatives | $A^{(t)}(x_0) = \sum_j (a_j j!)\,\frac{x_0^{j-t}}{(j-t)!}$; one convolution, $\Theta(n\lg n)$ |
| Multipoint evaluation | subproduct + remainder trees, $O(n\lg^2 n)$ with fast division |
| 2D DFT | rows then columns, $\Theta(K\lg K)$ for $K = MN$ entries |

## Practice problems
1. Write $\omega_8$ in the form $a + bi$ and compute $\omega_8^3$, $\omega_8^4$ and $\omega_8^{12}$.
   **Solution.** $\omega_8 = \cos\frac{\pi}{4} + i\sin\frac{\pi}{4} = \frac{\sqrt2}{2}(1 + i)$. $\omega_8^3 = \cos\frac{3\pi}{4} + i\sin\frac{3\pi}{4} = \frac{\sqrt2}{2}(-1 + i)$. $\omega_8^4 = \omega_2 = -1$ (cancellation). $\omega_8^{12} = \omega_8^{12 - 8} = \omega_8^4 = -1$.
2. Compute $\mathrm{DFT}_4(1, -1, 1, -1)$ and explain the answer.
   **Solution.** $A(x) = 1 - x + x^2 - x^3$. $A(1) = 0$; $A(i) = 1 - i - 1 + i = 0$; $A(-1) = 4$; $A(-i) = 1 + i - 1 - i = 0$. Result $(0, 0, 4, 0)$. The input is $a_j = (-1)^j = \omega_4^{2j}$, a pure "frequency 2" signal, so by the summation lemma only $y_2$ is non-zero (it equals $n = 4$). Using the convention $y_k = \sum_j a_j\omega_n^{kj}$: $y_k = \sum_j \omega_4^{(k+2)j}$, which is 4 iff $4 \mid k + 2$, i.e. $k = 2$.
3. Multiply $A = 1 + x$ and $B = 2 - x$ in point-value form using the points $0, 1, 2$. What goes wrong if you use only the points $0, 1$?
   **Solution.** $A$: $(1, 2, 3)$; $B$: $(2, 1, 0)$; pointwise $C$: $(2, 2, 0)$. The degree-2 polynomial through $(0,2), (1,2), (2,0)$: divided differences $0$ and $-2$, then $-1$, so $C = 2 + 0\cdot x - x(x-1) = 2 + x - x^2$; indeed $(1+x)(2-x) = 2 + x - x^2$ ✓. With only two points the values $(2, 2)$ interpolate to the constant $2$: two points cannot determine a degree-2 product.
4. Prove that applying the DFT twice gives $\mathrm{DFT}_n(\mathrm{DFT}_n(a))_m = n\,a_{(-m) \bmod n}$, and check it for $a = (1, 2, \dots, 8)$.
   **Solution.** $\sum_k\big(\sum_j a_j\omega_n^{kj}\big)\omega_n^{km} = \sum_j a_j\sum_k\omega_n^{k(j+m)}$. The inner sum is $n$ when $n \mid j + m$, i.e. $j \equiv -m$, and 0 otherwise (summation lemma). So the result is $n\,a_{(-m)\bmod n}$: the input reversed (except $a_0$) and scaled by $n$. For $a = (1..8)$ this is $8\cdot(1, 8, 7, 6, 5, 4, 3, 2) = (8, 64, 56, 48, 40, 32, 24, 16)$, confirmed numerically.
5. Classify with the master theorem and solve: (a) the FFT, $2T(n/2) + \Theta(n)$; (b) Karatsuba, $3T(n/2) + \Theta(n)$; (c) the naive four-product split, $4T(n/2) + \Theta(n)$; (d) a radix-4 FFT, $4T(n/4) + \Theta(n)$.
   **Solution.** (a) $n^{\log_2 2} = n = \Theta(f)$: case 2, $\Theta(n\lg n)$. (b) $n^{\lg 3} \approx n^{1.585}$ dominates $n$: case 1, $\Theta(n^{\lg 3})$. (c) $n^2$ dominates $n$: case 1, $\Theta(n^2)$ — no gain over schoolbook. (d) $n^{\log_4 4} = n$: case 2, $\Theta(n \lg n)$; radix-4 changes constants, not the order.
6. Which primes below 100 allow a length-16 NTT? Give a principal 16th root for the smallest.
   **Solution.** Need $16 \mid p - 1$, i.e. $p \equiv 1 \pmod{16}$: candidates $17, 33, 49, 65, 81, 97$, of which $17$ and $97$ are prime. For $p = 17$, $n = 16 = p - 1$, so $\omega$ must be a primitive root itself; $3$ works ($3^8 \equiv 16 \equiv -1 \ne 1$, and $8$ is the only maximal proper divisor of 16 to test).
7. A binary text $T = 1101$ and pattern $P = 11$ are given. Use one convolution to count, for every alignment $s = 0, 1, 2$, the positions where both $T$ and $P$ have a 1.
   **Solution.** The count is the correlation $r_s = \sum_j T_{s+j}P_j$. Reverse $P$ (still $(1,1)$) and convolve with $T = (1,1,0,1)$: $(1, 2, 1, 1, 1)$. Read $r_s = c_{s + m - 1} = c_{s+1}$: $r_0 = 2$, $r_1 = 1$, $r_2 = 1$. Check: $11$ vs $11$ gives 2; $10$ gives 1; $01$ gives 1 ✓. With the FFT this costs $O(n\lg n)$ for all alignments, versus $\Theta(nm)$ directly.
8. Multiply $123 \times 456$ by digit convolution.
   **Solution.** Digits (least significant first) $(3, 2, 1)$ and $(6, 5, 4)$. Convolution: $18$, $3\cdot5 + 2\cdot6 = 27$, $3\cdot4 + 2\cdot5 + 1\cdot6 = 28$, $2\cdot4 + 1\cdot5 = 13$, $4$. Carries: $18 \to 8$ carry 1; $28 \to 8$ carry 2; $30 \to 0$ carry 3; $16 \to 6$ carry 1; $5 \to 5$. Result $56088$, and $123 \times 456 = 56088$ ✓.
9. You must compute the exact convolution of two integer sequences of length $2^{18}$ with entries in $[0, 10^4]$. Compare a double-precision FFT, one NTT modulo $998\,244\,353$, and two NTT primes.
   **Solution.** True coefficients reach $nM^2 = 2^{18}\cdot10^8 \approx 2.6\cdot10^{13}$. That is below $2^{53} \approx 9\cdot10^{15}$ but only by a factor of a few hundred, so accumulated floating-point error makes plain doubles risky (splitting the entries into smaller pieces fixes it). One NTT prime ($\approx 10^9$) is too small: results would wrap mod $p$. Two NTT primes near $10^9$ have product $\approx 10^{18} > 2.6\cdot10^{13}$, so two NTTs plus CRT give the exact answer.
10. Explain why the iterative FFT's passes can each be done in parallel, and give its depth and work as a circuit.
   **Solution.** Within pass $s$ the butterflies act on disjoint pairs $(k + j, k + j + 2^{s-1})$, and each reads only values produced by pass $s - 1$, so all $n/2$ of them are independent. There are $\lg n$ passes, so depth $\Theta(\lg n)$ and work $(n/2)\lg n = \Theta(n\lg n)$ butterflies; with $n/2$ processors the transform takes $\Theta(\lg n)$ time.
