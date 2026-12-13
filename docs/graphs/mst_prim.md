# Prim's Minimum Spanning Tree

## What it is
Prim's algorithm (Jarník 1930, Prim 1957, Dijkstra 1959) is the other classic MST method. Whereas [Kruskal](#/mst_kruskal) grows a forest, Prim grows **a single tree** from an arbitrary root `r`, always adding the lightest edge that leaves the tree — the *safe edge* for the cut `(tree, rest)`.

**Problem.** Input: a connected, undirected graph $G = (V, E)$ with real edge weights $w : E \to \mathbb{R}$ (negative weights are fine). Output: a spanning tree $T \subseteq E$ (a connected acyclic set of $|V| - 1$ edges touching every vertex) minimising $w(T) = \sum_{(u,v) \in T} w(u,v)$. If $G$ is disconnected, Prim from `r` returns an MST of `r`'s component only.

**Learning outcomes:** run Prim by hand with a `key`/`π` table; prove it from the cut property; derive its cost for an array, a binary heap and a Fibonacci heap; choose between Prim and Kruskal.

## How it works
Maintain for every vertex outside the tree its `key[v]` = weight of the lightest edge connecting it to the tree and `π[v]` = the other endpoint, in a **min-priority queue**:
1. Initialise `key[r] = 0`, all other keys `∞`.
2. Extract the vertex `u` with minimum key and add it to the tree.
3. For each neighbour `v` still in the queue, if `w(u,v) < key[v]` update `π[v] = u` and `DECREASE-KEY(v, w(u,v))`.

```mermaid
flowchart LR
  T["tree so far"] -- "lightest crossing edge" --> v["new vertex"]
  v --> T2["tree grows by one vertex"]
```
The loop invariant is that the edges `{(v, π[v])}` for vertices not in the queue form a subset of some MST.

### Pseudocode
```text
MST-PRIM(G, w, r)
  for each u in V:  key[u] = ∞;  π[u] = NIL
  key[r] = 0
  Q = min-priority queue of all vertices, keyed by key[]
  while Q ≠ ∅
      u = EXTRACT-MIN(Q)                 // u joins the tree via edge (π[u], u)
      for each v in Adj[u]
          if v ∈ Q and w(u,v) < key[v]
              π[v] = u
              key[v] = w(u,v)            // DECREASE-KEY(Q, v, w(u,v))
  return { (v, π[v]) : v ≠ r }
```
The tree is never stored explicitly: it is $A = \{(v, \pi[v]) : v \in V - \{r\} - Q\}$, and when the loop ends $A$ is the MST.

## Worked example
Vertices `a…f`, edges `a–b 4, a–c 3, b–c 1, b–d 2, c–d 4, c–e 6, d–e 5, d–f 7, e–f 3`, root `a`. Each row shows the vertex extracted and then the keys (and `π`) of the vertices still in `Q`:

| step | extract (edge added) | b | c | d | e | f |
|---|---|---|---|---|---|---|
| 1 | a (root, key 0) | 4 / a | 3 / a | ∞ | ∞ | ∞ |
| 2 | c via a–c (3) | **1 / c** | — | 4 / c | 6 / c | ∞ |
| 3 | b via c–b (1) | — | — | **2 / b** | 6 / c | ∞ |
| 4 | d via b–d (2) | — | — | — | **5 / d** | 7 / d |
| 5 | e via d–e (5) | — | — | — | — | **3 / e** |
| 6 | f via e–f (3) | — | — | — | — | — |

Bold entries are keys that just *decreased*. Tree $= \{a\text{–}c, c\text{–}b, b\text{–}d, d\text{–}e, e\text{–}f\}$, weight $3 + 1 + 2 + 5 + 3 = 14$. Check: Kruskal on the same graph also gives 14 (it takes `b–c 1, b–d 2, a–c 3, e–f 3, d–e 5` and rejects `a–b`, `c–d`, `c–e`, `d–f`). Notice that the key of `b` fell from 4 to 1 — the edge `a–b` was a candidate but was never chosen.

