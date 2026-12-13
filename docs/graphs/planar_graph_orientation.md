# Dynamic Planar Graph Low-Outdegree Orientation

## What it is
CLRS Problem 20-5 asks how to maintain a **planar graph** dynamically under vertex and edge insertions while answering adjacency queries `has_edge(u, v)` in **$O(1)$ worst-case time**. Any planar graph (and every subgraph of it) satisfies $|E| \le 3|V| - 6$, so average degree is strictly less than $6$ and an orientation with **$\text{out-degree}(v) \le 5$ everywhere** always exists.


**Definitions.** A graph is **planar** if it can be drawn in the plane without crossing edges. An **orientation** of an undirected graph replaces every edge $\{u,v\}$ by exactly one of the arcs $u \to v$ or $v \to u$; the **out-degree** of $v$ is the number of arcs leaving it. A graph is **$k$-degenerate** if every subgraph has a vertex of degree $\le k$.

**Why $|E| \le 3|V| - 6$.** For a connected simple planar graph with $|V| \ge 3$, Euler's formula gives $|V| - |E| + |F| = 2$. Every face is bounded by at least 3 edges and every edge borders at most 2 faces, so $3|F| \le 2|E|$. Substituting $|F| \le 2|E|/3$ gives $|E| \le 3|V| - 6$. Since subgraphs of planar graphs are planar, the bound holds for every subgraph too (for disconnected graphs apply it per component; for $|V| \le 2$ trivially $|E| \le 1$). Consequently the average degree $2|E|/|V| < 6$: **every planar graph is 5-degenerate.**

**Learning outcomes:** derive the edge bound; explain why bounded out-degree gives $O(1)$ adjacency queries; prove that path reversal always finds a target; run the static peeling orientation.

