# Convex Hull: Graham's Scan

## What it is
The **convex hull** of a point set `Q` is the smallest convex polygon containing all points — intuitively, the shape of a rubber band stretched around nails on a board. Graham's scan (1972) computes it in `O(n lg n)`.

**Definitions.** A set $C$ is **convex** if for all $a, b \in C$ the whole segment $\overline{ab}$ lies in $C$. The convex hull $\mathrm{CH}(Q)$ is the intersection of all convex sets containing $Q$; for a finite $Q$ it is a convex polygon whose vertices are points of $Q$ — the **extreme points**, those not lying in the hull of the other points. *Output:* the hull vertices in counter-clockwise (CCW) order. Points on a hull edge that are not corners are normally excluded.

## How it works
1. Let `p₀` be the lowest point (leftmost on ties); it is certainly a hull vertex.
2. Sort the remaining points by **polar angle** around `p₀` (compare two points with a cross product — no trigonometry). If several share an angle keep only the farthest.
3. Push `p₀` and the first two sorted points on a **stack**. For each further point `pᵢ`: while the angle formed by the top two stack entries and `pᵢ` does **not make a left turn**, pop; then push `pᵢ`.

At the end the stack holds the hull vertices in counter-clockwise order. Popping is justified because a non-left turn means the stack's top point lies inside the triangle (or on the edge) formed by its neighbours and `pᵢ`.

```mermaid
flowchart LR
  P0["p0 = lowest point"] --> S["sort others by angle (cross product)"]
  S --> L{"for each point p"}
  L --> T{"top-2, top, p make a left turn?"}
  T -- no --> POP["pop top"] --> T
  T -- yes --> PUSH["push p"] --> L
```

**Why a cross product can sort by angle.** Every other point $q$ satisfies $q.y > p_0.y$, or $q.y = p_0.y$ and $q.x > p_0.x$; so all polar angles lie in $[0, \pi)$. For two angles in that range, $a$ precedes $b$ exactly when $(a - p_0)\times(b - p_0) > 0$, and this comparison is transitive. (With angles spread over a full turn the same test would not be a valid ordering — the reason for choosing the lowest point.)

### Pseudocode

```text
GRAHAM-SCAN(Q):                          // |Q| ≥ 3, not all collinear
    p0 = point of Q with minimum y, leftmost among ties
    ⟨p1, ..., pm⟩ = the other points sorted by polar angle around p0;
                     for equal angles keep only the point farthest from p0
    S = empty stack
    PUSH(S, p0); PUSH(S, p1); PUSH(S, p2)
    for i = 3 to m:
        while (NEXT-TO-TOP(S) → TOP(S) → pi) is not a left turn:   // cross ≤ 0
            POP(S)
        PUSH(S, pi)
    return S                             // bottom → top = hull in CCW order
```

## Correctness
**Loop invariant.** At the start of iteration $i$, stack $S$ holds exactly the vertices of $\mathrm{CH}(\{p_0, p_1, \dots, p_{i-1}\})$, in CCW order from bottom to top.

* **Initialization** ($i = 3$): $p_0, p_1, p_2$ have distinct angles, so they form a non-degenerate triangle listed CCW — its own hull.
* **Maintenance.** $p_i$ has a larger angle than every earlier point, so it lies outside $\mathrm{CH}(\{p_0..p_{i-1}\})$ and is a vertex of the new hull, adjacent to $p_0$. Let $p_j$ be the top and $p_k$ the entry below it. If $p_k \to p_j \to p_i$ is not a left turn, $p_j$ lies in the triangle $p_0 p_k p_i$ (or on its edge $\overline{p_k p_i}$), so it is not a vertex of the new hull: popping it is safe. Popping stops at the first left turn; then every consecutive triple of $S$ plus $p_i$ turns left and the polygon is convex, contains all of $p_0..p_i$, and thus is the new hull. Pushing $p_i$ re-establishes the invariant for $i+1$.
* **Termination** ($i = m+1$): $S$ is the hull of $p_0..p_m$; the points removed as "same angle, closer" lie on a segment from $p_0$ to a kept point, so they are inside the hull too. Hence $S = \mathrm{CH}(Q)$.

## Worked example
$Q = \{(2,0),(6,1),(7,4),(4,3),(5,6),(2,5),(0,3),(3,2),(4,5)\}$, $n = 9$. Lowest point $p_0 = (2,0)$.

Angles (shown in degrees only for the reader; the code compares cross products): $(6,1)$ 14.0°, $(7,4)$ 38.7°, $(4,3)$ 56.3°, $(3,2)$ and $(5,6)$ both 63.4° (since $(1,2)\times(3,6) = 0$) → keep the farther $(5,6)$, $(4,5)$ 68.2°, $(2,5)$ 90°, $(0,3)$ 123.7°.

```text
push (2,0), (6,1), (7,4)                       [check: cross((2,0),(6,1),(7,4)) = 11 > 0]
(4,3): cross((6,1),(7,4),(4,3)) =  8 > 0  push  S = (2,0) (6,1) (7,4) (4,3)
(5,6): cross((7,4),(4,3),(5,6)) = −8      pop (4,3)
       cross((6,1),(7,4),(5,6)) =  8 > 0  push  S = (2,0) (6,1) (7,4) (5,6)
(4,5): cross((7,4),(5,6),(4,5)) =  4 > 0  push  S = … (5,6) (4,5)
(2,5): cross((5,6),(4,5),(2,5)) = −2      pop (4,5)
       cross((7,4),(5,6),(2,5)) =  8 > 0  push  S = … (5,6) (2,5)
(0,3): cross((5,6),(2,5),(0,3)) =  4 > 0  push
hull (CCW): (2,0) (6,1) (7,4) (5,6) (2,5) (0,3)
```
Check: the shoelace sum over the hull is $54$, so its area is $27$, and every input point passes the "left of every hull edge (or on it)" test. Stack operations: 8 pushes, 2 pops.

