# Boyer-Moore Algorithm

## What it is
Boyer and Moore (1977) noticed that comparing the pattern **right to left** allows large skips: a mismatch near the end of the pattern says a lot about where it could possibly match. In practice the algorithm is *sublinear* — it often examines only about `n/m` text characters — which makes it the fastest general-purpose matcher for long patterns over large alphabets. It was covered in Section 34.5 of the first edition (the second edition removed it).

**Notation (1-based).** At shift $s$ the pattern is compared with $T[s+1..s+m]$ from $j = m$ down to $j = 1$. A *mismatch at $j$* means $P[j+1..m] = T[s+j+1..s+m]$ (the matched **good suffix**, possibly empty) but $P[j] \ne T[s+j]$ (the text character $T[s+j]$ is the **bad character**).

- **Last-occurrence function** $\lambda[c] = \max\{k : 1 \le k \le m,\ P[k] = c\}$, and $\lambda[c] = 0$ if $c$ does not occur in $P$.
- **Good-suffix shift** $\gamma[j]$ for $0 \le j \le m$ ($j = 0$ means "full match"). Write $x \sim y$ if one of $x, y$ is a suffix of the other.
  - *Weak form:* $\gamma[j] = m - \max\{k : 0 \le k < m,\ P[j+1..m] \sim P_k\}$ — slide to the nearest place where what we matched agrees with the pattern again (either the good suffix reappears ending at position $k$, or a prefix $P_k$ is a suffix of the good suffix).
  - *Strong form:* additionally, when the good suffix reappears entirely inside $P$ at $P[k-m+j+1..k]$, require the character before it, $P[k-m+j]$, to differ from $P[j]$ (otherwise the same mismatch would happen again).

## How it works
Align the pattern at shift `s`, compare from the last character backwards. On a mismatch (or after a full match) slide the pattern by the larger of two heuristics:

* **Bad-character heuristic**: if the text character `c` that caused the mismatch at pattern position `j` occurs last at position `λ[c]` in `P`, shift by `max(1, j − λ[c])` so that `P[λ[c]]` lines up with it (or past it if `c ∉ P`).
* **Good-suffix heuristic**: after matching a suffix `P[j+1..m]`, shift to the next position where this suffix occurs in `P` preceded by a *different* character (or where a prefix of `P` matches a tail of the suffix). Preprocessing via the border array takes `O(m)`.

```mermaid
flowchart LR
  A["T:  … x x x x c a b c …"] --> B["P:        a b c b a b c"]
  B -->|"mismatch c ≠ b at j"| C["bad char: align last 'c' in P with text 'c'"]
  B -->|"suffix 'bc' matched"| D["good suffix: align earlier 'bc'"]
```

### Pseudocode
```text
BOYER-MOORE(T, P)
  compute λ[c] for every c ∈ Σ         // Θ(m + |Σ|)
  compute γ[0..m]                      // Θ(m) with a border array
  s ← 0
  while s ≤ n − m
      j ← m
      while j > 0 and P[j] = T[s + j]  // right to left
          j ← j − 1
      if j = 0
          report shift s
          s ← s + γ[0]                 // γ[0] = m − π[m], the smallest period
      else
          s ← s + max(γ[j], j − λ[T[s + j]])
```
**Why both shifts are safe.** Bad character: any shift smaller than $j - \lambda[c]$ would put a pattern character other than $c$ — one *after* its last $c$ — under the text character $c$ (if $j - \lambda[c] \le 0$ this rule says nothing and the good-suffix rule, which is always at least 1, takes over). Good suffix: any smaller shift would put a different pattern substring under the already-matched text $P[j+1..m]$, or (strong form) the same character $P[j]$ under the text character that just mismatched it. Since neither skipped range can contain a valid shift, taking the **maximum** is safe.

## Worked example 1: the bad-character rule does the work
$T =$ `a rose is a rose is a rose` ($n = 26$), $P =$ `rose` ($m = 4$). $\lambda$: r→1, o→2, s→3, e→4, everything else 0. $\gamma = \langle 4,4,4,4,1\rangle$ (`rose` has no border, so after a full match it moves 4).

| $s$ | first comparison from the right | result | shift |
|---|---|---|---|
| 0 | $P[4]$=e vs $T[4]$=o | mismatch, $j = 4$ | $4 - \lambda[o] = 2$ |
| 2 | `rose` vs $T[3..6]$ | **match** (4 comparisons) | $\gamma[0] = 4$ |
| 6 | e vs space | mismatch | $4 - 0 = 4$ |
| 10 | e vs o | mismatch | 2 |
| 12 | — | **match** | 4 |
| 16 | e vs space | mismatch | 4 |
| 20 | e vs o | mismatch | 2 |
| 22 | — | **match** | 4 → $s = 26 > 22$, stop |

