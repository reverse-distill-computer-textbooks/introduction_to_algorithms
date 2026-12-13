# Line-Segment Properties & Intersection

## What it is
**Computational geometry** studies algorithms for geometric objects. (Chapter 33 appears in the first three editions; the 4th edition removed it as rarely taught.) All its primitives rest on the **cross product**, which can be evaluated with additions and multiplications only — no division, no angles, no floating-point error if the coordinates are integers.

**Definitions.** A *convex combination* of points $p_1, p_2$ is $p = \alpha p_1 + (1-\alpha) p_2$ with $0 \le \alpha \le 1$. The **segment** $\overline{p_1 p_2}$ is the set of all such points; $p_1, p_2$ are its *endpoints*. A **directed segment** $\overrightarrow{p_1 p_2}$ also fixes $p_1$ as its start. Three questions are answered in $O(1)$ time:

1. Given $\overrightarrow{p_0 p_1}$ and $\overrightarrow{p_0 p_2}$, is the first **clockwise** from the second (with respect to the shared start $p_0$)?
2. Walking $p_0 \to p_1 \to p_2$, do we **turn left or right** at $p_1$?
3. Do the closed segments $\overline{p_1 p_2}$ and $\overline{p_3 p_4}$ **intersect** (share at least one point)?

## How it works
For points `p₀, p₁, p₂`, the cross product `(p₁ − p₀) × (p₂ − p₀) = (x₁−x₀)(y₂−y₀) − (x₂−x₀)(y₁−y₀)` is
* `> 0` when `p₀p₂` is counter-clockwise from `p₀p₁` (a **left turn** at `p₁` going `p₀→p₁→p₂`),
* `< 0` for a right turn, and `0` when the three points are collinear.

**Why the sign means that.** For vectors $a, b$,
$$a \times b = \det\begin{pmatrix} a_x & b_x \\ a_y & b_y \end{pmatrix} = a_x b_y - b_x a_y = |a|\,|b|\sin\theta ,$$
where $\theta$ is the signed angle from $a$ to $b$ (counter-clockwise positive). So $a \times b > 0$ exactly when $b$ is reached from $a$ by a counter-clockwise rotation of less than $180°$. The magnitude $|a \times b|$ is the area of the parallelogram spanned by $a, b$, i.e. **twice the area of triangle** $p_0p_1p_2$. Question 2 reduces to question 1: the turn at $p_1$ is left iff $\overrightarrow{p_0 p_2}$ is counter-clockwise from $\overrightarrow{p_0 p_1}$. Note the cross product is antisymmetric, $a \times b = -(b \times a)$.

**SEGMENTS-INTERSECT.** Segments `p₁p₂` and `p₃p₄` intersect iff
1. each segment **straddles** the line containing the other (the two cross products with respect to that line have opposite signs), or
2. an endpoint of one lies **on** the other (a zero cross product plus a bounding-box test, `ON-SEGMENT`).

```mermaid
flowchart TB
  S["p1p2 and p3p4"] --> D["d1 = dir(p3,p4,p1), d2 = dir(p3,p4,p2), d3, d4"]
  D --> A{"d1·d2 < 0 and d3·d4 < 0 ?"}
  A -- yes --> Y(["intersect"])
  A -- no --> B{"some dᵢ = 0 and that endpoint on the other segment ?"}
  B -- yes --> Y
  B -- no --> N(["disjoint"])
```

### Pseudocode

