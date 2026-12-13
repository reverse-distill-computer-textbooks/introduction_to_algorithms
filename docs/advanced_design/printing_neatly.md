# Printing Neatly

## What it is
Typeset a paragraph of `n` words (lengths `l₁…lₙ`) on lines of at most `M` characters so that the text looks even. If a line holds words `i…j`, the number of extra spaces at its end is `M − j + i − Σ l_k`, and the line costs the **cube** of that number (the last line is free). Minimise the total cost. This is the idea behind Knuth–Plass line breaking in TeX; cubes punish a few very loose lines more than many slightly loose ones.

**Precise statement.** Words keep their order and are not hyphenated; consecutive words on a line are separated by exactly one space; every $l_k \le M$ (otherwise no layout exists). Define
$$\text{extras}(i,j) = M - (j - i) - \sum_{k=i}^{j} l_k,$$
the $j - i$ being the spaces between the words. Words $i..j$ fit on one line iff $\text{extras}(i,j) \ge 0$. The line cost is
$$lc(i,j) = \begin{cases} \infty & \text{extras}(i,j) < 0,\\ 0 & j = n \text{ and extras}(i,j) \ge 0,\\ \text{extras}(i,j)^3 & \text{otherwise.}\end{cases}$$
A layout is a choice of break points $0 = b_0 < b_1 < \dots < b_r = n$ (line $t$ holds words $b_{t-1}+1..b_t$); there are $2^{n-1}$ of them.

## How it works
Let `c[j]` be the minimum cost of setting the first `j` words. The last line contains words `i+1…j` for some `i`:

`c[j] = min_{i<j, line fits} ( c[i] + cost(i+1, j) )`.

Record the argmin to rebuild the line breaks. Only `O(M)` candidate starts need examining for each `j`, because a line holds at most `⌈M/2⌉` words.

```mermaid
flowchart LR
  c0["c[0]=0"] --> c2["c[2]"] --> c5["c[5]"] --> cn["c[n]"]
  c0 --> c3["c[3]"] --> cn
  c2 --> c4["c[4]"] --> cn
```

### Pseudocode
```text
PRINT-NEATLY(l[1..n], M)
  c[0] = 0
  for j = 1 to n
      c[j] = ∞;  width = -1
      for i = j downto 1                    // first word of the last line
          width = width + 1 + l[i]          // l[i] + ... + l[j] plus (j - i) spaces
          if width > M: break               // adding more words only widens the line
          cost = 0 if j == n else (M - width)^3
          if c[i-1] + cost < c[j]
              c[j] = c[i-1] + cost;  brk[j] = i - 1
  // reconstruction: last line is words brk[n]+1 .. n, then recurse on brk[n]
  return c[n], brk
```
Scanning $i$ downward lets the width be updated in $O(1)$ and stops as soon as the line overflows.

## Correctness
**Optimal substructure.** Consider an optimal layout of words $1..j$ and let its last line hold words $i..j$. The lines before it form a layout of words $1..i-1$; if that layout were not optimal, replacing it with a cheaper one leaves the last line unchanged and lowers the total. So $c[j] = c[i-1] + lc(i,j)$ for the right $i$, and minimising over all $i$ gives
$$c[0] = 0, \qquad c[j] = \min_{1 \le i \le j} \big(c[i-1] + lc(i,j)\big).$$
The last-line rule needs no special state: only lines ending at word $n$ are free, and $lc$ already knows whether $j = n$.

**Loop invariant.** At the start of iteration $j$, $c[0..j-1]$ are optimal. The inner loop reads only $c[i-1]$ with $i - 1 < j$, so $c[j]$ is computed correctly; termination gives $c[n]$.

**Why greedy fails.** Filling each line as full as possible is optimal for the cost "sum of extras" (linear), but with cubed extras it can leave one very loose line where two moderately loose lines would be cheaper (see the worked example). Cubing makes the cost *convex*, which rewards evenness.

## Running time
Outer loop $n$ iterations; the inner loop stops after at most $\lceil M/2 \rceil$ words, since $k$ words need at least $2k - 1 \le M$ characters. Time $O(n \min(n, M))$, i.e. $O(nM)$, and $\Theta(n^2)$ without the early break. Space $\Theta(n)$ for `c` and `brk` (computing extras on the fly avoids an $n \times n$ table).

## Worked example
$M = 6$, words "time a to relax" (my own), lengths $4, 1, 2, 5$.

