# Longest Palindromic Subsequence

## What it is
Problem 15-2 asks for an `O(n²)` algorithm that finds the longest subsequence of a string that is a **palindrome**. For example `character` → `carac`. It is an *interval* dynamic program, close in spirit to [LCS](#/lcs) (indeed LPS(s) = LCS(s, reverse(s))).

**Definitions.** A palindrome reads the same forwards and backwards (`ABDBA`, `NOON`; every single character and the empty string count). A subsequence keeps order but may skip characters, so it need not be contiguous. Input: a string $s = s_1 \dots s_n$. Output: a longest palindromic subsequence (its length is unique, the string itself may not be). Brute force tests all $2^n$ subsequences in $O(n)$ each.

## How it works
Let `L[i,j]` be the length of the longest palindromic subsequence of `s[i..j]`:

* `L[i,i] = 1`
* if `s[i] = s[j]`: `L[i,j] = L[i+1,j−1] + 2`
* otherwise `L[i,j] = max(L[i+1,j], L[i,j−1])`

Fill by increasing substring length; walk the table from `(0, n−1)` inward, emitting matching pairs for the two ends.

```mermaid
flowchart LR
  A["s[i..j]"] -- "s[i]=s[j]" --> B["keep both ends + L[i+1..j-1]"]
  A -- "s[i]≠s[j]" --> C["better of L[i+1..j] and L[i..j-1]"]
```

Boundary: for $j = i+1$ with $s_i = s_j$, the inner range $i+1..j-1$ is empty, so define $L[i+1, i] = 0$ for empty ranges, giving $L[i,i+1] = 2$.

### Pseudocode
```text
LPS(s[1..n])
  for i = n downto 1                    // i decreasing: rows below are ready
      L[i,i] = 1
      for j = i+1 to n                  // j increasing: entries to the left are ready
          if s[i] == s[j]
              L[i,j] = (L[i+1,j-1] if j > i+1 else 0) + 2
          else
              L[i,j] = max(L[i+1,j], L[i,j-1])
  // reconstruction
  i = 1; j = n; front = ""; back = ""
  while i <= j
      if i == j: front = front + s[i]; break
      if s[i] == s[j]: front = front + s[i]; back = s[j] + back; i++; j--
      else if L[i+1,j] >= L[i,j-1]: i++
      else: j--
  return front + back
```
Either order works — by increasing length $j - i$, or $i$ from $n$ down to 1 with $j$ increasing — because $L[i,j]$ reads only $L[i+1,\cdot]$ and $L[i, j-1]$.

## Correctness
Let $P$ be a longest palindromic subsequence of $s_i..s_j$ ($i<j$), with length $k$.
- **Case $s_i = s_j$.** We may assume $P$ uses both ends: if $P$ omits $s_i$, then (being a palindrome) its first and last characters can be replaced by, or extended with, $s_i$ and $s_j$ without shortening it. Formally, if $P$ uses neither end, wrapping it as $s_i P s_j$ is longer — contradiction; if it uses exactly one end, say $s_i$ matched with some $s_t$, $t < j$, replace $s_t$ by $s_j$. So $P = s_i P' s_j$ where $P'$ is a palindromic subsequence of $s_{i+1}..s_{j-1}$, and $P'$ must be longest there (cut-and-paste). Hence $L[i,j] = L[i+1,j-1] + 2$.
- **Case $s_i \ne s_j$.** $P$ cannot both start at $s_i$ and end at $s_j$ (its first and last characters are equal). So $P$ lies within $s_{i+1}..s_j$ or within $s_i..s_{j-1}$, and $L[i,j]$ is the larger of those two optima.

**LCS connection.** A palindromic subsequence of $s$ is a common subsequence of $s$ and its reverse. The converse is not literally true for every common subsequence, but some LCS of $s$ and $\text{rev}(s)$ is always a palindrome, so the lengths agree. The direct interval DP is preferred because its traceback produces a palindrome by construction.

## Running time
There are $n(n+1)/2$ entries with $i \le j$, each $O(1)$: $\Theta(n^2)$ time and space. The traceback moves $i$ right or $j$ left at each step: $O(n)$. If only the length is needed, keep two rows ($L[i+1,\cdot]$ and $L[i,\cdot]$): $\Theta(n)$ space.

## Worked example
$s = \texttt{AGBDBA}$ (my own), positions 1..6.

```text
          j:  1A 2G 3B 4D 5B 6A
 i=1  A        1  1  1  1  3  5
 i=2  G           1  1  1  3  3
 i=3  B              1  1  3  3
 i=4  D                 1  1  1
 i=5  B                    1  1
 i=6  A                       1
```
Selected entries: $L[3,5]$: $s_3 = s_5 = \texttt{B}$, so $L[4,4] + 2 = 3$. $L[2,6]$: $\texttt{G} \ne \texttt{A}$, so $\max(L[3,6], L[2,5]) = \max(3, 3) = 3$. $L[1,6]$: $\texttt{A} = \texttt{A}$, so $L[2,5] + 2 = 5$.

Traceback: $(1,6)$ A=A, emit A…A, go to $(2,5)$; G≠B, $L[3,5] = 3 \ge L[2,4] = 1$, so $i = 3$; $(3,5)$ B=B, emit B…B, go to $(4,4)$; single D. Result **ABDBA**, length 5 = $L[1,6]$. ✓ It is a subsequence (skip the G) and a palindrome.

## Complexity
Θ(n²) time and space.

## When to use it
Minimum insertions/deletions to make a string a palindrome (`n − L`), DNA hairpin (stem-loop) detection, and as the standard example of interval DP.

Do not confuse it with the longest palindromic **substring** (contiguous), which has a simple $O(n^2)$ expand-around-centre method and a linear-time algorithm (Manacher's; companion material).

## In this implementation
`longest_palindromic_subsequence` returns an actual palindrome; the tests verify it is a palindrome, a subsequence of the input, and of optimal length (via exhaustive subset enumeration on random binary strings).

The table is filled with `i` from `n-1` down to 0 and `j` increasing, and the traceback prefers moving `i` on ties, as in the pseudocode; `min_insertions_to_palindrome(s)` returns `len(s)` minus the LPS length.

## Exam traps
- Subsequence vs substring: `ABDBA` is not a substring of `AGBDBA`.
- Fill order: computing row $i$ needs row $i+1$, so $i$ must go **downwards** (or fill by length). Row-major from $i = 1$ reads unfilled cells.
- The $j = i + 1$ match case needs $L[i+1,i] = 0$ (empty), not 1.
- When $s_i = s_j$ there is no need to compare with $L[i+1,j]$ or $L[i,j-1]$; the proof above shows $+2$ is optimal.
- Minimum insertions to make a palindrome is $n - L[1,n]$, not $n - 2L$ or $(n - L)/2$.

## Practice problems
1. Find the LPS length of `banana` and the minimum number of insertions that make it a palindrome.
   **Solution.** `anana` (positions 2..6) is a palindrome of length 5; length 6 would need the whole word, which is not a palindrome. So $L = 5$ and $6 - 5 = 1$ insertion (add `b` at the end: `bananab`).
2. Show that `abcd` has LPS length 1 by the recurrence.
   **Solution.** All four characters differ, so every $L[i,j]$ with $i<j$ takes a max of smaller ranges, all of which bottom out at single characters with value 1. Hence $L[1,4] = 1$; 3 insertions are needed (e.g. `abcdcba`).
3. Prove that the minimum number of insertions equals the minimum number of deletions needed to make $s$ a palindrome.
   **Solution.** Deleting characters leaves a palindromic subsequence, so the fewest deletions is $n - L$. For insertions: given an LPS, each of the $n - L$ unmatched characters can be mirrored by inserting a copy on the opposite side, so $n - L$ insertions suffice; conversely, the original characters inside any palindrome obtained by insertion that are matched with each other form a palindromic subsequence, and every unmatched original character needs its own inserted partner, so at least $n - L$ insertions are needed.
4. How many table cells are filled for $n = 10$?
   **Solution.** Cells with $1 \le i \le j \le 10$: $10 \cdot 11 / 2 = 55$.
5. Modify the recurrence to count the number of palindromic subsequences (as index sets, including duplicates of the same string) of $s_i..s_j$.
   **Solution.** Let $N[i,j]$ count non-empty palindromic index subsequences. $N[i,i] = 1$. If $s_i \ne s_j$: $N[i,j] = N[i+1,j] + N[i,j-1] - N[i+1,j-1]$ (inclusion–exclusion). If $s_i = s_j$: the same three terms plus those that use both ends, which are $s_i X s_j$ for each palindrome $X$ inside or $X$ empty: $N[i,j] = N[i+1,j] + N[i,j-1] + 1$. (Take $N = 0$ on empty ranges.) For `aa`: $1 + 1 + 1 = 3$ (`a`, `a`, `aa`). ✓