Valid shifts $\{2, 12, 22\}$ using $1+4+1+1+4+1+1+4 = 17$ comparisons; the naive matcher needs 32 on the same input. Fewer comparisons than text characters, even though three matches (12 comparisons) were reported. (Both counts come from running the repo's `boyer_moore` and `comparisons` functions.)

## Worked example 2: computing γ and using it
$P =$ `bcabcab` ($m = 7$), $\lambda$: a→6, b→7, c→5. Strong good-suffix table:

| $j$ | good suffix $P[j+1..m]$ | reasoning | $\gamma[j]$ |
|---|---|---|---|
| 7 | ε | nothing matched: move 1 | 1 |
| 6 | `b` | `b` at $P[4]$ is preceded by `a` = $P[6]$, excluded; `b` at $P[1]$ has nothing before it | $7 - 1 = 6$ |
| 5 | `ab` | `ab` at $P[3..4]$ preceded by `c` = $P[5]$, excluded; longest prefix of $P$ that is a suffix of `ab` is `b` | $7 - 1 = 6$ |
| 4 | `cab` | `cab` at $P[2..4]$ preceded by `b` = $P[4]$, excluded; prefix `b` again | 6 |
| 3 | `bcab` | reappears at $P[1..4]$, nothing before it | $7 - 4 = 3$ |
| 0–2 | longer suffixes | longest border of $P$ is `bcab` | $7 - 4 = 3$ |

Run on $T =$ `abcaxbcabcbabcab` ($n = 16$):
- $s = 0$: $P[7]$=b vs $T[7]$=c, mismatch at $j = 7$: $\max(\gamma[7], 7 - \lambda[c]) = \max(1, 2) = 2$.
- $s = 2$: `bcab` matches $T[6..9]$, then $P[3]$=a vs $T[5]$=x: $\max(\gamma[3], 3 - 0) = 3$.
- $s = 5$: $P[7]$=b vs $T[12]$=a: $\max(1, 7 - 6) = 1$.
- $s = 6$: `ab` matches, then $P[5]$=c vs $T[11]$=b: bad character gives $5 - 7 = -2$, good suffix gives $\gamma[5] = 6$. Shift 6, $s = 12 > 9$: stop.

No occurrence, found with 10 comparisons on 16 characters; step $s = 6$ shows the good-suffix rule rescuing a useless bad-character shift. The repo's `good_suffix_shift(b"bcabcab")` returns `[3, 3, 3, 3, 6, 6, 6, 1]` (index = $j$), matching the table.

## Complexity
Preprocessing `O(m + |Σ|)`. Worst case `O(nm)` with only the bad-character rule, `O(n + m)` with the (strong) good-suffix rule if the pattern does not occur; best case `Θ(n/m)`.

- **Bad character alone is $\Theta(nm)$**: on $T = a^n$, $P = ba^{m-1}$ every alignment matches $m-1$ characters, mismatches on `b`, and the rule gives $1 - \lambda[a] = 1 - m$, so the shift is 1: $(n-m+1)m$ comparisons (80 for $n = 20$, $m = 5$). Adding the good-suffix rule shifts by $\gamma[1] = m$ and the count drops to 20.
- **Many occurrences**: on $T = a^n$, $P = a^m$ every shift is valid, each costs $m$ comparisons and $\gamma[0] = 1$: $\Theta(nm)$ even with both rules. Galil's refinement (remember how much of the text is already known to match after a full-match shift) restores $O(n + m)$.
- **Best case**: if the text character under $P[m]$ never occurs in $P$, each alignment costs one comparison and moves $m$: about $n/m$ comparisons. For $T = x^{10000}$ and an 8-letter pattern without `x` the code makes exactly 1250.
- Known result (companion material): with the strong good-suffix rule, a search that finds no occurrence makes at most about $3n$ comparisons.
- **Space** $\Theta(m + |\Sigma|)$ for the two tables.

**Computing γ in $O(m)$.** Run the border (prefix-function) computation on the *reversed* pattern from right to left: for each position it gives the longest suffix of $P$ that also occurs ending earlier, and a second pass fills the entries with no such occurrence from the longest border of $P$ (the prefix fallback). That is exactly what `good_suffix_shift` does with its `border` array.

## When to use it
`grep`, text editors' find, intrusion detection with long signatures. For short patterns or small alphabets (DNA) [KMP](#/kmp) or Horspool's simplification are competitive.

**Horspool's simplification (companion material).** Drop γ and always shift by the bad-character value of the text character aligned with $P[m]$, using last occurrences in $P[1..m-1]$ only. One table, almost the same speed on natural-language text, $\Theta(nm)$ worst case.

## In this implementation
Both tables and the matcher count character comparisons, so the demo shows sublinear scanning. Random periodic patterns over tiny alphabets are compared with the naive matcher. `last_occurrence` returns 0-based positions (−1 if absent), so the code's `j - 1 - last[c]` equals $j - \lambda[c]$ above; `good_suffix_shift` returns the **strong** table indexed exactly like $\gamma[j]$ (entry 0 is the full-match shift); `boyer_moore(t, p)` returns (shifts, comparisons).

## Exam traps
- Compare **right to left**, but the pattern still slides **left to right** along the text.
- The bad-character shift $j - \lambda[c]$ can be zero or negative; never move backwards — take the max with γ (always ≥ 1).
- $\lambda[c]$ is the **last** occurrence in the whole pattern, which may lie to the right of the mismatch position; that is precisely when the rule is useless.
- Weak versus strong good suffix: for $P =$ `abab` with good suffix `b` (mismatch at $j = 3$), the weak rule gives $\gamma[3] = 2$, but the strong rule gives 4, because the other `b` is preceded by the same `a` that just failed.
- After a full match shift by $\gamma[0] = m - \pi[m]$ (the period), not by $m$, or overlapping matches are lost.
- "Sublinear" is a best/typical-case statement; the worst cases above are $\Theta(nm)$.

## Practice problems
1. Compute λ and the strong γ for $P =$ `abab`.
   **Solution.** λ: a→3, b→4. $\gamma[4] = 1$. $\gamma[3]$ (suffix `b`): the other `b` at $P[2]$ is preceded by `a` = $P[3]$, excluded, and no prefix of $P$ is a suffix of `b`, so $\gamma[3] = 4$. $\gamma[2]$ (suffix `ab`): reappears at $P[1..2]$ with nothing before it, shift $4 - 2 = 2$. $\gamma[1]$ and $\gamma[0]$: longest border `ab`, shift 2. So $\gamma = \langle 2,2,2,4,1\rangle$ — the code returns `[2, 2, 2, 4, 1]`.
2. Run Boyer–Moore with the table above on $T =$ `xxbaabaxababcaab`.
   **Solution.** $s=0$: $P[4]$=b vs $T[4]$=a: $\max(1, 4-3) = 1$. $s=1$: b vs $T[5]$=a: 1. $s=2$: $T[6]$=b matches, $P[3]$=a vs $T[5]$=a matches, $P[2]$=b vs $T[4]$=a fails: bad $2 - 3 = -1$, good $\gamma[2] = 2$, shift 2. $s=4$: b vs $T[8]$=x: $4 - 0 = 4$. $s=8$: `abab` = $T[9..12]$, **match**, shift $\gamma[0] = 2$. $s=10$: b vs $T[14]$=a: 1. $s=11$: b vs $T[15]$=a: 1. $s=12$: $T[16]$=b and $T[15]$=a match, $P[2]$=b vs $T[14]$=a fails: shift 2, $s = 14 > 12$, stop. One occurrence (shift 8), 15 comparisons.
3. Prove that the bad-character rule alone can take $\Theta(nm)$ time even when the pattern never occurs.
   **Solution.** $T = a^n$, $P = ba^{m-1}$. At each shift the comparisons $P[m], \dots, P[2]$ succeed and $P[1] = b$ fails, $m$ comparisons; $\lambda[a] = m > 1$ gives a non-positive shift, so the shift is 1. Total $(n-m+1)m$.
4. For $T$ of length $10^6$ over 26 letters and $P$ of length 20 whose letters are all distinct, estimate the best-case number of comparisons and explain when it is achieved.
   **Solution.** If the text character under $P[m]$ is never in $P$ at any alignment, each alignment costs 1 comparison and shifts 20: about $10^6/20 = 50\,000$ comparisons. It happens when the text avoids the pattern's letters at those positions (e.g. the text uses only the six letters not in $P$).
5. Why is the strong good-suffix rule never worse than the weak one?
   **Solution.** The strong rule maximises over a subset of the positions the weak rule allows (it discards reoccurrences preceded by the same character), so the largest admissible $k$ can only shrink and the shift $m - k$ can only grow. Every discarded position is guaranteed to mismatch again, so no valid shift is skipped.
