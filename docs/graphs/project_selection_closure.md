# Project Selection & Maximum-Weight Closure

## What it is
In the **project selection / maximum-weight closure** problem (CLRS "Algorithmic Consulting" in 3e/4e, "Space Shuttle payloads" in 2e), a directed graph assigns positive rewards $w_v > 0$ to projects and negative costs $w_v < 0$ to prerequisites/instruments, with directed edges $(u, v)$ meaning selecting $u$ forces selecting $v$. We seek a **closed subset** $S \subseteq V$ maximizing $\sum_{v \in S} w_v$.

**Definitions.** In a directed graph $G = (V, E)$, a set $S \subseteq V$ is **closed** if no edge leaves it: $(u, v) \in E$ and $u \in S$ imply $v \in S$. Write $w(S) = \sum_{v \in S} w_v$ and $P = \sum_{w_v > 0} w_v$ (the total of all positive weights). The empty set is always closed, so the optimum is $\ge 0$.

**Learning outcomes:** build the cut network; prove that finite cuts correspond to closed sets and that $\mathrm{cap} = P - w(S)$; read the optimal set off the residual graph; recognise the pattern (open-pit mining, prerequisites, "choose $A$ only if $B$") in disguise.

## How it works
Reduce maximum-weight closure directly to minimum $s$-$t$ cut (solved via [Ford–Fulkerson / Edmonds–Karp](#/ford_fulkerson)):
1. Add source $s$ and sink $t$.
2. For each vertex $v$ with $w_v > 0$, add arc $s \to v$ with capacity $w_v$.
3. For each vertex $v$ with $w_v < 0$, add arc $v \to t$ with capacity $-w_v$.
4. For each prerequisite edge $(u, v)$, add arc $u \to v$ with capacity $\infty$.

Any finite-capacity $s$-$t$ cut $(S', T')$ must avoid infinite prerequisite edges, so $S = S' \setminus \{s\}$ is automatically closed. Its cut capacity equals missed rewards outside $S$ plus incurred costs inside $S$, meaning $\mathrm{profit}(S) = \sum_{w_v > 0} w_v - \mathrm{cap}(S', T')$.

```text
MAX-WEIGHT-CLOSURE(G, w)
  build network N on V ∪ {s, t}:
      s → v  with capacity  w_v      for every w_v > 0
      v → t  with capacity −w_v      for every w_v < 0
      u → v  with capacity  P + 1    for every (u, v) ∈ E     // "infinite"
  f = MAX-FLOW(N, s, t)
  S = { v ≠ s : v reachable from s in the residual network N_f }
  return (P − |f|, S)
```

```mermaid
flowchart LR
  S((s)) -->|"w_j > 0"| Job["Positive job j"]
  Job -->|"INF (prereq)"| Inst["Prerequisite k"]
  Inst -->|"-w_k > 0"| T((t))
```

## Correctness
Let $(\{s\} \cup S,\ \{t\} \cup T)$ be any $s$-$t$ cut of $N$, with $S \cup T = V$.
1. **Finite ⇔ closed.** An edge $u \to v$ of $G$ crosses the cut forwards exactly when $u \in S$, $v \in T$ — i.e. when $S$ is not closed. So the cut avoids all "infinite" edges iff $S$ is closed.
2. **Capacity formula.** The only other forward edges are $s \to v$ with $v \in T$, $w_v > 0$, and $v \to t$ with $v \in S$, $w_v < 0$:
   $$\mathrm{cap} = \sum_{v \in T,\, w_v > 0} w_v + \sum_{v \in S,\, w_v < 0} (-w_v) = P - \sum_{v \in S,\, w_v > 0} w_v - \sum_{v \in S,\, w_v < 0} w_v = P - w(S).$$
3. **Why $P + 1$ is "infinite" enough.** The cut $(\{s\}, V \cup \{t\})$ has capacity $P$, so a minimum cut has capacity $\le P$ and can never contain an edge of capacity $P + 1$.
4. By the [max-flow min-cut theorem](#/ford_fulkerson), $|f| = $ minimum cut capacity $= P - \max_{S \text{ closed}} w(S)$, and the set reachable from $s$ in $N_f$ is the source side of a minimum cut. (It is the *smallest* optimal closed set; when several closures tie, this is the one returned.)

## Worked example
Jobs $J_1, J_2, J_3$ pay 10, 6, 5; tools $A, B, C$ cost 12, 5, 3. $J_1$ needs $A$ and $B$; $J_2$ needs $B$ and $C$; $J_3$ needs $C$. So $w = (10, 6, 5, -12, -5, -3)$ and $P = 21$.

Network: $s \to J_1$ (10), $s \to J_2$ (6), $s \to J_3$ (5); $J_1 \to A, J_1 \to B, J_2 \to B, J_2 \to C, J_3 \to C$ (22 each); $A \to t$ (12), $B \to t$ (5), $C \to t$ (3).

Augmenting paths: $s J_1 A t$ carries 10; $s J_2 B t$ carries 5; $s J_3 C t$ carries 3. Now $B \to t$ and $C \to t$ are saturated and $s \to J_1$ is saturated: $|f| = 18$.

Residual reachability from $s$: $J_2$ (residual 1), $J_3$ (residual 2), then $B$ and $C$ through the infinite edges; $A$ is reachable only from $J_1$, which is cut off. So $S = \{J_2, J_3, B, C\}$ with profit $6 + 5 - 5 - 3 = 3 = 21 - 18$ ✓.

Check by enumeration: taking everything gives $21 - 20 = 1$; $\{J_3, C\}$ gives 2; $\{J_1, A, B\}$ gives $-7$; nothing beats 3. Doing $J_1$ is not worth it: its tools cost $17 > 10$ even though $B$ is shared.

## Complexity
* **Flow network construction**: $O(V + E)$ vertices and edges.
* **Solve time**: $O(VE^2)$ with Edmonds–Karp (or $O(V^2\sqrt{E}) / O(V^3)$ with [push-relabel](#/push_relabel)).

* **Space**: $O(V + E)$ for the network and residual graph.

The flow value is at most $P$, so plain Ford–Fulkerson with integer weights also runs in $O(E \cdot P)$ — fine when weights are small.

## When to use it
For portfolio / capital budgeting with shared dependencies, Space Shuttle payload planning, open-pit mining precedence optimization, and image segmentation MRF cuts.

## Exam traps
* Putting the prerequisite edge the wrong way: "$u$ requires $v$" must be $u \to v$ with infinite capacity, so that taking $u$ (source side) while leaving $v$ (sink side) costs $\infty$.
* Giving prerequisite edges capacity equal to some weight rather than "infinity" — then the cut may "pay" to violate a prerequisite.
* Reporting the min-cut value as the answer: the profit is $P - \text{cut}$.
* Taking the source side as the vertices *saturated* by the flow; it is the set **reachable in the residual graph**.
* A vertex with $w_v = 0$ gets no $s$/$t$ edge; it is chosen only if forced by prerequisites (or reachable).

## Practice problems
1. Weights $w = (5, -2, -3, 4)$ on vertices $0..3$; prerequisites $0 \to 1$, $1 \to 2$, $3 \to 1$. Find the best closure.
   **Solution.** Closures containing 0 or 3 must contain 1 and hence 2 (cost 5). $\{0,1,2\}$: $0$; $\{1,2,3\}$: $-1$; $\{0,1,2,3\}$: $4$; $\{2\}$, $\{1,2\}$: negative. Best: all four vertices, profit 4. Network check: $P = 9$, the min cut is $\{1 \to t, 2 \to t\}$ with capacity $5 = 9 - 4$.
2. Open-pit mining: blocks in a grid, each with value (ore minus digging cost); a block can be removed only if the three blocks above it (up-left, up, up-right) are removed. Model it.
   **Solution.** One vertex per block with its value as weight; an edge from each block to each of the (up to three) blocks directly above it. A closed set is exactly a minable pit (if you take a block, you take everything above it), so a maximum-weight closure is the most profitable pit.
3. Explain why the construction cannot express "never take both $u$ and $v$".
   **Solution.** Closed sets are closed under union and intersection, and every constraint expressible by an infinite edge ("$u$ in $S$ ⇒ $v$ in $S$") keeps that property. "Not both" is not union-closed ($\{u\}$ and $\{v\}$ are allowed, their union is not). With such constraints the problem contains maximum-weight independent set, which is NP-hard.
4. In the worked example, the cost of $A$ drops from 12 to 4. What changes?
   **Solution.** Now $\{J_1, J_2, J_3, A, B, C\}$ is worth $21 - 12 = 9$, versus 3 for $\{J_2, J_3, B, C\}$ and $10 - 9 = 1$ for $\{J_1, A, B\}$. The optimum becomes "everything", profit 9; in the network the min cut is $\{A \to t, B \to t, C \to t\}$ with capacity $12 = 21 - 9$.

## In this implementation
`max_weight_closure` and `project_selection` build the residual network with `FlowNetwork`, extract the residual source-side closure `min_cut_source_side`, and verify both prerequisite closure and exact agreement against exhaustive $2^n$ closure enumeration. The "infinite" capacity is $P + 1$ (sum of positive weights plus one), the flow is computed by BFS augmenting paths, and `project_selection` maps jobs (rewards) and instruments (costs) onto `max_weight_closure` with an edge from each job to every instrument it requires.
