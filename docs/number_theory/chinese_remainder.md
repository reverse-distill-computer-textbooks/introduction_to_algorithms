# Chinese Remainder Theorem

## What it is
Over 1500 years ago Sun Tzu asked for a number that leaves remainder 2 when divided by 3, 3 by 5 and 2 by 7 (answer 23). The **Chinese remainder theorem (CRT)** says that if the moduli `n₁,…,n_k` are pairwise relatively prime and `n = n₁n₂⋯n_k`, then the map `x ↦ (x mod n₁, …, x mod n_k)` is a **bijection** between `Z_n` and `Z_{n₁} × … × Z_{n_k}` that respects addition and multiplication.

**Statement in full.** Let `n₁, …, n_k` be pairwise relatively prime (`gcd(nᵢ, nⱼ) = 1` for `i ≠ j`) and `n = ∏ nᵢ`. Write `a ↔ (a₁, …, a_k)` with `aᵢ = a mod nᵢ`. Then

1. for every tuple `(a₁, …, a_k)` there is exactly one `a ∈ ℤₙ` with `a ≡ aᵢ (mod nᵢ)` for all `i`;
2. if `a ↔ (aᵢ)` and `b ↔ (bᵢ)` then `(a ± b) mod n ↔ ((aᵢ ± bᵢ) mod nᵢ)` and `ab mod n ↔ (aᵢbᵢ mod nᵢ)` — arithmetic can be done coordinatewise (a *ring isomorphism* `ℤₙ ≅ ℤ_{n₁} × ⋯ × ℤ_{n_k}`).

