# Bottleneck Spanning Trees

## What it is
A **bottleneck spanning tree** `T` of an undirected weighted graph minimises the weight of its *heaviest* edge, `max_{e∈T} w(e)` (think of a network whose speed is limited by its slowest link). Problem 23-3 explores how it relates to the [minimum spanning tree](#/mst_kruskal).

**Definitions.** For a spanning tree $T$ of a connected undirected graph $G=(V,E)$, its *bottleneck* is $\beta(T)=\max_{e\in T}w(e)$. A **minimum bottleneck spanning tree (MBST)** has the smallest possible bottleneck $\beta^*=\min_T\beta(T)$. Equivalently, $\beta^*$ is the smallest $b$ such that the subgraph $G_{\le b}=(V,\{e:w(e)\le b\})$ is connected — so $\beta^*$ is always one of the edge weights.

## How it works
* **(a) Every MST is a minimum bottleneck spanning tree.** Suppose a spanning tree `T'` had a lighter bottleneck than the MST `T`, whose heaviest edge `e` weighs more. Remove `e` from `T`; the cut it defines is crossed by some edge of `T'` with weight `< w(e)`, and swapping it in gives a spanning tree *lighter* than `T` — contradicting minimality. The converse is false: a bottleneck tree need not be an MST.
* **(b) Decision version:** *is there a spanning tree with bottleneck ≤ b?* — yes iff the subgraph of edges with weight `≤ b` is connected: a single DFS/union-find pass, `O(V + E)`.
* **(c) Optimisation:** binary search over the sorted weights with that test (`O(E lg E)`); the problem also admits a **linear-time** algorithm that repeatedly finds the median edge weight with [SELECT](#/select_linear_time), tests connectivity of the lighter half, and recurses on one half after contracting components.

```mermaid
flowchart LR
  W["sorted weights"] --> M["median weight b"] --> T{"edges ≤ b connect G?"}
  T -- yes --> L["search lower half"] --> M
  T -- no --> H["search upper half"] --> M
```

```text
HAS-TREE-WITH-BOTTLENECK(G, b)          // decision, O(V + E)
    run BFS/DFS (or union-find) using only edges with w(e) ≤ b
    return (all |V| vertices reached)

MIN-BOTTLENECK(G)                        // binary search, O(E lg E)
    W = sorted distinct edge weights w1 < w2 < … < wk
    lo = 1;  hi = k                       // G connected ⇒ answer ≤ wk
    while lo < hi:
        mid = ⌊(lo + hi)/2⌋
        if HAS-TREE-WITH-BOTTLENECK(G, W[mid]):  hi = mid
        else:                                     lo = mid + 1
    return W[lo]                          // a spanning tree of G≤W[lo] is an MBST

LINEAR-MBST(G)                           // median splitting, O(E)
    if G has one edge or one vertex: return it
    m = median edge weight (SELECT);  A = edges with w ≤ m
    if (V, A) is connected:  return LINEAR-MBST((V, A))
    else: contract each component of (V, A) to one vertex,
          keep a spanning forest of each component, and recurse on the
          contracted graph with only the edges heavier than m
```
Each linear-time step works on half the edges: $T(E)=T(E/2)+O(E)=O(E)$.

## Correctness
* **(a) in more detail.** Let $T$ be an MST and $e$ its heaviest edge, and suppose some spanning tree $T'$ has $\beta(T')<w(e)$. Deleting $e$ splits $T$ into two parts; $T'$ is connected, so it has an edge $f$ crossing between them, and $w(f)\le\beta(T')<w(e)$. Then $T-e+f$ is a spanning tree of weight $w(T)-w(e)+w(f)<w(T)$, contradicting that $T$ is an MST.
* **Decision test.** If $G_{\le b}$ is connected, any spanning tree of it has bottleneck $\le b$; conversely the edges of a tree with bottleneck $\le b$ all lie in $G_{\le b}$ and connect $V$.
* **Monotonicity** ("connected for $b$ ⇒ connected for every $b'\ge b$") is what makes binary search valid.
* **Linear algorithm.** If the light half connects $G$, then $\beta^*\le m$ and the heavy edges are useless. Otherwise $\beta^*>m$, every light edge is free (it cannot raise the bottleneck above $m$), so contracting the light components loses nothing.