```text
DIRECTION(pi, pj, pk):              // which side of the line through pi, pj is pk on?
    return (pk − pi) × (pj − pi)    // only the SIGN is used; 0 means collinear

ON-SEGMENT(pi, pj, pk):             // precondition: pk is collinear with pi and pj
    return min(xi,xj) ≤ xk ≤ max(xi,xj)  and  min(yi,yj) ≤ yk ≤ max(yi,yj)

SEGMENTS-INTERSECT(p1, p2, p3, p4):
    d1 = DIRECTION(p3, p4, p1);   d2 = DIRECTION(p3, p4, p2)
    d3 = DIRECTION(p1, p2, p3);   d4 = DIRECTION(p1, p2, p4)
    if (d1 > 0 and d2 < 0 or d1 < 0 and d2 > 0) and
       (d3 > 0 and d4 < 0 or d3 < 0 and d4 > 0):
        return TRUE                                   // proper crossing
    if d1 = 0 and ON-SEGMENT(p3, p4, p1): return TRUE // p1 lies on p3p4
    if d2 = 0 and ON-SEGMENT(p3, p4, p2): return TRUE
    if d3 = 0 and ON-SEGMENT(p1, p2, p3): return TRUE
    if d4 = 0 and ON-SEGMENT(p1, p2, p4): return TRUE
    return FALSE
```

Writing the sign tests as comparisons instead of `d1·d2 < 0` avoids overflow of the product.

**Finding the intersection point (companion material).** Cross products are linear, so along $p(t) = p_1 + t(p_2 - p_1)$ the value $d(t) = (p(t) - p_3)\times(p_4 - p_3)$ equals $(1-t)d_1 + t\,d_2$. It vanishes at
$$t^* = \frac{d_1}{d_1 - d_2}, \qquad 0 < t^* < 1 \text{ in the proper case,}$$
an exact rational if coordinates are integers. Only this last step needs a division.

## Correctness
* **Proper case ⇒ intersect.** $d_1, d_2$ of strictly opposite signs put $p_1, p_2$ strictly on opposite sides of the line $L_{34}$ through $p_3,p_4$, so $\overline{p_1p_2}$ meets $L_{34}$ in exactly one point; in particular the lines are not parallel and meet in a single point $x$. Likewise $\overline{p_3p_4}$ meets $L_{12}$, necessarily also at $x$. So $x$ is on both segments.
* **Intersect with all $d_i \ne 0$ ⇒ proper case.** The common point is then interior to both segments, and each segment passes from one side of the other's line to the other side.
* **Some $d_i = 0$.** That endpoint lies on the other segment's *line*; for a collinear point, lying inside the bounding box is equivalent to lying on the segment. If neither a proper crossing nor such a touching endpoint exists, the segments are disjoint (parallel, collinear-but-separate, or "almost T").

## Worked example
**Example 1 — proper crossing.** $p_1=(1,1), p_2=(7,5), p_3=(1,6), p_4=(6,0)$. With $a \times b = a_x b_y - b_x a_y$:

```text
d1 = (p1−p3)×(p4−p3) = (0,−5)×(5,−6) = 0·(−6) − 5·(−5) =  25
d2 = (p2−p3)×(p4−p3) = (6,−1)×(5,−6) = 6·(−6) − 5·(−1) = −31
d3 = (p3−p1)×(p2−p1) = (0, 5)×(6, 4) = 0·4    − 6·5    = −30
d4 = (p4−p1)×(p2−p1) = (5,−1)×(6, 4) = 5·4    − 6·(−1) =  26
```
$d_1, d_2$ differ in sign and so do $d_3, d_4$ ⇒ **intersect**. The point: $t^* = 25/(25+31) = 25/56$, so $x = (1,1) + \tfrac{25}{56}(6,4) = (103/28,\ 39/14) \approx (3.68, 2.79)$.

