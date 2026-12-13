# String Matching with Gap Characters

## What it is
Exercise 32.1-4 considers a pattern `P` that contains a special **gap character** `◊` (written `*` here) that matches an *arbitrary string of zero or more characters* — for example `ab*ba*c` occurs in `cabccbacbac` as the substring `abccbac` = `ab`·`cc`·`ba`·(empty)·`c`. Gap characters may appear anywhere, any number of times, but not in the text. The task is to decide whether `P` occurs in the text in `O(n + m)`-ish time.

**Precise statement.** Write the pattern as $P = P_1 \diamond P_2 \diamond \cdots \diamond P_k$ where the **pieces** $P_i$ contain no gap character (some may be empty, e.g. for `**` or a leading `*`). $P$ *occurs* in $T$ if there are indices
$$1 \le b_1,\quad b_1 + |P_1| \le b_2,\quad \dots,\quad b_{k-1} + |P_{k-1}| \le b_k,\quad b_k + |P_k| - 1 \le n$$
with $T[b_i .. b_i + |P_i| - 1] = P_i$ for every $i$: the pieces appear in order and do not overlap, and whatever lies between consecutive pieces is absorbed by a gap. Here $n = |T|$ and $m = |P|$. This is a *decision* problem (does an occurrence exist?), and the occurrence is not anchored to the start or end of $T$.

## How it works
Cut the pattern at the gaps into **gap-free pieces** `P₁, P₂, …, P_k`. The pattern occurs iff the pieces occur in the text **in this order without overlapping**. A *greedy* argument shows that placing each piece at its **leftmost** possible position after the previous one never hurts: any valid placement can be shifted left. So

