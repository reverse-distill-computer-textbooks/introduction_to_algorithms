# Hopcroft-Karp Matching

## What it is
The fourth edition adds a new chapter on **matchings in bipartite graphs**. Its first algorithm is **Hopcroft–Karp** (1973), which finds a maximum matching in `O(E √V)` time — faster than the `O(VE)` bound of the [flow-based reduction](#/maximum_bipartite_matching).

**Definitions.** $G = (L \cup R, E)$ is bipartite (every edge joins $L$ to $R$). A **matching** $M \subseteq E$ has no two edges sharing a vertex; a vertex is **matched** if some edge of $M$ touches it, otherwise **free**. A path is **$M$-alternating** if its edges alternate between $E - M$ and $M$; it is **$M$-augmenting** if it is alternating and both ends are free. An augmenting path has odd length $2j+1$, with $j+1$ non-matching and $j$ matching edges, so it starts in $L$ and ends in $R$. The **symmetric difference** $M \oplus P = (M - P) \cup (P - M)$ is again a matching, of size $|M| + 1$ when $P$ is augmenting.

## How it works
Given a matching `M`, an **augmenting path** alternates between unmatched and matched edges and joins two unmatched vertices; flipping it enlarges `M` by one (Berge's theorem: `M` is maximum iff no augmenting path exists). Instead of one path per search, Hopcroft–Karp works in **phases**:

1. A **BFS** from all free left vertices assigns layers and finds the *length of the shortest augmenting paths*.
2. A **DFS** along the layered graph finds a *maximal set of vertex-disjoint shortest augmenting paths* and augments all of them.

After `√V` phases the shortest augmenting path has length > `2√V`, so at most `√V` more paths remain (they are vertex-disjoint) — hence `O(√V)` phases of `O(E)` work.

```mermaid
flowchart LR
  L1((L1)) --- R1((R1))
  L1 -.matched.- R2((R2))
  L2((L2)) --- R2
  L2 -.free.- R3((R3))
  note["augmenting path: L2(free) – R2 = L1 – R1(free)"]
```

### Pseudocode
```text
HOPCROFT-KARP(G = (L ∪ R, E)):
  M = ∅
  repeat
      // BFS: layers of the alternating-path graph, starting at all free left vertices
      dist[l] = 0 for free l ∈ L, ∞ for matched l;  Q = free left vertices
      found = false
      while Q not empty:
          l = DEQUEUE(Q)
          for each r in Adj[l]:
              l' = mate[r]
              if l' == NIL: found = true             // a free right vertex ends a shortest path
              elif dist[l'] == ∞: dist[l'] = dist[l] + 1; ENQUEUE(Q, l')
      if not found: return M                        // no augmenting path: M is maximum (Berge)
      // DFS: vertex-disjoint augmenting paths that go one layer deeper per step
      for each free l ∈ L:  AUGMENT-DFS(l)
  
AUGMENT-DFS(l):
  for each r in Adj[l]:
      l' = mate[r]
      if l' == NIL or (dist[l'] == dist[l] + 1 and AUGMENT-DFS(l')):
          mate[l] = r; mate[r] = l;  return true   // flip the edges along the path on the way back
  dist[l] = ∞                                       // dead end: never try l again this phase
  return false
```

## Correctness
**Berge's theorem.** $M$ is maximum iff there is no $M$-augmenting path. (⇒) An augmenting path gives $M \oplus P$, one edge larger. (⇐) If $M^*$ is larger, look at $M \oplus M^*$: every vertex has degree $\le 2$ in it, so its components are paths and even cycles alternating between $M$ and $M^*$. Cycles and even paths contain equally many edges of each; since $|M^*| > |M|$, some component has more $M^*$ edges — an odd path starting and ending with $M^*$ edges, i.e. an $M$-augmenting path.

More precisely, $M \oplus M^*$ contains at least $|M^*| - |M|$ **vertex-disjoint** $M$-augmenting paths.

**Phase lemma.** Let $\ell$ be the length of a shortest $M$-augmenting path and let $P_1..P_k$ be a *maximal* set of vertex-disjoint augmenting paths of length $\ell$. After augmenting all of them, every augmenting path has length $> \ell$. (Sketch: a new path of length $\le \ell$ would either be disjoint from all $P_i$ — contradicting maximality — or share vertices with them; a counting argument on $M \oplus M' \oplus P$ shows it would then be longer than $\ell$.) The DFS restricted to layer-increasing edges finds such a maximal set; marking dead ends with `dist = ∞` means a vertex is abandoned at most once per phase, so each edge is examined O(1) times per phase.

**Number of phases is $O(\sqrt V)$.** Lengths strictly increase, and they are odd, so after $\sqrt V$ phases every augmenting path has length $\ge 2\sqrt V + 1$. Let $M$ be the matching at that point and $M^*$ a maximum one. $M \oplus M^*$ contains $|M^*| - |M|$ vertex-disjoint augmenting paths, each with more than $2\sqrt V$ vertices, so $|M^*| - |M| < V / (2 \sqrt V) < \sqrt V$. Each later phase adds at least one edge, so fewer than $\sqrt V$ phases remain. Total phases $< 2\sqrt V$.

## Worked example
$L = \{l_0..l_3\}$, $R = \{r_0..r_3\}$, adjacency $l_0: r_0, r_1$; $l_1: r_0$; $l_2: r_1, r_2$; $l_3: r_2, r_3$.

**Phase 1.** All left vertices are free, dist $= 0$; free right vertices are adjacent, so the shortest length is 1. DFS: $l_0 \to r_0$ (free) — match; $l_1 \to r_0$ is taken by $l_0$, whose layer is not $1$ — dead end, $\text{dist}[l_1] = \infty$; $l_2 \to r_1$ — match; $l_3 \to r_2$ — match. $M = \{l_0r_0, l_2r_1, l_3r_2\}$, size 3.

**Phase 2.** Only $l_1$ is free. BFS: $l_1 (0) \to r_0 \to l_0 (1) \to r_1 \to l_2 (2) \to r_2 \to l_3 (3) \to r_3$ free. DFS follows exactly these layers and flips the path
`l1 – r0 = l0 – r1 = l2 – r2 = l3 – r3` (length 7: four non-matching, three matching edges).
New $M = \{l_1r_0, l_0r_1, l_2r_2, l_3r_3\}$, size 4 = $|L|$: perfect. **Phase 3** BFS finds no free right vertex and stops. Output: `mate_left = [1, 0, 2, 3]`.

Note how one phase can augment along a path much longer than the previous ones; the greedy first phase "chose wrong" for $l_0$, and the alternating path repaired it.

## Complexity
`O(E √V)`.

Each phase is one BFS ($O(V+E)$) and DFS work in which every edge is scanned O(1) times (dead ends are cut off), so $O(E)$ per phase for a graph without isolated vertices; $O(\sqrt V)$ phases give $O(E\sqrt V)$. Space $O(V + E)$. On dense graphs this is $O(V^{2.5})$.

## When to use it
Large assignment problems with unit capacities: job/worker allocation, scheduling, image feature matching; a building block for [assignment](#/hungarian) in dense settings and for min vertex cover in bipartite graphs (König).

Applications in this repo: [minimum path cover of a DAG](#/min_path_cover) is $|V| - |M^*|$ for a bipartite split graph. **König's theorem**: in a bipartite graph, maximum matching size = minimum vertex cover size; from a maximum matching, let $Z$ = vertices reachable from free left vertices by alternating paths; then $(L - Z) \cup (R \cap Z)$ is a minimum vertex cover.

## In this implementation
Arrays `ml`/`mr` hold the two sides' partners; dead-end vertices get `dist = ∞` so the DFS never revisits them within a phase. Results are compared with the flow-based matcher on random graphs.

`hopcroft_karp(left, right, adj)` returns `(size, ml, mr)` with `-1` for free vertices. Its BFS layers every left vertex reachable by alternating paths (it does not stop at the first layer containing a free right vertex), and its DFS accepts any free right neighbour; in this common simplification every DFS success is still a valid augmenting path for the current matching, and the outer loop stops exactly when BFS finds no free right vertex, i.e. when the matching is maximum (Berge).

## Exam traps
* Augmenting paths have **odd** length and gain exactly one edge each.
* The phase finds a *maximal* (cannot be extended), not *maximum*, set of disjoint shortest paths — maximal is enough for the length to increase.
* Greedy matching (add any edge with two free ends) gives only a maximal matching, at least half the maximum, not necessarily maximum.
* Berge's theorem holds in all graphs; the BFS-layer implementation here relies on bipartiteness (general graphs need blossom contraction).
* The bound is $O(E\sqrt V)$, not $O(V\sqrt E)$.

## Practice problems
1. $L = \{a,b,c\}$, $R = \{x,y,z\}$, edges $a$–$x$, $b$–$x$, $c$–$x$, $c$–$y$, $c$–$z$. Find a maximum matching and explain why it is maximum.
   **Solution.** $\{a\text{–}x, c\text{–}y\}$ has size 2. $a$ and $b$ are both adjacent only to $x$, so at most one of them can be matched; hence at most 2 edges. (Hall's condition fails for $\{a,b\}$: $|N(\{a,b\})| = 1 < 2$.) This matches the implementation's output for the same graph.

2. $M = \{a\text{–}x\}$ in the graph $a$–$x$, $a$–$y$, $b$–$x$. Find an augmenting path and the new matching.
   **Solution.** Free vertices: $b$ and $y$. Path $b - x = a - y$: non-matching $b x$, matching $x a$, non-matching $a y$. $M \oplus P = \{b\text{–}x, a\text{–}y\}$, size 2.

3. A phase starts with shortest augmenting path length 5. What lengths are possible in the next phase?
   **Solution.** Strictly greater than 5 and odd: 7, 9, ... (or none, if the matching became maximum).

4. Prove: if every augmenting path for $M$ has at least $2k+1$ edges, then $|M| \ge |M^*| - V/(2k+2)$.
   **Solution.** $M \oplus M^*$ contains $|M^*| - |M|$ vertex-disjoint $M$-augmenting paths, each with $\ge 2k+2$ vertices. They fit in $V$ vertices, so $(|M^*| - |M|)(2k+2) \le V$.
