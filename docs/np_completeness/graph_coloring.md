# Graph Coloring

## What it is
A **k-coloring** of an undirected graph assigns one of `k` colors to every vertex so that adjacent vertices get different colors. The **chromatic number** `χ(G)` is the smallest such `k`. Problem 34-3 studies the complexity: deciding **2-colorability is easy** (equivalent to bipartiteness), while deciding **k-colorability is NP-complete for every `k ≥ 3`**, which gives the decision form of the chromatic number problem. Colouring models any conflict-free assignment problem: exams to time slots, registers to variables, frequencies to transmitters.

**Formally** a $k$-coloring is $c : V \to \{1, \ldots, k\}$ with $c(u) \ne c(v)$ for every edge $uv$; each colour class is an *independent set*. $k$-COLOR $= \{\langle G\rangle : G$ has a $k$-coloring$\}$ and is in NP (certificate: $c$; check every edge, $O(V + E)$).

**Bounds worth knowing.** $\omega(G) \le \chi(G) \le \Delta(G) + 1$, where $\omega$ is the largest clique and $\Delta$ the maximum degree. Also $\chi(G) \ge n / \alpha(G)$ with $\alpha$ the largest independent set (each class has at most $\alpha$ vertices). The lower bounds can be far from tight: the Petersen graph has $\omega = 2$ but $\chi = 3$.

