# Convex Layers

## What it is
The **convex layers** (or "onion peeling") of a set `Q` of points: layer 1 is the set of vertices of the convex hull of `Q`; layer 2 is the set of vertices of the hull of the points remaining after removing layer 1; and so on until no points are left. The *depth* of a point is the index of its layer. Problem 33-1 asks for an algorithm computing the layers in `O(n²)` time and to relate the number of layers to the hull of the full set.

**Formally.** $Q_1 = Q$; $L_i$ = the set of vertices (corners) of $\mathrm{CH}(Q_i)$; $Q_{i+1} = Q_i \setminus L_i$; stop when $Q_{i+1} = \emptyset$. The layers $L_1, L_2, \dots$ partition $Q$. Degenerate cases follow from "vertices only": a point lying on a hull edge without being a corner is **not** in that layer; if the remaining points are collinear, the layer is the two extreme points of that segment; one remaining point is a layer by itself. (The code and the diagram below number layers from 0, so "layer 0" is the outer hull.)

## How it works
Repeat: compute the hull with [Graham's scan](#/convex_hull_graham) (or [Jarvis's march](#/jarvis_march)), record its vertices as the next layer, delete them, continue while points remain. Each round removes at least one point (at least three unless the remaining points are collinear), and costs `O(n lg n)`; so the straightforward method takes `O(n² lg n)`. The problem's `O(n²)` bound comes from presorting once and maintaining the sorted order across rounds; Chazelle (1985) achieves `O(n lg n)`.

Layers nest: every point of a deeper layer lies inside or on the hull of the previous layer, so areas strictly decrease.

```mermaid
flowchart LR
  Q["point set"] --> H1["hull → layer 0"] --> R1["remove it"] --> H2["hull of the rest → layer 1"] --> R2["…"] --> E["empty"]
```

### Pseudocode

```text
CONVEX-LAYERS(Q):
    R = Q with duplicates removed;  layers = empty list
    while R is not empty:
        H = vertices of CH(R)          // e.g. GRAHAM-SCAN; for |R| ≤ 2, H = R
        append H to layers
        R = R \ H
    return layers
```

## Correctness and properties
* **Termination / partition.** Each round removes a non-empty set (a non-empty finite set has at least one hull vertex), and a removed point never returns, so the loop stops after at most $n$ rounds and every point lands in exactly one layer.
* **Nesting.** $Q_{i+1} \subseteq Q_i$ implies $\mathrm{CH}(Q_{i+1}) \subseteq \mathrm{CH}(Q_i)$. So every deeper point lies inside **or on** each earlier hull (on it only if it sat on an edge without being a corner).
* **Number of layers.** If no three points are collinear, every layer except possibly the last has $\ge 3$ points, so there are at most $\lceil n/3 \rceil$ layers. With collinear points a layer can have just 2 points: $n$ points on a line give $\lceil n/2 \rceil$ layers.
* **Depth semantics.** Depth 0 points are the extreme points; large depth means "central". Peeling depth is not the same as Tukey (half-space) depth, though both generalise the median.

## Worked example
$Q = \{(0,0),(8,0),(8,8),(0,8),(4,0),(2,2),(6,3),(5,6),(1,5),(4,4),(3,4)\}$, $n = 11$.

```text
round 0: hull of all 11 points = square (0,0) (8,0) (8,8) (0,8)
         (4,0) lies on the bottom edge but is not a corner → stays
round 1: hull of the remaining 7 = (4,0) (6,3) (5,6) (1,5) (2,2)
         check (4,4), (3,4): left of every edge of this pentagon → inside
round 2: remaining {(4,4), (3,4)}: two points → layer {(3,4), (4,4)}
```
Three layers of sizes 4, 5, 2. Twice the areas: $128 \to 36 \to 0$ (the last "hull" is a segment), decreasing as nesting predicts. Notice that $(4,0)$, a boundary point of the outer square, became a corner of layer 1.

## Complexity
`O(n² lg n)` here (`O(n²)` with presorting, `O(n lg n)` with Chazelle's algorithm); the number of layers is `O(n)`, and about `n^(2/3)` for uniformly random points in a square.

**Derivation for the straightforward loop.** If round $i$ starts with $n_i$ points, it costs $O(n_i \lg n_i)$ for the hull plus $O(n_i)$ to delete. With $L$ layers the total is $\sum_i O(n_i \lg n_i) \le O(L \cdot n \lg n)$. This is tight in the worst case: $n/3$ nested triangles have $n_i = n - 3i$ and $\sum_{i<n/3} (n - 3i)\lg(n-3i) = \Theta(n^2 \lg n)$.

## When to use it
Statistics (depth contours and the "bagplot" generalise the median to the plane — *convex hull peeling depth*), outlier detection, and ranking of points by centrality.

## In this implementation
Points that lie on a hull edge but are not vertices stay for the next layer. Tests verify that layers partition the input, nest (every point is on the inner side of every previous edge, areas decrease), that layer 0 equals the set of extreme points found by an independent area test, and a known nested-squares example. The Python `convex_layers` returns a list of layers, each in the CCW order produced by its own Graham scan (which drops non-corner boundary points and, for a collinear remainder, keeps the two extreme points); `depths` maps each input point (duplicates included) to its 0-based layer index.

## Exam traps
* A layer consists of hull **vertices**, not all points on the hull boundary; boundary non-corners go deeper.
* The number of layers is not bounded by $h$ (the outer hull size) or vice versa: a triangle around $n-3$ collinear points has $h = 3$ but about $n/2$ layers.
* Repeating an $O(n \lg n)$ hull up to $\Theta(n)$ times is $\Theta(n^2 \lg n)$ in the worst case, not $O(n \lg n)$.
* Nesting is weak: deeper points may lie *on* an earlier hull's boundary.

## Practice problems
1. Find the convex layers of the $3\times3$ grid $\{0,1,2\}^2$.
   **Solution.** Layer 0: the corners $(0,0),(2,0),(2,2),(0,2)$; the edge midpoints are not corners, so they stay. Layer 1: the hull of the 5 remaining points is the diamond $(1,0),(2,1),(1,2),(0,1)$. Layer 2: the centre $(1,1)$. Depths: corners 0, edge midpoints 1, centre 2.
2. How many layers do the points $(0,0), (1,0), \dots, (6,0)$ have?
   **Solution.** All are collinear; each round removes the two extremes: $\{0,6\}, \{1,5\}, \{2,4\}, \{3\}$ (by $x$). That is $4 = \lceil 7/2 \rceil$ layers.
3. Construct $n = 3k$ points in general position with exactly $k$ layers, and state the cost of the straightforward algorithm on them.
   **Solution.** Take $k$ triangles, each strictly inside the previous one (e.g. scaled copies of one triangle about an interior point, by factors $1, 2, \dots, k$), then move every vertex by a tiny generic amount: the strict nesting survives small moves, and a generic perturbation destroys every collinear triple. Each round peels exactly the current outer triangle, so there are $k = n/3$ layers, and the straightforward algorithm costs $\sum_{i<k} \Theta((n-3i)\lg(n-3i)) = \Theta(n^2 \lg n)$.
4. Show that a point of layer $L_d$ lies in $\mathrm{CH}(L_j)$ for every $j < d$ (layers numbered from 1 as in the formal definition).
   **Solution.** A point $p \in L_d$ was still present in round $d$, so $p \in Q_d \subseteq Q_j$ for $j < d$, hence $p \in \mathrm{CH}(Q_j)$. The hull of a finite set equals the hull of its vertices, so $\mathrm{CH}(Q_j) = \mathrm{CH}(L_j)$, and $p$ lies inside or on each earlier layer's polygon.
