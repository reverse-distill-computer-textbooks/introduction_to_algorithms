# Graph Representations

## What it is
A graph `G = (V, E)` can be stored as **adjacency lists** (an array `Adj[u]` of the neighbours of each vertex) or as an **adjacency matrix** (a `|V| × |V|` array with `A[u][v] = 1` iff `(u, v) ∈ E`).

**Conventions used throughout the graph chapters.** Vertices are numbered $0..|V|-1$ (or $1..|V|$); running times are written in terms of $V = |V|$ and $E = |E|$, and "Θ(V + E)" means linear in the size of the adjacency-list input. A graph is **sparse** when $E$ is much less than $V^2$ (e.g. $E = O(V)$) and **dense** when $E$ is close to $V^2$. In a **directed** graph $(u,v)$ is an ordered pair; in an **undirected** graph $\{u,v\}$ is unordered and appears in both $Adj[u]$ and $Adj[v]$. Degree facts:
* directed: $\sum_u |Adj[u]| = \sum_u \text{out}(u) = \sum_u \text{in}(u) = E$;
* undirected: $\sum_u |Adj[u]| = \sum_u \deg(u) = 2E$ (handshake lemma), so the number of odd-degree vertices is even.

**Weighted graphs** store $w(u,v)$ alongside $v$ in $Adj[u]$, or in the matrix entry $A[u][v]$ (with $\infty$ or NIL for "no edge" and usually 0 on the diagonal). **Vertex and edge attributes** (colours, distances, predecessors, flows) live in arrays indexed by vertex or edge id.

## How it works
| | Adjacency list | Adjacency matrix |
|---|---|---|
| Space | Θ(V + E) | Θ(V²) |
| Is `(u,v)` an edge? | O(deg u) | O(1) |
| List neighbours of `u` | Θ(deg u) | Θ(V) |
| Best for | sparse graphs | dense graphs, many edge queries |

