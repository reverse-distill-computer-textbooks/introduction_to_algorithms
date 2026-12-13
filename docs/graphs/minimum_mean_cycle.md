# Minimum Mean-Weight Cycle (Karp)

## What it is
Given a directed weighted graph, the **mean weight** of a cycle is its total weight divided by its number of edges. Problem 24-5 develops **Karp's algorithm** (1978) for the minimum mean-weight cycle `μ*` in `O(VE)` time. The value `μ*` is the largest `λ` for which re-weighting every edge by `−λ` leaves no negative cycle, so it quantifies "how close" the graph is to having one.

**Definitions.** For a cycle $c = \langle e_1, \dots, e_k \rangle$, $\mu(c) = \frac{1}{k}\sum_{i} w(e_i)$, and $\mu^* = \min_c \mu(c)$ over all directed cycles (undefined for a DAG). Since a non-simple closed walk splits into simple cycles and its mean is a weighted average of their means, the minimum is always attained by a **simple** cycle. Relation to negative cycles: $G$ has a negative cycle iff $\mu^* < 0$; subtracting $\lambda$ from every weight lowers every cycle mean by exactly $\lambda$.

## How it works
Let `δ_k(v)` be the minimum weight of a walk with **exactly `k` edges** ending at `v`, starting anywhere (a virtual source with free edges to all vertices). Karp's theorem:

`μ* = min_{v} max_{0≤k≤n−1} ( δ_n(v) − δ_k(v) ) / (n − k)`,

over vertices with `δ_n(v) < ∞`. The proof shifts all weights by `μ*` so the minimum mean is 0, then shows that for some vertex `v` on a zero-weight cycle `δ_n(v) = δ_k(v)` for all `k` in a certain range.

