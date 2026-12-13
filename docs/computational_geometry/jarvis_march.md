# Convex Hull: Jarvis's March

## What it is
**Jarvis's march** (1973), also called *gift wrapping*, computes the convex hull the way you would wrap a present: start at a vertex known to be on the hull and repeatedly find the next one by rotating a ray around the current vertex until it touches a point.

Problem and output are the same as for [Graham's scan](#/convex_hull_graham): the vertices of $\mathrm{CH}(Q)$ for $n$ points, in counter-clockwise order. What differs is the cost model: the running time depends on the **output size** $h$ (number of hull vertices), not only on $n$.

## How it works
1. Start at the lowest point `p₀` (a guaranteed hull vertex).
2. From the current vertex `pₖ`, the next vertex `pₖ₊₁` is the point with the **smallest polar angle** with respect to `pₖ` (ties: the farthest). Find it with one linear scan using cross products.
3. Repeat until returning to `p₀`.

The first half of the walk builds the *right chain* up to the highest point, the second half the *left chain* — the original pseudocode runs two such sweeps, the version here wraps all the way around in one loop.

```mermaid
flowchart LR
  p0((p0)) --> p1((p1)) --> p2((p2)) --> p3((p3)) --> p0
  note["each step: scan all n points for the extreme angle"] -.-> p1
```

**"Smallest angle" without angles.** From current vertex $c$, keep a candidate $q$. For each other point $r$: if $(q - c)\times(r - c) < 0$, then $r$ is clockwise of (to the right of) the ray $c \to q$, so $r$ replaces $q$. When the scan ends, no point is to the right of $c \to q$: the directed line $c \to q$ has all of $Q$ on its left or on it. In the two-chain formulation, the right chain measures angles from the positive $x$-axis and the left chain from the negative $x$-axis; the single-loop "nothing to the right" test does both at once.

### Pseudocode

```text
JARVIS-MARCH(Q):                         // distinct points, |Q| ≥ 3, not all collinear
    p0 = lowest point (leftmost on ties)
    hull = ⟨p0⟩;  c = p0
    repeat
        q = any point ≠ c
        for each r in Q, r ≠ c:
            t = (q − c) × (r − c)
            if t < 0 or (t = 0 and |r − c| > |q − c|):   // r more clockwise, or same ray but farther
                q = r
        if q = p0: return hull
        append q to hull;  c = q
```

## Correctness
* **Each step finds a hull edge.** After the scan, every point $r$ satisfies $(q-c)\times(r-c) \ge 0$: all of $Q$ lies in the closed half-plane left of the line $c \to q$. A line through two points of $Q$ with all of $Q$ on one side is a supporting line, so $\overline{cq}$ lies on the hull boundary; picking the **farthest** point on that ray makes $q$ a corner, not an intermediate boundary point.
* **Order and termination.** Successive edges turn left (each new edge keeps all points on its left), so the walk traces the boundary counter-clockwise, visiting each of the $h$ vertices once, and returns to $p_0$ after exactly $h$ steps.

## Worked example
Same 9 points as the Graham example: $(2,0),(6,1),(7,4),(4,3),(5,6),(2,5),(0,3),(3,2),(4,5)$.

One wrapping step in detail, from $c = (7,4)$, starting with $q = (0,3)$:

```text
r = (2,0): cross = 23  (left, keep q)
r = (2,5): cross = −12 → q = (2,5)
r = (3,2): cross = 14 ;  r = (4,3): cross = 8
r = (4,5): cross = −2  → q = (4,5)
r = (5,6): cross = −4  → q = (5,6)
r = (6,1): cross = 8          result: next vertex (5,6)
```
Full walk: $(2,0)\to(6,1)\to(7,4)\to(5,6)\to(2,5)\to(0,3)\to(2,0)$. So $h = 6$ steps × 8 candidates = 48 orientation tests — the same hull as Graham's scan (as the tests in this repo assert).

## Complexity
`O(n h)` where `h` is the number of hull vertices — **output sensitive**. Better than [Graham's scan](#/convex_hull_graham) (`O(n lg n)`) when `h < lg n`; worse when most points are on the hull (`h = n` gives `O(n²)`). Chan's algorithm combines both ideas for `O(n lg h)`, which is optimal.

Derivation: finding $p_0$ costs $\Theta(n)$; each of the $h$ wrapping steps examines all $n-1$ other points with $O(1)$ work each, so $T = \Theta(nh)$. Range: $\Theta(n)$ for a triangle hull ($h=3$), $\Theta(n^2)$ when all points are extreme. Space $O(h)$ beyond the input.

**Expected behaviour (companion material).** For $n$ points uniform in a convex polygon the expected hull size is $\Theta(\lg n)$, so Jarvis's march then runs in expected $O(n \lg n)$; for points uniform in a disk the expected hull size is $\Theta(n^{1/3})$, which is worse.

**Chan's idea (companion material).** Split the points into groups of size $m$, hull each group with Graham's scan, then gift-wrap over the group hulls, finding each next vertex by binary search on every group hull; with $m$ guessed by repeated squaring this gives $O(n \lg h)$.

## When to use it
Small hulls, streaming/pre-filtered point sets, and as the simplest convex hull to implement correctly. It generalises to 3-D (gift-wrapping on faces).

## In this implementation
Exact integer arithmetic; collinear points are skipped by taking the farthest on the same ray. Tests assert exact equality with the Graham-scan output on 300 random point sets with many collinearities. The Python `jarvis_march` removes duplicates, returns the points unchanged if fewer than 3 distinct remain, wraps in a single loop starting from the lowest-then-leftmost point, and stops when the next vertex would be the start.

## Exam traps
* $O(nh)$ is not "$O(n)$ for small inputs": it is $\Theta(n^2)$ when $h = \Theta(n)$, e.g. points on a parabola or circle.
* Jarvis beats Graham only when $h = o(\lg n)$; for $h$ around $\lg n$ they are comparable.
* Tie-break by **farthest** on collinear candidates; taking the nearest yields collinear boundary points as "vertices".
* The test must use $< 0$ (strictly to the right) for replacement; using $\le 0$ without the distance rule can loop between collinear points.

## Practice problems
1. For $n = 2^{20}$ points, about when does Jarvis's march beat Graham's scan, ignoring constants?
   **Solution.** Compare $nh$ with $n\lg n = 20n$: Jarvis wins roughly when $h < 20$.
2. Give a family of integer inputs on which Jarvis's march takes $\Theta(n^2)$ time.
   **Solution.** $(i, i^2)$ for $i = 1..n$. The parabola is strictly convex, so all $n$ points are hull vertices, $h = n$, and each step scans $n-1$ points: $\Theta(n^2)$.
3. Starting from $c = (2,0)$ in the worked example, which point is chosen first and why?
   **Solution.** $(6,1)$. For any other $r$, $(6-2, 1-0)\times(r - c) = 4(r_y) - (r_x - 2)\cdot 1 \ge 0$; e.g. $r = (7,4)$: $16 - 5 = 11 > 0$, and $r = (0,3)$: $12 + 2 = 14 > 0$. No point is to the right of $(2,0)\to(6,1)$.
4. Points $(0,0), (2,0), (4,0), (2,3)$. What does the march output if ties are broken by the **nearest** point, and what with the farthest?
   **Solution.** From $(0,0)$ the candidates $(2,0)$ and $(4,0)$ are on the same ray. Nearest: $(0,0)\to(2,0)\to(4,0)\to(2,3)$, including the non-corner $(2,0)$. Farthest: $(0,0)\to(4,0)\to(2,3)$, the true corners.
