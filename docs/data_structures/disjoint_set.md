# Disjoint-Set Union (Union-Find)

## What it is
A **disjoint-set data structure** maintains a collection of disjoint dynamic sets and supports `MAKE-SET(x)`, `FIND-SET(x)` (returns the set's *representative*) and `UNION(x, y)`. It underlies [Kruskal's MST algorithm](#/mst_kruskal) and connected-components computations.

Each set is identified by a **representative**, one of its members; the only requirement is that FIND-SET returns the same member for every element of a set as long as the set is not changed. Costs are stated in terms of $n$ = number of MAKE-SET operations (elements) and $m$ = total number of operations (so $m \ge n$, and there are at most $n - 1$ effective UNIONs).

**Learning outcomes.**
- Implement the linked-list representation and prove the $O(m + n \lg n)$ bound of the weighted-union heuristic.
- Implement disjoint-set forests with union by rank and path compression, and trace them.
- State and prove the rank properties ($\text{rank} \le \lfloor \lg n \rfloor$, at most $n/2^r$ nodes of rank $r$) and the bounds for each heuristic alone and combined.
- Apply union-find to connected components, Kruskal and equivalence problems.

## How it works
Two representations are analysed:
* **Linked lists** — each set is a list whose head is the representative, every element points to it. `UNION` appends the *shorter* list to the longer one (**weighted-union heuristic**); each element's pointer is then updated at most `lg n` times, so `m` operations on `n` elements cost `O(m + n lg n)`.
* **Disjoint-set forests** — each set is a rooted tree and the root is the representative. Two heuristics make it nearly constant:
  * **union by rank** attaches the shallower tree under the deeper one;
  * **path compression** makes every node on a `FIND` path point directly at the root.

```mermaid
flowchart LR
  subgraph before
    a1["a"] --> b1["b"] --> c1["c (root)"]
  end
  subgraph "after FIND(a)"
    a2["a"] --> c2["c (root)"]
    b2["b"] --> c2
  end
```

### Pseudocode for forests (own notation)
```text
MAKE-SET(x)     x.p = x; x.rank = 0

FIND-SET(x)                          // recursive two-pass path compression
  if x.p ≠ x: x.p = FIND-SET(x.p)
  return x.p

UNION(x, y)     LINK(FIND-SET(x), FIND-SET(y))

LINK(x, y)                           // x, y are distinct roots
  if x.rank > y.rank: y.p = x
  else:
     x.p = y
     if x.rank == y.rank: y.rank = y.rank + 1
```
The **rank** is an upper bound on the height of a node (exactly the height if no compression has happened). Path compression never changes ranks.

### Linked-list representation and weighted union
Each set object has `head`, `tail` and `size`; each element has `next` and a pointer to its set object. MAKE-SET and FIND-SET are $O(1)$. UNION appends one list to the other and must update the set pointer of every element of the appended list.
- **Without weighting** the worst case is $\Theta(n^2)$ for $m = 2n - 1$ operations: $n$ MAKE-SETs followed by $n - 1$ UNIONs that each append the growing list onto a singleton cost $1 + 2 + \dots + (n-1)$ pointer updates.
- **With weighting** (append the smaller list): *each element's pointer is updated at most $\lceil \lg n \rceil$ times.* Whenever $x$'s pointer changes, $x$ was in the smaller list, so the set containing $x$ at least doubles in size. A set never exceeds $n$ elements, so this happens at most $\lceil \lg n \rceil$ times. Summing over $n$ elements: $O(n \lg n)$ for all UNIONs, plus $O(1)$ for each of the $m$ operations — **$O(m + n \lg n)$**.

## Rank properties (union by rank)
1. For every non-root $x$, $\text{rank}(x) < \text{rank}(x.p)$, and $\text{rank}(x)$ never changes once $x$ is not a root.
2. A root of rank $r$ has at least $2^r$ nodes in its tree (without compression; with compression the claim is about the nodes that *were* below it). *Induction:* a root's rank grows to $r$ only when linking two roots of rank $r - 1$, each with $\ge 2^{r-1}$ nodes.
3. There are at most $n / 2^r$ nodes of rank $r$: the subtrees "owned" when each such node reached rank $r$ are disjoint and each has $\ge 2^r$ nodes.
4. Hence every rank is at most $\lfloor \lg n \rfloor$.

**Bounds.**
| heuristics | cost of $m$ operations (with $n$ MAKE-SETs) |
|---|---|
| none | $\Theta(mn)$ worst case (a chain of height $n-1$, found repeatedly) |
| union by rank only | $\Theta(m \lg n)$: height $\le \lfloor \lg n \rfloor$ by properties 1 and 4 |
| path compression only | $\Theta(n + f\,(1 + \log_{2 + f/n} n))$ for $f$ FIND-SETs |
| both | $O(m\,\alpha(n))$, and $\Omega(m\,\alpha(n))$ in the worst case |

The combined bound uses the [inverse Ackermann function](#/ackermann_alpha), which is at most 4 for any realistic $n$. The proof assigns each node a potential based on how far its parent's rank is ahead of its own rank (its *level* and *iter*); every compression step on a long path releases potential, so FIND-SET's amortized cost is $O(\alpha(n))$.

## Worked example
Elements 1–8, each a singleton (rank 0). LINK puts the first root under the second on a tie, as in the pseudocode.
```text
UNION(1,2)   ranks tie → 1.p = 2, rank(2) = 1
UNION(3,4)   → 3.p = 4, rank(4) = 1
UNION(1,3)   roots 2 and 4, tie at rank 1 → 2.p = 4, rank(4) = 2      tree: 4 ← {2 ← 1, 3}
UNION(5,6)   → 5.p = 6, rank(6) = 1
UNION(7,8)   → 7.p = 8, rank(8) = 1
UNION(6,8)   roots 6 and 8, tie at rank 1 → 6.p = 8, rank(8) = 2      tree: 8 ← {6 ← 5, 7}
UNION(4,8)   roots 4 and 8, tie at rank 2 → 4.p = 8, rank(8) = 3
parent array p[1..8] = 2 4 4 8 6 8 8 8,  ranks = 0 1 0 2 0 1 0 3
```
The final tree has height 3 = rank of the root, and 8 nodes $\ge 2^3$ ✓ (property 2).

Now FIND-SET(1): path $1 \to 2 \to 4 \to 8$; compression sets `1.p = 8` and `2.p = 8` (4 already points to 8). FIND-SET(5): path $5 \to 6 \to 8$; `5.p = 8`. Parent array becomes `8 8 4 8 8 8 8 8`. Ranks are unchanged (4 keeps rank 2 even though its subtree now has height 1). These states match the repository's Python run.

**Application — connected components.** For a graph on vertices 1–6 with edges (1,2), (2,3), (4,5): call MAKE-SET for each vertex, UNION for each edge; then 1, 2, 3 share a representative, 4, 5 share another, and 6 is alone: 3 components. SAME-COMPONENT(u, v) is FIND-SET(u) == FIND-SET(v).

## Complexity
Forest with both heuristics: `O(m α(n))` for `m` operations, where `α` is the inverse Ackermann function (`α(n) ≤ 4` for every conceivable `n`). Tarjan showed this is tight.

Space: $\Theta(n)$ — a parent pointer and a rank (which fits in $O(\lg \lg n)$ bits) per element. Individual operations can still cost $\Theta(\lg n)$; the bound is amortized over the sequence.

## When to use it
Connected components, [Kruskal](#/mst_kruskal), cycle detection, image segmentation, percolation, equivalence-class merging in compilers (unification), offline least-common-ancestors.

More: [offline minimum and Tarjan's offline LCA](#/offline_disjoint_set_apps); union-find works only when sets are merged, never split — for dynamic graphs with deletions other structures are needed. Kruskal's running time $O(E \lg V)$ is dominated by sorting the edges, not by the union-find operations.

## In this implementation
`DisjointSetForest` (rank + compression), `LinkedListSets` (counts pointer updates to demonstrate the `n lg n` bound) and `connected_components`. Randomised tests compare with naive relabelling.

`find` uses an iterative two-pass compression (first find the root, then re-point every node on the path), equivalent to the recursive version but safe for long paths. For 16 singletons merged in a balanced pattern (pairs, then fours, eights, sixteen), `LinkedListSets` performs exactly $(n/2)\lg n = 32$ pointer updates.

## Exam traps
- **UNION calls LINK on the representatives**, not on $x$ and $y$ themselves.
- **Rank ≠ height** once path compression has run; ranks are only upper bounds and are never decreased.
- **Rank increases only on a tie**, and only for the new root.
- **The weighted-union bound is $O(m + n\lg n)$, not $O(m \lg n)$** — the $\lg n$ factor is per element, not per operation.
- **$\alpha(n)$ is not constant**; quoting "$O(m)$" for union-find is wrong, "$O(m\,\alpha(n))$" is right.
- **Path compression changes the tree** for later operations; when tracing, update every node on the path, not just the first.

## Practice problems
1. Starting from eight singletons, perform UNION(1,2), UNION(2,3), UNION(4,5), UNION(5,6), UNION(3,6), UNION(7,8), UNION(1,8) with union by rank and path compression. Give the parent array and ranks.

   **Solution.** U(1,2): 1→2, r(2)=1. U(2,3): roots 2 (r1), 3 (r0) → 3→2. U(4,5): 4→5, r(5)=1. U(5,6): 6→5. U(3,6): finds give roots 2 and 5 (ranks 1,1; compression changes nothing) → 2→5, r(5)=2. U(7,8): 7→8, r(8)=1. U(1,8): FIND(1) follows 1→2→5 and compresses 1→5; roots 5 (r2) and 8 (r1) → 8→5. Parents 1..8: 5 5 2 5 5 5 8 5; ranks 0 1 0 0 2 0 0 1.

2. Show that with union by rank alone, a FIND-SET can cost $\Omega(\lg n)$, so the $O(\lg n)$ bound is tight.

   **Solution.** Build a tree of height $k$ with $n = 2^k$ nodes by repeatedly linking two equal-rank trees (pairs, then pairs of pairs, …). The node at the bottom of the original first pair has depth $k = \lg n$; finding it costs $\lg n + 1$ steps.

3. In the linked-list representation with weighted union, $n = 1024$. What is the maximum number of times one element's set pointer can change? What is the maximum total over all elements?

   **Solution.** At most $\lg 1024 = 10$ times per element (its set doubles each time). Total at most $10 \cdot 1024 = 10\,240$; balanced pairwise merging achieves $(n/2)\lg n = 5120$, because in each of the 10 rounds only half the elements move.

4. Why does path compression not need to update ranks, and why is it still correct to compare ranks after compression?

   **Solution.** Rank is used only as a guide for LINK; correctness of FIND/UNION does not depend on it. The analysis needs only that ranks strictly increase along parent pointers and that at most $n/2^r$ nodes have rank $r$; compression keeps both (a node's new parent is the root, whose rank exceeds the old parent's), so leaving ranks unchanged preserves every property used.

5. Kruskal's algorithm on a graph with $V = 10^5$ vertices and $E = 10^6$ edges performs how many union-find operations, and what dominates its running time?

   **Solution.** $V$ MAKE-SETs, $2E$ FIND-SETs and at most $V - 1$ UNIONs: $O((V + E)\,\alpha(V))$, about $4 \times 10^6$ basic steps at most. Sorting the edges costs $\Theta(E \lg E) \approx 2 \times 10^7$ comparisons, which dominates.
