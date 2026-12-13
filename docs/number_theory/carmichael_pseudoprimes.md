# Pseudoprimes and Carmichael Numbers

## What it is
**Fermat's little theorem** says that if `p` is prime then `a^(p−1) ≡ 1 (mod p)` for all `a` not divisible by `p`. Section 31.8 asks whether the converse can be used as a primality test: declare `n` prime when `2^(n−1) ≡ 1 (mod n)`. It almost works. A composite that passes is a **base-`a` pseudoprime**; the smallest base-2 pseudoprime is `341 = 11·31`. Worse, **Carmichael numbers** (smallest: `561 = 3·11·17`) are composite yet satisfy the congruence for *every* `a` coprime to `n`, so no choice of base within the coprime residues can expose them.

**Vocabulary.** For an integer `n > 1` and a base `a` with `1 ≤ a < n`:

* `a` is a **Fermat witness** for `n` if `a^{n−1} ≢ 1 (mod n)`. A witness proves `n` composite (a prime would satisfy Fermat).
* `a` is a **Fermat liar** for composite `n` if `a^{n−1} ≡ 1 (mod n)`; then `n` is a *base-`a` pseudoprime*.
* `n` is a **Carmichael number** if it is composite and every `a` with `gcd(a, n) = 1` is a liar.

Bases sharing a factor with `n` are always witnesses (if `d = gcd(a, n) > 1` then `a^{n−1}` is a multiple of `d` modulo `n`, never 1) — but for `n = pq` with large `p, q` such bases are a vanishing fraction, so they do not rescue the test.

