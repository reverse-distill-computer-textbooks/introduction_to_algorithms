# Fast Fourier Transform (Recursive)

## What it is
A polynomial `A(x) = a₀ + a₁x + … + a_{n−1}x^{n−1}` can be represented by its **coefficients** or by its values at `n` distinct points (**point-value form**). Multiplying polynomials is trivial (pointwise) in point-value form, so if we can convert quickly between forms, multiplication drops from `Θ(n²)` to `Θ(n lg n)`. The **Discrete Fourier Transform** evaluates `A` at the `n` complex `n`-th roots of unity `ωₙ^k = e^{2πik/n}`, and the **FFT** computes it in `Θ(n lg n)`.

**Definitions used on this page.**
- A polynomial has **degree-bound** $n$ if its degree is at most $n-1$; it is given by the coefficient vector $a = (a_0, \dots, a_{n-1})$.
- A **complex $n$-th root of unity** is any $\omega$ with $\omega^n = 1$. There are exactly $n$ of them, $\omega_n^k$ for $k = 0, \dots, n-1$, where the **principal** root is $\omega_n = e^{2\pi i/n} = \cos(2\pi/n) + i\sin(2\pi/n)$. They are equally spaced on the unit circle and form a cyclic group under multiplication: $\omega_n^j \omega_n^k = \omega_n^{(j+k) \bmod n}$.
- The **DFT** of $a$ (with $n$ a power of 2 here) is the vector $y = \mathrm{DFT}_n(a)$ with
$$y_k = A(\omega_n^k) = \sum_{j=0}^{n-1} a_j\, \omega_n^{kj}, \qquad k = 0, 1, \dots, n-1.$$

Problem statement: given $a$ with $n = 2^m$, output $y = \mathrm{DFT}_n(a)$; for the inverse problem, given $y$, recover $a$.

## Three facts about roots of unity
1. **Cancellation lemma.** For integers $n, d > 0$ and $k \ge 0$: $\omega_{dn}^{dk} = \omega_n^k$, because $(e^{2\pi i/(dn)})^{dk} = e^{2\pi i k/n}$. Consequence: $\omega_n^{n/2} = \omega_2 = -1$.
2. **Halving lemma.** For even $n$, the squares of the $n$ roots $\omega_n^0, \dots, \omega_n^{n-1}$ are exactly the $n/2$ roots $\omega_{n/2}^0, \dots, \omega_{n/2}^{n/2-1}$, each obtained twice. Proof: $(\omega_n^k)^2 = \omega_{n/2}^k$ by cancellation, and $(\omega_n^{k+n/2})^2 = \omega_n^{2k}\,\omega_n^{n} = (\omega_n^k)^2$. Equivalently $\omega_n^{k+n/2} = -\omega_n^k$.
3. **Summation lemma.** For $n \ge 1$ and $k$ not divisible by $n$: $\sum_{j=0}^{n-1} (\omega_n^k)^j = 0$. Proof: it is a geometric series with ratio $\omega_n^k \ne 1$, so it equals $\frac{(\omega_n^k)^n - 1}{\omega_n^k - 1} = \frac{1 - 1}{\omega_n^k - 1} = 0$. (When $n \mid k$ every term is 1 and the sum is $n$.)

## How it works
Split into even and odd coefficients: `A(x) = A_even(x²) + x·A_odd(x²)`. The squares of the `n` roots of unity are just the `n/2` roots of unity of half the order (the **halving lemma**), so two half-size DFTs suffice. With `y⁰ = DFT(a_even)` and `y¹ = DFT(a_odd)`:

`y_k = y⁰_k + ωₙ^k y¹_k`,  `y_{k+n/2} = y⁰_k − ωₙ^k y¹_k`  (the **butterfly**).

The recurrence `T(n) = 2T(n/2) + Θ(n)` gives `Θ(n lg n)`. The **inverse DFT** uses `ωₙ⁻¹` and divides by `n` (the DFT matrix inverse, a Vandermonde matrix at roots of unity, has this simple form — the *summation lemma*).

```mermaid
flowchart TB
  A["a₀ … a_{n-1}"] --> E["even-indexed coefficients"]
  A --> O["odd-indexed coefficients"]
  E --> FE["FFT of size n/2"]
  O --> FO["FFT of size n/2"]
  FE & FO --> BF["butterflies: y_k = e_k + ωᵏ o_k, y_{k+n/2} = e_k − ωᵏ o_k"]
```

