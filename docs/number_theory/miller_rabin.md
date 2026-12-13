# Primality Testing: Fermat & Miller-Rabin

## What it is
Deciding whether a huge number is prime is essential for cryptography (RSA needs primes of hundreds of digits), yet trial division is exponential in the number of digits. Section 31.8 develops fast **probabilistic** tests.

**Problem.** Input: an integer `n > 2` (of `β` bits) and an error parameter `s`. Output: COMPOSITE or PRIME, such that COMPOSITE is always correct and, for every composite `n`, the probability (over the algorithm's random choices) of answering PRIME is at most `2^{−s}`. This is a *Monte Carlo* algorithm with one-sided error.

**Why primes are easy to find.** By the prime number theorem, the number of primes `≤ x` is `π(x) ~ x / ln x`, so a random `β`-bit integer is prime with probability about `1/ln 2^β ≈ 1/(0.69β)`. Testing random odd candidates finds a 1024-bit prime after about `ln(2¹⁰²⁴)/2 ≈ 355` tries on average — cheap if each test is fast.

## How it works
**Pseudoprimality (Fermat) test.** If `n` is prime then `2^{n−1} ≡ 1 (mod n)`. The converse is false for a few composites — *pseudoprimes* (341 is the smallest) — and fails for *every* base on **Carmichael numbers** such as `561 = 3·11·17`.

**Miller–Rabin.** Write `n − 1 = 2ᵗ·u` with `u` odd. For a random base `a`, compute `x₀ = a^u mod n` and square repeatedly: `x_i = x_{i−1}² mod n`. The base `a` is a **witness** to compositeness if either the sequence never reaches 1 (Fermat fails) or it reaches 1 from a value other than ±1 — a **nontrivial square root of 1**, impossible modulo a prime.

Theorem 31.38: for an odd composite `n`, at least `3/4` of the bases are witnesses (the book proves `1/2`). So with `s` random bases: a "composite" verdict is always right; a "prime" verdict errs with probability at most `2^{−s}` (really `4^{−s}`).

To be precise about the two constants: the textbook argument (sketched under Correctness below) shows that at least `(n − 1)/2` of the bases `1, …, n − 1` are witnesses; the sharper count "at most `(n − 1)/4` non-witnesses" is the Rabin–Monier bound, quoted here as companion material without proof. (Small check: 561 has only 10 non-witnesses among its 560 bases.)

```mermaid
flowchart TB
  N["n − 1 = 2ᵗ·u"] --> X["x = aᵘ mod n"]
  X --> S["repeat t times: y = x² mod n"]
  S --> Q{"y = 1 and x ∉ {1, n−1}?"}
  Q -- yes --> C(["composite (nontrivial √1)"])
  Q -- no --> L["x = y; after loop: x ≠ 1 ⇒ composite"]
  L --> P(["probably prime"])
```

```text
WITNESS(a, n)                         // n odd, n > 2;  TRUE means "a proves n composite"
  write n − 1 = 2^t · u with u odd
  x ← MODULAR-EXPONENTIATION(a, u, n)
  repeat t times
      y ← x² mod n
      if y = 1 and x ≠ 1 and x ≠ n − 1
          return TRUE                 // nontrivial square root of 1
      x ← y
  return x ≠ 1                        // x = a^(n−1) mod n; Fermat fails if ≠ 1

MILLER-RABIN(n, s)
  if n is even return (n = 2)
  repeat s times
      a ← RANDOM(1, n − 1)            // the code draws from 2..n−2 (1 and n−1 never witness)
      if WITNESS(a, n) return COMPOSITE
  return PRIME
```

## Correctness
**Soundness of COMPOSITE.** Suppose `n` is an odd prime. Then `ℤₙ*` has only the square roots `±1` of 1 ([modular groups](#/modular_groups)). The sequence `x₀, x₁, …, x_t = a^{n−1}` ends at 1 by Fermat. Look at the first index where it becomes 1: either `x₀ = 1`, or the element just before it is a square root of 1 that is not 1, hence `n − 1`. Neither triggers the nontrivial-root test, and the final value is 1, so WITNESS returns FALSE. Contrapositive: if WITNESS returns TRUE, `n` is composite.

**At least half of the bases are witnesses (proof sketch).** Let `n` be an odd composite. It suffices to put all non-witnesses inside a *proper subgroup* `B` of `ℤₙ*`; then `|B| ≤ φ(n)/2 ≤ (n − 1)/2` by Lagrange, and non-units are always witnesses.

* *Case 1: some unit `x` has `x^{n−1} ≢ 1`.* Take `B = {b ∈ ℤₙ* : b^{n−1} ≡ 1}`. It is closed under multiplication, so a subgroup; it misses `x`, so it is proper; and every non-witness satisfies `a^{n−1} ≡ 1`, so lies in `B`.
* *Case 2: every unit has `x^{n−1} ≡ 1` (`n` is Carmichael).* Carmichael numbers are not prime powers, so write `n = n₁n₂` with `n₁` a power of an odd prime, `gcd(n₁, n₂) = 1`. Since `(−1)^u = −1`, some base reaches `−1` in its sequence; let `j` be the **largest** index such that some unit `v` has `v^{2ʲu} ≡ −1 (mod n)`. Let `B = {x ∈ ℤₙ* : x^{2ʲu} ≡ ±1 (mod n)}`, a subgroup. Every non-witness lies in `B`: its sequence is either all 1 or hits `−1` at an index `≤ j` (by maximality of `j`), and in both cases `x^{2ʲu} ≡ ±1`. To see `B` is proper, use the [CRT](#/chinese_remainder) to build `w ≡ v (mod n₁)`, `w ≡ 1 (mod n₂)`. Then `w^{2ʲu} ≡ −1 (mod n₁)` but `≡ 1 (mod n₂)`, so it is neither `1` nor `−1` modulo `n`: `w ∉ B`.

**Error of MILLER-RABIN.** The `s` bases are independent, and each misses with probability `≤ 1/2`, so the error is `≤ 2^{−s}` (`≤ 4^{−s}` with the sharper bound). This probability is over the coin flips for a *fixed* `n`; for random large candidates the real error is far smaller (most composites have almost no non-witnesses).

## Worked example
**`n = 561`, `a = 2`.** `560 = 2⁴·35`, so `t = 4`, `u = 35`.

```text
x0 = 2^35 mod 561 = 263
x1 = 263² mod 561 = 166
x2 = 166² mod 561 = 67
x3 =  67² mod 561 = 1      ← 1 reached from 67 ∉ {1, 560}: nontrivial √1
```
WITNESS returns TRUE: 561 is composite — even though `2⁵⁶⁰ ≡ 1`, so the plain Fermat test is fooled. Bonus: a nontrivial square root `x` of 1 factors `n`, since `n | (x − 1)(x + 1)` but divides neither: `gcd(66, 561) = 33`, `gcd(68, 561) = 17`.

**`n = 97` (prime), `a = 5`.** `96 = 2⁵·3`, `u = 3`. Sequence `5³ mod 97 = 28`, then `28² ≡ 8`, `8² = 64`, `64² ≡ 22`, `22² ≡ 96 = n − 1`, `96² ≡ 1`. The 1 is preceded by `−1`, so `a = 5` is not a witness — as it must be for a prime.

**A strong pseudoprime.** `2047 = 23·89`, `2046 = 2·1023`. For `a = 2`: `2¹⁰²³ ≡ 1 (mod 2047)` already (because `2¹¹ = 2048 ≡ 1`), so the sequence is `1, 1` and base 2 is fooled; 2047 is the smallest *strong* base-2 pseudoprime. Base 3 gives `1565, 1013`, ending `≠ 1`: witness.

## Complexity
`O(s·β)` modular multiplications for `β`-bit `n`, i.e. `O(s β³)` bit operations. For `n < 2⁶⁴` the 12 bases 2,3,5,…,37 make it fully **deterministic**.

Each WITNESS call is one modular exponentiation plus at most `t ≤ β` squarings, all on `β`-bit numbers. Space `O(1)` numbers. Generating a random `β`-bit prime costs an expected `O(β)` candidates × `O(sβ³)`, i.e. `O(sβ⁴)` bit operations (trial division by small primes first removes most candidates cheaply). Primality is also in deterministic polynomial time (AKS, 2002), but Miller–Rabin is far faster in practice.

## When to use it
Generating primes for [RSA](#/rsa), Diffie–Hellman and DSA parameters; the first step of integer factoring ([Pollard rho](#/pollard_rho)); language libraries' `isProbablePrime`.

## In this implementation
`witness`, randomized `miller_rabin`, deterministic `is_prime` for `u64`, and the Fermat `pseudoprime`. Tests compare with a sieve up to 30 000, show Carmichael numbers fooling Fermat, and check the largest 64-bit prime.

In Python, `miller_rabin(n, s, rng)` handles `n < 4` and even `n` directly and draws each base from `2..n−2` with the repository's seeded `Rng`; `is_prime(n)` first checks divisibility by the 12 base primes (returning `n == p` on a hit) and then runs WITNESS for each of them.

## Exam traps
* WITNESS returns TRUE for "**composite**". A non-witness does not prove primality.
* Error is one-sided: COMPOSITE is never wrong; PRIME may be (with probability `≤ 2^{−s}` for each fixed composite).
* `−1` means `n − 1`, not the integer −1; `x = n − 1` followed by 1 is the *trivial* case.
* `n − 1 = 2ᵗu` needs `u` **odd** — factor out every 2.
* The probability bound is over the random bases, not over random inputs; there are no "bad" composites for Miller–Rabin (unlike Carmichael numbers for Fermat).
* A Carmichael number is caught by Miller–Rabin precisely through a nontrivial square root of 1, as in the 561 example.

## Practice problems
1. Run WITNESS(7, 221) and WITNESS(174, 221). What do they tell you?
   **Solution.** `220 = 2²·55`, `t = 2`, `u = 55`. For `a = 7`: `7⁵⁵ mod 221 = 97`, `97² ≡ 127`, `127² ≡ 217`. Never 1 and the final value is `≠ 1`: witness, so 221 is composite. For `a = 174`: `174⁵⁵ ≡ 47`, `47² ≡ 220 = −1`, `(−1)² = 1`: not a witness (a *strong liar*). One witness is enough; `221 = 13·17`.

2. Apply WITNESS(2, 1729) and use the result to factor 1729.
   **Solution.** `1728 = 2⁶·27`. `2²⁷ mod 1729 = 645`, `645² ≡ 1065`, `1065² ≡ 1`. So 1065 is a nontrivial square root of 1 (it is neither 1 nor 1728): composite. Factors: `gcd(1064, 1729) = 133 = 7·19` and `gcd(1066, 1729) = 13`, so `1729 = 13·133 = 7·13·19`.

3. How many independent bases make the error at most `2^{−80}` using (a) the 1/2 bound, (b) the 1/4 bound?
   **Solution.** (a) `2^{−s} ≤ 2^{−80}` needs `s = 80`. (b) `4^{−s} = 2^{−2s} ≤ 2^{−80}` needs `s = 40`.

4. Why is it pointless to use `a = 1` or `a = n − 1` as a base?
   **Solution.** For `a = 1` every power is 1: the sequence is all ones, never a witness. For `a = n − 1 ≡ −1`, `x₀ = (−1)^u = −1` since `u` is odd, then `x₁ = 1`, …: the 1 is preceded by `−1`, never a witness. Both pass for every odd `n`.

5. Show that if `x² ≡ 1 (mod n)` with `x ≢ ±1`, then `gcd(x − 1, n)` is a nontrivial factor of `n`.
   **Solution.** `n | (x − 1)(x + 1)`. If `gcd(x − 1, n) = 1` then `n | x + 1`, i.e. `x ≡ −1`; if `gcd(x − 1, n) = n` then `x ≡ 1`. Both are excluded, so `1 < gcd(x − 1, n) < n`.
