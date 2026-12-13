# Minimum-Cost Flow

## What it is
In the **minimum-cost flow** problem every edge has a capacity *and* a cost per unit of flow; we must send a prescribed amount `d` of flow from source to sink at the least total cost. It generalises [maximum flow](#/ford_fulkerson), [shortest paths](#/dijkstra) (send one unit) and the [assignment problem](#/hungarian), and it is one of the standard LP formulations of Section 29.2 (solved there with the [simplex method](#/simplex), see [LP formulations](#/lp_formulations)).

**Formal statement.** Directed $G=(V,E)$, capacities $c(u,v) \ge 0$, costs $a(u,v)$, source $s$, sink $t$, demand $d$. Find a flow $f$ (capacity constraints and conservation at $V - \{s,t\}$) with $|f| = d$ minimising $\sum_{(u,v)\in E} a(u,v)\, f(u,v)$. As an LP: minimise $\sum a_{uv} f_{uv}$ subject to $0 \le f_{uv} \le c_{uv}$, $\sum_v f_{vu} - \sum_v f_{uv} = 0$ for internal $u$, and $\sum_v f_{sv} - \sum_v f_{vs} = d$. If $d$ exceeds the maximum flow value the problem is infeasible.

## How it works
**Successive shortest paths.** Maintain a flow and its *residual graph*: a forward edge keeps residual capacity `c − f` with cost `+a`, and each unit of flow creates a reverse residual edge of cost `−a` (cancelling flow *saves* its cost). Repeat until `d` units are sent: find a **cheapest path** from `s` to `t` in the residual graph ([Bellman–Ford](#/bellman_ford) because of the negative reverse costs, or Dijkstra with potentials after reweighting as in [Johnson](#/johnson)) and push as much flow as its bottleneck allows.

**Correctness.** A flow of value `k` is minimum-cost iff the residual graph has **no negative-cost cycle** (optimality criterion). Augmenting along a shortest path preserves this invariant, so after `d` augmentation units the flow is optimal; path costs are non-decreasing.

```mermaid
flowchart LR
  S((s)) -- "cap 2, cost 1" --> A((a)) -- "cap 1, cost 5" --> T((t))
  S -- "cap 1, cost 4" --> B((b)) -- "cap 2, cost 1" --> T
  A -- "cap 1, cost 1" --> B
```

### Pseudocode
```text
SUCCESSIVE-SHORTEST-PATHS(G, c, a, s, t, d):     // assumes no negative-cost cycle in G
  f = 0;  sent = 0;  total = 0
  while sent < d:
      compute cheapest-path distances dist[] from s in G_f   // residual costs: +a forward, −a backward
      if t unreachable: return "infeasible" (max flow < d)
      p = a cheapest s ⇝ t path;  b = min(min residual capacity on p, d − sent)
      push b units along p;  sent += b;  total += b · dist[t]
  return f, total
```

## Why it is correct
**Optimality criterion.** A feasible flow $f$ of value $k$ has minimum cost among value-$k$ flows **iff** $G_f$ has no negative-cost cycle.
* (⇒) Pushing $\varepsilon > 0$ around a negative residual cycle keeps the value $k$ and lowers the cost.
* (⇐) Let $f'$ be any flow of value $k$. The difference $f' - f$, read in $G_f$ (positive differences on forward residual edges, negative ones on backward edges), is a circulation, which decomposes into cycles of $G_f$. Its cost $\text{cost}(f') - \text{cost}(f)$ is the sum of the cycle costs, each $\ge 0$.

**Augmenting along a cheapest path keeps the criterion.** Use potentials $\pi(v) = \text{dist}(s, v)$ in $G_f$ (finite on reachable vertices). The **reduced costs** $a^\pi(u,v) = a(u,v) + \pi(u) - \pi(v)$ are $\ge 0$ on every residual edge (triangle inequality) and $= 0$ on every edge of a cheapest path. Pushing flow along such a path only creates reverse edges, whose reduced cost is $-0 = 0$. So after the augmentation all residual reduced costs are still $\ge 0$, and since a cycle's reduced cost equals its real cost, there is still no negative cycle.

**Consequences.** Path costs $\text{dist}(s,t)$ never decrease from one augmentation to the next (marginal cost of extra flow is non-decreasing: cost as a function of $d$ is convex and piecewise linear). With integer capacities the flow stays integral. Dijkstra can replace Bellman–Ford from the second round on, run on reduced costs $a^\pi$ with $\pi$ updated to the new distances after each round — the same reweighting as [Johnson's algorithm](#/johnson).

## Worked example
The network in the diagram with $d = 3$:

```text
#  cheapest residual path   cost per unit   units   flow   total cost
1  s → a → b → t            1 + 1 + 1 = 3     1       1        3
2  s → b → t                4 + 1     = 5     1       2        8
3  s → a → t                1 + 5     = 6     1       3       14
```
Path costs 3 ≤ 5 ≤ 6 are non-decreasing, as the theory predicts. Final flow: $s\!\to\!a = 2$, $a\!\to\!t = 1$, $a\!\to\!b = 1$, $s\!\to\!b = 1$, $b\!\to\!t = 2$; cost $2\cdot1 + 1\cdot5 + 1\cdot1 + 1\cdot4 + 2\cdot1 = 14$. Enumerating every integral flow of value 3 confirms 14 is optimal. For $d = 1$ and $d = 2$ the minimum costs are 3 and 8.

**Cancelling via a reverse edge.** Network `s→a (1, 1)`, `s→b (1, 3)`, `a→b (1, 1)`, `a→t (1, 3)`, `b→t (1, 1)` (capacity, cost), $d = 2$. Round 1: $s \to a \to b \to t$ costs 3. Round 2: the only remaining path is $s \to b \to a \to t$, using the reverse of $a \to b$ at cost $-1$: $3 - 1 + 3 = 5$. Total $8$, and the final flow has $f(a,b) = 0$ — the first decision was undone, giving the same cost as $s\to a\to t$ plus $s \to b \to t$ ($4 + 4$).

## Complexity
`O(d · V·E)` with Bellman–Ford per augmentation (`O(d·E lg V)` with potentials and Dijkstra); polynomial algorithms (capacity scaling, cycle-cancelling variants, network simplex) are independent of `d`.

Each round pushes at least one unit (integer capacities), so there are at most $d$ rounds; the bound counts rounds, so it is pseudo-polynomial in $d$. **Cycle cancelling** (start from any flow of value $d$, e.g. from a max-flow algorithm, and push around negative residual cycles found by Bellman–Ford until none remains) is correct by the same criterion; choosing minimum-mean cycles ([Karp](#/minimum_mean_cycle)) makes it strongly polynomial.

## When to use it
Transportation and assignment problems, supply-chain routing, project crashing, matching with weights, and "min-cost circulation" in scheduling. It is the workhorse behind many optimisation libraries.

Modelling patterns: *assignment* — unit capacities $s \to$ worker $\to$ job $\to t$ with cost $c_{ij}$ on the middle edges and $d = n$; *transportation* — supplies on $s \to$ factory edges, demands on warehouse $\to t$ edges, shipping costs in between; *maximum flow of minimum cost* — set $d = \infty$ and stop when $t$ becomes unreachable.

## In this implementation
`CostNetwork` stores paired residual edges (cost `−c` on the reverse). Tests verify that random **assignment problems** modelled as flows have exactly the cost computed by the [Hungarian algorithm](#/hungarian), and check a hand-computed network.

`min_cost_flow(s, t, want)` runs a Bellman–Ford-style relaxation over all residual edges each round (stopping early when nothing changes), pushes `min(bottleneck, want − flow)`, and returns `(flow sent, total cost)`; if $t$ becomes unreachable it returns the smaller flow actually sent. `flow_on(eid)` reads the flow on an original edge from its partner's residual capacity.

## Exam traps
* Reverse residual edges carry cost **−a**; forgetting the sign makes cancellation look expensive and gives wrong answers.
* Dijkstra on raw residual costs is wrong (negative reverse costs); it is valid only on reduced costs with correct potentials.
* Successive shortest paths requires the starting flow (zero) to be optimal for its value: the original graph must have no negative-cost cycle.
* Min-cost flow of value $d$ is not "max flow, then minimise cost" unless $d$ is the max-flow value.
* Total cost adds `units × path cost` per round, not just the path costs.

## Practice problems
1. In the diagram's network, what is the cheapest way to send 2 units, and what is the marginal cost of the third unit?
   **Solution.** From the rounds above: 2 units cost $3 + 5 = 8$ (one unit along $s,a,b,t$ and one along $s,b,t$). The third unit costs $14 - 8 = 6$ (along $s,a,t$).

2. Prove that the cost of a min-cost flow, as a function of the value $d$, is convex.
   **Solution.** Successive shortest paths realises the optimum for each $d$ (by the invariant), and the cost increases by $\text{dist}_k(s,t)$ per unit in round $k$. These per-unit costs are non-decreasing (reduced costs stay $\ge 0$, so distances measured with the new potentials are $\ge$ the old ones). A piecewise-linear function with non-decreasing slopes is convex.

3. Model: 2 factories with supplies 3 and 2, 2 stores with demands 4 and 1, shipping costs $F_1\!\to\!S_1 = 2$, $F_1\!\to\!S_2 = 5$, $F_2\!\to\!S_1 = 4$, $F_2\!\to\!S_2 = 1$. Find the minimum cost.
   **Solution.** Network: $s \to F_1$ (cap 3), $s \to F_2$ (cap 2), $S_1 \to t$ (cap 4), $S_2 \to t$ (cap 1), shipping edges with unlimited capacity and the given costs, $d = 5$. Cheapest paths: $F_1 \to S_1$ (cost 2) ×3 units — $s\to F_1$ saturated; $F_2 \to S_2$ (cost 1) ×1 unit — $S_2 \to t$ saturated; $F_2 \to S_1$ (cost 4) ×1 unit. Total $6 + 1 + 4 = 11$. Check: any feasible plan ships 3 from $F_1$ and 2 from $F_2$, with exactly 1 unit to $S_2$; sending it from $F_2$ (cost 1 + $F_2$'s other unit at 4, $F_1$ all at 2: 11) beats sending it from $F_1$ ($5 + 2\cdot2 + 2\cdot4 = 17$).

4. Why does a negative-cost cycle in the *original* network break successive shortest paths?
   **Solution.** The zero flow is then not optimal for value 0 (circulating around the cycle is cheaper), so the invariant fails from the start; the cheapest-path step is also undefined (Bellman–Ford finds a negative cycle). Fix: first cancel negative cycles (saturate them), then run successive shortest paths.
