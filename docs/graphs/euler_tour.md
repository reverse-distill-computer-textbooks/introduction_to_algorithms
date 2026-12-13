# Euler Tours

## What it is
An **Euler tour** (circuit) of a connected directed graph is a cycle that traverses each *edge* exactly once (it may revisit vertices). Euler solved the Königsberg bridges puzzle in 1736 with the characterisation:
* an **undirected** connected graph has an Euler circuit iff every vertex has **even degree**;
* a **directed** connected graph has one iff `in-degree = out-degree` at every vertex.

Problem 22-3 asks for an `O(E)` algorithm to find one.

**Precise problem.** Input: a (multi)graph $G=(V,E)$ given by adjacency lists; parallel edges and self-loops are allowed. Output: a closed walk $v_0, v_1, \dots, v_m = v_0$ with $m = |E|$ that uses every edge exactly once, or a report that none exists. "Connected" means that all vertices with at least one edge lie in one (for digraphs: weakly) connected component; isolated vertices are irrelevant.

Related notions you must not confuse:

| Object | Uses every… | Exactly once? | Existence test |
|---|---|---|---|
| Euler **circuit** (tour) | edge | yes, closed | degree condition above + connected |
| Euler **trail** (path) | edge | yes, open | undirected: exactly 2 odd vertices (the ends); directed: one vertex with out − in = 1 (start), one with in − out = 1 (end), all others balanced |
| Hamiltonian cycle | vertex | yes | NP-complete |

## How it works
**Hierholzer's algorithm**: start at any vertex and keep walking along unused edges until stuck — you must be back at the start. While some vertex on the current tour still has unused edges, splice in another closed walk from that vertex. The iterative form uses a stack: push neighbours while edges remain, and when a vertex has none left, pop it to the output; the output (reversed) is the circuit.

```mermaid
flowchart LR
  A((0)) --> B((1)) --> C((2)) --> A
  C --> D((3)) --> E((4)) --> C
```
Tour: `0 → 1 → 2 → 3 → 4 → 2 → 0`.

### Pseudocode (directed version)
```text
EULER-CIRCUIT(G):                      // G balanced
  for each u in V: ptr[u] = 0          // next unused position in Adj[u]
  S = stack containing any vertex that has an edge
  C = empty list
  while S not empty:
      u = TOP(S)
      if ptr[u] < |Adj[u]|:            // u still has an unused out-edge
          v = Adj[u][ptr[u]];  ptr[u] = ptr[u] + 1
          PUSH(S, v)                   // walk along (u, v)
      else:                            // u is exhausted
          append POP(S) to C
  if |C| ≠ |E| + 1: return NIL         // some edges never reached: disconnected
  return REVERSE(C)
```
For an **undirected** graph each edge `{u, v}` appears in both `Adj[u]` and `Adj[v]`, so store an edge id with every list entry and a boolean `used[id]`; advance `ptr[u]` past entries whose edge is already used.

## Why the degree condition is right
**Necessity.** Follow an Euler circuit. Each time it passes *through* a vertex it enters along one edge and leaves along another; the start vertex is left once at the beginning and entered once at the end. So the edge-ends at each vertex pair up: in a digraph `in(v) = out(v)`, in an undirected graph `deg(v)` is even. The circuit visits every edge, so all edges lie in one component.

**Sufficiency (key lemma).** In a balanced digraph, a walk that starts at `s` and always leaves along an unused edge can get stuck only at `s`. Proof: when the walk enters some `v ≠ s` for the $j$-th time it has left `v` only $j-1$ times, so it has used $j$ in-edges but only $j-1$ out-edges of `v`; since `out(v) = in(v) ≥ j`, an unused out-edge remains. Hence the first maximal walk is closed. Removing its edges leaves a balanced graph; if edges remain, connectivity forces one of them to touch a vertex `w` of the closed walk, a second closed walk starts at `w`, and splicing it in at `w` gives a longer closed walk. Repeating uses every edge. (Undirected: entering `v ≠ s` has used an odd number of its edge-ends, and `deg(v)` is even, so one is still free.)

## Correctness of the stack form
* **The stack is always a walk.** Read bottom to top, it is `v_0 → v_1 → … → v_k` where each step is an edge used when the upper vertex was pushed.
* **A vertex is popped only when all its edges are used.** The first pop happens at the start vertex `s` (by the key lemma the walk first stalls at `s`).
* **Consecutive popped vertices are joined by an edge.** When `x` is popped, the vertex `y` now below it is the one from which the edge `y → x` was walked. The next output is either `y` itself or, if `y` still has unused edges, the end of a detour from `y` — and by the key lemma that detour stalls at (a copy of) `y`. Either way the next output is `y`, joined to `x` by `y → x`, and each pushed edge is charged to exactly one consecutive pair.

So the reversed output is a closed walk that uses every pushed edge exactly once. If the edges form several components, edges outside the start's component are never pushed and the output has fewer than `|E| + 1` vertices — exactly the test that returns `None`.

## Worked example
Directed graph on `{0,1,2,3}` with edges in list order `0→1, 1→2, 2→0, 1→3, 3→2, 2→1`.
Degrees: out = (1, 2, 2, 1), in = (1, 2, 2, 1). Balanced, so a circuit exists. Adjacency lists: `Adj[0]=[1]`, `Adj[1]=[2,3]`, `Adj[2]=[0,1]`, `Adj[3]=[2]`.

