# Extended Euclid & Modular Inverses

## What it is
Bézout's identity states that for integers `a, b` there exist integers `x, y` with `ax + by = gcd(a, b)`. **EXTENDED-EUCLID** computes them along with the gcd, in the same `O(lg b)` time as [Euclid's algorithm](#/euclid_gcd).

**Problem.** Input: integers `a, b ≥ 0`. Output: a triple `(d, x, y)` with `d = gcd(a, b) = ax + by`. The coefficients may be zero or negative and are not unique: if `(x, y)` works, so does `(x + k·b/d, y − k·a/d)` for every integer `k`, and these are *all* the solutions.

**Why Bézout holds.** Let `s` be the smallest positive value of `ax + by`. Divide: `a = qs + r` with `0 ≤ r < s`; then `r = a − q(ax + by)` is again a combination, so minimality forces `r = 0`, i.e. `s | a`; likewise `s | b`. So `s ≤ gcd(a, b)`. Conversely `gcd(a, b)` divides every combination, in particular `s`, so `gcd(a, b) ≤ s`. Hence `gcd(a, b) = s` is a combination.

## How it works
Run EUCLID recursively and unwind: if `d = b·x′ + (a mod b)·y′`, then since `a mod b = a − ⌊a/b⌋·b`,

`d = a·y′ + b·(x′ − ⌊a/b⌋·y′)`,

so `(x, y) = (y′, x′ − ⌊a/b⌋·y′)`. Base case: `EXTENDED-EUCLID(a, 0) = (a, 1, 0)`.

**Modular inverse.** If `gcd(a, n) = 1` then `ax + ny = 1`, i.e. `ax ≡ 1 (mod n)`: `x mod n` is the multiplicative inverse `a⁻¹`. If `gcd(a, n) > 1`, no inverse exists. (Example: `99·(−11) + 78·14 = 3`.)

```mermaid
flowchart LR
  A["EXT(99,78)"] --> B["EXT(78,21)"] --> C["EXT(21,15)"] --> D["EXT(15,6)"] --> E["EXT(6,3)"] --> F["EXT(3,0) = (3,1,0)"]
  F -. "unwind: (d, y′, x′−⌊a/b⌋y′)" .-> A
```

Recursive and iterative pseudocode:

```text
EXTENDED-EUCLID(a, b)
  if b = 0 return (a, 1, 0)
  (d, x', y') ← EXTENDED-EUCLID(b, a mod b)
  return (d, y', x' − ⌊a/b⌋·y')

EXT-EUCLID-ITER(a, b)                 // invariant: r0 = a·s0 + b·t0 and r1 = a·s1 + b·t1
  (r0, s0, t0) ← (a, 1, 0)
  (r1, s1, t1) ← (b, 0, 1)
  while r1 ≠ 0
      q ← ⌊r0 / r1⌋
      (r0, r1) ← (r1, r0 − q·r1)
      (s0, s1) ← (s1, s0 − q·s1)
      (t0, t1) ← (t1, t0 − q·t1)
  return (r0, s0, t0)

MOD-INVERSE(a, n)
  (d, x, y) ← EXTENDED-EUCLID(a mod n, n)
  if d ≠ 1 return NIL                 // no inverse
  return x mod n                      // normalize into 0..n−1
```

## Correctness
By induction on the recursion depth (equivalently on `b`). *Base:* `b = 0` gives `a·1 + 0·0 = a = gcd(a, 0)`. *Step:* the recursive call returns `d = gcd(b, a mod b) = gcd(a, b)` (recursion theorem) and `d = b·x′ + (a mod b)·y′`. Substituting `a mod b = a − ⌊a/b⌋b` and regrouping gives `d = a·y′ + b·(x′ − ⌊a/b⌋y′)`, exactly the returned pair.

For the iterative form the invariant `rᵢ = a·sᵢ + b·tᵢ` holds initially (`a = a·1 + b·0`, `b = a·0 + b·1`) and is preserved because the new row is (old row 0) − `q`·(old row 1), a linear operation applied to both sides. The `r` column is exactly Euclid's remainder sequence, so it ends with `r0 = gcd(a, b)`.

**Inverse is unique.** If `ax ≡ 1` and `ax′ ≡ 1 (mod n)`, then `x ≡ x(ax′) = (xa)x′ ≡ x′`. If `d = gcd(a, n) > 1`, every `ax + ny` is a multiple of `d`, so it can never equal 1: no inverse.

## Worked example
`EXTENDED-EUCLID(240, 46)`. Descend (left), then unwind from the bottom (right):

```text
call         ⌊a/b⌋   returns (d, x, y)        check  a·x + b·y
EXT(240,46)    5     (2, −9, 47)              240·(−9) + 46·47 = −2160 + 2162 = 2
EXT(46,10)     4     (2,  2, −9)              46·2   + 10·(−9) = 92 − 90 = 2
EXT(10,6)      1     (2, −1,  2)              10·(−1) + 6·2    = 2
EXT(6,4)       1     (2,  1, −1)              6 − 4            = 2
EXT(4,2)       2     (2,  0,  1)              0 + 2            = 2
EXT(2,0)       –     (2,  1,  0)              base case
```
Each line is obtained from the line below: e.g. from `(2, 2, −9)` and `⌊240/46⌋ = 5` we get `(2, −9, 2 − 5·(−9)) = (2, −9, 47)`. The iterative version produces the same `(s, t)` pairs `(1,−5), (−4,21), (5,−26), (−9,47)` on its way down.

**Inverse of 15 modulo 26** (the decryption key of an affine cipher with multiplier 15): `EXT(15, 26)` returns `(1, 7, −4)`, i.e. `15·7 + 26·(−4) = 105 − 104 = 1`. So `15⁻¹ ≡ 7 (mod 26)`; check `15·7 = 105 = 4·26 + 1` ✓.

## Complexity
`O(lg b)` arithmetic operations.

Exactly one recursive call per Euclid division step, plus `O(1)` extra multiplications and subtractions per step, so the [Lamé bound](#/euclid_gcd) carries over: at most about `1.44 lg b` levels. The coefficients never blow up: one can show `|x| ≤ b/d` and `|y| ≤ a/d` for the returned pair (when `a, b > 0`), so they fit in the same word size as the inputs (signed). Bit complexity `O(β²)` for `β`-bit inputs; space `O(lg b)` recursively, `O(1)` words iteratively.

## When to use it
Solving [modular linear equations](#/modular_linear_equations), the [Chinese remainder theorem](#/chinese_remainder), computing the private exponent in [RSA](#/rsa), division in finite fields (ECC, AES's GF(2⁸)), and solving linear Diophantine equations.

**Linear Diophantine equations.** `ax + by = c` has integer solutions iff `d = gcd(a, b)` divides `c`; then `(x′c/d, y′c/d)` is one solution and the general one adds `(k·b/d, −k·a/d)`.

**Alternative for prime moduli.** If `p` is prime, `a⁻¹ ≡ a^{p−2} (mod p)` by Fermat's little theorem ([modular exponentiation](#/modular_exponentiation)). It needs `p` prime and costs `O(lg p)` multiplications; extended Euclid works for every modulus coprime to `a`.

## In this implementation
`extended_euclid` follows the pseudocode on `i64`; `mod_inverse` normalises negative inputs. Tests assert Bézout's identity on random pairs and the book's `(3, −11, 14)` example.

In the Python mirror `mod_inverse(a, n)` returns `None` when `gcd(a, n) ≠ 1` and otherwise `x mod n`, which is always in `0..n−1` even when `x` came out negative.

## Exam traps
* The returned `x` can be **negative**; reduce `x mod n` before calling it the inverse.
* Bézout coefficients are **not unique**; an exam answer differing by `(b/d, −a/d)` multiples is still correct — check `ax + by` rather than the exact pair.
* In the unwind step the coefficients **swap**: new `x` is the old `y′`. Writing `(x′, y′ − ⌊a/b⌋x′)` is the classic slip.
* An inverse modulo `n` exists iff `gcd(a, n) = 1` — `n` need not be prime (RSA inverts `e` modulo the composite `φ(n)`).
* `a^{p−2}` as an inverse is valid **only** for prime `p`.

## Practice problems
1. Run EXTENDED-EUCLID on `(161, 28)` and verify the result.
   **Solution.** `161 = 5·28 + 21`, `28 = 1·21 + 7`, `21 = 3·7 + 0`. Unwind: `EXT(7,0) = (7,1,0)`; `EXT(21,7) = (7, 0, 1 − 3·0) = (7, 0, 1)`; `EXT(28,21) = (7, 1, 0 − 1·1) = (7, 1, −1)`; `EXT(161,28) = (7, −1, 1 − 5·(−1)) = (7, −1, 6)`. Check: `161·(−1) + 28·6 = −161 + 168 = 7` ✓.

2. Find all integer solutions of `35x + 56y = 21`.
   **Solution.** `EXT(35, 56) = (7, −3, 2)`: `35·(−3) + 56·2 = 7`. Since `7 | 21`, multiply by 3: `(x, y) = (−9, 6)`; check `−315 + 336 = 21` ✓. General solution `x = −9 + 8k`, `y = 6 − 5k` for `k ∈ ℤ` (`56/7 = 8`, `35/7 = 5`), e.g. `k = 2` gives `(7, −4)`: `245 − 224 = 21` ✓.

3. Does 12 have an inverse modulo 18? Modulo 25? Find it where it exists.
   **Solution.** `gcd(12, 18) = 6 ≠ 1`: no inverse (every `12x + 18y` is a multiple of 6). `gcd(12, 25) = 1`: `25 = 2·12 + 1`, so `1 = 25 − 2·12`, i.e. `12·(−2) ≡ 1`, and `12⁻¹ ≡ −2 ≡ 23 (mod 25)`. Check `12·23 = 276 = 11·25 + 1` ✓.

4. Compute `5⁻¹ mod 23` two ways.
   **Solution.** Fermat: `5^{21} mod 23`. Squarings: `5² = 2`, `5⁴ = 4`, `5⁸ = 16`, `5¹⁶ = 256 mod 23 = 3`; `21 = 16 + 4 + 1` so `5^{21} ≡ 3·4·5 = 60 ≡ 14`. Euclid: `23 = 4·5 + 3`, `5 = 1·3 + 2`, `3 = 1·2 + 1`; back-substitute `1 = 3 − 2 = 3 − (5 − 3) = 2·3 − 5 = 2(23 − 4·5) − 5 = 2·23 − 9·5`, so `5⁻¹ ≡ −9 ≡ 14`. Both give 14; check `5·14 = 70 = 3·23 + 1` ✓.

5. Prove that if `(x, y)` satisfies `ax + by = d = gcd(a, b)`, every solution has the form `(x + k·b/d, y − k·a/d)`.
   **Solution.** Let `(x₁, y₁)` be another solution. Subtracting, `a(x₁ − x) = b(y − y₁)`; divide by `d`: `(a/d)(x₁ − x) = (b/d)(y − y₁)`. Because `gcd(a/d, b/d) = 1`, `b/d` divides `x₁ − x`; write `x₁ − x = k·b/d`, then `y − y₁ = k·a/d`. Conversely each such pair works since the added terms cancel: `a·k·b/d − b·k·a/d = 0`.