## Worked example
Edges: A–B 4, A–C 1, B–C 3, B–D 2, C–D 7, C–E 8, D–E 5, D–F 9, E–F 6 (sorted weights 1…9).

Binary search over indices 1..9: mid $=5$, $b=5$: edges 1,2,3,4,5 join $\{A,B,C,D,E\}$ but F's edges weigh 6 and 9 ⇒ **not connected**, lo $=6$. Mid $=7$, $b=7$: connected ⇒ hi $=7$. Mid $=6$, $b=6$: adding E–F connects F ⇒ hi $=6$. Stop: $\beta^*=6$. Kruskal's MST $\{1,2,3,5,6\}$ indeed has bottleneck 6 — it must, since F's lightest edge weighs 6.

**An MBST that is not an MST.** Square $A$–$B$ 1, $B$–$C$ 5, $C$–$D$ 1, $D$–$A$ 5, diagonal $A$–$C$ 5. $\beta^*=5$ (the two weight-1 edges alone do not connect). The tree $\{A\text{–}B, A\text{–}C, C\text{–}D\}$ has weight 7 (an MST); the tree $\{B\text{–}C, A\text{–}C, D\text{–}A\}$ has bottleneck 5 too but weight 15.

## Complexity
Decision `O(V + E)`; binary search `O(E lg E)`; randomised/median algorithms `O(V + E)`.

Binary search needs $\lceil\lg k\rceil$ connectivity tests over $k\le E$ distinct weights, each $O(V+E)$, plus sorting: $O(E\lg E)$ total. Space $O(V+E)$.

## When to use it
Capacity planning (the minimax path/tree problem), network design under a worst-link criterion, clustering (single-linkage cuts = bottleneck structure), and the *minimax shortest path* variant.

**Minimax paths.** In any MST, the tree path between $u$ and $v$ minimises the largest edge weight over all $u$–$v$ paths in $G$ (same exchange argument). The maximisation dual — the path maximising the *smallest* capacity — is the widest path used in [widest augmenting paths](#/widest_augmenting_path).

## In this implementation
Tests enumerate **all** spanning trees of small graphs, confirming the minimum bottleneck found by search, and that Kruskal's MST attains it.

## Exam traps
* **MST ⇒ MBST, but not conversely** (square example above).
* **The answer is always an existing edge weight**, so search over the sorted weights, not over a numeric range.
* **The decision test is plain connectivity** — no MST algorithm needed for the decision.
* A *bottleneck shortest path* (minimise max edge) can be read off the MST; a *shortest path* cannot.

## Practice problems
1. In the worked example, what is the minimax (bottleneck) path from A to F, and its value?
   **Solution.** The MST path is A–C–B–D–E–F with edges 1, 3, 2, 5, 6: bottleneck 6. No path can do better because every path to F ends with an edge of weight $\ge6$.
2. How many connectivity tests does the binary search make on a graph with 1000 distinct edge weights?
   **Solution.** The search interval shrinks from 1000 to 1 by halving, so at most $\lceil\lg 1000\rceil=10$ tests (each $O(V+E)$).
3. Every edge weight is increased by 3. Does the set of MBSTs change? Does the set of MSTs change?
   **Solution.** Neither. All spanning trees have $|V|-1$ edges, so every tree's weight rises by $3(|V|-1)$ and every bottleneck by 3; the orders between trees are unchanged.
4. Give a graph where the MBST is unique but the MST is not, or explain why that cannot happen.
   **Solution.** It cannot happen. Every MST is an MBST, so if the MST were not unique there would be two MBSTs.
