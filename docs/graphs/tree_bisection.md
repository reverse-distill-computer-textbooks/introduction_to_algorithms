# Tree Bisection (Balanced Separator)

## What it is
Given an $n$-vertex binary or bounded-degree tree $T = (V, E)$, **Tree Bisection** (CLRS Appendix Problem B-3) partitions $V$ into two disjoint sets $(A, B)$ with **$\max(|A|, |B|) \le \frac{3}{4} n$** by cutting only a single edge (for binary trees / degree $\le 3$) or $O(d \lg n)$ edges for exact $(n/2, n - n/2)$ bisection on max-degree-$d$ trees.

**Definitions.** Removing an edge from a tree leaves exactly two subtrees. A **centroid** of an $m$-vertex tree is a vertex whose removal leaves components (*branches*) of size $\le \lfloor m/2 \rfloor$ each. For a tree rooted at $r$, $\text{size}[u]$ is the number of vertices in $u$'s subtree; cutting the edge from $u$ to its parent yields sides $\text{size}[u]$ and $n - \text{size}[u]$.

**Learning outcomes:** compute subtree sizes in one DFS; prove that a centroid exists and gives a $(2n+1)/3$-balanced single-edge cut in degree-$\le 3$ trees; run the recursive exact bisection; bound its cut edges by $O(d \lg n)$.

