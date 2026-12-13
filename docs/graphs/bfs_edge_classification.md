# Classifying Edges by Breadth-First Search

## What it is
[Depth-first search](#/depth_first_search) classifies edges as tree, back, forward or cross. Problem 22-1 asks what [breadth-first search](#/breadth_first_search) does. The answer reveals how different the two traversals are.

**Definitions.** Run BFS from $s$, producing distances $d[\cdot]$ and the breadth-first tree $\pi$. For an edge $(u,v)$ with $u$ reachable from $s$:
* **tree edge** if $\pi[v]=u$ (the edge that discovered $v$);
* **back edge** if $v$ is an ancestor of $u$ in the BFS tree (a self-loop counts);
* **forward edge** if $v$ is a proper descendant of $u$ but not via this edge;
* **cross edge** otherwise (neither is an ancestor of the other).

In an undirected graph each edge is classified once, from whichever endpoint scans it first.

## How it works
**Directed graphs.** After BFS from `s`, for every edge `(u, v)` with `u` reachable:
* **no forward edges** exist: if `u` were a proper ancestor of `v` through a non-tree edge, BFS would have discovered `v` directly from `u`;
* every edge satisfies `d[v] ≤ d[u] + 1` (the shortest-path property: `d[v] = δ(s,v) ≤ δ(s,u) + 1`);
* **tree** edges have `d[v] = d[u] + 1`; **back** edges go to an ancestor (`d[v] ≤ d[u]`); **cross** edges connect vertices of different branches.

**Undirected graphs.** Every edge is a tree edge or a cross edge: for each non-tree edge `{u, v}` we have `d[v] = d[u]` or `d[v] = d[u] ± 1` — **never** an ancestor/descendant pair beyond parent–child, because that would give `|d[u] − d[v]| ≥ 2`. (In DFS of an undirected graph the situation is the opposite: only tree and back edges occur.) These facts underlie the use of BFS for [bipartiteness testing](#/breadth_first_search) — an odd cycle appears exactly as a non-tree edge between two vertices at equal depth.

```mermaid
flowchart TB
  s((s: 0)) --> a((1)) & b((1))
  a --> c((2))
  b -. "cross: |Δd| ≤ 1" .- a
  c -. "back (directed): d[v] ≤ d[u]" .-> s
```

### The facts in one table
| graph | tree | back | forward | cross |
|---|---|---|---|---|
| undirected BFS | $d[v]=d[u]+1$ | never | never | $\lvert d[u]-d[v]\rvert\le1$ |
| directed BFS | $d[v]=d[u]+1$ | $0\le d[v]\le d[u]$ | never | $d[v]\le d[u]+1$ |
| undirected DFS | yes | yes | never | never |
| directed DFS | yes | yes | yes | yes |

The key tool is the BFS invariant that vertices are discovered (and dequeued) in non-decreasing order of $d$, with $d=\delta$.

## Worked example
Directed graph, adjacency lists $s:[a,b]$, $a:[c]$, $b:[c,d]$, $c:[a,s]$, $d:[a]$; BFS from $s$.

| dequeue | edge | state of head | kind | check |
|---|---|---|---|---|
| $s$ | $(s,a)$ | white | tree | $d[a]=1$ |
| $s$ | $(s,b)$ | white | tree | $d[b]=1$ |
| $a$ | $(a,c)$ | white | tree | $d[c]=2$ |
| $b$ | $(b,c)$ | gray, $\pi[c]=a$ | cross | $2\le1+1$ |
| $b$ | $(b,d)$ | white | tree | $d[d]=2$ |
| $c$ | $(c,a)$ | $a$ is $c$'s parent | back | $1\le2$ |
| $c$ | $(c,s)$ | $s$ is the root | back | $0\le2$ |
| $d$ | $(d,a)$ | $a$ is in $s$'s other branch | cross | $1\le 3$ |

No forward edge appears, as predicted. Note the cross edge $(d,a)$ goes *up* a level: directed cross edges have an upper bound on $d[v]$ but no lower bound.

## Why the facts hold
* **$d[v]\le d[u]+1$ for every edge.** BFS computes $d=\delta$, and $\delta(s,v)\le\delta(s,u)+1$ (extend a shortest path to $u$ by the edge).
* **Tree edges:** $d[v]$ is set to $d[u]+1$ by definition.
* **No forward edges (directed or undirected).** If $v$ is a proper descendant of $u$ other than a child, $d[v]\ge d[u]+2$, contradicting $d[v]\le d[u]+1$.
* **No back edges in undirected BFS.** A back edge $\{u,v\}$ with $v$ a proper ancestor of $u$ other than the parent has $d[u]\ge d[v]+2$; but the edge read the other way gives $d[u]\le d[v]+1$.
* **Undirected cross edges:** applying $d[v]\le d[u]+1$ in both directions gives $\lvert d[u]-d[v]\rvert\le1$.
* **Directed back edges:** an ancestor has a smaller or equal level, so $0\le d[v]\le d[u]$.

## Complexity
`Θ(V + E)` for the BFS; the ancestor test used for classification here walks parent pointers (`O(depth)` per edge).

With preprocessing the ancestor test is $O(1)$: compute DFS discovery/finish times of the BFS *tree* and test interval containment, for $\Theta(V+E)$ overall. Space $\Theta(V)$.

## When to use it
Reasoning about BFS-based algorithms: shortest paths, level graphs of [Edmonds–Karp](#/ford_fulkerson) and Dinic, bipartite checks. Contrasts with the DFS timestamp classification.

The level graph used by Dinic's and [Hopcroft–Karp](#/hopcroft_karp) keeps exactly the edges with $d[v]=d[u]+1$ (tree edges and the cross edges that go down one level).

## In this implementation
200 random digraphs confirm "no forward edges" and `d[v] ≤ d[u] + 1`; 200 random undirected graphs confirm that non-tree edges join vertices at depths differing by at most one.

## Exam traps
* **Don't import DFS intuition:** BFS has no forward edges at all, and in undirected graphs no back edges either.
* **Directed cross edges may jump many levels up** ($d[v]$ can be much smaller than $d[u]$) but never more than one level down.
* **Classification depends on the BFS tree** (adjacency order), but the inequalities on $d$ never do.

## Practice problems
1. In the worked example add the edge $(d,c)$. How is it classified, and does it satisfy the table?
   **Solution.** When $d$ is dequeued, $c$ is already black with $\pi[c]=a$; $c$ is not an ancestor or descendant of $d$ (they are in different branches), so it is a cross edge, with $d[c]=2\le d[d]+1=3$. ✓
2. Prove that in an undirected graph an edge between two vertices of the same BFS level closes an odd cycle.
   **Solution.** Let $\{u,v\}$ with $d[u]=d[v]=k$ and let $z$ be their lowest common ancestor in the BFS tree, at level $j<k$. The tree paths $z\leadsto u$ and $z\leadsto v$ share only $z$ and have $k-j$ edges each, so together with $\{u,v\}$ they form a cycle of length $2(k-j)+1$, which is odd.
3. Conversely, show that if no edge joins two vertices at the same level, colouring by the parity of $d$ is a valid 2-colouring.
   **Solution.** Every edge has $\lvert d[u]-d[v]\rvert\le1$; with equality to 0 excluded, every edge joins levels of different parity, i.e. different colours. (Repeat from an unvisited vertex for each component.)
4. In a directed graph, how can one BFS from $s$ find the length of the shortest cycle through $s$?
   **Solution.** Any cycle through $s$ ends with an edge $(u,s)$, and every edge into $s$ is a back edge. The shortest such cycle has length $\min_{(u,s)\in E}(d[u]+1)$ over reachable $u$, because $d[u]$ is the shortest $s\leadsto u$ distance. $O(V+E)$.
