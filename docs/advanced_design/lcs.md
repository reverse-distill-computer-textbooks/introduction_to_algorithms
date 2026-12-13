# Longest Common Subsequence

## What it is
A **subsequence** of a string keeps its characters in order but may skip some. The *longest common subsequence* of `X` and `Y` has applications in DNA comparison (`GTCGTTCGGAATGCCGTTGCTCTGTAAA` vs `GGCTCGCAACTA…`), version control (`diff`) and plagiarism detection.

**Definitions.** $Z = \langle z_1, \dots, z_k \rangle$ is a subsequence of $X = \langle x_1, \dots, x_m \rangle$ if there are indices $i_1 < i_2 < \dots < i_k$ with $z_t = x_{i_t}$. A *substring* must be contiguous; a subsequence need not be. $Z$ is a *common* subsequence of $X$ and $Y$ if it is a subsequence of both. The **LCS problem**: given $X$ (length $m$) and $Y$ (length $n$), find a common subsequence of maximum length. The LCS is not unique in general; its *length* is. Prefix notation: $X_i = \langle x_1, \dots, x_i \rangle$, with $X_0$ empty. Brute force examines all $2^m$ subsequences of $X$, each checked in $O(n)$ time.

## How it works
Optimal substructure (Theorem 15.1): let `Z = LCS(X_m, Y_n)`.
* If `x_m = y_n`, then `z` ends with that symbol and `Z_{k−1} = LCS(X_{m−1}, Y_{n−1})`.
* Otherwise `Z` is the longer of `LCS(X_{m−1}, Y)` and `LCS(X, Y_{n−1})`.

So `c[i,j] = c[i−1,j−1] + 1` if the symbols match, else `max(c[i−1,j], c[i,j−1])`. Trace back from `c[m,n]` following the arrows to rebuild the LCS.

```mermaid
flowchart LR
  A["x_i = y_j ?"] -- yes --> D["↖ c[i-1][j-1] + 1"]
  A -- no --> B["max( ↑ c[i-1][j], ← c[i][j-1] )"]
```
Using only two rows computes the *length* in `O(min(m,n))` space; reconstructing the string with less than quadratic space needs Hirschberg's divide-and-conquer.

The full recurrence, with $c[i,j] = $ length of an LCS of $X_i$ and $Y_j$:
$$c[i,j] = \begin{cases} 0 & i = 0 \text{ or } j = 0,\\ c[i-1,j-1] + 1 & i,j > 0,\ x_i = y_j,\\ \max(c[i-1,j],\ c[i,j-1]) & i,j > 0,\ x_i \ne y_j. \end{cases}$$

### Pseudocode
```text
LCS-LENGTH(X[1..m], Y[1..n])
  for i = 0 to m: c[i,0] = 0
  for j = 0 to n: c[0,j] = 0
  for i = 1 to m                        // row-major order
      for j = 1 to n
          if X[i] == Y[j]
              c[i,j] = c[i-1,j-1] + 1;  b[i,j] = "↖"
          else if c[i-1,j] >= c[i,j-1]
              c[i,j] = c[i-1,j];        b[i,j] = "↑"
          else
              c[i,j] = c[i,j-1];        b[i,j] = "←"
  return c, b

PRINT-LCS(b, X, i, j)                   // call with (m, n)
  if i == 0 or j == 0: return
  if b[i,j] == "↖": PRINT-LCS(b, X, i-1, j-1); print X[i]
  else if b[i,j] == "↑": PRINT-LCS(b, X, i-1, j)
  else: PRINT-LCS(b, X, i, j-1)
```
The arrow table `b` is optional: at $(i,j)$ you can decide the direction from $c$ and the two symbols in $O(1)$, saving $\Theta(mn)$ space but not changing the asymptotics.

## Correctness
**Proof of the substructure theorem** (let $Z = \langle z_1..z_k \rangle$ be any LCS of $X_m, Y_n$):
1. *If $x_m = y_n$*: then $z_k = x_m$; otherwise appending $x_m$ to $Z$ would give a longer common subsequence. Then $Z_{k-1}$ is a common subsequence of $X_{m-1}, Y_{n-1}$ of length $k-1$; if some common subsequence $W$ of those prefixes were longer, $W$ followed by $x_m$ would beat $Z$. So $Z_{k-1}$ is an LCS of $X_{m-1}, Y_{n-1}$.
2. *If $x_m \ne y_n$ and $z_k \ne x_m$*: $Z$ is a common subsequence of $X_{m-1}$ and $Y$, and nothing longer exists there (it would also be common to $X, Y$). Symmetrically if $z_k \ne y_n$. Since $x_m \ne y_n$, at least one of these cases applies, so $c[m,n] = \max(c[m-1,n], c[m,n-1])$.

**Fill order.** Each entry depends on its upper, left and upper-left neighbours, so row-major (or column-major, or anti-diagonal) order works. Invariant: when $(i,j)$ is computed, all entries with smaller $i$, and those in row $i$ with smaller $j$, are final.

