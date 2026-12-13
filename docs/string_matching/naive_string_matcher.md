# Naive String Matching

## What it is
The **string-matching problem**: given a text `T[1..n]` and a pattern `P[1..m]` over an alphabet Σ, find all **valid shifts** `s` such that `T[s+1..s+m] = P`. Chapter 32 presents several algorithms; the naive one is the baseline.

**Definitions used throughout the chapter.**
- A *shift* $s$ is an integer with $0 \le s \le n-m$. It is **valid** if $T[s+1..s+m] = P$ and **invalid** otherwise. The task is to output *every* valid shift, so overlapping occurrences all count (`aa` occurs in `aaaa` at shifts 0, 1, 2).
- $\Sigma^*$ is the set of all finite strings over Σ, $\varepsilon$ the empty string, $|x|$ the length of $x$, $xy$ concatenation.
- $w \sqsubset x$ ($w$ is a **prefix** of $x$) if $x = wy$ for some $y$; $w \sqsupset x$ ($w$ is a **suffix** of $x$) if $x = yw$. $P_k = P[1..k]$ is the length-$k$ prefix and $P_0 = \varepsilon$; likewise $T_k$. So $s$ is valid iff $P \sqsupset T_{s+m}$.
- Testing whether two length-$k$ strings are equal costs $\Theta(t+1)$ character comparisons, where $t$ is the length of their longest common prefix. Running times in this chapter count **character comparisons**.

## How it works
Slide the pattern across the text and compare character by character at each of the `n − m + 1` possible shifts.

```mermaid
flowchart LR
  T["T = a c a a b c"] --- s0["s=0: a=a, c≠a ✗"]
  T --- s1["s=1: c≠a ✗"]
  T --- s2["s=2: a a b ✓ match"]
  T --- s3["s=3: a b ≠ a ✗"]
```
It wastes information: after a mismatch at shift `s`, it forgets everything learned about the text. Worst case: `T = aⁿ`, `P = aᵐ⁻¹b` forces `m` comparisons at every shift.

### Pseudocode
```text
NAIVE-MATCH(T, P)
  n ← |T| ; m ← |P|
  for s ← 0 to n − m                    // every candidate shift
      j ← 1
      while j ≤ m and P[j] = T[s + j]    // left to right, stop at first mismatch
          j ← j + 1
      if j = m + 1
          report "pattern occurs with shift" s
```
The inner loop is the equality test $P[1..m] = T[s+1..s+m]$ written out so that it stops at the first mismatch.

## Worked example
$T =$ `abaababa` ($n = 8$), $P =$ `aba` ($m = 3$), so there are $n-m+1 = 6$ shifts.

| $s$ | window $T[s+1..s+3]$ | comparisons | result |
|---|---|---|---|
| 0 | `aba` | 3 (a=a, b=b, a=a) | valid |
| 1 | `baa` | 1 (b≠a) | — |
| 2 | `aab` | 2 (a=a, a≠b) | — |
| 3 | `aba` | 3 | valid |
| 4 | `bab` | 1 | — |
| 5 | `aba` | 3 | valid |

Valid shifts $\{0, 3, 5\}$ (the occurrences at 3 and 5 overlap in `ababa`), total $3+1+2+3+1+3 = 13$ comparisons. The repo's `comparisons(b"abaababa", b"aba")` returns 13.

**Worst-case check.** $T = a^{10}$, $P =$ `aaab`: each of the $10-4+1 = 7$ shifts matches `aaa` and then fails on `b`, 4 comparisons each, so $7 \cdot 4 = 28 = (n-m+1)m$ (checked by running the code).

## Correctness
The outer loop examines every $s \in \{0, \dots, n-m\}$. For a fixed $s$ the inner loop keeps the invariant "$P[1..j-1] = T[s+1..s+j-1]$" (true for $j = 1$, preserved by each increment). It exits with $j = m+1$ exactly when all $m$ characters agree, so $s$ is reported iff it is valid. No shift outside $[0, n-m]$ can be valid, because the window would run past an end of $T$.

## Complexity
Matching time `Θ((n − m + 1)m)`, no preprocessing, O(1) space. The later algorithms — [Rabin–Karp](#/rabin_karp), [finite automata](#/finite_automaton_matcher), [KMP](#/kmp) — improve on this to `Θ(n + m)`.

**Derivation.** Shift $s$ costs at most $m$ comparisons, so the total is at most $(n-m+1)m$. On $T = a^n$ with $P = a^{m-1}b$ (or $P = a^m$, where every shift is valid) each shift costs exactly $m$, so the bound is tight: $\Theta((n-m+1)m)$. With $m = \lfloor n/2 \rfloor$ this is $\Theta(n^2)$. The best case is $n-m+1$ comparisons (the first character mismatches at every shift). On random text over an alphabet of size at least 2, a mismatch typically comes after $O(1)$ comparisons per shift, which is why the naive loop is fast on ordinary prose.

The naive matcher is the other algorithms' framework *without* preprocessing: it pays nothing up front, so it learns nothing that would let it skip shifts.

## When to use it
Short patterns or texts, one-off searches where simplicity wins (and where the library's `memchr`/SIMD routines do the heavy lifting).

## In this implementation
Returns every shift (overlapping matches included); `comparisons` counts character comparisons to verify the `(n − m + 1)m` worst case. The matcher itself uses slice equality `t[s:s+m] == p` with 0-based shifts; `comparisons` runs the explicit early-exit loop above, and the demo checks $T = a^{1000}$, $P = a^{99}b$ against $(n-m+1)m = 90100$. When $m > n$ both functions return the empty answer.

## Exam traps
- The number of shifts is $n - m + 1$, not $n$ and not $n - m$.
- Overlapping occurrences are all valid shifts; never jump past a match.
- "$O(nm)$" is a correct upper bound, but the tight bound is $\Theta((n-m+1)m)$, which is linear when $m$ is a constant and also when $m$ is close to $n$.
- Zero preprocessing is the naive matcher's only advantage over the others.

## Practice problems
1. How many character comparisons does the naive matcher make for $T = (ab)^5$ (length 10) and $P =$ `abb`? List the valid shifts.
   **Solution.** Shifts $s = 0, \dots, 7$. Even $s$: window `aba`; a=a, b=b, a≠b, so 3 comparisons. Odd $s$: the window starts with `b`, 1 comparison. Four even and four odd shifts give $4 \cdot 3 + 4 \cdot 1 = 16$. There are no valid shifts.
2. Give inputs on which the naive matcher makes exactly $n-m+1$ comparisons and reports $n-m+1$ matches. What must $m$ be?
   **Solution.** A valid shift costs $m$ comparisons, so $n-m+1$ matches cost at least $(n-m+1)m$ comparisons; equality with $n-m+1$ forces $m = 1$. Example: $T = a^n$, $P =$ `a`.
3. For fixed $n$, which $m$ maximises the worst-case count $(n-m+1)m$, and what is the maximum?
   **Solution.** $f(m) = (n+1)m - m^2$ has $f'(m) = n+1-2m = 0$ at $m = (n+1)/2$, giving $(n+1)^2/4$ (for even $n$ take $m = n/2$ or $n/2+1$, value $n(n+2)/4$). So the worst case is $\Theta(n^2)$ when $m \approx n/2$.
4. Change the pseudocode so that it reports only the *first* valid shift. What is its worst-case running time?
   **Solution.** Return $s$ as soon as $j = m+1$, and return "none" after the loop. The worst case is still $\Theta((n-m+1)m)$: on $T = a^n$, $P = a^{m-1}b$ there is no occurrence and every shift costs $m$.