## How it works
* **Single-edge centroid separator (`binary_tree_edge_separator`)**: Run one bottom-up [DFS](#/depth_first_search) computing subtree sizes `size[u]`. Every tree contains a centroid edge (when max degree $\le 3$, around a centroid vertex whose components each have size $\le n/2$, the largest of $\le 3$ components has size between $(n-1)/3$ and $n/2$) whose removal leaves both subtrees of size $\le \frac{3}{4}n$ (in fact $\le \lfloor (2n+1)/3 \rfloor$).
* **Exact centroid bisection (`tree_exact_bisection`)**: Recursively locate a centroid vertex of the current alive subtree, sort its sub-branches by size, assign whole smaller subtrees to $A$ greedily until only one largest branch ($\le m/2$) exceeds the remaining quota, and recurse into that single branch — splitting the tree into exact sizes $(\lfloor n/2 \rfloor, \lceil n/2 \rceil)$ while cutting at most $O(\lg n)$ edges for bounded-degree trees.

```mermaid
flowchart LR
  Tree["n-vertex tree"] --> DFS["O(n) bottom-up subtree sizes"]
  DFS --> Single["Single-edge separator: max side <= 3n/4"]
  DFS --> Recurse["Recursive centroid packing: exact (n/2, n/2)"]
```

### Pseudocode
```text
EDGE-SEPARATOR(T)                       // n ≥ 2
  root T at r; one DFS gives parent[] and size[] (children before parents)
  pick u ≠ r maximising min(size[u], n − size[u])
  return the edge (u, parent[u])        // sides: subtree of u, everything else

EXACT-BISECT(component K, need)         // put exactly `need` vertices of K into A
  if need = 0: return;  if need = |K|: put all of K into A; return
  c = a centroid of K;  B₁ ≤ B₂ ≤ … = branches of K − c sorted by size
  for each branch B in that order
      if |B| ≤ need: put all of B into A; need −= |B|
      else: EXACT-BISECT(B, need); need = 0; break
  if need = 1: put c into A             // all branches used, one vertex short
```
Call `EXACT-BISECT(T, ⌊n/2⌋)`; the cut is every edge with endpoints on different sides.

## Correctness
**A centroid exists.** Start anywhere; while the current vertex $v$ has a branch $B$ with $|B| > m/2$, step to $v$'s neighbour in $B$. The branch of the new vertex that contains $v$ has size $m - |B| < m/2$, so we never step back, and branch sizes along the walk strictly decrease; the walk stops at a centroid.

**Single edge, max degree $\le 3$.** Let $c$ be a centroid with branches $B_1, \dots, B_k$, $k \le 3$, $\sum |B_i| = n - 1$, each $|B_i| \le n/2$. The largest has $|B_1| \ge (n-1)/3$. Cutting the edge between $c$ and $B_1$ gives sides $|B_1| \le n/2$ and $n - |B_1| \le n - (n-1)/3 = (2n+1)/3$. Since $(2n+1)/3 \le 3n/4$ for $n \ge 4$ (and small cases are checked directly), the $3/4$ bound follows. EDGE-SEPARATOR tries every edge, so it finds a cut at least this balanced.

**Exact bisection.** Each level either finishes with whole branches (plus possibly $c$) or recurses into one branch $B$ with $need < |B|$, where $|B| \le |K|/2$ because $c$ is a centroid. So the recursion is a single chain of at most $\lfloor \lg n \rfloor + 1$ levels and always places exactly the requested number of vertices. At each level the only edges that can be cut are those at $c$, at most $d$ (max degree); deeper edges are handled deeper. Total cut edges $\le d(\lfloor \lg n \rfloor + 1) = O(d \lg n)$ — $O(\lg n)$ for binary trees.

## Worked example
Tree on 10 vertices: edges 0–1, 0–2, 1–3, 1–4, 3–5, 3–6, 4–7, 2–8, 8–9 (max degree 3). Root at 0:

| u | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| size[u] | 10 | 6 | 3 | 3 | 2 | 1 | 1 | 1 | 2 | 1 |

**Single edge.** Balance $\min(\text{size}, 10 - \text{size})$ is 4 for $u = 1$, 3 for $u = 2, 3$, 2 for $u = 4, 8$, 1 for leaves. Best cut: edge 1–0, sides $\{1,3,4,5,6,7\}$ (6) and $\{0,2,8,9\}$ (4). Check: $6 \le \lfloor 21/3 \rfloor = 7 \le 7.5 = 3n/4$ ✓.

**Exact bisection** ($need = 5$). Centroid: vertex 1 (branches $\{3,5,6\}$: 3, $\{4,7\}$: 2, $\{0,2,8,9\}$: 4, all $\le 5$). Sorted: 2, 3, 4. Take $\{4,7\}$ (need 3), then $\{3,5,6\}$ (need 0). $A = \{3,4,5,6,7\}$, $B = \{0,1,2,8,9\}$; cut edges 1–3 and 1–4. Two edges for a perfect 5/5 split, where one edge could only achieve 6/4.

## Complexity
* **Single-edge separator**: $\Theta(n)$ DFS time and space.
* **Exact centroid bisection**: $O(n \lg n)$ worst-case time across $O(\lg n)$ recursion levels (each visiting a shrinking component).

**Derivation.** One DFS computes sizes in $\Theta(n)$; scanning all edges for the best balance is $\Theta(n)$. For exact bisection, level $i$ works on a component of size $\le n/2^i$; with arrays reused across levels the total is $\sum_i O(n/2^i) = O(n)$ plus branch sorting. (The implementation allocates fresh length-$n$ arrays per level, which is where its $O(n \lg n)$ comes from.)

## When to use it
For planar/tree graph divide-and-conquer, VLSI circuit partitioning, parallel tree contraction, and recursive spatial layout.

## Exam traps
* The single-edge guarantee needs **bounded degree**: in a star $K_{1,n-1}$ every edge leaves a side of size $n - 1$.
* A centroid is *not* the root or the vertex of maximum degree; it is defined by branch sizes.
* Cutting at the centroid's largest branch, not the smallest: the smallest branch could be tiny.
* "$O(\lg n)$ cut edges" hides the degree factor: it is $O(d \lg n)$ in general.

## Practice problems
1. The "spider" with centre 0 and three legs 0–1–4, 0–2–5, 0–3–6 has $n = 7$. Find the best single-edge cut and compare with the bound.
   **Solution.** Cutting a centre edge gives sides 2 and 5; cutting a leg's outer edge gives 1 and 6. Best: max side 5 $= (2 \cdot 7 + 1)/3$, so the $(2n+1)/3$ bound is tight here (and $5 \le 3 \cdot 7/4 = 5.25$).
2. Run EXACT-BISECT on that spider with $need = 3$.
   **Solution.** Centroid 0, branches of size 2, 2, 2. Take $\{1, 4\}$ (need 1); the next branch $\{2, 5\}$ has size $2 > 1$, so recurse into it with need 1: put one vertex (e.g. leaf 5) into $A$. $A = \{1, 4, 5\}$, cut edges 0–1 and 2–5.
3. Show that a tree with max degree $D$ has an edge whose removal leaves sides of size at most $n - (n-1)/D$.
   **Solution.** The centroid has at most $D$ branches summing to $n - 1$, so its largest branch $B$ has $|B| \ge (n-1)/D$, and $|B| \le n/2$. Cut the edge to $B$: sides $|B| \le n/2$ and $n - |B| \le n - (n-1)/D$; the latter is the larger as long as it is $\ge n/2$, which holds for $D \ge 2$.
4. Run EXACT-BISECT on the path 0–1–2–3–4–5–6–7 ($need = 4$), taking the first centroid in vertex order. How many edges are cut, and what is optimal?
   **Solution.** Centroid 3 (branches $\{0,1,2\}$: 3 and $\{4,\dots,7\}$: 4). Take $\{0,1,2\}$ (need 1); recurse into $\{4,5,6,7\}$ with need 1: its centroid is 5 (branches $\{4\}$, $\{6,7\}$), and $\{4\}$ is taken. $A = \{0,1,2,4\}$, cut edges 2–3, 3–4, 4–5: **three**, whereas cutting 3–4 alone gives a 4/4 split. The method guarantees balance and $O(d \lg n)$ cut edges, not the minimum number.

## In this implementation
`binary_tree_edge_separator` and `tree_exact_bisection` verify $\max(|A|, |B|) \le \lfloor 3n/4 \rfloor$ and exact $n/2$ cut-size bounds across 80 randomized binary/bounded-degree trees. `binary_tree_edge_separator` roots the tree at vertex 0, computes sizes with an explicit stack and returns the edge maximising the smaller side together with a side mask; `tree_exact_bisection` puts $\lfloor n/2 \rfloor$ vertices on side A and returns the mask and the cut edges.
