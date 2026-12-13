# Rod Cutting

## What it is
Given a rod of length `n` and a table of prices `p_i` for pieces of length `i`, cut the rod (possibly not at all) to maximise total revenue. The 3rd and 4th editions use it as the first dynamic-programming example; the 1st and 2nd editions used assembly-line scheduling instead.

**Precise statement.** Input: an integer $n \ge 0$ and prices $p_1, \dots, p_n$ (non-negative). A *cutting* is a composition $n = i_1 + i_2 + \dots + i_k$ with every $i_t \ge 1$; its revenue is $p_{i_1} + \dots + p_{i_k}$. Output: the maximum revenue $r_n$ and a cutting that achieves it. Cuts are made at integer positions and are free (unless a variant says otherwise). There are $2^{n-1}$ cuttings, because each of the $n-1$ integer positions is either cut or not.

## How it works
**Optimal substructure:** the best revenue satisfies `r_n = max_{1≤i≤n} (p_i + r_{n−i})` — cut off a first piece of length `i` and solve the remainder optimally.

Three ways to evaluate it:
1. **Naive recursion** `CUT-ROD` recomputes the same subproblems: `T(n) = 1 + Σ T(j) = 2ⁿ`.
2. **Top-down with memoization** stores each `r_j` after computing it.
3. **Bottom-up**: solve sizes `0, 1, …, n` in order; `Θ(n²)` thanks to the subproblem graph with `n+1` vertices and `n(n+1)/2` edges.

`EXTENDED-BOTTOM-UP-CUT-ROD` also records `s_j`, the size of the first piece in an optimal solution, so the cut can be printed.

```mermaid
flowchart LR
  r0["r0=0"] --> r1["r1"] --> r2["r2"] --> r3["r3"] --> r4["r4"]
  r0 --> r2
  r0 --> r3
  r1 --> r3
  r0 --> r4
  r1 --> r4
  r2 --> r4
```

### Pseudocode
```text
EXTENDED-BOTTOM-UP-CUT-ROD(p, n)
  r[0] = 0
  for j = 1 to n                     // solve sizes in increasing order
      q = -∞
      for i = 1 to j                 // length of the first piece
          if p[i] + r[j - i] > q
              q = p[i] + r[j - i]
              s[j] = i               // remember the best first piece
      r[j] = q
  return r, s

PRINT-CUT(s, n)
  while n > 0
      print s[n];  n = n - s[n]

MEMOIZED-CUT-ROD(p, n)               // top-down
  r[0..n] = all "unknown"
  return AUX(p, n, r)
AUX(p, k, r)
  if r[k] known: return r[k]
  q = 0 if k == 0 else max over i in 1..k of p[i] + AUX(p, k - i, r)
  r[k] = q;  return q
```

## Correctness
**Why the recurrence is right (cut-and-paste).** Any optimal cutting of a rod of length $n \ge 1$ has some first piece, of length $i$. The remaining pieces form a cutting of length $n-i$. If that remainder were not optimal for length $n-i$, replacing it by an optimal one would raise the total revenue, contradicting optimality. So $r_n = p_i + r_{n-i}$ for the right $i$, and taking the maximum over all $i$ cannot miss it. Conversely every value $p_i + r_{n-i}$ is achievable, so the maximum is never too large. Base case $r_0 = 0$ (the empty cutting).

**Loop invariant for the bottom-up version.** At the start of iteration $j$ of the outer loop, $r[0..j-1]$ hold the optimal revenues for lengths $0..j-1$. *Initialization:* only $r[0]=0$, correct. *Maintenance:* the inner loop reads only $r[j-i]$ with $j-i<j$, which are correct, so it computes $\max_i (p_i + r_{j-i}) = r_j$. *Termination:* $j = n+1$, so $r[n]$ is optimal.

## Running time
- **Naive.** Let $T(n)$ be the number of calls made by `CUT-ROD(p, n)`, counting the top call. Then $T(0)=1$ and $T(n) = 1 + \sum_{j=0}^{n-1} T(j)$. Subtracting the equation for $n-1$ gives $T(n) - T(n-1) = T(n-1)$, so $T(n) = 2T(n-1) = 2^n$. (For $n=5$ the recursion really makes 32 calls.)
- **Bottom-up.** The inner loop runs $j$ times, so the total is $\sum_{j=1}^{n} j = n(n+1)/2 = \Theta(n^2)$.
- **Memoized.** Each subproblem $k$ is solved once and does $\Theta(k)$ work, again $\Theta(n^2)$. In general a memoized DP runs in time proportional to the number of vertices plus edges of its subproblem graph.
- **Space.** $\Theta(n)$ for `r` and `s` (plus $\Theta(n)$ recursion depth for top-down).

## Worked example
Prices (my own): $p_1..p_6 = 2, 5, 7, 11, 12, 15$, rod length $n = 6$.