**Corollaries.** (a) With pairwise coprime moduli, `x ≡ a (mod nᵢ)` for all `i` ⇔ `x ≡ a (mod n)`. (b) Restricted to units, `ℤₙ* ≅ ℤ*_{n₁} × ⋯ × ℤ*_{n_k}`, which is why the [totient](#/euler_totient) is multiplicative. (c) A congruence `f(x) ≡ 0 (mod n)` has as many solutions as the *product* of its solution counts modulo each `nᵢ`; e.g. `x² ≡ 1 (mod n)` has `2ᵏ` solutions when `n` is a product of `k` distinct odd primes — the fact that powers [Miller–Rabin](#/miller_rabin).

## How it works
Reconstruction formula: let `mᵢ = n/nᵢ` and `cᵢ = mᵢ·(mᵢ⁻¹ mod nᵢ)` (the inverse via [extended Euclid](#/extended_euclid)). Then `cᵢ ≡ 1 (mod nᵢ)` and `cᵢ ≡ 0 (mod nⱼ)` for `j ≠ i`, so

`x = Σ aᵢcᵢ  (mod n)`.

For moduli that are **not** coprime, congruences can be merged pairwise: `x ≡ a₁ (mod n₁)` and `x ≡ a₂ (mod n₂)` are consistent iff `gcd(n₁,n₂) | (a₂−a₁)`, and then the solution is unique modulo `lcm(n₁,n₂)`.

```mermaid
flowchart LR
  X["x mod 105"] <--> R["(x mod 3, x mod 5, x mod 7)"]
  R -- "compute modulo small primes in parallel" --> OP["+ , ×"]
  OP --> RES["recombine with CRT"]
```

```text
CRT(a[1..k], n[1..k])                 // n[i] pairwise coprime
  N ← n[1]·n[2]·…·n[k]
  x ← 0
  for i = 1 to k
      m ← N / n[i]
      inv ← MOD-INVERSE(m mod n[i], n[i])     // exists because gcd(m, n[i]) = 1
      x ← (x + a[i]·m·inv) mod N
  return x

MERGE(a1, n1, a2, n2)                 // arbitrary moduli
  (d, p, q) ← EXTENDED-EUCLID(n1, n2)         // n1·p + n2·q = d
  if (a2 − a1) mod d ≠ 0 return NIL           // inconsistent
  t ← ((a2 − a1)/d)·p mod (n2/d)
  return (a1 + n1·t  mod lcm,  lcm)  where lcm = n1·n2/d
```

## Correctness
**Why `cᵢ` works.** For `j ≠ i`, `nⱼ` divides `mᵢ = n/nᵢ`, so `cᵢ ≡ 0 (mod nⱼ)`. And `cᵢ = mᵢ·(mᵢ⁻¹ mod nᵢ) ≡ 1 (mod nᵢ)`. The inverse exists because `mᵢ` is a product of moduli each coprime to `nᵢ` (if `gcd(x, p) = gcd(y, p) = 1` then `gcd(xy, p) = 1`). Then `Σ aⱼcⱼ ≡ aᵢ·1 + Σ_{j≠i} aⱼ·0 = aᵢ (mod nᵢ)` for every `i`.

**Uniqueness (injectivity).** If `x ≡ y (mod nᵢ)` for all `i`, each `nᵢ` divides `x − y`; pairwise coprime divisors have a product that also divides, so `n | x − y`. Hence the map `ℤₙ → ∏ ℤ_{nᵢ}` is injective; both sides have `n` elements, so it is a bijection.

**Arithmetic.** `(x + y) mod nᵢ = ((x mod nᵢ) + (y mod nᵢ)) mod nᵢ`, and likewise for products, because reduction mod `nᵢ` is a ring homomorphism and `nᵢ | n`.

**Merging non-coprime moduli.** We need `a₁ + n₁t ≡ a₂ (mod n₂)`, i.e. the [linear congruence](#/modular_linear_equations) `n₁t ≡ a₂ − a₁ (mod n₂)`. It is solvable iff `d = gcd(n₁, n₂) | (a₂ − a₁)`, and then `t` is unique mod `n₂/d`, so `x = a₁ + n₁t` is unique modulo `n₁·n₂/d = lcm(n₁, n₂)`. Using `n₁p ≡ d (mod n₂)` gives `t = ((a₂ − a₁)/d)·p mod (n₂/d)`.

## Worked example
Find `x` with `x ≡ 3 (mod 4)`, `x ≡ 2 (mod 9)`, `x ≡ 4 (mod 5)`; `n = 180`.

```text
i  nᵢ  aᵢ  mᵢ = 180/nᵢ  mᵢ mod nᵢ  mᵢ⁻¹ mod nᵢ   cᵢ = mᵢ·inv
1   4   3      45           1           1           45
2   9   2      20           2           5          100      (2·5 = 10 ≡ 1 mod 9)
3   5   4      36           1           1           36
x = 3·45 + 2·100 + 4·36 = 135 + 200 + 144 = 479 ≡ 479 − 360 = 119 (mod 180)
```
Check: `119 = 29·4 + 3` ✓, `119 = 13·9 + 2` ✓, `119 = 23·5 + 4` ✓.

**Coordinatewise multiplication** modulo `63 = 7·9`: to get `47·58 mod 63`, map `47 ↔ (5, 2)` and `58 ↔ (2, 4)`; multiply coordinates: `(10 mod 7, 8 mod 9) = (3, 8)`. Recombining `x ≡ 3 (mod 7)`, `x ≡ 8 (mod 9)` gives `17`, and directly `47·58 = 2726 = 43·63 + 17` ✓.

**Non-coprime merge.** `x ≡ 5 (mod 12)`, `x ≡ 11 (mod 18)`: `d = 6`, `6 | 11 − 5` ✓. `EXT(12, 18)` gives `12·(−1) + 18·1 = 6`, so `p = −1`; `t = (6/6)·(−1) mod 3 = 2`; `x = 5 + 12·2 = 29`, unique mod `lcm = 36`. Check `29 mod 12 = 5`, `29 mod 18 = 11` ✓. With `x ≡ 10 (mod 18)` instead, `6 ∤ 5`: inconsistent (`x ≡ 5 (mod 12)` forces `x ≡ 5 (mod 6)`, while `x ≡ 10 (mod 18)` forces `x ≡ 4 (mod 6)`).

## Complexity
`O(k lg² n)` arithmetic for reconstruction; the real benefit is **arithmetic on small residues**.

Per modulus: one big division `n/nᵢ`, one reduction, one extended-Euclid inverse (`O(lg nᵢ)` steps on small numbers) and a multiply-add modulo `n`. With schoolbook big-number arithmetic on `β = lg n` bits, each modulo-`n` operation is `O(β²)` bit operations, so reconstruction is `O(kβ²)` bit operations plus the small inverses. Iterative merging (Garner-style, `x ← x + N·((aᵢ − x)·N⁻¹ mod nᵢ)` with `N` the product so far) avoids the full-size divisions. Going the other way (`x ↦ (x mod nᵢ)`) is `k` reductions.

**RSA speed-up.** For `n = pq` with `β`-bit `n`, decrypting `C^d mod n` costs `~β` multiplications of `β`-bit numbers. Doing it modulo `p` and `q` instead uses exponents `d mod (p−1)` and `d mod (q−1)` of `β/2` bits and numbers of `β/2` bits: two exponentiations each about `(1/2)·(1/4) = 1/8` the cost, total `≈ 1/4` — the "~4×" figure.

## When to use it
Speeding up big-integer / modular computations (RSA decryption with CRT is ~4× faster), multi-modular linear algebra, hash tables with moduli, calendar problems ("every 4 days and every 6 days"), secret sharing.

## In this implementation
`crt` implements the book's formula; `crt_general` merges any congruences. Tests check the bijection for `105 = 3·5·7` and non-coprime cases against brute-force search.

In Python, `crt` returns `(x, n)` or `None` if some `mᵢ` is not invertible (moduli not coprime); `merge` follows the MERGE pseudocode above, and `crt_general` folds it over the list starting from `x ≡ 0 (mod 1)`, returning `None` on the first inconsistency.

## Exam traps
* The basic formula **requires pairwise** coprimality; `gcd(n₁, n₂, n₃) = 1` overall is not enough (`4, 6, 9`).
* `mᵢ⁻¹` is taken **modulo `nᵢ`**, not modulo `n` (it does not exist modulo `n`).
* The answer is a residue class mod `n` (or mod `lcm` when merging) — state the modulus.
* For non-coprime moduli, check consistency `gcd | (a₂ − a₁)` before solving; there may be no solution.
* Number of solutions multiplies: `x² ≡ 1 (mod 15)` has `2·2 = 4` solutions `{1, 4, 11, 14}`, not 2.

## Practice problems
1. Solve `x ≡ 1 (mod 5)`, `x ≡ 2 (mod 7)`, `x ≡ 3 (mod 11)`.
   **Solution.** `n = 385`. `m = 77, 55, 35`; `77 mod 5 = 2`, inverse 3; `55 mod 7 = 6`, inverse 6 (`36 ≡ 1`); `35 mod 11 = 2`, inverse 6 (`12 ≡ 1`). `c = 231, 330, 210`. `x = 231 + 660 + 630 = 1521 ≡ 1521 − 3·385 = 366`. Check: `366 = 73·5 + 1`, `52·7 + 2`, `33·11 + 3` ✓.

2. Compute `2¹⁰⁰ mod 77` using the CRT.
   **Solution.** Mod 7: `2³ = 8 ≡ 1`, `100 = 3·33 + 1`, so `2¹⁰⁰ ≡ 2`. Mod 11: `2¹⁰ ≡ 1` (Fermat), so `2¹⁰⁰ ≡ 1`. Solve `x ≡ 2 (mod 7)`, `x ≡ 1 (mod 11)`: candidates `1, 12, 23, …` (≡ 1 mod 11); `23 mod 7 = 2` ✓. Answer `23`.

3. Bus A leaves on days `≡ 1 (mod 4)`, bus B on days `≡ 3 (mod 6)`. On which days do both leave? What if B ran on days `≡ 2 (mod 6)`?
   **Solution.** `gcd(4, 6) = 2 | 3 − 1`, so consistent and unique mod 12. Days `≡ 1 (mod 4)`: `1, 5, 9`; `9 mod 6 = 3` ✓. Both leave on days `≡ 9 (mod 12)`. With `≡ 2 (mod 6)`: `2 ∤ 1`, never (A's days are odd, B's even).

4. How many solutions does `x² ≡ 1 (mod 105)` have? List them.
   **Solution.** `105 = 3·5·7`; modulo each odd prime there are exactly two roots `±1`, so `2³ = 8`. Combining sign patterns gives `{1, 29, 34, 41, 64, 71, 76, 104}` (e.g. `29 ≡ −1 (mod 3)`, `≡ −1 (mod 5)`, `≡ 1 (mod 7)`; `29² = 841 = 8·105 + 1` ✓).

5. Prove that if `gcd(m, n) = 1` then `φ(mn) = φ(m)φ(n)`.
   **Solution.** Under the CRT bijection `x ↔ (x mod m, x mod n)`, `gcd(x, mn) = 1` iff `gcd(x, m) = 1` and `gcd(x, n) = 1`, i.e. iff both coordinates are units. So units of `ℤ_{mn}` correspond bijectively to pairs (unit mod `m`, unit mod `n`), and there are `φ(m)φ(n)` such pairs.