## Running time
Each of the $mn$ entries takes $O(1)$: $\Theta(mn)$ time, $\Theta(mn)$ space for the table. `PRINT-LCS` decreases $i+j$ by at least 1 per step: $O(m+n)$. Length-only with two rows: $\Theta(\min(m,n))$ space after swapping so the shorter string indexes the columns. Hirschberg recovers an actual LCS in $\Theta(mn)$ time and $\Theta(\min(m,n))$ space by finding where an optimal path crosses the middle row and recursing on two halves (the total work is a geometric series $mn + mn/2 + \dots \le 2mn$).

## Worked example
$X = \texttt{CAGTAC}$ ($m=6$), $Y = \texttt{GACTA}$ ($n=5$), my own pair.

```text
        j:  0  1G 2A 3C 4T 5A
 i=0         0  0  0  0  0  0
 i=1  C      0  0  0  1  1  1
 i=2  A      0  0  1  1  1  2
 i=3  G      0  1  1  1  1  2
 i=4  T      0  1  1  1  2  2
 i=5  A      0  1  2  2  2  3
 i=6  C      0  1  2  3  3  3
```
For example $c[5,2]$: $x_5 = y_2 = \texttt{A}$, so $c[4,1] + 1 = 2$. And $c[6,4]$: $\texttt{C} \ne \texttt{T}$, so $\max(c[5,4], c[6,3]) = \max(2, 3) = 3$.

Traceback from $(6,5)$, preferring ↑ on ties: $(6,5)$ C≠A, up-value 3 ≥ left-value 3 → up to $(5,5)$; A=A emit **A** → $(4,4)$; T=T emit **T** → $(3,3)$; G≠C, tie 1 ≥ 1 → up $(2,3)$; A≠C, tie → up $(1,3)$; C=C emit **C** → $(0,2)$ stop. Reading the emitted symbols backwards gives **CTA**, length $3 = c[6,5]$. ✓ Breaking ties the other way finds other LCSs; the full set here is {CTA, ATA, GTA, GAC}.

## Complexity
Θ(mn) time and space (length only: Θ(min(m, n)) space).

## When to use it
Diff tools, bioinformatics sequence alignment, spell correction (related to [edit distance](#/edit_distance)), and as a building block for [longest increasing subsequence](#/longest_increasing_subsequence) (LCS of a sequence with its sorted copy). Also [longest palindromic subsequence](#/longest_palindromic_subsequence) = LCS of a string and its reverse.

Related measures: the shortest common supersequence has length $m + n - c[m,n]$; the minimum number of insertions and deletions turning $X$ into $Y$ is $m + n - 2c[m,n]$.

## In this implementation
Table construction, backtracking, a two-row length routine and memoization; random small strings are verified against a subset-enumeration brute force.

`lcs_table` fills $c$ row by row; `lcs` walks back without an arrow table, stepping up when `c[i-1][j] >= c[i][j-1]` (so ties prefer ↑, as in the trace above); `lcs_length_two_rows` swaps the inputs so the row has length $\min(m,n)+1$.

## Exam traps
- Subsequence ≠ substring. "Longest common substring" is a different DP ($c[i,j] = c[i-1,j-1]+1$ on a match, **0** otherwise, answer = max entry).
- On a mismatch, do not add 1 or look diagonally; take $\max$ of up and left.
- On a match it is safe to take the diagonal without comparing to up/left — the theorem proves the diagonal is at least as good.
- The two-row trick gives the length only; you cannot trace back without more work.
- Different tie-breaking returns different (equally long) LCSs; an exam answer is right if it has the right length and is a common subsequence.
- $\Theta(mn)$ is quadratic, not linear, even though each string is read once per row.

## Practice problems
1. Compute the LCS length of `BANANA` and `ATANA` and give one LCS.
   **Solution.** Filling the $7 \times 6$ table gives $c[6,5] = 4$; one LCS is `AANA` (`A` from position 2, `A` 4, `N` 5, `A` 6 of BANANA; positions 1, 3, 4, 5 of ATANA). It cannot be 5 because ATANA itself contains `T`, which BANANA lacks.
2. What is the length of the shortest string that has both `CAGTAC` and `GACTA` as subsequences?
   **Solution.** $m + n - c[m,n] = 6 + 5 - 3 = 8$. One example merges around the LCS `CTA`: `GACAGTAC` — contains `CAGTAC` (positions 3..8) and `GACTA` (G1 A2 C3 T6 A7).
3. Adapt the recurrence to the longest common *substring* and give its value for `ABAB`, `BABA`.
   **Solution.** $s[i,j] = s[i-1,j-1]+1$ if $x_i=y_j$, else 0; answer $\max_{i,j} s[i,j]$. For `ABAB` vs `BABA` the answer is 3 (`ABA` or `BAB`).
4. Two strings share no common symbol except that the last symbol of $X$ equals the first symbol of $Y$. What is the LCS length, and which table entries equal 1?
   **Solution.** The only possible match is $x_m = y_1$, so the LCS length is 1. $c[i,j] = 1$ exactly when $i = m$ (row $m$, every $j \ge 1$); all other entries are 0.
5. For strings of length $m$ and $n$ over a single-letter alphabet, what is the LCS length, and what does the table look like?
   **Solution.** Every pair matches, so $c[i,j] = c[i-1,j-1]+1$, giving $c[i,j] = \min(i,j)$ and LCS length $\min(m,n)$.