- $c[1]$: line {time}: extras $6 - 4 = 2$, cost 8. $c[1] = 8$.
- $c[2]$: {a}: extras 5, $c[1] + 125 = 133$; {time a}: width $4+1+1 = 6$, extras 0, $c[0] + 0 = 0$. $c[2] = 0$.
- $c[3]$: {to}: extras 4, $c[2] + 64 = 64$; {a to}: width 4, extras 2, $c[1] + 8 = 16$; {time a to}: width 9 > 6, stop. $c[3] = 16$, break after word 1.
- $c[4]$ (last line, free if it fits): {relax}: fits, $c[3] + 0 = 16$; {to relax}: width 8 > 6, stop. $c[4] = 16$.

Optimal layout:
```text
time      (2 extra spaces, cost 8)
a to      (2 extra spaces, cost 8)
relax     (last line, free)
```
Total 16. The greedy layout `time a` / `to` / `relax` costs $0 + 4^3 = 64$. ✓ (Exhaustive enumeration of all $2^3$ break patterns confirms 16.)

## Complexity
O(n·M) time, O(n) space (O(n²) without the width cut-off).

## When to use it
Word processors, e-book reflow, caption wrapping; also a template for "optimal segmentation" problems (word break, bin partitioning with convex costs).

It is a shortest path in the DAG whose vertices are break positions $0..n$ and whose edge $(i-1) \to j$ has weight $lc(i,j)$ — compare [longest simple path in a DAG](#/longest_simple_path_dag) and [breaking a string](#/breaking_a_string).

## In this implementation
`print_neatly` returns the cost and how many words go on each line; `layout` typesets real words. Tests compare the DP with exhaustive enumeration of all break placements.

`print_neatly(lens, m)` returns `None` if some word is longer than `m`; it scans the start of the last line downward with a running width and breaks on overflow, charging 0 to any line that ends at the last word, as in the pseudocode.

## Exam traps
- The number of extra spaces subtracts the $j - i$ *inter-word* spaces, not $j - i + 1$.
- The last line is free only if it **fits**; it is not exempt from the width limit.
- Greedy line filling is not optimal for cubic cost (it is for linear cost).
- $c[j]$ depends on $c[i-1]$, not $c[i]$, when the last line starts at word $i$ — an easy off-by-one.
- The running time is $O(nM)$ only with the early break; otherwise state $\Theta(n^2)$.

## Practice problems
1. $M = 8$, word lengths $3, 1, 1, 4, 4, 1$. Find the optimal cost and compare with greedy.
   **Solution.** Greedy: {3,1,1} width 7, extras 1, cost 1; {4} (adding the next 4 would need width 9), extras 4, cost 64; {4,1} last line, free. Total 65. Better: {3,1} width 5, extras 3, cost 27; {1,4} width 6, extras 2, cost 8; {4,1} last, free. Total **35**, which the DP confirms is optimal.
2. What is the maximum number of words that fit on a line of width $M = 11$?
   **Solution.** $k$ words of length $\ge 1$ need at least $k + (k-1) = 2k - 1$ characters, so $2k - 1 \le 11$ gives $k \le 6 = \lceil 11/2 \rceil$.
3. Change the cost to the plain number of extra spaces (not cubed) on every line except the last. Show that greedy line filling is then optimal.
   **Solution.** Let a layout have $r$ lines, let $L = \sum_k l_k$, and let $S$ be the width of the last line. Lines $1..r-1$ together use $L + (n - r) - S$ characters (words plus the $n - r$ inter-word spaces of all lines, minus the last line), so the cost is $(r-1)M - (L + n - r - S) = (r-1)(M+1) - L - n + 1 + S$. It grows with $r$ and with $S$. Greedy uses the fewest lines, and among layouts with that many lines it starts the last line as late as possible (by induction, after $t$ lines greedy has placed at least as many words as any layout), so its last line is the shortest. Hence greedy minimises both terms.
4. In the worked example ("time a to relax", $M = 6$), suppose the last line is **not** free but costs its cubed extras like the others. What is the new optimum?
   **Solution.** Feasible layouts: `time`/`a to`/`relax`: $8 + 8 + 1 = 17$; `time a`/`to`/`relax`: $0 + 64 + 1 = 65$; `time`/`a`/`to`/`relax`: $8 + 125 + 64 + 1 = 198$. These are the only feasible layouts, because `relax` must sit alone (`to relax` needs width 8). The optimum is **17**, with the same breaks as before.
5. How many entries does the DP fill for $n$ words, and what are its space requirements if you also need the layout?
   **Solution.** $n + 1$ values $c[0..n]$ and $n$ break pointers: $\Theta(n)$ space; the layout is read by following `brk` from $n$ down to 0 and reversing.
