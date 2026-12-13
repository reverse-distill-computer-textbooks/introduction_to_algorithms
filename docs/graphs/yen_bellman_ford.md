# Yen's Improvement to Bellman-Ford

## What it is
[Bellman–Ford](#/bellman_ford) relaxes every edge `|V| − 1` times because a shortest path may have `|V| − 1` edges. Problem 24-1 shows how to **roughly halve the number of passes** by choosing a clever order in which to relax edges (J. Y. Yen, 1970).

**Problem.** Single-source shortest paths: a directed graph $G = (V, E)$ with real weights (negative allowed), a source $s$; compute $\delta(s, v)$ for every $v$, or report a negative cycle reachable from $s$. **Relaxing** edge $(u,v)$ means: if $d[u] + w(u,v) < d[v]$ then $d[v] = d[u] + w(u,v)$.

**Learning outcomes:** split edges into two DAGs by a vertex order; explain why one pass settles a forward run and a backward run; derive the $\lceil |V|/2 \rceil$ pass bound from the path-relaxation property; detect negative cycles with the extra pass.

## How it works
Fix any linear order of the vertices `v₁, …, v_{|V|}`. Split the edges into
* `E_f` — **forward** edges `(vᵢ, vⱼ)` with `i < j`; the graph `(V, E_f)` is a DAG, and
* `E_b` — **backward** edges with `i > j`; likewise acyclic.

Each pass relaxes all of `E_f` in order of increasing source index, then all of `E_b` in order of decreasing source index. Along any shortest path, call a maximal stretch of forward edges a *forward run* and of backward edges a *backward run*. Within a pass, the sweep over `E_f` relaxes an entire forward run in one go (the edges appear in the order they are needed), and likewise `E_b` for a backward run. A path has at most `|V| − 1` edges and the runs alternate, so after pass `i` at least the first `2i − 1` runs are settled (only `2i − 1` if the path starts with a backward run, which the first forward sweep cannot help): **`⌈|V|/2⌉` passes** (plus one to detect negative cycles) suffice. A vertex numbering that makes shortest paths zig-zag (`0 → 8 → 1 → 7 → …`) is the worst case; ordinary Bellman–Ford with edges in an unlucky order needs a pass per edge.

```mermaid
flowchart LR
  P["one pass"] --> F["E_f by increasing source<br/>(settles a forward run)"] --> B["E_b by decreasing source<br/>(settles a backward run)"]
```

### Pseudocode
```text
YEN-BELLMAN-FORD(G, w, s)              // vertices numbered 1..n
  E_f = edges (u,v) with u < v, sorted by increasing u
  E_b = edges (u,v) with u > v, sorted by decreasing u
  d[v] = ∞ for all v;  d[s] = 0
  repeat ⌈n/2⌉ times
      for (u,v) in E_f: RELAX(u, v)
      for (u,v) in E_b: RELAX(u, v)
  for each (u,v) in E:                 // one more check, as in plain Bellman–Ford
      if d[u] + w(u,v) < d[v]: return "negative cycle reachable from s"
  return d
```
Sorting by source index (rather than as a full topological order) is enough: in $E_f$ every edge into $x$ comes from a smaller index, so all of them are relaxed before any edge out of $x$.

## Correctness
**Path-relaxation property** (from [Bellman–Ford](#/bellman_ford)): if $p = \langle s = x_0, x_1, \dots, x_k \rangle$ is a shortest path and its edges are relaxed in the order $(x_0,x_1), (x_1,x_2), \dots$ — possibly with other relaxations interleaved — then afterwards $d[x_k] = \delta(s, x_k)$, and it never changes again (the upper-bound property: $d \ge \delta$ always).

Take a shortest path with no negative cycle around (so it can be chosen simple, $k \le |V| - 1$ edges) and cut it into maximal runs of forward and backward edges. A forward run $x_a < x_{a+1} < \dots < x_b$ appears in $E_f$ in exactly this order (sources increase), so one sweep over $E_f$ relaxes the whole run in order; likewise one sweep over $E_b$ handles a backward run. Runs alternate. Number them so that run 1 is forward, inserting an empty forward run 1 if the path starts backwards; there are then at most $k + 1 \le |V|$ runs. Each pass is "F-sweep then B-sweep", so pass $i$ finishes run $2i - 1$ in its first sweep and run $2i$ in its second. After $\lceil |V|/2 \rceil$ passes runs $1, \dots, 2\lceil |V|/2 \rceil \supseteq 1, \dots, |V|$ are done — all of them. Then all distances are final, and as usual a further improvement in the check pass proves a reachable negative cycle.

## Worked example
Vertices 0–5 in numeric order, source 0. Edges: $0 \to 5$ (1), $5 \to 1$ (1), $1 \to 4$ (1), $4 \to 2$ ($-2$), $2 \to 3$ (1), $0 \to 3$ (9), $0 \to 2$ (7), $3 \to 1$ (4).

$E_f$ (increasing source): $0{\to}5, 0{\to}3, 0{\to}2, 1{\to}4, 2{\to}3$. $E_b$ (decreasing source): $5{\to}1, 4{\to}2, 3{\to}1$.

| after | d[0] | d[1] | d[2] | d[3] | d[4] | d[5] |
|---|---|---|---|---|---|---|
| start | 0 | ∞ | ∞ | ∞ | ∞ | ∞ |
| pass 1, $E_f$ | 0 | ∞ | 7 | 8 | ∞ | 1 |
| pass 1, $E_b$ | 0 | 2 | 7 | 8 | ∞ | 1 |
| pass 2, $E_f$ | 0 | 2 | 7 | 8 | 3 | 1 |
| pass 2, $E_b$ | 0 | 2 | 1 | 8 | 3 | 1 |
| pass 3, $E_f$ | 0 | 2 | 1 | 2 | 3 | 1 |
| pass 3, $E_b$ | no change | | | | | |

The shortest path to 3 is $0 \to 5 \to 1 \to 4 \to 2 \to 3$ (length $1 + 1 + 1 - 2 + 1 = 2$) with five alternating runs F, B, F, B, F; they finish in the order the table shows, and $\lceil 6/2 \rceil = 3$ passes suffice. Plain Bellman–Ford with the edges listed in the reverse of path order ($2{\to}3, 4{\to}2, 1{\to}4, 5{\to}1, 0{\to}5$, then the rest) improves one vertex of the path per pass and needs all $|V| - 1 = 5$ passes.

## Complexity
`O(VE)` as before, but with half the passes — a constant-factor speed-up of about 2.

**Derivation.** Splitting and sorting the edges: $O(E \lg E)$ once (or $O(V + E)$ with bucket sort by source index). Each pass relaxes every edge once: $\Theta(E)$; $\lceil V/2 \rceil + 1$ passes give $O(VE)$, about half the $|V|$ passes of the plain algorithm. Space $\Theta(V + E)$. Like plain Bellman–Ford, the loop may stop early after a pass with no change.

## When to use it
Single-source shortest paths with negative edges on graphs with a natural vertex ordering (e.g. layered networks, DP lattices), and as an example of how the *order of relaxations* can matter as much as their number (compare [DAG shortest paths](#/dag_shortest_paths), which uses a topological order).

**Variants (companion material).** Choosing the vertex order uniformly at random makes long zig-zags unlikely; randomized analyses show the expected number of passes drops to roughly a third of $|V|$. Yen also observed that an edge need not be relaxed if its source's $d$ did not change since the previous sweep, which saves more work in practice.

## Exam traps
* Sorting $E_b$ by **increasing** source: then a backward run $5 \to 3 \to 1$ would be relaxed in the wrong order ($3 \to 1$ before $5 \to 3$).
* Claiming the bound is $|V|/2$ runs instead of passes, or forgetting the extra checking pass for negative cycles.
* Thinking $E_f$ or $E_b$ alone could contain a cycle: along any edge of $E_f$ the index strictly increases, so each is a DAG.
* The improvement is a constant factor; the asymptotic bound stays $O(VE)$.

## Practice problems
1. For $|V| = 9$, how many passes does Yen's method need in the worst case, and how many does plain Bellman–Ford use?
   **Solution.** Yen: $\lceil 9/2 \rceil = 5$ passes (plus the check). Plain: $|V| - 1 = 8$ passes (plus the check).
2. A shortest path's vertex sequence is 0, 4, 2, 6, 1, 5, 3 under the chosen numbering. How many runs does it have, and after which pass is the last vertex settled?
   **Solution.** Directions: 0→4 F, 4→2 B, 2→6 F, 6→1 B, 1→5 F, 5→3 B — six runs of one edge each, starting forward. Pass 1 settles runs 1–2, pass 2 runs 3–4, pass 3 runs 5–6: vertex 3 is final after pass 3.
3. Show that if the vertices are numbered in a topological order of a DAG, one pass suffices.
   **Solution.** Then every edge goes from a smaller to a larger index, so $E_b = \emptyset$ and every shortest path is a single forward run, relaxed in order during the first $E_f$ sweep. This is exactly [DAG shortest paths](#/dag_shortest_paths).
4. Why must the shortest path be taken as *simple* in the pass-count argument?
   **Solution.** The count uses $k \le |V| - 1$ edges. Without negative cycles, any shortest walk can be shortened to a simple path of the same length by removing cycles of non-negative weight, so a simple shortest path exists; with a negative cycle reachable from $s$ shortest paths are undefined and the check pass detects it.

## In this implementation
Edges are sorted once per call; tests check equality with Bellman–Ford on 200 random graphs with negative weights (generated without negative cycles via potentials), the `⌈n/2⌉` pass bound, and the zig-zag worst case with `n = 21`. `yen_bellman_ford` runs at most $n$ passes, stops at the first pass that changes nothing and returns the distances with the number of passes that made a change, or `None` if the distances were still changing after $n$ passes (negative cycle); `plain_passes` counts the passes of the ordinary method in the given edge order.
