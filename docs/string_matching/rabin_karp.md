# Rabin-Karp Algorithm

## What it is
Rabin and Karp (1987) speed up string matching by comparing **numbers** rather than strings. Treat each length-`m` window of the text as a `d`-ary number and compare it with the pattern's value; because comparing machine words is O(1), the only work per shift is updating the number.

**Setting.** Identify the alphabet with digits $\{0, 1, \dots, d-1\}$ where $d = |\Sigma|$ (for bytes, $d = 256$). A string $x_1 x_2 \cdots x_m$ then denotes the base-$d$ number $\sum_{i=1}^m x_i d^{m-i}$. Let $p$ be the value of $P[1..m]$ and $t_s$ the value of the window $T[s+1..s+m]$. Then $s$ is valid **iff** $t_s = p$, since base-$d$ representations are unique. The trouble is that these numbers have $m$ digits and do not fit in a word, so we compute everything **modulo a prime $q$** chosen so that $dq$ fits in a machine word.

## How it works
Let `p` = value of `P` and `tₛ` = value of `T[s+1..s+m]`, both modulo a prime `q`. The next window's value follows from the current one in O(1) — a **rolling hash** (Horner's rule + adjusting the leading digit):

`t_{s+1} = ( d·(tₛ − T[s+1]·h) + T[s+m+1] ) mod q`, with `h = d^{m−1} mod q`.

If `p ≢ tₛ` the window cannot match. If `p ≡ tₛ` it *might*: verify character by character (a **spurious hit** if not equal). With a random large prime the expected number of spurious hits is `O(n/q)`.

```mermaid
flowchart LR
  W0["window 31415…"] -- "roll: remove 2, add 3" --> W1["window next"]
  W1 -- "hash == pattern hash?" --> V{"verify text"}
  V -- yes --> M(["match"])
  V -- no --> SP["spurious hit"]
```

