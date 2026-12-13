# Suffix Arrays & LCP Arrays

## What it is
The 4th edition adds **suffix arrays** to the string-matching chapter. The suffix array `SA` of a text `T` lists the starting positions of all suffixes in lexicographic order; the **longest-common-prefix array** `LCP` records how many leading characters adjacent suffixes share. Together they are a compact (`O(n)` space) alternative to suffix trees and index the text for *any* number of subsequent pattern queries.

**Definitions (0-based, as in the code).** For a text $T[0..n-1]$:
- The **suffix** starting at $i$ is $T[i..n-1]$; there are $n$ non-empty suffixes, all of different lengths, so no two are equal.
- **Lexicographic order:** $x < y$ if $x$ is a proper prefix of $y$, or if at the first position $k$ where they differ, $x[k] < y[k]$. (So `ab` < `aba` < `abb`.)
- $SA[0..n-1]$ is the permutation of $\{0, \dots, n-1\}$ with $T[SA[0]..] < T[SA[1]..] < \cdots$. Its inverse is the **rank** array: $\text{rank}[SA[r]] = r$.
- $LCP[r]$ = length of the longest common prefix of the suffixes at $SA[r-1]$ and $SA[r]$, for $r \ge 1$; $LCP[0] = 0$ by convention.

**Key fact.** $P$ occurs at position $i$ iff $P$ is a prefix of suffix $i$. All suffixes having $P$ as a prefix are consecutive in sorted order (anything sorted between two strings that start with $P$ also starts with $P$), so the occurrences of $P$ form one **contiguous block** of $SA$.

## How it works
* **Construction by prefix doubling**: sort the suffixes by their first `k = 1, 2, 4, …` characters. The rank of a suffix by its first `2k` characters is determined by the pair (rank of first `k`, rank of the next `k`), so each round is one sort of pairs (a radix sort makes a round `O(n)`, total `O(n lg n)`). After `⌈lg n⌉` rounds all ranks are distinct.
* **Kasai's LCP algorithm**: visit suffixes in text order; if suffix `i` shares `h` characters with its predecessor in `SA`, suffix `i+1` shares at least `h − 1` with *its* predecessor — so `h` decreases by at most 1 per step and the total work is `O(n)`.
* **Search**: all occurrences of `P` form a contiguous block in `SA`; two binary searches find it in `O(m lg n)`.

```mermaid
flowchart TB
  T["T = banana"] --> S["suffixes sorted:<br/>a · ana · anana · banana · na · nana"]
  S --> SA["SA = [5,3,1,0,4,2]"]
  S --> L["LCP = [0,1,3,0,0,2]"]
  SA --> Q["search 'ana' → block SA[1..2] = {3, 1}"]
```
The maximum LCP value gives the **longest repeated substring** (`abra` in `abracadabra`).

### Pseudocode
```text
SUFFIX-ARRAY(T)                                  // prefix doubling
  for i ← 0 to n−1: r[i] ← code of T[i]          // ranks by first 1 character
  k ← 1
  repeat
      key[i] ← (r[i], r[i+k] if i+k < n else −1) for every i   // −1 = "ran off the end"
      sort the positions by key                   // 2 counting-sort passes: O(n)
      give equal keys equal new ranks 0, 1, 2, … in sorted order
      k ← 2k
  until all ranks are distinct
  return the positions in sorted order

LCP-KASAI(T, SA)
  for r ← 0 to n−1: rank[SA[r]] ← r
  h ← 0 ; LCP[0] ← 0
  for i ← 0 to n−1                                // suffixes in TEXT order
      if rank[i] > 0
          j ← SA[rank[i] − 1]                     // predecessor in sorted order
          while i+h < n and j+h < n and T[i+h] = T[j+h]
              h ← h + 1
          LCP[rank[i]] ← h
          if h > 0: h ← h − 1                     // the next suffix keeps ≥ h−1
      else h ← 0

SEARCH(T, SA, P)
  lo ← first r with T[SA[r]..] ≥ P (comparing at most |P| characters)   // binary search
  hi ← first r with (first |P| characters of T[SA[r]..]) > P             // binary search
  return SA[lo..hi−1]
```

## Correctness
**Doubling step.** Let $r_k(i)$ be the rank of the length-$k$ prefix of suffix $i$ (shorter if the suffix is shorter; a missing part sorts first). Then the $2k$-prefix of suffix $i$ is its $k$-prefix followed by the $k$-prefix of suffix $i + k$, so comparing $2k$-prefixes is the same as comparing pairs $(r_k(i), r_k(i+k))$ lexicographically, with $-1$ when $i + k \ge n$. By induction, after the round with $k$, ranks order suffixes by their first $2k$ characters. Once $2k \ge n$ the prefixes are the whole suffixes, which are all different, so the ranks are distinct and the order is final; the loop may stop earlier as soon as ranks are distinct.

