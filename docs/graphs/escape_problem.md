# The Escape Problem

## What it is
An `n × n` grid has `m` starting points. Can all of them reach the boundary of the grid by paths that are **vertex-disjoint** (no two paths share a vertex, including the starting points)? Problem 26-1 shows this is a maximum-flow problem — with a twist, because flow networks normally limit **edges**, not **vertices**.

**Definitions.** The grid graph has a vertex for each cell $(r,c)$, $0\le r,c<n$, and edges between cells sharing a side. **Boundary** cells have $r$ or $c$ equal to $0$ or $n-1$; there are $4n-4$ of them. An **escape** for a starting cell is a path from it to some boundary cell (a start already on the boundary escapes with a path of length 0). We want $m$ escape paths, one per start, pairwise sharing no vertex. The optimisation version asks for the maximum number of starts that can escape simultaneously.

## How it works
Build a flow network:
* **Split every vertex `v`** into `v_in → v_out` with capacity 1. A path through `v` uses that single unit, so two paths cannot share `v` (this is the standard reduction from vertex capacities to edge capacities).
* For each pair of adjacent grid cells add `u_out → v_in` (capacity 1).
* Add a source with an edge into `v_in` for each starting point, and connect every boundary vertex's `v_out` to a sink.
By the **integrality theorem** a maximum flow can be taken integral, and by flow decomposition it splits into `|f|` vertex-disjoint paths; all points can escape iff `|f| = m`. The network has `O(n²)` vertices and edges and flow value ≤ `m ≤ 4n − 4`, so [Ford–Fulkerson](#/ford_fulkerson) runs in `O(m·n²)`.

```mermaid
flowchart LR
  S((s)) --> A["start (in→out)"] --> B["cell (in→out)"] --> C["boundary (in→out)"] --> T((t))
  A --> D["cell"] --> C
```

```text
ESCAPE(n, starts)
    create source s and sink t
    for each cell v:
        add edge v_in → v_out, capacity 1
        if v is on the boundary:  add edge v_out → t, capacity 1
        for each side-neighbour u of v:  add edge v_out → u_in, capacity 1
    for each start p:  add edge s → p_in, capacity 1
    f = MAX-FLOW(s, t)                       // e.g. Edmonds–Karp
    return |f| == m                          // decompose f to list the paths
```

**Size.** $2n^2+2$ vertices. Edges: $n^2$ split edges, $4n(n-1)$ directed neighbour edges (each of the $2n(n-1)$ adjacent pairs in both directions), $4n-4$ edges to $t$, and $m$ edges from $s$: $\Theta(n^2)$ in total.

## Correctness
**Paths ⇒ flow.** Given $k$ vertex-disjoint escape paths, send one unit along each: $s\to p_{\text{in}}\to p_{\text{out}}\to\dots\to b_{\text{out}}\to t$. Each split edge $v_{\text{in}}\to v_{\text{out}}$ carries at most one unit because at most one path visits $v$; each source edge and sink edge likewise. So there is a flow of value $k$.

**Flow ⇒ paths.** Take an integral maximum flow (integrality theorem: Ford–Fulkerson with integer capacities produces one). Every edge carries 0 or 1. Decompose it into $|f|$ unit $s$–$t$ paths (flow decomposition; cycles can be discarded). Each path enters through a distinct source edge, i.e. a distinct start, and ends at a boundary cell. Two paths cannot share a cell $v$: the edge $v_{\text{in}}\to v_{\text{out}}$ is the only edge leaving $v_{\text{in}}$, so every path through $v$ crosses it, and it carries at most one unit.

Hence max-flow value = maximum number of starts that can escape, and the answer is "yes" iff it equals $m$. By max-flow min-cut, when the answer is "no" a minimum cut certifies it — a set of fewer than $m$ cells (split edges) or edges whose removal separates the starts from the boundary. This is **Menger's theorem** (vertex version) for the grid.

## Worked example
$5\times5$ grid, rows and columns $0..4$; the interior is the $3\times3$ block $1..3$.

**Solvable:** starts $(1,1),(1,2),(1,3),(2,2),(3,1),(3,3)$. Max flow $=6$. One decomposition:
$(1,1)\to(0,1)$; $(1,2)\to(0,2)$; $(1,3)\to(0,3)$; $(2,2)\to(2,1)\to(2,0)$; $(3,1)\to(4,1)$; $(3,3)\to(4,3)$ — all vertex-disjoint.

**Unsolvable:** starts $(2,2),(1,2),(3,2),(2,1),(2,3)$ (the centre and its four neighbours). Every escape path from the centre must pass through one of its four neighbours, each of which is the start of another path. Max flow $=4$: the four neighbours escape straight outwards, the centre cannot. The four neighbours' split edges form a cut of capacity 4, because every $s$–$t$ path (including one starting at the centre) must cross one of them.

**Crowding:** all nine interior cells as starts gives max flow 8 (again the centre is trapped); in a $6\times6$ grid, all 16 interior cells give 12 — the inner $2\times2$ block is enclosed by starts.

## Complexity
`O(n²·m)` with augmenting paths; at most `4(n−1)` points can ever escape (the boundary size).

Each augmenting path is found by BFS/DFS in $O(V+E)=O(n^2)$ time and raises the flow by 1; the flow is at most $\min(m,4n-4)$, so Ford–Fulkerson takes $O(n^2\min(m,n))=O(n^3)$. If $m>4n-4$ the answer is immediately "no". Space $O(n^2)$.

## When to use it
Robot swarm evacuation and multi-agent path planning on grids, routing wires on a chip (disjoint wire paths), and any "vertex-disjoint paths" question (Menger's theorem; compare [matching](#/maximum_bipartite_matching)).

The same vertex-splitting trick turns any vertex-capacitated network into an edge-capacitated one; see also [minimum path cover](#/min_path_cover).

## In this implementation
The grid network uses this repository's `FlowNetwork`; tests compare the flow value with exhaustive backtracking over vertex-disjoint routes on grids up to 3×3 with up to 4 starting points, and check known solvable/unsolvable layouts.

## Exam traps
* **Vertex-disjoint needs splitting.** Without the $v_{\text{in}}\to v_{\text{out}}$ edges the flow only guarantees *edge*-disjoint paths, and two paths could cross at a cell.
* **Starts count as used vertices**: a path may not pass through another start.
* **Integrality is essential** for turning a flow into paths; fractional flows could split a unit across cells.
* **Quick reject:** $m>4n-4$ is impossible regardless of placement.

## Practice problems
1. How many vertices and edges does the network have for $n=4$ and $m=3$?
   **Solution.** Vertices $2\cdot16+2=34$. Edges: 16 split, $4\cdot4\cdot3=48$ neighbour, $4\cdot4-4=12$ to the sink, 3 from the source: 79.
2. In a $6\times6$ grid all 16 interior cells are starts. Prove that at most 12 can escape and that 12 can.
   **Solution.** The interior is rows/columns $1..4$; its outer ring has 12 cells, each adjacent to the boundary, so those 12 escape in one step. Each of the 4 inner cells $\{2,3\}^2$ must leave through a ring cell, which is already a start (a vertex used by another path); so the 12 ring split edges form a cut of capacity 12. Max flow $=12$.
3. If only *edge*-disjoint escape paths were required, how would the construction change?
   **Solution.** Drop the splitting: one vertex per cell, a capacity-1 edge in each direction between neighbouring cells, $s\to p$ (capacity 1) for each start, and $b\to t$ with capacity $\infty$ for each boundary cell (several paths may now end at the same cell). Paths may then meet at a cell but never reuse a grid edge in the same direction.
4. Why is the number of augmentations at most $4n-4$ even when $m$ is large?
   **Solution.** Every unit of flow ends with a distinct capacity-1 edge $b_{\text{out}}\to t$, and there are $4n-4$ boundary cells. So $|f|\le4n-4$ and Ford–Fulkerson augments at most that many times.