Exercises of Section 22.1 give small algorithms on the two representations:
* **Transpose** `Gᵀ` (reverse every edge) in Θ(V+E) with lists — a step in [strongly connected components](#/strongly_connected_components).
* **Square** `G²` (edge if a path of ≤ 2 edges exists).
* **Universal sink**: a vertex with in-degree `|V|−1` and out-degree 0 can be found by probing only `O(V)` matrix entries: at probe `(i, j)`, an edge `i → j` rules out `i` as a sink; no edge rules out `j` as a universal sink; one pointer advances each step.

```mermaid
flowchart LR
  A((0)) --> B((1))
  A --> D((3))
  B --> E((4))
  D --> B
  E --> D
  C((2)) --> E
  C --> F((5))
  F --> F
```

### More operations and their costs
| Operation | Lists | Matrix |
|---|---|---|
| out-degree of every vertex | Θ(V + E) | Θ(V²) |
| in-degree of every vertex | Θ(V + E) (one pass, count heads) | Θ(V²) |
| transpose $G^T$ | Θ(V + E) | Θ(V²) (transpose the matrix) |
| square $G^2$ | O(VE) (for each $u$, scan neighbours of neighbours) | Θ(V³) by boolean matrix product, or faster with fast matrix multiplication |
| add an edge | O(1) | O(1) |
| delete an edge | O(deg u) | O(1) |

Other representations: an **edge list** (array of pairs; what Kruskal sorts), and the **incidence matrix** $B$ ($V \times E$, for a digraph $b_{ve} = -1$ if $e$ leaves $v$, $+1$ if it enters, 0 otherwise); for a digraph without self-loops $BB^T$ has the degrees on the diagonal and $-$(number of edges between $u$ and $v$, either direction) off the diagonal.

### Pseudocode
```text
TRANSPOSE(Adj):                         SQUARE(Adj):
  T[v] = [] for all v                     for each u:
  for each u:                                 mark = all false
      for each v in Adj[u]:                   for each v in Adj[u]:
          append u to T[v]                        mark[v] = true
  return T                                        for each x in Adj[v]: mark[x] = true
                                              Adj2[u] = all x with mark[x]
UNIVERSAL-SINK(A, n):                     return Adj2
  i = j = 1
  while i ≤ n and j ≤ n:
      if A[i][j] == 1: i = i + 1        // i has an out-edge: not a sink
      else:            j = j + 1        // no edge i→j: j (≠ i) is not a universal sink
  if i > n: return NIL
  check row i is all 0 and column i is all 1 except A[i][i]; return i or NIL
```

**Why the sink search is correct.** Invariant: no vertex with index $< i$ is a universal sink (each was abandoned because it has an out-edge), and no vertex $j' < j$ other than $i$ is one (each was abandoned because some row had a 0 in its column). Each probe increases $i + j$, which is at most $2n+1$, so at most $2n$ probes; plus $2n$ for verification: **O(V)** even though the matrix has $V^2$ entries. If a universal sink $k$ exists, $i$ can never pass $k$ (row $k$ is all 0), so the loop ends with $j > n$ and $i = k$.

## Worked example
The diagram's graph as lists: `Adj = [[1,3],[4],[4,5],[1],[3],[5]]` ($E = 8$, vertex 5 has a self-loop). Matrix rows 0–5: `010100, 000010, 000011, 010000, 000100, 000001`.
* out-degrees `[2,1,2,1,1,1]` (sum 8), in-degrees `[0,2,0,2,2,2]` (sum 8). ✓
* $G^T$ = `[[], [0,3], [], [0,4], [1,2], [2,5]]`: every edge $(u,v)$ becomes $(v,u)$.
* $G^2$ = `[[1,3,4], [3,4], [3,4,5], [1,4], [1,3], [5]]`. For vertex 0: neighbours 1, 3; their neighbours 4 and 1; union $\{1,3,4\}$.

Universal-sink trace on the 4-vertex matrix with rows `0110, 0010, 0000, 1010`:
```text
probe (0,0)=0 → j=1    (0,1)=1 → i=1    (1,1)=0 → j=2
probe (1,2)=1 → i=2    (2,2)=0 → j=3    (2,3)=0 → j=4: stop, candidate i=2
verify: row 2 is 0000, column 2 has 1s in rows 0, 1, 3  ⇒  vertex 2 is the universal sink
```
Six probes found the candidate; verification costs $2n$ more.

## Complexity
See the table; building either representation from an edge list takes Θ(V + E) (lists) or Θ(V² + E) (matrix).

A matrix needs $V^2$ entries even for an empty graph (one bit each suffices for an unweighted graph; an undirected matrix is symmetric, so storing the upper triangle halves the space). A list needs one array slot per vertex and one node per edge (two per undirected edge).

## When to use it
Lists for almost every traversal algorithm in this chapter ([BFS](#/breadth_first_search), [DFS](#/depth_first_search), [Dijkstra](#/dijkstra)); matrices for [Floyd–Warshall](#/floyd_warshall) and dense-graph flows.

Rule of thumb: if the algorithm's work is "for each vertex, for each neighbour", lists give Θ(V + E) while a matrix forces Θ(V²); if it needs fast "is $(u,v)$ an edge?" queries or matrix algebra ([APSP by matrix multiplication](#/apsp_matrix_mult), [transitive closure](#/dynamic_transitive_closure)), use a matrix.

## In this implementation
`AdjList = Vec<Vec<usize>>`, `AdjMatrix = Vec<Vec<bool>>`; conversions, `transpose`, `square`, `universal_sink`, `degrees`.

In the Python mirror `square` marks vertices reachable by paths of one or two edges (a vertex appears in its own row only if it lies on a cycle of length 1 or 2), `universal_sink` returns `None` when the candidate fails verification, and `degrees` returns `(in-degrees, out-degrees)`.

## Exam traps
* Undirected adjacency lists hold $2E$ entries, not $E$.
* "Θ(V + E)" is not the same as "Θ(E)": isolated vertices still cost time.
* Using a matrix turns BFS/DFS into Θ(V²) even for very sparse graphs.
* In-degrees with lists need a full Θ(V + E) pass; there is no O(1) in-degree without extra storage.
* The universal-sink trick needs only O(V) probes because each probe eliminates one vertex; a general "is there a sink (out-degree 0)?" query still takes Θ(V²) on a matrix in the worst case.

## Practice problems
1. An undirected graph has 12 vertices and degrees summing to 40. How many edges does it have, and how much memory (entries) do its adjacency lists and its adjacency matrix use?
   **Solution.** $E = 40/2 = 20$. Lists: 12 heads plus 40 list nodes. Matrix: $12^2 = 144$ entries regardless of $E$.

2. A road network has $V = 10^6$ intersections and $E = 3 \times 10^6$ directed road segments. Compare the memory of the two representations and the cost of one BFS on each.
   **Solution.** Matrix: $V^2 = 10^{12}$ entries — even at one bit each that is $1.25 \times 10^{11}$ bytes (125 GB). Lists: $10^6$ heads plus $3 \times 10^6$ entries, a few tens of megabytes. BFS costs Θ(V + E) = about $4 \times 10^6$ steps with lists but Θ(V²) = $10^{12}$ with the matrix, because each dequeued vertex scans a full row.

3. An undirected graph has adjacency lists `0:[1,2]`, `1:[0,2,3]`, `2:[0,1]`, `3:[1]`. Give its matrix, degrees and number of edges.
   **Solution.** Rows `0110`, `1011`, `1100`, `0100` (symmetric, zero diagonal). Degrees $(2,3,2,1)$, sum 8, so $E = 8/2 = 4$: the edges $\{0,1\}, \{0,2\}, \{1,2\}, \{1,3\}$. The odd-degree vertices are 1 and 3 — an even number, as the handshake lemma requires.

4. A sparse graph must answer many "is $(u,v)$ an edge?" queries, but a $V^2$ matrix is too large. What can you do?
   **Solution.** (Companion material.) Keep each adjacency list sorted and binary-search it: $O(\lg \deg u)$ per query after $O(E \lg V)$ preprocessing, still Θ(V + E) space. Or store all edges in a hash table keyed by the pair $(u,v)$: expected $O(1)$ per query with $O(E)$ space.
