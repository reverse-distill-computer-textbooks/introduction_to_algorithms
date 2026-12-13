# Graph Algorithms

## Introduction
Graphs model anything made of objects and connections: road maps, social networks, software dependencies, internet routing, airline schedules, and matching students to internships. Part VI is the largest part of CLRS because graph problems vary wildly depending on three details: are edges **directed**, do they have **weights** (possibly negative?), and are you asking for **reachability**, **cheapest connection**, **shortest path**, or **maximum throughput**?

## Learning outcomes
After working through this page and the linked algorithm pages you should be able to:
- choose a representation and a traversal for a graph problem and justify the $\Theta(V+E)$ or $\Theta(V^2)$ cost;
- state and prove the key structural theorems (BFS distances, parenthesis/white-path theorems, cut property, relaxation properties, max-flow min-cut);
- run BFS, DFS, topological sort, SCC, Kruskal, Prim, Bellman–Ford, Dijkstra, Floyd–Warshall, Johnson and Edmonds–Karp by hand on small inputs;
- pick the right shortest-path algorithm from the edge-weight and cycle structure, and detect negative cycles;
- model problems as flows or matchings (vertex splitting, super-source/sink, bipartite reductions) and read a min cut off the residual network.

## What Problem Is It Solving?
- **Graph representation & traversal:** Store sparse vs. dense graphs ([Graph Representations](#/graph_representations)), visit nodes level-by-level ([BFS](#/breadth_first_search)) or depth-first ([DFS](#/depth_first_search)), order dependencies ([Topological Sort](#/topological_sort)), collapse cycles ([Strongly Connected Components](#/strongly_connected_components)), and find single points of failure ([Biconnected Components](#/biconnected_components)).
- **Minimum Spanning Trees (MST):** Connect all $V$ vertices in an undirected weighted graph with minimum total wire/road cost ([Kruskal](#/mst_kruskal), [Prim](#/mst_prim), [Borůvka](#/boruvka), [Bottleneck Spanning Trees](#/bottleneck_spanning_tree)).
- **Single-Source & All-Pairs Shortest Paths (SSSP / APSP):** Find fastest routes from one source or between every pair of vertices ([Dijkstra](#/dijkstra), [DAG Shortest Paths](#/dag_shortest_paths), [Bellman-Ford](#/bellman_ford), [Floyd-Warshall](#/floyd_warshall), [Johnson](#/johnson), [Closed-Semiring Paths](#/semiring_paths)).
- **Network Flow & Min-Cut:** Route maximum traffic from source $s$ to sink $t$ respecting edge capacities, or find minimum bottlenecks ([Ford-Fulkerson / Edmonds-Karp](#/ford_fulkerson), [Push-Relabel](#/push_relabel), [Widest Augmenting Path](#/widest_augmenting_path), [Global Min-Cut](#/global_min_cut), [Project Selection](#/project_selection_closure)).
- **Bipartite Matching & Assignment (4th ed. Ch. 25):** Pair two groups optimally—unweighted max pairs ([Hopcroft-Karp](#/hopcroft_karp)), min-cost pairing ([Hungarian](#/hungarian)), or preference stability ([Stable Matching](#/stable_matching)).

```mermaid
flowchart TD
  G{"Graph Problem"} --> T["Traversal / Structure\nBFS (unweighted dist) · DFS (cycles, SCC, topo)"]
  G --> MST["Connect All Nodes\nKruskal (sparse) · Prim (dense)"]
  G --> SP{"Shortest Path Weights?"}
  SP -->|DAG| DAG["DAG-SP: O(V + E)"]
  SP -->|Non-negative| DIJ["Dijkstra: O((V+E) lg V)"]
  SP -->|Negative edges allowed| BF["Bellman-Ford: O(VE)"]
  SP -->|All Pairs| AP["Floyd-Warshall O(V³) vs Johnson O(V² lg V + VE)"]
  G --> FL["Throughput / Pairing\nEdmonds-Karp · Push-Relabel · Hopcroft-Karp"]
```

## Algorithms & Trade-Offs

| Family / Comparison | Complexity | Key Condition / Assumption | Trade-Off |
|---|---|---|---|
| **Adjacency List** vs. **Matrix** ([Representations](#/graph_representations)) | $\Theta(V+E)$ space vs. $\Theta(V^2)$ space | Sparse ($E \ll V^2$) vs. Dense | Lists save huge memory and traverse neighbors fast; matrices check edge `(u,v)` in $O(1)$ and power algebraic methods ([APSP Matrix Mult](#/apsp_matrix_mult)). |
| [BFS](#/breadth_first_search) vs. [DFS](#/depth_first_search) | Both $\Theta(V + E)$ | Unweighted graphs | BFS guarantees shortest hop-count paths (uses a queue, higher memory on wide graphs); DFS reveals graph structure (cycles, topological order, articulation points, SCCs) via timestamps. |
| [Kruskal](#/mst_kruskal) vs. [Prim](#/mst_prim) | $O(E \lg E)$ vs. $O(E \lg V)$ (binary heap) / $O(E + V \lg V)$ (Fib) | Undirected connected weighted graph | Kruskal sorts edges and uses [Union-Find](#/disjoint_set) (great for sparse graphs or pre-sorted edges); Prim grows one tree outward (wins on dense graphs with adjacency arrays or Fibonacci heaps). |
| [DAG-SP](#/dag_shortest_paths) vs. [Dijkstra](#/dijkstra) vs. [Bellman-Ford](#/bellman_ford) | $O(V+E)$ vs. $O((V+E)\lg V)$ vs. $O(VE)$ | Acyclic vs. $w \ge 0$ vs. arbitrary $w$ | Never pay $O(VE)$ unless negative weights can occur! Dijkstra's greedy lock-in breaks on negative edges; DAG-SP handles negative weights in linear time when acyclic (plus solves [Difference Constraints](#/difference_constraints) & [Arbitrage](#/arbitrage) with Bellman-Ford). |
| [Floyd-Warshall](#/floyd_warshall) vs. [Johnson](#/johnson) | $\Theta(V^3)$ vs. $O(V^2 \lg V + VE)$ | All-pairs shortest paths | Floyd-Warshall is 5 lines of triple-loop DP with tiny constants—best for dense graphs. Johnson reweights once with Bellman-Ford then runs $V$ Dijkstras—much faster on sparse graphs. |
| [Edmonds-Karp](#/ford_fulkerson) vs. [Push-Relabel](#/push_relabel) vs. [Capacity Scaling](#/scaling_max_flow) | $O(VE^2)$ vs. $O(V^3)$ vs. $O(E^2 \lg C)$ | Integer/real capacities | Edmonds-Karp is easy to debug and understand via BFS augmenting paths; Push-Relabel works locally on preflows and dominates in practice on dense/large networks. |
| [Hopcroft-Karp](#/hopcroft_karp) vs. [Hungarian](#/hungarian) vs. [Stable Matching](#/stable_matching) | $O(E\sqrt{V})$ vs. $O(V^3)$ vs. $O(n^2)$ | Bipartite matching | Hopcroft-Karp finds max cardinality; Hungarian optimizes total edge weight; Gale-Shapley optimizes mutual ranked *stability* (note: proposer-optimal, not weight-maximizing). |

## Quick Rules of Thumb for CS Students
- **Always classify the graph first:** Directed vs. undirected, cyclic vs. DAG, positive vs. negative weights immediately narrows your choice to 1–2 textbook algorithms.
- **Don't confuse MST with Shortest Path:** A Minimum Spanning Tree minimizes the *sum of all edges* to connect everyone; a Shortest-Path Tree minimizes distance *from one root* $s$. They are often different trees!
- **Max-Flow Min-Cut is a modeling superpower:** Dozens of seemingly unrelated puzzles ([Bipartite Matching](#/maximum_bipartite_matching), [Escape Problem](#/escape_problem), [Project Selection](#/project_selection_closure), [Min Path Cover](#/min_path_cover)) reduce directly to max flow.

## Notation and representations
A graph is $G=(V,E)$; we write $V$ and $E$ for $|V|$ and $|E|$ inside $O(\cdot)$. Undirected: $E\le\binom{V}{2}$ and $\sum_v\deg(v)=2E$ (handshake lemma). Directed: $E\le V(V-1)$ and $\sum_v\text{out-deg}(v)=E$. A graph is *sparse* when $E=O(V)$ and *dense* when $E=\Theta(V^2)$.

| operation | adjacency list | adjacency matrix |
|---|---|---|
| space | $\Theta(V+E)$ | $\Theta(V^2)$ |
| is $(u,v)$ an edge? | $O(\deg u)$ | $O(1)$ |
| list neighbours of $u$ | $\Theta(\deg u)$ | $\Theta(V)$ |
| traverse whole graph | $\Theta(V+E)$ | $\Theta(V^2)$ |

Every bound in this Part assumes adjacency lists unless it says otherwise. Weights are stored with the list entries (or in the matrix, with $\infty$ for "no edge"). See [Graph Representations](#/graph_representations).

## Elementary graph algorithms
**BFS** ([page](#/breadth_first_search)) uses a FIFO queue and computes $d[v]=\delta(s,v)$, the fewest-edge distance. The proof rests on two facts: $d[v]\ge\delta(s,v)$ always, and the queue holds at most two consecutive distance values in order, so vertices are discovered in non-decreasing distance. Non-tree edges in an undirected BFS join levels differing by at most one ([BFS edge classification](#/bfs_edge_classification)).

**DFS** ([page](#/depth_first_search)) gives every vertex an interval $[d[v],f[v]]\subseteq[1,2V]$.
* *Parenthesis theorem:* two intervals are disjoint or nested; nested iff ancestor/descendant.
* *White-path theorem:* $v$ becomes a descendant of $u$ iff at time $d[u]$ there is a path of white vertices from $u$ to $v$.
* *Edge kinds:* tree (to white), back (to gray), forward/cross (to black; forward if $d[u]<d[v]$). Undirected graphs have only tree and back edges.
* *Acyclicity:* a directed graph is a DAG iff DFS finds no back edge.

**Topological sort** ([page](#/topological_sort)): in a DAG, every edge $(u,v)$ has $f[v]<f[u]$, so listing vertices by decreasing finish time orders every edge left to right. Kahn's alternative repeatedly removes an in-degree-0 vertex. Both are $\Theta(V+E)$.

**Strongly connected components** ([page](#/strongly_connected_components)): maximal sets of mutually reachable vertices. The *component graph* $G^{SCC}$ (contract each SCC) is a DAG. Kosaraju's algorithm: (1) DFS on $G$ to get finish times; (2) compute $G^T$ (reverse all edges); (3) DFS on $G^T$, starting each tree at the unvisited vertex of largest $f$; each tree is one SCC. *Why:* for SCCs $C\ne C'$ with an edge $C\to C'$, the largest finish time in $C$ exceeds that in $C'$. So step 3 starts in a "source" SCC of $G$, which is a "sink" SCC of $G^T$, and cannot leak into other components. Tarjan's one-pass algorithm uses low-links like [biconnected components](#/biconnected_components).

## Minimum spanning trees
For a connected undirected weighted graph, an MST is a spanning tree of minimum total weight; it has exactly $V-1$ edges.

**Generic method** ([page](#/generic_mst)): grow a set $A$ that is always a subset of some MST, adding a *safe* edge each step. **Safe-edge theorem (cut property):** if $A$ is contained in some MST, $(S,V\setminus S)$ is a cut that *respects* $A$ (no edge of $A$ crosses it), and $(u,v)$ is a *light* edge crossing the cut, then $(u,v)$ is safe for $A$. *Proof sketch:* take an MST $T\supseteq A$ without $(u,v)$; the path in $T$ from $u$ to $v$ crosses the cut at some edge $(x,y)\notin A$; $T'=T-(x,y)+(u,v)$ is a spanning tree with $w(T')\le w(T)$, so $T'$ is an MST containing $A\cup\{(u,v)\}$. **Cycle property:** the unique heaviest edge of any cycle is in no MST. With distinct weights the MST is unique.

* **Kruskal** ([page](#/mst_kruskal)): sort edges, add each edge joining two different trees (union-find, [disjoint sets](#/disjoint_set)). Cut = one tree versus the rest. $O(E\lg E)=O(E\lg V)$.
* **Prim** ([page](#/mst_prim)): grow one tree from a root; key$[v]$ = lightest edge from the tree to $v$; extract the minimum key. Cut = tree versus the rest. Binary heap $O(E\lg V)$; Fibonacci heap $O(E+V\lg V)$; array $O(V^2)$.
* **Borůvka** ([page](#/boruvka)): all components pick their lightest outgoing edge at once; $O(\lg V)$ rounds.
* Variants: [bottleneck spanning trees](#/bottleneck_spanning_tree) (every MST minimises the heaviest edge), [reverse-delete and other candidates](#/alternative_mst), [mergeable-heap MST](#/mst_mergeable_heaps).

## Single-source shortest paths
$w(p)=\sum$ edge weights; $\delta(s,v)=\min_p w(p)$, $\infty$ if unreachable, $-\infty$ if a negative cycle lies on some $s\leadsto v$ path.

**Optimal substructure:** subpaths of shortest paths are shortest paths (otherwise splice in a shorter one). With no negative cycle reachable, shortest paths can be taken simple, so they have at most $V-1$ edges. Shortest paths cannot contain positive cycles; zero-weight cycles can be removed.

**Relaxation** is the only operation that changes estimates: `RELAX(u,v)`: if $d[u]+w(u,v)<d[v]$ then $d[v]\leftarrow d[u]+w(u,v)$, $\pi[v]\leftarrow u$. After `INITIALIZE-SINGLE-SOURCE`:
1. *Triangle inequality:* $\delta(s,v)\le\delta(s,u)+w(u,v)$.
2. *Upper bound:* $d[v]\ge\delta(s,v)$ always; once equal it never changes.
3. *No-path:* unreachable ⇒ $d[v]=\infty$ forever.
4. *Convergence:* if $s\leadsto u\to v$ is shortest and $d[u]=\delta(s,u)$ before relaxing $(u,v)$, then $d[v]=\delta(s,v)$ after.
5. *Path relaxation:* relaxing the edges of a shortest path in order (other relaxations interleaved) makes the last estimate exact.
6. *Predecessor subgraph:* once all estimates are exact, $\pi$ forms a shortest-paths tree.

The algorithms are different *schedules* of relaxations that guarantee property 5:
* **Bellman–Ford** ([page](#/bellman_ford)): relax all edges $V-1$ times — any shortest path's edges get relaxed in order. Extra pass detects negative cycles. $\Theta(VE)$.
* **DAG shortest paths** ([page](#/dag_shortest_paths)): relax out-edges of vertices in topological order — each path's edges appear in order. $\Theta(V+E)$, any weights; longest paths by negation (critical path).
* **Dijkstra** ([page](#/dijkstra)): non-negative weights; extract the minimum-estimate vertex and relax its out-edges. Proof uses $\delta(s,y)\le\delta(s,u)$ for $y$ before $u$ on a path, which needs $w\ge0$. Binary heap $O((V+E)\lg V)$, Fibonacci $O(V\lg V+E)$, array $O(V^2)$, [buckets](#/dial_dijkstra) $O(E+WV)$ for integer weights $\le W$.

**Difference constraints** ([page](#/difference_constraints)): $x_j-x_i\le b$ becomes edge $v_i\to v_j$ with weight $b$, plus a source with 0-edges; feasible iff no negative cycle, and $x_i=\delta(v_0,v_i)$ is a solution. **Arbitrage** ([page](#/arbitrage)): weights $-\ln R$ turn a profitable product into a negative cycle. Related pages: [bitonic paths](#/bitonic_shortest_paths), [Yen's ordering](#/yen_bellman_ford), [Gabow scaling](#/gabow_scaling), [minimum mean cycle](#/minimum_mean_cycle).

## All-pairs shortest paths
Input: weight matrix $W$ ($0$ diagonal, $\infty$ for non-edges); output $D=(\delta(i,j))$ and predecessor matrix $\Pi$.
* **Matrix multiplication** ([page](#/apsp_matrix_mult)): $\ell^{(m)}_{ij}=\min_k(\ell^{(m-1)}_{ik}+w_{kj})$ — paths of at most $m$ edges; (min,+) product; $\Theta(V^4)$, or $\Theta(V^3\lg V)$ by repeated squaring.
* **Floyd–Warshall** ([page](#/floyd_warshall)): $d^{(k)}_{ij}=\min\bigl(d^{(k-1)}_{ij},\,d^{(k-1)}_{ik}+d^{(k-1)}_{kj}\bigr)$, $d^{(0)}=W$ — paths whose intermediate vertices lie in $\{1,\dots,k\}$. Either the best such path avoids $k$, or it passes through $k$ once, splitting into two paths with intermediates in $\{1,\dots,k-1\}$. $\Theta(V^3)$ time, $\Theta(V^2)$ space (in place). A negative diagonal entry at the end reveals a negative cycle. **Transitive closure** is the same recurrence with OR/AND (Warshall); incremental insertion is on [dynamic transitive closure](#/dynamic_transitive_closure).
* **Johnson** ([page](#/johnson)): add a vertex $q$ with 0-edges to all, run Bellman–Ford to get $h(v)=\delta(q,v)$, reweight $\hat w(u,v)=w(u,v)+h(u)-h(v)\ge0$ (triangle inequality), run Dijkstra from every vertex, and undo: $\delta(u,v)=\hat\delta(u,v)-h(u)+h(v)$. Reweighting preserves shortest paths because every $u\leadsto v$ path changes by the same $h(u)-h(v)$ (telescoping). $O(V^2\lg V+VE)$ with Fibonacci heaps.
* General framework: [closed semirings](#/semiring_paths).

## Maximum flow
**Flow network:** directed $G$, capacities $c(u,v)\ge0$ ($c=0$ for non-edges), source $s$, sink $t$; no antiparallel edges (split one with an extra vertex if needed). A **flow** satisfies the *capacity constraint* $0\le f(u,v)\le c(u,v)$ and *flow conservation* $\sum_v f(v,u)=\sum_v f(u,v)$ for $u\ne s,t$. Its value is $|f|=\sum_v f(s,v)-\sum_v f(v,s)$. Several sources/sinks: add a super-source and super-sink with infinite capacities.

**Residual network** $G_f$: residual capacity $c_f(u,v)=c(u,v)-f(u,v)$ for an edge, and $c_f(v,u)=f(u,v)$ for its reverse (sending back cancels flow). An **augmenting path** is an $s\leadsto t$ path in $G_f$; its bottleneck $c_f(p)=\min c_f$ along it can be added, increasing $|f|$ by $c_f(p)$.

**Cuts.** A cut $(S,T)$ has $s\in S$, $t\in T$; capacity $c(S,T)=\sum_{u\in S,v\in T}c(u,v)$ (forward edges only); net flow across it is $f(S,T)=\sum_{S\to T}f-\sum_{T\to S}f=|f|$ for every cut. Hence $|f|\le c(S,T)$ for every flow and cut (weak duality).

**Max-flow min-cut theorem.** The following are equivalent: (1) $f$ is a maximum flow; (2) $G_f$ has no augmenting path; (3) $|f|=c(S,T)$ for some cut. *Proof:* (1)⇒(2): an augmenting path would increase $|f|$. (2)⇒(3): let $S$ be the vertices reachable from $s$ in $G_f$; then $t\notin S$, every $S\to T$ edge is saturated and every $T\to S$ edge carries 0, so $|f|=f(S,T)=c(S,T)$. (3)⇒(1): no flow exceeds any cut's capacity. So the min cut is read off as "everything reachable from $s$ in the final residual network".

**Ford–Fulkerson** ([page](#/ford_fulkerson)): augment along any path until none exists. With integer capacities each augmentation adds $\ge1$: $O(E\,|f^*|)$ time; with irrational capacities it may not terminate. **Integrality theorem:** integer capacities ⇒ an integer-valued maximum flow exists (and Ford–Fulkerson finds one). **Edmonds–Karp:** choose shortest augmenting paths (BFS). Residual distances $\delta_f(s,v)$ never decrease, and each edge can be *critical* (the bottleneck) at most $V/2$ times, because between two criticalities its distance from $s$ grows by 2. With $O(E)$ edges that gives $O(VE)$ augmentations of $O(E)$ each: $O(VE^2)$. **Push-relabel** ([page](#/push_relabel)) keeps a preflow and heights, pushing excess downhill: $O(V^2E)$ generic, $O(V^3)$ relabel-to-front. Others: [capacity scaling](#/scaling_max_flow), [widest augmenting path](#/widest_augmenting_path), [updating a max flow](#/updating_max_flow), [min-cost flow](#/min_cost_flow).

**Modelling tricks:** vertex capacities by splitting $v$ into $v_{in}\to v_{out}$ ([escape problem](#/escape_problem)); undirected edges as two directed edges; lower bounds by circulation reductions; closure/selection problems as min cuts ([project selection](#/project_selection_closure)); [global min cut](#/global_min_cut) without fixed $s,t$.

## Bipartite matching
A **matching** is a set of edges with no shared endpoint. **Reduction to flow** ([page](#/maximum_bipartite_matching)): $s\to$ every left vertex, every right vertex $\to t$, left-to-right edges directed, all capacities 1; by integrality, a maximum integer flow is a maximum matching, found in $O(VE)$ by Ford–Fulkerson since $|f^*|\le V/2$.
* **Berge:** a matching is maximum iff there is no augmenting path (alternating path between two unmatched vertices). **Hopcroft–Karp** ([page](#/hopcroft_karp)) augments along a maximal set of vertex-disjoint shortest augmenting paths per phase; $O(\sqrt V)$ phases ⇒ $O(E\sqrt V)$.
* **Hall's theorem:** a bipartite graph has a matching saturating the left side $L$ iff $|N(S)|\ge|S|$ for every $S\subseteq L$. **König:** in bipartite graphs, maximum matching size = minimum vertex cover size (max-flow min-cut in disguise).
* **Assignment problem** (minimum-weight perfect matching): [Hungarian algorithm](#/hungarian), $O(V^3)$, maintaining feasible vertex labels (LP duality). **Stable matching** ([page](#/stable_matching)): Gale–Shapley proposals terminate after at most $n^2$ proposals with a stable matching that is optimal for the proposing side.
* Related: [minimum path cover](#/min_path_cover) in DAGs via matching, [fractional matching](#/fractional_bipartite_matching).

## Common mistakes / exam traps
- **Dijkstra with a negative edge.** Even one negative edge (no negative cycle) can make it wrong; use Bellman–Ford, DAG-SP (if acyclic) or Johnson's reweighting. Adding a constant to all weights does *not* fix it.
- **MST ≠ shortest-path tree.** Example: triangle $s$–$a$ 2, $s$–$b$ 2, $a$–$b$ 1. MST $=\{ab, sa\}$ (weight 3) puts $b$ at distance 3 from $s$; the SPT $\{sa,sb\}$ has weight 4.
- **MSTs are for undirected graphs.** The directed analogue (minimum arborescence) needs a different algorithm.
- **"$|V|-1$ passes" in Bellman–Ford, "$+1$ pass" only to detect.** And it only detects negative cycles reachable from $s$.
- **DFS edge classification:** gray = back, black + earlier discovery = cross. Undirected DFS: tree/back only; undirected BFS: tree/cross only.
- **Topological sort by decreasing *finish* time**, and only for DAGs.
- **Kosaraju's second pass is on $G^T$, in decreasing finish order of the first pass.** Running it on $G$ merges components.
- **Cut capacity counts only $S\to T$ edges**; net flow across the cut subtracts $T\to S$ flow.
- **Residual networks contain reverse edges**; forgetting them makes Ford–Fulkerson greedy and wrong.
- **Ford–Fulkerson $O(E|f^*|)$ is pseudo-polynomial**; Edmonds–Karp's $O(VE^2)$ is polynomial.
- **Floyd–Warshall loop order:** $k$ must be the *outermost* loop.
- **Johnson's reweighting must use $h(u)-h(v)$ with $h=\delta(q,\cdot)$** and must be undone at the end.

## Cheat sheet
| problem | algorithm | time | conditions / key idea |
|---|---|---|---|
| traversal, hop distances | BFS | $\Theta(V+E)$ | FIFO queue; $d=\delta$ |
| structure, cycles | DFS | $\Theta(V+E)$ | parenthesis & white-path theorems |
| topological order | DFS finish times / Kahn | $\Theta(V+E)$ | DAG only |
| SCCs | Kosaraju / Tarjan | $\Theta(V+E)$ | $G^T$, decreasing $f$ |
| articulation points, bridges | low-link DFS | $\Theta(V+E)$ | $low[c]\ge d[u]$ / $>$ |
| MST | Kruskal | $O(E\lg V)$ | sort + union-find |
| MST | Prim | $O(E\lg V)$; $O(E+V\lg V)$ Fib | priority queue of keys |
| MST | Borůvka | $O(E\lg V)$ | $\le\lceil\lg V\rceil$ rounds |
| SSSP, any weights | Bellman–Ford | $\Theta(VE)$ | detects negative cycles |
| SSSP, DAG | topological relaxation | $\Theta(V+E)$ | any weights; longest path too |
| SSSP, $w\ge0$ | Dijkstra | $O((V+E)\lg V)$; $O(V\lg V+E)$ Fib; $O(V^2)$ array | greedy extract-min |
| APSP | Floyd–Warshall | $\Theta(V^3)$ | $d^{(k)}_{ij}=\min(d^{(k-1)}_{ij},d^{(k-1)}_{ik}+d^{(k-1)}_{kj})$ |
| APSP, sparse | Johnson | $O(V^2\lg V+VE)$ | $\hat w=w+h(u)-h(v)$ |
| APSP | repeated squaring | $\Theta(V^3\lg V)$ | (min,+) product |
| max flow | Ford–Fulkerson | $O(E\lvert f^*\rvert)$ | integer capacities |
| max flow | Edmonds–Karp | $O(VE^2)$ | BFS augmenting paths |
| max flow | push-relabel | $O(V^2E)$; $O(V^3)$ relabel-to-front | preflow, heights |
| bipartite matching | Hopcroft–Karp | $O(E\sqrt V)$ | shortest augmenting paths in phases |
| assignment | Hungarian | $O(V^3)$ | dual labels |
| stable matching | Gale–Shapley | $O(n^2)$ | proposer-optimal |

Key formulas: $\sum\deg=2E$; MST has $V-1$ edges; $\delta(s,v)\le\delta(s,u)+w(u,v)$; $\hat\delta(u,v)=\delta(u,v)+h(u)-h(v)$; $|f|=f(S,T)\le c(S,T)$; max flow $=$ min cut.

## Practice problems
1. **SCCs.** Directed graph on $1..6$ with edges $1\to2$, $2\to3$, $3\to1$, $3\to4$, $4\to5$, $5\to4$, $5\to6$. Run Kosaraju (adjacency and main loop in increasing order).
   **Solution.** First DFS: $1$ (1), $2$ (2), $3$ (3) — $3\to1$ is a back edge — $4$ (4), $5$ (5), $6$ (6/7), then finishes $5$/8, $4$/9, $3$/10, $2$/11, $1$/12. $G^T$ has edges $2\to1$, $3\to2$, $1\to3$, $4\to3$, $5\to4$, $4\to5$, $6\to5$. Second pass in decreasing $f$: start at 1, reach $3$, $2$ ⇒ $\{1,2,3\}$; next 4 (f = 9): reach 5 (3 is done) ⇒ $\{4,5\}$; next 6 ⇒ $\{6\}$. Component DAG: $\{1,2,3\}\to\{4,5\}\to\{6\}$.
2. **Prim by hand.** Edges A–B 4, A–C 1, B–C 3, B–D 2, C–D 7, C–E 8, D–E 5, D–F 9, E–F 6. Run Prim from A and give the order edges are added.
   **Solution.** Tree $\{A\}$: lightest crossing edge A–C 1. $\{A,C\}$: B–C 3 (beats A–B 4). $\{A,B,C\}$: B–D 2. $\{A..D\}$: D–E 5 (beats C–E 8). $\{A..E\}$: E–F 6 (beats D–F 9). Order AC, BC, BD, DE, EF; weight 17 — the same tree Kruskal and Borůvka produce, as it must be with distinct weights.
3. **Which algorithm?** For each, name the best algorithm and its time: (a) single-source, weights in $\{1,\dots,5\}$, $V=10^6$, $E=4\cdot10^6$; (b) single-source, a DAG with negative weights; (c) all pairs, $V=500$, dense, some negative edges, no negative cycles; (d) all pairs, $V=10^4$, $E=3\cdot10^4$, some negative edges.
   **Solution.** (a) Dial's buckets, $O(E+WV)\approx9\times10^6$ steps (or Dijkstra with a heap). (b) DAG shortest paths, $\Theta(V+E)$. (c) Floyd–Warshall, $500^3=1.25\times10^8$ simple steps. (d) Johnson: one Bellman–Ford ($\approx3\times10^8$) plus $10^4$ Dijkstras ($\approx10^4\cdot4\times10^4\cdot13\approx5\times10^9$), far below Floyd–Warshall's $10^{12}$.
4. **Max flow and min cut.** Capacities $s\to a$ 6, $s\to b$ 5, $a\to b$ 2, $a\to c$ 4, $b\to d$ 5, $c\to t$ 3, $c\to d$ 2, $d\to t$ 8. Run Edmonds–Karp and find a minimum cut.
   **Solution.** BFS paths: $s,a,c,t$ (bottleneck 3); $s,b,d,t$ (5); $s,a,c,d,t$ (1, limited by $a\to c$ which has 1 unit left). Total 9. In the final residual network $s$ reaches $a$ (residual 2) and $b$ (via $a\to b$), but $a\to c$ and $b\to d$ are saturated, so $S=\{s,a,b\}$. Cut capacity $c(a,c)+c(b,d)=4+5=9$ — equal to the flow, proving optimality.
5. **Floyd–Warshall.** Three vertices, $w(1,2)=4$, $w(1,3)=3$, $w(2,3)=-2$, $w(3,1)=1$. Give $D^{(1)},D^{(2)},D^{(3)}$.
   **Solution.** $D^{(0)}=W$. $k=1$: only $d_{32}$ improves, to $d_{31}+d_{12}=1+4=5$. $k=2$: $d_{13}=\min(3,4-2)=2$. $k=3$: $d_{21}=\min(\infty,-2+1)=-1$. Final rows: $(0,4,2)$, $(-1,0,-2)$, $(1,5,0)$. Diagonal zero ⇒ no negative cycle.
6. **Johnson reweighting.** Edges $a\to b$ $-2$, $b\to c$ 3, $a\to c$ 2, $c\to a$ 4. Compute $h$ and $\hat w$.
   **Solution.** From the extra vertex $q$ (0-edges): $h(a)=0$, $h(b)=-2$, $h(c)=\min(0,-2+3,0+2)=0$. $\hat w(a,b)=-2+0-(-2)=0$, $\hat w(b,c)=3-2-0=1$, $\hat w(a,c)=2$, $\hat w(c,a)=4$. All non-negative; e.g. $\hat\delta(a,c)=\min(2,0+1)=1$, so $\delta(a,c)=1-h(a)+h(c)=1$ ($a\to b\to c$).
7. **Hall's theorem.** Left vertices $1,2,3$ with neighbourhoods $N(1)=\{a\}$, $N(2)=\{a\}$, $N(3)=\{a,b,c\}$. What is the maximum matching, and which set violates Hall's condition?
   **Solution.** At most one of 1, 2 can be matched (both need $a$), so the maximum is 2, e.g. $\{1a,3b\}$. $S=\{1,2\}$ has $|N(S)|=1<2$. By König, a vertex cover of size 2 exists: $\{a,3\}$.
8. **Edmonds–Karp bound.** Why does each edge become critical at most $O(V)$ times?
   **Solution.** If $(u,v)$ is critical on a shortest augmenting path, then $\delta_f(s,v)=\delta_f(s,u)+1$ and the edge disappears from $G_f$. It can reappear only after $(v,u)$ lies on a later shortest path, when $\delta_{f'}(s,u)=\delta_{f'}(s,v)+1\ge\delta_f(s,v)+1=\delta_f(s,u)+2$ (distances never decrease). So $u$'s distance grows by 2 between criticalities, and it is at most $V-2$: at most $V/2$ times. Total $O(VE)$ augmentations.
9. **Stable matching.** Proposers $x,y$; receivers $p,q$. $x$: $p\succ q$; $y$: $p\succ q$; $p$: $y\succ x$; $q$: $x\succ y$. Run Gale–Shapley with $x,y$ proposing.
   **Solution.** $x$ proposes to $p$ (accepted). $y$ proposes to $p$; $p$ prefers $y$, drops $x$. $x$ proposes to $q$ (accepted). Result $\{(x,q),(y,p)\}$. Stable: the only other pair, $(x,p)$, fails because $p$ prefers $y$.
10. **Modelling.** Each of $k$ students can attend at most 2 of $m$ workshops, workshop $j$ has $c_j$ seats, and student $i$ lists the workshops they accept. Maximise total attendance.
    **Solution.** Source $\to$ student $i$ (capacity 2), student $i\to$ workshop $j$ (capacity 1, if acceptable), workshop $j\to$ sink (capacity $c_j$). An integral max flow (integrality theorem) gives the assignment; Edmonds–Karp or any max-flow algorithm solves it.
