# Euclid's GCD Algorithm

## What it is
The **greatest common divisor** `gcd(a, b)` is the largest integer dividing both. Euclid's algorithm, from about 300 BC, is the oldest non-trivial algorithm still in everyday use.

**Precise definitions.** For integers `a, b`, `d | a` ("`d` divides `a`") means `a = kd` for some integer `k`. A *common divisor* divides both numbers. For `a, b` not both zero, `gcd(a, b)` is the largest common divisor; by convention `gcd(0, 0) = 0`. Facts used below:

* `gcd(a, b) = gcd(b, a) = gcd(|a|, |b|)`, and `gcd(a, 0) = |a|`.
* **Division theorem:** for `b > 0` there are unique `q = ⌊a/b⌋` and `r = a mod b` with `a = qb + r`, `0 ≤ r < b`.
* **gcd as a linear combination:** `gcd(a, b)` is the *smallest positive* element of `{ax + by : x, y ∈ ℤ}`. Consequently every common divisor *divides* the gcd (not merely "is at most" it). [Extended Euclid](#/extended_euclid) finds the `x, y`.
* `a, b` are *relatively prime* when `gcd(a, b) = 1`.

**Problem.** Input: integers `a, b ≥ 0`. Output: `gcd(a, b)`. The input size is the number of bits `β ≈ lg a + lg b`, so "fast" means polynomial in `β`, not in `a`.

## How it works
The recursion theorem `gcd(a, b) = gcd(b, a mod b)` (since any common divisor of `a, b` also divides `a mod b`, and vice versa) with `gcd(a, 0) = a`:

```
EUCLID(a, b):  if b = 0 return a else return EUCLID(b, a mod b)
```
**Running time (Lamé's theorem).** If `a > b ≥ 1` and `b < F_{k+1}` then EUCLID makes fewer than `k` recursive calls; the worst case is two consecutive Fibonacci numbers. Hence `O(lg b)` division steps.

**Binary GCD (Problem 31-1)** avoids division: if both are even, factor out 2; if one is even drop its factors of 2; if both are odd replace the larger by the difference (which is even). Only shifts and subtractions — attractive in hardware without a divider.

```mermaid
flowchart LR
  A["gcd(99, 78)"] --> B["gcd(78, 21)"] --> C["gcd(21, 15)"] --> D["gcd(15, 6)"] --> E["gcd(6, 3)"] --> F["gcd(3, 0) = 3"]
```
Also: `lcm(a,b) = a·b / gcd(a,b)` and `gcd(a₁,…,aₙ)` by folding.

Iterative pseudocode (what the code runs) and the binary variant:

```text
EUCLID-ITER(a, b)
  while b ≠ 0
      (a, b) ← (b, a mod b)
  return a

BINARY-GCD(a, b)                       // a, b ≥ 0
  if a = 0 return b;  if b = 0 return a
  k ← number of trailing zero bits of (a OR b)   // shared power of 2
  strip all factors of 2 from a                  // now a is odd
  loop
      strip all factors of 2 from b              // now b is odd
      if a > b: swap a, b                        // a ≤ b, both odd
      b ← b − a                                  // even (or 0)
      if b = 0 return a · 2^k
```

## Correctness
**Recursion theorem.** Let `r = a mod b = a − qb`. If `d | a` and `d | b` then `d | a − qb = r`. Conversely if `d | b` and `d | r` then `d | qb + r = a`. So `(a, b)` and `(b, r)` have *exactly the same set* of common divisors, hence the same greatest one.

**Termination.** The second argument strictly decreases (`0 ≤ a mod b < b`) and stays non-negative, so it reaches 0; then `gcd(a, 0) = a` is correct.

**Loop invariant (iterative form).** "`gcd(a, b)` equals the gcd of the original inputs." *Initialization:* trivially true. *Maintenance:* the recursion theorem. *Termination:* `b = 0`, so the answer is `gcd(a, 0) = a`.

**Binary GCD** rests on `gcd(2a, 2b) = 2·gcd(a, b)`; `gcd(a, 2b) = gcd(a, b)` when `a` is odd; and `gcd(a, b) = gcd(a, b − a)`. After each subtract-and-strip, `b` is at least halved (the difference of two odd numbers is even), giving `O(lg a + lg b)` iterations.

## Worked example
`gcd(252, 198)`:

```text
252 = 1·198 + 54      gcd(252,198) = gcd(198,54)
198 = 3·54  + 36                   = gcd(54,36)
 54 = 1·36  + 18                   = gcd(36,18)
 36 = 2·18  + 0                    = gcd(18,0) = 18
```
Check: `252 = 2²·3²·7`, `198 = 2·3²·11`, common part `2·3² = 18` ✓. Four division steps; `lcm(252, 198) = 252·198/18 = 2772`.

Worst case, consecutive Fibonacci numbers `gcd(89, 55) = gcd(F₁₁, F₁₀)`: every quotient is 1 except the last, the remainders are `34, 21, 13, 8, 5, 3, 2, 1, 0` — 9 division steps (9 recursive calls), matching Lamé with `k = 10`.

Binary GCD on `(48, 180)`: both divisible by 4 but not both by 8, so `k = 2`. Strip `a`: `48 → 3`. Then `b: 180 → 45`, `45 − 3 = 42 → 21`, `21 − 3 = 18 → 9`, `9 − 3 = 6 → 3`, `3 − 3 = 0`. Answer `3·2² = 12` ✓ (`48 = 2⁴·3`, `180 = 2²·3²·5`).

## Complexity
`O(lg b)` arithmetic steps (`O(lg² b)` bit operations); binary GCD `O(lg a + lg b)` steps of `O(1)` word operations.

**Derivation of Lamé's bound.** Claim, by induction on `k ≥ 1`: if `a > b ≥ 1` and EUCLID(a, b) makes at least `k` recursive calls, then `a ≥ F_{k+2}` and `b ≥ F_{k+1}`.
*Base* `k = 1`: `b ≥ 1 = F₂`, and `a > b` gives `a ≥ 2 = F₃`.
*Step:* EUCLID(b, a mod b) makes at least `k − 1` calls, so by induction `b ≥ F_{k+1}` and `a mod b ≥ F_k`. As `a > b`, `⌊a/b⌋ ≥ 1`, so `a = ⌊a/b⌋·b + (a mod b) ≥ F_{k+1} + F_k = F_{k+2}`.
The contrapositive is Lamé's theorem, and `EUCLID(F_{k+1}, F_k)` makes exactly `k − 1` calls, so the bound is tight. Since `F_k ≈ φᵏ/√5` with `φ = (1+√5)/2 ≈ 1.618`, the number of steps is at most about `log_φ b ≈ 1.44 lg b`.

**A cruder, easier bound.** If `a ≥ b > 0` then `a mod b < a/2`, so every two steps halve the first argument: at most `2 lg a + O(1)` steps (see Practice 5).

Each step divides `β`-bit numbers. Schoolbook division costs `O(β²)` per step, which gives `O(β³)` naively; summing the actual quotient lengths (they add up to `O(β)`) improves the whole run to `O(β²)` bit operations. Space: `O(1)` words iteratively, `O(lg b)` stack frames recursively.

## When to use it
Reducing fractions, modular arithmetic ([extended Euclid](#/extended_euclid)), RSA key generation, lattice reduction, rational reconstruction.

## In this implementation
`gcd`, step counter `gcd_steps` (checks Lamé's bound on Fibonacci inputs), `binary_gcd`, `lcm` and `gcd_many`; tests compare binary and classical results on random 64-bit values.

The Python `gcd` is the iterative loop above; `binary_gcd` finds the shared power of two with the lowest-set-bit trick `x & −x`; `lcm` divides before multiplying (`(a / gcd)·b`) so the intermediate never exceeds the result, and returns 0 when either input is 0.

## Exam traps
* **Input size is `lg a`, not `a`.** Trial division up to `√b` is exponential in the bit length; Euclid is linear in it.
* `gcd(a, 0) = a`, not 0 or "undefined"; `gcd(0, 0) = 0` by convention.
* If `a < b`, the first step merely swaps them (`a mod b = a`): one extra call, not an error.
* Lamé's worst case is *consecutive Fibonacci numbers*, not powers of 2. Watch the index: `EUCLID(F_{k+1}, F_k)` makes `k − 1` recursive calls.
* "Every common divisor divides the gcd" is a theorem (from the linear-combination characterization), stronger than "is at most".
* For `lcm(a, b) = ab/gcd(a, b)`, compute `a/gcd` first to avoid overflow.

## Practice problems
1. Compute `gcd(1001, 770)` with EUCLID, showing each step, then `lcm(1001, 770)`.
   **Solution.** `1001 = 1·770 + 231`; `770 = 3·231 + 77`; `231 = 3·77 + 0`. So `gcd = 77` after three steps, and `lcm = 1001·770/77 = 13·770 = 10010`. Check with `1001 = 7·11·13`, `770 = 2·5·7·11`: common part `7·11 = 77` ✓.

2. Find the pair `a > b ≥ 1` with the smallest `a` for which EUCLID performs exactly 5 division steps.
   **Solution.** Each division step triggers one recursive call, so we need 5 recursive calls. By the Lamé induction, that forces `a ≥ F₇ = 13` and `b ≥ F₆ = 8`. The pair `(13, 8)` achieves it: `13→8→5→3→2→1→0`, five divisions. Answer `(13, 8)` (a brute-force search over all `a < 100` agrees).

3. Prove `gcd(F_{n+1}, F_n) = 1` for all `n ≥ 1`.
   **Solution.** For `n ≥ 3`, `F_{n+1} = F_n + F_{n−1}` with `0 < F_{n−1} < F_n`, so `F_{n+1} mod F_n = F_{n−1}` and `gcd(F_{n+1}, F_n) = gcd(F_n, F_{n−1})`. Repeating, we reach `gcd(F₃, F₂) = gcd(2, 1) = 1`. The cases `n = 1, 2` (`gcd(1,1)`, `gcd(2,1)`) are direct.

4. Run BINARY-GCD on `(84, 126)`.
   **Solution.** `84 = 2²·21`, `126 = 2·63`, so `a OR b` has one trailing zero: `k = 1`. Strip `a`: `21`. Loop: `b = 126 → 63`; `21 ≤ 63`; `b = 42`. Next: `b = 42 → 21`; `b = 21 − 21 = 0`. Return `21·2 = 42`. Check: `84 = 2·42`, `126 = 3·42`, `gcd(2, 3) = 1` ✓.

5. Show that if `a ≥ b > 0` then `a mod b < a/2`, and deduce that EUCLID on `β`-bit inputs makes `O(β)` calls.
   **Solution.** If `b ≤ a/2`: `a mod b < b ≤ a/2`. If `b > a/2`: `⌊a/b⌋ = 1`, so `a mod b = a − b < a/2`. Two steps map `(a, b) → (b, r) → (r, b mod r)` with `r < a/2`, so the first argument halves every two steps. It can halve at most `lg a ≤ β` times before the recursion bottoms out, giving at most `2β + O(1)` calls.
