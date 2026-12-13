# Bellman-Ford Single-Source Shortest Paths

## What it is
The **single-source shortest-paths problem** asks for the minimum-weight path from a source `s` to every vertex of a weighted directed graph. **Bellman–Ford** handles *negative edge weights* and **detects negative-weight cycles** reachable from `s` (in which case shortest paths are undefined).

**Definitions.** For a directed graph $G=(V,E)$ with weight function $w:E\to\mathbb{R}$, the weight of a path $p=\langle v_0,v_1,\dots,v_k\rangle$ is $w(p)=\sum_{i=1}^{k} w(v_{i-1},v_i)$. The **shortest-path weight** is

$$\delta(s,v)=\begin{cases}\min\{w(p): s \leadsto v\} & \text{if a path exists},\\ \infty & \text{otherwise.}\end{cases}$$

If some path from $s$ to $v$ can visit a **negative-weight cycle**, walking round it again and again makes the weight arbitrarily small, and we say $\delta(s,v)=-\infty$. Bellman–Ford returns the distances $d[v]=\delta(s,v)$ and a predecessor array $\pi$ (a **shortest-paths tree**) when no negative cycle is reachable from $s$, and reports FALSE otherwise.

## How it works
The algorithm is built on **relaxation**: `RELAX(u, v, w)` lowers the estimate `d[v]` if the path through `u` is shorter. Key properties (Chapter 24): the *triangle inequality*, the *upper-bound property* (`d[v] ≥ δ(s,v)` always), the *convergence property* and the *path-relaxation property* (relaxing the edges of a shortest path in order makes the estimates exact).

* Repeat `|V| − 1` times: relax every edge. A shortest path has at most `|V|−1` edges, so after pass `i` all vertices whose shortest path has ≤ `i` edges are exact.
* Then make one more pass: if any edge can still be relaxed there is a negative cycle reachable from `s`; return FALSE.

```mermaid
flowchart LR
  s((s 0)) -- 6 --> t((t 2))
  s -- 7 --> y((y 7))
  t -- 5 --> x((x 4))
  x -- "-2" --> t
  y -- "-3" --> x
  t -- "-4" --> z((z -2))
  z -- 2 --> s
```

### Pseudocode
```text
INITIALIZE-SINGLE-SOURCE(G, s)
    for each v in V:  d[v] = ∞;  π[v] = NIL
    d[s] = 0

RELAX(u, v, w)
    if d[u] + w(u,v) < d[v]:
        d[v] = d[u] + w(u,v);  π[v] = u

BELLMAN-FORD(G, w, s)
    INITIALIZE-SINGLE-SOURCE(G, s)
    repeat |V| − 1 times:
        for each edge (u, v) in E:  RELAX(u, v, w)
    for each edge (u, v) in E:
        if d[u] + w(u,v) < d[v]:  return FALSE      // negative cycle reachable
    return TRUE
```

### The relaxation properties, stated precisely
All of these hold for *any* sequence of `RELAX` calls after initialisation:

* **Triangle inequality:** for every edge $(u,v)$, $\delta(s,v)\le\delta(s,u)+w(u,v)$.
* **Upper bound:** $d[v]\ge\delta(s,v)$ always, and once $d[v]=\delta(s,v)$ it never changes.
* **No path:** if $v$ is unreachable, $d[v]=\infty$ forever.
* **Convergence:** if $s\leadsto u\to v$ is a shortest path and $d[u]=\delta(s,u)$ before $(u,v)$ is relaxed, then $d[v]=\delta(s,v)$ afterwards.
* **Path relaxation:** if $p=\langle s=v_0,\dots,v_k\rangle$ is a shortest path and its edges are relaxed in the order $(v_0,v_1),(v_1,v_2),\dots$ — possibly interleaved with other relaxations — then $d[v_k]=\delta(s,v_k)$.
* **Predecessor subgraph:** once all $d[v]=\delta(s,v)$, the $\pi$ edges form a shortest-paths tree rooted at $s$.