| $j$ | candidates $p_i + r_{j-i}$ for $i = 1..j$ | $r_j$ | $s_j$ |
|---|---|---|---|
| 1 | 2+0 | 2 | 1 |
| 2 | 2+2, 5+0 | 5 | 2 |
| 3 | 2+5, 5+2, 7+0 | 7 | 1 |
| 4 | 2+7, 5+5, 7+2, 11+0 | 11 | 4 |
| 5 | 2+11, 5+7, 7+5, 11+2, 12+0 | 13 | 1 |
| 6 | 2+13, 5+11, 7+7, 11+5, 12+2, 15+0 | 16 | 2 |

Reconstruction: $s_6 = 2$, leaving 4; $s_4 = 4$, leaving 0. Pieces $\{2, 4\}$, revenue $5 + 11 = 16$. Check: selling the whole rod gives only 15. Ties (for $j=3$ both $1+2$ and the uncut 3 give 7) are broken toward the first $i$ found because the test is strict `>`.

## Complexity
Naive Θ(2ⁿ); memoized or bottom-up Θ(n²) time, Θ(n) space.

## When to use it
Any "cut/partition into pieces" optimisation: stock cutting, bandwidth allocation, text segmentation. It teaches the four-step DP recipe: characterise structure, define the recurrence, compute bottom-up, construct the solution.

**Variants.** At most $K$ pieces: add the piece count to the state, $R[j][k] = \max_i (p_i + R[j-i][k-1])$, time $\Theta(n^2 K)$. If part of the rod may be thrown away, also allow $r_j \ge r_{j-1}$. Rod cutting is the *unbounded knapsack* with weight = length and value = price (with non-negative prices, filling the capacity exactly loses nothing) — compare [0-1 knapsack](#/knapsack_01) and [coin change](#/coin_change).

## In this implementation
Prices of the book's Figure 15.1; all four evaluation strategies are tested against the revenues table `1, 5, 8, 10, 13, 17, 18, 22, 25, 30`, plus the version with a per-cut cost (Exercise 15.1-3).

`extended_bottom_up_cut_rod(p, n)` returns the lists `r` and `s` exactly as in the pseudocode (strict comparison, so the first best piece wins), and `cut_rod_solution` walks `s` to list the piece sizes. Prices are passed as a list with `p[0] = 0`.

## Exam traps
- Writing $r_n = \max_i (r_i + r_{n-i})$ is also correct but solves two subproblems per choice; the standard form uses one *uncut* first piece $p_i$ so only one subproblem appears.
- Forgetting $i = n$ (no cut at all) in the max.
- Claiming the naive recursion is $\Theta(n^2)$ or $\Theta(n!)$: it makes exactly $2^n$ calls.
- Greedy by best price per unit length is **not** optimal in general; you need the DP.
- $\Theta(n^2)$ is genuinely polynomial here, because the input contains $n$ prices. (Contrast knapsack, where $W$ is a number, not a count.)
- Reconstructing the cut from $r$ alone needs a re-scan; store $s$.

## Practice problems
1. Prices $p_1..p_4 = 3, 7, 8, 9$. Find $r_4$ and an optimal cutting.
   **Solution.** $r_1 = 3$; $r_2 = \max(3+3, 7) = 7$; $r_3 = \max(3+7, 7+3, 8) = 10$ ($s_3=1$); $r_4 = \max(3+10, 7+7, 8+3, 9) = 14$ ($s_4 = 2$). Pieces $2 + 2$, revenue 14.
2. Prices $p_1..p_5 = 1, 3, 5, 9, 10$. Is it worth cutting a rod of length 5?
   **Solution.** $r_1..r_4 = 1, 3, 5, 9$ (each uncut length is at least as good as any split, e.g. $r_4 = \max(1+5, 3+3, 5+1, 9) = 9$). $r_5 = \max(1+9, 3+5, 5+3, 9+1, 10) = 10$, achieved both by $1+4$ and by selling whole, so cutting gains nothing. The strict test reports $s_5 = 1$, i.e. pieces $1+4$.
3. Show that a memoized implementation makes $\Theta(n^2)$ recursive calls in total, not just $\Theta(n)$.
   **Solution.** Each subproblem $k \ge 1$ is *expanded* once, and its expansion makes $k$ calls (one per first piece). Summing over $k = 1..n$ gives $n(n+1)/2$ calls, plus the top call. Calls that hit the table return in $O(1)$, so the time is $\Theta(n^2)$.
4. Add a limit of at most $K$ pieces. With the worked example's prices, what is the best revenue for $n = 6$ with $K = 1$ and with $K = 2$?
   **Solution.** $K=1$ forbids cuts: revenue $p_6 = 15$. $K = 2$: best of $p_6 = 15$ and $p_i + p_{6-i}$ for $i = 1..5$, which are $2+12, 5+11, 7+7, 11+5, 12+2$; the maximum is $16$ (pieces 2 and 4). It equals the unlimited optimum because that optimum uses only two pieces.
5. Why does the subproblem graph for rod cutting have exactly $n(n+1)/2$ edges?
   **Solution.** Vertex $j$ has an edge to every $j - i$ for $i = 1..j$, i.e. out-degree $j$. Summing $j$ from 1 to $n$ gives $n(n+1)/2$.
