# Assembly-Line Scheduling

## What it is
A factory has two assembly lines with `n` stations each. Station `S_{i,j}` takes time `a_{i,j}`; a chassis may stay on its line or pay a transfer time `t_{i,j}` to move to the other line after station `j`. There are entry (`e_i`) and exit (`x_i`) times. Which stations should be chosen from each line to minimise total time? This was the introductory dynamic-programming example of the 2nd edition; the 3rd edition replaced it with [rod cutting](#/rod_cutting).

**Precise statement.** Lines $i \in \{1,2\}$, stations $j = 1..n$. Station $S_{i,j}$ costs $a_{i,j}$. Station $j$ of both lines does the same job, so a chassis visits exactly one of $S_{1,j}, S_{2,j}$ for each $j$, in order of $j$. Staying on the same line between $j$ and $j+1$ is free; leaving line $i$ after station $j$ costs $t_{i,j}$ ($1 \le j < n$). Entering line $i$ costs $e_i$, leaving it after station $n$ costs $x_i$. A solution is a sequence of lines $\ell_1,\dots,\ell_n$; minimise
$$e_{\ell_1} + \sum_{j=1}^{n} a_{\ell_j,j} + \sum_{j<n,\ \ell_{j+1}\ne \ell_j} t_{\ell_j,j} + x_{\ell_n}.$$
There are $2^n$ sequences, so brute force is exponential.

## How it works
Let `f_i[j]` be the fastest time to get a chassis through station `S_{i,j}`:

`f_1[j] = min( f_1[j−1] + a_{1,j},  f_2[j−1] + t_{2,j−1} + a_{1,j} )`

and symmetrically for line 2. Bruteforce examines `2ⁿ` subsets of stations; the DP computes both `f` rows in Θ(n) and records which line was used (`l_i[j]`) to reconstruct the path.

```mermaid
flowchart LR
  e1(["entry"]) --> S11 --> S12 --> S13 --> x1(["exit"])
  e1 --> S21 --> S22 --> S23 --> x1
  S11 -. t .-> S22
  S21 -. t .-> S12
  S12 -. t .-> S23
  S22 -. t .-> S13
```

Base cases $f_1[1] = e_1 + a_{1,1}$ and $f_2[1] = e_2 + a_{2,1}$; the answer is $f^* = \min(f_1[n] + x_1,\ f_2[n] + x_2)$, with $\ell^*$ the line achieving it.

### Pseudocode
```text
FASTEST-WAY(a, t, e, x, n)
  f1[1] = e1 + a[1,1];   f2[1] = e2 + a[2,1]
  for j = 2 to n
      // line 1: arrive from S1,j-1 (stay) or from S2,j-1 (pay t[2,j-1])
      if f1[j-1] ≤ f2[j-1] + t[2,j-1]
          f1[j] = f1[j-1] + a[1,j];             l1[j] = 1
      else f1[j] = f2[j-1] + t[2,j-1] + a[1,j]; l1[j] = 2
      // line 2: symmetric
      if f2[j-1] ≤ f1[j-1] + t[1,j-1]
          f2[j] = f2[j-1] + a[2,j];             l2[j] = 2
      else f2[j] = f1[j-1] + t[1,j-1] + a[2,j]; l2[j] = 1
  if f1[n] + x1 ≤ f2[n] + x2:  f* = f1[n] + x1;  l* = 1
  else                         f* = f2[n] + x2;  l* = 2
  return f*, l*, l1, l2

PRINT-STATIONS(l*, l1, l2, n)        // prints stations from n down to 1
  i = l*;  print "line i, station n"
  for j = n downto 2
      i = l_i[j];  print "line i, station j-1"
```

## Correctness
**Optimal substructure (cut-and-paste).** Consider a fastest route through $S_{1,j}$, $j \ge 2$. It arrives either from $S_{1,j-1}$ or from $S_{2,j-1}$. In either case the part of the route up to that predecessor must itself be a fastest route through the predecessor: if a faster one existed, splicing it in would give a faster route through $S_{1,j}$, a contradiction. So $f_1[j]$ is the better of "fastest through $S_{1,j-1}$, then $a_{1,j}$" and "fastest through $S_{2,j-1}$, then $t_{2,j-1}$ and $a_{1,j}$" — exactly the recurrence. Induction on $j$ shows every $f_i[j]$ is correct, and every complete route ends at $S_{1,n}$ or $S_{2,n}$, so $f^*$ is correct.

**Why not plain recursion?** Computing $f_1[n]$ recursively calls both $f_1[n-1]$ and $f_2[n-1]$, each of which calls both entries of column $n-2$, and so on: the call tree doubles at every level, so early entries are recomputed exponentially often — overlapping subproblems. Filling the table column by column computes each of the $2n$ values once.

**Graph view.** Make a vertex per station plus a source and sink; edges carry the costs (put $a_{i,j}$ on edges entering $S_{i,j}$). Routes are source–sink paths in a DAG with $2n+2$ vertices and $4n$ edges, and FASTEST-WAY is [DAG shortest paths](#/dag_shortest_paths) processed in topological (column) order.

## Worked example
My own instance with $n = 4$:

| | j=1 | j=2 | j=3 | j=4 |
|---|---|---|---|---|
| $a_{1,j}$ | 2 | 8 | 1 | 5 |
| $a_{2,j}$ | 5 | 3 | 9 | 2 |
| $t_{1,j}$ (leave line 1) | 1 | 4 | 4 | – |
| $t_{2,j}$ (leave line 2) | 1 | 3 | 2 | – |

$e_1 = 1, e_2 = 4, x_1 = 3, x_2 = 1$.

```text
j=1: f1 = 1+2 = 3                    f2 = 4+5 = 9
j=2: f1 = min(3+8, 9+1+8)  = 11 (l=1)  f2 = min(9+3, 3+1+3)  = 7  (l=1)
j=3: f1 = min(11+1, 7+3+1) = 11 (l=2)  f2 = min(7+9, 11+4+9) = 16 (l=2)
j=4: f1 = min(11+5, 16+2+5)= 16 (l=1)  f2 = min(16+2, 11+4+2)= 17 (l=1)
exit: f1+x1 = 19, f2+x2 = 18  →  f* = 18, l* = 2
backtrack: S2,4 ← l2[4]=1 → S1,3 ← l1[3]=2 → S2,2 ← l2[2]=1 → S1,1
route: line 1, 2, 1, 2
```
Check by adding the route directly: $1 + 2 + 1 + 3 + 3 + 1 + 4 + 2 + 1 = 18$ (entry, $a_{1,1}$, transfer, $a_{2,2}$, transfer, $a_{1,3}$, transfer, $a_{2,4}$, exit). Brute force over all 16 routes confirms 18 is the unique optimum; the next best routes cost 19.

## Complexity
Θ(n) time and space versus Θ(2ⁿ) for enumeration.

Each of the $2(n-1)$ table entries takes Θ(1). If only $f^*$ is needed, keep just the previous column: Θ(1) extra space. With $k$ lines and transfers allowed between any pair, the same idea costs Θ(nk²).

## When to use it
It is the simplest example of a DP on a *layered DAG* — the same pattern as shortest paths in a [DAG](#/dag_shortest_paths), Viterbi decoding or pipeline scheduling.

## In this implementation
The book's Figure 15.2 instance (fastest time 38, path S1,1 → S2,2 → S1,3 → S2,4 → S2,5 → S1,6) is a test; a brute-force enumerator validates random instances up to 9 stations.

`fastest_way(a, t, e, x)` uses 0-based lines and stations, `t[i][j]` is the cost of leaving line `i` after station `j`, and it returns `(f*, path)` where `path[j]` is the line (0 or 1) used at station `j`. Ties prefer staying on the same line and, at the exit, line 1.

## Exam traps
* The transfer cost belongs to the line being **left**: arriving at $S_{1,j}$ from line 2 costs $t_{2,j-1}$, not $t_{1,j-1}$.
* Don't forget $e_i$ in the base case and $x_i$ at the end; the best $f_i[n]$ is not necessarily the best route.
* Reconstruction runs **backwards** from $\ell^*$ using the stored $l_i[j]$; printing forwards needs recursion or a stack.
* Greedy (take the cheaper station at each $j$) fails because transfer costs couple neighbouring choices.

## Practice problems
1. Solve $n=3$ with $a_1 = (3,8,2)$, $a_2 = (5,2,6)$, $t_1 = (1,2)$, $t_2 = (3,1)$, $e = (1,1)$, $x = (2,2)$.
   **Solution.** $f_1[1] = 4$, $f_2[1] = 6$. $j=2$: $f_1 = \min(4+8, 6+3+8) = 12$; $f_2 = \min(6+2, 4+1+2) = 7$ (from line 1). $j=3$: $f_1 = \min(12+2, 7+1+2) = 10$ (from line 2); $f_2 = \min(7+6, 12+2+6) = 13$. Exit: $10+2 = 12$ vs $13+2 = 15$, so $f^* = 12$ via lines 1, 2, 1.
2. In the graph view, how many vertices and edges are there, and what does DAG shortest paths cost?
   **Solution.** $2n$ stations + source + sink = $2n+2$ vertices. Edges: 2 entry, 2 exit, and between consecutive columns 2 "stay" + 2 "switch" edges, i.e. $4(n-1)+4 = 4n$. DAG shortest paths is Θ(V+E) = Θ(n).
3. Generalise to $k$ lines where moving from line $i$ to line $i'$ after station $j$ costs $t_{i,i',j}$ (with $t_{i,i,j} = 0$). Give the recurrence and running time.
   **Solution.** $f_{i}[j] = a_{i,j} + \min_{i'} (f_{i'}[j-1] + t_{i',i,j-1})$, $f_i[1] = e_i + a_{i,1}$, $f^* = \min_i (f_i[n] + x_i)$. There are $nk$ entries, each a minimum over $k$ predecessors: Θ(nk²) time.
4. Give an instance with $n = 2$ where taking the cheaper station at every step is not optimal.
   **Solution.** $a_1 = (1, 10)$, $a_2 = (2, 1)$, $t_1 = (20)$, $t_2 = (20)$, $e = x = (0,0)$. Station-by-station greedy picks $S_{1,1}$ (1) then $S_{2,2}$ (1), paying the transfer: $1 + 20 + 1 = 22$. Staying on line 1 costs 11 and staying on line 2 costs 3, which is optimal.
