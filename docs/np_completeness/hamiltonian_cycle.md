# Hamiltonian Cycle & Exact TSP

## What it is
A **Hamiltonian cycle** visits every vertex of a graph exactly once and returns to the start. Deciding whether one exists is **NP-complete** (Section 34.5.3) — in contrast to the [Euler tour](#/euler_tour) that uses every *edge* once, which is easy. Its optimisation cousin, the **travelling-salesman problem (TSP)**, asks for the cheapest Hamiltonian cycle in a weighted complete graph (also NP-complete, via [reduction](#/np_reductions)).

**Languages.** HAM-CYCLE $= \{\langle G\rangle : G$ has a Hamiltonian cycle$\}$ (a graph with one is *Hamiltonian*). TSP $= \{\langle G, c, k\rangle : G$ complete with integer costs $c$, and some tour costs $\le k\}$. Both are in NP (certificate: the vertex order, see [verification](#/np_verification)). HAM-CYCLE is NP-hard by the reduction VERTEX-COVER ≤ₚ HAM-CYCLE (edge widgets chained through "selector" vertices), and TSP by HAM-CYCLE ≤ₚ TSP with 0/1 costs. The directed version and HAM-PATH (no return edge) are NP-complete too.

## How it works
No polynomial algorithm is known, so exact solvers are exponential:
* **Backtracking**: extend a path vertex by vertex, undoing choices on dead ends. Worst case `Θ(n!)`, but pruning makes it practical for sparse graphs.
* **Held–Karp dynamic programming**: let `D[S, j]` be the cheapest path starting at city 0, visiting exactly the set `S`, and ending at `j ∈ S`:
  `D[S, j] = min_{i ∈ S∖{j}} D[S∖{j}, i] + d(i, j)`. The answer is `min_j D[all, j] + d(j, 0)`. There are `n·2ⁿ` states with `O(n)` transitions each: **Θ(n² 2ⁿ)** — far better than `n!`.

```mermaid
flowchart LR
  S0["{0}"] --> S1["{0,1}"] --> S2["{0,1,2}"] --> S3["{0,1,2,3}"]
  S0 --> T1["{0,2}"] --> S2
  T1 --> T2["{0,2,3}"] --> S3
```

### Held–Karp pseudocode
Here $S$ ranges over subsets of $\{1, \ldots, n-1\}$ (city 0 is the fixed start and is not stored), encoded as bitmasks.
```text
HELD-KARP(d[0..n-1][0..n-1])
  for j = 1 to n-1: D[{j}, j] = d(0, j)
  for size = 2 to n-1:
      for each S ⊆ {1..n-1} with |S| = size, and each j ∈ S:
          D[S, j] = min over i ∈ S − {j} of D[S − {j}, i] + d(i, j)
          parent[S, j] = the minimising i
  best = min over j of D[{1..n-1}, j] + d(j, 0)
  rebuild the tour by following parent pointers back from the best j
```
**Correctness (optimal substructure).** Take a cheapest path that starts at 0, visits exactly $S$ and ends at $j$; let $i$ be the city before $j$. Its prefix is a path from 0 through exactly $S \setminus \{j\}$ ending at $i$, and it must be a *cheapest* such path, or swapping in a cheaper one would improve the whole. So the recurrence's minimum over $i$ is exact. Increasing $|S|$ means every subproblem is solved before it is used. A tour closes with one more edge back to 0, hence the final minimum. The code processes masks in increasing numeric order instead of by size; that is also valid, because $S \setminus \{j\}$ is numerically smaller than $S$.

**Running time.** $(n-1)2^{n-2}$ pairs $(S, j)$ with $j \in S$, each minimising over $< n$ predecessors: $\Theta(n^2 2^n)$ time, $\Theta(n 2^n)$ space. For $n = 20$: about $20^2 \cdot 2^{20} \approx 4 \times 10^8$ basic steps versus $19!/2 \approx 6 \times 10^{16}$ distinct tours.

### Backtracking pseudocode
```text
HAM-BACKTRACK(path)                 // path starts as [0]
  if |path| = n: return edge(last(path), 0)
  for each unused neighbour v of last(path):
      append v; mark used
      if HAM-BACKTRACK(path): return TRUE
      remove v; unmark
  return FALSE
```
Fixing the start vertex is free (a cycle can be rotated to start anywhere), saving a factor $n$.

## Worked example
**Held–Karp on 4 cities** with $d(0,1)=3, d(0,2)=7, d(0,3)=2, d(1,2)=4, d(1,3)=6, d(2,3)=5$ (symmetric).

| $S$ | $j$ | $D[S,j]$ | via |
|---|---|---|---|
| {1} | 1 | 3 | 0→1 |
| {2} | 2 | 7 | 0→2 |
| {3} | 3 | 2 | 0→3 |
| {1,2} | 1 | 11 | $D[\{2\},2] + 4$ |
| {1,2} | 2 | 7 | $D[\{1\},1] + 4$ |
| {1,3} | 1 | 8 | $D[\{3\},3] + 6$ |
| {1,3} | 3 | 9 | $D[\{1\},1] + 6$ |
| {2,3} | 2 | 7 | $D[\{3\},3] + 5$ |
| {2,3} | 3 | 12 | $D[\{2\},2] + 5$ |
| {1,2,3} | 1 | 11 | $\min(D[\{2,3\},2]+4,\ D[\{2,3\},3]+6) = \min(11, 18)$ |
| {1,2,3} | 2 | 12 | $\min(D[\{1,3\},1]+4,\ D[\{1,3\},3]+5) = \min(12, 14)$ |
| {1,2,3} | 3 | 12 | $\min(D[\{1,2\},1]+6,\ D[\{1,2\},2]+5) = \min(17, 12)$ |

Closing: $11 + d(1,0) = 14$, $12 + d(2,0) = 19$, $12 + d(3,0) = 14$. Optimum **14**, tour $0 \to 3 \to 2 \to 1 \to 0$ ($2 + 5 + 4 + 3$), the reverse of $0\to1\to2\to3\to0$. Enumerating all six orders gives costs 14, 21, 19, 21, 19, 14 ✓ — and `traveling_salesman_exact` returns `(14.0, [0, 3, 2, 1])`.

**Backtracking** on vertices $0..5$ with edges $01, 02, 12, 13, 24, 34, 35, 45$ (neighbours tried in increasing order):
1. $0,1,2,4,3,5$ — all six used, but $50$ is not an edge → back up.
2. $0,1,2,4,5,3$ — no edge $30$ → back up; vertex 2 has no other option.
3. $0,1,3,4,2$ — dead end (2's neighbours used); $0,1,3,4,5$ — dead end.
4. $0,1,3,5,4,2$ — and $20$ is an edge: **Hamiltonian cycle** $0\,1\,3\,5\,4\,2\,0$.

Five leaves explored; on a graph with no Hamiltonian cycle (e.g. the star in the demo) the search must exhaust every branch before answering "no".

## Complexity
Backtracking `O(n!)` worst case; Held–Karp `Θ(n² 2ⁿ)` time, `Θ(n 2ⁿ)` space — feasible up to ~25 cities.

## When to use it
Small instances needing exact answers: circuit-board drilling subproblems, DNA fragment assembly, route planning with few stops. For larger instances use heuristics ([Christofides](#/approx_tsp), Lin–Kernighan) or restricted tours ([bitonic TSP](#/bitonic_tsp)).

## In this implementation
`traveling_salesman_exact` accepts `f64::INFINITY` for missing edges, so the same DP decides Hamiltonicity; tests compare it with permutation search for up to 8 cities and cross-check backtracking against it on 200 random graphs (balanced yes/no). The DP table has $2^{n-1}$ masks over cities $1..n-1$ and stores parent pointers to rebuild the tour; `has_hamiltonian_cycle_dp` gives edges cost 0 and non-edges $\infty$ and asks whether any finite tour exists.

## Exam traps
* Euler (every edge once) is in P — check degrees and connectivity; Hamilton (every vertex once) is NP-complete. Don't mix them up.
* Held–Karp is **exponential**; $n^2 2^n$ beats $n!$ but is not polynomial. It does not contradict NP-completeness.
* The DP state needs both the set *and* the last city; the set alone loses which edge closes the next step.
* Sufficient conditions such as Dirac's theorem (every degree $\ge n/2$ ⇒ Hamiltonian, $n \ge 3$) give a fast "yes" for dense graphs only; they are not a decision procedure.

## Practice problems
1. How many entries does the Held–Karp table have for $n = 10$, and roughly how many additions?
   **Solution.** Pairs $(S, j)$ with $j \in S \subseteq \{1..9\}$: $9 \cdot 2^{8} = 2304$. Each entry takes the minimum over $|S| - 1$ predecessors; summing $\sum_{s} \binom{9}{s} s (s-1) = 9 \cdot 8 \cdot 2^{7} = 9216$ additions — versus $9!/2 = 181\,440$ distinct tours.
2. Reduce HAM-PATH (is there a path visiting every vertex once?) from HAM-CYCLE.
   **Solution.** Pick a vertex $v$; add a copy $v'$ adjacent to all of $v$'s neighbours, a new vertex $s$ adjacent only to $v$, and $t$ adjacent only to $v'$. Degree-1 vertices $s, t$ must be the path's ends, so a Hamiltonian path is $s, v, \ldots, u, v', t$ with $u$ a neighbour of $v$ — exactly a Hamiltonian cycle $v \ldots u\, v$ of $G$, and conversely. Polynomial; brute-force checked on 150 random graphs.
3. Explain why fixing city 0 as the start loses no optimal tour, and what factor it saves.
   **Solution.** A tour is a cycle; rotating it to begin at 0 does not change its cost. Without the fix the table would have $n$ times as many start choices (and backtracking would explore every rotation of the same cycle), so fixing saves a factor of $n$.
