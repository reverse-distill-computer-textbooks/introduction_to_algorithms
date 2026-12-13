# Number-Theoretic Transform (FFT over a Finite Field)

## What it is
The [FFT](#/fft_iterative) of Chapter 30 evaluates a polynomial at the complex `n`-th roots of unity. Nothing in the algorithm needs complex numbers — only a **principal `n`-th root of unity** `ω` (a number with `ωⁿ = 1` and `Σ_{j=0}^{n−1} ω^{jk} = 0` for `0 < k < n`). Problem 30-6 asks you to carry out the FFT in a **finite field** instead. In `Z_p` with `p` prime and `n | p − 1`, `ω = g^((p−1)/n)` for a primitive root `g` is such a root. The resulting **NTT** is exact: no floating-point rounding, which makes it the standard tool for big-integer multiplication and for convolutions modulo a prime.

**Definitions.**
- $\mathbb{Z}_p = \{0, 1, \dots, p-1\}$ with arithmetic mod a prime $p$ is a field: every non-zero element has an inverse ([extended Euclid](#/extended_euclid), or $a^{-1} = a^{p-2}$ by Fermat).
- The multiplicative group $\mathbb{Z}_p^*$ is cyclic of order $p - 1$; a **primitive root** (generator) $g$ has order exactly $p - 1$ ([modular groups](#/modular_groups)). Test: $g$ is a generator iff $g^{(p-1)/q} \not\equiv 1$ for every prime $q \mid p - 1$.
- The **NTT** of $a \in \mathbb{Z}_p^n$ is $y_k = \sum_{j=0}^{n-1} a_j\,\omega^{kj} \bmod p$ — the DFT formula with $\omega$ in place of $\omega_n$.

## Why $\omega = g^{(p-1)/n}$ works
Suppose $n \mid p - 1$ and set $\omega = g^{(p-1)/n}$.
1. **Order exactly $n$.** $\omega^n = g^{p-1} = 1$, and $\omega^k = g^{k(p-1)/n} \ne 1$ for $0 < k < n$ because the exponent is not a multiple of $p - 1$. So $1, \omega, \dots, \omega^{n-1}$ are distinct.
2. **Summation property.** For $0 < k < n$, $\omega^k \ne 1$, so the geometric series gives $\sum_{j} \omega^{kj} = \frac{\omega^{kn} - 1}{\omega^k - 1} = 0$ — the division is legal because $\mathbb{Z}_p$ is a field.
3. **Halving.** $\omega^2$ has order exactly $n/2$, so it plays the role of $\omega_{n/2}$; and $\omega^{n/2} = -1$, since $(\omega^{n/2})^2 = 1$, $\omega^{n/2} \ne 1$, and in a field $z^2 = 1$ forces $z = \pm 1$.

These are exactly the lemmas the FFT proof uses (cancellation, halving, summation), so the butterfly recursion, its iterative form and the inverse formula $a_j = n^{-1}\sum_k y_k\,\omega^{-kj}$ all carry over word for word. Power-of-two lengths require $2^k \mid p - 1$, which is why NTT primes have the form $p = c \cdot 2^k + 1$.

## How it works
Use `p = 998 244 353 = 119·2²³ + 1` with primitive root `g = 3`, so transform lengths up to `2²³` are possible. The algorithm is the iterative Cooley–Tukey butterfly with bit-reversal: at stage `len`, use `ω_len = g^((p−1)/len)` and combine `(u, v·ωᵏ)` into `(u + v, u − v)` modulo `p`. The inverse transform uses `ω⁻¹` and multiplies by `n⁻¹ mod p` ([modular inverse](#/extended_euclid)). To multiply polynomials, transform both, multiply pointwise and invert — exactly [polynomial multiplication](#/polynomial_multiplication) but with exact arithmetic.

```mermaid
flowchart LR
  A["a(x), b(y) mod p"] -->|"NTT"| B["point values"] -->|"pointwise ×"| C["product values"] -->|"inverse NTT"| D["a·b mod p"]
```

```text
NTT(A, invert)                         // len(A) = n, a power of 2 dividing p-1
  permute A into bit-reversed order
  for len = 2, 4, ..., n:
      w = g^((p-1)/len) mod p
      if invert: w = w^(p-2) mod p     // inverse of w
      for start = 0 to n-1 step len:
          wk = 1
          for k = 0 to len/2 - 1:
              u = A[start+k];  v = A[start+k+len/2] * wk mod p
              A[start+k]       = (u + v) mod p
              A[start+k+len/2] = (u - v + p) mod p
              wk = wk * w mod p
  if invert: multiply every A[i] by n^(p-2) mod p   // n^{-1}
```

`998 244 353` is prime and `3` is a primitive root: $p - 1 = 2^{23}\cdot 7 \cdot 17$ and $3^{(p-1)/2}, 3^{(p-1)/7}, 3^{(p-1)/17}$ are all $\ne 1 \pmod p$ (checked by script).

## Worked example (small prime)
Work mod $p = 17$ ($p - 1 = 16 = 2^4$, primitive root $g = 3$) with $n = 4$. Then $\omega = 3^{16/4} = 81 \bmod 17 = 13$; its powers are $1, 13, 16, 4$ (note $\omega^2 = 16 \equiv -1$). Multiply $A(x) = 1 + 2x$ by $B(x) = 3 + x$.

```text
evaluate at 1, 13, 16, 4 (mod 17):
  A: 1+2=3,  1+26=27=10,  1+32=33=16,  1+8=9      -> (3, 10, 16, 9)
  B: 4,      3+13=16,     3+16=19=2,   3+4=7      -> (4, 16, 2, 7)
pointwise: 12, 160=7, 32=15, 63=12                -> (12, 7, 15, 12)
inverse: w^-1 = 4 (13*4 = 52 = 1 mod 17), n^-1 = 4^-1 = 13 (4*13 = 52 = 1)
  powers of 4: 4^0=1, 4^1=4, 4^2=16, 4^3=13, 4^4=1, ...
  c0 = 13*(12 + 7 + 15 + 12)          = 13*46  -> 13*12 = 156 = 3
  c1 = 13*(12 + 7*4 + 15*16 + 12*13)  = 13*436 -> 13*11 = 143 = 7
  c2 = 13*(12 + 7*16 + 15*1 + 12*16)  = 13*331 -> 13*8  = 104 = 2
  c3 = 13*(12 + 7*13 + 15*16 + 12*4)  = 13*391 -> 13*0  = 0
product = 3 + 7x + 2x^2
```

Check: $(1 + 2x)(3 + x) = 3 + x + 6x + 2x^2 = 3 + 7x + 2x^2$ ✓ — and every step was an exact integer computation.

## Correctness
Identical to the complex FFT: the recursive (or iterative) proof uses only the three root-of-unity properties established above, and the inverse formula follows from the summation property exactly as for the complex DFT (the matrix $(\omega^{kj})$ times $(n^{-1}\omega^{-kj})$ is the identity, since $n \ne 0$ in $\mathbb{Z}_p$ when $n < p$). Hence the NTT product equals $A \cdot B \bmod p$ coefficientwise, provided the transform length $N$ exceeds the product's degree (otherwise one gets the cyclic convolution, as with floating-point FFT).

**When is the answer the true integer product?** If all input coefficients lie in $[0, M]$ and both inputs have length $\le n$, every true product coefficient lies in $[0, nM^2]$. If $nM^2 < p$, the residue mod $p$ *is* the integer. Otherwise compute the product modulo two or three NTT primes and recombine with the [Chinese remainder theorem](#/chinese_remainder); the product of the primes must exceed $nM^2$ (or twice the bound, if signed values are allowed).

## Complexity
`Θ(n lg n)` modular multiplications for length `n` (a power of two dividing `p − 1`); the product of two polynomials of length `n` needs three transforms of length `2n`.

The derivation is the FFT's: $(n/2)\lg n$ butterflies, each one modular multiplication and two modular additions; bit reversal $O(n)$; computing $n^{-1}$ and the stage roots $O(\lg p)$ each by [modular exponentiation](#/modular_exponentiation). Space $\Theta(n)$, in place. Compared with the complex FFT the operations are on single machine words and need no rounding analysis; a modular multiplication is somewhat slower than a floating-point one, but no precision is lost.

## When to use it
Exact convolution of integer sequences (when results are reduced mod a prime, or the true values are smaller than `p`), big-integer multiplication via three different primes and the [Chinese remainder theorem](#/chinese_remainder), counting problems in combinatorics, and string matching with wildcards.

Other common NTT primes (companion material): $7\,340\,033 = 7 \cdot 2^{20} + 1$ and $469\,762\,049 = 7 \cdot 2^{26} + 1$, both with primitive root 3. A prime such as $10^9 + 7$ is a poor choice because $p - 1 = 2 \cdot 500\,000\,003$ allows only length-2 power-of-two transforms.

## In this implementation
Everything is `u64` arithmetic with products reduced immediately (`p < 2³⁰`, so no overflow). Tests compare `multiply_mod` with schoolbook multiplication on 100 random polynomial pairs, check forward/inverse round trips for all lengths up to 512, and verify the root-of-unity property.

The Python mirror performs the bit-reversal permutation in place with the standard incrementing-reversed-counter loop, asserts that the length is a power of two not exceeding $2^{23}$, computes inverses as $w^{p-2}$ and $n^{p-2}$ (Fermat), and `multiply_mod` pads to the next power of two $\ge$ `len(a) + len(b) - 1`. The demo multiplies two random degree-4095 polynomials with coefficients below $10^6$ and checks one coefficient of the product, mod $p$, against the direct sum.

## Exam traps
- Choosing $n$ that does not divide $p - 1$: then no element of order $n$ exists in $\mathbb{Z}_p^*$.
- Using any element of order dividing $n$ instead of order exactly $n$: e.g. $\omega = 1$ satisfies $\omega^n = 1$ but breaks the summation property.
- Forgetting that the NTT computes the product *mod $p$*: if true coefficients can reach $p$, results wrap around silently; bound $nM^2$ first.
- Subtraction mod $p$: compute $(u - v + p) \bmod p$ to avoid negative values in unsigned arithmetic.
- Forgetting the factor $n^{-1} \bmod p$ in the inverse.

## Practice problems
1. In $\mathbb{Z}_{17}$, find a principal 8th root of unity and verify its order.
   **Solution.** $\omega = 3^{16/8} = 9$. Powers: $9, 81 \equiv 13, 13\cdot 9 = 117 \equiv 15, 15 \cdot 9 = 135 \equiv 16, 8, 4, 2, 1$. The first power equal to 1 is the 8th, so the order is exactly 8 (and $\omega^4 = 16 \equiv -1$ as expected).
2. Can you run a length-16 NTT modulo 97? Modulo 101?
   **Solution.** $97 - 1 = 96 = 2^5 \cdot 3$, so $16 \mid 96$: yes. $101 - 1 = 100 = 2^2 \cdot 25$, so $16 \nmid 100$: no length-16 root of unity exists mod 101 (only lengths 1, 2, 4).
3. You multiply two polynomials of length $2^{20}$ with coefficients in $[0, 10^3]$ using $p = 998\,244\,353$. Is the integer result recovered exactly?
   **Solution.** The bound is $nM^2 = 2^{20}\cdot 10^6 \approx 1.05\cdot 10^{12} > p \approx 10^9$, so no — coefficients would be reduced mod $p$. Two primes of size about $10^9$ (product $\approx 10^{18} > 1.05\cdot10^{12}$) and CRT suffice.
4. Compute $\mathrm{NTT}_4(1, 1, 1, 1)$ modulo 17 with $\omega = 13$.
   **Solution.** $y_0 = 4$. For $k = 1, 2, 3$: $y_k = 1 + \omega^k + \omega^{2k} + \omega^{3k} = 0$ by the summation property; for example $y_1 = 1 + 13 + 16 + 4 = 34 \equiv 0$. Result $(4, 0, 0, 0)$, the same as over $\mathbb{C}$.
5. Prove that if $\omega$ has order exactly $n$ (even) in $\mathbb{Z}_p$ then $\omega^{n/2} \equiv -1$.
   **Solution.** $z = \omega^{n/2}$ satisfies $z^2 = 1$, so $p \mid (z-1)(z+1)$; $p$ is prime, so $z \equiv 1$ or $z \equiv -1$. $z \equiv 1$ would mean the order is at most $n/2$, contradicting order $n$. Hence $z \equiv -1$.