## How it works
* **Bounded-outdegree storage (`DynamicPlanarGraph`)**: Store each undirected edge `{u, v}` in exactly one endpoint's outgoing list (`out_adj[src]`). Querying `has_edge(u, v)` scans `out_adj[u]` and `out_adj[v]` — at most $5 + 5 = 10$ checks in $O(1)$ worst-case time.
* **Incremental path-reversal rebalancing (`add_edge` / `add_vertex_with_edges`)**: When an insertion raises `out_degree(u)` to `6`, run BFS along outgoing arcs from `u` to locate a vertex `w` with `out_degree(w) < 5`. Because every induced subgraph $H$ has $|E(H)| < 3|V(H)|$, the reachable subgraph $R$ from $u$ cannot have out-degree $\ge 5$ at every node, guaranteeing such a sink `w` exists! Reversing all arcs along the directed path $u \rightsquigarrow w$ drops `u`'s out-degree by $1$, preserves intermediate vertices, and raises `w`'s out-degree to $\le 5$.
* **Static 5-degeneracy peeling (`orient_planar_static`)**: For a static [graph representation](#/graph_representations), repeatedly peel any vertex of degree $\le 5$ and orient its incident edges outward in $O(V + E)$ time.

```mermaid
flowchart LR
  Ins["Insert edge {u,v}"] --> Check{"out_deg(src) > 5?"}
  Check -->|"No"| Done["Done: all out_deg <= 5"]
  Check -->|"Yes"| BFS["BFS outgoing arcs to w with out_deg(w) < 5"]
  BFS --> Flip["Reverse path src ~> w"]
```


### Pseudocode
```text
HAS-EDGE(u, v)
  return v ∈ Out[u] or u ∈ Out[v]                 // ≤ 5 + 5 comparisons

INSERT-EDGE(u, v)                                 // graph stays planar (promised)
  if u = v or HAS-EDGE(u, v): return
  let x be the endpoint with smaller |Out|, y the other
  append y to Out[x]
  if |Out[x]| = 6: REBALANCE(x)

REBALANCE(x)
  BFS from x along out-arcs; stop at the first w ≠ x with |Out[w]| < 5
  for each arc (p → q) on the BFS-tree path x ⇝ w:  replace it by (q → p)

STATIC-ORIENT(G)                                  // all edges known in advance
  push every vertex of degree ≤ 5 on a stack
  while the stack is non-empty
      pop u (skip if already removed); mark u removed
      for each neighbour v of u not yet removed
          orient u → v;  deg[v] -= 1;  if deg[v] ≤ 5: push v
```

## Correctness
**Query.** Every edge is stored exactly once, in the out-list of one endpoint, so $\{u, v\}$ exists iff $v \in Out[u]$ or $u \in Out[v]$. Both lists have length $\le 5$, so the test is $O(1)$ in the worst case — no hashing and no $\Theta(V^2)$ matrix.

**A target always exists.** Suppose $x$ has out-degree 6 after an insertion and let $R$ be the set of vertices reachable from $x$ along out-arcs. All out-arcs of vertices in $R$ end inside $R$, so the induced subgraph $G[R]$ has at least $\sum_{r \in R} \text{out}(r)$ edges. If every $r \ne x$ had out-degree $\ge 5$, this sum would be $\ge 5(|R| - 1) + 6 = 5|R| + 1 > 3|R| - 6$, contradicting planarity of $G[R]$. So BFS finds some $w$ with out-degree $\le 4$.

**Reversal preserves the invariant.** On the path $x = p_0 \to p_1 \to \dots \to p_k = w$, flipping every arc changes out-degrees by: $x$ loses one ($6 \to 5$); each interior $p_i$ loses the arc to $p_{i+1}$ and gains one to $p_{i-1}$ (unchanged); $w$ gains one ($\le 4 \to \le 5$). Every other vertex is untouched, and the set of undirected edges is unchanged.

**Static peeling.** A planar graph always has a vertex of degree $\le 5$, and deleting vertices keeps it planar, so the stack never empties early and every vertex is eventually removed. When $u$ is removed it orients only edges to still-present neighbours, of which there are $\deg(u) \le 5$ at that moment. Each edge is oriented exactly once, by whichever endpoint is removed first.

## Worked example
**Dynamic.** Seven vertices. Insert arcs $0 \to 1, \dots, 0 \to 5$ (a hub) and the rim cycle $1 \to 2 \to 3 \to 4 \to 5 \to 1$:

| vertex | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| Out | 1,2,3,4,5 | 2 | 3 | 4 | 5 | 1 | — |

Now insert $0 \to 6$: $|Out[0]| = 6$, so REBALANCE(0). BFS from 0 dequeues 1 first, whose out-degree $1 < 5$: target $w = 1$, path $0 \to 1$. Flip it to $1 \to 0$:

| vertex | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| Out | 6,2,3,4,5 | 2,0 | 3 | 4 | 5 | 1 | — |

Max out-degree is 5 again after one flip. Query HAS-EDGE(0, 1): $1 \notin Out[0]$ but $0 \in Out[1]$ → **true**, after scanning 5 + 2 entries.

**Static.** The wheel with hub 0 and rim cycle $1, \dots, 7$ (14 edges; hub degree 7, rim degree 3). Initially only rim vertices have degree $\le 5$. Peeling removes rim vertices first; each points its $\le 3$ remaining edges outward, and once enough rim vertices are gone the hub's degree drops to $\le 5$. In the order produced by the implementation the hub is removed last with out-degree 0 and the maximum out-degree is 3 — every rim vertex points at the hub. Check: $\sum \text{out} = 14 = |E|$.

## Complexity
* **Adjacency query (`has_edge`)**: $O(1)$ worst-case ($\le 10$ comparisons).
* **Static orientation**: $O(V + E) = O(V)$ time.
* **Dynamic insertion**: $O(V)$ worst-case per rebalance (or $O(\lg V)$ amortized in Chrobak–Eppstein / Brodal–Fagerberg bounded-outdegree schemes).

## When to use it
Whenever sparse planar networks (road maps, meshes, circuit layouts) need compact memory and constant-time edge lookups without $O(V^2)$ adjacency matrices or hash collisions.

**Space:** $O(V)$ — at most $5|V|$ stored arcs plus BFS arrays.

## Exam traps
* Storing each edge at **both** endpoints destroys the bound: a high-degree vertex then has a long list, and the query is no longer $O(1)$.
* Orienting from the endpoint with smaller out-degree is a good heuristic but does **not** by itself guarantee out-degree $\le 5$ — repairs by path reversal are still needed.
* Using $|E| \le 3|V| - 6$ for $|V| < 3$, where it fails ($|V| = 2$, $|E| = 1$ gives $1 > 0$).
* The bound needs a **simple** graph; with parallel edges or loops, planar multigraphs can have arbitrarily many edges.
* BFS must follow **out-arcs only**; the counting argument uses that $R$ is closed under out-arcs.

## Practice problems
1. A simple planar graph has 10 vertices. What is the largest possible number of edges, and the largest possible average degree?
   **Solution.** $|E| \le 3 \cdot 10 - 6 = 24$; average degree $\le 48/10 = 4.8 < 6$.
2. Show that the same path-reversal method can maintain out-degree $\le 3$ (not just 5) for planar graphs.
   **Solution.** Overload now means out-degree 4; search for $w$ with out-degree $\le 2$. If none were reachable, $|E(G[R])| \ge 3(|R| - 1) + 4 = 3|R| + 1 > 3|R| - 6$, again contradicting planarity. Reversal changes degrees exactly as before, so the invariant "out-degree $\le 3$" is restored. Queries then cost at most $3 + 3$ comparisons.
3. Why does the static peeling method produce out-degree $\le 5$ but could fail on $K_7$?
   **Solution.** Every vertex of $K_7$ has degree 6, so no vertex is ever pushed; the stack is empty with 7 vertices unremoved. $K_7$ has $21 > 3 \cdot 7 - 6 = 15$ edges, so it is not planar and not 5-degenerate — the assertion "every vertex peeled" catches this.
4. Give the worst-case cost of one insertion and explain why it is $O(V)$ and not $O(V + E)$.
   **Solution.** REBALANCE is a BFS over out-arcs: it visits at most $|V|$ vertices and scans at most $5|V|$ arcs, so $O(V)$; the reversal walks a path of $\le |V| - 1$ arcs, each removal from an out-list of length $\le 6$ costing $O(1)$. Since $|E| \le 3|V| - 6$, $O(V + E) = O(V)$ anyway.

## In this implementation
`DynamicPlanarGraph` keeps one out-list per vertex; `add_edge` orients from the endpoint with the smaller current out-degree, `add_directed_edge` triggers `_rebalance` (BFS for a vertex of out-degree < 5, then path reversal) when a list reaches length 6, and `reorientation_count` reports the number of flipped arcs. `orient_planar_static` peels vertices of degree ≤ 5 from a stack and asserts that every vertex was peeled. The tests for `DynamicPlanarGraph` and `orient_planar_static` verify strict `max_out_degree() <= 5` and exact `has_edge` symmetry across incrementally built maximal planar triangulations and high-degree planar wheel hubs.
