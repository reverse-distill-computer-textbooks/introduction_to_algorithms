# Depth-First Search

## What it is
DFS explores as deep as possible along each branch before backtracking. It timestamps each vertex with a **discovery time** `d[v]` and **finish time** `f[v]` and produces a **depth-first forest**. These timestamps reveal the structure of the graph and power topological sort, strongly connected components, cycle detection and biconnectivity.

**Definitions.** DFS runs over the whole graph: it starts a new tree from every vertex still undiscovered, so the result is a **depth-first forest** $G_\pi$ of trees, one per restart. A single global clock ticks at every discovery and every finish, so $1\le d[v]<f[v]\le 2|V|$. Vertex $v$ is a **descendant** of $u$ if $u$ lies on the tree path from the root to $v$.

## How it works
Colour vertices white/gray/black. `DFS-VISIT(u)` marks `u` gray, records `d[u]`, recursively visits each white neighbour, then marks `u` black and records `f[u]`.

```text
DFS(G)
    for each u in V:  color[u] = WHITE;  π[u] = NIL
    time = 0
    for each u in V:
        if color[u] == WHITE:  DFS-VISIT(G, u)

DFS-VISIT(G, u)
    time = time + 1;  d[u] = time;  color[u] = GRAY
    for each v in Adj[u]:
        if color[v] == WHITE:
            π[v] = u;  DFS-VISIT(G, v)
    color[u] = BLACK
    time = time + 1;  f[u] = time
```
At any moment the gray vertices are exactly the recursion stack: the tree path from the current root to the current vertex.

**Parenthesis theorem.** For any `u, v` either the intervals `[d,f]` are disjoint or one contains the other; the latter happens exactly when one is a descendant of the other (white-path theorem: `v` is a descendant of `u` iff at time `d[u]` there is a path of white vertices from `u` to `v`).

**Edge classification** when examining `(u, v)`:
| `v` is… | kind |
|---|---|
| white | **tree** edge |
| gray | **back** edge (a cycle!) |
| black, `d[u] < d[v]` | **forward** edge |
| black, `d[u] > d[v]` | **cross** edge |

```mermaid
flowchart TB
  u["u 1/8"] --> v["v 2/7"] --> y["y 3/6"] --> x["x 4/5"]
  x -. back .-> v
  u -. forward .-> x
  w["w 9/12"] -. cross .-> y
  w --> z["z 10/11"]
```

