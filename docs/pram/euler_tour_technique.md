# Euler-Tour Technique on Trees

## What it is
Trees look hard to parallelise because depth-first traversal is sequential. The **Euler-tour technique** converts tree problems into *list problems*, which [list ranking](#/list_ranking) and [parallel prefix](#/parallel_prefix) solve in `O(lg n)` time. It is the standard PRAM method for computing depths, preorder numbers, subtree sizes, and more.

**Setting.** A tree with $n$ vertices is given by adjacency lists (each vertex's neighbours in some fixed circular order) and a chosen root $r$. Replacing every edge by two opposite *arcs* gives a directed graph in which every vertex has equal in- and out-degree, so it has an Euler circuit — a closed walk using every arc once. That circuit is exactly a depth-first traversal, laid out as a list of $2(n-1)$ arcs.

## How it works
1. Replace each tree edge `{u, v}` by two directed edges `(u→v)` and `(v→u)`.
2. Link the directed edges into a single circular list — the **Euler tour** — by defining the successor of `(u→v)` as `(v→w)`, where `w` follows `u` in `v`'s circular adjacency list. This needs only local information, so all successors are computed in `O(1)` parallel time.
3. Cut the cycle at the root to get a linked list of `2(n−1)` edges.
4. Assign weights: `+1` to *downward* edges (parent→child) and `−1` to *upward* edges. A prefix sum along the list at the edge entering `v` equals `depth(v)`.
   With weight 1 on first-time visits you get preorder numbers; weights give subtree sizes as differences of prefix sums.

```mermaid
flowchart LR
  r((0)) -- "↓ +1" --> a((1)) -- "↓ +1" --> b((4)) -- "↑ −1" --> a2((1)) -- "↑ −1" --> r2((0)) -- "↓ +1" --> c((2))
```

```text
EULER-TOUR-DEPTHS(T, r)                         // one processor per arc, EREW
  for each arc (u→v), in parallel                // step 2: successor function
      w = neighbour after u in v's circular adjacency list
      succ[(u→v)] = (v→w)
  let (r→c) be the arc to r's first neighbour; cut the cycle before it:
      the arc whose successor is (r→c) gets succ = NIL
  for each arc, in parallel                      // step 4: weights
      weight = +1 if the arc points away from r (downward), else -1
  run a list-prefix computation on the arc list  // pointer jumping or work-efficient
  for each vertex v ≠ r, in parallel
      depth[v] = prefix at the downward arc (parent(v)→v);   depth[r] = 0
```
Which arcs point downward? If the tree is given with parent pointers, it is immediate. For an **unrooted** tree, first build the tour, rank it from $(r \to c)$, and declare $(u \to v)$ downward iff it appears *before* $(v \to u)$ in the list: a DFS enters a subtree before it leaves it. This also computes $parent(v)$ for every vertex in $O(\lg n)$ time.

## Correctness
*The successor function gives one cycle through all arcs.* Each arc has exactly one successor and one predecessor (the predecessor of $(v \to w)$ is $(u \to v)$ where $u$ precedes $w$ in $v$'s list), so the arcs form disjoint cycles. Following them reproduces a depth-first traversal that visits $v$'s neighbours in circular order starting after the one it came from; by induction on subtree size, the walk from $(u \to v)$ traverses $v$'s whole subtree (away from $u$) and returns along $(v \to u)$. Starting from the root's first arc, the walk therefore covers every subtree of $r$, i.e. every arc, before returning: a single cycle.
*Depth.* Along the walk, every downward arc enters a new vertex one level deeper and every upward arc returns one level up, so the running sum of $\pm 1$ is the current depth; at the arc $(parent(v) \to v)$ it is $depth(v)$.

## Other quantities from one tour

| quantity | arc weights | read off at |
|---|---|---|
| depth$(v)$ | down $+1$, up $-1$ | inclusive prefix at $(parent(v) \to v)$ |
| preorder number (root 0) | down $+1$, up $0$ | inclusive prefix at $(parent(v) \to v)$ |
| postorder number (root $n-1$) | down $0$, up $+1$ | inclusive prefix at $(v \to parent(v))$, minus 1 |
| subtree size$(v)$ | down $+1$, up $0$ | prefix at $(v \to parent(v))$ − prefix at $(parent(v) \to v)$ + 1 |

The subtree-size rule holds because the arcs strictly between entering and leaving $v$ are exactly the arcs inside $v$'s subtree, whose downward arcs enter the $size(v) - 1$ proper descendants.

A common alternative formulation for **binary** trees gives each node three visit records — on arrival from the parent, after returning from the left child, after returning from the right child — linked into one list; weights $1, 0, -1$ on the three records give depths in the same way.

## Worked example
Tree with root 0: children $0: \{1,2,3\}$, $1: \{4,5\}$, $3: \{6\}$, $5: \{7\}$. Adjacency order: parent first, then children. The tour (14 arcs) and the prefix sums:

| arc | 0↓1 | 1↓4 | 4↑1 | 1↓5 | 5↓7 | 7↑5 | 5↑1 | 1↑0 | 0↓2 | 2↑0 | 0↓3 | 3↓6 | 6↑3 | 3↑0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ±1 prefix | 1 | 2 | 1 | 2 | 3 | 2 | 1 | 0 | 1 | 0 | 1 | 2 | 1 | 0 |
| down-count prefix | 1 | 2 | 2 | 3 | 4 | 4 | 4 | 4 | 5 | 5 | 6 | 7 | 7 | 7 |

Successor check: after $1{\downarrow}4$, vertex 4's list is $[1]$, so the next arc is $4{\uparrow}1$; after $4{\uparrow}1$, the neighbour after 4 in $1$'s list $[0,4,5]$ is 5, giving $1{\downarrow}5$.
Reading off: depths $[0,1,1,1,2,2,2,3]$ for vertices $0..7$ (e.g. vertex 7 at arc $5{\downarrow}7$: 3). Preorder $[0,1,5,6,2,3,7,4]$ (the DFS order is 0,1,4,5,7,2,3,6). Subtree size of 1: prefix at $1{\uparrow}0$ is 4, at $0{\downarrow}1$ is 1, so $4 - 1 + 1 = 4$ (vertices 1,4,5,7). Size of 3: $7 - 6 + 1 = 2$. These match a sequential DFS (checked by script). The repository demo uses this tree and needs 4 pointer-jumping rounds over 14 arcs ($\lceil \lg 14 \rceil = 4$).

## Complexity
`O(lg n)` time with `O(n)` processors (EREW), `Θ(n lg n)` work using simple pointer jumping.

Building the successor function is $O(1)$ time per arc (given, for each arc, a pointer to its twin and to its position in the adjacency list). With a work-efficient list ranking ([symmetry breaking](#/symmetry_breaking)) the whole technique uses $O(n)$ work and $O(\lg n)$ time. Space $\Theta(n)$.

## When to use it
Parallel tree computations: depths, LCA queries, subtree aggregates, tree contraction. It underlies many parallel graph algorithms (connectivity, biconnected components).

The serial analogue is DFS numbering; the graph-theoretic notion of an Euler circuit in a directed graph is covered in [Euler tour](#/euler_tour). For the model and the other list techniques see the [PRAM overview](#/topic/pram).

## In this implementation
The tour is built as a successor array over edge ids (`2v` = down into `v`, `2v+1` = up from `v`), then suffix sums are computed by pointer jumping; depths are checked against a sequential traversal on random trees.

Each vertex's adjacency list is its parent followed by its children; the cycle is cut just before the root's arc to its first child. Because the arcs' $\pm 1$ weights total 0, the code turns the suffix sum at arc $2v$ into the inclusive prefix (`total − suffix + weight`). Tests also cover a path and a star and check at most $\lceil \lg 2n \rceil + 1$ rounds.

## Exam traps
* The successor of $(u \to v)$ uses $v$'s adjacency list (the **head** of the arc), choosing the neighbour **after** $u$, cyclically.
* The list has $2(n-1)$ arcs, not $n$; pointer jumping therefore takes $\lceil \lg(2n-2) \rceil$ rounds.
* Depth uses the prefix at the arc **entering** $v$; postorder and subtree size use the arc **leaving** $v$.
* Concurrent reads are not needed: each arc reads only its own data and its twin's, so EREW suffices.

## Practice problems
1. For the path $0 - 1 - 2$ rooted at 0, list the Euler tour and compute depths.
   **Solution.** Tour: $0{\downarrow}1, 1{\downarrow}2, 2{\uparrow}1, 1{\uparrow}0$. Prefix of $\pm1$: $1, 2, 1, 0$. Depth(1) = 1 (at $0{\downarrow}1$), depth(2) = 2 (at $1{\downarrow}2$).

2. In the worked example, compute the postorder numbers of vertices 4 and 3.
   **Solution.** Up-arc counts in tour order: $4{\uparrow}1$ is the 1st up arc, $7{\uparrow}5$ 2nd, $5{\uparrow}1$ 3rd, $1{\uparrow}0$ 4th, $2{\uparrow}0$ 5th, $6{\uparrow}3$ 6th, $3{\uparrow}0$ 7th. Postorder(4) $= 1 - 1 = 0$, postorder(3) $= 7 - 1 = 6$ (sequence 4,7,5,1,2,6,3,0).

3. Explain how to count, for every vertex, the number of leaves in its subtree in $O(\lg n)$ time.
   **Solution.** Give weight 1 to each downward arc $(u \to v)$ whose head $v$ is a leaf (degree 1, not the root), 0 otherwise. Leaves in subtree$(v)$ = prefix at $(v \to parent(v))$ − prefix at $(parent(v) \to v)$, plus 1 if $v$ itself is a leaf. One prefix computation over the tour.

4. Why does the technique need $\Omega(\lg n)$ time on an EREW PRAM for some trees even though building the successors is $O(1)$?
   **Solution.** The bottleneck is the prefix computation over the arc list. For a path stored in arbitrary memory order, the depths are exactly list ranks, and the rank of the far end depends on the pointers of the whole list; on an EREW PRAM information from $\Theta(n)$ cells cannot be combined in fewer than $\Omega(\lg n)$ steps.
