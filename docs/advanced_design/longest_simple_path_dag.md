# Longest Simple Path in a DAG

## What it is
The **longest simple path** problem asks for the path of greatest weight between two vertices that repeats no vertex. In general graphs it is NP-hard (it contains Hamiltonian path), and it famously does *not* have optimal substructure — Section 15.3 uses the *unweighted* version to show that two optimal sub-paths need not combine into an optimal path because they may share vertices. Problem 15-1 asks you to solve it for **directed acyclic graphs** in linear time.

**Precise statement.** Input: a directed graph $G = (V, E)$ with real edge weights $w(u,v)$ (possibly negative) and vertices $s, t$. A path $s = v_0 \to v_1 \to \dots \to v_k = t$ is *simple* if all $v_i$ are distinct; its weight is $\sum w(v_{i-1}, v_i)$. Output: a simple $s \to t$ path of maximum weight, or "none" if $t$ is unreachable. In a DAG every path is automatically simple.

**Why general graphs lack optimal substructure (own example).** Take an undirected triangle on $a, b, c$ with unit weights. The longest simple path from $a$ to $c$ is $a{-}b{-}c$ (length 2). Yet the longest simple paths $a \leadsto b$ (namely $a{-}c{-}b$) and $b \leadsto c$ (namely $b{-}a{-}c$) glue to $a{-}c{-}b{-}a{-}c$, which repeats vertices. The subproblems are not *independent*: they compete for the same vertices. Shortest paths escape this because a shortest path's subpaths never need to share vertices.

