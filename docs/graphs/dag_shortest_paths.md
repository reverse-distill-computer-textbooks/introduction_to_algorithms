# Shortest Paths in a DAG

## What it is
In a **directed acyclic graph** shortest paths are easy even with negative weights — no negative cycle can exist. Topologically sorting the vertices lets us relax each edge exactly once, in an order that guarantees every shortest path is relaxed front to back (the path-relaxation property).

**Problem.** Input: a DAG $G=(V,E)$, arbitrary real weights $w$, a source $s$. Output: $d[v]=\delta(s,v)$ for every $v$ ($\infty$ if $v$ is unreachable) and predecessors $\pi$. Because $G$ has no cycles at all, every $\delta(s,v)$ is finite or $\infty$, never $-\infty$.

## How it works
1. [Topologically sort](#/topological_sort) the vertices.
2. Initialise `d[s] = 0`, all others `∞`.
3. For each vertex `u` in topological order, relax every edge `(u, v)`.

Because all predecessors of `u` come before `u`, its estimate is final when `u` is processed.

```mermaid
flowchart LR
  r((r)) -- 5 --> s((s 0))
  r -- 3 --> t((t 2))
  s -- 2 --> t
  s -- 6 --> x((x 6))
  t -- 7 --> x
  t -- 4 --> y((y 5))
  t -- 2 --> z((z 3))
  x -- "-1" --> y
  x -- 1 --> z
  y -- "-2" --> z
```
Negating the weights turns this into a **longest-path** algorithm — the *critical-path method* for PERT charts (Section 24.2): the longest path in a task DAG is the minimum project duration.

```text
DAG-SHORTEST-PATHS(G, w, s)
    order = TOPOLOGICAL-SORT(G)          // DFS finish times, or Kahn's queue
    for each v in V:  d[v] = ∞;  π[v] = NIL
    d[s] = 0
    for each u in order:
        for each v in Adj[u]:
            RELAX(u, v, w)               // skip when d[u] = ∞
```

## Correctness
**Claim.** When $u$ is reached in the outer loop, $d[u]=\delta(s,u)$.

*Proof.* If $u$ is unreachable, $d[u]$ stays $\infty$ (no-path property). Otherwise take a shortest path $p=\langle s=v_0,v_1,\dots,v_k=u\rangle$ (one exists and is simple since there are no cycles). Every edge $(v_{i-1},v_i)$ goes forward in topological order, so $v_0,v_1,\dots,v_k$ are processed in this order, and the edge $(v_{i-1},v_i)$ is relaxed while processing $v_{i-1}$. Thus the edges of $p$ are relaxed in path order, and the path-relaxation property gives $d[u]=\delta(s,u)$ by the time $u$ is processed. Vertices before $s$ in the order are unreachable from $s$ and keep $\infty$.

Equivalently, this is the dynamic program
$$\delta(s,v)=\min_{(u,v)\in E}\{\delta(s,u)+w(u,v)\},\qquad \delta(s,s)=0,$$
evaluated in topological order so that every right-hand side is already known.

## Worked example
Edges: $q\to s$ 2, $s\to a$ 3, $s\to b$ 6, $a\to b$ −2, $a\to c$ 4, $b\to c$ 1, $b\to t$ 5, $c\to t$ −3. A topological order is $q,s,a,b,c,t$; source $s$.

| process | $d[q]$ | $d[s]$ | $d[a]$ | $d[b]$ | $d[c]$ | $d[t]$ |
|---|---|---|---|---|---|---|
| init | ∞ | 0 | ∞ | ∞ | ∞ | ∞ |
| $q$ | ∞ | 0 | ∞ | ∞ | ∞ | ∞ |
| $s$ | | | 3 | 6 | ∞ | ∞ |
| $a$ | | | | **1** | 7 | ∞ |
| $b$ | | | | | **2** | 6 |
| $c$ | | | | | | **−1** |
| $t$ | | | | | | |

$q$ comes first but is unreachable from $s$, so relaxing $q\to s$ does nothing ($d[q]=\infty$). Answer: $\delta=(\infty,0,3,1,2,-1)$; e.g. the path $s\to a\to b\to c\to t$ has weight $3-2+1-3=-1$.

**Longest paths on the same DAG** (negate the weights, or replace min by max with $-\infty$ initial values): $a=3$, $b=\max(6,\,3-2)=6$, $c=\max(3+4,\,6+1)=7$, $t=\max(6+5,\,7-3)=11$. The critical path is $s\to b\to t$ with length 11.

## Complexity
Θ(V + E).

Topological sort is $\Theta(V+E)$; initialisation $\Theta(V)$; the loop visits each vertex once and each edge once ($\sum_u|\mathrm{Adj}[u]|=|E|$) with $O(1)$ work per relaxation. Space $\Theta(V)$ besides the graph. This beats [Dijkstra](#/dijkstra) ($O((V+E)\lg V)$) and [Bellman–Ford](#/bellman_ford) ($O(VE)$), and works with negative weights.

## When to use it
Project scheduling, build pipelines, dynamic programs defined on DAGs (every DP is a shortest/longest-path problem in its subproblem DAG; see [rod cutting](#/rod_cutting)), genome assembly.

**Critical-path method (PERT).** Model each job as an edge whose weight is its duration (or put durations on vertices by splitting each job vertex $v$ into $v_{\text{in}}\to v_{\text{out}}$). The longest path from the start to the end is the earliest possible finish time; jobs on it have zero slack.

## In this implementation
Uses an internal Kahn ordering; `dag_longest_paths` returns `None` for unreachable vertices. Random DAGs with negative weights are compared with [Bellman–Ford](#/bellman_ford).

## Exam traps
* **Longest path is easy only in DAGs.** In general graphs the longest *simple* path problem is NP-hard (it contains Hamiltonian path); negating weights would create negative cycles.
* **Unreachable vertices before $s$:** relaxing from a vertex with $d=\infty$ must do nothing; in code, guard against $\infty+w$.
* **Any topological order works**, not only the DFS one; Kahn's in-degree queue is fine.
* **One pass suffices** — this is Bellman–Ford with the perfect edge order, so no $|V|-1$ repetition and no cycle check.

## Practice problems
1. Why can a DAG never have $\delta(s,v)=-\infty$, even with negative weights?
   **Solution.** $-\infty$ requires a negative-weight cycle on some $s\leadsto v$ path. A DAG has no cycles, so there are finitely many paths from $s$ to $v$ and the minimum over them is attained.
2. Give a linear-time algorithm to count the paths from $s$ to every vertex of a DAG.
   **Solution.** Same skeleton with $(+,\cdot)$ replaced: $N[s]=1$, all others 0; for each $u$ in topological order and each edge $(u,v)$ do $N[v]\mathrel{+}=N[u]$. Correct because every path into $v$ ends with exactly one edge $(u,v)$ and $N[u]$ is complete when $u$ is processed. $\Theta(V+E)$.
3. Jobs $A$ (3 days), $B$ (2), $C$ (4), $D$ (1) with precedences $A\prec C$, $B\prec C$, $C\prec D$, $A\prec D$. What is the shortest project duration and which jobs are critical?
   **Solution.** Earliest finish: $A=3$, $B=2$, $C=\max(3,2)+4=7$, $D=\max(7,3)+1=8$. Duration 8; the critical path is $A\to C\to D$ ($3+4+1$). $B$ has slack 1 (it could finish at day 3).
4. You run DAG-SHORTEST-PATHS but by mistake process the vertices in reverse topological order. What happens?
   **Solution.** Every vertex reachable from $s$ comes *before* $s$ in reverse topological order, so when it is processed its estimate is still $\infty$ and its edges do nothing. When $s$ is finally processed it sets $d[v]=w(s,v)$ for its out-neighbours, which have already been processed and never propagate further. Output: $w(s,v)$ for out-neighbours of $s$, $\infty$ everywhere else — wrong in general.
5. Explain why the algorithm also solves the single-*destination* problem and how.
   **Solution.** Reverse every edge; the reversed graph is still a DAG, and shortest paths from $t$ in the reverse graph are shortest paths to $t$ in the original. Equivalently, process vertices in *reverse* topological order with $D[u]=\min_{(u,v)}\{w(u,v)+D[v]\}$, $D[t]=0$.
