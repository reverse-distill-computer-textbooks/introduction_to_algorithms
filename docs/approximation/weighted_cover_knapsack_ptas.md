# Weighted Set Cover, Maximal Matching & 0-1 Knapsack FPTAS

## What it is
Four foundational approximation procedures from Chapter 35 problem sets complementing [greedy set cover](#/greedy_set_cover) and [approximate subset sum](#/approx_subset_sum):
1. **Weighted Greedy Set Cover (Problem 35-3)**: Picks sets minimizing cost per newly covered element, preserving the $H(d)$-approximation guarantee.
2. **2-Approximate Maximal Matching (Problem 35-4)**: Any inclusion-maximal matching satisfies $|M| \ge \frac{1}{2}|M^*|$ because every optimal edge shares an endpoint with at least one edge in $M$.
3. **Maximum Spanning Tree (Problem 35-6)**: Negating weights or sorting edges descending turns [Kruskal's MST](#/mst_kruskal) into an exact maximum-weight spanning tree — the benchmark against which approximate maximum spanning trees (the subject of that problem) are measured.
4. **0-1 Knapsack FPTAS (companion to Problem 35-7, which studies knapsack approximation)**: Scales item profits by $K = \frac{\varepsilon v_{\max}}{n}$ and solves minimum-weight DP over scaled integer values to guarantee profit $\ge (1 - \varepsilon)\mathrm{OPT}$ in $O(n^3/\varepsilon)$ time, upgrading pseudo-polynomial [0-1 knapsack](#/knapsack_01).

**Problem statements.**
* *Weighted set cover:* universe $U$, sets $S_1..S_m$ with weights $w_i>0$ covering $U$; choose sets covering $U$ with minimum total weight.
* *Maximum matching:* in an undirected graph, a largest set of edges no two of which share an endpoint. A matching is *maximal* if no edge can be added.
* *Maximum spanning tree:* in a connected weighted graph, a spanning tree of maximum total weight.
* *0-1 knapsack:* items with integer weights $w_i$ and values $v_i>0$, capacity $W$; choose items of total weight $\le W$ maximising total value.

## How it works
* **Weighted set cover (`weighted_greedy_set_cover`)**: Iteratively picks $S_i$ minimizing $w_i / |S_i \setminus C|$ until all elements are covered.
* **Maximal matching (`maximal_matching`)**: Greedily accepts any edge whose both endpoints remain free.
* **Knapsack FPTAS (`knapsack_fptas`)**: Discards items heavier than `cap`, defines $v'_i = \lfloor v_i / K \rfloor$, computes minimum weight needed to reach each total scaled value $\le \lfloor n^2 / \varepsilon \rfloor$, and takes the largest feasible value.

```mermaid
flowchart LR
  Items["Items (w_i, v_i)"] --> Scale["Scale v'_i = floor(n * v_i / (eps * v_max))"]
  Scale --> DP["Min-weight DP over scaled values (O(n^3 / eps))"]
  DP --> Out["Output >= (1 - eps) OPT"]
```

```text
KNAPSACK-FPTAS(items (w_i, v_i), W, ε):
  drop items with w_i > W;  n = number left;  vmax = max v_i
  K = ε · vmax / n;   v'_i = floor(v_i / K)
  A[0] = 0;  A[x] = ∞ for x = 1 .. Σ v'_i     // A[x] = min weight with scaled value exactly x
  for i = 1 to n:
      for x = Σ v' down to v'_i:
          A[x] = min(A[x], A[x − v'_i] + w_i)
  x* = largest x with A[x] ≤ W
  return the item set achieving A[x*]            // via stored choices
```

### Why each guarantee holds
**Weighted greedy set cover: $H(d)$.** When a set $S$ is chosen and covers $k$ new elements, give each of them the *price* $w(S)/k$; the prices sum to the weight of the cover. Fix any set $T$ (in particular one of an optimal cover) and let $u$ be the number of its elements still uncovered just before one of them gets covered. At that moment $T$ itself is available with ratio $w(T)/u$, so greedy's chosen ratio — the price paid — is at most $w(T)/u$. Exactly as in the unweighted proof, the prices on $T$ sum to at most $w(T)\bigl(\tfrac1{|T|}+\dots+\tfrac11\bigr)=w(T)\,H(|T|)$. Summing over the optimal cover gives total weight $\le H(d)\cdot\mathrm{OPT}$, with $d=\max|S_i|$.

**Maximal matching: $\tfrac12$.** The endpoints of a maximal matching $M$ form a vertex cover (an uncovered edge could be added). Each edge of a maximum matching $M^*$ has an endpoint in that cover, and distinct edges of $M^*$ use distinct vertices, so $|M^*|\le2|M|$.

**Maximum spanning tree: exact.** The cut property — for any cut, a lightest crossing edge belongs to some MST — holds for arbitrary real weights, so running Kruskal on $-w$ (equivalently, scanning edges in decreasing weight) yields a minimum spanning tree for $-w$, i.e. a maximum spanning tree for $w$.

**Knapsack FPTAS: $(1-\varepsilon)$.** Let $S^*$ be optimal and $S'$ the returned set, which is optimal for the scaled values. Since $K v'_i\le v_i<K(v'_i+1)$:
$$\sum_{i\in S'}v_i\ \ge\ K\sum_{i\in S'}v'_i\ \ge\ K\sum_{i\in S^*}v'_i\ \ge\ \sum_{i\in S^*}(v_i-K)\ \ge\ \mathrm{OPT}-nK=\mathrm{OPT}-\varepsilon v_{\max}\ \ge\ (1-\varepsilon)\,\mathrm{OPT},$$
where the last step uses $\mathrm{OPT}\ge v_{\max}$ (after discarding overweight items, the most valuable item fits alone). **Time:** each $v'_i\le v_{\max}/K=n/\varepsilon$, so $\sum v'_i\le n^2/\varepsilon$; the DP does $n$ passes over that range: $O(n^3/\varepsilon)$, polynomial in $n$ and $1/\varepsilon$ and independent of $W$ and the magnitudes of the values.

## Worked examples
**Weighted set cover.** $U=\{0,\dots,5\}$; $S_0=\{0,1,2,3\}$ (weight 3), $S_1=\{0,1\}$ (1), $S_2=\{2\}$ (1), $S_3=\{3,4\}$ (1.2), $S_4=\{4,5\}$ (2).
Round 1 ratios: $3/4,\ 1/2,\ 1/1,\ 1.2/2,\ 2/2$ → pick $S_1$ (0.5). Round 2 (uncovered $2,3,4,5$): $3/2,\ -,\ 1,\ 0.6,\ 1$ → $S_3$ (0.6). Round 3 (uncovered $2,5$): $3,\ -,\ 1,\ -,\ 2$ → $S_2$. Round 4: $S_4$. Total $1+1.2+1+2=5.2$; the optimum is $S_0\cup S_4$ with weight $5$. Prices: $0.5$ on elements $0,1$, $0.6$ on $3,4$, $1$ on $2$, $2$ on $5$, summing to $5.2$. On $S_0$ the prices total $0.5+0.5+1+0.6=2.6\le3\cdot H(4)=6.25$; on $S_4$, $0.6+2=2.6\le2\cdot H(2)=3$.

**Maximal matching.** Path $0-1-2-3-4-5$, edges scanned $(1,2),(0,1),(2,3),(3,4),(4,5)$: accept $(1,2)$, reject $(0,1)$ and $(2,3)$, accept $(3,4)$, reject $(4,5)$. $|M|=2$, while $\{(0,1),(2,3),(4,5)\}$ has size 3: $2\ge\tfrac12\cdot3$.

**Maximum spanning tree.** Edges $(0,2,9),(1,2,7),(2,3,6),(3,4,5),(0,1,4),(2,4,3),(1,3,2)$ on vertices $0..4$, in decreasing order: accept 9, 7, 6, 5; the tree is complete, weight $27$.

**Knapsack FPTAS.** Items $(w,v)$: $(1,40),(6,18),(8,19),(6,15)$, $W=10$, $\varepsilon=0.5$. Then $n=4$, $v_{\max}=40$, $K=0.5\cdot40/4=5$, scaled values $8,3,3,3$. Minimum weights $A[x]$ after all items (finite entries): $A[0]=0$, $A[3]=6$, $A[6]=12$, $A[8]=1$, $A[9]=20$, $A[11]=7$, $A[14]=13$, $A[17]=21$. The largest $x$ with $A[x]\le10$ is $11$ (weight 7: items 1 and 2, or 1 and 4), true value $40+18=58$ (numbering the items 1–4 in the order listed). The true optimum is $40+19=59$ (weight 9): the scaled values $3,3$ for 18 and 19 could not tell them apart. The guarantee holds comfortably: $58\ge\mathrm{OPT}-nK=39$ and $58\ge(1-\varepsilon)\cdot59=29.5$. (All four checked with this file's functions.)

## Complexity
| Algorithm | Approximation Ratio | Running Time |
|---|---|---|
| Weighted Greedy Set Cover | $H(d) \le \ln d + 1$ | $O(\min(m,|U|)\cdot\sum_i|S_i|)$ (naive rescans) |
| Maximal Matching | $2$-approx | $O(V + E)$ |
| Max Spanning Tree | Exact | $O(E \lg V)$ |
| 0-1 Knapsack FPTAS | $(1-\varepsilon)$-approx | $O(n^3 / \varepsilon)$ |

The weighted cover rescans all sets each round (at most $\min(m,|U|)$ rounds). The knapsack choice bits for reconstruction take $O(n^3/\varepsilon)$ space.

## When to use it
When unweighted set cover extends to heterogeneous costs, fast $O(E)$ linear matching avoids $O(E\sqrt{V})$ [Hopcroft–Karp](#/hopcroft_karp) overhead, or large knapsack capacities make $O(nW)$ DP infeasible.

## In this implementation
Validates weighted cover against $2^m$ brute-force optimum times $H(d)$, maximal matching $\ge |M^*|/2$ against `hopcroft_karp`, exact max spanning tree, and knapsack FPTAS $\ge (1-\varepsilon)\mathrm{OPT}$ against exact `knapsack_01`.

`knapsack_fptas` requires $0<\varepsilon<1$, takes the DP range as $\sum v'_i$ (at most $n\lfloor n/\varepsilon\rfloor$), keeps one choice bit per (item, value) to rebuild the set, and returns the true value of the chosen items with their original indices. `maximal_matching` skips self-loops. `max_spanning_tree` uses union–find with path halving and returns a spanning forest if the graph is disconnected.

## Exam traps
* Weighted greedy compares **cost per newly covered element**, not cost alone and not coverage alone.
* The knapsack FPTAS rounds **values**, not weights: weights stay exact so feasibility is never violated.
* $\mathrm{OPT}\ge v_{\max}$ only after discarding items heavier than $W$ — forgetting this breaks the last step of the proof.
* The $O(nW)$ knapsack DP is pseudo-polynomial; the FPTAS is polynomial because its table size depends on $n/\varepsilon$, not on $W$.

## Practice problems
1. For the knapsack example above, recompute with $\varepsilon=0.25$. What changes?
   **Solution.** $K=0.25\cdot40/4=2.5$; scaled values $\lfloor40/2.5\rfloor=16$, $\lfloor18/2.5\rfloor=7$, $\lfloor19/2.5\rfloor=7$, $\lfloor15/2.5\rfloor=6$. Feasible pairs with item 1: $\{1,2\}$ ($23$, weight 7), $\{1,3\}$ ($23$, weight 9), $\{1,4\}$ ($22$, weight 7). Value 23 is reached with minimum weight 7 by $\{1,2\}$, so the answer is still 58 — rounding still cannot separate 18 and 19. The guarantee is now $\ge59-4\cdot2.5=49$.
2. Give a graph and an edge order on which the greedy maximal matching is exactly half of the maximum.
   **Solution.** Path $a-b-c-d$ with the middle edge $(b,c)$ scanned first: $M=\{(b,c)\}$ blocks both other edges, while $\{(a,b),(c,d)\}$ is a matching of size 2.
3. Why does Kruskal find a *maximum* spanning tree when edges are sorted in decreasing order, even though it was designed for minimum trees?
   **Solution.** Correctness of Kruskal rests on the cut property, which uses only comparisons between edge weights. Negating all weights reverses every comparison, turning "lightest crossing edge" into "heaviest crossing edge"; the MST of $-w$ is the maximum spanning tree of $w$, and scanning in decreasing $w$ is scanning in increasing $-w$.
