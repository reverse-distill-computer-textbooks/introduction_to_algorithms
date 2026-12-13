# Ford-Fulkerson & Edmonds-Karp Maximum Flow

## What it is
A **flow network** is a directed graph with edge capacities, a source `s` and a sink `t`. A **flow** respects capacities and conserves flow at internal vertices; its value is the net flow out of `s`. The **maximum-flow problem** asks for a flow of largest value — e.g. how much water a pipe network can carry, or how many packets per second a network can route.

**Definitions.** A flow network is $G=(V,E)$ with capacities $c(u,v) \ge 0$ ($c(u,v)=0$ if $(u,v) \notin E$). A **flow** is $f: V \times V \to \mathbb{R}$ with
* **capacity constraint:** $0 \le f(u,v) \le c(u,v)$ for all $u, v$;
* **flow conservation:** $\sum_{v} f(v,u) = \sum_{v} f(u,v)$ for every $u \in V - \{s,t\}$.

Its **value** is $|f| = \sum_v f(s,v) - \sum_v f(v,s)$. Modelling conventions: if both $(u,v)$ and $(v,u)$ are edges (antiparallel), split one of them with a new vertex; several sources or sinks are handled by a **supersource** $s'$ with infinite-capacity edges $s' \to s_i$ (and a supersink likewise).

## How it works
The **Ford–Fulkerson method**:
1. Start with zero flow.
2. While the **residual network** `G_f` (edges with spare capacity, plus *reverse edges* that cancel flow) has an **augmenting path** `p` from `s` to `t`, push `c_f(p) =` the minimum residual capacity along `p`.

**Edmonds–Karp** chooses each augmenting path by **BFS** (fewest edges). This bounds the number of augmentations by `O(VE)` (each edge becomes critical `O(V)` times), so the running time is `O(V E²)` regardless of capacities; plain DFS paths can take time proportional to the flow value.

**Max-flow min-cut theorem (Theorem 26.6).** The following are equivalent: `f` is a maximum flow; the residual network has no augmenting path; `|f| = c(S, T)` for some cut. The set `S` of vertices reachable from `s` in the final residual graph is a **minimum cut**.

```mermaid
flowchart LR
  s((s)) -- "16" --> v1((v1))
  s -- "13" --> v2((v2))
  v1 -- "12" --> v3((v3))
  v2 -- "4" --> v1
  v2 -- "14" --> v4((v4))
  v3 -- "9" --> v2
  v3 -- "20" --> t((t))
  v4 -- "7" --> v3
  v4 -- "4" --> t
```
(Figure 26.1; maximum flow 23.)

### Residual network and augmentation
For a flow $f$, the **residual capacity** is
$$c_f(u,v) = \begin{cases} c(u,v) - f(u,v) & (u,v) \in E \text{ (forward: room to add)}\\ f(v,u) & (v,u) \in E \text{ (backward: flow that can be cancelled)}\\ 0 & \text{otherwise.}\end{cases}$$
$G_f$ contains the pairs with $c_f > 0$, so it has at most $2|E|$ edges. Pushing $c_f(p) = \min_{(u,v) \in p} c_f(u,v)$ along a simple $s \leadsto t$ path $p$ in $G_f$ (adding on forward edges, subtracting on backward ones) gives a new legal flow of value $|f| + c_f(p)$: capacities hold by the choice of the minimum, and each internal vertex of $p$ gets one unit change in and one out.

### Pseudocode
```text
EDMONDS-KARP(G, s, t):
  f(u,v) = 0 for every edge
  loop:
      BFS from s in G_f, recording pred[v]        // only edges with c_f > 0
      if t not reached: return f                  // no augmenting path: f is maximum
      b = min c_f(u,v) over the edges of the path pred[t], pred[pred[t]], ... s
      for each edge (u,v) on the path:
          if (u,v) ∈ E: f(u,v) = f(u,v) + b       // forward edge
          else:         f(v,u) = f(v,u) - b       // cancel flow on the reverse edge
```
Generic Ford–Fulkerson is the same with *any* path search (DFS gives `ford_fulkerson_dfs`).

