# Computational Geometry

## Introduction
Before your game engine renders a shadow, your GIS app finds the nearest coffee shop, or a robotics planner checks whether a robot arm clips a wall, software has to answer geometric questions about points, lines, and polygons in 2D. Featured in **CLRS editions 1–3** (`Ch. 33` in 2e–3e, `Ch. 35` in 1e), Computational Geometry teaches one golden rule: **avoid fragile trigonometry (`atan2`, division slopes) whenever exact cross-products (`x1*y2 - x2*y1`) do the job cleanly without rounding bugs!**

## Learning outcomes
After working through this Part you should be able to:
- evaluate orientation tests with cross products and use them for turn direction, angular comparison, segment intersection, point location and polygon area — exactly, with integer arithmetic;
- run and justify the plane-sweep algorithm that detects a segment intersection in $O(n \lg n)$, including its event order and why only neighbours are tested;
- compute convex hulls with Graham's scan ($\Theta(n \lg n)$, stack invariant, amortized scan) and Jarvis's march ($\Theta(nh)$, output sensitive), and prove the $\Omega(n \lg n)$ lower bound by reduction from sorting;
- derive the $\Theta(n \lg n)$ closest-pair algorithm, including the strip and the packing argument;
- apply the same tools to layered structures (convex and maximal layers), non-crossing matchings and depth ordering of sticks.

