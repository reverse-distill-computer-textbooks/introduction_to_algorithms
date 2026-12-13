# MST with Mergeable Heaps

## What it is
Problem 19-2 shows that [mergeable heaps](#/binomial_heap) — heaps supporting `UNION` in `O(lg n)` — yield a neat minimum spanning tree algorithm. Each connected component of the growing forest keeps a heap of the edges that touch it; combining two components combines their heaps. It sits between [Kruskal](#/mst_kruskal) (global sorted list, [union-find](#/disjoint_set)) and [Borůvka](#/boruvka) (all components pick in rounds).

**Problem.** Given an undirected graph $G = (V, E)$ with edge weights, find a minimum spanning tree (or, if $G$ is disconnected, a minimum spanning forest). A **mergeable heap** is a priority queue supporting `MAKE-HEAP`, `INSERT`, `MINIMUM`, `EXTRACT-MIN` and `UNION(H₁, H₂)`, which destroys its inputs and returns one heap holding all their keys.

## How it works
1. Make a heap for each vertex containing its incident edges.
2. Take any component `C`. Repeatedly **EXTRACT-MIN** from its heap until the edge's two endpoints lie in *different* components (edges that became internal after earlier unions are simply discarded — lazy deletion).
3. That edge is the lightest edge leaving `C`, hence **safe** by the cut property ([generic MST](#/generic_mst)). Add it to the tree, union the two components and **UNION their heaps**.
4. Re-queue the merged component; stop when no component has an outgoing edge.

Every edge is inserted twice and extracted at most twice; each heap operation is `O(lg E)` (the UNION of leftist, binomial or Fibonacci heaps costs `O(lg n)`, `O(lg n)` or `O(1)`), so the total is **`O(E lg V)`**.

```mermaid
flowchart LR
  C1["component A: heap H_A"] --> X["EXTRACT-MIN until edge leaves A"] --> U["union A and B; H = UNION(H_A, H_B)"] --> C1
```

### Pseudocode
```text
MST-MERGEABLE-HEAP(G, w)
  T = ∅
  for each v in V:  MAKE-SET(v);  H[v] = heap of the edges incident to v (key = weight)
  Q = FIFO queue of all vertices          // one representative per live component
  while Q ≠ ∅
      c = DEQUEUE(Q)
      if FIND-SET(c) ≠ c: continue        // c was absorbed into another component
      repeat
          if H[c] is empty: goto next     // c is a whole connected component of G
          (u, v) = EXTRACT-MIN(H[c])
      until FIND-SET(u) ≠ FIND-SET(v)     // discard internal edges
      d = the endpoint representative ≠ c
      T = T ∪ {(u, v)}
      LINK d under c;  H[c] = UNION(H[c], H[d])
      ENQUEUE(Q, c)
  next:
  return T
```
Self-loops are never inserted; parallel edges are harmless (the heavier copy is later discarded as internal).

## Worked example
Vertices `0…4`; edges `0–2:1, 1–2:2, 3–4:3, 0–1:4, 1–3:5, 2–3:8, 2–4:9`. The queue starts as `[0,1,2,3,4]`.

| pop | discarded (internal) | edge taken | merge | queue after |
|---|---|---|---|---|
| 0 | — | 0–2 (1) | {0} ∪ {2} | 1, 2, 3, 4, 0 |
| 1 | — | 1–2 (2) | {1} ∪ {0,2} | 2, 3, 4, 0, 1 |
| 2 | skipped (absorbed) | | | 3, 4, 0, 1 |
| 3 | — | 3–4 (3) | {3} ∪ {4} | 4, 0, 1, 3 |
| 4, 0 | skipped (absorbed) | | | 1, 3 |
| 1 | 0–2, 1–2, 0–1, 0–1 | 1–3 (5) | {0,1,2} ∪ {3,4} | 3, 1 |
| 3 | skipped | | | 1 |
| 1 | the remaining 6 copies | none — heap empty | | — |

Tree $= \{0\text{–}2, 1\text{–}2, 3\text{–}4, 1\text{–}3\}$, weight $1 + 2 + 3 + 5 = 11$. Check with Kruskal: sorted edges $1, 2, 3$ accepted, $4$ (`0–1`) rejected, $5$ accepted — same weight 11. Note the duplicate `0–1` copies: one came from vertex 0's heap and one from vertex 1's heap, and both are thrown away when they surface.

## Correctness
**Heap invariant.** For every live component $C$ with representative $c$, $H[c]$ contains at least one copy of every edge that has exactly one endpoint in $C$ (plus some internal edges). *Initially* $H[v]$ holds all edges at $v$. An extraction removes either an internal edge — internal edges stay internal forever, since components only grow — or the chosen edge, which becomes internal after the merge. A UNION keeps every copy of both heaps, and an edge leaving $C \cup D$ left $C$ or $D$ before.

Hence the first non-internal edge extracted from $H[c]$ is a minimum-weight edge crossing the cut $(C, V - C)$. The forest $T$ respects this cut (no tree edge leaves a component), so by the **cut property** the edge is safe: $T$ stays inside some MST. A component whose heap empties has no edge leaving it, so it is an entire connected component of $G$ and is already spanned. Each merge reduces the number of components by one, so the loop ends after at most $|V| - 1$ merges and $2|V| - 1$ queue pops, leaving a minimum spanning forest.

## Complexity
`O(E lg V)` with leftist or binomial heaps.

**Derivation.** Inserting the $2|E|$ edge copies costs $O(E)$ (build each vertex heap bottom-up) or $O(E \lg V)$ by repeated insertion. Each copy is extracted at most once: $\le 2|E|$ EXTRACT-MINs at $O(\lg E) = O(\lg V)$ each. There are $|V| - 1$ UNIONs at $O(\lg E)$ each, and $O(E + V)$ FIND-SET operations at near-constant amortized cost ([disjoint sets](#/disjoint_set)). Total $O(E \lg V)$.

**Fibonacci heaps do not help asymptotically here.** They make INSERT and UNION $O(1)$, but the up to $2|E|$ EXTRACT-MINs of discarded internal edges still cost $O(\lg V)$ amortized each, so the bound stays $O(E \lg V)$; the $O(E + V \lg V)$ of [Prim](#/mst_prim) relies on DECREASE-KEY, which this algorithm never uses.

Space: $\Theta(V + E)$ — every edge is stored twice.

## When to use it
Whenever heaps merge naturally, e.g. in contraction-based MST algorithms and in the "small to large"-free implementation of Kruskal-like procedures; a good demonstration of why mergeable heaps are worth having.

It also explains the *meld* operation's purpose: with plain binary heaps, merging costs $\Theta(n)$, and the same algorithm degrades to $O(VE)$ in the worst case.

## Exam traps
* Forgetting to discard internal edges: the minimum of $H[c]$ may join two vertices that are *already* in $C$; taking it creates a cycle.
* Thinking the processing order matters for correctness — any order of components works, because each step only uses the cut around one component. The FIFO queue just keeps the work balanced, Borůvka-style.
* Claiming $O(E + V \lg V)$ with Fibonacci heaps (see above).
* Leftist-heap UNION is $O(\lg n_1 + \lg n_2)$ along the right spines, not $O(1)$.

## Practice problems
1. Why can the algorithm stop processing a component whose heap is empty, even though other components are still in the queue?
   **Solution.** By the heap invariant an empty heap means no edge leaves the component, so it is a full connected component of $G$; no later step can add an edge to it, and its spanning tree is already complete.
2. How many EXTRACT-MIN calls return an internal (discarded) edge on a connected graph?
   **Solution.** Exactly $2|E| - (|V| - 1)$. Every copy stays in some live heap until it is extracted, UNION keeps all copies, and the last component drains its heap completely, so all $2|E|$ copies are extracted exactly once; $|V| - 1$ of those extractions return tree edges. In the worked example: $14 - 4 = 10$ discards (4 + 6 in the table).
3. Run the algorithm on the triangle `a–b:2, b–c:2, a–c:1` with queue order `b, c, a`. Which edges are chosen?
   **Solution.** Pop `b`: heap `{a–b:2, b–c:2}`, take one weight-2 edge, say `a–b` (ties broken by edge order), merge `{a,b}`. Pop `c`: heap `{a–c:1, b–c:2}`, take `a–c:1`, merge everything. Tree `{a–b, a–c}`, weight 3 — an MST even though the very first edge chosen was not the globally lightest edge.
4. Replace leftist heaps by unsorted linked lists (UNION is $O(1)$ concatenation, EXTRACT-MIN a scan). What is the running time?
   **Solution.** Each EXTRACT-MIN scans the component's whole list: $O(E)$ per extraction and up to $2|E|$ extractions, $O(E^2)$ in the worst case. Better: scan once, deleting all internal edges while finding the minimum; then each component scan is $O(E)$ and there are $O(V)$ scans — $O(VE)$. Heaps bring this down to $O(E \lg V)$.

## In this implementation
The mergeable heap is a **leftist heap** (right-spine merge, `O(lg n)`). The tests compare weight and tree size with Kruskal on 200 random graphs that include self-loops, parallel edges and disconnected pieces, and check the leftist heap sorts 500 random keys.

Heap keys are `(weight, edge id)` pairs, so ties are broken consistently; components are kept in a FIFO queue and identified with a path-compressing union-find, and `mst_mergeable_heaps` returns the total weight and the chosen edge ids (a spanning forest when the graph is disconnected).
