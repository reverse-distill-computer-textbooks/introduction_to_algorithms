# Topological Sort

## What it is
A **topological sort** of a directed acyclic graph (DAG) is a linear ordering of its vertices such that for every edge `(u, v)`, `u` comes before `v`. It turns dependency graphs into schedules — CLRS illustrates it with Professor Bumstead getting dressed (underpants before trousers before belt…).

**Definitions.** A **DAG** is a directed graph with no directed cycle. A topological order exists **iff** the graph is a DAG: a cycle $v_1 \to \dots \to v_k \to v_1$ would need $v_1$ before itself, and conversely both methods below construct an order for every DAG. A vertex with in-degree 0 is a **source**, out-degree 0 a **sink**; every finite DAG has at least one of each (follow edges forward or backward from any vertex; with no cycle the walk must stop).

**Learning outcomes:** produce a topological order with DFS finish times and with in-degree peeling; prove both correct; detect cycles; analyse $\Theta(V + E)$; recognise when the order is unique.

## How it works
**DFS method.** Run [DFS](#/depth_first_search); list vertices in **decreasing finish time**. Correctness (Theorem 22.12): for any edge `(u, v)` in a DAG, `f[v] < f[u]`, because the edge cannot be a back edge.

**Kahn's method.** Repeatedly remove a vertex of in-degree 0 and decrement its out-neighbours' in-degrees; if the process stalls with vertices left, the graph has a cycle.

```mermaid
flowchart LR
  undershorts --> pants --> belt --> jacket
  undershorts --> shoes
  pants --> shoes
  socks --> shoes
  shirt --> belt
  shirt --> tie --> jacket
```
Counting paths (Exercise 22.4-2): process vertices in topological order and add each vertex's path count to its successors — the same idea underlies [shortest paths in DAGs](#/dag_shortest_paths).

### Pseudocode
```text
TOPOLOGICAL-SORT(G)                   // DFS method
  L = empty linked list
  DFS(G); when a vertex u finishes, insert u at the FRONT of L
          (if an edge to a GRAY vertex is seen, report "cycle")
  return L

KAHN(G)                               // in-degree method
  compute indeg[v] for all v
  Q = all vertices with indeg 0;  L = empty list
  while Q ≠ ∅
      u = remove any vertex from Q;  append u to L
      for each v in Adj[u]
          indeg[v] −= 1
          if indeg[v] = 0: add v to Q
  if |L| < |V|: report "cycle"        // leftover vertices all lie on or behind a cycle
  return L
```

## Correctness
**DFS method.** Claim: for every edge $(u, v)$ of a DAG, $f[v] < f[u]$. When DFS explores $(u,v)$, $u$ is gray. If $v$ were gray, $v$ would be an ancestor of $u$ and $(u,v)$ a back edge, closing a cycle $v \rightsquigarrow u \to v$ — impossible. If $v$ is white, it becomes a descendant of $u$ and finishes first. If $v$ is black, it has already finished. Either way $f[v] < f[u]$, so decreasing finish time puts $u$ before $v$. The same argument shows: **$G$ is acyclic iff DFS finds no back edge**, which is how the method detects cycles.

**Kahn's method.** Invariant: every vertex in $L$ precedes all its successors that are not yet in $L$, and $indeg[v]$ counts the edges into $v$ from vertices not yet in $L$. A vertex is appended only when its counter is 0, i.e. all its predecessors are already in $L$, so every edge $(u,v)$ has $u$ placed before $v$. If the loop stops with vertices left, each of them has a remaining predecessor among the leftovers; walking backwards through leftovers must eventually repeat a vertex — a cycle. So $|L| = |V|$ exactly for DAGs.

## Worked example
Courses with prerequisites: $p \to d$, $d \to a$, $m \to a$, $a \to c$, $d \to c$, $d \to o$, $m \to g$ (vertices taken in alphabetical order, adjacency lists sorted).

**DFS.** From $a$: $a$ (1) → $c$ (2/3) → $a$ finishes at 4. Next unvisited $c$ is done; $d$ (5): $a$, $c$ black, $o$ (6/7), $d$ finishes 8. $g$: 9/10. $m$ (11): $a$, $g$ black, finishes 12. $o$ done; $p$ (13): $d$ black, finishes 14.

| vertex | a | c | d | g | m | o | p |
|---|---|---|---|---|---|---|---|
| d / f | 1/4 | 2/3 | 5/8 | 9/10 | 11/12 | 6/7 | 13/14 |

Decreasing finish time: **p, m, g, d, o, a, c**. Check every edge: $p$(14)→$d$(8), $d$(8)→$a$(4), $m$(12)→$a$(4), $a$(4)→$c$(3), $d$(8)→$c$(3), $d$(8)→$o$(7), $m$(12)→$g$(10) — all from larger to smaller $f$ ✓.

**Kahn** (FIFO queue). In-degrees: $a{:}2, c{:}2, d{:}1, g{:}1, m{:}0, o{:}1, p{:}0$. Queue $[m, p]$. Pop $m$ ($a \to 1$, $g \to 0$): $[p, g]$. Pop $p$ ($d \to 0$): $[g, d]$. Pop $g$. Pop $d$ ($a \to 0$, $c \to 1$, $o \to 0$): $[a, o]$. Pop $a$ ($c \to 0$): $[o, c]$. Pop $o$, pop $c$. Order **m, p, g, d, a, o, c** — different from DFS, equally valid.

## Complexity
Θ(V + E) for both methods.

**Derivation.** DFS visits each vertex once and each adjacency entry once ($\sum \deg^+ = |E|$); inserting at the front of a list is $O(1)$: $\Theta(V + E)$. Kahn computes in-degrees in $\Theta(V + E)$, enqueues and dequeues each vertex once, and decrements once per edge: $\Theta(V + E)$. Space $\Theta(V)$ beyond the graph.

## When to use it
Build systems (`make`), task scheduling, course prerequisites, spreadsheet recalculation order, instruction scheduling in compilers and hardware synthesis.

## Exam traps
* Listing vertices by **increasing** finish time (that is a reverse topological order) or by discovery time (not an order at all: in the example $d[a] = 1$ but $a$ has predecessors).
* Applying topological sort to a graph with a cycle; always check (gray-vertex edge, or $|L| < |V|$).
* Thinking the order is unique. It is unique **iff** consecutive vertices of the order are joined by edges, i.e. the DAG has a Hamiltonian path (problem 2).
* Undirected graphs have no topological order — the notion needs directed edges.

## Practice problems
1. How many topological orders does the DAG $x \to z$, $y \to z$, $z \to w$ have?
   **Solution.** $z$ must come after $x$ and $y$ and before $w$; $x, y$ can go in either order. Orders: $x\,y\,z\,w$ and $y\,x\,z\,w$ — two.
2. Prove: a DAG has exactly one topological order iff for every consecutive pair $(v_i, v_{i+1})$ in a topological order there is an edge $v_i \to v_{i+1}$.
   **Solution.** If some consecutive pair has no edge between them, swapping them gives another valid order (any edge involving them goes to or from other vertices, whose relative position is unchanged). Conversely, if all consecutive edges exist, they form a path through all vertices, which forces the order: $v_i \to v_{i+1}$ means $v_i$ must precede $v_{i+1}$ in every order.
3. Give the lexicographically smallest topological order of the worked example and an algorithm for it.
   **Solution.** Use Kahn with a min-priority queue instead of FIFO: start $\{m, p\}$ → take $m$ ($g$ freed) → $\{g, p\}$ take $g$ → take $p$ ($d$ freed) → take $d$ ($a$, $o$ freed) → take $a$ ($c$ freed) → $\{c, o\}$ take $c$ → take $o$. Order **m, g, p, d, a, c, o**, in $O(E + V \lg V)$ time.
4. A build system has 5 tasks with dependencies $1 \to 2$, $2 \to 3$, $3 \to 1$, $4 \to 5$. What does each method report?
   **Solution.** DFS from 1 reaches 2, 3 and sees the edge $3 \to 1$ to a gray vertex: back edge, cycle. Kahn: initial in-degrees $1{:}1, 2{:}1, 3{:}1, 4{:}0, 5{:}1$; it outputs 4, 5 and stops with $\{1, 2, 3\}$ left, so $|L| = 2 < 5$: cycle (and the leftovers locate it).
5. Each task has a duration; tasks may run in parallel once their prerequisites finish. How do you compute the earliest finishing time of the whole project?
   **Solution.** Process vertices in topological order and set $\text{start}(v) = \max\{\text{start}(u) + \text{dur}(u) : u \to v\}$ (0 for sources); the answer is $\max_v \text{start}(v) + \text{dur}(v)$. This is a longest path in a DAG (the *critical path*), $\Theta(V + E)$ — compare [DAG shortest paths](#/dag_shortest_paths).

## In this implementation
`topological_sort` (DFS), `kahn`, `count_paths` and `is_valid_order`; random DAGs with shuffled labels test both algorithms and cycle rejection. The DFS is iterative and flags an edge to a gray vertex as a back edge (returning `None` for cyclic input); `kahn` uses a FIFO queue, so on the worked example it produces exactly the Kahn order above.
