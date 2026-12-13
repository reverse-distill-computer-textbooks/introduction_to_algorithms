# Johnson's Algorithm

## What it is
For **sparse** graphs, running Dijkstra from every vertex beats [Floyd–Warshall](#/floyd_warshall) — but Dijkstra needs non-negative weights. Johnson's algorithm removes negative weights by **reweighting** the graph so shortest paths are preserved, then runs Dijkstra `|V|` times.

**Problem.** Input: a directed graph $G = (V,E)$ with real (possibly negative) weights, as adjacency lists. Output: the $|V| \times |V|$ matrix $\delta(u,v)$, or a report that $G$ contains a negative-weight cycle.

## How it works
1. Add a new vertex `s` with 0-weight edges to every vertex and run [Bellman–Ford](#/bellman_ford) from `s`, giving potentials `h(v) = δ(s, v)`. A negative cycle makes the algorithm report failure.
2. Reweight each edge: `ŵ(u, v) = w(u, v) + h(u) − h(v)`. The triangle inequality guarantees `ŵ ≥ 0`.
3. Run [Dijkstra](#/dijkstra) from every `u` on `ŵ`.
4. Undo the reweighting: `δ(u, v) = δ̂(u, v) − h(u) + h(v)`.

**Why shortest paths are preserved** (Lemma 25.1): along any path the potentials telescope: `ŵ(p) = w(p) + h(v₀) − h(v_k)`, so the ordering of paths between fixed endpoints is unchanged; and cycles keep their weight.

```mermaid
flowchart LR
  G["G (negative edges)"] --> BF["Bellman–Ford from new source → h(v)"]
  BF --> RW["ŵ(u,v) = w + h(u) − h(v) ≥ 0"]
  RW --> D["Dijkstra × V"]
  D --> U["δ(u,v) = δ̂(u,v) − h(u) + h(v)"]
```

### Pseudocode
```text
JOHNSON(G, w):
  G' = G plus a new vertex s and edges (s, v) of weight 0 for all v ∈ V
  if BELLMAN-FORD(G', w, s) reports a negative cycle: return "negative cycle"
  for each v ∈ V: h(v) = δ(s, v)                   // from Bellman–Ford
  for each edge (u, v) ∈ E: ŵ(u, v) = w(u, v) + h(u) − h(v)
  for each u ∈ V:
      run DIJKSTRA(G, ŵ, u) to get δ̂(u, v) for all v
      for each v ∈ V: D[u][v] = δ̂(u, v) − h(u) + h(v)   (∞ stays ∞)
  return D
```

## Correctness
**1. Reweighting preserves shortest paths.** For any path $p = \langle v_0, \dots, v_k \rangle$,
$$\hat w(p) = \sum_{i=1}^{k} \big(w(v_{i-1},v_i) + h(v_{i-1}) - h(v_i)\big) = w(p) + h(v_0) - h(v_k).$$
The correction depends only on the endpoints, so among $v_0 \leadsto v_k$ paths the same ones are shortest, and $\delta(u,v) = \hat\delta(u,v) - h(u) + h(v)$. For a cycle ($v_0 = v_k$) $\hat w(c) = w(c)$, so negative cycles are neither created nor destroyed.

**2. The new weights are non-negative.** $h(v) = \delta(s,v)$ satisfies the triangle inequality $h(v) \le h(u) + w(u,v)$ for every edge, which rearranges to $\hat w(u,v) = w(u,v) + h(u) - h(v) \ge 0$. Since $s$ has an edge to every vertex, every $h(v)$ is finite (and $\le 0$).

**3. Negative cycles are detected.** $s$ reaches every vertex, so every negative cycle of $G$ is reachable from $s$ and Bellman–Ford reports it; $s$ has no incoming edges, so it creates no new cycles.

Any function $h$ with $h(v) \le h(u) + w(u,v)$ (a **feasible potential**) works; Bellman–Ford from the extra source is simply a way to find one — the same idea as solving [difference constraints](#/difference_constraints).

## Worked example
Vertices 1–4, edges `1→2 (4)`, `1→4 (7)`, `2→3 (−2)`, `3→1 (3)`, `3→4 (1)`, `4→2 (5)` (the graph of the [Floyd–Warshall](#/floyd_warshall) example).

**Potentials.** Bellman–Ford from $s$: $h = (0, 0, -2, -1)$ — e.g. $h(3) = h(2) - 2 = -2$, $h(4) = h(3) + 1 = -1$.

**Reweighting.**
```text
edge    w     ŵ = w + h(u) − h(v)
1→2     4     4 + 0 − 0    = 4
1→4     7     7 + 0 − (−1) = 8
2→3    −2    −2 + 0 − (−2) = 0
3→1     3     3 + (−2) − 0 = 1
3→4     1     1 + (−2) − (−1) = 0
4→2     5     5 + (−1) − 0 = 4
```
All $\hat w \ge 0$, and the tight edges (ŵ = 0) are exactly edges on shortest paths from $s$.

**Dijkstra from 1** on $\hat w$: $\hat\delta(1,2) = 4$, $\hat\delta(1,3) = 4 + 0 = 4$, $\hat\delta(1,4) = \min(8, 4 + 0) = 4$. Undo: $\delta(1,2) = 4 - 0 + 0 = 4$, $\delta(1,3) = 4 - 0 + (-2) = 2$, $\delta(1,4) = 4 - 0 + (-1) = 3$. The other three sources give the full matrix
```text
 0  4  2  3
 1  0 -2 -1
 3  6  0  1
 6  5  3  0
```
identical to the Floyd–Warshall result. ✓

## Complexity
O(VE lg V) with a binary heap: Bellman–Ford costs O(VE) and each of the V Dijkstra runs costs O(E lg V). With Fibonacci heaps each Dijkstra run is O(E + V lg V), giving `O(V² lg V + VE)`. Compare with Θ(V³) for Floyd–Warshall: better when `E = o(V²)`.

Reweighting is O(E) and undoing it O(V²); space O(V²) for the output plus O(V + E) for the graph. On dense graphs ($E = \Theta(V^2)$) the Fibonacci-heap bound is Θ(V³), the same as Floyd–Warshall, whose tiny constant usually wins in practice.

## When to use it
Large sparse networks with a few negative edges (e.g. cost-adjusted road/transport networks, arbitrage-free currency graphs).

The same potential trick lets [min-cost flow](#/min_cost_flow) use Dijkstra on residual graphs with negative reverse costs, and powers [Gabow's scaling algorithm](#/gabow_scaling).

## In this implementation
Potentials come from this repository's Bellman–Ford; random graphs with negative edges are compared with Floyd–Warshall, including negative-cycle detection.

In the Python mirror the extra source is vertex `n`, Bellman–Ford stops early when a round changes nothing, Dijkstra uses `heapq` with lazy deletion, unreachable pairs stay `INF = 1 << 60`, and `johnson(n, edges)` returns `None` on a negative cycle.

## Exam traps
* $\hat w(u,v) = w(u,v) + h(u) - h(v)$: get the sign right. With $h = \delta(s,\cdot)$ the triangle inequality gives $\ge 0$ only in this order.
* The extra source must have edges to *all* vertices, so every $h(v)$ is finite and every negative cycle is found.
* Undo the reweighting before reporting; $\hat\delta$ is not the answer.
* With no negative edges, skip Bellman–Ford: $h \equiv 0$ works.

## Practice problems
1. Compute $h$ and $\hat w$ for edges $1 \to 2\ (-1)$, $2 \to 3\ (-2)$, $1 \to 3\ (1)$.
   **Solution.** From the extra source: $h(1) = 0$, $h(2) = -1$, $h(3) = \min(0, -1-2, 0+1) = -3$. $\hat w(1,2) = -1 + 0 + 1 = 0$, $\hat w(2,3) = -2 - 1 + 3 = 0$, $\hat w(1,3) = 1 + 0 + 3 = 4$. Then $\delta(1,3) = \hat\delta(1,3) - h(1) + h(3) = 0 - 0 - 3 = -3$. ✓

2. Prove that if $\hat w(u,v) = 0$ then $(u,v)$ lies on a shortest path from the extra source $s$ to $v$.
   **Solution.** $\hat w(u,v) = 0$ means $h(v) = h(u) + w(u,v)$, i.e. $\delta(s,v) = \delta(s,u) + w(u,v)$; a shortest $s \leadsto u$ path followed by $(u,v)$ is therefore a shortest $s \leadsto v$ path.

3. For which graphs is Johnson asymptotically faster than Floyd–Warshall (with a Fibonacci heap)? With a binary heap?
   **Solution.** Fibonacci: $V^2 \lg V + VE = o(V^3)$ iff $E = o(V^2)$. Binary heap: $VE\lg V = o(V^3)$ iff $E = o(V^2 / \lg V)$.
