# Modular Exponentiation

## What it is
Computing `aᵇ mod n` for huge `b` (hundreds of digits in cryptography) by multiplying `b` times is hopeless. **Repeated squaring** needs only `O(lg b)` multiplications, each on numbers smaller than `n`.

**Problem.** Input: integers `a ≥ 0`, `b ≥ 0`, `n ≥ 1`, each up to `β` bits. Output: `aᵇ mod n ∈ {0, …, n−1}`. Computing `aᵇ` first and reducing at the end is impossible in practice: `aᵇ` has about `b·lg a` bits, i.e. up to `2^β·β` bits. The trick is to reduce after *every* multiplication, so no intermediate exceeds `(n−1)²`, and to reach exponent `b` by doubling rather than by incrementing.

## How it works
Write `b` in binary `⟨b_k, …, b₀⟩`. Process the bits from the most significant: maintain `d = a^c mod n` where `c` is the prefix of `b` read so far. For each bit, **square** (`c → 2c`) and, if the bit is 1, **multiply by `a`** (`c → c+1`):

```
d ← 1
for i = k downto 0:
    d ← d·d mod n
    if bᵢ = 1: d ← d·a mod n
```
Example: `7^560 mod 561` with `560 = 1000110000₂` takes 10 squarings and 3 multiplications and returns 1 (561 = 3·11·17 is a Carmichael number — see [primality testing](#/miller_rabin)).

```mermaid
flowchart LR
  c1["c=1"] -->|"bit 0: square"| c2["c=2"] -->|"bit 0"| c4["c=4"] -->|"bit 0"| c8["c=8"] -->|"bit 1: square, ×a"| c17["c=17"]
```
The same code works for any group (matrices — Fibonacci in `O(lg n)`; elliptic curves — scalar multiplication). Related notions from Section 31.3: the **order** of `a` mod `n` is the least `t > 0` with `aᵗ ≡ 1`; a **primitive root** has order `φ(n)`; Fermat: `a^{p−1} ≡ 1 (mod p)` for prime `p`.

**Right-to-left variant** (scans bits from the least significant; equally fast, popular in software because it needs no bit-length):

```text
MOD-EXP-RL(a, b, n)
  result ← 1 mod n;  base ← a mod n
  while b > 0
      if b is odd: result ← result·base mod n
      base ← base·base mod n            // base = a^(2^j) after j rounds
      b ← ⌊b/2⌋
  return result
```
It uses the identity `aᵇ = ∏_{j : bⱼ = 1} a^{2ʲ}`.

## Correctness
**Invariant (left-to-right).** Let `c` be the integer whose binary representation is the bits `b_k … b_{i+1}` already processed (`c = 0` before the loop). At the start of each iteration, `d = a^c mod n`.
*Initialization:* `c = 0`, `d = 1 = a⁰` (for `n = 1` everything is 0; the code returns 0 then).
*Maintenance:* appending bit `bᵢ` changes the prefix to `c′ = 2c + bᵢ`. Squaring gives `d² ≡ a^{2c}`; multiplying by `a` when `bᵢ = 1` gives `a^{2c+1}`. Reducing mod `n` after each product does not change the residue because `(x mod n)(y mod n) ≡ xy (mod n)`.
*Termination:* after bit `b₀`, the prefix is all of `b`, so `d = aᵇ mod n`.

**Invariant (right-to-left).** After `j` rounds, `base = a^{2ʲ} mod n`, the remaining `b` is `⌊b_original/2ʲ⌋`, and `result = a^{(b_original mod 2ʲ)} mod n`. Each round adds `bⱼ·2ʲ` to the exponent of `result` exactly when the low bit is 1.

## Worked example
`5⁴³ mod 77`, with `43 = 101011₂`:

```text
bit i   bᵢ   square: d ← d² mod 77     multiply if bᵢ = 1     prefix c
  5     1      1² = 1                  1·5 = 5                  1
  4     0      5² = 25                 –                         2
  3     1      25² = 625 ≡ 9           9·5 = 45                  5
  2     0      45² = 2025 ≡ 23         –                        10
  1     1      23² = 529 ≡ 67          67·5 = 335 ≡ 27          21
  0     1      27² = 729 ≡ 36          36·5 = 180 ≡ 26          43
```
Result `26`. Six squarings (the first is trivial) and four multiplications by `a` (four 1-bits). Cross-check via the [CRT](#/chinese_remainder): mod 7, `5⁶ ≡ 1` and `43 ≡ 1 (mod 6)`, so `5⁴³ ≡ 5`; mod 11, `5⁵ = 3125 ≡ 1` and `43 ≡ 3 (mod 5)`, so `5⁴³ ≡ 125 ≡ 4`; and `26 ≡ 5 (mod 7)`, `26 ≡ 4 (mod 11)` ✓.

The right-to-left variant on the same input keeps `(result, base)` = `(5, 5) → (48, 25) → (48, 9) → (38, 4) → (38, 16) → (26, 25)` and also ends with `26`.

## Complexity
`O(β)` modular multiplications, `O(β³)` bit operations for `β`-bit numbers.

**Counting.** If `b` has `k + 1` bits and popcount `h` (number of 1-bits), the loop does `k + 1` squarings and `h` multiplications by `a`: at most `2(k + 1) = O(lg b)` modular multiplications, versus `b − 1` for the naive loop. Each modular multiplication of `β`-bit numbers costs `O(β²)` bit operations with schoolbook multiplication and division, so the total is `O(β³)` when `a, b, n` are all `β` bits. Space: `O(1)` numbers of `O(β)` bits.

**Not optimal in multiplications.** The binary method uses 6 nontrivial products for `a¹⁵` (`a², a³, a⁶, a⁷, a¹⁴, a¹⁵`), but the *addition chain* `1, 2, 3, 6, 12, 15` needs only 5. Finding shortest chains is hard; sliding-window methods (process `w` bits at a time with precomputed odd powers) save a constant factor in practice.

**Uses of Fermat/Euler to shrink exponents.** If `gcd(a, n) = 1`, `aᵇ ≡ a^{b mod φ(n)}` ([totient](#/euler_totient)); for prime `p`, `a^{p−2} ≡ a⁻¹ (mod p)`.

## When to use it
[RSA](#/rsa) encryption/decryption/signing, Diffie–Hellman, [primality tests](#/miller_rabin), discrete-log protocols, hashing.

**Generalization.** Only associativity of the operation is used, so the same loop computes `Mᵇ` for matrices: `[[1,1],[1,0]]¹⁰ = [[89,55],[55,34]] = [[F₁₁, F₁₀],[F₁₀, F₉]]`, giving Fibonacci numbers in `O(lg n)` matrix products; with "addition of points" it is elliptic-curve scalar multiplication.

## In this implementation
`mod_pow` uses `u128` intermediates so any 64-bit modulus is safe; `order` and `primitive_root` illustrate the group structure. Tests compare with the naive power for all small cases.

The Python `mod_pow(a, b, n)` is the left-to-right loop above and returns 0 for `n = 1`; `multiplications(b)` reports `bitlength(b) + popcount(b)`, the count of squarings plus multiplications the loop performs (16 for `b = 1000`).

## Exam traps
* Reduce **after every** multiplication; reducing only at the end defeats the purpose.
* The loop does `β` squarings even for bits that are 0; the number of extra multiplications equals the number of **1-bits**, not the number of bits.
* In fixed-width code, `d·d` overflows unless the word holding it has twice the bits of `n` (hence `u128` for 64-bit moduli).
* "Polynomial time" means polynomial in `lg b`; the naive `b`-step loop is exponential in the input size.
* Exponent reduction modulo `φ(n)` requires `gcd(a, n) = 1`.
* Left-to-right processes the **most** significant bit first; the right-to-left version squares a separate `base`.

## Practice problems
1. Compute `3⁴⁵ mod 50` by left-to-right repeated squaring.
   **Solution.** `45 = 101101₂`. `d`: bit 1: `1 → 3`; bit 0: `9`; bit 1: `81 ≡ 31`, `×3 = 93 ≡ 43`; bit 1: `43² = 1849 ≡ 49`, `×3 = 147 ≡ 47`; bit 0: `47² = 2209 ≡ 9`; bit 1: `81 ≡ 31`, `×3 = 93 ≡ 43`. Answer `43`.

2. How many modular multiplications does MODULAR-EXPONENTIATION perform for `b = 1000`?
   **Solution.** `1000 = 1111101000₂`: 10 bits, 6 ones. So 10 squarings and 6 multiplications by `a`, 16 in all (the very first squaring of `d = 1` is trivial, so 15 do real work), against 999 for the naive loop.

3. Find the last two decimal digits of `7²⁰²⁶`.
   **Solution.** We need `7²⁰²⁶ mod 100`. `7² = 49`, `7⁴ = 2401 ≡ 1 (mod 100)`, so the order of 7 is 4 and `2026 = 4·506 + 2` gives `7²⁰²⁶ ≡ 7² = 49`. Last two digits `49`. (Via Euler: `φ(100) = 40`, `2026 mod 40 = 26`, `7²⁶ = (7⁴)⁶·7² ≡ 49` — same.)

4. Compute `3²⁰⁰ mod 13` with as little work as possible.
   **Solution.** 13 is prime and `13 ∤ 3`, so `3¹² ≡ 1`; `200 mod 12 = 8`, so `3²⁰⁰ ≡ 3⁸`. Even better, `3³ = 27 ≡ 1`, so `3⁸ = 3⁶·3² ≡ 9`. Answer `9`.

5. Prove that MODULAR-EXPONENTIATION uses `Θ(lg b)` multiplications in the worst case and in the best case for `b ≥ 1`.
   **Solution.** It always performs one squaring per bit, i.e. `⌊lg b⌋ + 1` squarings, plus between 1 and `⌊lg b⌋ + 1` multiplications (one per 1-bit; the leading bit is always 1). Total between `⌊lg b⌋ + 2` and `2⌊lg b⌋ + 2`, both `Θ(lg b)`. The best case is a power of two, the worst `b = 2^m − 1`.
