# Closest Pair of Points

## What it is
Given `n ≥ 2` points in the plane, find two whose Euclidean distance is smallest. Checking all pairs costs `Θ(n²)`; a divide-and-conquer algorithm achieves `Θ(n lg n)` (Section 33.4), matching the lower bound in the algebraic decision-tree model.

**Problem statement.** Input: a multiset $Q$ of $n \ge 2$ points $p_i = (x_i, y_i)$. Output: indices $i \ne j$ minimising $d(p_i,p_j) = \sqrt{(x_i-x_j)^2 + (y_i-y_j)^2}$. Coincident points are allowed (distance $0$). Since $\sqrt{\cdot}$ is increasing, all comparisons can use **squared** distances.

## How it works
Presort the points by `x` and (recursively, by merging) by `y`.
1. **Divide** with a vertical line `ℓ` at the median `x`, giving left and right halves.
2. **Conquer**: find the closest pairs `δ_L, δ_R` in each half; let `δ = min(δ_L, δ_R)`.
3. **Combine**: a closer pair must straddle `ℓ`, with both points within `δ` of it — a vertical strip. Scan the strip's points in **y order**: each point only needs to be compared with the next **7** points, because a `δ × 2δ` rectangle can hold at most 8 points that are pairwise at least `δ` apart (packing argument).