In detail, with $A^{[0]}(x) = a_0 + a_2x + \dots + a_{n-2}x^{n/2-1}$ and $A^{[1]}(x) = a_1 + a_3x + \dots + a_{n-1}x^{n/2-1}$ we have $A(x) = A^{[0]}(x^2) + x\,A^{[1]}(x^2)$. Evaluating at $x = \omega_n^k$ and using $(\omega_n^k)^2 = \omega_{n/2}^k$:
$$A(\omega_n^k) = A^{[0]}(\omega_{n/2}^k) + \omega_n^k A^{[1]}(\omega_{n/2}^k) = y^{[0]}_k + \omega_n^k y^{[1]}_k .$$
For $k + n/2$ the squares are the same and the twiddle factor flips sign ($\omega_n^{k+n/2} = -\omega_n^k$), which gives the second butterfly output.

### Pseudocode

```text
FFT(a, n)                      // n is a power of 2; a = (a_0, ..., a_{n-1})
  if n == 1: return a          // DFT of a constant is the constant
  wn = exp(2*pi*i / n)         // principal n-th root of unity
  w  = 1
  e = (a_0, a_2, ..., a_{n-2});  o = (a_1, a_3, ..., a_{n-1})
  ye = FFT(e, n/2);  yo = FFT(o, n/2)
  for k = 0 to n/2 - 1:
      t = w * yo[k]            // twiddle factor times odd part
      y[k]       = ye[k] + t
      y[k + n/2] = ye[k] - t
      w = w * wn
  return y

INVERSE-FFT(y, n)
  run FFT with wn replaced by exp(-2*pi*i / n), then divide every entry by n
```

## Worked example
Take $A(x) = 3 + x + 2x^3$, so $a = (3, 1, 0, 2)$ and $n = 4$, $\omega_4 = i$.

```text
split:   e = (3, 0)          o = (1, 2)
size 2 (w2 = -1):  FFT(e) = (3+0, 3-0) = (3, 3)
                   FFT(o) = (1+2, 1-2) = (3, -1)
size 4 butterflies, w = 1 then i:
  k=0: t = 1*3    = 3     y0 = 3 + 3     = 6      y2 = 3 - 3     = 0
  k=1: t = i*(-1) = -i    y1 = 3 + (-i)  = 3 - i  y3 = 3 - (-i)  = 3 + i
DFT = (6, 3 - i, 0, 3 + i)
```

Check by direct evaluation: $A(1) = 6$; $A(i) = 3 + i + 2i^3 = 3 + i - 2i = 3 - i$; $A(-1) = 3 - 1 - 2 = 0$; $A(-i) = 3 - i + 2i = 3 + i$. ✓ (Note $y_3 = \overline{y_1}$: real input gives a conjugate-symmetric DFT, $y_{n-k} = \overline{y_k}$.)

**Inverse check.** $a_1 = \frac14\sum_k y_k\,\omega_4^{-k} = \frac14\big(6 + (3-i)(-i) + 0 + (3+i)(i)\big) = \frac14(6 - 3i - 1 + 3i - 1) = 1$. ✓

## Correctness
- **Forward FFT, by induction on $n$.** Base $n = 1$: $y_0 = a_0\omega_1^0 = a_0$. Step: assume the recursive calls return $y^{[0]}_k = A^{[0]}(\omega_{n/2}^k)$ and $y^{[1]}_k = A^{[1]}(\omega_{n/2}^k)$. The loop keeps the invariant $w = \omega_n^k$ at the start of iteration $k$, so the derivation above gives $y_k = A(\omega_n^k)$ and $y_{k+n/2} = A(\omega_n^{k+n/2})$ for every $k < n/2$, i.e. all $n$ outputs.
- **Inverse DFT.** The DFT is $y = V_n a$ with the Vandermonde matrix $(V_n)_{kj} = \omega_n^{kj}$. Claim: $(V_n^{-1})_{jk} = \omega_n^{-kj}/n$. Indeed entry $(j', j)$ of the product of the claimed inverse with $V_n$ is $\frac1n\sum_{k=0}^{n-1}\omega_n^{k(j-j')}$, which is 1 if $j = j'$ and 0 otherwise by the summation lemma ($-(n-1) \le j - j' \le n-1$). Hence
$$a_j = \frac1n\sum_{k=0}^{n-1} y_k\,\omega_n^{-kj},$$
the same computation as the DFT with $\omega_n^{-1}$ in place of $\omega_n$, followed by division by $n$. Since $\omega_n^{-1}$ also satisfies the three lemmas, the same FFT code computes it in $\Theta(n \lg n)$.

