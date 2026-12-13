# Floyd-Warshall All-Pairs Shortest Paths

## What it is
Floyd–Warshall computes shortest paths between **all pairs** of vertices of a weighted directed graph (negative edges allowed, no negative cycles) with a three-line triple loop and a dynamic-programming argument.

**Problem statement.** Input: vertices $1,\dots,n$ and an $n \times n$ weight matrix $W$ with $w_{ii} = 0$, $w_{ij}$ = weight of edge $(i,j)$, and $w_{ij} = \infty$ if there is no edge. Output: the matrix $D = (\delta(i,j))$ of shortest-path weights and a **predecessor matrix** $\Pi$ from which every shortest path can be printed. Assumption: no negative-weight cycle (otherwise some $\delta(i,j) = -\infty$; the algorithm can *detect* this).

## How it works
Number the vertices `1…n`. Let `d_ij^(k)` be the weight of a shortest path from `i` to `j` whose *intermediate* vertices all lie in `{1,…,k}`. Either such a path avoids `k`, or it passes through `k` once and splits into two paths using only `{1,…,k−1}`:

`d_ij^(k) = min( d_ij^(k−1),  d_ik^(k−1) + d_kj^(k−1) )`.

Updating a single matrix in place is safe. The predecessor matrix `π_ij` records the last vertex before `j` on the best `i ⇝ j` path, so any path can be printed (`PRINT-ALL-PAIRS-SHORTEST-PATH`). A negative diagonal entry `d_ii < 0` reveals a negative-weight cycle.