## Why the theorems hold
* **Parenthesis theorem.** If $d[u]<d[v]$: either $v$ is discovered while $u$ is gray — then $v$ is pushed on top of $u$ in the recursion and finishes first, so $[d[v],f[v]]\subset[d[u],f[u]]$ and $v$ is a descendant — or $v$ is discovered after $u$ finished, giving $f[u]<d[v]$ (disjoint). Partial overlap is impossible because recursive calls nest like brackets.
* **White-path theorem.** (⇒) Every vertex on the tree path from $u$ to a descendant $v$ is discovered after $u$, so it is white at time $d[u]$. (⇐) Suppose a white path $u\leadsto v$ exists at $d[u]$ but $v$ is not a descendant; take the first such vertex $v$ on the path and its predecessor $x$ (a descendant, or $u$ itself). Then $f[x]\le f[u]$, and $v$ must be discovered before $x$ finishes because $x$ scans the edge $(x,v)$; since $d[u]<d[v]<f[x]\le f[u]$, the parenthesis theorem makes $v$ a descendant — contradiction.
* **Undirected graphs have only tree and back edges.** For an edge $\{u,v\}$ with $d[u]<d[v]$, $v$ is discovered while $u$ is gray (u will scan the edge before finishing), so $v$ is a descendant. If $\{u,v\}$ is first explored from $v$, $u$ is gray: back edge; if from $u$, $v$ is white: tree edge.
* **A directed graph is acyclic iff DFS finds no back edge.** A back edge $(u,v)$ plus the tree path $v\leadsto u$ is a cycle. Conversely, if there is a cycle, let $v$ be its first discovered vertex and $(u,v)$ the cycle edge into it; at $d[v]$ the rest of the cycle is a white path from $v$ to $u$, so $u$ becomes a descendant of $v$, and when $u$ scans $(u,v)$, $v$ is gray: a back edge.
* **Topological order.** In a DAG every edge $(u,v)$ has $f[v]<f[u]$ ($v$ white → tree/forward, finishes first; $v$ black → already finished; $v$ gray impossible). So listing vertices by decreasing finish time is a [topological sort](#/topological_sort).

## Worked example
Directed graph, adjacency lists $a:[b,c,d]$, $b:[c]$, $c:[a]$, $d:[c]$, $e:[d,f]$, $f:[e]$; the main loop tries $a,\dots,f$ in order.

| vertex | $a$ | $b$ | $c$ | $d$ | $e$ | $f$ |
|---|---|---|---|---|---|---|
| $d/f$ | 1/8 | 2/5 | 3/4 | 6/7 | 9/12 | 10/11 |

Trace: visit $a$ (1) → $b$ (2) → $c$ (3); $c$ scans $a$: gray ⇒ $(c,a)$ **back**; $c$ finishes (4), $b$ finishes (5). Back in $a$: $c$ is black and $d[a]=1<3$ ⇒ $(a,c)$ **forward**. $a\to d$ is a **tree** edge (6); $d$ scans $c$: black with $d[d]=6>3$ ⇒ $(d,c)$ **cross**; $d$ finishes (7), $a$ finishes (8). New tree at $e$ (9): $(e,d)$ **cross** (black, $9>6$), $(e,f)$ tree (10), $(f,e)$ back; $f$ finishes (11), $e$ (12). Two back edges ⇒ the graph has cycles ($a\to b\to c\to a$ and $e\to f\to e$). The intervals nest exactly as the forest: $[1,8]\supset[2,5]\supset[3,4]$, $[1,8]\supset[6,7]$, $[9,12]\supset[10,11]$.

## Complexity
Θ(V + E).

The two loops in DFS cost $\Theta(V)$ outside the calls. DFS-VISIT is called exactly once per vertex (only on white vertices, which it immediately turns gray), and the call on $u$ scans $\mathrm{Adj}[u]$ once, so the scans total $\sum_u|\mathrm{Adj}[u]|=\Theta(E)$. Hence $\Theta(V+E)$ with adjacency lists ($\Theta(V^2)$ with a matrix). Space: $\Theta(V)$ for colours and timestamps, plus recursion depth up to $V$ (which is why implementations often use an explicit stack).

## When to use it
Cycle detection (a directed graph is acyclic iff DFS yields no back edge), [topological sorting](#/topological_sort), [strongly connected components](#/strongly_connected_components), [articulation points](#/biconnected_components), maze solving.

Contrast with [BFS](#/breadth_first_search): BFS gives shortest hop distances and never produces forward edges ([BFS edge classification](#/bfs_edge_classification)); DFS gives nesting structure (timestamps) instead.

## In this implementation
Iterative (explicit stack) so deep graphs cannot overflow the call stack. The tests assert the parenthesis theorem and the timestamp pattern that characterises each edge kind on random digraphs, plus the timestamps of Figure 22.4.

## Exam traps
* **Gray vs black decides back vs forward/cross**, and $d[u]$ vs $d[v]$ decides forward vs cross. A self-loop is a back edge.
* **Timestamp patterns:** tree/forward: $d[u]<d[v]<f[v]<f[u]$; back: $d[v]\le d[u]<f[u]\le f[v]$; cross: $d[v]<f[v]<d[u]<f[u]$. Cross edges always point to an *earlier-finished* vertex.
* **Undirected DFS: tree and back edges only.** BFS on undirected graphs is the opposite (tree and cross only).
* **Topological sort uses decreasing *finish* times**, not discovery times.
* The forest (and the classification) depends on vertex and adjacency order; the *number* of trees can differ too, but "has a back edge" does not.

## Practice problems
1. DFS gives $d/f$ times $u=2/9$, $v=3/4$, $x=5/8$, $y=10/11$. Classify the edges $(u,x)$ (found by $u$ after $v$ finished, $x$ already black), $(x,u)$, $(y,v)$, $(x,v)$.
   **Solution.** $(u,x)$: $[5,8]\subset[2,9]$ and $x$ was black ⇒ forward. $(x,u)$: $u$ is an ancestor (gray when scanned) ⇒ back. $(y,v)$: $[3,4]$ ends before $[10,11]$ starts ⇒ cross. $(x,v)$: $v$ finished at 4 before $x$ was discovered at 5, intervals disjoint ⇒ cross.
2. A connected undirected graph has $V$ vertices and $E$ edges. How many back edges does any DFS find?
   **Solution.** The forest is one spanning tree with $V-1$ tree edges, and every other edge is a back edge (no forward/cross in undirected DFS), so exactly $E-V+1$.
3. Topologically sort the DAG $p\to q$, $p\to r$, $q\to s$, $r\to s$, $t\to r$ (alphabetical adjacency and main-loop order).
   **Solution.** DFS: $p$ 1, $q$ 2, $s$ 3/4, $q$ /5, $r$ 6/7, $p$ /8, $t$ 9/10. Decreasing finish: $t,p,r,q,s$. Check: every edge goes left to right ($p$ before $q,r$; $q,r$ before $s$; $t$ before $r$).
4. Show that DFS on a directed graph can produce more than one tree even if the graph is weakly connected.
   **Solution.** Graph $b\to a$ with main-loop order $a,b$: DFS from $a$ finds no out-edges and finishes; $b$ is still white, so a second tree starts at $b$, and $(b,a)$ becomes a cross edge.
5. Explain how DFS decides in $O(V+E)$ whether a directed graph has a cycle, and output one.
   **Solution.** Run DFS; at the first back edge $(u,v)$ ($v$ gray), $v$ is an ancestor of $u$, so follow $\pi$ from $u$ up to $v$ and append the edge $(u,v)$: that is a cycle. If no back edge appears the graph is acyclic (theorem above).