## How it works
* **PSEUDOPRIME test:** compute `a^(n−1) mod n` by [modular exponentiation](#/modular_exponentiation); answer "prime?" when the result is 1. Never wrong for primes; wrong for rare composites.
* **Korselt's criterion** characterises Carmichael numbers without testing every base: `n` is Carmichael iff it is composite, **squarefree**, and `(p − 1) | (n − 1)` for each prime `p | n`. For `561`: `2|560`, `10|560`, `16|560`.
* There are infinitely many Carmichael numbers (Alford–Granville–Pomerance, 1994), so Fermat's test alone is not a reliable primality test; the strong test of [Miller–Rabin](#/miller_rabin) closes the gap by also looking at square roots of 1.

```mermaid
flowchart LR
  A["n composite"] --> B{"gcd(a,n)=1 and aⁿ⁻¹≡1 ?"}
  B -- "some a fails" --> C["exposed (Fermat witness)"]
  B -- "all coprime a pass" --> D["Carmichael number"]
```

```text
PSEUDOPRIME(n)                        // base-2 Fermat test, n > 2
  if MODULAR-EXPONENTIATION(2, n−1, n) ≠ 1
      return COMPOSITE                // definitely
  return PRIME                        // hopefully

IS-CARMICHAEL-KORSELT(n)
  if n < 4 or n is prime return FALSE
  factor n by trial division
  if some p² | n return FALSE                     // not squarefree
  if some prime p | n has (n−1) mod (p−1) ≠ 0 return FALSE
  return TRUE
```

## Correctness and theory
**One-sided error.** If PSEUDOPRIME says COMPOSITE it is right, because primes satisfy Fermat's little theorem. If it says PRIME it can be wrong only on base-2 pseudoprimes.

**Non-Carmichael composites are easy to expose.** Let `n` be composite and let `L = {a ∈ ℤₙ* : a^{n−1} ≡ 1}` be the Fermat liars. `L` contains 1 and is closed under multiplication (`(ab)^{n−1} = a^{n−1}b^{n−1}`), so it is a subgroup of `ℤₙ*` ([modular groups](#/modular_groups)). If `n` is **not** Carmichael, some unit is a witness, so `L` is a *proper* subgroup and by Lagrange `|L| ≤ φ(n)/2`. Hence a random base exposes such an `n` with probability at least 1/2, and `s` independent bases leave error at most `2^{−s}`. Carmichael numbers are exactly where this argument breaks (`L = ℤₙ*`).

**Korselt, "if" direction.** Let `n = p₁p₂⋯p_k` be squarefree with `(pᵢ − 1) | (n − 1)` for all `i`, and `gcd(a, n) = 1`. By Fermat, `a^{pᵢ−1} ≡ 1 (mod pᵢ)`; raising to the power `(n−1)/(pᵢ−1)` gives `a^{n−1} ≡ 1 (mod pᵢ)` for each `i`, and by the [CRT](#/chinese_remainder) `a^{n−1} ≡ 1 (mod n)`.

**Korselt, "only if" direction (sketch).** If `p² | n`, the unit `1 + p` has order `p` modulo `p²`; lift it by the CRT to a unit `a` mod `n` that is `≡ 1` on the other prime-power parts. `a^{n−1} ≡ 1` would force `p | n − 1`, impossible since `p | n`. If `(p − 1) ∤ (n − 1)` for some `p | n`, lift a primitive root `g` mod `p` the same way; `g^{n−1} ≡ 1 (mod p)` would need `(p − 1) | (n − 1)`.

**Shape of Carmichael numbers.** They are odd: an even squarefree composite has an odd prime factor `p`, and the even number `p − 1` cannot divide the odd `n − 1`. They have at least three prime factors: if `n = pq` with `p < q`, then `n − 1 = p(q − 1) + (p − 1)`, so `(q − 1) | (n − 1)` would force `(q − 1) | (p − 1)`, impossible as `0 < p − 1 < q − 1`. A classical family: if `6k+1`, `12k+1`, `18k+1` are all prime, their product is Carmichael (Chernick), e.g. `k = 1` gives `7·13·19 = 1729`.

**How often does base 2 lie?** Base-2 pseudoprimes are rare: below 1000 they are only `341, 561, 645`. For a *randomly chosen* large odd `n`, a pass of PSEUDOPRIME makes compositeness very unlikely, which is why the plain test is acceptable for generating random primes; it is the *adversarial* inputs (Carmichael numbers, chosen pseudoprimes) that defeat it.

## Worked example
**341 is a base-2 pseudoprime but not Carmichael.** `341 = 11·31`. Mod 11: `2¹⁰ ≡ 1` and `340 = 34·10`, so `2³⁴⁰ ≡ 1`. Mod 31: `2⁵ = 32 ≡ 1` and `340 = 68·5`, so `2³⁴⁰ ≡ 1`. By the CRT, `2³⁴⁰ ≡ 1 (mod 341)`: base 2 lies. Korselt fails (`30 ∤ 340`), and base 3 is a witness: `3³⁴⁰ mod 341 = 56 ≠ 1`. Of the `φ(341) = 300` units, 100 are liars — within the bound `φ/2 = 150`.

**1105 is Carmichael.** `1105 = 5·13·17` is squarefree and `1104 = 2⁴·3·23` is divisible by `4`, `12` and `16`. So every one of the `φ(1105) = 4·12·16 = 768` units is a liar (brute force confirms 768).

**A small composite: 15.** Units `{1, 2, 4, 7, 8, 11, 13, 14}`; `a¹⁴ mod 15` equals 1 exactly for `a ∈ {1, 4, 11, 14}`. The liars form the subgroup `{1, 4, 11, 14}` of size `4 = φ(15)/2`, and base 2 is a witness (`2¹⁴ = 16384 ≡ 4`).

## Complexity
One Fermat test: `O(lg n)` multiplications modulo `n`. Korselt's check by trial division: `O(√n)`.

In bit operations a Fermat test is `O(β³)` for `β = lg n`, and `s` bases cost `O(sβ³)`. Checking Carmichael-ness by the definition (all units) costs `Θ(n lg n)` multiplications — only feasible for small `n`, which is how the tests cross-check Korselt.

## When to use it
To understand why probabilistic primality tests need the *strong* variant, and to build test suites for primality code: Carmichael numbers are the standard adversarial inputs.

## In this implementation
Tests check that the definition (all coprime bases) agrees with Korselt's criterion for all `n < 3000`, reproduce the classical lists (`341, 561, 645` and the seven Carmichael numbers below `10⁴`), and verify that primes pass for every base.

The seven Carmichael numbers below `10⁴` are `561, 1105, 1729, 2465, 2821, 6601, 8911`. In Python, `fermat_passes(n, a)` is the single-base test, `base2_pseudoprimes(limit)` lists composites passing base 2, and `is_carmichael_korselt` factors by trial division and rejects as soon as it sees a square factor or a `(p − 1) ∤ (n − 1)`.

## Exam traps
* "Pseudoprime" always means **composite**; a prime is not a pseudoprime.
* A base-`a` pseudoprime is specific to `a`: 341 fools base 2 but not base 3; 91 fools base 3 but not base 2.
* Carmichael numbers fool every **coprime** base — bases sharing a factor still expose them, but finding one is as hard as factoring.
* The "at least half the bases expose it" bound holds only for **non-Carmichael** composites. For Carmichael numbers the Fermat test has no such guarantee; that is the reason for Miller–Rabin.
* Korselt needs *squarefree*: `(p − 1) | (n − 1)` alone is not enough.

## Practice problems
1. Show that `1729` is a Carmichael number.
   **Solution.** `1729 = 7·13·19` (squarefree, composite). `1728 = 2⁶·3³` is divisible by `6`, `12` and `18`. By Korselt, 1729 is Carmichael.

2. Show that 91 is a base-3 pseudoprime and that base 2 exposes it.
   **Solution.** `91 = 7·13`. Mod 7: `3⁶ ≡ 1`, `90 = 15·6`, so `3⁹⁰ ≡ 1`; mod 13: `3³ = 27 ≡ 1`, `90 = 30·3`, so `3⁹⁰ ≡ 1`. Hence `3⁹⁰ ≡ 1 (mod 91)`. For base 2: mod 13, `2¹² ≡ 1` and `90 ≡ 6 (mod 12)`, so `2⁹⁰ ≡ 2⁶ = 64 ≡ 12 ≡ −1 (mod 13)`; thus `2⁹⁰ ≢ 1 (mod 91)` (it is 64).

3. Prove that no number of the form `pq` (two distinct primes) is a Carmichael number.
   **Solution.** Suppose `p < q` and `n = pq` is Carmichael. By Korselt `(q − 1) | (n − 1)`. But `n − 1 = pq − 1 = p(q − 1) + (p − 1)`, so `(q − 1) | (p − 1)`, contradicting `0 < p − 1 < q − 1`.

4. `45 = 3²·5`. How many Fermat liars does it have, and what does that say about Carmichael numbers?
   **Solution.** `a⁴⁴ ≡ 1 (mod 45)` requires it mod 9 and mod 5. Mod 5, `a⁴ ≡ 1` and `4 | 44`: always true. Mod 9 the unit group is cyclic of order 6, and `a⁴⁴ = a^{44 mod 6} = a²`, which is 1 only for the 2 elements of order dividing 2. So liars = `2·4 = 8` of the `φ(45) = 24` units (brute force agrees). A non-squarefree `n` always has many witnesses — consistent with Korselt's squarefree requirement.

5. If you test a random odd `n` with `s` random bases and every base passes the Fermat test, why can't you conclude "prime with probability `≥ 1 − 2^{−s}`" for every `n`?
   **Solution.** The bound `|L| ≤ φ(n)/2` needs `n` to be non-Carmichael. For a Carmichael `n`, every coprime base passes, so the only way to catch it is to hit a base sharing a factor with `n`, whose probability is `1 − φ(n)/n`, which can be tiny (for `n = 561`, `1 − 320/561 ≈ 0.43`, but for a Carmichael number with three huge prime factors it is negligible). Miller–Rabin repairs this.