**Kasai's lemma.** Let $j$ be the predecessor of suffix $i$ in $SA$ and $h = \text{lcp}(i, j) > 0$. Removing the first character from both, suffix $j + 1$ is smaller than suffix $i + 1$ and shares $h - 1$ characters with it. In sorted order, every suffix between $j+1$ and $i+1$ also shares at least $h - 1$ characters with $i + 1$ — in particular its immediate predecessor. So $LCP[\text{rank}[i+1]] \ge h - 1$, and the inner loop may start from $h - 1$ instead of 0.

**Search.** By the key fact the answer is the block $[lo, hi)$; the two binary searches find its ends because "suffix $\ge P$" and "first $|P|$ characters $> P$" are monotone along $SA$.

## Worked example
$T =$ `abaaba` ($n = 6$). Suffixes: 0 `abaaba`, 1 `baaba`, 2 `aaba`, 3 `aba`, 4 `ba`, 5 `a`.

**Prefix doubling** (initial ranks a = 0, b = 1, so $r_1 = [0,1,0,0,1,0]$):

| round | keys $(r(i), r(i+k))$ for $i = 0..5$ | sorted positions | new ranks $[r(0..5)]$ |
|---|---|---|---|
| $k = 1$ (2-prefixes) | (0,1) (1,0) (0,0) (0,1) (1,0) (0,−1) | 5, 2, {0, 3}, {1, 4} | [2, 3, 1, 2, 3, 0] |
| $k = 2$ (4-prefixes) | (2,1) (3,2) (1,3) (2,0) (3,−1) (0,−1) | 5, 2, 3, 0, 4, 1 | [3, 5, 1, 2, 4, 0] — all distinct |

$SA = [5, 2, 3, 0, 4, 1]$: `a` < `aaba` < `aba` < `abaaba` < `ba` < `baaba`.

**Kasai** (suffixes visited in text order):

| $i$ | rank | predecessor $j$ | $h$ at start | comparisons stop at | $LCP[\text{rank}]$ |
|---|---|---|---|---|---|
| 0 | 3 | 3 (`aba`) | 0 | end of suffix 3 | 3 |
| 1 | 5 | 4 (`ba`) | 2 | end of suffix 4 | 2 |
| 2 | 1 | 5 (`a`) | 1 | end of suffix 5 | 1 |
| 3 | 2 | 2 (`aaba`) | 0 | `b` ≠ `a` | 1 |
| 4 | 4 | 0 (`abaaba`) | 0 | `b` ≠ `a` | 0 |
| 5 | 0 | — | — | — | 0 |

$LCP = [0, 1, 1, 3, 0, 2]$. Notice rows 1 and 2 start with $h > 0$ and skip comparisons.

**Queries.** `ab`: the suffixes starting with `ab` are ranks 2–3, giving positions $\{3, 0\}$. `ba`: ranks 4–5, positions $\{4, 1\}$. `aab`: rank 1 only, position 2. `bb`: empty block. The longest repeated substring is the suffix prefix with the largest LCP, $LCP[3] = 3$: `aba` (at 0 and 3). All of these were reproduced with the repo's `suffix_array`, `lcp_array`, `search` and `longest_repeated_substring`.

## Complexity
Construction `O(n lg n)` (this code: `O(n lg² n)` with comparison sorts); LCP `O(n)`; query `O(m lg n)`.

