# Maximal Layers

## What it is
A point `p = (x, y)` **dominates** `q` if `p ≠ q`, `p.x ≥ q.x` and `p.y ≥ q.y`. The **maximal** points of a set are those dominated by nobody (the Pareto front). The **maximal layers** peel the set repeatedly: layer 0 is the maximal set, layer 1 the maximal points of what is left, and so on. Problem 33-2 asks for an `O(n lg n)` algorithm to find all layers — the number of layers equals the length of the longest chain `p₁ ≺ p₂ ≺ …` of dominated points, and is exactly the quantity computed by [longest increasing subsequence](#/longest_increasing_subsequence).

**Shape of a layer.** No point of a layer dominates another (an *antichain*). So if a layer is listed by decreasing $x$, its $y$-values strictly increase: each layer is a **staircase** descending to the right. Every point of layer $k+1$ is dominated by some point of layer $k$ (otherwise it would have been maximal one round earlier).

**Recursive characterisation.** For every point $p$,
$$\mathrm{layer}(p) = \begin{cases} 0 & \text{if nothing dominates } p,\\ 1 + \max\{\mathrm{layer}(q) : q \text{ dominates } p\} & \text{otherwise.}\end{cases}$$
(By induction on rounds: $p$ survives exactly as long as one of its dominators survives.) Unfolding this, $\mathrm{layer}(p)$ is the length of the longest dominance chain starting above $p$, and the number of layers is the longest chain overall (Mirsky's theorem).

## How it works
Sweep the points from right to left (decreasing `x`, ties by decreasing `y`), keeping for each layer `k` the largest `y` seen so far, `top[k]`. Because every point in layer `k+1` is dominated by some point in layer `k`, the array `top` is **non-increasing**. A new point with ordinate `y` is dominated exactly by points in layers whose `top ≥ y`, so it belongs to the first layer with `top < y`: found with a **binary search**. Update that layer's top. This is the "patience sorting" structure behind LIS.

```mermaid
flowchart LR
  P["points sorted by x ↓"] --> S["for each point: k = first layer with top[k] < y"] --> U["top[k] = max(top[k], y)"] --> S
```

### Pseudocode

```text
MAXIMAL-LAYERS(P):                       // distinct points
    sort P by x decreasing, ties by y decreasing
    top = empty array                    // top[k] = max y seen so far in layer k
    for each p = (x, y) in that order:
        k = smallest index with top[k] < y   // binary search; k = |top| if none
        if k = |top|: append y to top
        else:         top[k] = max(top[k], y)
        layer[p] = k
    return layer
```

## Correctness
1. **Processed points are the only candidates.** A dominator $q$ of $p$ has $q.x > p.x$, or $q.x = p.x$ and $q.y > p.y$; with the sort order both come **before** $p$. Conversely, a processed point $q$ has $q.x \ge p.x$, so $q$ dominates $p$ **iff** $q.y \ge p.y$.
2. **Invariant:** `top` is non-increasing, and `top[k]` is the largest $y$ among processed points of layer $k$.
3. **Layer of $p$.** Points of layer $k$ dominating $p$ exist iff `top[k] ≥ y` (by 1 and 2). Since `top` is non-increasing, the indices with `top[k] ≥ y` form a prefix $0..K-1$. By the recursive characterisation, $\mathrm{layer}(p) = 1 + (K-1) = K$, the first index with `top[K] < y` — what the binary search returns.
4. **Maintenance.** We set `top[K] = max(top[K], y)`. If $K > 0$ then $y \le$ `top[K−1]`, so `top[K]` stays $\le$ `top[K−1]`; and `top[K]` only grows, so `top[K] ≥ top[K+1]` still holds.

## Worked example
$P = \{(1,6),(2,3),(3,7),(4,1),(5,5),(6,2),(7,4),(8,0)\}$, processed by decreasing $x$:

| point | `top` before | first $k$ with `top[k] < y` | `top` after |
|---|---|---|---|
| (8,0) | [] | 0 (new) | [0] |
| (7,4) | [0] | 0 | [4] |
| (6,2) | [4] | 1 (new) | [4, 2] |
| (5,5) | [4, 2] | 0 | [5, 2] |
| (4,1) | [5, 2] | 2 (new) | [5, 2, 1] |
| (3,7) | [5, 2, 1] | 0 | [7, 2, 1] |
| (2,3) | [7, 2, 1] | 1 | [7, 3, 1] |
| (1,6) | [7, 3, 1] | 1 | [7, 6, 1] |

Layers: 0 = $\{(8,0),(7,4),(5,5),(3,7)\}$ (a staircase), 1 = $\{(6,2),(2,3),(1,6)\}$, 2 = $\{(4,1)\}$. Check with the chain $(4,1) \prec (6,2) \prec (7,4)$ of length 3: three layers, as Mirsky's theorem says. The quadratic peeling gives the same answer.

## Complexity
`O(n lg n)` (sorting plus one binary search per point); the naive peeling is `O(n²)` per layer pair.

More precisely: sorting $\Theta(n \lg n)$; each binary search is $O(\lg L) \subseteq O(\lg n)$ for $L$ layers; updates $O(1)$. Total $\Theta(n \lg n)$ time and $\Theta(n)$ space. The naive method (find all maximal points by comparing every pair, remove, repeat) is $O(n^2)$ per round and $O(n^3)$ overall in the worst case (a chain has $n$ layers); finding a single maximal layer alone takes $O(n \lg n)$ by one right-to-left scan keeping the running maximum $y$.

## When to use it
Skyline queries in databases (the first layer is the skyline), multi-criteria ranking (rank products by Pareto optimality), and computing longest chains in 2-D dominance orders.

## In this implementation
`maximal_layers` is compared with the quadratic peeling procedure on 300 random point sets with duplicates removed, plus a staircase (one layer) and a diagonal chain (n layers). The Python function returns a list of 0-based layer numbers in input order; it sorts the indices by the point tuples in reverse (exactly "decreasing $x$, ties decreasing $y$") and performs the binary search by hand on `top`.

## Exam traps
* **Ties in $x$** must be processed by decreasing $y$: with $(5,1)$ before $(5,3)$, the point $(5,3)$ would find `top[0] = 1 < 3` and be put in layer 0 together with the point it dominates.
* Dominance uses $\ge$ in both coordinates; with strict inequalities, points sharing an $x$ or $y$ change layers.
* `top` is non-increasing, not strictly decreasing (equal values occur when $y$-values repeat).
* The layer count is the longest **chain**, not the size of the largest layer.

## Practice problems
1. Compute the layers of $(5,1), (5,3), (2,4), (1,2)$.
   **Solution.** Order: $(5,3), (5,1), (2,4), (1,2)$. $(5,3)$: layer 0, `top = [3]`. $(5,1)$: $3 \ge 1$, so layer 1, `top = [3, 1]`. $(2,4)$: $3 < 4$, layer 0, `top = [4, 1]`. $(1,2)$: $4 \ge 2$, $1 < 2$, layer 1, `top = [4, 2]`. Layers: $\{(5,3),(2,4)\}$ and $\{(5,1),(1,2)\}$.
2. Use maximal layers to find the length of the longest non-decreasing subsequence of $3,1,4,1,5,9,2,6$.
   **Solution.** Map $a_i$ to the point $(i, a_i)$. A dominance chain is a set of indices $i_1 < i_2 < \dots$ with $a_{i_1} \le a_{i_2} \le \dots$, a non-decreasing subsequence. The algorithm gives layers $3,3,2,2,1,0,1,0$, so there are 4 layers and the answer is 4 (e.g. $1,1,2,6$ or $3,4,5,9$).
3. Give an input with $n$ points and $n$ layers, and one with $n$ points and 1 layer.
   **Solution.** $n$ layers: the diagonal $(i,i)$, $i = 1..n$ — each point dominates all smaller ones, so each layer has one point. One layer: the anti-diagonal $(i, n-i)$ — no point dominates another.
4. Why does processing from right to left let a single binary search decide the layer, while left-to-right does not?
   **Solution.** Right to left, all potential dominators of $p$ have already been placed, so $p$'s layer is final when it is processed. Left to right, a dominator of $p$ may still arrive later and push $p$ one layer deeper, which would require revisiting earlier decisions.
