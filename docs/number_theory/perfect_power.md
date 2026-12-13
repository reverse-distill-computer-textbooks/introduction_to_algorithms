# Perfect-Power Test

## What it is
A positive integer `n` is a **perfect power** if `n = bᵏ` for integers `b > 1` and `k > 1`. Testing this is a classic exercise in Chapter 31 and a required pre-check in primality and factoring algorithms: [Miller–Rabin](#/miller_rabin) works on odd composites, but a prime power such as `p²` hides the factor in a way that some algorithms (for example [Pollard's rho](#/pollard_rho)) handle poorly.

**Problem.** Input: an integer `n ≥ 1` of `β = ⌊lg n⌋ + 1` bits. Output: a pair `(b, k)` with `b ≥ 2`, `k ≥ 2`, `bᵏ = n`, and `k` as large as possible — or "not a perfect power". The answer must be found in time polynomial in `β`; trying every base `b ≤ √n` is exponential. Values below 4 (and 1 in particular) are not perfect powers under this definition.

## How it works
If `n = bᵏ` with `b ≥ 2` then `2ᵏ ≤ n`, so `k ≤ ⌊lg n⌋`. For every candidate `k`:
1. compute the integer root `r = ⌊n^(1/k)⌋` by **binary search** on `r` (compare `rᵏ` with `n` using overflow-safe multiplication);
2. `n` is a `k`-th power iff `rᵏ = n`.

Take the largest `k` that works to get the canonical representation (for example `64 = 2⁶`, not `8²`).

```mermaid
flowchart LR
  N["n"] --> K["for k = ⌊lg n⌋ … 2"] --> R["r = ⌊n^(1/k)⌋ by binary search"] --> T{"rᵏ = n ?"}
  T -- yes --> P["perfect power r^k"]
  T -- no --> K
```

```text
CMP-POW(r, k, n)                      // sign of r^k − n without computing huge powers
  acc ← 1
  repeat k times
      acc ← acc · r
      if acc > n return +1            // early exit keeps acc ≤ r·n
  return (acc < n) ? −1 : 0

KTH-ROOT(n, k)                        // returns ⌊n^(1/k)⌋, n ≥ 1
  lo ← 1;  hi ← n                     // invariant: lo^k ≤ n < (hi+1)^k
  while lo < hi
      mid ← lo + ⌈(hi − lo)/2⌉        // upper middle, so the loop always shrinks
      if CMP-POW(mid, k, n) > 0: hi ← mid − 1
      else: lo ← mid
  return lo

PERFECT-POWER(n)
  if n < 4 return NIL
  for k = ⌊lg n⌋ downto 2
      r ← KTH-ROOT(n, k)
      if r ≥ 2 and CMP-POW(r, k, n) = 0 return (r, k)
  return NIL
```

## Correctness
**Range of `k`.** `b ≥ 2` gives `n = bᵏ ≥ 2ᵏ`, so `k ≤ lg n`; since `k` is an integer, `k ≤ ⌊lg n⌋`. Every possible exponent is tried.

**Binary search invariant.** "`loᵏ ≤ n` and `(hi + 1)ᵏ > n`." *Initialization:* `1ᵏ = 1 ≤ n`, and `(n + 1)ᵏ > n`. *Maintenance:* if `midᵏ > n`, every `r ≥ mid` has `rᵏ > n`, so setting `hi = mid − 1` keeps `(hi + 1)ᵏ > n`; otherwise `midᵏ ≤ n` and setting `lo = mid` keeps `loᵏ ≤ n`. Choosing the *upper* middle guarantees `lo < mid ≤ hi`, so the interval strictly shrinks. *Termination:* `lo = hi` with `loᵏ ≤ n < (lo + 1)ᵏ`, i.e. `lo = ⌊n^{1/k}⌋`. Then `n` is a `k`-th power iff `loᵏ = n`.

**Largest exponent.** Scanning `k` downward and stopping at the first success returns the maximum `k`, hence the smallest base. The canonical form matters because `n = bᵏ` with `k` maximal means `b` itself is not a perfect power.

**Only prime exponents are needed for the yes/no question.** If `n = bᵏ` with `k = k₁k₂` composite, then `n = (b^{k₁})^{k₂}`, a `k₂`-th power for any prime `k₂ | k`. So testing prime `k ≤ lg n` decides *whether* `n` is a perfect power; recovering the largest `k` then needs a little extra work (repeat on the base found).

## Worked example
`n = 7776` (`β = 13` bits, since `2¹² = 4096 ≤ 7776 < 8192`), so `k` runs from `⌊lg 7776⌋ = 12` down to 2:

```text
k     12   11   10    9    8    7    6    5
⌊n^(1/k)⌋  2    2    2    2    3    3    4    6
r^k  4096 2048 1024  512 6561 2187 4096 7776  ← equal: n = 6⁵
```
Answer `(6, 5)`. Inside `KTH-ROOT(7776, 5)` with `hi = n` the search takes 13 halvings (`mid = 3889, 1945, …, 8, 4, 6, 7`), ending with `lo = 6`.

With a tight starting bracket the search is tiny: `⌊n^{1/k}⌋` lies in `[2^{⌊(β−1)/k⌋}, 2^{⌈β/k⌉}]`, here `[4, 8]`. Then `mid = 6`: `6⁵ = 7776 ≤ n`, `lo = 6`; `mid = 7`: `7⁵ = 16807 > n`, `hi = 6`. Done in 2 steps.

A negative case: `n = 72 = 2³·3²`. `k` from 6 to 2 gives roots `2, 2, 2, 4, 8` with powers `64, 32, 16, 64, 64` — never 72, so not a perfect power (the exponents 3 and 2 in the factorization have gcd 1).

## Complexity
`⌊lg n⌋` exponents × `O(lg n)` binary-search steps × `O(lg n)` multiplications: polynomial in the input length `β = lg n`, namely `O(β³)` arithmetic steps.

The early exit in CMP-POW keeps every intermediate below `r·n < n²`, i.e. at most `2β` bits, so each multiplication is `O(β²)` bit operations with schoolbook arithmetic and the whole test is `O(β⁵)` bit operations — crude but polynomial. Improvements: start each search from the bracket `[2^{⌊(β−1)/k⌋}, 2^{⌈β/k⌉}]` (`O(β/k)` steps), compute `rᵏ` by [repeated squaring](#/modular_exponentiation) with an overflow check (`O(lg k)` multiplications), and test only prime `k`; this brings the arithmetic cost down to roughly `O(β lg β)` operations. Newton's iteration for `k`-th roots converges quadratically and is what libraries use. Space `O(β)` bits.

## When to use it
As the first step of deterministic primality tests (AKS begins with this very test), when preparing RSA moduli (a modulus `p²` is insecure), and in factoring programs.

Another reason it appears in the theory: the argument that [Miller–Rabin](#/miller_rabin) has many witnesses splits `n` into coprime parts, and the structure of `ℤ*` differs for prime powers; general factoring pipelines therefore peel off perfect powers before anything else.

## In this implementation
`kth_root` and `perfect_power` use checked arithmetic so that values up to `2⁶⁴ − 1` are safe. Tests compare against exhaustive search for all `n < 6000` and check large cases such as `3²⁰` and `2⁶²`.

The Python `kth_root(n, k)` searches the whole range `[1, n]` (the simple version above), `_cmp_pow` is CMP-POW, and `perfect_power(n)` returns `None` for `n < 4` and otherwise the pair with the largest exponent, e.g. `perfect_power(64) = (2, 6)` and `perfect_power(7776) = (6, 5)`.

## Exam traps
* Using floating point `round(n ** (1/k))` is wrong for large `n` (53-bit mantissas); always verify with exact integer arithmetic.
* The exponent bound is `⌊lg n⌋` (base 2 is the smallest base), not `√n`.
* Computing `midᵏ` without an early exit overflows fixed-width integers, or wastes time on numbers of `k·β` bits.
* `1 = 1ᵏ` and small `n < 4` are not perfect powers with this definition (`b > 1`).
* "Largest `k`" and "some `k`" differ: `64` is `8²`, `4³` and `2⁶`; the canonical answer is `(2, 6)`.

## Practice problems
1. Decide whether `3125` and `1729` are perfect powers.
   **Solution.** `3125`: `β = 12`, `k ≤ 11`. For `k = 5`, binary search gives `⌊3125^{1/5}⌋ = 5` and `5⁵ = 3125`; no larger `k` works (`k = 11..8` give root 2 and powers `≤ 2048`, `k = 7` gives `3⁷ = 2187`, `k = 6` gives `3⁶ = 729`), so `(5, 5)`. `1729 = 7·13·19` is squarefree, so it cannot be `bᵏ` with `k ≥ 2`; `β = 11`, and the algorithm's roots for `k = 10..2` (`2, 2, 2, 2, 3, 4, 6, 12, 41`) never give back 1729.

2. Show that testing only prime exponents suffices to decide whether `n` is a perfect power.
   **Solution.** If `n = bᵏ` and `q` is a prime factor of `k`, then `n = (b^{k/q})^q` with `b^{k/q} ≥ 2`. So a perfect power is always a `q`-th power for some prime `q ≤ k ≤ lg n`; conversely a `q`-th power is a perfect power by definition.

3. How many iterations does KTH-ROOT perform for `n = 10⁶`, `k = 3`, with `hi = n` versus with the bracket `[2^{⌊(β−1)/3⌋}, 2^{⌈β/3⌉}]`?
   **Solution.** `10⁶` has `β = 20` bits. With `[1, 10⁶]` the interval of about `2²⁰` values halves each step: 20 iterations. The bracket is `[2⁶, 2⁷] = [64, 128]`, 65 values: 6 iterations (at most `⌈lg 65⌉ = 7`). Both return `100`.

4. Given the prime factorization `n = ∏ pᵢ^{eᵢ}`, characterize when `n` is a perfect power and find the largest `k`.
   **Solution.** `n = bᵏ` iff `k` divides every exponent `eᵢ`. So `n` is a perfect power iff `g = gcd(e₁, e₂, …) ≥ 2`, and the largest `k` is `g` with `b = ∏ pᵢ^{eᵢ/g}`. Example: `7776 = 2⁵·3⁵`, `g = 5`, `b = 6`; `72 = 2³·3²`, `g = 1`, not a perfect power. (The algorithm avoids factoring, which is the point.)

5. Prove that CMP-POW never handles a number larger than `r·n`.
   **Solution.** Before each multiplication `acc ≤ n` (otherwise we would already have returned). After multiplying, `acc ≤ n·r`. If that exceeds `n` we return immediately, so no further growth happens. Hence every intermediate is at most `r·n ≤ n²`.
