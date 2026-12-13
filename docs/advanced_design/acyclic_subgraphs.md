# Acyclic Subgraphs

## What it is
Given a graph, which edges can we keep so that the remaining subgraph is **acyclic**? Problem 17-2 of the first edition (the 2nd edition's greedy problem set) looks at both versions; the directed version is the *maximum acyclic subgraph* problem — equivalent to the minimum **feedback arc set**, which is NP-hard.

**Definitions.** For a graph $G=(V,E)$ an edge set $A \subseteq E$ is *acyclic* if the subgraph $(V,A)$ contains no cycle. For an undirected graph that means $(V,A)$ is a **forest**; for a directed graph it means $(V,A)$ is a **DAG**. The optimisation problem asks for an acyclic $A$ of maximum size $|A|$ (or maximum total weight $\sum_{e\in A} w(e)$). Its complement $E \setminus A$ is a *feedback edge (arc) set*: a smallest set of edges whose removal destroys every cycle.

## How it works
* **Undirected.** A maximum acyclic subgraph is any **spanning forest** with `|V| − c` edges (`c` = number of connected components): a forest on a component with `k` vertices has at most `k − 1` edges, and greedy edge insertion with [union-find](#/disjoint_set) reaches that bound. This is the [graphic matroid](#/matroid_greedy) — every maximal independent set has the same size.
* **Directed.** Order the vertices arbitrarily (here by index). The *forward* edges (`u < v`) form a DAG, and so do the *backward* edges (`u > v`) — any cycle would have to use both kinds. The larger of the two contains **at least `|E|/2` edges**: a 2-approximation for the NP-hard maximum acyclic subgraph (and a trivial ½-approximation for MAX-ACYCLIC-SUBGRAPH). Better orders via local search or [LP/SDP](#/simplex) improve it.

```mermaid
flowchart LR
  G["digraph + arbitrary vertex order"] --> F["forward edges (acyclic)"]
  G --> B["backward edges (acyclic)"]
  F & B --> M["keep the larger: ≥ |E|/2"]
```

### Pseudocode
```text
UNDIRECTED-MAX-ACYCLIC(V, E)            // greedy on the graphic matroid
  MAKE-SET(v) for every v in V
  A = ∅
  for each edge (u, v) in E             // any order; for weights: decreasing w
      if FIND-SET(u) ≠ FIND-SET(v)      // u, v in different trees → no cycle
          A = A ∪ {(u, v)};  UNION(u, v)
  return A

DIRECTED-HALF-ACYCLIC(V, E)             // fix any numbering of V
  F = {(u, v) ∈ E : u < v}              // forward edges
  B = {(u, v) ∈ E : u > v}              // backward edges
  return the larger of F and B
```

## Correctness
**Undirected: acyclic edge sets form a matroid.** Let $\mathcal I$ be the family of forests.
* *Hereditary:* deleting edges from a forest leaves a forest.
* *Exchange:* if $A, B$ are forests with $|A| < |B|$, then $(V,A)$ has $|V|-|A|$ trees and $(V,B)$ has fewer, $|V|-|B|$. So some tree of $B$ contains vertices from two different trees of $A$, hence some edge $(u,v)\in B$ joins two different trees of $A$, and $A \cup \{(u,v)\}$ is still a forest.

Consequences: every maximal forest is maximum, with $|V|-c$ edges (one spanning tree, $k-1$ edges, per component of $k$ vertices); and the matroid greedy algorithm — sort by decreasing weight, add an edge whenever it keeps the set independent — finds a **maximum-weight** acyclic subgraph for non-negative weights. That is Kruskal's algorithm run with the order reversed ([Kruskal](#/mst_kruskal)).

**Directed: why it is harder.** Acyclic edge sets of a digraph are *not* a matroid: on vertices 0, 1, 2 with edges 0→1, 1→2, 2→0, 0→2, the set {1→2, 2→0} is maximal (adding 0→1 closes 0→1→2→0, adding 0→2 closes 0→2→0) but has only 2 edges, while {0→1, 1→2, 0→2} is acyclic with 3. Maximal ≠ maximum, so greedy insertion can get stuck.

**Directed: the ½ guarantee.**
1. *F is acyclic:* along any path of forward edges the vertex number strictly increases, so it can never return to its start. Symmetrically for B (strictly decreasing).
2. *Size:* without self-loops every edge is forward or backward, so $|F| + |B| = |E|$ and $\max(|F|,|B|) \ge |E|/2$.
3. *Ratio:* any acyclic set has at most $|E|$ edges, so $\mathrm{OPT} \le |E| \le 2\max(|F|,|B|)$.

A useful reformulation: an edge set is acyclic iff it is consistent with some vertex order (a DAG has a [topological order](#/topological_sort)). So the exact problem is "choose the vertex order that makes the most edges point forward" — $n!$ orders, which is why the exact test in this repo enumerates permutations.

## Worked example
Digraph on vertices 0–4 with edges 0→1, 1→2, 2→0, 2→3, 3→1, 3→4, 4→0 ($|E| = 7$).

```text
forward  (u < v): 0→1, 1→2, 2→3, 3→4     → 4 edges
backward (u > v): 2→0, 3→1, 4→0          → 3 edges
keep forward: 4 edges ≥ ⌈7/2⌉ = 4, acyclic (indices only increase)
```
Optimum: every cycle (0→1→2→0, 1→2→3→1, 0→1→2→3→4→0) uses the edge 1→2, so deleting it alone leaves a DAG with 6 edges. The algorithm keeps 4 ≥ 6/2, as guaranteed. (Exhaustive search over all 5! orders agrees: OPT = 6.)

Undirected example: edges 0–1, 1–2, 2–0, 3–4 on 5 vertices: components {0,1,2} and {3,4}, so $c=2$ and a maximum acyclic subgraph has $5-2 = 3$ edges; union-find keeps 0–1, 1–2 and 3–4 and rejects 2–0 (0 and 2 are already joined).

## Complexity
Undirected `O(E α(V))`; directed `O(V + E)` for the ½-guarantee, exponential for the exact optimum.

The weighted undirected version costs $O(E \lg E)$ for the sort plus $O(E\,\alpha(V))$ for union-find. Space is $O(V + E)$ in every version.

## When to use it
Breaking cycles in dependency graphs by deleting few edges, ordering/ranking problems (tournament ranking), layered graph drawing (cycle removal step of Sugiyama's algorithm).

## In this implementation
Tests verify the half guarantee and acyclicity against exhaustive search over vertex orders (so `OPT/2 ≤ ALG ≤ OPT`), and that undirected forests have exactly `n − components` edges and are maximal.

`undirected_max_acyclic` returns the indices of the kept edges (union-find with path compression, edges taken in input order); `directed_half_acyclic` returns the indices of the larger of the forward/backward classes (forward wins ties); `directed_optimum` brute-forces all vertex orders; `is_acyclic` checks a kept set with Kahn's algorithm.

## Exam traps
* "Maximum acyclic subgraph" of an undirected graph is easy (spanning forest); of a directed graph it is NP-hard. Don't transfer the matroid argument to digraphs.
* The count is $|V| - c$, not $|V| - 1$, when the graph is disconnected.
* A 2-cycle u→v, v→u is a cycle in a digraph; in an undirected multigraph two parallel edges also form a cycle.
* The ½ bound compares with $|E|$, which is at least OPT; it says nothing about how close to OPT one particular ordering is, and it is tight for this algorithm (problem 3).

## Practice problems
1. An undirected graph on vertices 0–7 has edges 0–1, 1–2, 0–2, 2–3, 4–5, 5–6, 4–6; vertex 7 is isolated. How many edges does a maximum acyclic subgraph have, and how many edges must be deleted?
   **Solution.** Components: {0,1,2,3}, {4,5,6}, {7}, so $c = 3$ and the answer is $8 - 3 = 5$ edges. The graph has 7 edges, so 2 must go (one from each triangle).
2. Find a maximum-weight acyclic subgraph of the undirected graph with weights ab = 4, bc = 1, cd = 3, da = 2, ac = 5.
   **Solution.** Greedy by decreasing weight: ac (5) take; ab (4) take; cd (3) take; da (2) would close a–c–d–a, skip; bc (1) would close a–b–c–a, skip. Total weight 12 with 3 = 4 − 1 edges, a spanning tree, as the matroid theory predicts.
3. Show that the forward/backward algorithm can return exactly half of the optimum.
   **Solution.** Take vertices 0, 1, 2 and edges 0→1 and 2→1. The graph is already a DAG, so OPT = 2. Forward = {0→1}, backward = {2→1}, so the algorithm keeps 1 = OPT/2. A better numbering would have found 2, which is why the guarantee is only ½.
4. Why are the backward edges acyclic, and what happens to the argument if the graph has self-loops?
   **Solution.** Along any path of backward edges the vertex number strictly decreases, so no path returns to its start. A self-loop u→u is neither forward nor backward and is itself a cycle, so it must be discarded first; the guarantee then becomes ≥ half of the non-loop edges, which still bounds OPT (no acyclic set contains a loop).