## How it works
* **k = 2:** run [BFS](#/breadth_first_search), alternating colors; a conflicting edge exposes an odd cycle. `O(V + E)`.
* **Greedy:** process vertices in any order, giving each the smallest color not used by its neighbours — never more than `Δ + 1` colors (and Brooks' theorem sharpens this to `Δ` except for cliques and odd cycles). Quality depends heavily on the order.
* **Exact:** backtracking assigns colors vertex by vertex, never skipping a fresh color (symmetry breaking). Exponential in the worst case, as expected for an NP-complete problem.
* **Hardness:** 3-coloring is NP-complete by reduction from [3-CNF-SAT](#/cnf_sat) using variable "triangles" and clause gadgets (see [reductions](#/np_reductions)).

```mermaid
flowchart LR
  A["G"] --> B{"k = 2 ?"}
  B -- yes --> BFS["BFS bipartite test: O(V+E)"]
  B -- "k ≥ 3" --> NPC["NP-complete: backtracking / heuristics"]
```

### Pseudocode
```text
TWO-COLOR(G)
  color[v] = NONE for all v
  for each vertex s with color[s] = NONE:          // every connected component
      color[s] = 0; enqueue s
      while queue not empty:
          u = dequeue
          for each neighbour v of u:
              if color[v] = NONE: color[v] = 1 − color[u]; enqueue v
              else if color[v] = color[u]: return NOT 2-COLORABLE
  return color

GREEDY(G, order)
  for u in order: color[u] = smallest c ≥ 0 not used by an already-coloured neighbour

K-COLOR-BACKTRACK(u)                 // vertices 0..n−1 in fixed order
  if u = n: return TRUE
  m = 1 + (largest colour used on vertices 0..u−1)  // allow at most one fresh colour
  for c = 0 to min(k, m + 1) − 1:
      if no earlier neighbour of u has colour c:
          color[u] = c; if K-COLOR-BACKTRACK(u + 1): return TRUE
  return FALSE
```

## Correctness
* **2-coloring ⇔ no odd cycle.** An odd cycle cannot alternate two colours. Conversely BFS gives each vertex the parity of its distance from $s$. If it finds an edge $uv$ with equal colours, $d(u)$ and $d(v)$ have equal parity, and the tree paths $s \leadsto u$, $s \leadsto v$ plus $uv$ form a closed walk of odd length $d(u) + d(v) + 1$, which contains an odd cycle. If no conflict is found, every edge was examined from at least one endpoint while both were coloured, so the colouring is proper.
* **Greedy uses at most $\Delta + 1$ colours.** When $u$ is coloured, at most $\deg(u) \le \Delta$ neighbours already have colours, so one of $0, \ldots, \Delta$ is free.
* **Some order makes greedy optimal**: list the vertices class by class of an optimal colouring; greedy then never exceeds $\chi$. Finding such an order is as hard as colouring itself.
* **Backtracking symmetry breaking.** Renaming colours maps colourings to colourings, so we may require colours to appear in first-use order (vertex 0 gets 0, a new colour is always the next unused number). This removes up to $k!$ equivalent branches without losing any solution.

**Why 3-COLOR is hard (outline).** The standard proof from 3-CNF-SAT builds a "palette" triangle whose colours are read as TRUE, FALSE and BASE; each variable becomes an edge $x_i - \lnot x_i$ whose endpoints are both joined to BASE, so one of them is TRUE and the other FALSE; and each clause gets a small gadget attached to its three literal vertices and to the palette that is 3-colourable exactly when at least one of those literals is TRUE. The graph has $O(n + m)$ vertices. Then $k \ge 4$ follows by adding $k - 3$ new vertices joined to everything.

## Worked example
**BFS 2-coloring.** Hexagon $0\text{–}1\text{–}2\text{–}3\text{–}4\text{–}5\text{–}0$ plus chord $03$. From 0 (colour 0): neighbours 1, 5, 3 get colour 1; from 1, vertex 2 gets 0; from 5, vertex 4 gets 0; every later check passes (e.g. edge $32$: colours 1 and 0). Result $(0,1,0,1,0,1)$: bipartite. Replace the chord by $02$: from 0, vertices 1, 5, 2 get colour 1; dequeuing 1 finds neighbour 2 also coloured 1 → conflict, exposing the triangle $0,1,2$; $\chi = 3$.

**Greedy order matters.** The "crown" graph on $u_0..u_3, v_0..v_3$ with $u_i v_j$ an edge iff $i \ne j$ is bipartite ($\chi = 2$). Order $u_0, u_1, u_2, u_3, v_0, \ldots$ uses 2 colours. Order $u_0, v_0, u_1, v_1, \ldots$: $u_0, v_0$ get 0 (not adjacent); $u_1$ sees $v_0$ → 1, $v_1$ sees $u_0$ (0) → 1; $u_2$ sees $v_0, v_1$ → 2; … $u_3, v_3$ get 3. **4 colours** — in general $n$ colours for a $2n$-vertex bipartite graph.

**Exact search proves a lower bound.** Wheel $W_5$: hub 0 joined to the 5-cycle $1..5$. Try $k = 3$: the hub takes colour 0, so the rim must be coloured from $\{1, 2\}$ — impossible for an odd cycle; backtracking exhausts and returns `None`. With $k = 4$ it finds $(0,1,2,1,2,3)$. So $\chi(W_5) = 4$ although $\omega(W_5) = 3$.

## Complexity
2-coloring `O(V + E)`; greedy `O(V + E)` (with bitmasks); exact coloring exponential — about `O(k^V)` naively.
Greedy is $O(V + E)$ if each vertex marks its neighbours' colours in a scratch array of size $\deg(u) + 1$. Backtracking explores at most $k^V$ leaves (fewer with symmetry breaking) and checks $O(\deg u)$ per node; computing $\chi$ by trying $k = 1, 2, \ldots$ multiplies this by at most $\chi$. Better exact bounds exist (about $2^n \mathrm{poly}(n)$ by inclusion–exclusion), still exponential.

## When to use it
Register allocation (interference graphs), timetabling, map coloring (planar graphs need ≤ 4 colors), frequency assignment. Practical solvers use DSATUR, SAT solvers or ILP.

## In this implementation
Tests compare the backtracking solver against exhaustive enumeration of all `kⁿ` colorings on 150 random graphs, the `Δ + 1` bound for the greedy rule over random orders, and the classical values for cycles, cliques and the Petersen graph (`χ = 3`). Graphs are adjacency lists; `two_color` returns a 0/1 list or `None`, `k_coloring` returns colours $0..k-1$ or `None`, and `chromatic_number` tries $k = 1, 2, \ldots$ in turn.

## Exam traps
* Greedy's $\Delta + 1$ is an *upper bound* on what greedy uses, not an approximation ratio to $\chi$: on the crown graph greedy can use $n$ colours where 2 suffice.
* $\chi \ge \omega$ is not equality; triangle-free graphs can need many colours.
* "2-COLOR is in P, so 3-COLOR should be too" — no: the jump from 2 to 3 is exactly where NP-completeness starts (compare 2-SAT vs 3-SAT).
* Planar 3-colourability is still NP-complete; the four-colour theorem only settles $k = 4$ for planar graphs.

## Practice problems
1. Prove that every tree with at least one edge has $\chi = 2$.
   **Solution.** A tree has no cycles, hence no odd cycle, so it is bipartite: $\chi \le 2$. An edge forces two different colours: $\chi \ge 2$. (Or: colour by depth parity from any root.)
2. Give $\chi(C_n)$ and $\chi(K_n)$ and say what greedy does on each in any order.
   **Solution.** $\chi(C_n) = 2$ for even $n$, 3 for odd $n$; $\chi(K_n) = n$. On $K_n$ greedy always uses $n$ colours (optimal). On $C_n$ greedy uses at most $\Delta + 1 = 3$; for even $n$ a bad order can use 3: on $C_6$ the order $0, 3, 2, 1, \ldots$ gives $0 \mapsto 0$, $3 \mapsto 0$, $2 \mapsto 1$, and then 1 sees colours 0 and 1 and takes 2.
3. Reduce 3-COLOR to 4-COLOR.
   **Solution.** Add one vertex $a$ adjacent to every vertex. $a$'s colour appears nowhere else, so $G + a$ is 4-colourable iff $G$ is 3-colourable. $O(V)$ new edges; brute-force checked on 150 random graphs.
