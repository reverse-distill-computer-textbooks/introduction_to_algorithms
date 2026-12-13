# The Generic MST Method (Safe Edges)

## What it is
Chapter 23 builds minimum spanning trees on one general scheme. **GENERIC-MST** maintains a set of edges `A` that is always a subset of *some* minimum spanning tree and grows it one edge at a time with a **safe edge** — an edge whose addition keeps `A` a subset of some MST. Both [Kruskal's](#/mst_kruskal) and [Prim's](#/mst_prim) algorithms are instances; they differ only in how they choose the safe edge.

**Definitions.** $G=(V,E)$ is connected and undirected with weights $w: E \to \mathbb{R}$ (negative weights are fine). A **spanning tree** is an acyclic subset $T \subseteq E$ connecting all vertices; it has exactly $|V|-1$ edges. An **MST** minimises $w(T) = \sum_{e \in T} w(e)$. For a cut $(S, V-S)$, an edge **crosses** it if one endpoint is in $S$ and the other in $V-S$; the cut **respects** $A$ if no edge of $A$ crosses it; a **light edge** is a crossing edge of minimum weight (there may be ties).

## How it works
```
GENERIC-MST(G, w):
  A = ∅
  while A does not form a spanning tree:
      find an edge (u, v) that is safe for A
      A = A ∪ {(u, v)}
```
**Recognising safe edges (Theorem 23.1 — the cut property).** A *cut* `(S, V − S)` **respects** `A` if no edge of `A` crosses it. If `(u, v)` is a **light edge** (minimum weight) crossing such a cut, it is safe for `A`. Proof by exchange: take an MST `T ⊇ A` not containing `(u, v)`; adding `(u, v)` to `T` closes a cycle that crosses the cut at another edge `(x, y)`; swapping `(x, y)` for `(u, v)` gives a tree no heavier, also containing `A ∪ {(u,v)}`.
Here the cut is `(S, V − S)` with `S` the component of `A` containing vertex 0 — exactly Prim's choice; Kruskal instead picks the globally lightest edge between *any* two components of `A` (Corollary 23.2).

```mermaid
flowchart LR
  A["forest A"] --> C["cut (S, V−S) respecting A"] --> L["light edge across the cut"] --> A2["A ∪ {light edge}"]
```

## Correctness
**Loop invariant:** before each iteration, $A$ is a subset of some MST.
* *Initialization:* $\emptyset$ is a subset of every MST (one exists because $G$ is finite and connected).
* *Maintenance:* the loop adds only a safe edge, which by definition keeps the invariant.
* *Termination:* $A$ stays acyclic (it lies inside a tree), so each iteration joins two components of the forest $G_A = (V, A)$; after exactly $|V|-1$ iterations $A$ is a spanning tree that is a subset of an MST, hence equal to it.

**Cut property, with the exchange in detail.** Let $T$ be an MST with $A \subseteq T$ and $(u,v) \notin T$, where $(u,v)$ is light for a cut $(S, V-S)$ respecting $A$. The tree path $p$ from $u$ to $v$ in $T$ starts in $S$ and ends in $V - S$, so some edge $(x,y)$ of $p$ crosses the cut. $(x,y) \notin A$ because the cut respects $A$. Then $T' = T - \{(x,y)\} \cup \{(u,v)\}$ is a spanning tree (removing $(x,y)$ splits $T$ into two parts that $(u,v)$ reconnects), and $w(T') = w(T) - w(x,y) + w(u,v) \le w(T)$ because $(u,v)$ is light. So $T'$ is an MST containing $A \cup \{(u,v)\}$.

**Corollary (component form).** If $C$ is a connected component (tree) of $G_A$ and $(u,v)$ is a lightest edge joining $C$ to another component, then $(u,v)$ is safe: use the cut $(C, V - C)$, which respects $A$.

**Companion facts often examined.**
* *Cycle property:* if $e$ is the unique heaviest edge on some cycle, $e$ is in no MST (exchange $e$ for a lighter cycle edge crossing the cut that removing $e$ creates).
* *Uniqueness:* if all edge weights are distinct, the MST is unique. More generally, the multiset of MST edge weights is the same for every MST.

## Worked example
Vertices 0–4, edges `0–1 4`, `0–2 1`, `1–2 2`, `1–3 5`, `2–3 8`, `3–4 3`, `2–4 9`. This implementation always uses $S$ = component of vertex 0:

