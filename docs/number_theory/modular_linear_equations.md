# Modular Linear Equations

## What it is
Solve `a·x ≡ b (mod n)` for `x`. Section 31.4 characterises the solutions with the gcd and [extended Euclid](#/extended_euclid).

**Definitions.** `x ≡ y (mod n)` means `n | (x − y)`; the *residue class* `[x]ₙ` is the set of integers congruent to `x`, and `ℤₙ = {0, 1, …, n−1}` holds one representative of each. "Solve `ax ≡ b (mod n)`" means: list every `x ∈ ℤₙ` with `n | (ax − b)`. Input: integers `a, b` and `n > 0`. Output: the (possibly empty) list of solutions in `ℤₙ`.

## How it works
Let `d = gcd(a, n)` and `(d, x′, y′)` be returned by EXTENDED-EUCLID(a, n), so `ax′ + ny′ = d`.

* If `d ∤ b` there is **no** solution (every combination `ax + ny` is a multiple of `d`).
* If `d | b`, one solution is `x₀ = x′·(b/d) mod n`, and the full set is exactly the `d` residues

  `x_i = x₀ + i·(n/d)  (mod n),  i = 0, 1, …, d−1`.

When `gcd(a, n) = 1` there is a unique solution `x = a⁻¹b mod n`.

```mermaid
flowchart LR
  E["a x ≡ b (mod n)"] --> G["d = gcd(a, n)"]
  G -- "d ∤ b" --> N(["no solutions"])
  G -- "d | b" --> S["x0 = x′(b/d) mod n"] --> L["x_i = x0 + i·n/d, i < d"]
```
(Example: `14x ≡ 30 (mod 100)` has the two solutions `x = 45` and `95`.)

```text
MODULAR-LINEAR-EQUATION-SOLVER(a, b, n)
  (d, x', y') ← EXTENDED-EUCLID(a mod n, n)
  if b mod d ≠ 0
      return ∅                          // no solutions
  x0 ← x'·(b/d) mod n
  return { (x0 + i·(n/d)) mod n : i = 0, 1, …, d−1 }
```

## Correctness
The whole theory is the structure of the multiples of `a` in the additive group `(ℤₙ, +)`.

**Lemma 1 (which right-hand sides are reachable).** The set `⟨a⟩ = {ax mod n : x ∈ ℤ}` equals `⟨d⟩ = {0, d, 2d, …, n − d}`, which has `n/d` elements.
*Proof.* Every `ax mod n = ax − kn` is an integer combination of `a` and `n`, hence a multiple of `d`: `⟨a⟩ ⊆ ⟨d⟩`. Conversely `d = ax′ + ny′ ≡ ax′`, so `d ∈ ⟨a⟩`, and then every multiple `jd ≡ a(jx′)` is too: `⟨d⟩ ⊆ ⟨a⟩`.

So `ax ≡ b` is solvable **iff** `b mod n ∈ ⟨d⟩`, i.e. iff `d | b`.

**Lemma 2 (`x₀` is a solution).** `a·x₀ ≡ a·x′·(b/d) = (ax′)(b/d) ≡ d·(b/d) = b (mod n)`, using `ax′ ≡ d (mod n)`.

**Lemma 3 (exactly `d` solutions).** Since `x ↦ ax mod n` is a homomorphism `ℤₙ → ℤₙ` whose image has `n/d` elements, each value in the image is hit exactly `n/(n/d) = d` times. Concretely, `ax ≡ ax₀` iff `n | a(x − x₀)` iff `(n/d) | (a/d)(x − x₀)` iff `(n/d) | (x − x₀)` (as `gcd(a/d, n/d) = 1`). So the solutions are precisely `x₀ + i·(n/d)`, and the `d` values `i = 0, …, d−1` are distinct modulo `n` because `0 ≤ i·(n/d) < n`.

**Corollaries.** If `gcd(a, n) = 1` the solution is unique, `x = a⁻¹b mod n`. In particular, for prime `n`, every `a ≢ 0` gives a unique solution, and `ax ≡ 1` has a solution exactly when `gcd(a, n) = 1`.

## Worked example
Solve `12x ≡ 18 (mod 42)`.

```text
EXTENDED-EUCLID(12, 42):  42 = 3·12 + 6,  12 = 2·6 + 0   → (d, x', y') = (6, −3, 1)
check: 12·(−3) + 42·1 = −36 + 42 = 6
d = 6 divides 18 ✓            b/d = 3,  n/d = 7
x0 = (−3)·3 mod 42 = −9 mod 42 = 33
solutions: 33, 40, 47→5, 12, 19, 26     → {5, 12, 19, 26, 33, 40}
```
Check one: `12·5 = 60 = 42 + 18` ✓; check another: `12·33 = 396 = 9·42 + 18` ✓. A brute-force scan of `x = 0..41` finds exactly these six.

A no-solution case: `10x ≡ 7 (mod 35)`. `gcd(10, 35) = 5` and `5 ∤ 7`, so none (indeed `10x mod 35` is always one of `0, 5, 10, …, 30`).

A unique-solution case: `7x ≡ 3 (mod 20)`. `gcd = 1`; `7⁻¹ ≡ 3 (mod 20)` (since `21 ≡ 1`), so `x ≡ 3·3 = 9`; check `63 = 3·20 + 3` ✓.

## Complexity
`O(lg n + gcd(a, n))` arithmetic operations (the gcd-many solutions are listed).

`O(lg n)` comes from extended Euclid; writing out `d` solutions costs `O(d)` additions. Deciding solvability and producing *one* solution needs only `O(lg n)` operations (`O(β²)` bit operations for `β`-bit inputs), which is what most applications want. Space `O(1)` beyond the output.

## When to use it
Linear congruential generators, solving for keys in affine ciphers, decoding periodic schedules, and as the building step of the [Chinese remainder theorem](#/chinese_remainder).

Edge cases: `b ≡ 0` always has the solution `x = 0` (and `d` solutions in total); `a ≡ 0` has solutions iff `b ≡ 0`, in which case every `x` works (`d = n`); `n = 1` has the single solution `0`.

## In this implementation
Inputs may be negative (they are reduced first). The tests check **every** `(a, b, n)` with `n < 40` against brute-force enumeration.

The Python `solve(a, b, n)` reduces `x0` modulo `n/d` before listing, so it returns the solutions in increasing order starting from the smallest one (for the example above: `[5, 12, 19, 26, 33, 40]`); it returns an empty list when `d ∤ b`.

## Exam traps
* Dividing both sides by `a` is only legal when `gcd(a, n) = 1`. With `d > 1` you must divide `a`, `b` **and `n`** by `d`: `ax ≡ b (mod n)` ⇔ `(a/d)x ≡ b/d (mod n/d)`, which then has one solution mod `n/d`, i.e. `d` solutions mod `n`.
* The spacing between solutions is `n/d`, not `d`.
* Forgetting to scale: `x′` solves `ax ≡ d`, not `ax ≡ b`; multiply by `b/d`.
* "No solution" is decided by `d | b`, not by whether `a` is invertible.
* Negative `x′` must be reduced `mod n` before listing.

## Practice problems
1. Solve `9x ≡ 6 (mod 30)`.
   **Solution.** `EXT(9, 30) = (3, −3, 1)` (`9·(−3) + 30 = 3`). `3 | 6`, `b/d = 2`, `n/d = 10`. `x₀ = −3·2 mod 30 = 24`. Solutions `24, 34 ≡ 4, 14`, i.e. `{4, 14, 24}`. Check `9·4 = 36 ≡ 6` ✓.

2. An affine cipher encrypts a letter `x ∈ ℤ₂₆` as `y = (15x + 3) mod 26`. Which letter encrypts to `y = 10`?
   **Solution.** `15x ≡ 7 (mod 26)`. `gcd(15, 26) = 1` and `15⁻¹ ≡ 7` (`105 = 4·26 + 1`), so `x ≡ 7·7 = 49 ≡ 23`. Check `15·23 + 3 = 348 = 13·26 + 10` ✓. (Letter 23 is X if A = 0.)

3. For which `b ∈ ℤ₁₀` is `6x ≡ b (mod 10)` solvable, and how many solutions does each have? Solve it for `b = 4`.
   **Solution.** `d = gcd(6, 10) = 2`: solvable iff `b ∈ {0, 2, 4, 6, 8}`, each with exactly 2 solutions. For `b = 4`: `EXT(6, 10) = (2, 2, −1)`, `x₀ = 2·2 = 4`, spacing `10/2 = 5`: `{4, 9}`. Check `24 ≡ 4`, `54 ≡ 4` ✓.

4. Show that `ax ≡ b (mod n)` is equivalent to `(a/d)x ≡ b/d (mod n/d)` when `d = gcd(a, n)` divides `b`, and use it to re-solve Problem 1.
   **Solution.** `n | ax − b` ⇔ `ax − b = kn` ⇔ `(a/d)x − b/d = k(n/d)` ⇔ `(n/d) | (a/d)x − b/d`. For Problem 1: `3x ≡ 2 (mod 10)`; `3⁻¹ ≡ 7 (mod 10)`, so `x ≡ 14 ≡ 4 (mod 10)`, giving `4, 14, 24 (mod 30)` — same as before.

5. Prove that if `p` is prime and `p ∤ a`, the map `x ↦ ax mod p` is a permutation of `ℤₚ`.
   **Solution.** `gcd(a, p) = 1`, so for every `b` the equation `ax ≡ b (mod p)` has exactly one solution (Lemma 3 with `d = 1`). A map from the finite set `ℤₚ` to itself that hits every value exactly once is a bijection.