- **Doubling:** at most $\lceil \lg n \rceil$ rounds (sorted prefix length doubles from 1 to $\ge n$). Ranks are integers below $n$, so a round is two stable counting-sort passes, $O(n)$ — total $O(n \lg n)$; with a comparison sort a round is $O(n \lg n)$, total $O(n \lg^2 n)$. All-equal text $a^n$ needs every round (for $a^8$ the code runs 3 rounds, for $a^9$ 4).
- **Kasai:** use the potential $\Phi = h + i$. Since $h$ never exceeds the length $n - i$ of suffix $i$, $\Phi \le n$. Every successful comparison raises $\Phi$ by 1; moving to the next $i$ with $h \leftarrow h - 1$ leaves $\Phi$ unchanged (or raises it by 1 when $h$ was already 0, which only leaves less room); the single reset at rank 0 lowers it by at most $n$. Hence at most $2n$ successful comparisons, plus at most one failed comparison per $i$: $O(n)$.
- **Search:** $O(\lg n)$ binary-search steps, each comparing up to $m$ characters: $O(m \lg n)$, plus $O(\text{occ})$ to list the occurrences. Using LCP information to avoid re-comparing known characters gives $O(m + \lg n)$ (companion material).
- **Space:** $SA$, rank and $LCP$ are $3n$ integers — far less than a suffix tree. For $\Theta(n)$ construction see [DC3](#/burrows_wheeler_linear_sa).

## When to use it
Full-text indexes, bioinformatics (genome alignment: BWA uses the related FM-index), data compression (Burrows–Wheeler transform), finding repeats and longest common substrings of two strings.

Two standard consequences of the LCP array: the number of **distinct non-empty substrings** of $T$ is $n(n+1)/2 - \sum_r LCP[r]$ (each suffix contributes its prefixes, minus those already counted by its sorted predecessor), and a substring occurs at least twice iff it is a prefix of some adjacent pair, so the longest repeated substring has length $\max_r LCP[r]$.

## In this implementation
`suffix_array` via sort of rank pairs, `lcp_array` (Kasai), `search`, and `longest_repeated_substring`. Tests compare with sorting all suffixes directly and with naive search on random strings. Details checked in the Python code: each doubling round uses Python's `sort` on key pairs (so a round is $O(n \lg n)$) and the loop stops as soon as all ranks are distinct; `search` runs `bisect_left`/`bisect_right` over a view that truncates each suffix to $|P|$ characters and returns the positions sorted in text order.

## Exam traps
- A proper prefix is **smaller**: `ab` < `aba`. Forgetting this mis-sorts suffixes near the end of the text.
- $LCP[r]$ compares $SA[r-1]$ and $SA[r]$ (neighbours in sorted order), **not** suffixes $r-1$ and $r$ of the text.
- Kasai must visit suffixes in **text order** $i = 0, 1, \dots$; visiting them in $SA$ order loses the $h - 1$ guarantee.
- Search costs $O(m \lg n)$, not $O(\lg n)$: each comparison may read $m$ characters.
- Prefix doubling is $O(n \lg n)$ only with radix/counting sort per round.
- The occurrences come out in $SA$ order, not in text order; sort them if positions are wanted in order.

## Practice problems
1. Build $SA$ and $LCP$ for `cocoa`.
   **Solution.** Suffixes 0 `cocoa`, 1 `ocoa`, 2 `coa`, 3 `oa`, 4 `a`. Sorted: `a` (4), `coa` (2), `cocoa` (0), `oa` (3), `ocoa` (1). $SA = [4, 2, 0, 3, 1]$, $LCP = [0, 0, 2, 0, 1]$ (`co` shared by ranks 1–2, `o` by ranks 3–4).
2. How many distinct non-empty substrings does `cocoa` have?
   **Solution.** $5 \cdot 6/2 - (0 + 0 + 2 + 0 + 1) = 15 - 3 = 12$ (confirmed by brute force).
3. How many doubling rounds does SUFFIX-ARRAY need on a text whose characters are all different, and on $a^n$?
   **Solution.** All different: the very first round's keys already differ, so 1 round. $a^n$: after the round with sorted length $2k$, two suffixes of length at least $2k$ still tie, so rounds continue until $2k \ge n$: $\lceil \lg n \rceil$ rounds (3 for $n = 8$, 4 for $n = 9$).
4. Prove that Kasai's algorithm performs at most $2n$ successful character comparisons.
   **Solution.** Let $\Phi = h + i$ at the moment suffix $i$ is processed. A common prefix cannot be longer than suffix $i$, so $h \le n - i$ and $\Phi \le n$. A successful comparison increments $h$ and so $\Phi$; the step $i \to i+1$ with $h \to h-1$ keeps $\Phi$ fixed or raises it (when $h = 0$); the one reset (the suffix of rank 0) decreases $\Phi$ by at most $n$. Starting from $\Phi = 0$, the number of increments is at most $n + n = 2n$.
5. In `abaaba`, the block for `a` is ranks 0–3 and the block for `ab` is ranks 2–3. Explain why the second block lies inside the first, and what this means for searching several patterns that share a prefix.
   **Solution.** Every suffix starting with `ab` starts with `a`, and blocks are contiguous, so the `ab` block is a sub-interval of the `a` block. A search for a longer pattern can start its binary search inside the interval found for its prefix, narrowing it one character at a time.