## What Problem Is It Solving?
- **Exact geometric primitives without division/angles:** Decide turn direction (left/right/collinear) and whether two segments touch ([Segment Intersection](#/segment_intersection), [Point in Polygon](#/point_in_polygon)).
- **Detect intersections among $n$ segments fast:** Beat $O(n^2)$ pairwise checks using a vertical sweep line ([Any Segments Intersect](#/any_segments_intersect), [Picking Up Sticks](#/picking_up_sticks)).
- **Convex Hull & Layers:** Wrap a tight convex rubber band around $n$ points ([Graham's Scan](#/convex_hull_graham), [Jarvis's March](#/jarvis_march), [Convex Layers](#/convex_layers), [Maximal Layers](#/maximal_layers)).
- **Proximity & Planar Partitioning:** Find the two closest points in a 2D plane faster than $O(n^2)$ ([Closest Pair](#/closest_pair)) or pair red/blue points with non-crossing segments ([Ghostbusters](#/ghostbusters)).

```mermaid
flowchart LR
  P["2D Geometry Problems"] --> SW["Sweep Line\nSort by x + BST active set: O(n lg n)\n(Segments, Layers, Sticks)"]
  P --> CH{"Convex Hull\nh = hull vertices"}
  CH -->|General / Worst-case| GS["Graham Scan: O(n lg n)"]
  CH -->|Tiny output h ≪ lg n| JM["Jarvis March: O(nh)"]
  P --> DC["2D Divide & Conquer\nClosest Pair: O(n lg n)"]
```

## Algorithms & Trade-Offs

| Algorithm | Complexity | Output / Geometry Sensitivity | Key Trade-Off |
|---|---|---|---|
| **All-Pairs Check** vs. [Sweep-Line Segment Intersection](#/any_segments_intersect) | $\Theta(n^2)$ vs. **$O(n \lg n)$** | Detects *any* intersection among $n$ segments | Sweeping a vertical line $x$ from left to right only compares adjacent active segments in a balanced BST—slashing checks from $n^2/2$ to $O(n \lg n)$ (note: finding *all* $k$ intersections takes $O((n+k)\lg n)$). |
| [Graham's Scan](#/convex_hull_graham) vs. [Jarvis's March](#/jarvis_march) | $\Theta(n \lg n)$ vs. **$O(nh)$** ($h$ = hull size) | Convex hull of $n$ points | Graham's Scan sorts all points once by polar angle then sweeps linearly—always $\Theta(n \lg n)$. Jarvis's March ("gift wrapping") wins when the hull has very few points ($h = o(\lg n)$), **but** degrades to $\Theta(n^2)$ when all points lie on a circle ($h = n$)! |
| **Brute-Force Distances** vs. [Closest Pair D&C](#/closest_pair) | $\Theta(n^2)$ vs. **$O(n \lg n)$** | Minimum Euclidean distance | Splitting at median $x$ only requires checking **at most 7 neighbors** per point inside the width-$2\delta$ middle strip—proving why 2D geometry doesn't force quadratic distance checks. |
| **Ray Casting** vs. **Winding Number** ([Point in Polygon](#/point_in_polygon)) | Both $\Theta(n)$ per query | Works on non-convex polygons | Even-odd ray casting is simple to trace (`crossings % 2 == 1`) **if** horizontal/vertex edge cases are handled carefully; winding number tracks signed turns cleanly on self-overlapping shapes. |
| **Ham-Sandwich Bisection** ([Ghostbusters](#/ghostbusters)) | $O(n^2 \lg n)$ divide & conquer | Exact non-crossing pairing | Recursively finding a line splitting red and blue points evenly guarantees zero crossing segments, at higher recursive cost than arbitrary pairings. |

## Quick Rules of Thumb for CS Students
- **Use cross products, never slopes (`dy / dx`):** Cross products `(p1 - p0) × (p2 - p0)` stay 100% exact on integers (`i64` / `i128`) and never divide by zero on vertical lines!
- **Output-sensitive algorithms shine when $h$ is small:** Comparing [Graham's Scan](#/convex_hull_graham) ($O(n \lg n)$) vs. [Jarvis's March](#/jarvis_march) ($O(nh)$) is the textbook example of **input-size** vs. **output-sensitive** complexity.
- **Why the 7-neighbor packing trick works:** In [Closest Pair](#/closest_pair), you can pack only finitely many $\ge \delta$-separated points inside a $\delta \times 2\delta$ box—so scanning sorted-$y$ strip neighbors takes $O(1)$ per point, keeping the recurrence $T(n) = 2T(n/2) + O(n)$.

## 1. The one primitive: orientation
Almost every algorithm in this Part reduces to one question about three points: **which way does $p_0 \to p_1 \to p_2$ turn?**
$$\operatorname{orient}(p_0,p_1,p_2) = (p_1 - p_0)\times(p_2 - p_0) = (x_1-x_0)(y_2-y_0) - (x_2-x_0)(y_1-y_0).$$
* $> 0$: left turn (counter-clockwise); $< 0$: right turn (clockwise); $= 0$: collinear.
* Geometric meaning: $a \times b = |a||b|\sin\theta$, and $|\operatorname{orient}|$ is **twice the area** of the triangle $p_0p_1p_2$.
* Antisymmetry: swapping $p_1$ and $p_2$ negates the value. CLRS's `DIRECTION(pᵢ,pⱼ,pₖ)` $=(p_k-p_i)\times(p_j-p_i)$ is the *negative* of $\operatorname{orient}(p_i,p_j,p_k)$; inside one test only relative signs matter.

What it buys:

| Question | How orientation answers it | Used in |
|---|---|---|
| Left or right turn? | sign of $\operatorname{orient}$ | [Graham](#/convex_hull_graham), [Jarvis](#/jarvis_march) |
| Is $a$ before $b$ in polar angle around $p_0$? | $\operatorname{orient}(p_0,a,b) > 0$, valid when all angles lie in a half-turn | Graham, [Ghostbusters](#/ghostbusters) |
| Do two segments intersect? | mutual straddling + collinear special cases | [Segment intersection](#/segment_intersection), [sweep](#/any_segments_intersect) |
| Which segment is higher at the sweep line? | orientation of a new left endpoint against a stored segment | sweep |
| Inside a polygon? | side of each edge for the ray crossings | [Point in polygon](#/point_in_polygon) |
| Area / orientation of a polygon? | shoelace sum of $\tfrac12(x_iy_{i+1}-x_{i+1}y_i)$ | point in polygon, hulls |

**Exactness.** With integer coordinates the test uses only $+,-,\times$, so it is exact. With $b$-bit signed coordinates the result needs $2b+2$ bits (66 bits for 32-bit input), which is why some files use 128-bit integers. Division appears only when an actual intersection point is needed, and then as an exact fraction (e.g. the crossing parameter $t = d_1/(d_1-d_2)$ or the stick heights in [Picking Up Sticks](#/picking_up_sticks)).

## 2. General position and degeneracies
Textbook statements assume **general position**: no vertical segments in the sweep, no three segments through a point, no three collinear points (hulls, ghostbusters), distinct coordinates. Real inputs break these, and exam questions love them. The standard repairs:

* **Collinear points and touching segments** — the second phase of SEGMENTS-INTERSECT (`ON-SEGMENT` after a zero orientation).
* **Equal polar angles** — in Graham's scan keep only the farthest point; in Jarvis's march prefer the farthest on ties; both then output corners only.
* **Events at the same $x$** — process left endpoints before right endpoints (and lower $y$ first) so that touching endpoints coexist in the sweep status.
* **A vertex on a ray** — the half-open rule "$y > p.y$ counts as above" in ray casting.
* **Ties in dominance** — sort by $x$ decreasing, ties by $y$ decreasing, in [maximal layers](#/maximal_layers).
* **Global fix** (companion material): *symbolic perturbation* conceptually moves every point by an infinitesimal amount so that all degeneracies disappear, with ties broken by a fixed rule.

## 3. Paradigm: sweeping
A **plane sweep** moves a line across the plane and maintains two structures:
1. the **event-point schedule** — the $x$-coordinates where something changes, sorted in advance (endpoints) or kept in a priority queue (if events are discovered on the fly);
2. the **sweep-line status** — what the line currently intersects, in a dynamic ordered structure (a balanced BST such as a [red-black tree](#/red_black_tree)).

The invariant is "the status correctly describes the line at its current position". In the segment problem the status is the vertical order of segments; it is valid only until the first crossing, which is enough because the algorithm stops there. The key lemma: **two intersecting segments are adjacent in the status just before their leftmost intersection**, so testing neighbours (at most $3n$ tests) finds an intersection if one exists. Cost: $O(n\lg n)$ for sorting plus $O(\lg n)$ per event.

Other sweeps in this Part:
* **Rotational (angular) sweep** around a pivot: Graham's scan (stack as status), the ghostbuster balance scan (a counter as status), and the half-open ray in point-in-polygon (a degenerate one-direction sweep).
* **Right-to-left sweep** in maximal layers: the status is the array `top[k]` of the highest $y$ per layer, searched by binary search.

## 4. Paradigm: convex hulls and output sensitivity
**Definitions.** A set is *convex* if it contains the segment between any two of its points. $\mathrm{CH}(Q)$ is the smallest convex set containing $Q$; for finite $Q$ it is a convex polygon whose corners (**extreme points**) belong to $Q$. Equivalent characterisations used in proofs: $q \in Q$ is *not* extreme iff it lies in a triangle (possibly degenerate) of three other points; an edge $\overline{pq}$ is a hull edge iff all of $Q$ lies on one side of the line $pq$.

**Algorithms.**

| Method | Idea | Time |
|---|---|---|
| [Graham's scan](#/convex_hull_graham) | sort by angle around the lowest point; stack, pop on non-left turns | $\Theta(n\lg n)$ |
| [Jarvis's march](#/jarvis_march) | from a hull vertex, the next vertex has no point to its right; repeat | $\Theta(nh)$ |
| Monotone chain (companion) | sort by $x$; build lower and upper chains with Graham's stack rule | $\Theta(n\lg n)$ |
| Incremental / divide-and-conquer (companion) | insert points or merge two hulls with tangent lines | $O(n\lg n)$ |
| Chan (companion) | Graham on groups + gift wrapping over group hulls | $O(n\lg h)$ |

**Amortization.** Graham's scan pushes each point once, so it can pop at most as often as it pushed: the scan is $O(n)$ even though one step can pop many points — the same argument as for a [multipop stack](#/multipop_stack).

**Lower bound by reduction.** Given numbers $x_1,\dots,x_n$, form the points $(x_i, x_i^2)$. They are all extreme (strictly convex parabola), and the CCW hull read from the leftmost vertex lists them in sorted order. So a hull algorithm that outputs the vertices in order gives a sorting algorithm with $O(n)$ extra work, and therefore needs $\Omega(n \lg n)$ time in comparison-type models. Graham's scan is optimal in $n$; Chan's $O(n\lg h)$ is optimal when the output size is also taken into account.

**Output-sensitive vs input-sensitive.** Jarvis is better than Graham iff $h = o(\lg n)$. Expected hull sizes (companion material): $\Theta(\lg n)$ for uniform points in a convex polygon, $\Theta(n^{1/3})$ in a disk, $n$ for points on a circle.

**Layers.** Repeating the hull computation gives [convex layers](#/convex_layers) (onion peeling); the analogous peeling for dominance gives [maximal layers](#/maximal_layers), which needs no hull at all.

## 5. Paradigm: divide and conquer in the plane
[Closest pair](#/closest_pair) shows the general recipe: split by a vertical line at the median $x$; solve both halves; combine across the line in linear time. The combine is linear only because of two ideas:
* **Presorting.** Sort by $x$ and by $y$ once ($O(n\lg n)$) and pass sorted lists down (splitting) or merge them up, instead of sorting in every call — otherwise $T(n) = 2T(n/2) + \Theta(n\lg n) = \Theta(n\lg^2 n)$.
* **Packing.** In the strip of width $2\delta$ each point needs to be compared with at most 7 successors in $y$-order, because a $\delta\times 2\delta$ rectangle holds at most 8 points with pairwise distances $\ge \delta$ (four in each $\delta\times\delta$ half, one per $\tfrac\delta2\times\tfrac\delta2$ quarter, whose diameter $\delta/\sqrt2 < \delta$).

Then $T(n) = 2T(n/2) + \Theta(n) = \Theta(n\lg n)$ by the [master theorem](#/master_theorem).

## 6. Lower bounds for geometric problems
The natural model is the **algebraic decision tree**: each step evaluates the sign of a fixed-degree polynomial in the input coordinates (orientation tests and distance comparisons are degree-2 polynomials). In this model **element uniqueness** — are $n$ real numbers distinct? — needs $\Omega(n\lg n)$ steps. Reductions transfer the bound:

| Problem | Reduction (each $O(n)$) | Bound |
|---|---|---|
| Sorting → convex hull | $x_i \mapsto (x_i, x_i^2)$ | hull $\Omega(n\lg n)$ |
| Element uniqueness → closest pair | $x_i \mapsto (x_i, 0)$; distinct iff closest distance $> 0$ | closest pair $\Omega(n\lg n)$ |
| Element uniqueness → any segments intersect | $x_i \mapsto$ the segment from $(x_i, 0)$ to $(x_i+1, 1)$: all are parallel, so two of them meet iff they coincide, i.e. iff two $x_i$ are equal | detection $\Omega(n\lg n)$ |

So the sweep, Graham's scan and the closest-pair algorithm are all asymptotically optimal in this model. (The model and the uniqueness bound are standard results beyond the scope of these notes; treat the proofs as companion material.)

## 7. Combinatorial structure on top of geometry
Three problems in this Part are really about orders and matchings, with geometry supplying the relation:
* **Dominance** ([maximal layers](#/maximal_layers)): a partial order on points. Layers are antichains; the number of layers is the length of the longest chain, the same quantity as a [longest increasing subsequence](#/longest_increasing_subsequence); patience-sorting style binary search gives $O(n\lg n)$.
* **Non-crossing bichromatic matching** ([ghostbusters](#/ghostbusters)): existence via a minimum-length matching (exchange argument with the strict triangle inequality) or via an angular split whose balance walk must hit $0$ (a discrete intermediate-value argument).
* **Depth order** ([picking up sticks](#/picking_up_sticks)): pairwise "above at the crossing" defines a directed graph; a legal order exists iff it is acyclic, and any [topological sort](#/topological_sort) is one.

## How the algorithms relate

```mermaid
flowchart TB
  O["orientation test (cross product)"] --> SI["segment intersection O(1)"]
  O --> PIP["point in polygon O(n)"]
  O --> ANG["polar-angle comparator"]
  SI --> SW["sweep: any segments intersect O(n lg n)"]
  SI --> ST["picking up sticks O(n^2) + topological sort"]
  ANG --> GS["Graham scan O(n lg n)"]
  ANG --> GB["ghostbusters angular split"]
  O --> JM["Jarvis march O(nh)"]
  GS --> CL["convex layers"]
  JM --> CL
  SORT["sorting + LIS structure"] --> ML["maximal layers O(n lg n)"]
  DC["divide and conquer + packing"] --> CP["closest pair O(n lg n)"]
```

## Common mistakes / exam traps
1. **Using slopes or angles.** `dy/dx` fails on vertical lines and rounds; `atan2` rounds. Use orientation tests.
2. **Bounding-box test without collinearity.** `ON-SEGMENT` only decides "on the segment" for a point already known to be collinear.
3. **Sweep tests every pair in the status.** No — only pairs that become adjacent, at most $3n$ tests; at a deletion the *two neighbours* are tested.
4. **"The sweep reports all intersections."** It detects one; reporting all $k$ needs Bentley–Ottmann, $O((n+k)\lg n)$.
5. **Graham pivot.** It must be an extreme point (lowest, leftmost on ties) so angles lie in a half-turn and the comparator is transitive.
6. **`<` versus `≤` when popping.** Graham pops while the turn is *not* left ($\le 0$); with $< 0$ collinear boundary points survive.
7. **Graham's scan is "$O(n)$".** Only the scan after sorting is (amortized) linear; the total is $\Theta(n\lg n)$, and that is optimal.
8. **Jarvis is always faster for small inputs.** It is $\Theta(nh)$: quadratic when most points are extreme.
9. **Closest-pair strip.** Width $2\delta$; the number of strip points can be $\Theta(n)$ — what is constant is the number of $y$-successors (7) compared per point.
10. **Re-sorting in each recursive call** turns $\Theta(n\lg n)$ into $\Theta(n\lg^2 n)$.
11. **Ray through a vertex** without the half-open rule double counts; test the boundary before counting.
12. **Convexity of a polygon from turn signs alone.** All turns having the same sign proves convexity only for a *simple* polygon; a five-pointed star has all turns of one sign.
13. **Layers.** Convex layers consist of hull *corners*; boundary non-corners go to deeper layers. Maximal layers need ties in $x$ broken by decreasing $y$.
14. **Depth order is not a sort.** "Above at the crossing" is not transitive; check for cycles with a topological sort.

## Cheat sheet

| Task | Algorithm | Time | Space | Key fact |
|---|---|---|---|---|
| Turn / side test | cross product | $O(1)$ | $O(1)$ | sign of $(p_1-p_0)\times(p_2-p_0)$ |
| Two segments intersect? | SEGMENTS-INTERSECT | $O(1)$ | $O(1)$ | straddle both ways, or endpoint on segment |
| Any of $n$ segments intersect? | Shamos–Hoey sweep | $O(n\lg n)$ | $O(n)$ | test only new neighbours; $\le 3n$ tests |
| All $k$ intersections | Bentley–Ottmann (companion) | $O((n+k)\lg n)$ | $O(n+k)$ | crossings become events |
| Convex hull | Graham's scan | $\Theta(n\lg n)$ | $O(n)$ | stack; pops $\le$ pushes |
| Convex hull, small $h$ | Jarvis's march | $\Theta(nh)$ | $O(h)$ | next vertex has no point to its right |
| Convex hull, optimal | Chan (companion) | $O(n\lg h)$ | $O(n)$ | groups + wrapping |
| Closest pair | divide and conquer | $\Theta(n\lg n)$ | $O(n)$ | strip $2\delta$, $\le 7$ successors |
| Point in polygon | ray casting / winding | $O(n)$ | $O(1)$ | half-open rule; boundary first |
| Polygon area | shoelace | $O(n)$ | $O(1)$ | $\tfrac12\sum (x_iy_{i+1}-x_{i+1}y_i)$, sign = orientation |
| Convex layers | repeated hulls | $O(n^2\lg n)$ (better possible) | $O(n)$ | corners only per layer |
| Maximal layers | right-to-left sweep + binary search | $O(n\lg n)$ | $O(n)$ | `top` non-increasing; #layers = longest chain |
| Non-crossing R/B matching | angular split around lowest point | $O(n^2\lg n)$ worst | $O(n)$ | balance walk hits 0 |
| Stick pickup order | pairwise crossings + topological sort | $O(n^2)$ | $O(n^2)$ | legal iff the "above" graph is acyclic |

Formulas to remember:
* crossing parameter on $\overline{p_1p_2}$: $t = d_1/(d_1-d_2)$ with $d_i$ the side values of $p_1, p_2$ against the other segment's line;
* triangle area $= \tfrac12|\operatorname{orient}(p_0,p_1,p_2)|$;
* closest-pair recurrence $T(n) = 2T(n/2)+\Theta(n)$; with per-call sorting $2T(n/2)+\Theta(n\lg n) = \Theta(n\lg^2 n)$;
* Graham: total pops $=$ pushes $-$ hull size.

## Practice problems
1. **Orientation.** For $p_0=(1,2)$, $p_1=(4,3)$, $p_2=(2,6)$: compute $\operatorname{orient}(p_0,p_1,p_2)$, the turn direction at $p_1$ and the area of the triangle.
   **Solution.** $(p_1-p_0)\times(p_2-p_0) = (3,1)\times(1,4) = 3\cdot4 - 1\cdot1 = 11 > 0$: a left turn, and the area is $11/2 = 5.5$.

2. **A degenerate intersection.** Do $\overline{(0,0)(6,3)}$ and $\overline{(2,1)(2,5)}$ intersect? Show the four `DIRECTION` values.
   **Solution.** With $d_1 = \mathrm{DIR}(p_3,p_4,p_1)$ etc.: $d_1 = (p_1-p_3)\times(p_4-p_3) = (-2,-1)\times(0,4) = -8$; $d_2 = (4,2)\times(0,4) = 16$; $d_3 = (p_3-p_1)\times(p_2-p_1) = (2,1)\times(6,3) = 0$; $d_4 = (2,5)\times(6,3) = 6 - 30 = -24$. The first pair straddles, the second does not strictly, but $d_3 = 0$ and $(2,1)$ lies in the box of $\overline{(0,0)(6,3)}$, so `ON-SEGMENT` succeeds: they **touch** at $(2,1)$.

3. **When is the intersection detected?** Segments $a = \overline{(0,0)(10,6)}$, $b = \overline{(3,8)(10,2)}$, $c = \overline{(2,4)(5,4)}$. Trace the sweep.
   **Solution.** $x=0$: insert $a$. $x=2$: insert $c$ above $a$ ($a$ is at height $1.2$); test $c$–$a$: no. $x=3$: insert $b$ above $c$; its only neighbour is $c$; $b$ is at height $\approx 6.29$ at $x=5$, above $c$ throughout, so no. $x=5$: delete $c$; its neighbours $a$ and $b$ become adjacent and are tested: they cross at $x = 370/51 \approx 7.25$ — return TRUE. The intersection is found at a **deletion** event, before the sweep reaches the crossing.

4. **Graham's scan by hand.** $Q = \{(0,0),(5,0),(3,1),(5,5),(2,3),(0,5),(1,1),(4,2)\}$. Give the sorted order, the pops and the hull.
   **Solution.** $p_0 = (0,0)$. Angular order: $(5,0), (3,1), (4,2), (1,1), (5,5), (2,3), (0,5)$; $(1,1)$ and $(5,5)$ share a ray, keep $(5,5)$. Scan: push $(5,0)$, $(3,1)$; $(4,2)$: $\operatorname{orient}((5,0),(3,1),(4,2)) = -3$, pop $(3,1)$, push $(4,2)$; $(5,5)$: $\operatorname{orient}((5,0),(4,2),(5,5)) = -5$, pop $(4,2)$, push $(5,5)$; push $(2,3)$; $(0,5)$: $\operatorname{orient}((5,5),(2,3),(0,5)) = -10$, pop $(2,3)$, push $(0,5)$. Hull $(0,0),(5,0),(5,5),(0,5)$ with 3 pops; pushes $7 = 4 + 3$ (hull size + pops), as the formula says.

5. **Choosing a hull algorithm.** You must hull $n = 10^6$ points known to have at most 12 hull vertices. Which algorithm and why? What if the points are random in a disk?
   **Solution.** Jarvis: $nh \le 12n$ steps versus about $n\lg n \approx 20n$ comparisons for Graham's sort, and it is simpler. In a disk the expected $h$ is $\Theta(n^{1/3})$ (about $100$ times a constant here), so $nh \gg n\lg n$ and Graham's scan (or Chan's algorithm) is the right choice.

6. **Packing.** What is the maximum number of points with pairwise distances $\ge \delta$ inside a closed $\delta\times\delta$ square? Prove it.
   **Solution.** 4, attained by the corners (side $\delta$, diagonal $\delta\sqrt2$). Five are impossible: split the square into four closed $\tfrac\delta2\times\tfrac\delta2$ squares; two of five points share one, at distance at most its diagonal $\delta/\sqrt2 < \delta$. Hence a $\delta\times2\delta$ strip rectangle holds at most 8, and each strip point needs at most 7 comparisons.

7. **A lower bound.** Show that any algorithm computing the closest pair needs $\Omega(n\lg n)$ steps in the algebraic decision-tree model.
   **Solution.** Given reals $x_1..x_n$, build $(x_i, 0)$ in $O(n)$ and run the closest-pair algorithm; the numbers are distinct iff the minimum distance is positive. An $o(n\lg n)$ closest-pair algorithm would decide element uniqueness in $o(n\lg n)$, contradicting its $\Omega(n\lg n)$ bound.

8. **Skyline.** Hotels (price, rating): H1 (120,4), H2 (90,3), H3 (150,5), H4 (100,4), H5 (80,2), H6 (130,3), H7 (95,5). Cheaper and higher-rated is better. Compute all maximal layers.
   **Solution.** Map each hotel to $(-\text{price}, \text{rating})$ so that larger is better in both coordinates, then sweep by decreasing $-\text{price}$ (increasing price): H5 (80,2) layer 0, `top=[2]`; H2 (90,3): $2<3$, layer 0, `top=[3]`; H7 (95,5): layer 0, `top=[5]`; H4 (100,4): $5 \ge 4$, layer 1, `top=[5,4]`; H1 (120,4): $5\ge4$, $4 \ge 4$, layer 2, `top=[5,4,4]`; H6 (130,3): layer 3, `top=[5,4,4,3]`; H3 (150,5): $5 \ge 5$, $4 < 5$, layer 1, `top=[5,5,4,3]`. Layers: $\{H5, H2, H7\}$, $\{H4, H3\}$, $\{H1\}$, $\{H6\}$. (H4 dominates H1 because equal ratings count, $\ge$.)

9. **Ghostbuster balance.** The pivot is a buster; the other five people in angular order are B, G, G, B, G. Whom does the pivot shoot, and what are the subproblems?
   **Solution.** Balance after B: $1$; the next G arrives with balance $1 \ne 0$, so it is skipped and the balance becomes $0$; the following G arrives with balance $0$: the pivot is matched with this **third** person. The prefix $\{B, G\}$ and the suffix $\{B, G\}$ are each balanced and lie on opposite sides of the line through the pivot and its partner; recurse on both.

10. **Convexity test.** Someone tests whether a polygon is convex by checking that $\operatorname{orient}(v_i, v_{i+1}, v_{i+2})$ has the same sign for all $i$. Show that this is wrong in general and state when it is right.
    **Solution.** The star $(0,3),(6,3),(1,0),(3,5),(5,0)$ gives turn values $-18, -19, -20, -19, -18$ — all negative — yet the polygon crosses itself, so it is not a convex polygon. The test is correct for **simple** polygons (or if one also checks that the total turning is exactly one full turn, i.e. the boundary winds around once).