```mermaid
flowchart LR
  a((0)) -- 1 --> b((1)) -- 2 --> c((2)) -- 3 --> a
  b -- "-1" --> d((3)) -- 0 --> b
```
(The cycle `1 → 3 → 1` has mean −½, beating the triangle's mean 2.)

### Pseudocode
```text
KARP-MIN-MEAN-CYCLE(G, w):                 // n = |V|
  for each v: D[0][v] = 0                  // a walk of 0 edges may start anywhere
  for k = 1 to n:
      for each v: D[k][v] = ∞
      for each edge (u, v):                 // Bellman–Ford-like layer: exactly k edges
          D[k][v] = min(D[k][v], D[k−1][u] + w(u, v))
  μ = ∞
  for each v with D[n][v] < ∞:
      μ = min(μ, max over k in 0..n−1 with D[k][v] < ∞ of (D[n][v] − D[k][v]) / (n − k))
  return μ                                  // ∞ (NIL) iff G is acyclic
```
The recurrence $\delta_k(v) = \min_{(u,v)\in E} (\delta_{k-1}(u) + w(u,v))$ is a dynamic program over walk length; unlike Bellman–Ford it keeps every layer, because the formula needs all of them.

## Correctness
**Step 1: the formula moves exactly with a shift.** Replace every weight by $w - t$. A walk with $k$ edges loses $kt$, so $\delta_k(v)$ becomes $\delta_k(v) - kt$ and each ratio $\frac{\delta_n(v) - \delta_k(v)}{n-k}$ drops by exactly $t$. Every cycle mean also drops by $t$. So it suffices to prove the theorem when $\mu^* = 0$ (shift by $t = \mu^*$).

**Step 2: if $\mu^* = 0$, every vertex's max is $\ge 0$.** There is no negative cycle, so shortest walks from the virtual source can be taken simple, with at most $n - 1$ edges: $\delta(v) = \min_{0 \le k \le n-1} \delta_k(v)$. For the $k$ attaining that minimum, $\delta_n(v) - \delta_k(v) \ge \delta(v) - \delta(v) = 0$, so the max over $k$ is $\ge 0$.

**Step 3: if $\mu^* = 0$, some vertex has max exactly 0.** Let $C$ be a cycle of weight 0 and $u$ a vertex on it. Take a shortest (simple) walk to $u$, with $j \le n-1$ edges, and continue along $C$ for $n - j$ more edges, ending at some $v$ on $C$. Going around $C$ from $u$ to $v$ and then from $v$ back to $u$ has weight 0, and $\delta(u) \le \delta(v) + w(C_{v\to u})$, hence $\delta(u) + w(C_{u \to v}) \le \delta(v)$. So this $n$-edge walk has weight $\le \delta(v)$, giving $\delta_n(v) = \delta(v) = \min_k \delta_k(v)$, and every ratio for $v$ is $\le 0$. Its max is therefore 0.

Steps 2 and 3 give $\min_v \max_k (\cdot) = 0 = \mu^*$, and Step 1 extends this to every graph. If $G$ is acyclic, $\delta_n(v) = \infty$ for all $v$ (no walk has $n$ edges) and the algorithm reports no cycle.

## Worked example
Edges `0→1 (2)`, `1→0 (4)`, `1→2 (1)`, `2→1 (−1)`; $n = 3$. Cycles: $0,1,0$ with mean $(2+4)/2 = 3$ and $1,2,1$ with mean $(1-1)/2 = 0$, so $\mu^* = 0$.

```text
k   δ_k(0)  δ_k(1)  δ_k(2)      e.g. δ_1(1) = min(0+2, 0−1) = −1
0     0       0       0              δ_2(1) = min(δ_1(0)+2, δ_1(2)−1) = min(6, 0) = 0
1     4      −1       1              δ_3(0) = δ_2(1) + 4 = 4
2     3       0       0
3     4      −1       1

ratios (δ_3(v) − δ_k(v)) / (3 − k) for k = 0, 1, 2      max
v = 0:   4/3,     0,    1                                4/3
v = 1:  −1/3,     0,   −1                                0
v = 2:   1/3,     0,    1                                1
```
$\min(4/3, 0, 1) = 0 = \mu^*$. ✓ The minimising vertex 1 lies on the optimal cycle, as Step 3 predicts.

## Complexity
`O(V E)` time and `O(V²)` space for the `δ` table.

There are $n$ layers, each relaxing all $E$ edges ($O(VE)$, plus $O(V^2)$ to initialise the table); the final evaluation is $O(V^2)$. Exact rational arithmetic is possible because all numerators and denominators are integers when weights are.

## When to use it
Performance analysis of discrete-event systems (the iteration bound of a data-flow graph — the lower bound on clock period for a *synchronous circuit* with registers on edges), minimum cost-to-time ratio cycles, parametric shortest paths.

Other uses: choosing the cycle to cancel in **minimum-mean cycle cancelling** for [min-cost flow](#/min_cost_flow), and measuring how far a graph is from having a negative cycle ([Bellman–Ford](#/bellman_ford), [arbitrage](#/arbitrage)). An alternative approach is binary search on $\lambda$ with a negative-cycle test on $w - \lambda$, costing $O(VE)$ per probe.

## In this implementation
`min_mean_cycle` returns `None` for acyclic graphs. Random small graphs are checked against explicit enumeration of simple cycles.

The Python mirror stores the full $(n+1) \times n$ table `d`, uses a large integer `INF` for "no walk", skips ratios whose $\delta_k(v)$ is infinite, and returns the answer as a float.

## Exam traps
* $\delta_k(v)$ is over walks with **exactly** $k$ edges (not at most $k$); walks may repeat vertices.
* The inner operation is **max** over $k$, the outer is **min** over $v$ — swapping them gives a wrong value.
* $k$ ranges over $0..n-1$ and only over finite $\delta_k(v)$; vertices with $\delta_n(v) = \infty$ are skipped.
* The minimum mean is attained by a simple cycle, but the algorithm never enumerates cycles (there can be exponentially many).
* Minimum mean cycle is not the minimum *total* weight cycle (finding that, without negative cycles, is a different problem).

## Practice problems
1. Find $\mu^*$ for edges `0→1 (3)`, `1→2 (3)`, `2→0 (3)`, `0→2 (7)`, `2→1 (1)`.
   **Solution.** Simple cycles: $0,1,2,0$ with mean $9/3 = 3$; $1,2,1$ with mean $(3+1)/2 = 2$; $0,2,0$ with mean $(7+3)/2 = 5$. So $\mu^* = 2$, matching the implementation.

2. Show that $\mu^* \ge 0$ iff the graph has no negative-weight cycle, and that $G$ with weights $w - \mu^*$ has a zero-weight cycle but no negative cycle.
   **Solution.** A cycle has negative weight iff its mean is negative, so "no negative cycle" ⇔ every mean $\ge 0$ ⇔ $\mu^* \ge 0$. Subtracting $\mu^*$ lowers every mean by $\mu^*$, so the new minimum mean is 0: no cycle has negative mean (hence no negative weight) and the minimising cycle has mean 0, hence weight 0.

3. Why can the minimum mean always be achieved by a simple cycle?
   **Solution.** A closed walk of $k$ edges and weight $W$ decomposes into simple cycles $c_1..c_r$ with lengths $k_i$ summing to $k$ and weights $W_i$ summing to $W$. Then $W/k = \sum_i (k_i/k)(W_i/k_i)$ is a weighted average of the cycle means, so at least one simple cycle has mean $\le W/k$.

4. What does Karp's algorithm return on the DAG `0→1 (5)`, `1→2 (5)`, and why?
   **Solution.** There is no walk with $n = 3$ edges, so $\delta_3(v) = \infty$ for every $v$, every vertex is skipped and the result is `None` (no cycle). In general $\delta_n(v) < \infty$ requires a walk of $n$ edges, which must repeat a vertex, i.e. contain a cycle.
