# Dijkstra's Algorithm

## What it is
Dijkstra's algorithm (1959) solves the single-source shortest-paths problem on weighted graphs whose edge weights are **non-negative**. It is greedy: it repeatedly finalises the closest not-yet-finalised vertex.

**Problem.** Input: a directed (or undirected) graph $G=(V,E)$, weights $w(u,v)\ge 0$, a source $s$. Output: $d[v]=\delta(s,v)$, the minimum total weight of a path from $s$ to $v$ ($\infty$ if none), and predecessors $\pi[v]$ forming a shortest-paths tree. It is a weighted generalisation of [BFS](#/breadth_first_search): with all weights 1 it visits vertices in BFS order.

## How it works
Keep a set `S` of vertices whose shortest-path distance is final and a min-priority queue `Q` of the rest keyed by `d[v]`:
1. `d[s] = 0`, others `∞`.
2. Extract `u` with the smallest `d[u]` and add it to `S`.
3. Relax all edges leaving `u`.

```text
DIJKSTRA(G, w, s)
    for each v in V:  d[v] = ∞;  π[v] = NIL
    d[s] = 0
    S = ∅;  Q = V                      // min-priority queue keyed by d
    while Q ≠ ∅:
        u = EXTRACT-MIN(Q);  S = S ∪ {u}
        for each v in Adj[u]:
            if d[u] + w(u,v) < d[v]:
                d[v] = d[u] + w(u,v);  π[v] = u
                DECREASE-KEY(Q, v, d[v])
```
**Lazy variant** (no DECREASE-KEY): push a new pair `(d[v], v)` whenever `d[v]` drops, and when a popped pair is larger than the current `d[v]`, skip it as stale. The heap may hold up to $|E|$ pairs.

**Correctness (loop invariant).** When `u` is added to `S`, `d[u] = δ(s,u)`. Suppose not; take the first vertex `y` outside `S` on a true shortest path to `u` — its predecessor `x` is in `S` and was relaxed, so `d[y] = δ(s,y) ≤ δ(s,u) ≤ d[u]`, but `u` was chosen with `d[u] ≤ d[y]`; hence equality. Non-negative weights are essential: with negative edges the argument (and the algorithm) fails.

```mermaid
flowchart LR
  s((s 0)) -- 10 --> t((t 8))
  s -- 5 --> y((y 5))
  y -- 3 --> t
  y -- 2 --> z((z 7))
  t -- 1 --> x((x 9))
  z -- 6 --> x
```

## Correctness in detail
**Invariant.** At the start of each iteration, $d[v]=\delta(s,v)$ for every $v\in S$.

* **Initialisation:** $S=\varnothing$.
* **Maintenance:** let $u$ be the vertex extracted, and suppose for contradiction $d[u]>\delta(s,u)$. Then $u\ne s$ and $u$ is reachable (else $d[u]=\delta=\infty$). Take a shortest path $p$ from $s$ to $u$; it starts in $S$ and ends outside, so let $y$ be its first vertex not in $S$ and $x\in S$ its predecessor on $p$. When $x$ entered $S$, $d[x]=\delta(s,x)$ (invariant) and edge $(x,y)$ was relaxed, so by the convergence property $d[y]=\delta(s,y)$. Because weights are non-negative and $y$ precedes $u$ on $p$, $\delta(s,y)\le\delta(s,u)$. Hence $d[y]=\delta(s,y)\le\delta(s,u)<d[u]$, contradicting that EXTRACT-MIN chose $u$ over $y$.
* **Termination:** $Q$ becomes empty, so $S=V$ and every $d[v]$ is final. The predecessor-subgraph property makes $\pi$ a shortest-paths tree.

The step "$\delta(s,y)\le\delta(s,u)$" is the only place non-negativity is used — and it is exactly what a negative edge after $y$ would break.

## Worked example
Edges: $s\to a$ 7, $s\to b$ 2, $b\to a$ 3, $b\to c$ 8, $a\to c$ 1, $a\to d$ 6, $c\to d$ 2, $d\to e$ 1, $c\to e$ 7.

| step | extract | $d[s]$ | $d[a]$ | $d[b]$ | $d[c]$ | $d[d]$ | $d[e]$ |
|---|---|---|---|---|---|---|---|
| init | — | 0 | ∞ | ∞ | ∞ | ∞ | ∞ |
| 1 | $s$ (0) | **0** | 7 | 2 | ∞ | ∞ | ∞ |
| 2 | $b$ (2) | | 5 | **2** | 10 | ∞ | ∞ |
| 3 | $a$ (5) | | **5** | | 6 | 11 | ∞ |
| 4 | $c$ (6) | | | | **6** | 8 | 13 |
| 5 | $d$ (8) | | | | | **8** | 9 |
| 6 | $e$ (9) | | | | | | **9** |

Final tree: $\pi[b]=s$, $\pi[a]=b$, $\pi[c]=a$, $\pi[d]=c$, $\pi[e]=d$; e.g. $\delta(s,e)=2+3+1+2+1=9$. Note how $d[a]$ was improved from 7 to 5 *before* $a$ was extracted — estimates may fall many times, but once extracted a vertex never changes.

**Why negative edges break it.** Edges $s\to a$ 2, $s\to b$ 3, $b\to a$ −2, $a\to c$ 1. Dijkstra extracts $s$, then $a$ (2), relaxing $a\to c$ to give $d[c]=3$; then $b$ (3) lowers $d[a]$ to 1 — but $a$ is already finished, so $c$ is never updated. Output $d[c]=3$, true $\delta(s,c)=3-2+1=2$.

## Complexity
| Queue | Time |
|---|---|
| Array | Θ(V²) |
| Binary heap | O((V + E) lg V) |
| [Fibonacci heap](#/fibonacci_heap) | O(V lg V + E) |

**Derivation.** Each vertex is inserted and extracted once ($|V|$ INSERT and EXTRACT-MIN), and each edge is relaxed once, when its tail is extracted, so there are at most $|E|$ DECREASE-KEY calls. Total $= V\cdot T_{\text{insert}} + V\cdot T_{\text{extract}} + E\cdot T_{\text{decrease}}$:

* array indexed by vertex: $O(1)$ decrease, $O(V)$ extract ⇒ $V\cdot V+E=\Theta(V^2)$;
* binary heap: $O(\lg V)$ for each ⇒ $O((V+E)\lg V)$, i.e. $O(E\lg V)$ when all vertices are reachable;
* Fibonacci heap: $O(\lg V)$ amortised extract, $O(1)$ amortised decrease ⇒ $O(V\lg V+E)$;
* lazy binary heap: up to $E$ pushes and pops on a heap of size $\le E$ ⇒ $O(E\lg E)=O(E\lg V)$ since $E\le V^2$.

Space $\Theta(V)$ (plus $O(E)$ heap entries for the lazy variant). For dense graphs ($E=\Theta(V^2)$) the simple array beats a binary heap.

## When to use it
Road navigation, network routing (OSPF), game pathfinding (A* adds a heuristic). For negative weights use [Bellman–Ford](#/bellman_ford); for all pairs see [Johnson](#/johnson).

Related: [Dial's bucket queue](#/dial_dijkstra) for small integer weights, [Prim's MST](#/mst_prim) (same skeleton, key $=w(u,v)$ instead of $d[u]+w(u,v)$), [DAG shortest paths](#/dag_shortest_paths) when the graph is acyclic.

## In this implementation
`BinaryHeap<Reverse<(dist, vertex)>>` with stale-entry skipping replaces DECREASE-KEY; `dijkstra_array` is the Θ(V²) variant. Figure 24.6 and random graphs (vs Bellman–Ford) are tests.

## Exam traps
* **One negative edge is enough to break it**, even with no negative cycle (example above). Zero-weight edges are fine.
* **A vertex is final when it is extracted, not when it is first discovered.** Its estimate may drop several times before.
* **Shortest-path tree ≠ minimum spanning tree.** Dijkstra keys on distance from $s$; Prim keys on the single connecting edge.
* **Complexity with a binary heap is $O((V+E)\lg V)$, not $O(V\lg V)$**: every edge can trigger a heap operation.
* **Stopping early:** for a single target $t$ you may stop when $t$ is *extracted* — not when $t$ is first relaxed.

## Practice problems
1. Run Dijkstra from $s$ on $s\to p$ 4, $s\to q$ 1, $q\to p$ 2, $p\to r$ 1, $q\to r$ 5, $r\to t$ 3, $q\to t$ 8. Give the extraction order and final distances.
   **Solution.** Extract $s$: $p=4$, $q=1$. Extract $q$ (1): $p=\min(4,3)=3$, $r=6$, $t=9$. Extract $p$ (3): $r=4$. Extract $r$ (4): $t=7$. Extract $t$ (7). Order $s,q,p,r,t$; distances $s{:}0,\ q{:}1,\ p{:}3,\ r{:}4,\ t{:}7$.
2. A graph has $V=10^4$ vertices. Which queue would you use if $E=5\cdot10^4$? If $E=5\cdot10^7$? Estimate the operation counts.
   **Solution.** $\lg V\approx13.3$. Sparse: binary heap $(V+E)\lg V\approx 8\times10^5$ versus array $V^2=10^8$ — use the heap. Dense: heap $\approx 6.6\times10^8$ versus array $10^8$ — use the array (a Fibonacci heap's $E+V\lg V\approx5\times10^7$ is better in theory but has large constants).
3. Among all shortest paths you want one with the fewest edges. Modify Dijkstra.
   **Solution.** Use lexicographic keys $(d[v],h[v])$ where $h$ counts edges; relax when $(d[u]+w,\ h[u]+1)<(d[v],h[v])$. Pairs add componentwise and the second component is non-negative, so the correctness proof goes through unchanged with "≤" read lexicographically.
4. Each vertex $v$ also has a non-negative toll $c(v)$ charged when you enter it. Reduce to ordinary Dijkstra.
   **Solution.** Set $w'(u,v)=w(u,v)+c(v)\ge 0$. Every path $s\leadsto v$ pays each entered vertex's toll exactly once, so $w'(p)=w(p)+\sum_{x\in p,\,x\ne s}c(x)$; run Dijkstra on $w'$ (add $c(s)$ if the start is charged too).
5. Prove that with all weights positive the vertices are extracted in non-decreasing order of $\delta(s,\cdot)$.
   **Solution.** When $u$ is extracted, every vertex $v$ still in $Q$ has $d[v]\ge d[u]=\delta(s,u)$; later relaxations from $u$ or from later vertices produce values $\ge d[u]+w\ge d[u]$. So every later extracted key is at least $\delta(s,u)$, and extracted keys are final distances.
