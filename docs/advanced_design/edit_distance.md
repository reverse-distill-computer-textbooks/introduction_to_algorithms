# Edit Distance

## What it is
Problem 15-5 generalises the Levenshtein distance: transform a source string `x` into a target `y` using six operations, each with its own cost, and find the cheapest sequence — the basis of spelling correction and DNA sequence alignment.

| Operation | Effect |
|---|---|
| copy | copy a character of `x` to `z` (cost may be 0) |
| replace | replace a character of `x` with another |
| delete | skip a character of `x` |
| insert | insert a character of `y` |
| twiddle | swap the next two characters of `x` |
| kill | delete the entire rest of `x` (only as the last operation) |

**Model.** Think of a cursor $i$ in the source $x[1..m]$ and a result string $z$ being built; at the end $z$ must equal $y[1..n]$. Copy (allowed only when $x_i = y_j$) and replace each consume one source character and emit one target character; delete consumes one source character; insert emits one target character; twiddle consumes $x_i x_{i+1}$ and emits $x_{i+1} x_i$; kill consumes everything that is left. With costs copy 0, replace = insert = delete = 1 and twiddle/kill disabled, the minimum is the classic **Levenshtein distance**.

## How it works
`cost[i,j]` = cheapest way to turn `x[1..i]` into `y[1..j]`:

`cost[i,j] = min( copy/replace from [i−1,j−1], delete from [i−1,j], insert from [i,j−1], twiddle from [i−2,j−2] if x_i x_{i-1} = y_{j-1} y_j )`

and the answer is `min(cost[m,n], min_i cost[i,n] + kill)`. Recording which operation won lets us print the **edit script**; the DP table is also a shortest-path problem in a grid DAG.

```mermaid
flowchart LR
  A["cost[i-1][j-1]"] -->|"copy / replace"| X["cost[i][j]"]
  B["cost[i-1][j]"] -->|"delete"| X
  C["cost[i][j-1]"] -->|"insert"| X
  D["cost[i-2][j-2]"] -->|"twiddle"| X
```
The problem also shows that **sequence alignment** (match +1, mismatch −1, gap −2) is the same DP with different costs.

Written out in full ($C_{op}$ = cost of the operation, terms only where allowed):
$$\mathrm{cost}[i,j] = \min \begin{cases} \mathrm{cost}[i-1,j-1] + C_{copy} & x_i = y_j \\ \mathrm{cost}[i-1,j-1] + C_{replace} & \\ \mathrm{cost}[i-1,j] + C_{delete} & \\ \mathrm{cost}[i,j-1] + C_{insert} & \\ \mathrm{cost}[i-2,j-2] + C_{twiddle} & i,j \ge 2,\ x_i = y_{j-1},\ x_{i-1} = y_j \end{cases}$$
Base cases: $\mathrm{cost}[0,0] = 0$, $\mathrm{cost}[i,0] = i\,C_{delete}$, $\mathrm{cost}[0,j] = j\,C_{insert}$.

### Pseudocode
```text
EDIT-DISTANCE(x[1..m], y[1..n], C)
  for i = 0 to m:  cost[i,0] = i·C.delete;  op[i,0] = DELETE
  for j = 0 to n:  cost[0,j] = j·C.insert;  op[0,j] = INSERT
  for i = 1 to m
      for j = 1 to n
          cost[i,j] = ∞
          try cost[i-1,j-1] + C.copy        if x[i] == y[j]          (COPY)
          try cost[i-1,j-1] + C.replace                               (REPLACE)
          try cost[i-1,j]   + C.delete                                (DELETE)
          try cost[i,j-1]   + C.insert                                (INSERT)
          try cost[i-2,j-2] + C.twiddle     if i,j ≥ 2 and x[i] == y[j-1]
                                               and x[i-1] == y[j]     (TWIDDLE)
          // "try v (OP)": if v < cost[i,j] then cost[i,j] = v; op[i,j] = OP
  best = cost[m,n];  k = m
  for i = 0 to m-1                                   // KILL after prefix x[1..i]
      if cost[i,n] + C.kill < best:  best = cost[i,n] + C.kill;  k = i
  walk op[·,·] back from (k, n) to (0, 0), then append KILL if k < m
  return best and the operation sequence
```

## Correctness
Consider an optimal operation sequence that turns $x[1..i]$ into $y[1..j]$ and look at its **last** operation. It is a copy or replace (the rest turned $x[1..i-1]$ into $y[1..j-1]$), a delete ($x[1..i-1] \to y[1..j]$), an insert ($x[1..i] \to y[1..j-1]$) or a twiddle ($x[1..i-2] \to y[1..j-2]$). In each case the remaining prefix of the sequence must be optimal for its subproblem — otherwise replacing it would lower the total (cut-and-paste). So the minimum over the allowed last operations equals the optimum. Kill can only be the final operation of the whole transformation, which is why it appears only in the answer, as "turn $x[1..i]$ into all of $y$, then discard $x[i+1..m]$".

**Grid view.** Vertices are pairs $(i,j)$; copy/replace are diagonal edges, delete goes down, insert goes right, twiddle jumps two diagonally. All edges go forward, so it is a DAG, and the DP is a shortest path from $(0,0)$ in topological (row-major) order.

