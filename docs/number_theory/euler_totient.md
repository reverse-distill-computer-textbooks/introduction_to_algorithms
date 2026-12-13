# Euler's Totient Function

## What it is
`φ(n)` is the number of integers in `1…n` that are **coprime** to `n` — the size of the multiplicative group `Z*ₙ` of Section 31.3. It is the exponent that appears in **Euler's theorem**, `a^φ(n) ≡ 1 (mod n)` for `gcd(a, n) = 1`, which generalises Fermat's little theorem and underlies [RSA](#/rsa): the modulus `n = pq` has `φ(n) = (p−1)(q−1)`.

**Definition.** For `n ≥ 1`, `φ(n) = |{k : 1 ≤ k ≤ n, gcd(k, n) = 1}|`. Small values: `φ(1) = 1, φ(2) = 1, φ(3) = 2, φ(4) = 2, φ(5) = 4, φ(6) = 2, φ(7) = 6, φ(8) = 4, φ(9) = 6, φ(10) = 4, φ(12) = 4`. For `n ≥ 3`, `φ(n)` is even (units pair up as `k ↔ n − k`, and `k ≠ n − k`).

## How it works
`φ` is multiplicative (`φ(mn) = φ(m)φ(n)` for coprime `m, n`) and `φ(pᵏ) = pᵏ − pᵏ⁻¹`, so

`φ(n) = n · ∏_{p | n} (1 − 1/p)`.

* **Single value:** factor `n` by trial division and apply the formula, `O(√n)`.
* **All values up to N:** a sieve. Start with `φ[m] = m`; whenever an entry still equals its index (so it is prime), subtract `φ[m]/p` from every multiple `m` of that prime. `O(N lg lg N)`.
* **Gauss's identity:** `Σ_{d | n} φ(d) = n`.

```mermaid
flowchart LR
  N["n = p₁ᵃ·p₂ᵇ·…"] --> F["φ(n) = n·(1−1/p₁)(1−1/p₂)…"] --> E["a^φ(n) ≡ 1 (mod n)"] --> R["RSA: d·e ≡ 1 (mod φ(n))"]
```

```text
TOTIENT(n)                            // trial division
  result ← n;  p ← 2
  while p·p ≤ n
      if p | n
          while p | n: n ← n / p      // remove p completely
          result ← result − result/p  // multiply by (1 − 1/p), exactly
      p ← p + 1
  if n > 1: result ← result − result/n   // one prime factor > √(original n) left
  return result

TOTIENT-SIEVE(N)
  φ[m] ← m for m = 0..N
  for p = 2 to N
      if φ[p] = p                     // untouched ⇒ p is prime
          for m = p, 2p, 3p, …, ≤ N
              φ[m] ← φ[m] − φ[m]/p
  return φ
```

## Why the formulas hold
**Prime powers.** Among `1, …, pᵏ` the numbers *not* coprime to `pᵏ` are exactly the multiples of `p`: `p, 2p, …, p^{k−1}·p`, which are `p^{k−1}` numbers. So `φ(pᵏ) = pᵏ − p^{k−1} = pᵏ(1 − 1/p)`; in particular `φ(p) = p − 1`.

**Multiplicativity.** By the [Chinese remainder theorem](#/chinese_remainder), `x ↦ (x mod m, x mod n)` is a bijection `ℤ_{mn} → ℤ_m × ℤ_n` when `gcd(m, n) = 1`, and `x` is coprime to `mn` iff it is coprime to both `m` and `n`. So the units of `ℤ_{mn}` correspond to pairs of units: `φ(mn) = φ(m)φ(n)`. Applying this to `n = ∏ pᵢ^{eᵢ}` gives the product formula. (Without coprimality it fails: `φ(4) = 2 ≠ φ(2)² = 1`.)

**Exactness of the integer steps.** In TOTIENT, before handling prime `p`, `result = n·∏(1 − 1/q)` over earlier primes `q`, and `p` still divides it, so `result/p` is an integer. In the sieve, each prime `p | m` multiplies `φ[m]` by `(1 − 1/p)`, and when `p` is processed all earlier factors removed from `φ[m]` were other primes, so `p | φ[m]` still.

**Euler's theorem `a^{φ(n)} ≡ 1 (mod n)` for `gcd(a, n) = 1`.** Two proofs. (1) Group theory: the order of `a` in `ℤₙ*` divides `|ℤₙ*| = φ(n)` by Lagrange ([modular groups](#/modular_groups)). (2) Elementary: let `r₁, …, r_φ` be the units. Multiplying by the unit `a` permutes them (it is injective: `ar ≡ ar′ ⇒ r ≡ r′`). So `∏(a·rᵢ) ≡ ∏ rᵢ`, i.e. `a^{φ(n)}·∏rᵢ ≡ ∏rᵢ`; cancel the unit `∏rᵢ`. With `n = p` prime this is **Fermat's little theorem**.

**Gauss's identity.** Sort `k ∈ {1, …, n}` by `g = gcd(k, n)`. Writing `k = g·j`, the condition `gcd(k, n) = g` is equivalent to `gcd(j, n/g) = 1` with `1 ≤ j ≤ n/g`, so there are `φ(n/g)` such `k`. Summing over all divisors `g`: `n = Σ_{g|n} φ(n/g) = Σ_{d|n} φ(d)`.

**Exponent reduction.** If `gcd(a, n) = 1` then `aᵇ ≡ a^{b mod φ(n)} (mod n)`, since `b = qφ(n) + r` and `(a^{φ(n)})^q ≡ 1`.

## Worked example
`φ(360)`: `360 = 2³·3²·5`, so `φ = 360·(1/2)·(2/3)·(4/5) = 96`. Via TOTIENT: `result = 360 → 360 − 180 = 180` (p = 2) `→ 180 − 60 = 120` (p = 3) `→ 120 − 24 = 96` (p = 5) ✓. Via prime powers: `φ(8)φ(9)φ(5) = 4·6·4 = 96` ✓ (brute-force counting agrees).

**Sieve for `N = 12`** (rows show `φ[1..12]` after each prime is processed):

```text
start  1  2  3  4  5  6  7  8  9 10 11 12
p=2    1  1  3  2  5  3  7  4  9  5 11  6
p=3    1  1  2  2  5  2  7  4  6  5 11  4
p=5    1  1  2  2  4  2  7  4  6  4 11  4
p=7    1  1  2  2  4  2  6  4  6  4 11  4
p=11   1  1  2  2  4  2  6  4  6  4 10  4
```
Gauss check for `n = 12`: divisors `1, 2, 3, 4, 6, 12` give `1 + 1 + 2 + 2 + 2 + 4 = 12` ✓.

**Exponent reduction:** `7²²² mod 15`. `gcd(7, 15) = 1`, `φ(15) = 8`, `222 mod 8 = 6`, so `7²²² ≡ 7⁶`. `7² = 49 ≡ 4`, `7⁴ ≡ 16 ≡ 1`, `7⁶ ≡ 4·1 = 4`. Answer `4` (checked with `pow(7, 222, 15)`).

## Complexity
`O(√n)` per value; `O(N lg lg N)` for the table of all `φ(1..N)`.

The sieve's inner loop runs `N/p` times for each prime `p ≤ N`, and `Σ_{p ≤ N} 1/p = ln ln N + O(1)` (Mertens), giving `O(N lg lg N)` time and `O(N)` space. Trial division is `O(√n)` divisions — exponential in the bit length `β`, so it is fine for `n` up to about `10¹²` but useless for RSA-size numbers. In fact computing `φ(n)` for `n = pq` is **as hard as factoring** `n` (Practice 4), which is why RSA can publish `n` but not `φ(n)`.

## When to use it
Computing RSA private exponents, reducing huge exponents modulo `φ(n)`, counting primitive roots (`φ(φ(p))` of them for a prime `p`), and number-theoretic functions that are sieved together.

A related companion notion is the **Carmichael function** `λ(n)`, the exponent of `ℤₙ*` (the lcm of all element orders); it divides `φ(n)`, and real RSA implementations often use `λ(pq) = lcm(p−1, q−1)` in place of `φ` for a smaller `d`.

## In this implementation
Tests compare both routines with direct counting for `n ≤ 500`, check `Σ_{d|n} φ(d) = n`, and check Euler's theorem for every unit modulo each `n < 300` using this repository's [`mod_pow`](#/modular_exponentiation).

The Python functions are `totient(n)` (the TOTIENT pseudocode above) and `totient_sieve(limit)` (returns the list `φ[0..limit]`, with `φ[0] = 0`).

## Exam traps
* `φ(p) = p − 1` but `φ(pᵏ) = pᵏ − p^{k−1}`, **not** `(p − 1)ᵏ`: `φ(9) = 6`, not 4.
* Multiplicativity needs `gcd(m, n) = 1`.
* Euler's theorem needs `gcd(a, n) = 1` (`2⁴ = 16 ≡ 6 (mod 10)`, though `φ(10) = 4`).
* Reduce exponents modulo `φ(n)`, never modulo `n`.
* `φ(n)` is the group *size*; an element's order divides it but can be smaller.
* `φ(1) = 1` (the only number in `1..1` is 1, and `gcd(1, 1) = 1`).

## Practice problems
1. Compute `φ(1000)` and `φ(36)`.
   **Solution.** `1000 = 2³·5³`: `φ = 1000·(1/2)·(4/5) = 400`. `36 = 2²·3²`: `φ = 36·(1/2)·(2/3) = 12` (also `φ(4)φ(9) = 2·6 = 12`).

2. Find every `n` with `φ(n) = 4`.
   **Solution.** If `p | n` then `(p − 1) | φ(n) = 4`, so `p ∈ {2, 3, 5}`. Also `p² | n` forces `p | φ(n)`, so `3² ∤ n`, `5² ∤ n`, and `2ᵏ` with `φ(2ᵏ) = 2^{k−1} ≤ 4` means `k ≤ 3`. Try the combinations: `5 (4)`, `8 (4)`, `10 = 2·5 (4)`, `12 = 4·3 (2·2 = 4)`; others give 1, 2 or 8 (`15 → 8`, `20 → 8`, `24 → 8`, `6 → 2`). Answer `{5, 8, 10, 12}` (confirmed by a search up to 200).

3. Compute `3¹⁰⁰⁰ mod 40`.
   **Solution.** `gcd(3, 40) = 1`, `φ(40) = 40·(1/2)·(4/5) = 16`, `1000 = 62·16 + 8`, so `3¹⁰⁰⁰ ≡ 3⁸ = 6561 = 164·40 + 1 ≡ 1`.

4. An RSA modulus `n = 943` leaks `φ(n) = 880`. Factor `n`.
   **Solution.** With `n = pq`, `φ = (p − 1)(q − 1) = n − (p + q) + 1`, so `p + q = n − φ + 1 = 64` and `pq = 943`. `p, q` are the roots of `x² − 64x + 943 = 0`: discriminant `4096 − 3772 = 324 = 18²`, roots `(64 ± 18)/2 = 41, 23`. Check `23·41 = 943` ✓. So knowing `φ(n)` breaks RSA.

5. Show `φ(n)` is even for `n ≥ 3`.
   **Solution.** If `gcd(k, n) = 1` then `gcd(n − k, n) = 1`, so units come in pairs `{k, n − k}`. A pair collapses only if `k = n − k`, i.e. `n = 2k`, but then `gcd(k, n) = k = 1` forces `n = 2`. So for `n ≥ 3` the units split into disjoint pairs and `φ(n)` is even.
