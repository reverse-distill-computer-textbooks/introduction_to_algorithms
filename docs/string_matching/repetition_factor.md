# Repetition Factor and the Repetition Matcher

## What it is
For strings `x` and `y`, write `xʳ` for `x` concatenated `r` times. The **repetition factor** `ρ(y)` is the largest `r` such that `y = xʳ` for some string `x`. For instance `ρ(abababab) = 4`, `ρ(abaab) = 1`. Problem 32-1 asks (a) for an `O(|y|)` algorithm for `ρ(y)`, (b) for `ρ*(P) = max_k ρ(Pₖ)` over the prefixes `Pₖ` of a pattern, and (c) to show that the **repetition matcher** is a correct string matcher.

**Related definitions.**
- $x^0 = \varepsilon$ and $x^{r} = x^{r-1}x$. Every non-empty $y$ satisfies $y = y^1$, so $\rho(y) \ge 1$ (the code uses $\rho(\varepsilon) = 0$).
- $y$ is **primitive** if $\rho(y) = 1$. If $y = x^{\rho(y)}$, then $x$ is the **primitive root** of $y$; it is itself primitive.
- A **period** of $y$ is a $p \ge 1$ with $y[i] = y[i+p]$ for all $1 \le i \le |y| - p$. $y$ has period $p$ iff it has a border of length $|y| - p$, so the smallest period is $|y| - \pi[|y|]$, read off the [prefix function](#/kmp).
- $\rho^*(P) = \max_{1 \le k \le m} \rho(P_k)$, the most repetitive prefix of $P$. Always $1 \le \rho^*(P) \le m$.

## How it works
* **ρ(y).** The [prefix function](#/kmp) gives the smallest period `p = n − π[n]`. If `p` divides `n` the string is `(n/p)` copies of its first `p` characters; otherwise it is not a power and `ρ(y) = 1`.
* **ρ\*(P)** is the maximum of that value over all prefixes, obtained in the same pass.
* **REPETITION-MATCHER.** Align the pattern at shift `s`, compare left to right, and stop at the first mismatch (position `q`) or at a full match. Then advance `s` by `max(1, ⌈q/(ρ* + 1)⌉)`. The jump is safe because a match of `q` characters followed by a mismatch cannot be extended by any shift smaller than that: the pattern's repetitive structure would otherwise contradict the definition of `ρ*`. It is simple and uses only `O(1)` extra space — handy when the pattern is highly periodic.

```mermaid
flowchart LR
  A["compare P[0..q) with T[s..s+q)"] --> B{"mismatch at q or full match"}
  B --> C["s += max(1, ⌈q / (ρ* + 1)⌉); q = 0"] --> A
```

### Pseudocode
```text
REP-FACTOR(y)                          REPETITION-MATCH(T, P)
  n ← |y| ; π ← PREFIX-FUNCTION(y)       k ← 1 + ρ*(P) ; s ← 0 ; q ← 0
  p ← n − π[n]                           while s ≤ n − m
  if n mod p = 0                             if T[s+q+1] = P[q+1]
      return n / p                               q ← q + 1
  return 1                                       if q = m: report shift s
                                             if q = m or T[s+q+1] ≠ P[q+1]
                                                 s ← s + max(1, ⌈q/k⌉)
                                                 q ← 0
```
$\rho^*(P)$ is computed by applying the REP-FACTOR test to every prefix $P_k$ with the same π array: $p_k = k - \pi[k]$ and $\rho(P_k) = k/p_k$ if $p_k \mid k$, else 1.

## Correctness
**Why REP-FACTOR is right.** If $p = n - \pi[n]$ divides $n$, then period $p$ forces $y = (y[1..p])^{n/p}$, so $\rho(y) \ge n/p$; a larger factor would need a shorter root, hence a period smaller than $p$, impossible. If $p \nmid n$, suppose $y = x^r$ with $r \ge 2$ and $d = |x|$. Then $d$ is a period with $d \le n/2$, and $p \le d$, so $p + d \le n$. By the periodicity lemma of Fine and Wilf (companion material: periods $p$ and $d$ with $p + d \le n + \gcd(p, d)$ imply period $\gcd(p, d)$), $\gcd(p, d)$ is a period; minimality of $p$ gives $p \mid d \mid n$, a contradiction. So $\rho(y) = 1$.

**Why the matcher's jump is safe (sketch).** Suppose that at shift $s$ the first $q$ characters matched, and some shift $s + d$ with $1 \le d < q/k$ were valid. Then $T[s+d+1..s+q]$ equals both $P[d+1..q]$ (from shift $s$) and $P[1..q-d]$ (from shift $s+d$), so $P_q$ has period $d$. Since $kd < q \le m$, the prefix $P_{kd}$ has period $d$ and length divisible by $d$, so $P_{kd} = (P_d)^{k}$ and $\rho(P_{kd}) \ge k = \rho^*(P) + 1$ — contradicting the definition of $\rho^*$. Hence every shift strictly between $s$ and $s + \lceil q/k \rceil$ is invalid, and the matcher misses no valid shift. It reports only shifts where all $m$ characters were compared equal.

## Worked examples
**Example 1: ρ and ρ\* from π.** For $P =$ `aabaabaab`, $\pi = \langle 0,1,0,1,2,3,4,5,6\rangle$.

| $k$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| $p_k = k - \pi[k]$ | 1 | 1 | 3 | 3 | 3 | 3 | 3 | 3 | 3 |
| $p_k \mid k$? | yes | yes | yes | no | no | yes | no | no | yes |
| $\rho(P_k)$ | 1 | 2 | 1 | 1 | 1 | 2 | 1 | 1 | 3 |

So $\rho(P) = 3$ ($P = (\texttt{aab})^3$) and $\rho^*(P) = 3$. More values: `abcabcabcabc` has $\pi[12] = 9$, period 3, $\rho = 4$; `abaaba` has $\pi[6] = 3$, $\rho = 2$; `ababa` has period 2, which does not divide 5, so $\rho = 1$.

**Example 2: the matcher.** $P =$ `abab`: prefixes give $\rho$ values 1, 1, 1, 2, so $\rho^* = 2$ and $k = 3$. $T =$ `abababbabab` (0-based shifts):

| $s$ | matched $q$ | event | jump $\max(1, \lceil q/3\rceil)$ |
|---|---|---|---|
| 0 | 4 | **match** | 2 |
| 2 | 4 | **match** | 2 |
| 4 | 2 | `ab` then `b` ≠ `a` | 1 |
| 5 | 0 | `b` ≠ `a` | 1 |
| 6 | 0 | `b` ≠ `a` | 1 |
| 7 | 4 | **match** | 2 → $s = 9 > 7$, stop |

Valid shifts $\{0, 2, 7\}$, the same as a naive search; the jumps after full matches are 2, never 4, which is what lets the overlapping occurrence at 2 be found. (Values in both examples were produced by the repo's functions.)

## Complexity
`ρ`, `ρ*`: `O(m)`. Matching: `O(ρ*·n + m)` time in total (the preprocessing being the `O(m)` term), so it is linear when `ρ*` is bounded by a constant, but it degrades as the pattern gets more repetitive — for `P = aᵐ⁻¹b` (so `ρ* = m − 1`) on `T = aⁿ` every jump is 1 and the time is `Θ(nm)`. It is not linear in general — [KMP](#/kmp) or [Boyer–Moore](#/boyer_moore) are the robust choices.

**Derivation of the matching bound.** A phase at shift $s$ that matched $q$ characters costs at most $q + 1$ comparisons and moves $s$ by at least $\max(1, q/k)$. So its cost is at most $k \cdot (\text{jump}) + 1$. Summing over all phases, the jumps add up to less than $n$ and there are at most $n$ phases, giving at most $(k + 1)n = (\rho^* + 2)n$ comparisons. On $T = a^{20}$, $P = a^4b$ ($\rho^* = 4$) the matcher runs 16 phases of 4 matches plus a mismatch each.

**Space** $O(m)$ for π during preprocessing; the matching loop itself needs $O(1)$.

## When to use it
Teaching the structure of periodic strings; quick matching of patterns whose prefixes are not very repetitive (small `ρ*`, for instance most natural-language words), where it is linear with `O(1)` extra space during matching; computing the primitive root of a string (the smallest `x`).

## In this implementation
Tests check `ρ` against its definition on 300 random binary strings and the matcher against the naive matcher on 500 random pattern/text pairs over 2–4 letter alphabets. Functions: `repetition_factor(y)` (returns 0 for the empty string), `max_prefix_repetition(p)` for $\rho^*$ in one pass over π, and `repetition_matcher(p, t)` with 0-based shifts and `k = 1 + ρ*`.

## Exam traps
- The divisor is $\rho^* + 1$, not $\rho^*$. With $k = \rho^*$: $P =$ `bab` has $\rho^* = 1$, and on $T =$ `babab` the match at 0 jumps by 3 and misses the occurrence at 2; with $k = 2$ the jump is 2 and both are found.
- "Smallest period divides $n$" is the test; a string such as `ababa` has period 2 but is primitive.
- $\rho^*$ is a maximum over **prefixes**: `abababb` is primitive, yet $\rho^* = 3$ because of its prefix `ababab`.
- Larger $\rho^*$ means **smaller** jumps and a **slower** matcher, not a faster one.

## Practice problems
1. Compute $\rho$ and $\rho^*$ for `abcabcab` and for `aaaaaaaa`.
   **Solution.** `abcabcab`: $\pi[8] = 5$, period 3, $3 \nmid 8$, so $\rho = 1$; the prefix `abcabc` gives $\rho^* = 2$. `aaaaaaaa`: period 1, $\rho = 8 = \rho^*$.
2. Prove that the primitive root of $y$ is unique and has length $n/\rho(y)$.
   **Solution.** From the correctness argument, $y = x^r$ with $r \ge 2$ forces the smallest period $p$ to divide $|x|$; so every root of $y$ is a power of $y[1..p]$, and the shortest one is $y[1..p]$ itself, of length $p = n/\rho(y)$. Two roots of the same length are both prefixes of $y$, hence equal.
3. Run the repetition matcher for $P =$ `bab` on $T =$ `babab` with the correct $k$ and with $k = \rho^*$.
   **Solution.** $\rho^* = 1$. With $k = 2$: $s = 0$ matches ($q = 3$), jump $\lceil 3/2\rceil = 2$; $s = 2$ matches; output $\{0, 2\}$. With $k = 1$: $s = 0$ matches, jump 3, $s = 3 > 2$: output $\{0\}$, missing shift 2.
4. Give a pattern family with $\rho^* = 1$ and show the matcher is then linear.
   **Solution.** Any pattern whose prefixes are all primitive, e.g. $P = ab^{m-1}$. Then $k = 2$, each phase costing $q + 1$ comparisons moves at least $\max(1, q/2)$, and the bound gives at most $3n$ comparisons.
5. Show that the matcher takes $\Theta(nm)$ time on $T = a^n$, $P = a^{m-1}b$, and reconcile this with the $O(\rho^* n + m)$ bound.
   **Solution.** At every shift $q = m - 1$ characters match before `b` fails, and the jump is $\lceil (m-1)/m \rceil = 1$, so there are $n - m + 1$ phases of $m$ comparisons: $\Theta(nm)$. Here $\rho^* = \rho(a^{m-1}) = m - 1$, so $O(\rho^* n) = O(nm)$ — consistent.