```mermaid
flowchart LR
  i((i)) -- "d_ik^(k-1)" --> k((k))
  k -- "d_kj^(k-1)" --> j((j))
  i -. "d_ij^(k-1)" .-> j
```
**Transitive closure** (Warshall's variant) replaces `min,+` by `or,and`: `t_ij^(k) = t_ij^(k−1) ∨ (t_ik^(k−1) ∧ t_kj^(k−1))` — reachability between all pairs.

### The DP in full
* **Subproblem:** $d_{ij}^{(k)}$ for $0 \le k \le n$. "Intermediate" means every vertex of the path except its two endpoints.
* **Base case:** $d_{ij}^{(0)} = w_{ij}$ (no intermediates allowed: the direct edge or nothing).
* **Answer:** $\delta(i,j) = d_{ij}^{(n)}$, since every vertex may then be intermediate.
* **Why the recurrence is right.** Let $p$ be a shortest $i \leadsto j$ path with intermediates in $\{1..k\}$; without negative cycles we may take $p$ simple. If $k$ is not on $p$, all intermediates lie in $\{1..k-1\}$ and $w(p) = d_{ij}^{(k-1)}$. If $k$ is on $p$, it appears once, and $p = i \leadsto k \leadsto j$; both pieces are simple paths with intermediates in $\{1..k-1\}$ and, by optimal substructure, shortest such paths. So $w(p) = d_{ik}^{(k-1)} + d_{kj}^{(k-1)}$. The minimum of the two cases is the answer.
* **Predecessors.** $\pi_{ij}^{(0)} = \text{NIL}$ if $i=j$ or $w_{ij}=\infty$, else $i$. Then $\pi_{ij}^{(k)} = \pi_{ij}^{(k-1)}$ if $d_{ij}^{(k-1)} \le d_{ik}^{(k-1)} + d_{kj}^{(k-1)}$, else $\pi_{kj}^{(k-1)}$ (the last vertex before $j$ on the best $k \leadsto j$ path).

### Pseudocode
```text
FLOYD-WARSHALL(W, n):
  D = copy of W;  Π[i][j] = (i ≠ j and W[i][j] < ∞) ? i : NIL
  for k = 1 to n:                      // k MUST be the outermost loop
      for i = 1 to n:
          for j = 1 to n:
              if D[i][k] + D[k][j] < D[i][j]:
                  D[i][j] = D[i][k] + D[k][j]
                  Π[i][j] = Π[k][j]
  return D, Π

PRINT-PATH(Π, i, j):
  if i == j: print i
  elif Π[i][j] == NIL: print "no path"
  else: PRINT-PATH(Π, i, Π[i][j]); print j
```

**Why in-place is safe.** During round $k$ the entries in row $k$ and column $k$ do not change: $d_{ik}^{(k)} = \min(d_{ik}^{(k-1)}, d_{ik}^{(k-1)} + d_{kk}^{(k-1)}) = d_{ik}^{(k-1)}$ because $d_{kk}^{(k-1)} \ge 0$ when there is no negative cycle. So reading a partially updated matrix gives exactly the values the recurrence needs. This brings space down from Θ(n³) to Θ(n²).

**Negative cycles.** If a negative cycle exists, take a simple negative cycle $C$, let $k$ be its highest-numbered vertex and $i \ne k$ another vertex on it. Before round $k$, $d_{ik} \le w(C\text{'s } i \leadsto k \text{ part})$ and $d_{ki} \le w(C\text{'s } k \leadsto i \text{ part})$ (both parts have intermediates $< k$), so round $k$ sets $d_{ii} \le w(C) < 0$. Conversely $d_{ii} < 0$ is the weight of a closed walk, which must contain a negative cycle. Hence: **negative cycle ⇔ some $d_{ii} < 0$ at the end.**

## Worked example
Vertices 1–4, edges `1→2 (4)`, `1→4 (7)`, `2→3 (−2)`, `3→1 (3)`, `3→4 (1)`, `4→2 (5)`.

```text
D(0) = W            after k=1           after k=2           after k=3           after k=4 = D
  0  4  ∞  7         0  4  ∞  7          0  4  2  7          0  4  2  3          0  4  2  3
  ∞  0 -2  ∞         ∞  0 -2  ∞          ∞  0 -2  ∞          1  0 -2 -1          1  0 -2 -1
  3  ∞  0  1         3  7  0  1          3  7  0  1          3  7  0  1          3  6  0  1
  ∞  5  ∞  0         ∞  5  ∞  0          ∞  5  3  0          6  5  3  0          6  5  3  0
```
Some steps: k=1 gives $d_{32} = d_{31} + d_{12} = 3 + 4 = 7$. k=2 gives $d_{13} = 4 + (-2) = 2$ and $d_{43} = 5 - 2 = 3$. k=3 gives $d_{14} = 2 + 1 = 3 < 7$, $d_{21} = -2 + 3 = 1$, $d_{24} = -2 + 1 = -1$, $d_{41} = 3 + 3 = 6$. k=4 improves $d_{32}$ from 7 to $1 + 5 = 6$.

Final predecessor matrix (rows $i$, columns $j$):
```text
Π =  NIL  1    2    3
     3    NIL  2    3
     3    4    NIL  3
     3    4    2    NIL
```
Path 4 ⇝ 1: $\pi_{41} = 3$, $\pi_{43} = 2$, $\pi_{42} = 4$, so `4 → 2 → 3 → 1`, weight $5 - 2 + 3 = 6 = d_{41}$. ✓ Path 2 ⇝ 4: `2 → 3 → 4`, weight $-1$. ✓ All diagonal entries are 0, so there is no negative cycle.

## Complexity
Θ(V³) time, Θ(V²) space. Simple and fast for dense graphs; for sparse graphs [Johnson's algorithm](#/johnson) is asymptotically better.

The three loops run exactly $n^3$ constant-time iterations, independent of the number of edges. Printing one path takes time proportional to its number of edges. Compare: the matrix-squaring method ([APSP by matrix multiplication](#/apsp_matrix_mult)) takes Θ(V³ lg V); $V$ runs of [Bellman–Ford](#/bellman_ford) take O(V²E), which is Θ(V⁴) on dense graphs.

## When to use it
Routing tables, graph diameter/centrality, detecting negative cycles, transitive closure of relations (program analysis, access control).

The same loop works over any closed semiring (min-plus for distances, or-and for reachability, max-min for widest paths) — see [semiring paths](#/semiring_paths). Warshall's closure is the first step of the overlapping [minimum path cover](#/min_path_cover) reduction.

## In this implementation
Weights use `INF = i64::MAX/4` to avoid overflow; the predecessor matrix follows the book's rule. Figure 25.1's result matrix is a test, and results are compared with Dijkstra from every source.

The Python mirror uses `INF = 1 << 60` and skips a relaxation when either `d[i][k]` or `d[k][j]` is infinite, so $\infty + (\text{negative})$ never looks finite. `path(pi, i, j)` follows predecessors backwards and returns `None` if `j` is unreachable; `has_negative_cycle(d)` tests the diagonal; `transitive_closure(adj)` sets `t[i][i] = True` first (paths of zero edges count). Parallel edges keep the lightest weight in `matrix(n, edges)`.

## Exam traps
* **Loop order.** `k` must be outermost. With `k` innermost, $d_{ij}$ is finalised before the entries it depends on are correct. Example: path `1→4→3→2` with unit weights; computing row 1 with `k` innermost reaches $(i,j)=(1,2)$ while $d_{13}$ and $d_{42}$ are still ∞, so $d_{12}$ stays ∞ instead of 3.
* "Intermediate" vertices exclude the endpoints; $d^{(k)}$ restricts intermediates, not path length (that is the matrix-multiplication method's $L^{(m)}$).
* Implementations must not add ∞ to a negative number (∞ + (−5) looks finite with a large sentinel).
* Floyd–Warshall handles negative edges but returns garbage paths when a negative cycle exists; check the diagonal.
* For an undirected graph with a negative edge, the edge is a 2-edge negative cycle.

## Practice problems
1. In the worked example, add an edge `4→1` of weight 2. Which final entries change?
   **Solution.** Row 4 and anything routed through 4. $d_{41}$: direct 2 < 6, so 2. Then $d_{42} = \min(5, 2+4) = 5$, $d_{43} = \min(3, 2+2) = 3$. Other rows: $d_{21} = \min(1, d_{24} + 2) = \min(1, 1) = 1$; $d_{31} = \min(3, 1 + 2) = 3$; no other change. So only $d_{41}$ changes (6 → 2) and $\pi_{41}$ becomes 4.

2. Compute the transitive closure of the digraph on {1,2,3,4} with edges 1→2, 2→3, 3→1, 4→3.
   **Solution.** 1, 2, 3 form a cycle, so each reaches all of {1,2,3}; none of them reaches 4. Vertex 4 reaches 3 and hence 1 and 2. Rows (1 = reachable, with $t_{ii}=1$): `1110`, `1110`, `1110`, `1111`.

3. Modify Floyd–Warshall to compute, for every pair, the maximum over paths of the minimum edge capacity (the widest path).
   **Solution.** Replace $(\min, +)$ by $(\max, \min)$: initialise $c_{ij}$ = capacity of edge $(i,j)$ (0 if none, $+\infty$ on the diagonal) and update `c[i][j] = max(c[i][j], min(c[i][k], c[k][j]))`. Correctness is the same argument: a best path either avoids $k$ or splits at $k$ into two paths with smaller intermediates. Cycles never help a bottleneck, so no "negative cycle" issue arises.

