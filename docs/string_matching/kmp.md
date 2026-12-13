# Knuth-Morris-Pratt Algorithm

## What it is
KMP (Knuth, Morris, Pratt 1977) matches strings in linear time without ever moving backwards in the text and without the `O(m|Σ|)` table of the [automaton matcher](#/finite_automaton_matcher). Its single precomputed array is the **prefix function** `π`.

**Definitions.** A **border** of a string $x$ is a string that is both a proper prefix and a proper suffix of $x$ (so $\varepsilon$ is a border of every non-empty string). The prefix function of $P[1..m]$ is
$$\pi[q] = \max\{k : k < q \text{ and } P_k \sqsupset P_q\}, \qquad q = 1, \dots, m,$$
the length of the longest border of $P_q$. The set of *all* border lengths of $P_q$ is written $\pi^*[q]$.

**What π tells the matcher.** Suppose $P_q$ matches the text ending at the current position and the next character fails. The next shift that could possibly be valid lines up a border of $P_q$ with the end of what was matched, and the longest border gives the smallest safe move. The characters inside that border are already known to match, so they need not be compared again.

## How it works
`π[q]` is the length of the longest proper prefix of `P[1..q]` that is also a suffix of `P[1..q]`. Equivalently the automaton transition after a mismatch in state `q` can be taken from state `π[q]`: on mismatch, *fall back* `q ← π[q]` until the next character matches or `q = 0`. The set of fall-backs `π[q], π[π[q]], …` is exactly all borders of `P[1..q]`.

```mermaid
flowchart LR
  A["state q, next char c"] --> B{"P[q+1] = c ?"}
  B -- yes --> C["q ← q + 1"]
  B -- no --> D{"q > 0 ?"}
  D -- yes --> E["q ← π[q]"] --> B
  D -- no --> F["stay in 0"]
  C --> G{"q = m ?"}
  G -- yes --> H["report match, q ← π[m]"]
```
**Linear time by amortised analysis**: `q` increases by at most 1 per text character and every fall-back strictly decreases it, so the total number of fall-backs is ≤ `n` (the potential function is `q`). The same argument shows `COMPUTE-PREFIX-FUNCTION` takes `Θ(m)`. For `P = ababaca`: `π = ⟨0,0,1,2,3,0,1⟩`.

### Pseudocode (1-based)
```text
PREFIX-FUNCTION(P)                    KMP-MATCH(T, P)
  π[1] ← 0 ; k ← 0                      π ← PREFIX-FUNCTION(P) ; q ← 0
  for q ← 2 to m                        for i ← 1 to n
      while k > 0 and P[k+1] ≠ P[q]         while q > 0 and P[q+1] ≠ T[i]
          k ← π[k]                              q ← π[q]
      if P[k+1] = P[q]                      if P[q+1] = T[i]
          k ← k + 1                             q ← q + 1
      π[q] ← k                              if q = m
  return π                                      report shift i − m
                                                q ← π[q]
```
The two procedures are the same loop: computing π is "matching $P$ against itself", with $k$ playing the role of $q$.

## Correctness
**Prefix-function iteration lemma.** $\pi^*[q] = \{\pi[q], \pi^{(2)}[q], \dots, \pi^{(t)}[q]\}$ where $\pi^{(i)}$ is π applied $i$ times and $\pi^{(t)}[q] = 0$. *Sketch.* "⊇": a border of a border of $P_q$ is a border of $P_q$, so by induction every iterate is a border length. "⊆": if some border length $j$ were skipped, there would be an $i$ with $\pi^{(i+1)}[q] < j < \pi^{(i)}[q]$; but $P_j$ is then a suffix of $P_q$ shorter than $P_{\pi^{(i)}[q]}$, hence a border of $P_{\pi^{(i)}[q]}$ longer than its longest border $\pi^{(i+1)}[q]$ — contradiction.

**Extension lemma.** If $\pi[q] = k > 0$ then $k - 1 \in \pi^*[q-1]$ and $P[k] = P[q]$: chop the last character off the border. Conversely, $k' \in \pi^*[q-1]$ with $P[k'+1] = P[q]$ gives a border of length $k'+1$ of $P_q$. Therefore
$$\pi[q] = \begin{cases} 0 & \text{if no } k' \in \pi^*[q-1] \text{ has } P[k'+1] = P[q],\\ 1 + \max\{k' \in \pi^*[q-1] : P[k'+1] = P[q]\} & \text{otherwise.}\end{cases}$$
At the start of iteration $q$ of PREFIX-FUNCTION, $k = \pi[q-1]$; the while loop runs through $\pi^*[q-1]$ in decreasing order (by the iteration lemma) and stops at the largest $k'$ that extends, or at 0. That is exactly the formula.