## Complexity
Θ(n lg n) time, Θ(n lg n) space for this recursive version (Θ(n) for in-place [iterative](#/fft_iterative)).

- **Time.** Splitting, the loop and the combine cost $\Theta(n)$, so $T(n) = 2T(n/2) + \Theta(n)$, case 2 of the [master theorem](#/master_theorem): $T(n) = \Theta(n \lg n)$. Counting exactly, each level of the recursion tree does $n/2$ butterflies (one complex multiplication, two additions each) and there are $\lg n$ levels: $(n/2)\lg n$ multiplications by twiddle factors (some are by 1 and could be skipped), versus $n^2$ for the definition.
- **Space.** The $\Theta(n \lg n)$ figure is the total memory *allocated* over the run (each level of the tree allocates arrays of total size $\Theta(n)$). At any moment only one root-to-leaf path is active, so peak live memory is $n + n/2 + n/4 + \dots = \Theta(n)$ plus a recursion stack of depth $\lg n$.
- **Numerics.** In floating point the FFT is very stable; repeated updates $w \leftarrow w\,\omega_n$ accumulate error, so production code precomputes twiddles with `cos`/`sin`.

## When to use it
Fast polynomial and big-integer [multiplication](#/polynomial_multiplication), convolution and correlation, spectral analysis (audio, images), solving PDEs, and signal filtering — hailed as one of the most important algorithms of the 20th century.

Use the recursive form to learn, prove and teach the algorithm; switch to the [iterative](#/fft_iterative) form for speed, to the [NTT](#/number_theoretic_transform) when results must be exact integers, and to [Horner](#/horner) or [multipoint evaluation](#/multipoint_eval_derivatives) when the evaluation points are not roots of unity.

**Variants (companion material).** Many engineering texts define the forward DFT with $e^{-2\pi i/n}$, which only swaps forward and inverse. For other lengths, pad with zeros to a power of 2 (the polynomial is unchanged) or use mixed-radix / Bluestein methods.

## In this implementation
A small `Complex` type, `fft` with an `invert` flag, and an `O(n²)` `dft_naive` for cross-checking. Tests verify equality with the definition for sizes 1…128, round trips, and the 4-point example `A(1)=10, A(i)=−2−2i, …`.

The forward transform uses $\omega_n = e^{+2\pi i/n}$ (the convention above) and updates the twiddle by repeated multiplication `w = w * wn`; the inverse runs the same recursion with the opposite sign and then scales by $1/n$. The length must be a power of two (asserted).

## Exam traps
- Forgetting the factor $1/n$ (or using $\omega_n$ instead of $\omega_n^{-1}$) in the inverse.
- Pairing the wrong outputs: the butterfly combines index $k$ with $k + n/2$, not $k$ with $k+1$.
- Claiming the FFT evaluates at arbitrary points: it works only because the points are roots of unity (the halving lemma). At arbitrary points, evaluation costs $\Theta(n^2)$ by Horner or $O(n\lg^2 n)$ with a subproduct tree.
- $\omega_n^{n/2} = -1$, not $1$; $\omega_n^{-1} = \overline{\omega_n}$.
- Saying the recursive FFT needs $\Theta(n\lg n)$ *working* memory: total allocation is $\Theta(n \lg n)$, peak memory is $\Theta(n)$.

## Practice problems
1. Compute $\mathrm{DFT}_4$ of $(1, 0, 0, 0)$ and of $(1, 1, 1, 1)$.
   **Solution.** $(1,0,0,0)$ is the constant polynomial 1, so every value is 1: $(1, 1, 1, 1)$. $(1,1,1,1)$ is $1 + x + x^2 + x^3$; at $x = 1$ it is 4, and at $x = \omega_4^k$ with $k = 1, 2, 3$ it is 0 by the summation lemma: $(4, 0, 0, 0)$.
2. Using the inverse formula, recover $a$ from $y = (4, 0, 0, 0)$.
   **Solution.** $a_j = \frac14\sum_k y_k\omega_4^{-kj} = \frac14 \cdot 4 = 1$ for every $j$, so $a = (1,1,1,1)$, consistent with problem 1.
3. Show that if all $a_j$ are real then $y_{n-k} = \overline{y_k}$.
   **Solution.** $\overline{y_k} = \sum_j a_j\overline{\omega_n^{kj}} = \sum_j a_j\omega_n^{-kj} = \sum_j a_j\omega_n^{(n-k)j} = y_{n-k}$, using $\overline{\omega} = \omega^{-1}$ on the unit circle and $\omega_n^{n} = 1$.
4. A student pads a degree-5 polynomial to length 6 and calls the radix-2 FFT. What goes wrong and what is the fix?
   **Solution.** The recursion needs an even length at every level; $6 \to 3$ cannot be split again. Pad with zeros to the next power of two, $n = 8$; the polynomial is unchanged and its DFT is now taken at the 8th roots of unity.
