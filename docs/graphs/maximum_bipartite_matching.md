# Maximum Bipartite Matching via Flow

## What it is
A **matching** in an undirected graph is a set of edges no two of which share a vertex. In a **bipartite** graph `G = (L ∪ R, E)` (think workers and jobs) a *maximum matching* contains as many edges as possible. Section 26.3 shows it is a special case of maximum flow.

A *maximum* matching has the largest possible size; a *maximal* matching merely cannot be extended by adding an edge (greedy gives one, possibly only half the maximum size). A matching is **perfect** if it covers every vertex, and **$L$-perfect** if it covers every vertex of $L$.

## How it works
Build a flow network `G'`: add a source `s` with an edge `s → l` of capacity 1 for every `l ∈ L`, a sink `t` with `r → t` of capacity 1 for every `r ∈ R`, and direct each original edge `l → r` with capacity 1. Then:
* every matching `M` yields a flow of value `|M|`;
* the **Integrality theorem** (Theorem 26.10) says that when all capacities are integers, [Ford–Fulkerson](#/ford_fulkerson) finds an *integral* maximum flow, so each edge carries 0 or 1 unit and the saturated middle edges form a matching of size `|f|`.

```mermaid
flowchart LR
  s((s)) --> L1((L1)) & L2((L2)) & L3((L3))
  L1 --> R1((R1))
  L2 --> R1
  L2 --> R2((R2))
  L3 --> R2
  R1 --> t((t))
  R2 --> t
```

### Pseudocode
```text
MAX-BIPARTITE-MATCHING(G = (L ∪ R, E)):
  V' = L ∪ R ∪ {s, t}
  E' = {(s,l) : l ∈ L} ∪ {(l,r) : {l,r} ∈ E} ∪ {(r,t) : r ∈ R}, every capacity 1
  f = FORD-FULKERSON(G', s, t)              // integral by the integrality theorem
  return { (l,r) ∈ E : f(l,r) = 1 }
```

## Correctness
**Lemma (matchings ↔ integral flows).**
* *Matching ⇒ flow.* Given $M$, send one unit along $s \to l \to r \to t$ for each $(l,r) \in M$. Because no two matching edges share an endpoint, every edge of $G'$ carries at most 1 and conservation holds; the value is $|M|$.
* *Integral flow ⇒ matching.* Let $f$ be an integral flow. Each $l \in L$ has a single incoming edge of capacity 1, so at most one unit enters $l$, and by conservation at most one middle edge out of $l$ carries flow (each carries 0 or 1). Symmetrically each $r$ has one outgoing edge of capacity 1, so at most one middle edge into $r$ carries flow. Hence $M = \{(l,r): f(l,r) = 1\}$ is a matching, and $|M| = |f|$: the net flow across the cut $(\{s\} \cup L,\ R \cup \{t\})$ equals $|f|$, and the only edges crossing it are the middle edges.

**Integrality theorem.** With integer capacities Ford–Fulkerson keeps all flow values integral (every bottleneck is an integer), so it returns an integral maximum flow. By the lemma, a maximum flow corresponds to a matching of the same size and no matching can exceed the max flow: $|M^*| = |f^*|$.

**Augmenting paths in $G'$ are alternating paths in $G$.** A residual path $s \to l_1 \to r_1 \to l_2 \to r_2 \to \dots \to r_k \to t$ uses forward middle edges (unmatched edges) and backward middle edges $r_i \to l_{i+1}$ (cancelling matched edges); it is exactly an augmenting path for $M$ as in [Hopcroft–Karp](#/hopcroft_karp).

**Hall's theorem (via min cut).** $G$ has an $L$-perfect matching iff $|N(X)| \ge |X|$ for every $X \subseteq L$, where $N(X)$ is the set of neighbours. Necessity is immediate (the partners of $X$ are $|X|$ distinct vertices of $N(X)$); sufficiency follows from max-flow min-cut by examining a minimum cut of $G'$ in which the middle edges are given infinite capacity.

**König's theorem.** In a bipartite graph, maximum matching size = minimum vertex cover size; it follows from the same min cut with infinite middle capacities (the vertices $(L \cap T) \cup (R \cap S)$ of a finite min cut form a cover of size equal to the cut).

## Worked example
$L = \{l_0, l_1, l_2\}$, $R = \{r_0, r_1, r_2\}$, edges (in input order) $l_0r_0$, $l_0r_1$, $l_1r_0$, $l_2r_1$, $l_2r_2$. Edmonds–Karp on $G'$:

```text
#  augmenting path in G'                               matching after augmenting
1  s → l0 → r0 → t                                     {l0r0}
2  s → l2 → r1 → t                                     {l0r0, l2r1}
3  s → l1 → r0 → l0 → r1 → l2 → r2 → t                 {l1r0, l0r1, l2r2}
```
Path 3 uses the residual edges $r_0 \to l_0$ and $r_1 \to l_2$ backwards: it un-matches $l_0r_0$ and $l_2r_1$ and matches $l_1r_0$, $l_0r_1$, $l_2r_2$. In $G$ this is the alternating path $l_1 - r_0 = l_0 - r_1 = l_2 - r_2$. The result is perfect (size 3), so it is maximum. The implementation returns `[(0,1), (1,0), (2,2)]`.

## Complexity
`O(V·E)`: the flow value is at most `min(|L|, |R|) = O(V)` and each augmentation costs `O(E)`. [Hopcroft–Karp](#/hopcroft_karp) improves it to `O(E √V)`.

Size of $G'$: $|V'| = |V| + 2$ and $|E'| = |E| + |V|$; for a graph without isolated vertices $|E| \ge |V|/2$, so $|E'| = O(E)$. Using the generic $O(E'|f^*|)$ bound with $|f^*| \le |V|/2$ gives $O(VE)$, regardless of whether paths are found by BFS or DFS.

## When to use it
Assigning workers to jobs, students to projects, organ donors to recipients, scheduling. By König's theorem the size of a maximum matching equals the size of a minimum vertex cover in a bipartite graph (and Hall's theorem tells exactly when a left-perfect matching exists).

Reductions built on it: [minimum path cover](#/min_path_cover), weighted versions via the [Hungarian algorithm](#/hungarian) and [min-cost flow](#/min_cost_flow).

## In this implementation
Reuses the paired-edge `FlowNetwork` of the [Edmonds–Karp module](#/ford_fulkerson); results are validated as matchings and compared with exhaustive search.

`maximum_matching(left, right, edges)` numbers left vertices $0..L-1$, right vertices $L..L+R-1$, then $s = L+R$, $t = L+R+1$, keeps the id of each middle edge, and returns the sorted list of input pairs `(l, r)` whose middle edge carries flow 1.

## Exam traps
* All three edge groups need capacity 1; the $s \to l$ and $r \to t$ capacities are what enforce "at most one partner".
* Edges are directed from $L$ to $R$ only; an undirected flow edge would allow nonsense.
* The integrality theorem is what turns a max **flow** into a **matching**; a fractional max flow need not be a matching.
* The bound is $O(VE)$ because $|f^*| \le |V|/2$, not because of Edmonds–Karp's $O(VE^2)$.
* Hall's condition is about every subset $X$ of one side; checking single vertices is not enough.

## Practice problems
1. $L = \{a,b,c\}$, $R = \{x,y,z\}$, edges $a$–$x$, $b$–$x$, $b$–$y$, $c$–$x$. Find a maximum matching and a Hall violator or minimum vertex cover that proves optimality.
   **Solution.** $\{a\text{–}x, b\text{–}y\}$, size 2. $X = \{a, c\}$ has $N(X) = \{x\}$, so no $L$-perfect matching exists. Vertex cover $\{x, b\}$ (size 2) touches every edge, so by weak duality no matching exceeds 2.

2. Show that the cut $(\{s\} \cup L,\ R \cup \{t\})$ in $G'$ always has capacity equal to the number of edges of $G$, and explain why the min cut is usually much smaller.
   **Solution.** The only edges from $\{s\} \cup L$ to $R \cup \{t\}$ are the middle edges, each of capacity 1, so the capacity is $|E|$. The cut $(\{s\}, \text{rest})$ has capacity $|L|$ and $(V' - \{t\}, \{t\})$ has capacity $|R|$; the minimum cut equals $|M^*| \le \min(|L|,|R|)$.

3. How would you model "each worker $l$ can take up to $k_l$ jobs and each job needs exactly one worker"?
   **Solution.** Set the capacity of $s \to l$ to $k_l$ and keep the others at 1. An integral max flow assigns each job at most one worker and each worker at most $k_l$ jobs; all jobs are covered iff the max flow equals $|R|$.