**Why the rolling update is right.** Over the integers, $t_{s+1} = d\,(t_s - d^{m-1} T[s+1]) + T[s+m+1]$: subtract the leading digit's contribution, shift everything one place left (multiply by $d$), and append the new low digit. Reduction mod $q$ commutes with $+$, $-$ and $\times$, so the same identity holds mod $q$ with $h = d^{m-1} \bmod q$. The initial values come from **Horner's rule**, $p = (\cdots((P[1])d + P[2])d + \cdots)d + P[m]$, reducing after every step ([Horner](#/horner)).

### Pseudocode
```text
RABIN-KARP(T, P, d, q)
  n ← |T| ; m ← |P|
  h ← d^(m−1) mod q                 // by repeated multiplication mod q
  p ← 0 ; t ← 0
  for i ← 1 to m                    // preprocessing, Θ(m)
      p ← (d·p + P[i]) mod q
      t ← (d·t + T[i]) mod q
  for s ← 0 to n − m                // matching
      if p = t and P[1..m] = T[s+1..s+m]
          report shift s
      if s < n − m
          t ← (d·(t − T[s+1]·h) + T[s+m+1]) mod q   // take a non-negative remainder
```

## Worked example
Decimal digits, $d = 10$, $q = 11$, $T =$ `7261845261`, $P =$ `261`, $m = 3$. Then $p = 261 \bmod 11 = 8$ and $h = 10^2 \bmod 11 = 1$.

| $s$ | window | update | $t_s$ | outcome |
|---|---|---|---|---|
| 0 | 726 | Horner | 0 | — |
| 1 | 261 | $10(0 - 7) + 1 = -69 \equiv 8$ | 8 | hit, verified: **valid** |
| 2 | 618 | $10(8 - 2) + 8 = 68 \equiv 2$ | 2 | — |
| 3 | 184 | $10(2 - 6) + 4 = -36 \equiv 8$ | 8 | hit, $184 \ne 261$: **spurious** |
| 4 | 845 | $10(8 - 1) + 5 = 75 \equiv 9$ | 9 | — |
| 5 | 452 | $10(9 - 8) + 2 = 12 \equiv 1$ | 1 | — |
| 6 | 526 | $10(1 - 4) + 6 = -24 \equiv 9$ | 9 | — |
| 7 | 261 | $10(9 - 5) + 1 = 41 \equiv 8$ | 8 | hit, verified: **valid** |

Valid shifts $\{1, 7\}$ and one spurious hit, at $s = 3$ ($184 = 16 \cdot 11 + 8$). Each row can be checked directly as window mod 11; the table was reproduced by running the update in Python. Note the negative intermediate values: in C or Rust, `%` of a negative number is negative, so add $q$ (Python's `%` already returns a value in $[0, q)$).

## Correctness
**Invariant:** at the top of iteration $s$, $t \equiv t_s \pmod q$ (from Horner's rule for $s = 0$ and the rolling identity afterwards). If $s$ is valid then $t_s = p$, so $t \equiv p$ and the explicit check succeeds — **no valid shift is ever missed**. Conversely a shift is reported only after the explicit character comparison succeeds, so **no invalid shift is reported**. The hash is only a filter; correctness never depends on how good it is.

## Complexity
Preprocessing `Θ(m)`; matching `Θ((n − m + 1)m)` worst case but **expected `O(n + m)`** with `q ≥ m`.

**Worst case.** $T = a^n$, $P = a^m$: every shift is valid and verified at cost $\Theta(m)$, giving $\Theta((n-m+1)m)$, the same as the [naive matcher](#/naive_string_matcher). An adversary who knows $q$ can also force many spurious hits.

**Expected case.** Assume, heuristically, that reducing mod $q$ behaves like a random map, so an invalid shift is a hit with probability about $1/q$. With $v$ valid shifts the expected cost is
$$O(n) + O\big(m\,(v + n/q)\big),$$
the $O(n)$ for rolling and comparing words, $m$ per verification. If $v = O(1)$ and $q \ge m$ the second term is $O(m + n)$, so the whole run is $O(n + m)$.

**A provable version (companion material).** Fix a large prime $q$ and pick the base $d$ uniformly at random from $\{0, \dots, q-1\}$ instead (characters must be less than $q$). Two different length-$m$ strings $x \ne y$ collide iff $d$ is a root of the nonzero polynomial $\sum_i (x_i - y_i) z^{m-i}$ of degree at most $m-1$ over the field $\mathbb{Z}_q$, which has at most $m-1$ roots. So $\Pr[\text{collision}] \le (m-1)/q$, and the expected number of spurious hits is at most $(n-m+1)(m-1)/q$, i.e. $O(1)$ once $q \ge nm$.

**Space** $O(1)$ beyond the input.

## When to use it
Multiple-pattern search (hash all patterns in a set), plagiarism detection, 2-D pattern matching in images, content-defined chunking (rsync, deduplication), and as the intuition for polynomial rolling hashes ([Horner](#/horner)). The two-dimensional version is worked out in [2D pattern matching](#/two_d_string_matching).

## In this implementation
Base 256 over bytes; the demo contrasts a tiny prime (many spurious hits) with a large one. The book's Figure 32.5 (`q = 13`) is a test; random strings are compared with the [naive matcher](#/naive_string_matcher). The function `rabin_karp(t, p, d, q)` returns the pair (valid shifts, number of spurious hits); `h` is computed with Python's three-argument `pow`, and the verification is a slice comparison.

## Exam traps
- $h = d^{m-1}$, not $d^m$: the leading digit of an $m$-digit window has weight $d^{m-1}$.
- A hash hit is *not* a match. Forgetting the verification turns the algorithm into a Monte Carlo one that can report false matches.
- Unequal hashes *do* prove a mismatch; that is why no valid shift is lost.
- If $q$ divides $d$ then $h \equiv 0$ and $t_s \equiv T[s+m]$: the hash sees only the last character, so almost every window is a hit. Choose $q$ prime and not a divisor of $d$.
- The expected $O(n+m)$ bound needs both a randomness assumption and few valid shifts; the worst case is still $\Theta((n-m+1)m)$.
- Watch for negative remainders and for overflow of $d \cdot q$ in fixed-width arithmetic.

## Practice problems
1. With $d = 10$ and $q = 3$, list the hits, valid shifts and spurious hits for $T =$ `5141762414`, $P =$ `14`.
   **Solution.** $p = 14 \bmod 3 = 2$. Windows 51, 14, 41, 17, 76, 62, 24, 41, 14 have residues 0, 2, 2, 2, 1, 2, 0, 2, 2. Hits at $s = 1, 2, 3, 5, 7, 8$; valid shifts $\{1, 8\}$; spurious hits at $s = 2, 3, 5, 7$ (four). A modulus this small is useless: residues mod 3 only see the digit sum.
2. Same text and pattern with $q = 5$. What goes wrong, and why?
   **Solution.** $h = 10 \bmod 5 = 0$, so the update becomes $t_{s+1} = T[s+m+1] \bmod 5$: the hash is the last digit mod 5. $p = 4$ and the windows ending in 4 (shifts 1, 6, 8) all hit; 24 at $s = 6$ is spurious. Any pattern ending in digit $x$ hits every window ending in $x$ or $x \pm 5$. The cause is $q \mid d$.
3. Give the rolling update for binary strings ($d = 2$) with $m = 3$, $q = 5$, and use it to go from window `101` to window `011` in $T =$ `1011…`.
   **Solution.** $h = 2^2 \bmod 5 = 4$. $t_0 = 5 \bmod 5 = 0$. Then $t_1 = (2(0 - 1 \cdot 4) + 1) \bmod 5 = -7 \bmod 5 = 3$, and indeed $011_2 = 3$.
4. A student proposes skipping verification and reporting every hit, using $q \approx 2^{61}$. Is the result still a correct string matcher? Is it fast?
   **Solution.** It is always $\Theta(n + m)$, but it is no longer always correct: with a fixed $q$ an adversary can construct a colliding window, and even on random inputs a false report has small but nonzero probability (about $n/q$ under the random-map heuristic, at most $(n-m+1)(m-1)/q$ with a random base). That is a Monte Carlo algorithm; the verified version is Las Vegas (always correct, running time random).
5. For $n = 10^6$, $m = 100$, at most 10 valid shifts and $q \approx 10^9$, estimate the expected number of character comparisons spent on verification.
   **Solution.** Expected spurious hits $\approx (n-m+1)/q \approx 10^{-3}$. Verification cost $\approx m(v + n/q) \approx 100 \cdot (10 + 0.001) \approx 1000$ comparisons, negligible next to the $\approx 10^6$ rolling steps.
