# Kruskal's Minimum Spanning Tree

## What it is
Given a connected, undirected, weighted graph, a **minimum spanning tree (MST)** is a subset of edges that connects all vertices with minimum total weight (and so has no cycles). Chapter 23 builds MST theory with the **generic algorithm**: grow a set `A` of edges, always adding a *safe edge* — one that keeps `A` a subset of some MST. The **cut property** (Theorem 23.1) identifies safe edges: the lightest edge crossing any cut that respects `A`.

**Input/output.** Input: $G=(V,E)$ undirected with real weights $w$ (as an edge list). Output: a set $T$ of $|V|-1$ edges forming a spanning tree of minimum $w(T)$ — or, if $G$ is disconnected, a minimum spanning **forest** (one MST per component). See [the generic method](#/generic_mst) for the definitions of cut, respect, light and safe edge.

## How it works
Kruskal's algorithm treats `A` as a forest and repeatedly adds the lightest edge that connects two different trees:
1. Sort the edges by weight.
2. For each edge `(u, v)`: if `FIND-SET(u) ≠ FIND-SET(v)` (no cycle), add it and `UNION(u, v)` using a [disjoint-set forest](#/disjoint_set).

```mermaid
flowchart LR
  E["edges sorted: 1 2 2 4 4 6 7 7 8 8 9 10 11 14"] --> T{"same tree?"}
  T -- no --> A["add edge, union"]
  T -- yes --> S["skip (would close a cycle)"]
```
**Problem 23-1 — second-best MST.** A second-best tree differs from the MST `T` by swapping a single edge: add a non-tree edge `(u,v)` and delete the heaviest edge on the tree path `u…v`. Precompute `max[u][v]` for all pairs in `O(V²)` and take the best swap.

### Pseudocode
```text
MST-KRUSKAL(G, w):
  A = ∅
  for each vertex v: MAKE-SET(v)
  sort E into non-decreasing order by weight
  for each edge (u, v) in that order:
      if FIND-SET(u) ≠ FIND-SET(v):      // u and v lie in different trees of the forest A
          A = A ∪ {(u, v)}
          UNION(u, v)
  return A
```
The disjoint sets always equal the vertex sets of the trees of the forest $(V, A)$. The loop may stop early once $|A| = |V| - 1$.

## Correctness
**Loop invariant:** before each iteration, $A$ is a subset of some MST, and the disjoint-set structure holds exactly the components of $(V, A)$.

* *Initialization:* $A = \emptyset$, every vertex is its own set.
* *Maintenance:* suppose the current edge $(u,v)$ joins two different trees $C_u \ne C_v$. Every edge lighter than $(u,v)$ has already been examined; each was either added or skipped because its ends were already in one tree. So no lighter edge joins $C_u$ to a different tree — $(u,v)$ is a **light edge** crossing the cut $(C_u, V - C_u)$, which respects $A$. By the cut property in its component form (see [the generic method](#/generic_mst)) $(u,v)$ is safe, and UNION merges the two sets to match the new forest. If $u, v$ are in the same tree, adding the edge would close a cycle, so skipping it is forced.
* *Termination:* every edge has been considered. If $G$ is connected, $A$ is a spanning tree (otherwise some edge across two remaining trees would have been added), and a spanning tree contained in an MST is that MST.

**Ties.** With equal weights the sort order decides which MST is produced; every order yields *an* MST, because the argument only uses "no strictly lighter edge crosses the cut".

## Worked example
Vertices 0–5; edges `0–1 6`, `0–2 3`, `1–2 4`, `1–3 2`, `2–3 5`, `2–4 7`, `3–4 8`, `3–5 9`, `4–5 1`.

```text
edge (w)   FIND(u), FIND(v)        action   forest components after
4–5 (1)    {4} ≠ {5}               add      {4,5}
1–3 (2)    {1} ≠ {3}               add      {1,3} {4,5}
0–2 (3)    {0} ≠ {2}               add      {0,2} {1,3} {4,5}
1–2 (4)    {1,3} ≠ {0,2}           add      {0,1,2,3} {4,5}
2–3 (5)    same set                skip     (cycle 2–1–3–2)
0–1 (6)    same set                skip     (cycle 0–2–1–0)
2–4 (7)    {0,1,2,3} ≠ {4,5}       add      {0,1,2,3,4,5}  ← 5 = |V|−1 edges: done
3–4 (8), 3–5 (9)                   skip
```
MST $= \{4\text{–}5, 1\text{–}3, 0\text{–}2, 1\text{–}2, 2\text{–}4\}$, weight $1+2+3+4+7 = 17$.

**Second-best tree.** For each non-tree edge, add it and drop the heaviest tree edge on the cycle it closes:
```text
non-tree edge   tree path            heaviest on path   new weight
2–3 (5)         2–1–3                1–2 (4)            17 + 5 − 4 = 18
0–1 (6)         0–2–1                1–2 (4)            17 + 6 − 4 = 19
3–4 (8)         3–1–2–4              2–4 (7)            17 + 8 − 7 = 18
3–5 (9)         3–1–2–4–5            2–4 (7)            17 + 9 − 7 = 19
```
Second-best weight **18** (two different trees achieve it). Both numbers match the implementation.

## Complexity
`O(E lg E) = O(E lg V)` dominated by sorting; the union-find phase is `O(E α(V))`.

Breakdown: $V$ MAKE-SET operations; sorting $O(E \lg E)$; $2E$ FIND-SET and $V - 1$ UNION operations, which with union by rank and path compression cost $O((V + E)\,\alpha(V))$. Since $E \le V^2$, $\lg E \le 2\lg V$, so $O(E\lg E) = O(E \lg V)$. Space $O(V + E)$.

The second-best computation: one DFS/BFS per vertex over the $V-1$ tree edges fills `max[u][v]` in $O(V^2)$, then each non-tree edge is evaluated in $O(1)$: $O(V^2)$ after the MST.

## When to use it
Network design (cable, pipeline, road layout), clustering (single-linkage = stop Kruskal early at `k` components), approximation algorithms ([metric TSP](#/approx_tsp)), image segmentation. Prefer [Prim's algorithm](#/mst_prim) for dense graphs.

Comparison: Prim with a binary heap is $O(E \lg V)$ too, but with an array it is $O(V^2)$, better for dense graphs; Kruskal is simplest when edges arrive as a list or are already sorted, and naturally produces a forest. Other MST algorithms: [Borůvka](#/boruvka), [mergeable-heap MST](#/mst_mergeable_heaps), [alternative MST algorithms](#/alternative_mst); related: [bottleneck spanning tree](#/bottleneck_spanning_tree).

## In this implementation
Returns the total weight and the chosen edge indices (a minimum spanning *forest* if the graph is disconnected). Randomised tests enumerate all spanning trees to check both the MST and the second-best weight.

In the Python mirror the edges are sorted by index on weight (a stable sort, so ties keep input order); `_find` uses full path compression and unions simply link one root under the other (no rank), which is plenty here because sorting dominates. `second_best_mst` returns `None` when the graph is disconnected or has no non-tree edge, ignores self-loops, and builds `maxe[s][u]` by one DFS from each $s$ over the tree.

## Exam traps
* The cycle test is "same set?", via FIND-SET on both endpoints — not "is either endpoint already in $A$?".
* Kruskal's safe edge is light for the cut around **one of the two trees it joins**, not for an arbitrary cut.
* $O(E \lg E)$ and $O(E \lg V)$ are the same bound.
* A second-best MST may have the same weight as the MST when there are ties; it is defined as a minimum-weight spanning tree different from the chosen MST.
* MSTs ignore the sign of weights; Kruskal works unchanged with negative weights (unlike Dijkstra).

## Practice problems
1. In the worked example, the weight of `2–4` drops from 7 to 4.5. What is the new MST and its weight?
   **Solution.** The order becomes 1, 2, 3, 4, 4.5, ... The first four edges are added as before; `2–4 (4.5)` now joins {0,1,2,3} and {4,5}, completing the tree. Same edges, weight $17 - 7 + 4.5 = 14.5$.

2. Show how to use Kruskal to split $n$ points into $k$ clusters maximising the minimum distance between clusters.
   **Solution.** Build the complete graph with distances as weights and run Kruskal, stopping when $k$ components remain (after $n-k$ additions). The next edge Kruskal would add has weight $d^*$, the minimum distance between the clusters. Any other $k$-clustering must separate two points that are joined by one of the added edges (weight $\le d^*$), so its spacing is $\le d^*$; hence Kruskal's clustering is optimal.

3. If every edge weight is increased by the same constant $c$, does the MST change? What if each weight is squared (all weights positive)?
   **Solution.** Neither changes the MST. Kruskal depends only on the **sorted order** of the edges, which adding $c$ or applying any strictly increasing function (squaring positive numbers) preserves. Shortest paths, by contrast, can change under both transformations.