1. search for `P₁` from position 0 with a linear-time matcher ([KMP](#/kmp));
2. continue searching for `P₂` after the end of the found `P₁`, and so on;
3. the answer is "yes" iff every piece is found.

Because each search resumes where the previous one stopped, the total scanned text is at most `n` — linear overall (more precisely `O(n + m)` including the pattern pieces).

```mermaid
flowchart LR
  P["ab*ba*c"] --> S["pieces: ab | ba | c"]
  S --> F1["find ab"] --> F2["find ba after it"] --> F3["find c after it"] --> Y["occurs"]
```

### Pseudocode
```text
GAP-MATCH(T, P)
  split P at every ◊ into pieces P_1 .. P_k ; discard empty pieces
  pos ← 1                                  // first text position still unused
  for i ← 1 to k
      b ← first occurrence of P_i in T[pos..n]     // KMP started at pos, or NIL
      if b = NIL
          return FALSE
      pos ← b + |P_i|                      // next piece must start after this one
  return TRUE                              // also when k = 0 (pattern is all gaps)
```

## Correctness (exchange argument)
Let $g_i$ be the start chosen greedily for piece $i$ (the leftmost occurrence of $P_i$ starting at or after $g_{i-1} + |P_{i-1}|$).

**Claim.** If any valid placement $b_1, \dots, b_k$ exists, then the greedy choices exist and $g_i \le b_i$ for all $i$.

*Proof by induction on $i$.* For $i = 1$, $P_1$ occurs at $b_1$, so a leftmost occurrence exists and $g_1 \le b_1$. Suppose $g_{i-1} \le b_{i-1}$. Then $g_{i-1} + |P_{i-1}| \le b_{i-1} + |P_{i-1}| \le b_i$, so the occurrence of $P_i$ at $b_i$ lies inside the region the greedy step searches; the leftmost occurrence there satisfies $g_i \le b_i$. ∎

Hence if the greedy algorithm fails on some piece, no valid placement exists; and if it succeeds, its own choices are a valid placement. Leading, trailing and repeated gaps only produce empty pieces, which impose no constraint, so discarding them is safe. A pattern made only of gaps matches every text, including the empty one.

## Worked examples
**Example 1 (yes).** $T =$ `xcabcaabbyb` (0-based positions 0–10), $P =$ `ab*ca*b`, pieces `ab`, `ca`, `b`.
1. Search `ab` from 0: found at 2 (`x c [a b]`). Next free position $2 + 2 = 4$.
2. Search `ca` from 4: $T[4..5] =$ `ca`, found at 4. Next free position 6.
3. Search `b` from 6: $T[6] =$ `a`, $T[7] =$ `b`, found at 7.

All pieces found: the occurrence is $T[2..7] =$ `abcaab` = `ab`·(empty)·`ca`·`a`·`b`.

**Example 2 (no, although every piece occurs).** $T =$ `abca`, $P =$ `ca*ab`. `ca` is found at 2, so the search for `ab` starts at 4 = end of text and fails. The answer is "no" even though `ab` occurs at 0 — it occurs in the wrong order. A matcher that searched each piece in the whole text independently would wrongly say "yes".

**Example 3 (pieces overlapping in the text are not allowed).** $T =$ `ababab`, $P =$ `aba*ab`: `aba` at 0, then `ab` must start at 3 or later; it is found at 4, so "yes". With $T =$ `abab` the second search would start at 3 and fail, even though `ab` occurs at 2 — that occurrence overlaps the `a` at position 2 already used by `aba`.

All three answers were checked with the repo's `gap_match`.

## Complexity
`O(n + m)` with KMP for the pieces.

**Derivation.** Piece $i$ costs $O(|P_i|)$ to build its prefix function, and the scan for it reads the text from $pos$ up to the end of the occurrence it finds (or to $n$ on failure). Consecutive scans cover disjoint stretches of $T$, so all scans together read at most $n$ characters, $O(n)$ time by KMP's linear bound. Splitting the pattern and the preprocessing cost $\sum_i |P_i| \le m$. Total $O(n + m)$, space $O(\max_i |P_i|)$ for one prefix function at a time. Using the [naive matcher](#/naive_string_matcher) for each piece would instead cost up to $O(n \cdot \max_i |P_i|)$.

## When to use it
Glob-style searches (`foo*bar*baz`) in logs and file names, simple wildcard queries, and as a stepping stone to full regular-expression matching with the [finite automaton](#/finite_automaton_matcher) approach.

## In this implementation
Tests compare with exhaustive glob matching over all substrings on 500 random text/pattern pairs, plus edge cases (empty text, all gaps, wrong order). `gap_match(text, pattern, gap)` takes the gap byte as a parameter, splits with `bytes.split` and drops empty pieces; `_kmp_first(t, start, p)` builds the prefix function of one piece and returns the first occurrence at or after `start` (0-based), or `None`.

## Exam traps
- The gap matches **zero or more** characters, so consecutive pieces may be adjacent (example 1).
- Pieces must appear **in order** and **without overlapping**; checking "each piece occurs somewhere" is wrong (example 2).
- Greedy must take the **leftmost** occurrence; taking the rightmost or an arbitrary one can fail (practice problem 3).
- A single-character wildcard ("don't care", matches exactly one symbol) is a different problem: the leftmost-piece greedy does not apply directly, because the distance between pieces is then fixed.
- An all-gap pattern (or the empty pattern) matches every text, including the empty text.

## Practice problems
1. Does `a*b*a` occur in `bbaab`?
   **Solution.** Pieces `a`, `b`, `a`. `a` first at 2 (0-based); `b` from 3: found at 4; `a` from 5: past the end, fail. Answer: no. (No placement can work: the only `b` after an `a` is the last character.)
2. Prove that $\diamond P$ and $P \diamond$ occur in exactly the same texts as $P$.
   **Solution.** The extra gap only adds an empty first or last piece, which imposes no constraint. Formally, a placement for $P$ is a placement for $\diamond P$ with the leading gap absorbing $T[1..b_1 - 1]$, and conversely, since the definition of "occurs" does not anchor the match.
3. Show that choosing the **rightmost** occurrence of the first piece can give a wrong answer.
   **Solution.** $T =$ `abab`, $P =$ `ab*b`. The rightmost `ab` starts at 2; then `b` must start at 4, past the end, so the rightmost rule says "no". The leftmost rule takes `ab` at 0 and finds `b` at 3: "yes", which is correct.
4. Suppose each piece is searched with the naive matcher instead of KMP. Give a worst-case bound and an input that comes close to it.
   **Solution.** A scan of length $L$ for piece $P_i$ costs $O(L \cdot |P_i|)$, so the total is $O(n \cdot \max_i |P_i|) \subseteq O(nm)$. Example: $T = a^n$, $P = a^{r-1}b \diamond c$: the first piece alone costs about $(n-r+1)r$ comparisons and fails.
5. Modify GAP-MATCH to return the start and end of an occurrence. Is the returned start the leftmost possible start of an occurrence?
   **Solution.** Return $(g_1, g_k + |P_k| - 1)$ (or $(1, 0)$, an empty occurrence, if $k = 0$). The start is the leftmost possible, because $P_1$ must begin every occurrence and the claim shows $g_1 \le b_1$ for any valid placement.