## Complexity
`O(n lg n)`: dominated by sorting; the scan is `O(n)` because every point is pushed once and popped at most once (an [amortised](#/multipop_stack) argument).

Precisely: finding $p_0$ is $\Theta(n)$; sorting is $O(n \lg n)$ comparisons, each an $O(1)$ cross product; removing equal angles is $O(n)$. In the loop, each $p_i$ is pushed once; each pop removes a previously pushed point, so total pops $\le m - 2$, and the `while` tests number at most pushes + pops. Total $\Theta(n \lg n)$ time, $\Theta(n)$ space.

**Lower bound (companion material).** Sorting reduces to convex hull: map numbers $x_1..x_n$ to points $(x_i, x_i^2)$ on a parabola. All are hull vertices, and walking the CCW hull from the leftmost point lists the $x_i$ in increasing order. So any hull algorithm that outputs vertices in order needs $\Omega(n \lg n)$ comparisons in the comparison/algebraic decision-tree model.

## When to use it
Computer graphics (bounding shapes, collision hulls), pattern recognition, GIS, finding the diameter of a point set (rotating calipers on the hull), and as a preprocessing step in many geometry algorithms. For small hulls [Jarvis march](#/jarvis_march) can be faster.

**Variant (companion material): Andrew's monotone chain.** Sort by $(x, y)$ instead of by angle, then build the lower hull left-to-right and the upper hull right-to-left with the same "pop while not a left turn" rule. Same $O(n \lg n)$ bound, and it avoids the angular comparator.

## In this implementation
Integer coordinates, exact orientation tests; collinear boundary points are removed. Tests check strict convexity, that all input points lie inside, and degenerate inputs (empty, duplicate, collinear). The Python `graham_scan` first removes duplicate points, returns the (sorted) points unchanged when fewer than 3 distinct points remain, sorts with a comparator (`cmp_to_key`) that orders by cross product and then by distance, keeps the farthest point of each equal-angle run, and pops while the cross product is `≤ 0`. For an all-collinear input it returns the two extreme points.

## Exam traps
* The pivot must be an extreme point (lowest, leftmost on ties) so that angles fall in $[0,\pi)$ and the cross-product comparator is a valid order.
* "Pop while **not** a left turn": using `< 0` instead of `≤ 0` keeps collinear boundary points and can leave duplicates on the stack.
* The scan is linear only in the **amortized** sense; one iteration can pop $\Theta(n)$ points.
* The $\Theta(n \lg n)$ cost comes from sorting; the hull size $h$ does not help Graham's scan (contrast Jarvis's $O(nh)$).
* Equal-angle points: keep the farthest; keeping a nearer one gives a wrong (non-convex or non-maximal) result.

## Practice problems
1. Around $p_0 = (0,0)$ sort $(3,1), (1,1), (-1,2), (0,5), (2,2)$ by polar angle using cross products only, then finish the scan.
   **Solution.** $(3,1)\times(1,1) = 2 > 0$, so $(3,1)$ comes first; $(1,1)\times(2,2) = 0$ (same ray, keep the farther $(2,2)$); $(2,2)\times(0,5) = 10 > 0$; $(0,5)\times(-1,2) = 5 > 0$. Order: $(3,1), (2,2), (0,5), (-1,2)$. Scan: push $(0,0),(3,1),(2,2)$; for $(0,5)$, $\mathrm{cross}((3,1),(2,2),(0,5)) = (-1,1)\times(-3,4) = -1$, pop $(2,2)$, push $(0,5)$; for $(-1,2)$, $(-3,4)\times(-4,1) = 13 > 0$, push. Hull: $(0,0),(3,1),(0,5),(-1,2)$.
2. Prove that GRAHAM-SCAN performs at most $2m - 1$ pushes and pops in total, where $m+1$ points remain after removing equal angles.
   **Solution.** Every point $p_0..p_m$ is pushed exactly once: $m+1$ pushes. A popped point is never pushed again, so pops $=$ pushes $-$ final stack size. The final stack is the hull of a non-collinear set, which has at least 3 vertices, so pops $\le m-2$ and the total is $\le 2m-1$. (In the worked example $m = 7$: 8 pushes, 2 pops, 6 hull vertices.)
3. Use a convex hull algorithm to sort $3, -1, 4, 0, 2$.
   **Solution.** Map to $(3,9), (-1,1), (4,16), (0,0), (2,4)$. Graham's scan returns $(0,0), (2,4), (3,9), (4,16), (-1,1)$ (CCW from the lowest point). Start the cycle at the leftmost vertex $(-1,1)$: $-1, 0, 2, 3, 4$.
4. What goes wrong if the pivot is the point with the smallest $x$ instead of the smallest $y$?
   **Solution.** Nothing essential if ties are broken by lowest $y$: angles then lie in $(-\pi/2, \pi/2]$, still a half-turn, so the cross-product comparator works and the leftmost point is extreme. What fails is an *interior* or arbitrary pivot: angles span a full turn, "earlier by cross product" is no longer transitive, and the pivot might not be on the hull.
