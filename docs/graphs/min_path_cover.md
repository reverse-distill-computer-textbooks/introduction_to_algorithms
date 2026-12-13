# Minimum Path Cover of a DAG

## What it is
A **path cover** of a directed acyclic graph `G` is a set of paths such that every vertex lies on at least one path. Problem 26-2 asks for the *minimum* number of paths. Variants: the paths must be **vertex-disjoint**, or may **share** vertices. It is solved by reduction to [bipartite matching](#/maximum_bipartite_matching) — a typical use of flows beyond routing.

**Definitions.** A path may have length 0 (a single vertex), so a cover always exists: $|V|$ one-vertex paths. In the **vertex-disjoint** version every vertex lies on exactly one path. In the **overlapping** version paths may share vertices; equivalently, a path may "jump" from $u$ to any $v$ reachable from $u$. An **antichain** is a set of vertices no two of which are joined by a path in either direction.

## How it works
**Vertex-disjoint paths.** Build a bipartite graph with a left copy `v_out` and a right copy `v_in` of every vertex, and an edge `u_out — v_in` for every edge `(u, v)` of `G`. A matching `M` chooses a set of edges in which each vertex has at most one successor and one predecessor, i.e. a set of disjoint paths; the number of paths is `|V| − |M|` (every matched edge merges two paths). Maximising `|M|` ([Hopcroft–Karp](#/hopcroft_karp) or max-flow) minimises the cover: **`|V| − |M*|`**.

**Overlapping paths.** First add an edge `(u, v)` whenever `v` is reachable from `u` (the transitive closure, via [Warshall](#/floyd_warshall)); skipping over vertices is then free. By **Dilworth's theorem** the minimum number of paths in this setting equals the size of a **maximum antichain** (a largest set of pairwise unreachable vertices).

```mermaid
flowchart LR
  subgraph "left (out)"
    a0["0"] & a1["1"] & a2["2"]
  end
  subgraph "right (in)"
    b1["1"] & b2["2"] & b3["3"]
  end
  a0 --> b1
  a1 --> b2
  a0 --> b3
```

### Pseudocode
```text
MIN-DISJOINT-PATH-COVER(G = (V, E)):          // G a DAG
  build bipartite B: left copies {u_out}, right copies {v_in}, edge u_out — v_in per (u,v) ∈ E
  M = MAXIMUM-MATCHING(B)                       // Hopcroft–Karp or max flow
  next[u] = v if u_out — v_in ∈ M, else NIL
  for each v with no matched v_in (no predecessor):        // path heads
      output the path v, next[v], next[next[v]], ... until NIL
  // number of paths = |V| − |M|

MIN-OVERLAPPING-PATH-COVER(G):
  G* = TRANSITIVE-CLOSURE(G)                    // Warshall, O(V³)
  return MIN-DISJOINT-PATH-COVER(G*)            // expand each closure edge back into a G-path
```

## Correctness
**Bijection between disjoint covers and matchings.** Given a vertex-disjoint cover $\mathcal P$, the set of all path edges $\{u_{out}v_{in} : (u,v) \text{ consecutive on a path}\}$ is a matching (each vertex has at most one successor and one predecessor on its path). Conversely, given a matching $M$, follow `next` pointers: every vertex has out-degree and in-degree $\le 1$ in the chosen edges, and $G$ is acyclic, so the chosen edges form vertex-disjoint paths covering everything (unchosen vertices are length-0 paths).

**Counting.** Start with $|V|$ one-vertex paths; each chosen edge joins the end of one path to the head of another, reducing the count by one. Equivalently, every path has exactly one head (a vertex whose $v_{in}$ is unmatched), and there are $|V| - |M|$ unmatched right copies. So the number of paths is $|V| - |M|$, minimised exactly when $|M|$ is maximum.

**Why acyclicity matters.** In a graph with a cycle, a matching can select the cycle's edges, which do not form a path; the formula then undercounts.

**Overlapping version.** A cover by possibly overlapping paths in $G$ can be turned into a vertex-disjoint cover of the same size in $G^*$: walk along the paths and, whenever a vertex was already covered, skip it — the jump over it is an edge of the closure. Conversely a disjoint path in $G^*$ expands into a path of $G$. So the minimum overlapping cover of $G$ equals the minimum disjoint cover of $G^*$.

**Dilworth's theorem.** In a finite partial order (here: reachability in a DAG), the minimum number of chains covering all elements equals the maximum size of an antichain. The easy half: two vertices of an antichain cannot lie on one path, so every cover has at least as many paths as the largest antichain. The other half follows from König's theorem applied to the bipartite graph of $G^*$.

## Worked example
DAG with edges `0→2`, `1→2`, `2→3`, `2→4` (two sources feeding vertex 2, which feeds two sinks).

**Disjoint.** Bipartite edges: $0_{out}2_{in}$, $1_{out}2_{in}$, $2_{out}3_{in}$, $2_{out}4_{in}$. Only one edge can enter $2_{in}$ and only one can leave $2_{out}$, so $|M^*| = 2$, e.g. $\{0_{out}2_{in},\ 2_{out}3_{in}\}$. Paths: $5 - 2 = 3$: `0 → 2 → 3`, `1`, `4`. (The implementation returns `[[0,2,3],[1],[4]]`.)

**Overlapping.** The closure adds $0\to3, 0\to4, 1\to3, 1\to4$. A maximum matching in its bipartite graph has size 3 (e.g. $0\to2$, $2\to3$, $1\to4$), so $5 - 3 = 2$ paths: `0 → 2 → 3` and `1 → (2) → 4`, where the second path jumps over the already covered vertex 2, i.e. uses `1 → 2 → 4` in $G$. Check with Dilworth: $\{0, 1\}$ (and $\{3,4\}$) are antichains of size 2, and no antichain of size 3 exists, since 2 is comparable to everything and each of 0, 1 reaches each of 3, 4, so an antichain lies inside $\{0,1\}$ or inside $\{3,4\}$. ✓

## Complexity
`O(E√V)` with Hopcroft–Karp (plus `O(V³)` for the closure in the overlapping variant).

The bipartite graph has $2|V|$ vertices and $|E|$ edges; extracting the paths is $O(V)$. The closure can have $\Theta(V^2)$ edges, so the overlapping variant's matching costs $O(V^2 \sqrt V) = O(V^{2.5})$, dominated by the $O(V^3)$ closure.

## When to use it
Scheduling tasks on the fewest machines/workers, covering a test suite's code paths with the fewest runs, minimising the number of buses or trains for fixed timetabled trips, and as the standard illustration of Dilworth's theorem.

**Fleet example.** Trips are vertices; put an edge $i \to j$ if one vehicle can finish trip $i$ and reach the start of trip $j$ in time (this relation is acyclic, ordered by time). A minimum vertex-disjoint path cover is a minimum fleet, each path being one vehicle's day.

## In this implementation
The vertex-disjoint cover is validated (partition of the vertices into real paths) and compared with an exhaustive search; the overlapping version is compared with a brute-force maximum antichain for DAGs of up to 8 vertices.

`min_disjoint_path_cover(n, edges)` runs a local Hopcroft–Karp with left side = tails and right side = heads, then starts a path at every vertex without a matched predecessor and follows `nxt` pointers; it returns the paths themselves. `min_path_cover_with_overlap(n, edges)` builds the closure with Warshall's triple loop and returns only the number of paths.

## Exam traps
* The answer is $|V| - |M^*|$, not $|M^*|$.
* Each vertex needs **two** copies; using one copy per vertex in a single bipartite graph is not even bipartite in general.
* The reduction needs a **DAG**; with cycles a matching can pick a cycle.
* Disjoint and overlapping covers differ: for the worked example the answers are 3 and 2.
* Dilworth's theorem uses reachability (the closure), not just direct edges: in the path `0→1→2`, vertices 0 and 2 are comparable even though no edge joins them.

## Practice problems
1. Find a minimum vertex-disjoint path cover of the DAG with edges `0→1`, `1→2`, `0→3`, `3→2`, `2→4`, `5→3`.
   **Solution.** Each vertex can have one successor and one predecessor in the cover. A maximum matching has size 4, e.g. $0\to1$, $1\to2$, $2\to4$, $5\to3$ (vertex 3's successor 2 is already taken). Paths: $6 - 4 = 2$: `0 → 1 → 2 → 4` and `5 → 3`. Two is optimal because the sources 0 and 5 each start a path.

2. What are the minimum disjoint and overlapping covers of a directed path `0→1→…→(n−1)`, and of an edgeless graph on $n$ vertices?
   **Solution.** Directed path: matching all $n-1$ edges gives $n - (n-1) = 1$ path in both versions. Edgeless: the matching is empty, so $n$ paths in both versions; the whole vertex set is an antichain of size $n$.

3. Prove that the number of path heads equals $|V| - |M|$.
   **Solution.** A vertex is a head iff no chosen edge enters it iff its right copy $v_{in}$ is unmatched. Exactly $|M|$ right copies are matched, so $|V| - |M|$ are unmatched.

4. Explain why the overlapping cover of the worked example cannot be 1.
   **Solution.** A single path would contain both 0 and 1, but neither reaches the other, so no path contains both. The antichain $\{0,1\}$ forces at least 2 paths.