**Matcher.** Invariant: after processing $T[i]$, $q = \sigma(T_i)$, the length of the longest prefix of $P$ that is a suffix of $T_i$ (capped at $m$). This is the state the [finite automaton](#/finite_automaton_matcher) would be in: the while loop walks the candidates $\pi^*[q]$ from longest to shortest and takes the first one that $T[i]$ extends, which is the formula for $\delta(q, T[i])$. So $q = m$ exactly at the ends of occurrences. After a report, $q \leftarrow \pi[m]$ keeps the longest border so that overlapping occurrences are found.

## Worked example
**Prefix function of $P =$ `abacabab`** ($m = 8$):

| $q$ | $P[q]$ | $k$ on entry | fall-backs | $\pi[q]$ | longest border |
|---|---|---|---|---|---|
| 1 | a | — | — | 0 | ε |
| 2 | b | 0 | — | 0 | ε |
| 3 | a | 0 | — | 1 | a |
| 4 | c | 1 | $P[2]$=b≠c: $k \to \pi[1] = 0$ | 0 | ε |
| 5 | a | 0 | — | 1 | a |
| 6 | b | 1 | — | 2 | ab |
| 7 | a | 2 | — | 3 | aba |
| 8 | b | 3 | $P[4]$=c≠b: $k \to \pi[3] = 1$, then $P[2]$=b matches | 2 | ab |

$\pi = \langle 0,0,1,0,1,2,3,2\rangle$.

**Matching** in $T =$ `abacabacabab` ($n = 12$): for $i = 1..7$ every character matches and $q$ climbs to 7. At $i = 8$, $T[8] =$ `c` but $P[8] =$ `b`: fall back to $q = \pi[7] = 3$, and $P[4] =$ `c` matches, so $q = 4$. Then $i = 9..12$ (`abab`) take $q$ to 8 = $m$: report shift $12 - 8 = 4$ and set $q \leftarrow \pi[8] = 2$. The text was read once, with a single fall-back. (Running the repo's `prefix_function` and `kmp_matcher` gives the same π and the shift list `[4]`.)

## Complexity
Preprocessing `Θ(m)`, matching `Θ(n)`, space `Θ(m)`. `m − π[m]` is the smallest period of `P`.

**Potential-function proof for the matcher.** Let $\Phi = q \ge 0$, initially 0. Each iteration of the for loop raises $q$ by at most 1 (one `q ← q + 1`). Each pass of the while loop, and the reset after a match, lowers $q$ by at least 1 because $\pi[q] < q$. Total decreases cannot exceed total increases, which are at most $n$, so there are at most $n$ fall-backs over the whole run and $O(n)$ work in total, although a single text character can trigger many fall-backs (practice problem 3). Every comparison of $P[q+1]$ with $T[i]$ either causes a fall-back or is the last comparison made for $T[i]$ (the `if` re-tests the same pair), so the matcher compares at most $2n$ distinct character pairs. The same argument with $\Phi = k$ bounds PREFIX-FUNCTION by $O(m)$. Total $\Theta(n + m)$, independent of $|\Sigma|$.

**Periods.** $x$ has period $p$ (meaning $x[i] = x[i+p]$ whenever both exist) iff it has a border of length $|x| - p$. So the smallest period of $P$ is $m - \pi[m]$. Example: `aabaabaa` has $\pi[8] = 5$ and smallest period 3. This drives [repetition factors](#/repetition_factor).

## When to use it
Streaming text (no look-behind), periodicity/border problems, building blocks of Z-algorithm and Aho–Corasick, and as a model example of amortised analysis (compare [MULTIPOP](#/multipop_stack)).

## In this implementation
0-based prefix function and matcher, `smallest_period`; random binary strings (maximising overlaps) are checked against the naive matcher. In the 0-based code `pi[q]` holds the value the 1-based text calls $\pi[q+1]$, so the fall-back reads `q = pi[q - 1]`; an empty pattern matches at every position $0..n$.

## Exam traps
- π is about **proper** prefixes: $\pi[q] < q$, so $\pi[1] = 0$ always. Without "proper", π would be trivially $q$.
- After a full match continue with $q \leftarrow \pi[m]$, not $q \leftarrow 0$, or overlapping matches are lost.
- The fall-back is a **while** loop, not a single step; the $O(n)$ bound is amortised, not per character.
- $\pi[q] \le \pi[q-1] + 1$ (a consequence of the extension lemma) — useful for sanity-checking a hand computation.
- KMP's running time does not depend on the alphabet; the automaton's preprocessing does.
- Off-by-one between 1-based pseudocode and 0-based code is the classic implementation bug.

## Practice problems
1. Compute π for $P =$ `aabaaab`.
   **Solution.** $q=1$: 0. $q=2$ (a): $P[1]$=a matches, 1. $q=3$ (b): $P[2]$=a≠b, fall to 0; $P[1]$=a≠b, so 0. $q=4$ (a): 1. $q=5$ (a): $P[2]$=a, 2. $q=6$ (a): $P[3]$=b≠a, fall to $\pi[2] = 1$, $P[2]$=a matches, 2. $q=7$ (b): $P[3]$=b, 3. So $\pi = \langle 0,1,0,1,2,2,3\rangle$.
2. Use the iteration lemma to list every border of $P =$ `aabaabaa`.
   **Solution.** $\pi = \langle 0,1,0,1,2,3,4,5\rangle$. Iterating from $q = 8$: $\pi[8] = 5$, $\pi[5] = 2$, $\pi[2] = 1$, $\pi[1] = 0$. Borders: `aabaa`, `aa`, `a`, ε.
3. Let $P = a^{m-1}b$ and $T = a^{m-1}c$. How many fall-backs does KMP make on the last text character? Why is the total still $O(n)$?
   **Solution.** $\pi = \langle 0, 1, 2, \dots, m-2, 0\rangle$. Before the `c`, $q = m-1$; then $q$ falls through $m-2, m-3, \dots, 0$: $m-1$ fall-backs on one character. They are paid for by the $m-1$ increments made while reading the $a$'s, so the total over the text is at most $n$ (for $m = 6$ the repo code makes 5 fall-backs).
4. Is $\langle 0, 1, 0, 2\rangle$ the prefix function of any string? Is $\langle 0, 0, 1, 2, 0\rangle$?
   **Solution.** The first is impossible: $\pi[4] = 2 > \pi[3] + 1 = 1$. The second is realised by `abab` followed by `c`: `ababc` has $\pi = \langle 0,0,1,2,0\rangle$.
5. Use π to decide in $O(m)$ time whether $P$ is a power $x^r$ with $r \ge 2$, and apply it to `abcabcab` and `abcabcabc`.
   **Solution.** Let $p = m - \pi[m]$. $P$ is a proper power iff $p < m$ and $p \mid m$. `abcabcab`: $\pi[8] = 5$, $p = 3 \nmid 8$, not a power. `abcabcabc`: $\pi[9] = 6$, $p = 3 \mid 9$, so $P = (\texttt{abc})^3$.
6. Give text and pattern on which KMP finds two overlapping occurrences, and show where $q \leftarrow \pi[m]$ is used.
   **Solution.** $P =$ `aabaa` ($\pi = \langle 0,1,0,1,2\rangle$), $T =$ `aabaabaa`. $q$ reaches 5 at $i = 5$: report shift 0 and set $q \leftarrow \pi[5] = 2$, keeping the `aa` that the two occurrences share. Then $T[6..8] =$ `baa` extends $q$ to 3, 4, 5: report shift 3. Resetting to 0 instead would have restarted at $T[6] =$ `b` and missed shift 3.