## Worked example
Vertices $s,a,b,c,d$; the edges are relaxed in this (deliberately bad) order each pass:
$(c,d,2),\ (b,c,-3),\ (a,b,2),\ (s,a,3),\ (s,b,6),\ (s,c,4),\ (a,d,9)$.

| after pass | $d[s]$ | $d[a]$ | $d[b]$ | $d[c]$ | $d[d]$ | what changed |
|---|---|---|---|---|---|---|
| 0 (init) | 0 | ∞ | ∞ | ∞ | ∞ | |
| 1 | 0 | 3 | 6 | 4 | 12 | first three edges see ∞ tails; then the source edges fire |
| 2 | 0 | 3 | 5 | 3 | 6 | $d\leftarrow c+2$, $c\leftarrow b-3$, $b\leftarrow a+2$ |
| 3 | 0 | 3 | 5 | 2 | 5 | $c\leftarrow 5-3$, $d\leftarrow 3+2$ |
| 4 | 0 | 3 | 5 | 2 | 4 | $d\leftarrow 2+2$ |

The final check finds no relaxable edge, so the answer is TRUE with shortest path $s\to a\to b\to c\to d$ of weight $3+2-3+2=4$. It has 4 edges, and because the edge order is the reverse of the path order, each pass pushes the correct value one edge further — exactly $|V|-1=4$ passes were needed.

**Negative cycle.** Edges $(s,a,1),(a,b,2),(b,c,-4),(c,a,1),(c,d,2)$: the cycle $a\to b\to c\to a$ has weight $2-4+1=-1$. Each pass lowers $a,b,c,d$ by one more (after pass 4: $d=(0,-3,0,-4,-2)$ for $s,a,b,c,d$). In the check pass $d[a]+w(a,b)=-3+2=-1<0=d[b]$, so the algorithm returns FALSE.

## Correctness
**Lemma (after $|V|-1$ passes).** If no negative cycle is reachable from $s$, then $d[v]=\delta(s,v)$ for every $v$ after the loop.
*Proof.* Take a reachable $v$. Because no negative cycle is reachable, some shortest path to $v$ is simple, so it has $k\le|V|-1$ edges $\langle v_0,\dots,v_k\rangle$. Pass $i$ relaxes every edge, in particular $(v_{i-1},v_i)$, so the edges of $p$ are relaxed in order during passes $1,\dots,k$; the path-relaxation property gives $d[v]=\delta(s,v)$. Unreachable vertices keep ∞ by the no-path property.

**Theorem (the check is right).**
*No negative cycle reachable ⇒ TRUE:* at the end $d[v]=\delta(s,v)\le\delta(s,u)+w(u,v)=d[u]+w(u,v)$ by the triangle inequality, so no test fires.
*Negative cycle $c=\langle v_0,\dots,v_k=v_0\rangle$ reachable ⇒ FALSE:* suppose instead $d[v_i]\le d[v_{i-1}]+w(v_{i-1},v_i)$ for all $i$. Summing round the cycle,
$\sum_i d[v_i]\le\sum_i d[v_{i-1}]+\sum_i w(v_{i-1},v_i)$. The two $d$-sums contain the same vertices, and all are finite (they are reachable), so they cancel: $0\le w(c)<0$, a contradiction.

## Complexity
Θ(V·E) time (early exit when a pass changes nothing).