```text
step  S (component of 0)   crossing edges (weight)                 light edge
1     {0}                  0–1 (4), 0–2 (1)                        0–2 (1)
2     {0,2}                0–1 (4), 1–2 (2), 2–3 (8), 2–4 (9)      1–2 (2)
3     {0,1,2}              1–3 (5), 2–3 (8), 2–4 (9)               1–3 (5)
4     {0,1,2,3}            3–4 (3), 2–4 (9)                        3–4 (3)
```
$A = \{0\text{–}2, 1\text{–}2, 1\text{–}3, 3\text{–}4\}$, weight $1+2+5+3 = 11$. Kruskal takes the same tree in a different order — $0\text{–}2$, $1\text{–}2$, $3\text{–}4$, skip $0\text{–}1$ (cycle), $1\text{–}3$ — because at each step it uses the cut around one of the two components being joined. The recorded cut sizes $|S|$ are 1, 2, 3, 4.

## Complexity
`O(VE)` for this naive version (one component search and one edge scan per added edge); the specialised algorithms reach `O(E lg V)` or better.

Each of the $|V|-1$ iterations recomputes the component of vertex 0 by searching over $A$ and scans all $E$ edges for the light crossing edge. With a priority queue keyed on the cheapest edge into $S$ this becomes Prim, $O(E \lg V)$; with sorted edges and [union–find](#/disjoint_set) it becomes Kruskal, $O(E \lg V)$.

## When to use it
To *understand* and prove MST algorithms; the same safe-edge reasoning underlies Borůvka's algorithm ([next](#/boruvka)) and the matroid proof in [matroid greedy](#/matroid_greedy).

See also [bottleneck spanning trees](#/bottleneck_spanning_tree) (every MST is one) and [alternative MST algorithms](#/alternative_mst), whose correctness questions all reduce to the cut and cycle properties.

## In this implementation
The cut is the component of vertex 0; tests assert equality of the resulting weight with Kruskal's on 100 random connected graphs, and early termination on disconnected inputs.

`generic_mst(n, edges)` returns `(total weight, chosen edge indices in order, sizes of S)`; if no edge crosses the cut (the graph is disconnected) it stops early and returns the partial tree of vertex 0's component.

## Exam traps
* "Respects $A$" is about the cut and $A$; the light edge is taken over **all** crossing edges of $G$.
* A light edge is safe only for cuts that respect $A$; the lightest edge leaving an arbitrary set may close a cycle with $A$.
* Ties: any light edge is safe, so an MST need not be unique when weights repeat.
* Negative weights cause no trouble for MSTs (unlike shortest paths); adding a constant to every weight leaves the set of MSTs unchanged, since every spanning tree has $|V|-1$ edges.

## Practice problems
1. In the worked example, add an edge `0–3` of weight 4. Does the MST change?
   **Solution.** Yes. At step 3 (S = {0,1,2}) the crossing edges now include `0–3 (4)`, lighter than `1–3 (5)`, so `0–3` is chosen. New MST $\{0\text{–}2, 1\text{–}2, 0\text{–}3, 3\text{–}4\}$ of weight $1 + 2 + 4 + 3 = 10$. (Cycle check: `1–3` is the unique heaviest edge on cycle 0–2–1–3–0, so it leaves the MST.)

2. Is the lightest edge of the whole graph always in every MST? In some MST?
   **Solution.** In some MST, always: with $A = \emptyset$ every cut respects $A$, and the globally lightest edge is light for any cut it crosses. Not necessarily in every MST when there are ties: in a triangle with all weights 1, each MST omits one of the (equally) lightest edges.

3. Prim and Kruskal are both instances of GENERIC-MST. For each, name the cut that certifies the edge it adds.
   **Solution.** Prim grows one tree $S$ from a root and adds a lightest edge leaving $S$: the cut is $(S, V - S)$, which respects $A$ because all of $A$ lies inside $S$. Kruskal adds the globally lightest edge $(u,v)$ joining two different trees $C_u, C_v$ of the forest: the cut is $(C_u, V - C_u)$; it respects $A$ (no tree edge leaves a tree), and no lighter edge crosses it because every lighter edge was already examined and lies inside a tree.