## Correctness: cuts and the max-flow min-cut theorem
A **cut** $(S,T)$ partitions $V$ with $s \in S$, $t \in T$. Its **capacity** counts only edges from $S$ to $T$: $c(S,T) = \sum_{u\in S, v \in T} c(u,v)$. The **net flow** across it is $f(S,T) = \sum_{u\in S,v\in T} f(u,v) - \sum_{u\in S,v\in T} f(v,u)$.

1. **Every cut carries exactly $|f|$:** sum the conservation equations over $S - \{s\}$ and add the definition of $|f|$; flow on edges inside $S$ cancels, leaving $f(S,T) = |f|$.
2. **Weak duality:** $|f| = f(S,T) \le \sum_{S \to T} f \le c(S,T)$. So every flow value is at most every cut capacity.
3. **Theorem.** (a) $f$ is maximum ⇔ (b) $G_f$ has no augmenting path ⇔ (c) $|f| = c(S,T)$ for some cut.
   (a ⇒ b): an augmenting path would increase $|f|$. (c ⇒ a): by weak duality no flow exceeds $c(S,T) = |f|$. (b ⇒ c): let $S$ = vertices reachable from $s$ in $G_f$; $t \notin S$. For $u \in S, v \in T$: $c_f(u,v) = 0$, so every edge $S \to T$ is saturated and every edge $T \to S$ carries 0. Hence $|f| = f(S,T) = c(S,T)$.

