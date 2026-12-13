# Approximate Vertex Cover

## What it is
A **vertex cover** of an undirected graph is a set of vertices touching every edge; finding a *minimum* cover is NP-hard. When exact solutions are out of reach, an **approximation algorithm** runs in polynomial time and guarantees a solution within a factor `ρ(n)` of optimal. Chapter 35 (37 in the 1st edition) begins with this 2-approximation.

**Precise problem.** Input: an undirected graph $G=(V,E)$. A set $C \subseteq V$ is a vertex cover if every edge $(u,v)\in E$ has $u\in C$ or $v\in C$. Goal: a cover of minimum size $|C^*|$. The decision version ("is there a cover of size $\le k$?") is one of the classic NP-complete problems (it is reduced from [clique](#/np_reductions) via the complement graph). An algorithm has **approximation ratio** $\rho(n)$ if, on every input of size $n$, its cost $C$ and the optimum $C^*$ satisfy $\max(C/C^*,\,C^*/C)\le\rho(n)$; for a minimisation problem this just says $C \le \rho(n)\,C^*$.

## How it works
```
APPROX-VERTEX-COVER(G):
  C = ∅;  E′ = G.E
  while E′ ≠ ∅:
      pick any edge (u, v) ∈ E′
      C = C ∪ {u, v}
      remove from E′ every edge incident on u or v
  return C
```
**Why it is a 2-approximation (Theorem 35.1).** The chosen edges `A` form a *maximal matching*: no two share an endpoint. Any cover — in particular the optimal one `C*` — must contain at least one endpoint of every edge in `A`, and those endpoints are distinct, so `|C*| ≥ |A|`. The algorithm returns `|C| = 2|A| ≤ 2|C*|`.

```mermaid
flowchart LR
  G["graph"] --> M["maximal matching A"] --> C["C = all endpoints of A  (|C| = 2|A|)"]
  M --> L["OPT ≥ |A|  (one endpoint per matching edge)"]
  C & L --> R["|C| ≤ 2·OPT"]
```
The ratio 2 is tight (complete bipartite graphs) and no better constant is known in polynomial time (unless the Unique Games Conjecture fails, 2 is optimal).

An equivalent one-pass formulation (the one this repository uses) scans the edge list once:

```text
APPROX-VC-SCAN(V, edge list):
  for each v in V: inCover[v] = false
  for each edge (u, v) in list order:
      if not inCover[u] and not inCover[v]:     // edge still uncovered
          inCover[u] = inCover[v] = true        // (u, v) joins the matching A
  return { v : inCover[v] }
```
An edge is "removed from $E'$" exactly when one of its endpoints is already in $C$, so both versions choose the same matching when they consider edges in the same order.

## Worked example
Graph on vertices $0,\dots,6$, edges listed in the order $(0,1),(0,2),(1,3),(2,3),(3,4),(4,5),(4,6)$.

| step | edge picked | $C$ after the step | edges removed from $E'$ |
|---|---|---|---|
| 1 | $(0,1)$ | $\{0,1\}$ | $(0,1),(0,2),(1,3)$ |
| 2 | $(2,3)$ | $\{0,1,2,3\}$ | $(2,3),(3,4)$ |
| 3 | $(4,5)$ | $\{0,1,2,3,4,5\}$ | $(4,5),(4,6)$ |

$E'$ is now empty; the output has $|C|=6$ and the matching is $A=\{(0,1),(2,3),(4,5)\}$, $|A|=3$. Check: $\{0,3,4\}$ is a cover ($0$ covers $(0,1),(0,2)$; $3$ covers $(1,3),(2,3),(3,4)$; $4$ covers $(4,5),(4,6)$), and no cover of size 2 exists because the three matching edges need three distinct vertices. So $|C^*|=3$ and the ratio is exactly $6/3=2$: the bound is attained on this input. (Checked by brute force over all $2^7$ subsets.)

## Correctness
**Loop invariant** (at the start of each iteration): (i) every edge of $E\setminus E'$ has an endpoint in $C$; (ii) the picked edges $A$ form a matching and $|C|=2|A|$; (iii) no edge of $E'$ touches a vertex of $C$.
* *Initialization:* $C=\emptyset$, $A=\emptyset$, $E'=E$ — all three hold trivially.
* *Maintenance:* the picked edge $(u,v)\in E'$ has neither endpoint in $C$ by (iii), so adding it keeps $A$ a matching and adds exactly two new vertices. Every edge deleted from $E'$ touches $u$ or $v$, now in $C$, so (i) holds; the edges left in $E'$ avoid $u$ and $v$, so (iii) holds.
* *Termination:* each iteration deletes at least the picked edge, so the loop ends with $E'=\emptyset$, and by (i) $C$ covers all of $E$.

**Ratio.** The lower bound uses only that $A$ is a matching: an optimal cover pays at least one distinct vertex per edge of $A$. We never compute $|C^*|$ — the matching is a *certificate* that $|C^*|\ge |A|$. As a by-product $|A|\le |C^*|\le 2|A|$, so a maximal matching brackets the optimum within a factor 2.

## Complexity
`O(V + E)` time.

With adjacency lists each edge is examined a constant number of times (when scanned or picked, and when deleted), and each vertex is added at most once. Space is $O(V)$ for the membership flags beyond the input.

## When to use it
Quickly covering networks with monitors, guards or sensors; a building block for problems that reduce to cover ([clique](#/np_reductions)). For weighted instances use [LP rounding](#/lp_rounding_vertex_cover).

**Variants and related facts.**
* **Bipartite graphs** are easy: by Kőnig's theorem the minimum cover equals the maximum matching, computable with [Hopcroft–Karp](#/hopcroft_karp) or [max flow](#/maximum_bipartite_matching).
* **Trees** are easy too: "take the parent of a leaf, delete it, repeat" (or a two-state DP) is exact in $O(V)$.
* **Independent set** is the complement of a cover ($S$ independent $\iff V\setminus S$ is a cover), so the *exact* problems are equivalent, but approximation does **not** transfer: on a graph with a perfect matching of $n/2$ edges and $|C^*|=n/2$, a 2-approximate cover may be all $n$ vertices, leaving an empty independent set.
* **Max-degree greedy** (repeatedly take a highest-degree vertex) sounds smarter but is only an $H(\Delta)=O(\lg n)$ approximation — it is [greedy set cover](#/greedy_set_cover) with edges as elements — and there are graph families on which it really is a $\Theta(\lg n)$ factor off.

## In this implementation
Edge-order greedy matching; the tests check cover validity, `|C| ≤ 2·OPT` against exact enumeration, and that the bound is tight on `K_{5,5}`.

`approx_vertex_cover` is the one-pass scan above; `matching_chosen` returns the matching $A$, so $|C|=2|A|$ can be checked directly.

## Exam traps
* "Add one endpoint of every uncovered edge" is **not** a 2-approximation: on a star whose edges are scanned leaf-first it adds all $n-1$ leaves, while the centre alone is optimal. Taking **both** endpoints is what makes the matching argument work.
* The lower bound is $|C^*|\ge|A|$ for a *matching* $A$ — not $|C^*|\ge|E|/2$ or anything about degrees.
* A *maximal* matching (cannot be extended) is not a *maximum* matching; the proof needs only maximality (to get a cover) and the matching property (to get the lower bound).
* Tight instances: a single edge (2 vs. 1) and $K_{n,n}$ ($2n$ vs. $n$).
* Vertex weights are ignored: a heavy vertex may be taken just because it is an endpoint of a picked edge — use [LP rounding](#/lp_rounding_vertex_cover).

## Practice problems
1. Run APPROX-VERTEX-COVER on the path $1-2-3-4-5$ with edges listed $(2,3),(1,2),(3,4),(4,5)$. Report $C$ and compare with the optimum.
   **Solution.** Pick $(2,3)$: $C=\{2,3\}$; delete $(2,3),(1,2),(3,4)$. Pick $(4,5)$: $C=\{2,3,4,5\}$. Optimum: $\{2,4\}$ covers all four edges and no single vertex does, so $|C^*|=2$. Ratio $4/2=2$.
2. Show that on $K_{n,n}$ the algorithm outputs all $2n$ vertices whatever the edge order.
   **Solution.** Every maximal matching of $K_{n,n}$ is perfect: if a left vertex $u$ and a right vertex $v$ were both unmatched, the edge $(u,v)$ exists and could be added. So $|A|=n$ and $|C|=2n$, while one side ($n$ vertices) is a cover. Ratio exactly 2.
3. Prove that every maximal matching $M$ satisfies $|M|\ge \tfrac12|M^*|$ for a maximum matching $M^*$.
   **Solution.** The $2|M|$ endpoints of $M$ form a vertex cover (the algorithm's output). Each edge of $M^*$ has an endpoint in this cover, and since $M^*$ is a matching each cover vertex lies on at most one edge of $M^*$. Hence $|M^*|\le 2|M|$.
4. The algorithm returns $|C|=2k$ on a graph $G$. What can you conclude about the minimum cover and the maximum matching of $G$?
   **Solution.** $k\le|C^*|\le 2k$ (lower bound from the matching $A$, upper bound from $C$ itself). For any matching $M$, the cover $C$ needs a distinct vertex per edge of $M$, so $|M|\le|C|=2k$; and $|M^*|\ge|A|=k$. So both optima lie in $[k,2k]$.
5. Prove that "pick a leaf's parent, add it to the cover, delete it and its edges, repeat" finds a minimum cover of a tree.
   **Solution.** Exchange argument. Let $\ell$ be a leaf with parent $p$. Any cover contains $\ell$ or $p$; if an optimal cover contains $\ell$ but not $p$, swapping $\ell$ for $p$ keeps it a cover (the only edge at $\ell$ is $(\ell,p)$) and keeps its size. So some optimal cover contains $p$. The rest of that cover must cover the forest $T-p$, so by induction on the number of edges the greedy choice plus an optimal cover of $T-p$ is optimal.
