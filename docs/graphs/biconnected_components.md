# Articulation Points, Bridges & Biconnected Components

## What it is
In an undirected connected graph:
* an **articulation point** (cut vertex) is a vertex whose removal disconnects the graph;
* a **bridge** is an edge whose removal disconnects it;
* a **biconnected component** is a maximal set of edges such that any two lie on a common simple cycle. Components overlap only at articulation points.

Problem 22-2 asks you to characterise them with a depth-first tree and compute them in `O(E)`.

A graph with at least 3 vertices is **biconnected** (2-vertex-connected) iff it is connected and has no articulation point; then the whole edge set is one biconnected component. The relation "$e=f$ or $e,f$ lie on a common simple cycle" is an equivalence relation on edges, and its classes are the biconnected components (also called *blocks*). A bridge forms a block by itself. The blocks and articulation points form the **block–cut tree**, which is always a tree.

## How it works
Run [DFS](#/depth_first_search), recording `d[v]` and the **low-link** `low[v]` = the smallest discovery time reachable from the subtree of `v` by at most one back edge:

`low[v] = min( d[v], d[w] for back edges (v, w), low[c] for tree children c )`.

* the **root** is an articulation point iff it has ≥ 2 DFS children;
* a non-root `u` is an articulation point iff some child `c` has `low[c] ≥ d[u]`;
* edge `(u, c)` is a **bridge** iff `low[c] > d[u]`;
* keep a stack of edges: when `low[c] ≥ d[u]` pop it down to `(u, c)` — those edges form one biconnected component.

```mermaid
flowchart LR
  subgraph "component 1"
    0 --- 1 --- 2 --- 0
  end
  2 === 3
  subgraph "component 3"
    3 --- 4 --- 5 --- 3
  end
  5 === 6
```
(Double lines are bridges; vertices 2, 3, 5 are articulation points.)

```text
BCC(G)                                  // undirected, edges carry ids
    time = 0;  for each v: d[v] = 0      // 0 = unvisited
    for each v with d[v] == 0:  VISIT(v, parentEdge = NIL)

VISIT(u, pe)
    time = time + 1;  d[u] = low[u] = time;  children = 0
    for each edge e = {u, v}, e ≠ pe:
        if d[v] == 0:                                  // tree edge
            PUSH(S, e);  children = children + 1
            VISIT(v, e)
            low[u] = min(low[u], low[v])
            if low[v] ≥ d[u]:
                if pe ≠ NIL or children ≥ 2:  mark u as articulation point
                pop S down to and including e  → one biconnected component
            if low[v] > d[u]:  mark e as a bridge
        else if d[v] < d[u]:                           // back edge to an ancestor
            PUSH(S, e);  low[u] = min(low[u], d[v])
```
Skipping only the *edge id* of the parent edge (not every edge to the parent) is what makes a doubled edge count as a 2-cycle rather than a bridge.

## Correctness
Everything rests on one fact: **in an undirected DFS every edge is a tree edge or a back edge** (no cross edges). So the only edges leaving the subtree $T_c$ of a child $c$ go to ancestors of $c$.

* **Non-root $u$ is an articulation point ⇔ some child $c$ has $low[c]\ge d[u]$.** Remove $u$. The vertices of $T_c$ can still reach the rest of the graph only through an edge from $T_c$ to a proper ancestor of $u$, i.e. a back edge to a vertex with discovery time $<d[u]$. Such an edge exists iff $low[c]<d[u]$. If some child has none, $T_c$ is cut off; if every child has one, all child subtrees reconnect to the part above $u$ (which exists because $u$ is not the root) and the graph stays connected.
* **Root is an articulation point ⇔ it has ≥ 2 children.** Different child subtrees cannot be joined by an edge (that would be a cross edge), so with two children removing the root separates them; with one child the rest is a single subtree, still connected.
* **Tree edge $(u,c)$ is a bridge ⇔ $low[c]>d[u]$.** After deleting it, $T_c$ is connected to the rest only by back edges from $T_c$ to $u$ or above, i.e. to discovery times $\le d[u]$. Back edges are never bridges, since they lie on the cycle they close with the tree path.
* **Edge stack.** When VISIT returns from $c$ with $low[c]\ge d[u]$, the edges pushed since $(u,c)$ are exactly the edges of $T_c$ and its back edges not yet assigned to a deeper block; they all lie on cycles through $(u,c)$ and none reaches above $u$, so they form one block.

## Worked example
Edges (ids in order): 0–1, 1–2, 2–0, 1–3, 3–4, 4–5, 5–3, 5–6; DFS from 0, neighbours in increasing order.

| vertex | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| $d$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| $low$ | 1 | 1 | 1 | 4 | 4 | 4 | 7 |

How the lows arise: 2 has a back edge to 0, so $low[2]=1$, which propagates to 1 and 0. 5 has a back edge to 3, so $low[5]=4$, propagating to 4 and 3. Vertex 6 is a leaf, $low[6]=7$.

Tests: child 6 of 5: $7\ge6$ ⇒ **5 is an AP**, and $7>6$ ⇒ **5–6 is a bridge**. Child 4 of 3: $low[4]=4\ge d[3]=4$ ⇒ **3 is an AP**, but $4\not>4$ ⇒ 3–4 is not a bridge. Child 3 of 1: $4\ge2$ ⇒ **1 is an AP**; $4>2$ ⇒ **1–3 is a bridge**. Child 5 of 4: $4\ge5$ fails. Root 0 has one child ⇒ not an AP. Blocks popped from the edge stack: $\{5\text{–}6\}$, $\{3\text{–}4,4\text{–}5,5\text{–}3\}$, $\{1\text{–}3\}$, $\{0\text{–}1,1\text{–}2,2\text{–}0\}$.

## Complexity
Θ(V + E).

It is one DFS with $O(1)$ extra work per edge examination; each edge is pushed and popped once. Space $\Theta(V+E)$ in the worst case for the edge stack plus $\Theta(V)$ for $d$, $low$ and the recursion.

## When to use it
Network reliability (single points of failure), road/pipe network design, circuit layout (planarity testing starts with biconnected decomposition), and splitting graph problems into independent blocks.

For *directed* graphs the analogous decomposition is [strongly connected components](#/strongly_connected_components); for *edge* connectivity beyond 1 use flows ([global min cut](#/global_min_cut)).

## In this implementation
Edges carry ids so parallel edges are handled correctly (a doubled edge is not a bridge). Tests compare the output with the brute-force definition ("remove it and recount components") on random multigraphs.

## Exam traps
* **The root needs its own rule.** $low[c]\ge d[\text{root}]$ always holds, so the non-root test would wrongly mark every root.
* **$\ge$ for articulation points, $>$ for bridges.** $low[c]=d[u]$ means a back edge reaches $u$ itself: $u$ still separates, but the edge $(u,c)$ is on a cycle.
* **In `low`, use $d[w]$ of back-edge targets, not $low[w]$.** The ancestor $w$ is still active and its partial $low[w]$ may already reflect other subtrees; copying it can hide an articulation point.
* **Blocks partition edges, not vertices**; an articulation point belongs to several blocks.

## Practice problems
1. A path $v_1-v_2-\dots-v_n$ ($n\ge3$): list the articulation points, bridges and blocks.
   **Solution.** Every internal vertex $v_2,\dots,v_{n-1}$ is an AP ($n-2$ of them), every edge is a bridge ($n-1$), and each edge is its own block ($n-1$ blocks).
2. Prove: if $\{u,v\}$ is a bridge and $\deg(u)\ge2$, then $u$ is an articulation point.
   **Solution.** Deleting the bridge splits the graph into a part $A\ni u$ and $B\ni v$. Because $\deg(u)\ge2$, $u$ has a neighbour $x\in A$, $x\ne u$. Removing $u$ removes the only edge between $A$ and $B$ and leaves $x$ and $v$ in different components.
3. Is the 5-cycle $1-2-3-4-5-1$ with the chord $1-3$ biconnected? Use low values (DFS from 1, increasing neighbours).
   **Solution.** DFS: $1(d{=}1)\to2(2)\to3(3)\to4(4)\to5(5)$; 5 has a back edge to 1, and 3 has a back edge to 1. $low=1$ for 2,3,4,5. The root has one child, and no non-root $u$ has a child with $low\ge d[u]$ ($low=1$ everywhere below). So there is no AP: the graph is biconnected (one block of 6 edges) and has no bridge.
4. Why does a single DFS suffice, rather than removing each vertex and testing connectivity ($O(V(V+E))$)?
   **Solution.** The low values summarise, for each subtree, the highest ancestor it can reach by a back edge, which is exactly the information "would this subtree be cut off if its parent vanished?". Since undirected DFS has no cross edges, no other edge can rescue a subtree.
