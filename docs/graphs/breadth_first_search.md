# Breadth-First Search

## What it is
BFS explores a graph outward from a source vertex `s`, visiting all vertices at distance `k` before any at distance `k+1`. It computes the **shortest-path distance** (fewest edges) from `s` to every reachable vertex and a **breadth-first tree** of predecessors. It is the prototype for [Prim's algorithm](#/mst_prim) and [Dijkstra's algorithm](#/dijkstra).

**Definitions.** For a directed or undirected graph $G=(V,E)$ with adjacency lists, the **shortest-path distance** $\delta(s,v)$ is the minimum number of edges on any path from $s$ to $v$, or $\infty$ if there is none. A **breadth-first tree** is the predecessor subgraph $G_\pi=(V_\pi,E_\pi)$ with $V_\pi=\{v:\pi[v]\ne\text{NIL}\}\cup\{s\}$ and $E_\pi=\{(\pi[v],v)\}$: it contains every vertex reachable from $s$, and its unique $s\leadsto v$ path is a shortest path in $G$.

## How it works
Colour vertices white (undiscovered), gray (in the queue), black (finished). Keep a FIFO queue:
1. Mark `s` gray, `d[s] = 0`, enqueue it.
2. Dequeue `u`; for every white neighbour `v` set `d[v] = d[u] + 1`, `π[v] = u`, mark gray and enqueue.
3. Mark `u` black.

```mermaid
flowchart LR
  s(("s: d=0")) --> a(("d=1")) & b(("d=1"))
  a --> c(("d=2"))
  b --> c
  b --> d(("d=2"))
  c --> e(("d=3"))
```
Theorem 22.5 proves `d[v] = δ(s, v)`, the true shortest-path length; Lemma 22.3 shows the queue holds vertices with `d` values `k, …, k, k+1, …, k+1` (monotone).

```text
BFS(G, s)
    for each u in V − {s}:  color[u] = WHITE;  d[u] = ∞;  π[u] = NIL
    color[s] = GRAY;  d[s] = 0;  π[s] = NIL
    Q = empty FIFO queue;  ENQUEUE(Q, s)
    while Q ≠ ∅:
        u = DEQUEUE(Q)
        for each v in Adj[u]:
            if color[v] == WHITE:
                color[v] = GRAY;  d[v] = d[u] + 1;  π[v] = u
                ENQUEUE(Q, v)
        color[u] = BLACK
```
The colours are only for the proofs: "white" is the same as `d[v] = ∞`, so two colours (or none) suffice in code.

## Worked example
Undirected graph with edges $s$–$a$, $s$–$b$, $a$–$c$, $b$–$c$, $b$–$d$, $c$–$e$, $d$–$e$, $e$–$f$; adjacency lists in alphabetical order.

| dequeue | newly discovered (d, π) | queue afterwards |
|---|---|---|
| $s$ (0) | $a$ (1, s), $b$ (1, s) | $a,b$ |
| $a$ (1) | $c$ (2, a) | $b,c$ |
| $b$ (1) | $d$ (2, b) — $c$ is already gray | $c,d$ |
| $c$ (2) | $e$ (3, c) | $d,e$ |
| $d$ (2) | — ($e$ gray) | $e$ |
| $e$ (3) | $f$ (4, e) | $f$ |
| $f$ (4) | — | empty |

Distances: $s0,a1,b1,c2,d2,e3,f4$. The tree path to $f$ is $s\to a\to c\to e\to f$. Note the queue always holds at most two distinct $d$ values that differ by one. Every edge joins vertices whose distances differ by at most 1, and all cycles here are even, so this graph is bipartite (colour by parity of $d$).

## Correctness
1. **Upper bound.** For every edge $(u,v)$, $\delta(s,v)\le\delta(s,u)+1$ (a shortest path to $u$ plus one edge). By induction on the number of ENQUEUE operations, $d[v]\ge\delta(s,v)$ at all times: when $v$ is discovered from $u$, $d[v]=d[u]+1\ge\delta(s,u)+1\ge\delta(s,v)$.
2. **Queue shape.** If the queue holds $v_1,\dots,v_r$ (head first), then $d[v_r]\le d[v_1]+1$ and $d[v_i]\le d[v_{i+1}]$. Dequeuing preserves this trivially; enqueuing $v$ from the just-dequeued head $u=v_1$ gives $d[v]=d[u]+1\ge d[v_r]$ and $d[v]\le d[v_2]+1$. Consequently vertices are enqueued in non-decreasing order of $d$.
3. **Exactness.** Suppose some reachable $v$ gets $d[v]\ne\delta(s,v)$; choose such a $v$ with minimum $\delta(s,v)$. By (1), $d[v]>\delta(s,v)$. Let $u$ be the vertex just before $v$ on a shortest path, so $\delta(s,u)=\delta(s,v)-1$ and $d[u]=\delta(s,u)$. When $u$ was dequeued, $v$ was white (then $d[v]=d[u]+1=\delta(s,v)$), black (dequeued earlier, so $d[v]\le d[u]$ by (2)), or gray (enqueued by some $w$ dequeued before $u$, so $d[v]=d[w]+1\le d[u]+1$). Each case gives $d[v]\le\delta(s,v)$ — contradiction.
4. **Tree.** For $v\ne s$ reachable, $d[v]=d[\pi[v]]+1$, so following $\pi$ back from $v$ gives a path of $\delta(s,v)$ edges: a shortest path.

## Complexity
Θ(V + E) with adjacency lists (each vertex enqueued once, each edge examined once or twice).

**Aggregate analysis.** A vertex is enqueued only when white and then becomes gray, so at most $|V|$ enqueues and dequeues, $O(V)$ total. Each adjacency list is scanned once, when its vertex is dequeued; the lists total $|E|$ (directed) or $2|E|$ (undirected), so scanning is $O(E)$. With initialisation $O(V)$, the total is $O(V+E)$. With an **adjacency matrix** scanning a row costs $\Theta(V)$, giving $\Theta(V^2)$. Space $\Theta(V)$ for the queue and arrays.

## When to use it
Unweighted shortest paths, connected components, level-order tree traversal, web crawling, puzzle solving (Rubik's cube moves), and flow augmenting paths ([Edmonds–Karp](#/ford_fulkerson)). Applications in the exercises: bipartiteness testing (2-colour by level parity) and the diameter of a tree (BFS from any vertex to the farthest vertex, then BFS again).

See also [BFS edge classification](#/bfs_edge_classification) for which non-tree edges can occur, and [DFS](#/depth_first_search) for the other basic traversal.

## In this implementation
`bfs` returns `Option` distances/predecessors; `path` reconstructs a route (`PRINT-PATH`); `is_bipartite` and `tree_diameter` are the exercise applications. Random graphs are cross-checked against Floyd–Warshall.

## Exam traps
* **BFS distances are edge counts.** With weights, BFS is wrong unless all weights are equal (use Dijkstra, or 0-1 BFS for weights in $\{0,1\}$).
* **Set $d[v]$ when $v$ is discovered (enqueued), not when it is dequeued**; otherwise a vertex can be enqueued many times.
* **The BFS tree depends on adjacency order, the distances do not.**
* **BFS from one source reaches only $s$'s component**; for all components, restart from every still-white vertex.
* **Matrix vs list:** $\Theta(V^2)$ vs $\Theta(V+E)$.

## Practice problems
1. In the worked example, how many *different* shortest paths go from $s$ to $f$? Give a BFS-based method.
   **Solution.** Keep $N[s]=1$; when scanning edge $(u,v)$ with $d[v]=d[u]+1$ (whether $v$ was just discovered or already gray), add $N[u]$ to $N[v]$. Here $N(a)=N(b)=1$, $N(c)=N(a)+N(b)=2$, $N(d)=1$, $N(e)=N(c)+N(d)=3$, $N(f)=3$: the paths go through $a,c$ or $b,c$ or $b,d$.
2. Find the diameter of the tree with edges 1–2, 2–3, 3–4, 2–5, 5–6, 6–7 using two BFS runs.
   **Solution.** BFS from 1 gives distances $(0,1,2,3,2,3,4)$; the farthest vertex is 7. BFS from 7 gives $(4,3,4,5,2,1,0)$; the farthest is 4 at distance 5. Diameter $=5$ (path 7–6–5–2–3–4).
3. Run the BFS bipartiteness test on a triangle $x,y,z$ and say what it detects.
   **Solution.** From $x$: $d[y]=d[z]=1$. Scanning $y$ finds neighbour $z$ with the same level parity, so the edge $\{y,z\}$ joins two vertices of the same colour: an odd cycle exists and the graph is not bipartite.
4. Edges have weight 0 or 1. Adapt BFS to compute weighted shortest paths in $O(V+E)$.
   **Solution.** Use a deque: when relaxing $(u,v)$ improves $d[v]$, push $v$ to the *front* if the weight is 0 and to the *back* if it is 1. The deque then holds at most two distinct keys $k,k+1$ in order, just like BFS's queue, so it acts as a priority queue for Dijkstra with $O(1)$ operations. Each vertex is popped as final at most once (skip stale pops), each edge relaxed once.
5. Why does BFS with an adjacency matrix take $\Theta(V^2)$ even on a graph with only $V-1$ edges?
   **Solution.** For each dequeued vertex the algorithm must look at its whole row of $|V|$ entries to find its neighbours, whether they are 1 or 0. All reachable vertices are dequeued, so a connected graph costs $|V|\cdot|V|$.
