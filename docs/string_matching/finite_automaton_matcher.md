# String Matching with Finite Automata

## What it is
Many matchers can be seen as **finite automata**. For a pattern `P` of length `m` the *string-matching automaton* has states `0, 1, …, m` (state `q` means "the last `q` characters read equal `P[1..q]`"; the longest such `q`), start state 0 and accepting state `m`. Reading the text through the automaton reports every match with **one pass and one table look-up per character**.

**Finite automata.** A (deterministic) finite automaton is $M = (Q, q_0, A, \Sigma, \delta)$: a finite set of states $Q$, a start state $q_0 \in Q$, accepting states $A \subseteq Q$, an input alphabet $\Sigma$ and a transition function $\delta : Q \times \Sigma \to Q$. Its **final-state function** $\phi : \Sigma^* \to Q$ is defined by $\phi(\varepsilon) = q_0$ and $\phi(wa) = \delta(\phi(w), a)$: the state reached after reading $w$. $M$ accepts $w$ iff $\phi(w) \in A$.

**Suffix function.** For the pattern $P$, $\sigma(x) = \max\{k : P_k \sqsupset x\}$, the length of the longest prefix of $P$ that is a suffix of $x$. It is well defined because $P_0 = \varepsilon$ is a suffix of everything. Examples for $P =$ `ab`: $\sigma(\varepsilon) = 0$, $\sigma(\texttt{ccaca}) = 1$, $\sigma(\texttt{ccab}) = 2$. Note $\sigma(x) = m$ iff $P \sqsupset x$, and $x \sqsupset y$ implies $\sigma(x) \le \sigma(y)$.

## How it works
The transition function is `δ(q, a) = σ(P_q a)`, where `σ(x)` is the length of the longest prefix of `P` that is a suffix of `x`.

Building it naively costs `O(m³|Σ|)`; the book's COMPUTE-TRANSITION-FUNCTION does it in `O(m³|Σ|)` and a refined version reaches `O(m|Σ|)` by noting that `δ(q, a) = δ(π(q), a)` for the mismatching letters — reuse the row of the "restart state" `X`:

`δ[q] = δ[X]` (copy), then `δ[q][P[q+1]] = q + 1`, and `X = δ[X][P[q+1]]`.

```mermaid
flowchart LR
  s0((0)) -- a --> s1((1)) -- b --> s2((2)) -- a --> s3((3)) -- b --> s4((4)) -- a --> s5((5)) -- c --> s6((6)) -- a --> s7(("7 ✓"))
  s5 -- b --> s4
  s3 -- a --> s1
```
(Automaton for `ababaca`, Figure 32.7; unlabeled transitions go to state 0 or 1.)

### The matcher
```text
AUTOMATON-MATCH(T, δ, m)
  q ← 0
  for i ← 1 to n
      q ← δ(q, T[i])
      if q = m
          report shift i − m
```
After a match it simply continues from state $m$; $\delta(m, a)$ already accounts for overlapping occurrences, so there is no reset to 0.

### Building δ
Straight from the definition, trying candidate lengths from the largest possible downwards:
```text
BUILD-DELTA-SLOW(P, Σ)
  for q ← 0 to m
      for each a ∈ Σ
          k ← min(m, q + 1)
          while not (P_k ⊐ P_q a)      // suffix test costs O(m)
              k ← k − 1
          δ(q, a) ← k
```
$(m+1)|\Sigma|$ entries, up to $m+1$ candidates each, $O(m)$ per suffix test: $O(m^3|\Sigma|)$.