**Relation to LCS.** With copy 0, insert 1, delete 1 and replace forbidden, the distance is $m + n - 2\,|\mathrm{LCS}(x,y)|$: every copied character is in a common subsequence, and every other character is inserted or deleted once. See [LCS](#/lcs).

**Alignment.** Maximising an alignment score with match $+1$, mismatch $-1$, gap $-2$ is the same as minimising edit cost with copy $-1$, replace $+1$, insert = delete $+2$ and no twiddle/kill.

## Worked example
Levenshtein distance from `cart` to `arts` (rows = prefixes of `cart`, columns = prefixes of `arts`):

```text
          ε   a   r   t   s
     ε    0   1   2   3   4
     c    1   1   2   3   4
     a    2   1   2   3   4
     r    3   2   1   2   3
     t    4   3   2   1   2
```
For example $\mathrm{cost}[\texttt{ca}, \texttt{a}] = \mathrm{cost}[\texttt{c}, \varepsilon] + 0 = 1$ (copy `a`), and $\mathrm{cost}[\texttt{cart},\texttt{arts}] = \min(\mathrm{cost}[\texttt{car},\texttt{art}] + 1, \mathrm{cost}[\texttt{cart},\texttt{art}] + 1, \mathrm{cost}[\texttt{car},\texttt{arts}] + 1) = \min(3, 2, 4) = 2$ (insert `s`). Backtracking: delete `c`, copy `a`, copy `r`, copy `t`, insert `s` — distance 2. Check with LCS: `art` has length 3, and $4 + 4 - 2\cdot 3 = 2$.

With the full operation set and costs copy 0, replace 2, delete 2, insert 2, twiddle 1, kill 3:
* `form` → `from`: copy `f`, twiddle `or` → `ro`, copy `m`: cost **1** (Levenshtein would need two replaces, cost 2 with unit costs).
* `abcdefgh` → `abc`: copy `a`, `b`, `c`, then kill the remaining 5 characters: cost **3**, versus 10 for five deletes.

## Complexity
Θ(mn) time and space (Θ(min(m, n)) space for the distance only).

Each of the $(m+1)(n+1)$ entries takes Θ(1); the kill scan adds Θ(m); backtracking is $O(m+n)$. For the distance alone keep only the last rows (two rows for Levenshtein, three when twiddle is allowed, since it looks back two rows). *Companion material:* Hirschberg's divide-and-conquer recovers an optimal script in $O(mn)$ time and $O(m+n)$ space.

## When to use it
Spell checkers, fuzzy search, `diff`, DNA/protein alignment (Needleman–Wunsch), OCR post-correction. Related: [LCS](#/lcs).

## In this implementation
`edit_distance(x, y, &Costs)` returns the cost and an operation list; `apply` replays a script to verify it produces `y`. Levenshtein results are cross-checked with a reference implementation.

`Costs.levenshtein()` disables twiddle and kill by giving them a huge cost; `Costs.with_twiddle_and_kill()` is (copy 0, replace 2, delete 2, insert 2, twiddle 1, kill 3). The implementation allows replace even when the characters are equal (harmless when copy is cheaper), considers kill only when at least one source character remains, and breaks ties in the order copy, replace, delete, insert, twiddle.

## Exam traps
* Copy is allowed only when $x_i = y_j$; forgetting the condition makes every pair of strings distance 0.
* Base row/column are $j\cdot C_{insert}$ and $i\cdot C_{delete}$, not 0.
* Twiddle needs **both** $x_i = y_{j-1}$ and $x_{i-1} = y_j$ and jumps back two in both strings.
* Kill is not a table transition; it is applied once, at the end, from $\mathrm{cost}[i,n]$.
* Space reduction to $O(\min(m,n))$ gives the distance but loses the script unless you use Hirschberg's trick.

## Practice problems
1. Compute the Levenshtein distance from `kitten` to `sitting`.
   **Solution.** Filling the 7 × 8 table gives $\mathrm{cost}[6,7] = 3$. Backtracking yields: replace `k`→`s`, copy `i t t`, replace `e`→`i`, copy `n`, insert `g` — 3 operations.
2. With costs (copy 0, replace 2, delete 2, insert 2, twiddle 1, kill 3), what is the cheapest way to turn `trial` into `tria`, and why is kill not used?
   **Solution.** Copy `t r i a`, delete `l`: cost 2. Kill after `tria` would cost 3 > 2. Kill pays off only when the discarded tail is long enough: here it removes one character, and deleting it is cheaper.
3. Show that with copy 0, insert = delete = 1 and replace disallowed, the distance between `planet` and `pantry` is 4.
   **Solution.** The LCS table gives length 4 (e.g. `pant`; `r` and `y` do not occur in `planet` at all, so at most 4 of the 6 letters of `pantry` can be matched), so the distance is $6 + 6 - 2\cdot 4 = 4$: delete `l` and `e`, insert `r` and `y`.
4. Explain why the DP for the distance alone needs three rows when twiddle is allowed but only two otherwise.
   **Solution.** Every transition except twiddle reads row $i$ or $i-1$; twiddle reads $\mathrm{cost}[i-2, j-2]$, so row $i-2$ must still be in memory while row $i$ is filled.
5. Give the alignment of `GATC` and `GTC` maximising match $+1$, mismatch $-1$, gap $-2$, and its score.
   **Solution.** `GATC` / `G-TC`: matches G, T, C (+3) and one gap ($-2$): score 1. Any alignment needs at least one gap because the lengths differ, and this one matches all three characters of `GTC`, so 1 is optimal.
