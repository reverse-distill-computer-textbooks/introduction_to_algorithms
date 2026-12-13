# Shortest Paths, Max Flow & Min-Cost Flow as Linear Programs

## What it is
Section 29.2 shows that many problems from earlier chapters are special cases of linear programming. Writing them as LPs gives a uniform way to solve them with the [simplex algorithm](#/simplex) — and a way to check the specialised algorithms.

To formulate a problem as an LP, choose the **variables**, a linear **objective** and linear **constraints**; if some variables must be integers it becomes an [integer LP](#/ilp_complementary_slackness).

## How it works
Let `x_e` be the flow on edge `e`.
* **Single-pair shortest path:** minimise `Σ w_e x_e` subject to flow conservation, with one unit leaving `s` and entering `t` (`Σ_out x − Σ_in x = +1 / −1 / 0`), `x ≥ 0`. The LP optimum is the shortest-path weight — the constraint matrix is a network matrix, so a basic optimal solution is integral (0/1 on a path).
* **Maximum flow:** maximise the net flow out of `s` subject to `0 ≤ x_e ≤ c_e` and conservation at every other vertex.
* **Minimum-cost flow:** minimise `Σ a_e x_e` subject to capacities and conservation with supply `d` at `s` and demand `d` at `t`.
* More generally: multicommodity flow, assignment, and many others (some with extra side constraints — which is where LP is genuinely more powerful than combinatorial algorithms).

Equality constraints are split into two inequalities for the standard form `Ax ≤ b` used by the simplex. The **dual** LPs have combinatorial meaning: the dual of max flow is min cut; the dual of shortest path is the potential (distance label) problem — see [difference constraints](#/difference_constraints).

```mermaid
flowchart LR
  P["graph problem"] --> LP["variables x_e, conservation rows, capacity rows"] --> S["simplex"] --> R["optimal value = path weight / max flow / min cost"]
```

**The formulations written out.** For a directed graph $G = (V, E)$, write $\delta^+(v)$ for the edges leaving $v$ and $\delta^-(v)$ for those entering it.

*Shortest path, flow form* (what this repo builds):
$$\min \sum_{e} w_e x_e \quad\text{s.t.}\quad \sum_{e \in \delta^+(v)} x_e - \sum_{e \in \delta^-(v)} x_e = \begin{cases} 1 & v = s\\ -1 & v = t\\ 0 & \text{otherwise}\end{cases}, \qquad x \ge 0.$$
Send one unit of "flow" from $s$ to $t$ as cheaply as possible; an optimal vertex puts $x_e = 1$ exactly on the edges of a shortest path.

*Shortest path, potential form* (the dual; the form CLRS uses): one variable $d_v$ per vertex,
$$\max\ d_t \quad\text{s.t.}\quad d_v \le d_u + w(u,v) \text{ for every edge } (u,v), \qquad d_s = 0.$$
Why **max**: the constraints only bound each $d_v$ from above, so $d_t \le$ the weight of every $s$–$t$ path, and the largest feasible $d_t$ is $\delta(s,t)$. The constraints are exactly a system of [difference constraints](#/difference_constraints), and distance labels from [Bellman–Ford](#/bellman_ford) or [Dijkstra](#/dijkstra) are an optimal solution. The $d_v$ are free variables (weights may be negative), so they must be split as $d_v' - d_v''$ for standard form.

*Maximum flow*: variables $f_e$,
$$\max \sum_{e \in \delta^+(s)} f_e - \sum_{e \in \delta^-(s)} f_e \quad\text{s.t.}\quad 0 \le f_e \le c_e,\quad \sum_{\delta^+(v)} f_e = \sum_{\delta^-(v)} f_e \ \ (v \ne s, t).$$

*Minimum-cost flow* (send exactly $d$ units): minimise $\sum_e a_e f_e$ subject to $0 \le f_e \le c_e$ and conservation with right-hand side $d$ at $s$, $-d$ at $t$, 0 elsewhere. Infeasible if the max flow is below $d$.

*Multicommodity flow* (one flow variable per commodity per edge, joint capacities) and *bipartite matching* are formulated the same way; see the [overview](#/topic/linear_programming).

**Why the optima are integral** (companion material): the conservation rows form a directed-graph incidence matrix (one $+1$ and one $-1$ per column), which — also with capacity rows — is **totally unimodular** (every square submatrix has determinant $0$ or $\pm1$). By Cramer's rule every vertex is then integral for integral right-hand sides: simplex returns a 0/1 path or an integral flow, matching the integrality theorem of [Ford–Fulkerson](#/ford_fulkerson).

## Worked example 1: shortest path both ways
Vertices $s, a, b, t$; edges $s\!\to\!a$ (4), $s\!\to\!b$ (1), $b\!\to\!a$ (2), $a\!\to\!t$ (1), $b\!\to\!t$ (6).
* **Flow LP**: conservation rows say one unit leaves $s$ and enters $t$. Candidate paths: $s,a,t$ costs 5; $s,b,t$ costs 7; $s,b,a,t$ costs $1+2+1 = 4$. The optimum puts $x = 1$ on $sb, ba, at$, value 4.
* **Potential LP**: $d_s = 0$; $d_b \le 1$; $d_a \le \min(d_s + 4,\ d_b + 2) = 3$; $d_t \le \min(d_a + 1,\ d_b + 6) = 4$. Maximising $d_t$ makes every bound tight along the path: $d = (0, 3, 1, 4)$ for $(s,a,b,t)$, value 4.
* The values agree, as duality requires, and every edge with $x_e = 1$ has a tight triangle inequality (complementary slackness). The repo's simplex gives 4.0 for both.

## Worked example 2: max flow and its dual
Network: $s\!\to\!a$ (3), $s\!\to\!b$ (2), $a\!\to\!b$ (1), $a\!\to\!t$ (2), $b\!\to\!t$ (3). LP: maximise $f_{sa} + f_{sb}$ subject to $f_{sa} = f_{ab} + f_{at}$ (vertex $a$), $f_{sb} + f_{ab} = f_{bt}$ (vertex $b$), and the five capacity bounds.
* Flow $f_{sa} = 3$, $f_{at} = 2$, $f_{ab} = 1$, $f_{sb} = 2$, $f_{bt} = 3$ is feasible (at $a$: $3 = 1 + 2$; at $b$: $2 + 1 = 3$) with value 5, and the cut $\{s\}$ has capacity $3 + 2 = 5$, so both are optimal.
* The **dual** has a variable $z_e \ge 0$ per edge and a potential $p_v$ per vertex with $p_s = 1$, $p_t = 0$; it minimises $\sum_e c_e z_e$ subject to $z_{uv} \ge p_u - p_v$. Taking $p = 1$ on one side $S$ of a cut, 0 on the other, and $z_e = 1$ on edges leaving $S$ gives exactly the cut capacity: the dual is a fractional **min cut**, and LP duality gives max-flow min-cut. `max_flow_lp` returns 5.0 here.

## Worked example 3: min-cost flow
Edges (from, to, capacity, cost): $(0,1,2,1)$, $(0,2,1,4)$, $(1,2,1,1)$, $(1,3,1,5)$, $(2,3,2,1)$; send $d = 3$ from 0 to 3 (the demo). Capacity out of 0 and into 3 is exactly 3, so $x_{01} = 2$, $x_{02} = 1$, $x_{13} = 1$, $x_{23} = 2$, and conservation at vertex 1 forces $x_{12} = 1$. The only feasible point costs $2 + 4 + 1 + 5 + 2 = 14$.

## Complexity
Simplex is exponential in the worst case but fast in practice; the specialised algorithms ([Dijkstra](#/dijkstra), [Edmonds–Karp](#/ford_fulkerson), [min-cost flow](#/min_cost_flow)) are asymptotically and practically better — the LP view is for generality and verification.

Sizes: $|E|$ variables and $|V|$ equality rows (doubled in standard form), plus $|E|$ capacity rows for flows; $k|E|$ variables and $k|V| + |E|$ rows for $k$ commodities. Since LP is in P, every problem with a polynomial-size LP formulation is in P.

## When to use it
Prototyping optimisation models with extra constraints, teaching LP duality, and verifying combinatorial solvers.

## In this implementation
Three builders use the repository's own simplex; tests compare the LP optima with [Dijkstra](#/dijkstra), [Edmonds–Karp](#/ford_fulkerson) and successive shortest paths on 60 random networks each (including infeasible min-cost instances).

From the code: equalities become pairs of inequalities and minimisation becomes maximisation of the negated objective. `shortest_path_lp(n, edges, s, t)` writes conservation for **every** vertex and returns `None` if the LP is infeasible (no $s$–$t$ path) or unbounded (a negative cycle anywhere: flow can circulate around it). `max_flow_lp` writes conservation for $v \ne s, t$ plus one capacity row per edge. `min_cost_flow_lp(n, edges, cost, s, t, d)` returns `None` if $d$ units cannot be routed. The demo prints 9, 23 (the classic 6-vertex network) and 14 (example 3).

## Exam traps
* The potential (distance-label) LP **maximises** $d_t$; the flow LP **minimises** cost. They are duals of each other.
* An equality constraint becomes **two** inequalities in standard form, and free variables (like distance labels) must be split.
* A negative-weight cycle anywhere in the graph makes the flow LP unbounded and the potential LP infeasible (duality), even if shortest-path *algorithms* from $s$ would never reach it.
* Integrality of these LPs comes from the constraint matrix (total unimodularity), not from the simplex method; adding side constraints can destroy it.

## Practice problems
**1.** Write the potential LP for shortest paths from $s$ in the graph $s\!\to\!u$ (2), $s\!\to\!v$ (5), $u\!\to\!v$ (1), $v\!\to\!t$ (2), $u\!\to\!t$ (6), and solve it.

**Solution.** Maximise $d_t$ subject to $d_s = 0$, $d_u \le d_s + 2$, $d_v \le d_s + 5$, $d_v \le d_u + 1$, $d_t \le d_v + 2$, $d_t \le d_u + 6$. Then $d_u \le 2$, $d_v \le \min(5, 3) = 3$, $d_t \le \min(5, 8) = 5$. Optimum $d_t = 5$ with $d = (0, 2, 3, 5)$, the shortest path $s, u, v, t$ (weight $2 + 1 + 2 = 5$).

**2.** For the network of worked example 2, write the min-cut dual solution for the cut $S = \{s, a\}$ and compute its value. Is it optimal?

**Solution.** $p_s = p_a = 1$, $p_b = p_t = 0$; edges leaving $S$: $s\!\to\!b$ (2), $a\!\to\!b$ (1), $a\!\to\!t$ (2), each with $z_e = 1$; other $z_e = 0$. Value $2 + 1 + 2 = 5$. It equals the max flow 5, so it is an optimal dual solution (a minimum cut), as is $S = \{s\}$.

**3.** Show that the shortest-path flow LP (with an $s$–$t$ path present) is unbounded whenever the graph contains a negative-weight cycle, and explain what that says about the potential LP.

**Solution.** Take any feasible flow (one unit along an $s$–$t$ path) and add $\lambda$ units of circulation around the negative cycle $C$: conservation still holds (a circulation adds equal inflow and outflow at each vertex, wherever $C$ lies) and the cost changes by $\lambda\, w(C) \to -\infty$. By weak duality, a feasible potential vector would bound the minimum from below, so the potential LP must be infeasible: no labels can satisfy $d_v \le d_u + w(u,v)$ around a negative cycle (summing the inequalities around $C$ gives $0 \le w(C) < 0$).
