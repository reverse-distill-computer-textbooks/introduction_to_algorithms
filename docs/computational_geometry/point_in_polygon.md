# Point in Polygon

## What it is
Given a simple polygon (not necessarily convex) and a query point `p`, decide whether `p` is **inside**, **on the boundary**, or **outside**. Chapter 33 builds the toolbox — cross products, orientation tests, [segment intersection](#/segment_intersection) — and its exercises ask for exactly this application (the other standard exercise is the polygon's area via the shoelace formula).

**Definitions.** A *polygon* is a closed chain of vertices $v_0, v_1, \dots, v_{n-1}$ with edges $\overline{v_i v_{i+1}}$ (indices mod $n$). It is **simple** if non-adjacent edges do not meet and adjacent edges meet only at their shared vertex. By the *Jordan curve theorem* the boundary of a simple polygon splits the rest of the plane into a bounded **interior** and an unbounded **exterior**. The vertex order is **counter-clockwise** (CCW) if the interior is on the left of every directed edge.

## How it works
* **Ray casting / even–odd rule.** Shoot a horizontal ray from `p` to the right and count how many polygon edges it crosses. An odd count means inside. An edge is counted when its endpoints lie on different sides of the line `y = p.y` (using a half-open test `a.y > p.y` to avoid double-counting vertices on the ray), and the crossing is to the right of `p` — decided exactly by the sign of a **cross product**, with no division.
* **Winding number.** Walk around the polygon and add `+1` for an upward edge with `p` on its left, `−1` for a downward edge with `p` on its right. A non-zero total means inside. For simple polygons both rules agree; for self-intersecting polygons they differ.
* **Boundary** is detected first by testing whether `p` is collinear with an edge and within its bounding box.
* **Area** by the shoelace formula `½ Σ (xᵢ yᵢ₊₁ − xᵢ₊₁ yᵢ)` (positive for counter-clockwise order).

```mermaid
flowchart LR
  P(("p")) -- "ray →" --> E1["edge 1 ✓"] --> E2["edge 2 ✓"] --> E3["edge 3 ✓"]
  note["3 crossings (odd) ⇒ inside"] -.-> P
```

### Pseudocode

```text
LOCATE-EVEN-ODD(v[0..n−1], p):
    inside = FALSE
    for i = 0 to n−1:
        a = v[i];  b = v[(i+1) mod n]
        if (b − a) × (p − a) = 0 and p is in the bounding box of a, b:
            return BOUNDARY
        if (a.y > p.y) ≠ (b.y > p.y):          // edge straddles the line y = p.y (half-open)
            left = (b − a) × (p − a) > 0       // p is left of the directed edge a → b
            if left = (b.y > a.y):             // ⇔ the crossing is to the right of p
                inside = not inside
    return INSIDE if inside else OUTSIDE

WINDING(v[0..n−1], p):                         // after the same boundary check
    w = 0
    for each edge a → b:
        if a.y ≤ p.y < b.y and (b − a) × (p − a) > 0: w = w + 1   // upward, p on the left
        if b.y ≤ p.y < a.y and (b − a) × (p − a) < 0: w = w − 1   // downward, p on the right
    return INSIDE if w ≠ 0 else OUTSIDE
```

**Why "left = upward" means "crossing to the right of $p$".** For an upward edge, the points of the line $y = p.y$ to the left of the edge are exactly those with $x$ smaller than the crossing point's; so $p$ is left of the edge iff the crossing lies to $p$'s right. For a downward edge the sides swap.

## Correctness
* **Parity.** Follow the ray from $p$ to infinity, where it is outside. Each proper crossing of the boundary toggles inside/outside, so $p$ is inside iff the number of crossings is odd.
* **Degeneracies.** The half-open rule treats a vertex exactly on the ray as lying *above* it if its $y$ is greater, else *below*. Then a horizontal edge never straddles (never counted); a vertex where the boundary passes through the ray is counted once; a vertex where the boundary only touches the ray (local max or min) is counted $0$ or $2$ times — parity is right in every case.
* **Winding number** $w(p)$ is the number of times the boundary winds counter-clockwise around $p$; counting signed crossings of the rightward ray computes it. For a simple polygon $w \in \{0, \pm1\}$, so "non-zero" and "odd" agree.
* **Shoelace formula.** The polygon's signed area is the sum of the signed areas of triangles $O v_i v_{i+1}$ for any origin $O$; with $O = (0,0)$ each is $\tfrac12 (x_i y_{i+1} - x_{i+1} y_i)$, a cross product. Parts outside the polygon cancel because they are covered once positively and once negatively. The sign gives the orientation: positive iff CCW.

## Worked example
Concave "notched" polygon, CCW: $(0,0), (8,0), (8,6), (4,2), (0,6)$.

**Area.** Terms $x_i y_{i+1} - x_{i+1} y_i$: $0,\ 48,\ -8,\ 24,\ 0$; sum $64$, area $32$. Check: the $8 \times 6$ rectangle ($48$) minus the notch triangle $(8,6),(4,2),(0,6)$ (base 8, height 4, area $16$) is $32$. Positive, so the order is CCW.

**Query $p = (2,2)$ — the ray passes through the vertex $(4,2)$.**

```text
edge (0,0)→(8,0): both y ≤ 2, no straddle
edge (8,0)→(8,6): straddles; upward; cross = 36 > 0 (p left)  → crossing at x = 8, counted
edge (8,6)→(4,2): straddles (6 > 2, 2 ≯ 2); downward; cross = −8 → counted (x = 4)
edge (4,2)→(0,6): straddles (2 ≯ 2, 6 > 2); upward; cross = 8 > 0 → counted (x = 4)
edge (0,6)→(0,0): straddles; downward; cross = 12 > 0 → crossing at x = 0 is LEFT of p
count = 3 (odd) → INSIDE
```
The ray only touches the notch's bottom vertex, which is counted twice — parity unchanged. Winding: $+1$ (right edge) $-1$ (notch right side) $+1$ (notch left side) $= 1$, inside.

**Query $p = (4,4)$ (inside the notch):** counted crossings at $x = 8$ and $x = 6$ only; count $2$ → outside; winding $+1 - 1 = 0$.

## Complexity
`O(n)` per query, `O(1)` extra space. For many queries on the same polygon, preprocess with a trapezoid or slab decomposition for `O(lg n)` queries.

**Convex polygons (companion material).** For a convex polygon in CCW order, the rays from $v_0$ through the other vertices cut it into a fan of triangles. Binary-search the fan by orientation tests against $v_0 v_i$ to find the wedge containing $p$, then do one orientation test against the opposite edge: $O(\lg n)$ per query with no preprocessing.

## When to use it
Hit-testing in graphics and GIS, point-location in maps, collision detection, and as a building block for polygon clipping.

## In this implementation
All arithmetic is exact (`i64`). Tests compare both rules with direct tests for random rectangles in both orientations (including boundary points), check that they agree on 100 random star-shaped polygons, and cover a concave notch. The Python module returns a `Where` enum (`INSIDE`, `BOUNDARY`, `OUTSIDE`) from `locate_even_odd` and `locate_winding`, and `area2` returns **twice** the signed area so it stays an integer.

## Exam traps
* Test the **boundary first**; otherwise points on edges get arbitrary answers.
* Without the half-open rule a ray through a vertex is counted twice (or zero times) when it should be once, flipping the answer.
* Self-intersecting polygons: even–odd and non-zero winding differ. For the five-pointed star $(0,3),(6,3),(1,0),(3,5),(5,0)$ the centre $(3,2)$ has 2 crossings (even–odd: outside) but winding number $-2$ (non-zero: inside).
* Shoelace gives a **signed** area: negative for clockwise input; take the absolute value for area, keep the sign for orientation.
* Computing the crossing's $x$ with a division introduces rounding; the cross-product side test is exact.

## Practice problems
1. Find the area and orientation of $(1,0), (4,1), (3,4), (0,3)$.
   **Solution.** Terms: $1\cdot1 - 4\cdot0 = 1$, $4\cdot4 - 3\cdot1 = 13$, $3\cdot3 - 0\cdot4 = 9$, $0\cdot0 - 1\cdot3 = -3$. Sum $20$: area $10$, positive, so CCW.
2. Triangle $(0,0), (4,0), (2,4)$ and $p = (-1,4)$: the ray $y = 4$ passes through the apex. What does the even–odd rule return?
   **Solution.** Edge $(4,0)\to(2,4)$: is $0 > 4$? no; is $4 > 4$? no — no straddle. Edge $(2,4)\to(0,0)$: likewise no straddle. Edge $(0,0)\to(4,0)$: no. Count $0$: **outside**, correct, since the ray only touches the apex.
3. For the same triangle, classify $(1,2)$ and $(1,1)$.
   **Solution.** $(1,2)$ is on edge $(2,4)\to(0,0)$ (the line $y = 2x$, inside the box): **boundary**. For $(1,1)$ only the edge $(4,0)\to(2,4)$ straddles $y=1$ to the right: $(b-a)\times(p-a) = (-2,4)\times(-3,1) = -2 + 12 = 10 > 0$ and the edge is upward, so it counts; edge $(2,4)\to(0,0)$ crosses at $x = 0.5$, left of $p$. Count $1$: **inside**.
4. Show that reversing the vertex order negates the winding number but does not change the even–odd answer.
   **Solution.** Reversal turns every upward edge into a downward one and swaps the sides, so each $+1$ becomes $-1$ and vice versa: $w \mapsto -w$. The set of edges crossing the ray to the right of $p$ is unchanged, so the parity is unchanged.