**Termination with integer capacities.** Each augmentation raises $|f|$ by an integer $\ge 1$, so there are at most $|f^*|$ augmentations, each $O(E)$: total $O(E\,|f^*|)$. The final flow is integral — the **integrality theorem** used by [bipartite matching](#/maximum_bipartite_matching). With irrational capacities generic Ford–Fulkerson may never terminate (and may converge to a non-maximum value).

## Why Edmonds–Karp is O(VE²)
Let $\delta_f(s,v)$ be the BFS (fewest-edge) distance in $G_f$.
* **Lemma 1 (monotone distances).** After augmenting along a shortest path, $\delta_f(s,v)$ never decreases. Augmentation only adds edges $(v,u)$ that are reverses of path edges $(u,v)$ with $\delta(v) = \delta(u) + 1$; such an edge goes *down* one level and cannot create a shortcut.
* **Lemma 2 (critical edges).** An edge $(u,v)$ is *critical* when its residual capacity equals the bottleneck, so it disappears from $G_f$. When critical, $\delta(v) = \delta(u)+1$. It can reappear only after $(v,u)$ is on a later augmenting path, at which point $\delta'(u) = \delta'(v) + 1 \ge \delta(v) + 1 = \delta(u) + 2$. So between successive times $(u,v)$ is critical, $\delta(u)$ grows by at least 2; it is at most $|V|-2$ while $u$ is reachable, so each edge is critical $O(V)$ times.
* Every augmentation has a critical edge and $G_f$ has $O(E)$ possible edges, so there are $O(VE)$ augmentations; each BFS costs $O(E)$. Total **$O(VE^2)$**, independent of the capacities.

## Worked example
Network ($s, a, b, c, d, t$): `s→a 3`, `s→b 2`, `a→c 2`, `a→d 2`, `b→c 3`, `c→t 3`, `d→t 2`. Edmonds–Karp (BFS scanning adjacency lists in this order):

```text
#  augmenting path (BFS)     bottleneck  |f|   note
1  s → a → c → t                 2         2
2  s → a → d → t                 1         3   s→a now saturated (3/3)
3  s → b → c → t                 1         4   c→t now saturated (3/3)
4  s → b → c → a → d → t         1         5   c → a is a REVERSE edge: cancels 1 unit of a→c
```
After step 3, `c` can only send flow onward by "pushing back" along `a → c`, freeing `a` to route that unit via `d`. Final flow: `s→a 3/3, s→b 2/2, a→c 1/2, a→d 2/2, b→c 2/3, c→t 3/3, d→t 2/2`. Conservation check at `c`: in $1 + 2 = 3$, out $3$. ✓ No vertex besides `s` is reachable in the final $G_f$, so the min cut is $S=\{s\}$ with capacity $3 + 2 = 5 = |f|$. ✓ (The cut $\{s,a,b,c,d\}$ also has capacity $3+2 = 5$: minimum cuts need not be unique.)

**Why the BFS rule matters.** Take `s→u M`, `s→v M`, `u→t M`, `v→t M`, `u→v 1`. A bad path choice alternates `s→u→v→t` and `s→v→u→t` (the second uses `u→v` backwards), pushing 1 unit each time: $2M$ augmentations. BFS picks the 2-edge paths and finishes in 2 augmentations.

## Complexity
Edmonds–Karp `O(V E²)`; Ford–Fulkerson with DFS `O(E · |f*|)` for integer capacities.

Space $O(V + E)$ for the residual graph. Finding the min cut afterwards is one more $O(V+E)$ search.

## When to use it
Network capacity planning, [bipartite matching](#/maximum_bipartite_matching), project selection, image segmentation (graph cuts), airline scheduling. Faster algorithms: [push-relabel](#/push_relabel) `O(V³)`, Dinic `O(V²E)`.

Related pages: [capacity scaling](#/scaling_max_flow), [widest augmenting path](#/widest_augmenting_path), [updating a max flow](#/updating_max_flow), the [escape problem](#/escape_problem), [global min cut](#/global_min_cut) and [min-cost flow](#/min_cost_flow).

## In this implementation
Paired edge arrays (edge `e` and reverse `e^1`) store residual capacities. The tests verify that EK and DFS agree, that flow is conserved, and that the min-cut capacity equals the max-flow on random networks.

Concretely, `add_edge(u, v, c)` appends edge id `e` (capacity `c`) and its partner `e+1` (capacity 0), so `cap[e]` is always the residual capacity and the flow on an original edge is `cap[e ^ 1]` (`flow_on`). Because every edge has its own partner, antiparallel input edges need no special treatment. `min_cut_source_side(s)` returns the vertices reachable in the residual graph and `cut_capacity` sums original capacities across the cut; `clrs_network()` builds the textbook network shown above.

## Exam traps
* Cut capacity counts only edges **from S to T**; net flow across a cut subtracts flow on T→S edges.
* Residual reverse edges are essential: without them greedy augmentation can get stuck below the maximum (in the worked example, step 4 is impossible).
* "Critical" edge = bottleneck edge of the augmenting path; it is what Edmonds–Karp's counting argument charges.
* $O(E|f^*|)$ is pseudo-polynomial (depends on capacity magnitudes); $O(VE^2)$ is strongly polynomial.
* The min cut is read from the *residual* graph after termination, not from saturated edges alone.

## Practice problems
1. In the worked example, list $G_f$ after augmentation 2 (only edges with positive residual capacity).
   **Solution.** Flow: `s→a 3, a→c 2, a→d 1, c→t 2, d→t 1`, others 0. Forward residuals: `s→b 2, a→d 1, b→c 3, c→t 1, d→t 1`. Backward: `a→s 3, c→a 2, d→a 1, t→c 2, t→d 1`. (`s→a` and `a→c` are saturated, so they are absent.)

2. Prove that if all capacities are integers, there is a maximum flow in which every $f(u,v)$ is an integer.
   **Solution.** Run Ford–Fulkerson from the zero flow. By induction all flow values stay integral: residual capacities are differences of integers, so each bottleneck is an integer, and adding or subtracting it preserves integrality. The algorithm terminates (value rises by $\ge 1$ each time and is bounded by $c(\{s\}, V-\{s\})$), and at termination the flow is maximum by the max-flow min-cut theorem.

3. Each edge of a network has capacity 1. Show that the max flow equals the maximum number of edge-disjoint $s \leadsto t$ paths.
   **Solution.** $k$ edge-disjoint paths give a flow of value $k$ (one unit on each path edge). Conversely an integral max flow of value $k$ has 0/1 values; decompose it by repeatedly following edges with flow 1 from $s$ (conservation guarantees a way out of every internal vertex) until $t$ is reached, removing the path's flow; cycles found on the way are discarded. This yields $k$ edge-disjoint paths. (By max-flow min-cut this is Menger's theorem: it equals the minimum number of edges whose removal separates $s$ from $t$.)