```text
action    stack            output C
start     [0]              []
push 1    [0,1]            []
push 2    [0,1,2]          []
push 0    [0,1,2,0]        []          sub-walk 0→1→2→0 is closed
pop 0     [0,1,2]          [0]         0 has no unused edge
push 1    [0,1,2,1]        [0]         2 still has 2→1: start a detour
push 3    [0,1,2,1,3]      [0]
push 2    [0,1,2,1,3,2]    [0]         detour 2→1→3→2 closes at 2
pop 2,3,1,2,1,0 (all exhausted)        C = [0,2,3,1,2,1,0]
```
Reversed: **`0 → 1 → 2 → 1 → 3 → 2 → 0`**: 7 vertices for 6 edges, each edge exactly once (01, 12, 21, 13, 32, 20). This is what `euler_circuit_directed(4, edges)` returns.

Undirected check: $K_5$ (every degree 4) has an Euler circuit, e.g. `0 1 2 0 3 1 4 2 3 4 0`; $K_4$ (every degree 3) has none.

## Complexity
Θ(E) time after building adjacency lists; each edge is used once.

In detail: building lists and degree counts is Θ(V + E). Every loop iteration either pushes (consuming one edge, at most `E` times) or pops (at most `E + 1` times). Because `ptr[u]` only moves forward, the total list scanning is $\sum_u |Adj[u]| = E$ (undirected: $2E$, including skipped used entries). Space Θ(V + E) for lists, stack and output. Repeatedly "finding a cycle and deleting it" without pointers can cost Θ(VE) through rescanning.

## When to use it
Route inspection (the Chinese postman problem), DNA fragment assembly with de Bruijn graphs, plotter/CNC path planning, and de Bruijn sequences. Contrast: finding a *Hamiltonian* cycle (every vertex once) is [NP-complete](#/hamiltonian_cycle).

**Variants.** Euler *trail*: start the same stack algorithm at the vertex with out − in = 1 (undirected: at an odd vertex) and it outputs the trail; equivalently add a dummy edge end → start, find a circuit and cut it at the dummy edge. Connectivity can also be checked up front with a [DFS](#/depth_first_search) from any non-isolated vertex.

## In this implementation
Both variants return `None` when the necessary condition fails *or* the edges lie in several components. Tests verify, for random Eulerian multigraphs, that the circuit uses each edge exactly once.

`euler_circuit_undirected(n, edges)` keeps `(neighbour, edge id)` pairs with a `used` array and per-vertex pointers; `euler_circuit_directed(n, edges)` needs only the pointers. Both start at the tail of the first edge, return `[]` for an edgeless graph, and detect disconnection by checking that the output has `len(edges) + 1` vertices.

## Exam traps
* The degree condition alone is not enough: two disjoint triangles have all degrees even but no Euler circuit. Connectivity (of the non-isolated vertices) is part of the theorem.
* For digraphs the condition is *in = out* at every vertex, not "even total degree".
* A self-loop adds 2 to an undirected degree (1 to in and 1 to out in a digraph).
* Euler (edges, linear time) is not Hamiltonian (vertices, NP-complete).
* In the undirected stack algorithm, forgetting the `used` flag walks each edge twice.

## Practice problems
1. Prove that a connected undirected graph with exactly $2k$ odd vertices ($k \ge 1$) can have its edges partitioned into $k$ trails, and no fewer.
   **Solution.** Fewer is impossible: each odd vertex must be an endpoint of some trail (a trail passing through a vertex uses its edge-ends in pairs), and a trail has two ends, so at least $k$ trails are needed. To achieve $k$: pair up the odd vertices and add $k$ dummy edges between the pairs; all degrees become even and the graph stays connected, so it has an Euler circuit. Deleting the $k$ dummy edges cuts that circuit into $k$ trails.

2. Run the undirected stack algorithm on the multigraph with edges (in order) `a: 0–1, b: 1–2, c: 2–0, d: 0–3, e: 3–0`, starting at 0.
   **Solution.** Lists: `0:[1a,2c,3d,3e]`, `1:[0a,2b]`, `2:[1b,0c]`, `3:[0d,0e]`. Push 1 (a); at 1 skip a, push 2 (b); at 2 skip b, push 0 (c); at 0 skip a and c, push 3 (d); at 3 skip d, push 0 (e); now 0 is exhausted: pop 0, 3, 0, 2, 1, 0. Reversed output `0 1 2 0 3 0`: 6 vertices for 5 edges. The degrees were 4, 2, 2, 2, all even, as required.

3. A **de Bruijn sequence** of order 3 over {0,1} is a cyclic binary string of length 8 containing every 3-bit word exactly once. How do Euler circuits produce one?
   **Solution.** Take the 4 two-bit words as vertices and, for each 3-bit word `xyz`, an edge `xy → yz`. Every vertex has in-degree 2 and out-degree 2 and the graph is strongly connected, so an Euler circuit of 8 edges exists. Reading the last bit of each edge along the circuit gives a cyclic string in which each 3-bit word appears once, e.g. `00010111`.