## How it works
In a DAG no path can revisit a vertex, so the subproblems are independent: let `best[v]` be the weight of the longest path from `s` to `v`. Process the vertices in [topological order](#/topological_sort):

`best[v] = max over edges (u, v) of ( best[u] + w(u, v) )`.

Remember the predecessor to rebuild the path. This is exactly the "critical path" computation of [shortest paths in DAGs](#/dag_shortest_paths) with `max` instead of `min`.

```mermaid
flowchart LR
  s((0)) -- 3 --> a((1)) -- 4 --> c((3)) -- 2 --> t((4))
  s -- 2 --> b((2)) -- 7 --> c
  b -- 6 --> t
  a -- "-1" --> b
```

Base case $\text{best}[s] = 0$; vertices not reachable from $s$ keep $\text{best} = -\infty$ and are never relaxed from.

### Pseudocode
```text
DAG-LONGEST-PATH(G, w, s, t)
  order = TOPOLOGICAL-SORT(G)            // DFS finish times, or Kahn's in-degree queue
  for each v in V: best[v] = -∞;  pred[v] = NIL
  best[s] = 0
  for each u in order
      if best[u] == -∞: continue          // u unreachable from s
      for each edge (u, v)
          if best[u] + w(u,v) > best[v]   // "relax upward"
              best[v] = best[u] + w(u,v);  pred[v] = u
  if best[t] == -∞: return NONE
  walk pred[] from t back to s and reverse
```
Equivalent trick: negate all weights and run the DAG shortest-path algorithm. This is safe in a DAG (there are no cycles, hence no negative cycles); it is **not** safe in a general graph.

## Correctness
**Recurrence.** Any $s \to v$ path ($v \ne s$) ends with some edge $(u, v)$; its prefix is an $s \to u$ path, which must be a longest one (otherwise splice in a longer prefix — still a path since the graph is acyclic, so no vertex can repeat). Hence $\text{best}[v] = \max_{(u,v) \in E} (\text{best}[u] + w(u,v))$.

**Loop invariant.** When vertex $u$ is taken from the topological order, $\text{best}[u]$ is final. *Initialization:* the first reachable vertex processed is $s$ with value 0 (vertices before $s$ in the order cannot be reached from $s$). *Maintenance:* every predecessor $x$ of $u$ appears before $u$ in topological order, so each edge $(x,u)$ was already relaxed with $x$'s final value; thus $\text{best}[u]$ equals the maximum in the recurrence. *Termination:* all vertices, including $t$, are final.

## Running time
Topological sort $\Theta(V + E)$; the relaxation loop touches each vertex and each edge once, $\Theta(V + E)$. Total $\Theta(V + E)$ time and $\Theta(V)$ extra space. For general graphs the decision problem is NP-complete (reduction from [Hamiltonian path/cycle](#/hamiltonian_cycle): a path of length $|V| - 1$ with unit weights exists iff a Hamiltonian path exists).

## Worked example
The graph in the diagram, $s = 0$, $t = 4$. A topological order: 0, 1, 2, 3, 4.

| step | vertex | relaxations | best after |
|---|---|---|---|
| 1 | 0 | best[1] = 3, best[2] = 2 | 0, 3, 2, −∞, −∞ |
| 2 | 1 | best[3] = 3+4 = 7; edge to 2: 3−1 = 2, not > 2 | 0, 3, 2, 7, −∞ |
| 3 | 2 | best[3] = max(7, 2+7) = 9 (pred 2); best[4] = 2+6 = 8 | 0, 3, 2, 9, 8 |
| 4 | 3 | best[4] = max(8, 9+2) = 11 (pred 3) | 0, 3, 2, 9, 11 |
| 5 | 4 | no out-edges | — |

Answer 11 along $0 \to 2 \to 3 \to 4$ ($2 + 7 + 2 = 11$). Check by listing all $0 \to 4$ paths: 0-1-3-4 (9), 0-1-2-3-4 (11), 0-1-2-4 (8), 0-2-3-4 (11), 0-2-4 (8). The maximum is 11 (twice); the strict test keeps the first found. ✓

## Complexity
`Θ(V + E)` for the DAG; NP-hard for arbitrary directed or undirected graphs.

## When to use it
Project scheduling (critical path), longest increasing subsequence viewed as a DAG ([LIS](#/longest_increasing_subsequence)), dependency depth in build systems, and any DP whose subproblem graph is acyclic.

**Critical path method (PERT).** Model each task as an edge (or vertex) weighted by its duration; the earliest finish time of the project is the longest path from the start event to the end event, and tasks on that path have zero slack.

**Variants.** Longest path ending anywhere: answer $\max_v \text{best}[v]$. Longest path starting anywhere: initialise every $\text{best}[v] = 0$ (empty path) — this computes for each vertex the longest path ending there. Unweighted DAG: the longest path length is the "height", the minimum number of antichains (parallel rounds) needed to schedule the DAG.

## In this implementation
Edge weights may be negative; `None` is returned for cyclic graphs or unreachable targets. Tests compare against exhaustive enumeration of all `s → t` paths on 200 random DAGs with shuffled labels.

`longest_path(n, edges, s, t)` takes `(u, v, w)` triples, topologically sorts with Kahn's in-degree method (using a stack), detects a cycle when fewer than `n` vertices are output, and returns `(weight, path)`.

## Exam traps
- "Negate the weights and run Dijkstra": Dijkstra needs non-negative weights, and negated weights are negative. Use the DAG relaxation (or Bellman–Ford in a DAG).
- Initialising unreachable vertices to 0 instead of $-\infty$ lets paths start at the wrong vertex.
- Claiming longest simple path has optimal substructure in general graphs — it does not; independence of subproblems is the missing ingredient.
- Topological order must be computed first; relaxing in arbitrary order can use non-final values.
- NP-hardness of the general problem does not contradict linear time on DAGs.

## Practice problems
1. In the graph with edges $0{\to}1$ (5), $0{\to}2$ (3), $1{\to}3$ (6), $1{\to}2$ (2), $2{\to}4$ (4), $2{\to}5$ (2), $3{\to}4$ (−1), $3{\to}5$ (1), $4{\to}5$ (−2), find the longest path from 1 to 5 and from 0 to 5.
   **Solution.** Order 0, 1, 2, 3, 4, 5. From 1: best[1]=0, best[2]=2, best[3]=6, best[4]=max(2+4, 6−1)=6, best[5]=max(2+2, 6+1, 6−2)=7 via $1\to3\to5$. From 0: best[1]=5, best[2]=max(3, 7)=7, best[3]=11, best[4]=max(7+4, 11−1)=11, best[5]=max(7+2, 11+1, 11−2)=12 via $0\to1\to3\to5$.
2. Why is it safe to negate weights and run the DAG shortest-path algorithm, but unsafe to do so and run Bellman–Ford on a general graph?
   **Solution.** Negation turns longest into shortest. In a DAG there are no cycles, so shortest paths are well defined. In a general graph any positive-weight cycle becomes a negative cycle, Bellman–Ford reports it, and shortest *walks* become unbounded; shortest *simple* paths are exactly the NP-hard problem again.
3. Adapt the algorithm to find, for every vertex, the length (number of edges) of the longest path *ending* at it, in an unweighted DAG. Apply it to the diagram's graph.
   **Solution.** Initialise every value to 0 (each vertex alone is a path) and relax every edge $(u, v)$ in topological order with $\text{len}[v] = \max(\text{len}[v], \text{len}[u] + 1)$. Diagram's graph, order 0..4: len[0] = 0, len[1] = 1, len[2] = 2 (via 0→1→2), len[3] = 3, len[4] = 4 (path 0→1→2→3→4).
4. Show that the longest path problem in a general directed graph with unit weights is NP-hard.
   **Solution.** Given a graph $G$ for Hamiltonian path between $s$ and $t$, ask whether the longest simple $s \to t$ path has $|V| - 1$ edges. It does iff the path visits every vertex, i.e. is Hamiltonian. The reduction is the identity map.
5. Tasks A (3 days), B (2), C (4), D (1): A and B can start at once, C needs both A and B finished, D needs B finished. What is the minimum project length?
   **Solution.** Vertex-weighted DAG; earliest finish $f(A) = 3$, $f(B) = 2$, $f(C) = \max(3, 2) + 4 = 7$, $f(D) = 2 + 1 = 3$. Project length $\max = 7$; the critical path is A → C.