**Example 2 — overlapping boxes, no intersection.** $\overline{(0,0)(4,4)}$ and $\overline{(3,0)(5,2)}$: the bounding boxes $[0,4]\times[0,4]$ and $[3,5]\times[0,2]$ overlap, yet $d_1 = d_2 = -6$ (same sign, both endpoints of the first segment on one side of the second's line). No $d_i$ is zero ⇒ **disjoint** (the segments are parallel, slope 1).

**Example 3 — touching.** $\overline{(0,0)(6,0)}$ and $\overline{(3,0)(3,5)}$: $d_1=-15, d_2=15$ but $d_3 = 0$; $(3,0)$ is in the box of $\overline{(0,0)(6,0)}$ ⇒ **intersect** (a T-junction).

## Complexity
O(1) arithmetic operations. Testing all pairs of `n` segments takes `Θ(n²)`; the [sweep-line algorithm](#/any_segments_intersect) decides *whether any pair intersects* in `O(n lg n)`.

**Bit length.** If every coordinate is a $b$-bit signed integer, differences need $b+1$ bits, each product $2b+1$ and the difference of two products $2b+2$ (all signed). So 32-bit coordinates need a 66-bit cross product in the worst case (hence `i128` in some files), while $|x|,|y| < 2^{30}$ is safe in 64 bits.

## When to use it
Collision detection, map overlay in GIS, CAD, graphics clipping, robot motion planning, point-in-polygon tests.

## In this implementation
Integer coordinates with `i64` cross products. Tests compare against an independent exact rational solver on 5000 random segment pairs on a 7×7 grid, which exercises every degenerate case (touching, collinear, parallel). The Python file exposes `cross`, `direction`, `on_segment` and `segments_intersect` on integer tuples; segments are **closed**, so sharing a single endpoint counts as intersecting.

## Exam traps
* **Box test alone is not enough.** `ON-SEGMENT` is only valid after a zero cross product: $(3,0)$ lies in the box of $\overline{(0,0)(4,4)}$ but not on it.
* **Collinear segments** give $d_1=d_2=d_3=d_4=0$; they intersect iff some endpoint lies in the other's box (overlap), not automatically.
* **Sign conventions.** `DIRECTION(pᵢ,pⱼ,pₖ)` $=(p_k-p_i)\times(p_j-p_i)$ is the *negative* of the left-turn test $(p_j-p_i)\times(p_k-p_i)$. Within one test only relative signs matter, but mixing conventions across a program flips "left" and "right".
* **Slopes and `atan2`** fail on vertical lines and round badly; the cross product never divides.
* "Straddles" must be **strict**: a zero means an endpoint is on the line, which is handled by the second phase.

## Practice problems
1. Does the path $(2,1) \to (5,2) \to (6,4)$ turn left or right at $(5,2)$?
   **Solution.** $(p_1-p_0)\times(p_2-p_0) = (3,1)\times(4,3) = 3\cdot3 - 4\cdot1 = 5 > 0$: a left turn.
2. Do $\overline{(0,0)(4,2)}$ and $\overline{(2,1)(8,4)}$ intersect?
   **Solution.** All four points are on the line $y = x/2$, so $d_1=\dots=d_4=0$. $p_1=(0,0)$ is outside the box $[2,8]\times[1,4]$, but $p_2=(4,2)$ is inside it, so `ON-SEGMENT` succeeds: they **overlap** on $\overline{(2,1)(4,2)}$.
3. Give the area of the triangle $(1,1), (7,5), (1,6)$ using one cross product.
   **Solution.** $(6,4)\times(0,5) = 30 - 0 = 30$, so the area is $30/2 = 15$. (Positive: the vertices are listed counter-clockwise.)
4. Show that two segments can have $d_1 d_2 < 0$ and still be disjoint.
   **Solution.** Take $p_1=(0,0), p_2=(0,4)$ and $p_3=(1,2), p_4=(5,2)$. The endpoints $p_1, p_2$ lie on opposite sides of the line $y=2$, so $d_1 d_2 < 0$; but $p_3, p_4$ both lie to the right of the line $x=0$, so $d_3 d_4 > 0$ and no $d_i$ is zero. The segments are disjoint: straddling must hold **both ways**.
5. Coordinates are 32-bit signed integers. Can the cross product overflow a signed 64-bit integer?
   **Solution.** Yes. Differences reach almost $2^{32}$, each product almost $2^{64}$, and the difference of two products almost $2^{65}$, far beyond the 64-bit maximum $2^{63}-1$. Use 128-bit arithmetic, or keep $|x|,|y| < 2^{30}$: then differences are below $2^{31}$, products below $2^{62}$ and their difference below $2^{63}$.