## Correctness
**Cut property** ([generic MST](#/generic_mst)). Let $A$ be a subset of some MST, $(S, V - S)$ a cut that no edge of $A$ crosses, and $(u, v)$ a *light* edge crossing it (minimum weight among crossing edges). Then $A \cup \{(u,v)\}$ is also a subset of some MST. *Proof sketch:* take an MST $T \supseteq A$. If $(u,v) \notin T$, the path in $T$ from $u$ to $v$ crosses the cut on some edge $(x,y)$; $T' = T - (x,y) + (u,v)$ is a spanning tree with $w(T') \le w(T)$ because $w(u,v) \le w(x,y)$, so $T'$ is an MST containing $A \cup \{(u,v)\}$.

**Loop invariant** (checked before each `EXTRACT-MIN`):
1. $A = \{(v, \pi[v]) : v \in V - \{r\} - Q\}$ is a subset of some MST;
2. for every $v \in Q$ with $\pi[v] \neq$ NIL, `key[v]` $< \infty$ is the weight of the lightest edge from $v$ to a vertex of the tree $V - Q$, and $\pi[v]$ is its tree endpoint.

* *Initialization:* $A = \emptyset$; the tree is empty, all keys except `key[r]` are ∞.
* *Maintenance:* the extracted $u$ has the minimum key, so $(\pi[u], u)$ is a light edge crossing the cut $(V - Q, Q)$, which $A$ respects (all of $A$ lies inside $V - Q$). By the cut property $A \cup \{(\pi[u], u)\}$ is still in some MST. After $u$ leaves $Q$, the only new tree-to-$Q$ edges are those incident to $u$; the inner loop lowers `key[v]` exactly when such an edge is lighter, restoring part 2.
* *Termination:* $Q = \emptyset$, so $A$ has $|V| - 1$ edges and is contained in an MST — it **is** an MST.

## Complexity
| Priority queue | Time |
|---|---|
| Array | Θ(V²) |
| Binary heap | O(E lg V) |
| [Fibonacci heap](#/fibonacci_heap) | O(E + V lg V) |

**Derivation.** Prim performs $|V|$ INSERTs (or one BUILD), $|V|$ EXTRACT-MINs and at most $|E|$ DECREASE-KEYs (each adjacency-list entry is examined once, $\sum_u \deg(u) = 2|E|$, and an edge can decrease a key only from the side processed first).
* **Array** indexed by vertex: EXTRACT-MIN is a $\Theta(V)$ scan, DECREASE-KEY $O(1)$: $V \cdot \Theta(V) + E \cdot O(1) = \Theta(V^2)$ — optimal for dense graphs since $E = \Theta(V^2)$.
* **Binary heap:** BUILD $O(V)$, each EXTRACT-MIN and DECREASE-KEY $O(\lg V)$: $O((V + E)\lg V) = O(E \lg V)$ for connected $G$. The *lazy* variant (push a fresh pair instead of decreasing; skip stale pops) holds up to $E$ entries, still $O(E \lg E) = O(E \lg V)$ since $E < V^2$.
* **Fibonacci heap:** EXTRACT-MIN $O(\lg V)$ amortized, DECREASE-KEY $O(1)$ amortized: $O(V \lg V + E)$.

Space: $\Theta(V)$ for `key`, `π`, the in-queue flags and the heap ($\Theta(E)$ heap entries with lazy deletion), plus the graph.

## When to use it
Dense graphs (array version, no heap overhead) and graphs given as adjacency lists. Structurally almost identical to [Dijkstra](#/dijkstra) — only the key update rule differs (`w(u,v)` instead of `d[u] + w(u,v)`).

Compared with [Kruskal](#/mst_kruskal) ($O(E \lg V)$, dominated by sorting): Prim's array version wins when $E \approx V^2$; Kruskal is simpler when edges arrive as a list or are already sorted; [Borůvka](#/boruvka) parallelises best. On a disconnected graph run Prim once per component (or Kruskal, which yields a spanning forest directly).

## Variants and edge cases
* **Ties:** if several keys are equal, any choice gives *an* MST (possibly a different one with the same weight). The MST is unique when all weights are distinct.
* **Negative weights** need no change — only comparisons are used (unlike Dijkstra, where they break correctness).
* **Maximum spanning tree:** negate the weights, or use a max-priority queue.

## Exam traps
* Writing the Dijkstra update `key[v] = key[u] + w(u,v)` — Prim's key is the weight of a *single* edge.
* Forgetting the `v ∈ Q` test: without it, a tree vertex's key/parent can be overwritten and the tree corrupted.
* Claiming Prim's output is a shortest-path tree. It is not: in the example the tree path a→c→b→d→e has length 11, but the edge-path a–c–e has length 9.
* Quoting $O(V \lg V + E \lg V)$ for the Fibonacci heap — DECREASE-KEY is $O(1)$ amortized, so it is $O(E + V \lg V)$.
* For $E = \Theta(V^2)$ the binary heap gives $O(V^2 \lg V)$, *worse* than the plain array.

## Practice problems
1. Run Prim on the example graph from root `f`. Which edges are added, in which order?
   **Solution.** From `f`: keys `e:3, d:7`; extract `e` (edge f–e 3), keys `d:5, c:6`; extract `d` (e–d 5), keys `b:2, c:4`; extract `b` (d–b 2), `c:1`, `a:4`; extract `c` (b–c 1), `a:3`; extract `a` (c–a 3). Same five edges, weight 14, added as 3, 5, 2, 1, 3. The MST is unique: Kruskal's ties (the two 3s are both accepted, the two 4s both rejected) do not change its choices, and every MST is Kruskal's output for some tie-breaking order.
2. A graph has $V = 10^4$ vertices and $E = 5 \cdot 10^7$ edges. Which Prim implementation would you pick and why?
   **Solution.** $E \approx V^2/2$, so the graph is dense. Array: $V^2 = 10^8$ simple steps. Binary heap: $E \lg V \approx 5\cdot 10^7 \cdot 13.3 \approx 6.6 \cdot 10^8$ heap steps. The array version is both asymptotically and practically better.
3. Prove that if all edge weights are distinct, the MST is unique.
   **Solution.** Suppose $T_1 \neq T_2$ are both MSTs and let $e$ be the lightest edge in their symmetric difference, say $e \in T_1 - T_2$. Adding $e$ to $T_2$ creates a cycle, which must contain an edge $f \in T_2 - T_1$ (otherwise the cycle would lie in $T_1$). By the choice of $e$ and distinctness, $w(f) > w(e)$, so $T_2 + e - f$ is a spanning tree lighter than $T_2$ — a contradiction.
4. You are given an MST $T$ of $G$ and then the weight of a non-tree edge $(x, y)$ decreases to $w'$. How do you update $T$ in $O(V)$ time?
   **Solution.** Find the path from $x$ to $y$ in $T$ by DFS ($O(V)$) and the maximum-weight edge $f$ on it. If $w' < w(f)$, replace $f$ by $(x,y)$; otherwise $T$ stays optimal. Correctness: by the cycle property, the heaviest edge of the unique cycle in $T + (x,y)$ can be dropped, and every other cycle of $G$ is unaffected by the change.
5. Show that Prim with a lazy binary heap still runs in $O(E \lg V)$ even though the heap may hold more than $V$ entries.
   **Solution.** Each successful key decrease pushes one entry, at most $2|E|$ pushes in total (one per adjacency entry), plus the root. Each push and pop costs $O(\lg(2E + 1)) = O(\lg V)$ because $E < V^2$ implies $\lg E < 2 \lg V$. Pops of stale entries are bounded by pushes, so the total is $O(E \lg V)$.

## In this implementation
`prim` uses a `BinaryHeap` with lazy deletion (stale entries skipped) instead of DECREASE-KEY; `prim_array` is the Θ(V²) version. Both are checked against Kruskal on random connected graphs.
