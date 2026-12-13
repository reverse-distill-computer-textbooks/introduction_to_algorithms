# Fractional Bipartite Matching & Vertex Labels

## What it is
Two fundamental polyhedral theorems for weighted bipartite graphs (CLRS 4e Problems 25-4 & 25-5):
1. **Rounding Fractional Matchings**: Because the bipartite matching polytope has only integral extreme points, any fractional matching $x \in [0, 1]^E$ ($\sum_{e \ni v} x_e \le 1$) can be rounded in $O(E)$ time to an **integral matching** of **at least as large total weight**.
2. **Optimal Dual Vertex Labels from a Matching**: Given a maximum-weight matching $M$, optimal non-negative dual labels $(u_L, v_R)$ satisfying $u_a + v_b \ge w_{ab}$ and $\sum u_a + \sum v_b = w(M)$ (used in the [Hungarian algorithm](#/hungarian)) can be recovered in $O(VE)$ time via [Bellman–Ford](#/bellman_ford) [difference constraints](#/difference_constraints).

### The LP pair behind both results
For a bipartite graph $G = (L \cup R, E)$ with weights $w_e \ge 0$:
$$\textbf{(P)}\ \max \sum_{e} w_e x_e \ \text{ s.t. } \sum_{e \ni v} x_e \le 1 \ (\forall v),\ x \ge 0 \qquad \textbf{(D)}\ \min \sum_{v} y_v \ \text{ s.t. } y_a + y_b \ge w_{ab}\ (\forall (a,b) \in E),\ y \ge 0.$$
An integral feasible $x$ is exactly a matching; a feasible $y$ is a set of **vertex labels** (a weighted vertex cover). Weak duality: for any matching $M$ and labels $y$, $w(M) = \sum_{(a,b)\in M} w_{ab} \le \sum_{(a,b) \in M}(y_a + y_b) \le \sum_v y_v$. Result 1 says (P) always has an integral optimum; result 2 constructs a $y$ meeting $w(M)$ with equality, which certifies that $M$ is optimal (Egerváry's theorem). **Complementary slackness** describes the equality case: $y_a + y_b = w_{ab}$ on every matched edge, and $y_v = 0$ on every unmatched vertex.

## How it works
* **Cycle & path rounding (`round_fractional_matching`)**: Collect edges with $0 < x_e < 1$. While a cycle exists, pick whichever alternating parity (even vs odd edges) has larger weight sum and shift by the maximum $\varepsilon$ preserving $0 \le x_e \le 1$, preserving every vertex's fractional load and strictly removing at least one fractional edge. Once the fractional subgraph is a forest, apply the same alternating parity shift along leaf-to-leaf paths (at a leaf of the fractional subgraph, no $1$-edge is present so the sole fractional edge can shift freely).
* **Dual label recovery (`dual_labels_from_matching`)**: Encode $u_a + v_b \ge w_{ab}$ for all edges, $u_a + v_b \le w_{ab}$ for matched edges, $u_a, v_b \ge 0$, and $u_a = 0$ / $v_b = 0$ on unmatched vertices as difference constraints over $y_a = -u_a$ and $v_b$; optimality of $M$ guarantees no negative cycle exists.

```mermaid
flowchart LR
  Frac["Fractional matching 0 <= x_e <= 1"] --> Cyc["Eliminate fractional even cycles"]
  Cyc --> Path["Shift alternating leaf-to-leaf paths"]
  Path --> Int["Integral matching w(M_int) >= w(x)"]
```

### Rounding: pseudocode
```text
ROUND(G, x):
  F = { e : 0 < x_e < 1 }                     // the fractional edges
  while F ≠ ∅:
      if F contains a cycle C:  Q = C          // even length: G is bipartite
      else:                     Q = a maximal path in the forest F (ends are leaves)
      label the edges of Q alternately  even, odd, even, ...
      if w(even) ≥ w(odd): raise even edges, lower odd edges
      else:                raise odd edges,  lower even edges
      ε = min( min over raised e of (1 − x_e),  min over lowered e of x_e )
      apply the shift by ε;  remove from F every edge that became 0 or 1
  return { e : x_e = 1 }
```

### Rounding: why it is correct
* **Loads are preserved inside Q.** Every internal vertex of $Q$ (all vertices, for a cycle) meets one raised and one lowered edge, so its load $\sum_{e \ni v} x_e$ is unchanged. A cycle in a bipartite graph has even length, so the alternation closes up consistently.
* **Path endpoints stay feasible.** An endpoint $v$ is a leaf of $F$, so it has exactly one fractional edge $e$. It cannot also have an edge with $x = 1$ (that would force $x_e = 0$), so its load is just $x_e < 1$, and raising $e$ to at most 1 is safe.
* **Weight never drops.** The change is $\varepsilon\,(w(\text{raised}) - w(\text{lowered})) \ge 0$ by the choice of side.
* **Progress.** The choice of $\varepsilon$ drives at least one edge of $Q$ to 0 or 1, so $F$ loses an edge per round: at most $|E|$ rounds. At the end every $x_e \in \{0,1\}$ and the loads are $\le 1$: an integral matching.

As a corollary, every vertex (extreme point) of the polytope of (P) is integral: a fractional vertex would lie strictly between the two points obtained by shifting $\pm\varepsilon$ along such a $Q$.

### Dual labels: the constraint graph
Put $y_a = -u_a$ for $a \in L$ and keep $v_b$ for $b \in R$; add a source $s$ standing for the value 0. Each constraint $X - Y \le c$ becomes an arc $Y \to X$ of weight $c$:

| Constraint | Difference form | Arc |
|---|---|---|
| $u_a + v_b \ge w_{ab}$ (every edge) | $y_a - v_b \le -w_{ab}$ | $b \to a$, weight $-w_{ab}$ |
| $u_a + v_b \le w_{ab}$ (matched edge) | $v_b - y_a \le w_{ab}$ | $a \to b$, weight $w_{ab}$ |
| $u_a \ge 0$, $v_b \ge 0$ | $y_a \le 0$, $0 - v_b \le 0$ | $s \to a$, $b \to s$, weight 0 |
| $u_a = 0$ ($a$ unmatched), $v_b = 0$ ($b$ unmatched) | $0 - y_a \le 0$, $v_b \le 0$ | $a \to s$, $s \to b$, weight 0 |

Run Bellman–Ford from $s$; the distances satisfy every constraint, giving $u_a = -d(a)$, $v_b = d(b)$. Matched edges are tight and unmatched vertices are 0, so $\sum u + \sum v = w(M)$. **Why no negative cycle when $M$ is optimal:** a cycle in this graph alternates non-matching arcs (weight $-w$) and matching arcs (weight $+w$), possibly passing through $s$ at unmatched vertices; its weight is $w(M\text{-edges on it}) - w(\text{other edges on it})$. A negative cycle therefore translates into an alternating cycle or path (ending at an unmatched vertex, or at a matched edge that is simply dropped) whose swap would increase $w(M)$ — impossible for a maximum-weight matching. So the procedure returns labels exactly when $M$ is optimal, and `None` otherwise.

## Worked example
**Rounding a cycle.** $L=\{a_1,a_2\}$, $R=\{b_1,b_2\}$, weights $a_1b_1 = 3$, $a_1b_2 = 1$, $a_2b_1 = 2$, $a_2b_2 = 5$, and $x_e = \tfrac12$ on all four edges (every load is 1). Fractional weight $= (3+1+2+5)/2 = 5.5$. The cycle $a_1 b_1 a_2 b_2 a_1$ has even edges $a_1b_1, a_2b_2$ (weight $3+5=8$) and odd edges $a_2b_1, a_1b_2$ (weight $2+1=3$). Raise even, lower odd, $\varepsilon = \tfrac12$: result $\{a_1b_1, a_2b_2\}$ of weight $8 \ge 5.5$. ✓

**Rounding a path.** $a_1 b_1 a_2$ with $x(a_1b_1) = 0.6$ (weight 4), $x(a_2b_1) = 0.4$ (weight 5); fractional weight $0.6\cdot 4 + 0.4 \cdot 5 = 4.4$. From the leaf $a_1$: even $= 4$, odd $= 5$, so raise $a_2b_1$; $\varepsilon = \min(1 - 0.4,\ 0.6) = 0.6$. Result $\{a_2b_1\}$, weight $5 \ge 4.4$. ✓

**Recovering labels.** $L=\{a_0,a_1,a_2\}$, $R=\{b_0,b_1\}$, edges $a_0b_0 = 4$, $a_0b_1 = 3$, $a_1b_0 = 6$, $a_2b_1 = 1$. The matching $M=\{a_0b_1, a_1b_0\}$ has weight 9 (the alternative $\{a_0b_0, a_2b_1\}$ has 5). Bellman–Ford gives $u = (0,0,0)$, $v = (6,3)$. Check: $a_0b_0$: $0+6 \ge 4$; $a_0b_1$: $0+3 = 3$ (tight, matched); $a_1b_0$: $0 + 6 = 6$ (tight, matched); $a_2b_1$: $0+3 \ge 1$; $a_2$ is unmatched with $u = 0$. Sum $= 9 = w(M)$. ✓ Calling the function with the worse matching $\{a_0b_0, a_2b_1\}$ returns `None`: its constraint graph has a negative cycle.

## Complexity
* **Fractional rounding**: $O(E)$ edges eliminated; simple DFS scanning runs in $O(E(V + E))$ (or $O(E)$ with amortized edge pointers).
* **Dual label recovery**: $O(VE)$ via Bellman–Ford difference constraints.

The constraint graph has $V + 1$ vertices and at most $2E + 2V$ arcs, so Bellman–Ford is $O(VE)$ for a connected input.

## When to use it
Whenever an LP solver returns a fractional bipartite matching that must be made integral without losing objective value, or when a primal [maximum matching](#/hopcroft_karp) needs an explicit dual optimality certificate.

The same "shift along an alternating cycle" idea proves integrality of the bipartite assignment polytope (Birkhoff–von Neumann) and appears in [LP rounding](#/lp_rounding_vertex_cover); the labels are the potentials maintained by the [Hungarian algorithm](#/hungarian).

## In this implementation
`round_fractional_matching` rounds arbitrary convex combinations of matchings and asserts integral validity and $\ge$ fractional weight; `dual_labels_from_matching` verifies non-negativity, edge dual feasibility, and zero duality gap against `hungarian::max_weight_assignment`.

Details from the Python mirror: rounding works in floating point with tolerance $10^{-11}$ (values within it of 0 or 1 are snapped), rebuilds the fractional subgraph each round and finds a cycle by DFS, otherwise walks a path from a degree-1 vertex; it returns the indices of edges with $x_e = 1$. `dual_labels_from_matching` uses integer weights, runs Bellman–Ford with early exit, and returns `None` if a final pass still relaxes an arc.

## Exam traps
* Rounding needs **bipartiteness**: in a triangle with $x_e = \tfrac12$ on each edge (fractional weight $1.5$ with unit weights) every matching has weight 1. Odd cycles break the alternation.
* At a path endpoint you may only *raise* the edge if the endpoint's load is below 1; that is why paths must end at leaves of the fractional subgraph.
* Complementary slackness forces $y_v = 0$ only on vertices left unmatched by an optimal matching, not on every vertex of degree 0 in $M$'s complement.
* Dual labels prove optimality; feasibility alone ($y_a + y_b \ge w_{ab}$) only gives an upper bound.

## Practice problems
1. A fractional matching on $K_{2,2}$ has $x = 0.3$ on $a_1b_1$ and $a_2b_2$, $x = 0.7$ on $a_1b_2$ and $a_2b_1$, with all weights 1 except $w(a_1b_1) = 4$. Round it.
   **Solution.** Fractional weight $0.3\cdot 4 + 0.3 + 0.7 + 0.7 = 2.9$. Cycle $a_1b_1a_2b_2a_1$ (even: $a_1b_1, a_2b_2$, weight 5; odd: weight 2). Raise even: $\varepsilon = \min(1-0.3, 1-0.3, 0.7, 0.7) = 0.7$, giving $\{a_1b_1, a_2b_2\}$ with weight $5 \ge 2.9$.

2. For edges $a_0b_0 = 2$, $a_0b_1 = 2$, $a_1b_0 = 3$, find a maximum-weight matching and optimal labels.
   **Solution.** Matchings: $\{a_0b_1, a_1b_0\}$ has weight 5, which beats any single edge. Labels with $u_{a_0} + v_{b_1} = 2$, $u_{a_1} + v_{b_0} = 3$, $u_{a_0} + v_{b_0} \ge 2$: e.g. $u = (0,0)$, $v = (3, 2)$; check $a_0b_0$: $0 + 3 \ge 2$. Sum $5$. ✓

3. Why does a negative cycle in the label constraint graph show that $M$ is not maximum?
   **Solution.** Arcs into $L$ come from non-matching edges (weight $-w$) and arcs into $R$ from matching edges (weight $+w$), with $s$-arcs of weight 0 at unmatched vertices or for the sign constraints. Following a negative cycle and translating it back gives an alternating cycle, or an alternating path whose ends are unmatched vertices or matched edges to be dropped, with $w(\text{non-}M\text{ edges}) > w(M \text{ edges})$. Swapping along it yields a heavier matching.
