# Borůvka's Algorithm

## What it is
Borůvka's 1926 algorithm — the oldest MST algorithm, designed to electrify Moravia — works in **rounds**: in each round every connected component of the current forest selects the **lightest edge leaving it**, and all selected edges are added at once. It appears in the problems of Chapter 23 (23-2, as the first phase of an `O(E lg lg V)` MST algorithm) and is the engine behind many parallel and external-memory MST algorithms.

**Problem.** Input: a connected undirected graph $G=(V,E)$ with weights $w:E\to\mathbb{R}$. Output: a spanning tree $T$ minimising $w(T)=\sum_{e\in T}w(e)$. (On a disconnected graph the same procedure returns a minimum spanning *forest*.)

## How it works
1. Start with every vertex its own component.
2. **Round:** for each component find the minimum-weight edge to a different component (one pass over the edges).
3. Add all those edges (each is a **safe edge** by the cut property of [GENERIC-MST](#/generic_mst)); merge components with [union-find](#/disjoint_set).
4. Repeat until one component remains.

Because each component merges with at least one other, the number of components at least **halves** per round: at most `⌈lg V⌉` rounds, each costing `O(E)`: **`O(E lg V)`**. With tied weights break ties consistently (here by edge index), otherwise the chosen edges could form a cycle.

```mermaid
flowchart LR
  R0["n components"] -->|"each picks cheapest outgoing edge"| R1["≤ n/2 components"] -->|"…"| R2["≤ n/4"] --> Rk["1 component = MST"]
```

```text
BORUVKA(G, w)
    T = ∅;  make each vertex its own set (union-find)
    while T has fewer than |V| − 1 edges:
        cheapest[C] = NIL for every current component C
        for each edge e = {u, v}:
            cu = FIND(u);  cv = FIND(v)
            if cu ≠ cv:
                if e beats cheapest[cu]:  cheapest[cu] = e      // compare (w(e), id(e))
                if e beats cheapest[cv]:  cheapest[cv] = e
        if no cheapest edge was found:  break                    // disconnected graph
        for each component C with cheapest[C] = {u, v}:
            if FIND(u) ≠ FIND(v):  UNION(u, v);  T = T ∪ {cheapest[C]}
    return T
```
The re-check `FIND(u) ≠ FIND(v)` stops the same edge (chosen by both of its components) from being added twice.

## Correctness
**Cut property.** If $A$ is contained in some MST and $(S,V\setminus S)$ is a cut that no edge of $A$ crosses, a lightest edge crossing the cut can be added to $A$ and the result is still contained in some MST.

For a component $C$ of the current forest, the cut $(C,V\setminus C)$ is respected by the forest, so $C$'s cheapest outgoing edge is safe. Adding the edges one after another is legitimate *if they cannot create a cycle*. With a strict total order on edges (weight, then id) suppose the chosen edges contained a cycle $C_1,C_2,\dots,C_k,C_1$ of components where $C_i$ chose the edge $e_i$ to $C_{i+1}$. Each $C_{i+1}$ chose $e_{i+1}$ although $e_i$ also leaves $C_{i+1}$, so $e_{i+1}<e_i$ in the order; going round the cycle gives $e_1>e_2>\dots>e_k>e_1$, impossible. With a strict order the MST is unique, and every chosen edge belongs to it.

**Round bound.** Every component of a round is joined to at least one other, so each new component contains at least two old ones: $c_{\text{new}}\le\lfloor c_{\text{old}}/2\rfloor$. Starting from $|V|$ components, at most $\lceil\lg V\rceil$ rounds reach one.

## Worked example
Edges: A–B 4, A–C 1, B–C 3, B–D 2, C–D 7, C–E 8, D–E 5, D–F 9, E–F 6.

**Round 1** (six singleton components):

| component | cheapest outgoing edge |
|---|---|
| A | A–C 1 |
| B | B–D 2 |
| C | A–C 1 |
| D | B–D 2 |
| E | D–E 5 |
| F | E–F 6 |

Distinct edges added: A–C, B–D, D–E, E–F. Components: $\{A,C\}$ and $\{B,D,E,F\}$.

**Round 2:** $\{A,C\}$: candidates A–B 4, B–C 3, C–D 7, C–E 8 ⇒ B–C 3. $\{B,D,E,F\}$: the same set of crossing edges ⇒ B–C 3. Add B–C; one component remains.

MST $=\{A\text{–}C, B\text{–}D, B\text{–}C, D\text{–}E, E\text{–}F\}$ with weight $1+2+3+5+6=17$. Check with [Kruskal](#/mst_kruskal): sorted edges 1, 2, 3 accepted, 4 (A–B) rejected (cycle A–C–B), 5, 6 accepted — weight 17. ✓ Six vertices took 2 rounds, within $\lceil\lg 6\rceil=3$.

## Complexity
`O(E lg V)` time; after `lg lg V` Borůvka rounds, contracting components leaves a graph with `V/lg V` vertices on which Prim with a Fibonacci heap finishes in `O(E)` — total `O(E lg lg V)`.

Per round: one scan of all edges with FIND operations, $O(E\,\alpha(V))$, or $O(E)$ if the graph is explicitly *contracted* each round (relabel vertices by component, drop self-loops). With $O(\lg V)$ rounds the total is $O(E\lg V)$. Space $O(V+E)$. After $k$ rounds at most $V/2^k$ components remain, which is why $\lg\lg V$ rounds leave $V/\lg V$.

## When to use it
Parallel/distributed MST (each component acts independently), GPU graph processing, and as the contraction step in randomised linear-time MST algorithms (Karger–Klein–Tarjan).

Compare: [Kruskal](#/mst_kruskal) (global sort + union-find, $O(E\lg E)$), [Prim](#/mst_prim) (one growing tree with a priority queue), [MST with mergeable heaps](#/mst_mergeable_heaps).

## In this implementation
Tie-breaking by `(weight, edge index)`; tests compare the weight and edge count with [Kruskal](#/mst_kruskal) on 150 random graphs with *many tied weights* (some disconnected) and assert at most `⌈lg n⌉ + 1` rounds.

## Exam traps
* **Ties can create cycles.** Triangle $x,y,z$ with all weights 1: $x$ may pick $xy$, $y$ pick $yz$, $z$ pick $zx$ — a cycle. Break ties by a fixed total order.
* **Add each chosen edge once**, even though two components may both select it.
* **Halving, not decreasing by one:** the round count is $O(\lg V)$, not $O(V)$, because *every* component merges in each round.
* **Cheapest edge leaving the component**, not the cheapest edge at each vertex (after round 1 these differ).

## Practice problems
1. Run Borůvka on the path $a-b-c-d$ with weights $ab=1$, $bc=3$, $cd=2$. How many rounds?
   **Solution.** Round 1: $a$ and $b$ pick $ab$; $c$ and $d$ pick $cd$. Components $\{a,b\},\{c,d\}$. Round 2: both pick $bc$. Two rounds $=\lg 4$; MST weight 6.
2. Show that the round bound $\lceil\lg V\rceil$ is tight for $V=2^k$.
   **Solution.** Generalise problem 1: take a path whose weights make vertices pair up in round 1, pairs pair up in round 2, and so on (e.g. edge between positions $i$ and $i+1$ gets a weight that grows with the highest power of 2 dividing $i$, ties broken by position). Each round exactly halves the number of components, so all $k$ rounds are needed.
3. After round 1 of the worked example, contract the components and list the contracted graph's edges.
   **Solution.** Super-vertices $X=\{A,C\}$, $Y=\{B,D,E,F\}$. Inside-edges become self-loops and are dropped; the crossing edges A–B 4, B–C 3, C–D 7, C–E 8 become parallel $X$–$Y$ edges, of which only the lightest (3) matters. Round 2 picks it.
4. Why can Borůvka rounds run in parallel while Prim cannot easily be parallelised?
   **Solution.** In a round each component's choice depends only on the fixed current partition, so all components (and all edges) can be scanned simultaneously, and the merge is a parallel connected-components step. Prim grows one tree, one vertex at a time; each step depends on the previous one.