Initialisation $\Theta(V)$, then $|V|-1$ passes of $\Theta(E)$ and a $\Theta(E)$ check: $\Theta(VE)$ (with an adjacency matrix a pass costs $\Theta(V^2)$, so $\Theta(V^3)$). Space: $\Theta(V)$ besides the graph. The early exit makes the best case $\Theta(E)$ but not the worst case. The number of passes actually needed is the maximum number of edges on a shortest path (plus one quiet pass to notice); [Yen's improvement](#/yen_bellman_ford) roughly halves the passes by ordering edges.

## When to use it
Graphs with negative weights: currency arbitrage detection (negative cycle in `−log` exchange rates), [difference constraints](#/difference_constraints), distance-vector routing (RIP), and as the reweighting step of [Johnson's algorithm](#/johnson). With non-negative weights prefer [Dijkstra](#/dijkstra).

**Variants.** *Negative cycles anywhere:* add a virtual source with 0-weight edges to every vertex (equivalently start with all $d=0$). *Marking $-\infty$:* after the loop, every vertex reachable from an endpoint of a still-relaxable edge has $\delta=-\infty$. *Queue-based (SPFA):* only re-relax edges out of vertices whose $d$ changed — same worst case. *DAGs:* one pass in topological order suffices ([DAG shortest paths](#/dag_shortest_paths)).

## In this implementation
`bellman_ford` returns `Option<(dist, pred)>`; `find_negative_cycle` (Exercise 24.1-6) extracts an explicit cycle by walking predecessors `n` steps back. Random graphs are cross-checked with Floyd–Warshall.

## Exam traps
* **Negative edges are fine; negative cycles are not.** Bellman–Ford is correct with negative edges; it only fails (returns FALSE) when a negative cycle is *reachable from s*. An unreachable negative cycle is not detected unless you add a virtual source.
* **$|V|-1$ passes, not $|E|$ and not $|V|$.** The bound comes from simple paths having at most $|V|-1$ edges. The extra pass is only the detector.
* **Edge order matters for speed, not correctness.** A lucky order can finish in one pass; the worst order needs all $|V|-1$.
* **Undirected graphs:** a single negative undirected edge $\{u,v\}$ is a negative 2-cycle $u\to v\to u$, so Bellman–Ford returns FALSE.
* **Don't relax from ∞.** In code, guard `d[u] < INF` before adding (∞ + negative weight must stay ∞).

## Practice problems
1. Relax the edges $(x,y,-1),(s,x,4),(y,z,2),(s,y,5),(s,z,8)$ in that order each pass, from source $s$. Give $d$ after each pass and the number of passes until nothing changes.
   **Solution.** Pass 1: $(x,y)$ and $(y,z)$ see ∞ tails, so $x=4$, $y=5$, $z=8$. Pass 2: $y=4-1=3$, then $z=3+2=5$. Pass 3: no change. Final $d=(s{:}0,x{:}4,y{:}3,z{:}5)$; 2 productive passes and 1 quiet pass.
2. Prove that $|V|-1$ passes can be necessary.
   **Solution.** Take a chain $s=v_0\to v_1\to\dots\to v_{n-1}$ with weight 1 per edge and list the edges in reverse order $(v_{n-2},v_{n-1}),\dots,(v_0,v_1)$. In pass $i$ only $(v_{i-1},v_i)$ has a finite tail before being scanned, so exactly one new vertex becomes final per pass and $v_{n-1}$ needs $n-1$ passes.
3. Explain how to output $-\infty$ for exactly the vertices whose shortest-path weight is $-\infty$, in $O(VE)$.
   **Solution.** Run the $|V|-1$ passes. Let $X$ be the heads $v$ of all edges $(u,v)$ that are still relaxable. A vertex has $\delta=-\infty$ iff it is reachable from a negative cycle that is reachable from $s$; every such cycle contains a relaxable edge (by the summation argument), and every relaxable edge's head is reachable from such a cycle. So BFS/DFS from all of $X$ and set $d=-\infty$ for every vertex reached: $O(V+E)$ extra.
4. Suppose every shortest path from $s$ has at most $m$ edges, but you do not know $m$. How long does Bellman–Ford with early exit take?
   **Solution.** After pass $m$ all estimates are exact (path relaxation), so pass $m+1$ changes nothing and the loop stops: $O((m+1)E)$ time.
5. Why can't you add a constant $C$ to every edge to make the weights non-negative and run Dijkstra?
   **Solution.** A path with $k$ edges gains $kC$, which favours paths with few edges. Take $s\to t$ of weight 0 and $s\to a\to t$ with weights $1,-3$ (total $-2$, the true shortest). With $C=3$ the direct edge costs 3 and the two-edge path $4+0=4$, so the wrong path wins. Johnson's reweighting $w'(u,v)=w(u,v)+h(u)-h(v)$ works because the $h$ terms telescope along every path.