```mermaid
flowchart TB
  P["points sorted by x"] --> L["left half → δ_L"]
  P --> R["right half → δ_R"]
  L & R --> D["δ = min(δ_L, δ_R)"]
  D --> S["strip |x − ℓ| < δ, sorted by y"]
  S --> C["compare each point with ≤ 7 successors"]
```
Recurrence `T(n) = 2T(n/2) + O(n) = O(n lg n)` (the y-order is maintained by *merging*, as in [merge sort](#/merge_sort)).

### Pseudocode
The book-style version passes the same point set sorted two ways, $X$ (by $x$) and $Y$ (by $y$), and **splits** $Y$ in linear time; the variant used here **merges** the halves' $y$-lists on the way up. Both give a linear combine step.

```text
CLOSEST(X):                          // X = the points sorted by x; returns (δ, pair, Y)
    if |X| ≤ 3: brute-force all pairs; Y = X sorted by y; return
    m = ⌊|X|/2⌋;  ℓ = X[m].x
    (δL, pairL, YL) = CLOSEST(X[0 .. m−1])
    (δR, pairR, YR) = CLOSEST(X[m .. |X|−1])
    (δ, best) = the smaller of (δL, pairL), (δR, pairR)
    Y = MERGE(YL, YR) by y           // linear, as in merge sort
    S = [p in Y with |p.x − ℓ| < δ]  // the strip, still sorted by y
    for i = 0 to |S| − 1:
        for j = i+1 while j < |S| and S[j].y − S[i].y < δ:   // at most 7 values of j
            if d(S[i], S[j]) < δ: δ = d(S[i], S[j]); best = (S[i], S[j])
    return (δ, best, Y)
```

## Correctness
* **Divide/conquer.** Every pair lies entirely left, entirely right, or straddles the split (the split is by position in $X$, so points with $x = \ell$ may be on either side; that is fine).
* **Strip.** If a straddling pair $(p, q)$ has $d(p,q) < \delta$, then $|p.x - \ell| \le |p.x - q.x| < \delta$ and likewise for $q$, so both are in the strip $S$, and $|p.y - q.y| < \delta$.
* **Packing lemma.** Fix a strip point $p$ and consider the $\delta \times 2\delta$ rectangle $[\ell-\delta, \ell+\delta] \times [p.y, p.y+\delta]$. Its left $\delta\times\delta$ half contains only left-side points, which are pairwise $\ge \delta$ apart. Cut that square into four $\tfrac{\delta}{2}\times\tfrac{\delta}{2}$ squares; each has diameter $\delta/\sqrt2 < \delta$, so holds at most one point. Hence $\le 4$ points per half, $\le 8$ in the rectangle including $p$. Every $q$ above $p$ in $S$ with $q.y - p.y < \delta$ lies in this rectangle, so it is among the next **7** points of $S$ in $y$ order. (Sharper counting lowers 7, but any constant suffices.)

## Worked example
$Q = \{(0,0),(1,7),(3,3),(4,9),(6,4),(7,0),(8,8),(10,5)\}$, already sorted by $x$. Split after 4 points: $\ell = 6$ (the $x$ of the first right point).

```text
left  {(0,0),(1,7),(3,3),(4,9)}  : best (1,7)-(4,9), d² = 9+4  = 13
right {(6,4),(7,0),(8,8),(10,5)} : best (8,8)-(10,5), d² = 4+9 = 13
δ² = 13, δ ≈ 3.606
strip |x − 6| < 3.606  →  x ∈ (2.39, 9.61): (3,3),(4,9),(6,4),(7,0),(8,8)
sorted by y: (7,0) (3,3) (6,4) (8,8) (4,9)
(7,0)-(3,3): d² = 16+9 = 25        next (6,4): dy = 4, 16 ≥ 13 → stop
(3,3)-(6,4): d² = 9+1  = 10 < 13   → δ² = 10
              next (8,8): dy = 5, 25 ≥ 10 → stop
(6,4)-(8,8): dy = 4, 16 ≥ 10 → stop immediately
(8,8)-(4,9): d² = 16+1 = 17, not better
answer (3,3)-(6,4), distance √10 ≈ 3.162
```
Brute force over all 28 pairs gives the same pair. Note the winning pair straddles $\ell$ — the reason the combine step exists.

## Complexity
`Θ(n lg n)` time, `Θ(n)` space.

**Derivation.** Presorting by $x$: $O(n \lg n)$. Each call does linear work besides the recursion (merge or split of $Y$, building $S$, $\le 7|S|$ distance checks), so
$$T(n) = 2T(n/2) + \Theta(n) \;\Rightarrow\; T(n) = \Theta(n \lg n)$$
by case 2 of the [master theorem](#/master_theorem) (recursion tree: $\lg n$ levels of $\Theta(n)$ work). If instead each call **re-sorted** its strip by $y$, the recurrence would be $T(n) = 2T(n/2) + \Theta(n \lg n) = \Theta(n \lg^2 n)$.

**Lower bound (companion material).** Deciding whether some distance is $0$ solves *element uniqueness*, which needs $\Omega(n \lg n)$ comparisons in the algebraic decision-tree model; so the algorithm is optimal there.

## When to use it
Collision detection, clustering seeds, air-traffic conflict alerts, nearest-neighbour preprocessing. Randomised grid-based algorithms achieve expected `O(n)`.

## In this implementation
Squared integer distances avoid square roots; ties and duplicate points work (distance 0). 300 random inputs on a 51×51 grid (many ties) are compared with brute force. The Python `closest_pair` returns `(squared distance, a, b)` (or `None` for fewer than 2 points), uses brute force for $\le 3$ points, merges the halves' $y$-lists (ties broken by $x$), keeps strip points with $(x-\ell)^2 < \delta^2$, and stops the inner loop as soon as $(\Delta y)^2 \ge \delta^2$ for the current best $\delta$ — the same as "at most 7 successors", without counting.

## Exam traps
* The strip has width $2\delta$ (from $\ell-\delta$ to $\ell+\delta$), not $\delta$.
* The strip can hold **all** $n$ points; what is constant is the number of $y$-successors checked per point, not the strip size. Comparing all strip pairs would be $\Theta(n^2)$.
* Sorting by $y$ inside every call costs an extra $\lg n$ factor; presort once and split/merge.
* Compare **squared** distances to stay exact with integer coordinates.
* Duplicates: distance $0$ must be reported. If two equal points are split between the halves, both have $x = \ell$, lie in the strip, and are compared because $\Delta y = 0 < \delta$.

## Practice problems
1. One-dimensional analogue: find the closest pair among $9, 2, 14, 5, 11$ in $O(n \lg n)$.
   **Solution.** Sort: $2, 5, 9, 11, 14$. In 1-D the closest pair is adjacent after sorting (any point between two others is closer to each). Gaps: $3, 4, 2, 3$, so the answer is $(9, 11)$ with distance $2$.
2. Write and solve the recurrence when the strip is sorted by $y$ with a comparison sort in each call.
   **Solution.** $T(n) = 2T(n/2) + cn\lg n$. Level $i$ of the recursion tree costs $cn\lg(n/2^i) = cn(\lg n - i)$; summing over $i = 0..\lg n - 1$ gives $cn \cdot \tfrac{\lg n(\lg n+1)}{2} = \Theta(n\lg^2 n)$.
3. Give an input of $n$ points where every point lies in the strip of the top-level call.
   **Solution.** Put the points on two vertical lines one unit apart: $(0, 0), (1, 10), (0, 20), (1, 30), \dots$ alternating $x \in \{0, 1\}$. The split line is at $x = 0$ or $1$, every point is within distance $1$ of it, while $\delta \ge 10$. All $n$ points are in the strip, but each still has at most 7 successors within $\delta$ in $y$ — in fact at most one here.
4. In the worked example, why is $(8,8)$–$(4,9)$ compared even though they are on opposite ends of the strip in $x$?
   **Solution.** The scan uses $y$-order only: $(4,9)$ directly follows $(8,8)$ and $(\Delta y)^2 = 1 < \delta^2 = 10$, so the pair is inside the $y$-window; its distance $\sqrt{17}$ is then rejected. The $x$-coordinate matters only for strip membership.