The fast version keeps $X = \sigma(P[2..q])$, the state the automaton would be in had it read the pattern without its first character (this equals the [prefix function](#/kmp) value $\pi[q]$):
```text
BUILD-DELTA-FAST(P, Σ)
  for each a ∈ Σ: δ(0, a) ← 0
  δ(0, P[1]) ← 1 ; X ← 0
  for q ← 1 to m
      for each a ∈ Σ: δ(q, a) ← δ(X, a)   // copy the restart row
      if q < m
          δ(q, P[q+1]) ← q + 1            // the one "forward" edge
          X ← δ(X, P[q+1])
```
Each row costs $O(|\Sigma|)$, total $O(m|\Sigma|)$. Why copying is right: for $q \ge 1$ and $a \ne P[q+1]$, a prefix of $P$ that is a suffix of $P_q a$ cannot be all of $P_{q+1}$, so it is a suffix of $P[2..q]\,a$; hence $\sigma(P_q a) = \sigma(P[2..q]\,a) = \delta(X, a)$ by the recursion lemma below.

## Correctness
Two lemmas about $\sigma$, then the main theorem.

1. **Suffix-function inequality.** For any $x$ and $a$, $\sigma(xa) \le \sigma(x) + 1$. *Proof.* Let $r = \sigma(xa)$. If $r = 0$ it is trivial. Otherwise $P_r \sqsupset xa$; dropping the last character on both sides gives $P_{r-1} \sqsupset x$, so $r - 1 \le \sigma(x)$.
2. **Recursion lemma.** If $q = \sigma(x)$ then $\sigma(xa) = \sigma(P_q a)$. *Proof.* $P_q \sqsupset x$ gives $P_q a \sqsupset xa$, so $\sigma(P_q a) \le \sigma(xa)$. Let $r = \sigma(xa)$; by lemma 1, $r \le q + 1 = |P_q a|$. Both $P_r$ and $P_q a$ are suffixes of $xa$ and $P_r$ is not longer, so $P_r \sqsupset P_q a$ (two suffixes of one string: the shorter is a suffix of the longer — the *overlapping-suffix lemma*). Thus $r \le \sigma(P_q a)$.
3. **Theorem.** For the string-matching automaton, $\phi(T_i) = \sigma(T_i)$ for $i = 0, \dots, n$. *Proof by induction.* $\phi(T_0) = 0 = \sigma(\varepsilon)$. If $\phi(T_i) = \sigma(T_i) = q$, then $\phi(T_{i+1}) = \delta(q, T[i+1]) = \sigma(P_q\,T[i+1]) = \sigma(T_i\,T[i+1]) = \sigma(T_{i+1})$, using the recursion lemma.

Hence the automaton is in state $m$ after reading $T[i]$ exactly when $P \sqsupset T_i$, i.e. exactly when $i - m$ is a valid shift.

## Worked example 1: matching with the automaton for `abab`
Over $\Sigma = \{a, b\}$:

| state $q$ | $\delta(q, a)$ | $\delta(q, b)$ | why the non-forward entry |
|---|---|---|---|
| 0 | **1** | 0 | `b` is no prefix |
| 1 | 1 | **2** | `aa` ends in `a` |
| 2 | **3** | 0 | `abb` has no non-empty prefix of $P$ as a suffix |
| 3 | 1 | **4** | `abaa` ends in `a` |
| 4 | 3 | 0 | `ababa` ends in `aba`; `ababb` ends in nothing useful |

Text $T =$ `aababab`: the states after each character are $1, 1, 2, 3, 4, 3, 4$. State 4 is reached after $T[5]$ and $T[7]$, so the valid shifts are $5-4 = 1$ and $7-4 = 3$ (the occurrences overlap). The repo's matcher returns `[1, 3]`.

## Worked example 2: building δ for `aabaa` both ways
Slow way, a few entries: $\delta(2, a) = \sigma(\texttt{aaa}) = 2$; $\delta(5, a) = \sigma(\texttt{aabaaa}) = 2$ (only `aa` works); $\delta(5, b) = \sigma(\texttt{aabaab}) = 3$ (`aab`).

Fast way: the prefix function of `aabaa` is $\pi = \langle 0, 1, 0, 1, 2\rangle$, and $X$ takes the values $0, 1, 0, 1, 2$ at $q = 1..5$. Row 5 is a copy of row $X = 2$, which is $(2, 3)$ — matching the slow computation. Full table, (a, b) per state: 0:(1,0), 1:(2,0), 2:(2,3), 3:(4,0), 4:(5,0), 5:(2,3). Both constructions and the repo's `compute_transition_function` give this table.

## Complexity
Preprocessing `O(m|Σ|)` time and space; matching `Θ(n)` — the cleanest of all matchers (one table access per text character, no backtracking). [KMP](#/kmp) does the same matching with only `Θ(m)` preprocessing/space using the prefix function.

Summary: matching is exactly $n$ table look-ups, so $\Theta(n)$ in every case; building δ is $O(m^3|\Sigma|)$ the slow way and $O(m|\Sigma|)$ the fast way; the table has $(m+1)|\Sigma|$ entries. The automaton is the "fully expanded" form of KMP: KMP stores only the forward edge and $\pi$ and recomputes the copied entries on the fly.

## When to use it
Small alphabets (DNA, bits), lexical analysers (`lex`), network intrusion detection, and multi-pattern matching generalised as the Aho–Corasick automaton.

## In this implementation
A `[usize; 256]` row per state; the automaton for `ababaca` matches Figure 32.7 exactly (tested), and matches are compared with the naive matcher on random strings. The Python `compute_transition_function` is the fast row-copying construction (rows of 256 entries, so $O(256\,m)$), and `finite_automaton_matcher` reports 0-based shifts `i + 1 − m`; an empty pattern matches at every position $0..n$.

## Exam traps
- $\delta(q, a) = \sigma(P_q a)$, **not** $\sigma(P_{q+1})$ and not "go back to 0 on mismatch". In example 1, $\delta(4, a) = 3$ because `ababa` ends in `aba`.
- The forward edge $\delta(q, P[q+1]) = q + 1$ always holds (lemma 1 caps the value at $q+1$, and $P_{q+1} \sqsupset P_q P[q+1]$).
- Do not reset to state 0 after a match: overlapping occurrences would be missed.
- "Θ(n) matching" hides an $O(m|\Sigma|)$ preprocessing cost, which matters for Unicode-sized alphabets.
- State $q$ means the *longest* prefix of $P$ that is a suffix of the text read so far, not just any such prefix.

## Practice problems
1. Build the automaton for $P =$ `abba` over $\{a, b\}$ and run it on $T =$ `babbabba`.
   **Solution.** Rows (a, b): 0:(1,0), 1:(1,2), 2:(1,3), 3:(4,0), 4:(1,2). For instance $\delta(4, b) = \sigma(\texttt{abbab}) = 2$ and $\delta(2, a) = \sigma(\texttt{aba}) = 1$. States on $T$: $0, 1, 2, 3, 4, 2, 3, 4$; state 4 after $T[5]$ and $T[8]$, so shifts 1 and 4.
2. Prove that $\delta(q, a) \ge 1$ whenever $a = P[1]$.
   **Solution.** $P_1 = a$ is a suffix of $P_q a$, so $\sigma(P_q a) \ge 1$.
3. A DNA pattern ($|\Sigma| = 4$) and a byte pattern ($|\Sigma| = 256$) both have $m = 1000$. How many table entries does each automaton need, and how does that compare with KMP?
   **Solution.** $(m+1)|\Sigma|$: $1001 \cdot 4 = 4004$ entries versus $1001 \cdot 256 = 256\,256$ entries. KMP stores $m = 1000$ prefix-function values in both cases.
4. Show with an example that the overlapping-suffix lemma needs the length condition: find $x \sqsupset z$, $y \sqsupset z$ with $x$ not a suffix of $y$.
   **Solution.** $z =$ `abc`, $x =$ `bc`, $y =$ `c`. Both are suffixes of $z$, but `bc` is longer than `c`, so it is not a suffix of it; the lemma's conclusion goes the other way ($y \sqsupset x$).
5. Explain why $\phi(T_i) = \sigma(T_i)$ implies the matcher never needs to look at a text character twice, and contrast with the [naive matcher](#/naive_string_matcher).
   **Solution.** The state $\sigma(T_i)$ summarises everything about $T_1..T_i$ that matters for future matches: any occurrence ending at a later position must begin inside the last $\sigma(T_i)$ characters or later. So one transition per character suffices. The naive matcher keeps no such summary and re-reads up to $m - 1$ characters after every shift.
