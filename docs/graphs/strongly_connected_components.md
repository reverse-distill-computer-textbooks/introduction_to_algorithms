# Strongly Connected Components

## What it is
A **strongly connected component (SCC)** of a directed graph is a maximal set of vertices in which every vertex is reachable from every other. Collapsing each SCC to one vertex gives the **component graph**, which is always a DAG.

**Definitions.** In a directed graph $G = (V, E)$ write $u \rightsquigarrow v$ if there is a path from $u$ to $v$. "$u \rightsquigarrow v$ and $v \rightsquigarrow u$" is an equivalence relation (reflexive via the empty path, symmetric by definition, transitive by joining paths); its classes are the SCCs. The **component graph** $G^{SCC}$ has one vertex per SCC and an edge $C \to C'$ whenever some edge of $G$ goes from $C$ to $C' \ne C$. The **transpose** $G^T$ has every edge reversed. For a set $C$ write $d(C) = \min_{u \in C} d[u]$ and $f(C) = \max_{u \in C} f[u]$ for DFS discovery/finish times.

**Learning outcomes:** run Kosaraju's two passes by hand; prove the finish-time lemma and the algorithm; explain why $G^{SCC}$ is a DAG; outline Tarjan's low-link method; use SCCs in applications.

## How it works
**Kosaraju–Sharir (the book's algorithm):**
1. Run [DFS](#/depth_first_search) on `G`, recording finish times.
2. Compute the transpose `Gᵀ` (same SCCs, edges reversed).
3. Run DFS on `Gᵀ`, taking start vertices in **decreasing** finish time from step 1. Each tree of this second forest is exactly one SCC.

Why it works (Lemma 22.14): for adjacent components `C → C'`, `f(C) > f(C')`, where `f` is the latest finish time in the component. So the vertex with the largest finish time lies in a source component of the condensation; in `Gᵀ` that component has no edges leaving it, so its DFS tree cannot escape.

**Tarjan's algorithm** finds the SCCs in one pass using low-link values and a stack.

```mermaid
flowchart LR
  subgraph C1["{a,b,e}"]
    a --> b --> e --> a
  end
  subgraph C2["{c,d}"]
    c <--> d
  end
  subgraph C3["{f,g}"]
    f <--> g
  end
  C1 --> C2 --> C3
  d --> h(("{h}"))
```

### Pseudocode
```text
SCC(G)
  DFS(G), appending each vertex to list L when it finishes      // L ends in increasing f
  build G^T
  mark all vertices unvisited
  for u in reverse(L)                                            // decreasing f
      if u unvisited:
          C = all unvisited vertices reachable from u in G^T     // any search
          output C

TARJAN(G)                       // one DFS; index[u] = discovery order
  for each unvisited u: VISIT(u)
VISIT(u)
  index[u] = low[u] = next++;  push u on S;  onS[u] = TRUE
  for each v in Adj[u]
      if v unvisited:  VISIT(v);  low[u] = min(low[u], low[v])
      elif onS[v]:     low[u] = min(low[u], index[v])
  if low[u] = index[u]:          // u is the root (first-discovered vertex) of its SCC
      pop S down to and including u; output those vertices as one SCC
```

## Correctness
**$G^{SCC}$ is a DAG.** If $C \to C'$ and $C' \to C$ (via other SCCs or directly), then every vertex of $C$ reaches every vertex of $C'$ and back, so $C \cup C'$ would lie in one SCC.

**Finish-time lemma.** If $C \ne C'$ are SCCs and some edge goes from $C$ to $C'$, then $f(C) > f(C')$.
* *Case $d(C) < d(C')$:* let $x$ be the first vertex of $C$ discovered. At time $d[x]$ all of $C \cup C'$ is white and reachable from $x$ along white paths, so by the white-path theorem ([DFS](#/depth_first_search)) all of it becomes a descendant of $x$ and finishes before $x$: $f(C) = f[x] > f(C')$.
* *Case $d(C') < d(C)$:* let $y$ be the first vertex of $C'$ discovered. All of $C'$ becomes a descendant of $y$ and finishes by $f[y]$. No vertex of $C$ is reachable from $C'$ (that would make a cycle in the DAG $G^{SCC}$), so $C$ is still all white at $f[y]$: $f(C) > f[y] = f(C')$.

**Second pass.** In $G^T$ the SCCs are the same and the edges between them are reversed, so by the lemma every edge of $G^T$ that leaves an SCC $C$ goes to a component with a **larger** $f$. Induct on the trees of the second DFS: the root $u$ taken in decreasing $f$ order has the largest finish time among unvisited vertices, so its component $C$ has $f(C) = f[u]$ larger than every unvisited component. Edges of $G^T$ leaving $C$ lead only to components with larger $f$ — already visited. So the search from $u$ visits exactly $C$.

**Tarjan (sketch).** $low[u]$ is the smallest index reachable from $u$'s DFS subtree using tree edges plus at most one edge to a vertex still on the stack. The first-discovered vertex $r$ of an SCC has $low[r] = index[r]$ (nothing in its SCC is older, and older vertices on the stack would be in the same SCC); every other vertex of the SCC reaches $r$, so its low is smaller than its index. The stack holds, above $r$, exactly the vertices of $r$'s SCC when $r$ finishes. Tarjan outputs SCCs in **reverse topological order** of $G^{SCC}$ (sinks first); Kosaraju outputs them in topological order.

## Worked example
Vertices 0–6, adjacency lists (in this order): `0:[1]`, `1:[2,3]`, `2:[0,6]`, `3:[4]`, `4:[3,5]`, `5:[6]`, `6:[5]`.

First DFS (from 0, then any unvisited vertex in numeric order), discovery/finish:

| vertex | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| d / f | 1/14 | 2/13 | 3/8 | 9/12 | 10/11 | 5/6 | 4/7 |

The DFS goes 0 → 1 → 2 → (0 is grey) → 6 → 5 → back up to 1 → 3 → 4. Decreasing finish order: **0, 1, 3, 4, 2, 6, 5**.

Second pass on $G^T$ (edges reversed: `0:[2]`, `1:[0]`, `2:[1]`, `3:[1,4]`, `4:[3]`, `5:[4,6]`, `6:[2,5]`):
* from 0: reach 2, then 1 → SCC **{0, 1, 2}**;
* 1 visited; from 3: 1 is visited, reach 4 → SCC **{3, 4}**;
* 4, 2 visited; from 6: 2 is visited, reach 5 → SCC **{5, 6}**.

Check the lemma: $f(\{0,1,2\}) = 14 > f(\{3,4\}) = 12 > f(\{5,6\}) = 7$, and the component edges are $\{0,1,2\} \to \{3,4\}$ (edge 1→3), $\{3,4\} \to \{5,6\}$ (4→5), $\{0,1,2\} \to \{5,6\}$ (2→6) — all from larger to smaller $f$ ✓. Tarjan on the same lists outputs {5,6}, {3,4}, {0,1,2}.

## Complexity
Θ(V + E) for either algorithm.

**Derivation.** Kosaraju: two DFS passes at $\Theta(V + E)$ each plus building $G^T$ in $\Theta(V + E)$ with adjacency lists (with an adjacency matrix, $\Theta(V^2)$). Tarjan: one DFS; each vertex is pushed and popped once and each edge examined once. Space $\Theta(V + E)$ for $G^T$ (Kosaraju) or $\Theta(V)$ extra (Tarjan).

## When to use it
Dependency analysis (module cycles), 2-SAT, compiler data-flow analysis, web-graph structure (the "bow-tie"), model checking, and simplifying a graph before computing reachability.

Example: [2-SAT](#/two_cnf_sat) is satisfiable iff no variable lies in the same SCC as its negation in the implication graph.

## Exam traps
* Running the second DFS on $G$ (not $G^T$) in decreasing finish order: from the vertex with the largest $f$ (in a *source* component) you can reach everything downstream.
* Using the vertex with the **smallest** finish time as if it lay in a sink component — false (problem 2).
* Comparing finish times of single vertices instead of $f(C) = \max$ over the component; the lemma is about components.
* Forgetting that every vertex is its own SCC in a DAG, so a DAG with $V$ vertices has $V$ SCCs.

## Practice problems
1. In the worked example, add the edge 5 → 0. What are the SCCs now?
   **Solution.** 5 → 0 → 1 → 3 → 4 → 5 is a cycle and 6 ↔ 5, so 0 reaches everything and everything reaches 0 (via 5 → 0). One SCC containing all 7 vertices.
2. Graph $a \to b$, $b \to a$, $a \to c$; DFS starts at $a$ and visits $b$ before $c$. Which vertex finishes first, and which component is it in?
   **Solution.** $d[a] = 1$, $d[b] = 2$, $f[b] = 3$, $d[c] = 4$, $f[c] = 5$, $f[a] = 6$. $b$ finishes first, but it lies in the **source** component $\{a, b\}$, not the sink $\{c\}$. Only the *largest* finish time carries guaranteed information.
3. Prove that adding one edge to a directed graph can merge many SCCs but never splits one.
   **Solution.** Adding an edge only adds paths, so mutual reachability is preserved — no SCC splits. It can merge every SCC on a path of $G^{SCC}$ from $C'$ back to $C$ when the new edge goes from $C$ to $C'$; problem 1 merges three at once.
4. A strongly connected graph is wanted from the worked example with as few new edges as possible. How many are needed?
   **Solution.** $G^{SCC}$ is $\{0,1,2\} \to \{3,4\} \to \{5,6\}$ plus a shortcut; it has one source and one sink. One edge from the sink to the source (e.g. 5 → 0, problem 1) suffices, and at least one is needed because the graph is not yet strongly connected.

## In this implementation
`strongly_connected_components` (Kosaraju using the DFS and transpose modules), `tarjan`, and `component_graph`; random digraphs are checked against the mutual-reachability definition and the condensation is verified to be acyclic. Both DFS passes are iterative (explicit stacks), the second pass uses a plain stack search on the transpose, components are returned with sorted vertex lists (Kosaraju's in topological order, Tarjan's sinks first), and `component_graph` builds $G^{SCC}$ without duplicate edges.
