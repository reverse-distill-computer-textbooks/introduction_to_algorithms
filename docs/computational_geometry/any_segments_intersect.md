# Sweep Line: Do Any Two Segments Intersect?

## What it is
Given `n` line segments, decide whether **any two** intersect. All pairs would take `Θ(n²)`; the **Shamos–Hoey sweep-line algorithm** (1976) needs only `O(n lg n)` — and it does not need to *find* all intersections, which can number `Θ(n²)`, just to detect one.

**Input and assumptions.** Each segment is given by its two endpoints; segments are closed (touching counts). The classical presentation assumes (1) **no segment is vertical** and (2) **no three segments meet at one point**. Both can be removed with extra care, but exams use them.

**Ordering segments.** Two segments $s_1, s_2$ are *comparable at* $x$ if the vertical line at $x$ meets both. Then $s_1$ is **above** $s_2$ at $x$, written $s_1 \succ_x s_2$, if $s_1$'s intersection with that line is higher (ties go either way consistently). For a fixed $x$, $\succ_x$ is a total preorder on the segments crossing the sweep line. If two segments cross, their order **flips** as $x$ passes the crossing — the key fact behind the algorithm.

## How it works
Sweep an imaginary vertical line from left to right. At any position the segments that cross the line are totally ordered by their y-coordinate (as long as no two have intersected yet). Maintain that order in a balanced search tree `T` (the *sweep-line status*). Events happen only at segment endpoints:

* **Left endpoint** — insert the segment into `T`; test it against its **new neighbours** above and below.
* **Right endpoint** — test the segment's neighbours against each other (they become adjacent), then delete it.

**Why checking neighbours suffices** (Theorem 33.1): if an intersection exists, consider the leftmost one at point `p`. Just before the sweep reaches `p`, the two segments are adjacent in `T`, hence tested at one of the events that made them adjacent. Before the first intersection the order never changes, so the algorithm is correct; it may stop at the first positive test.

```mermaid
flowchart LR
  E["sort 2n endpoints by x"] --> L{"event?"}
  L -- "left endpoint" --> I["insert in T, check above & below"]
  L -- "right endpoint" --> D["check above vs below, delete"]
  I --> L
  D --> L
```

### Pseudocode

```text
ANY-SEGMENTS-INTERSECT(S):
    T = empty ordered set                 // sweep-line status, ordered bottom → top
    E = the 2n endpoints, sorted by x;    // event-point schedule
        ties: left endpoints before right endpoints, then smaller y first
    for each event point p in E:
        s = the segment p belongs to
        if p is the left endpoint of s:
            INSERT(T, s)                  // compare at x = p.x
            if ABOVE(T, s) exists and intersects s: return TRUE
            if BELOW(T, s) exists and intersects s: return TRUE
        else:                             // right endpoint
            a = ABOVE(T, s);  b = BELOW(T, s)
            if a and b both exist and a intersects b: return TRUE
            DELETE(T, s)
    return FALSE
```

The intersection tests are [SEGMENTS-INTERSECT](#/segment_intersection). Inside `INSERT`, comparing a stored segment $t = \overline{q_1 q_2}$ ($q_1$ left) with the new left endpoint $p$ is one orientation test: $p$ is above $t$ iff $(q_2 - q_1) \times (p - q_1) > 0$. No division and no slope is ever needed.

**Why left endpoints first on ties.** If segment $s$ ends at $x = 5$ exactly where $t$ starts, inserting $t$ before deleting $s$ makes them coexist in `T`, so a shared endpoint is detected.

## Worked example
Segments (left → right): $a=\overline{(0,1)(12,3)}$, $b=\overline{(2,7)(9,5)}$, $c=\overline{(3,3)(7,4)}$, $d=\overline{(5,9)(11,6)}$, $e=\overline{(8,2)(13,8)}$.

| event | action | `T` (bottom → top) after | tests |
|---|---|---|---|
| $x=0$ | insert $a$ | a | — |
| $x=2$ | insert $b$ | a, b | b–a: no |
| $x=3$ | insert $c$ ($y=3$ vs $a$'s $1.5$) | a, c, b | c–a no, c–b no |
| $x=5$ | insert $d$ | a, c, b, d | d–b: no |
| $x=7$ | delete $c$ | a, b, d | a–b (new neighbours): no |
| $x=8$ | insert $e$ ($y=2$ vs $a$'s $7/3$) | e, a, b, d | e–a: **yes** → return TRUE |

Check: $e$ starts below $a$ at $x=8$ ($2 < 7/3$) and at $x=12$ is at $6.8 > 3$, so they cross. Without $e$ the sweep continues: delete $b$ at $x=9$ (test $a$–$d$: no), delete $d$, delete $a$, and returns FALSE — at most $3n$ pair tests instead of $\binom{n}{2}$.

## Correctness
Tests are exact, so a TRUE answer is always right. Suppose some pair intersects; we show the algorithm returns TRUE.

1. Let $p$ be the leftmost intersection point (lowest on ties), with segments $a, b$ through it. By assumption (2) no third segment passes through $p$.
2. **Before** $p$ no two segments cross, so every insertion places segments in their true vertical order and `T` is correct for every event processed before the sweep reaches $p.x$.
3. Just to the left of $p$ (or at $p.x$ if $p$ is a left endpoint), $a$ and $b$ are consecutive in the true order: a segment $c$ strictly between them would have to cross $a$ or $b$ before $p$ (contradicting leftmost-ness), or end/begin between them and pass through $p$ (contradicting assumption 2).
4. $a, b$ became consecutive at some event $q$ with $q.x \le p.x$: the insertion of $a$ or $b$ (they are tested as new neighbours), or the deletion of the last segment between them (they are tested as each other's new neighbours). Either way the pair is tested at $q$ and TRUE is returned — unless TRUE was returned even earlier, which is also correct.

If no pair intersects, the order of `T` is always the true order and no test succeeds, so the answer is FALSE.

## Complexity
`O(n lg n)`: sorting plus `2n` events, each with `O(lg n)` tree operations and `O(1)` intersection tests. (This implementation uses a sorted `Vec` for `T`, so inserts cost `O(n)` — same asymptotics with a balanced tree such as the [red-black tree](#/red_black_tree).)

In detail: sorting $2n$ endpoints is $O(n \lg n)$; each of the $2n$ events performs one `INSERT` or `DELETE` plus at most two `ABOVE`/`BELOW` queries, each $O(\lg n)$ in a red-black tree; there are at most $3n$ calls of SEGMENTS-INTERSECT. Space $\Theta(n)$. With a plain sorted array the worst case becomes $\Theta(n^2)$ element moves.

**Lower bound (companion material).** Even detection needs $\Omega(n \lg n)$ comparisons in the algebraic decision-tree model (element uniqueness reduces to it), so the sweep is optimal.

## When to use it
Collision detection among edges, validity checks of polygons (simple polygon test), VLSI design-rule checking, and as the basis of Bentley–Ottmann for reporting all intersections.

**Variant: reporting all intersections (Bentley–Ottmann, companion material).** Add each discovered crossing of neighbours to a priority queue of events; at a crossing event swap the two segments in `T` and test their new outer neighbours. With $k$ crossings this takes $O((n+k)\lg n)$ time.

## In this implementation
Exact comparisons by cross-multiplication in `i128`; the book's assumptions (no vertical segments, no three segments through a point) are documented — if a vertical segment is present the code falls back to the all-pairs test. 600 random instances are verified against the all-pairs check, with balanced yes/no cases. In the Python version each event is a tuple `(x, kind, y, index)` with `kind = 0` for left and `1` for right endpoints, so sorting the tuples realises exactly the tie rule above; the status is a Python list searched by binary search, comparing $y$-values at the current $x$ as cross-multiplied fractions with positive denominators.

## Exam traps
* The sweep **detects** an intersection; it does **not** find all of them (that is Bentley–Ottmann).
* Only *adjacent* pairs are tested; at a deletion, the test is between the **two neighbours**, not involving the deleted segment.
* The order in `T` is valid only until the first intersection — fine here because the algorithm stops there.
* Events sorted by $x$ alone are not enough: tie-break left-before-right, or touching endpoints at the same $x$ can be missed.
* Comparisons happen **at the current sweep $x$**; a segment's position is never stored as a fixed key.

## Practice problems
1. How many calls of SEGMENTS-INTERSECT can the sweep make on $n$ segments in the worst case?
   **Solution.** Each of the $n$ insertions tests at most two pairs and each of the $n$ deletions at most one: at most $3n$ calls, versus $n(n-1)/2$ for brute force.
2. Segments $\overline{(0,0)(4,0)}$ and $\overline{(4,0)(8,3)}$ share only the point $(4,0)$. Trace the events and show the touch is found.
   **Solution.** Events: $x=0$ left of the first; $x=4$ has two events, and the left endpoint of the second is processed before the right endpoint of the first. Inserting the second segment makes the first its neighbour, and SEGMENTS-INTERSECT reports the shared endpoint: TRUE. Processing the right endpoint first would delete the first segment and miss the touch.
3. Why is it enough to stop the sweep at the first detected intersection rather than keep `T` correct afterwards?
   **Solution.** The question asks only *whether* an intersection exists. The correctness proof needs `T` to be correct only for events before the leftmost intersection point; at or before that point some intersecting pair is tested. After an intersection the order may be wrong, but by then the answer TRUE is already known.
4. Insert $c=\overline{(3,3)(7,4)}$ when `T` holds $a=\overline{(0,1)(12,3)}$ below $b=\overline{(2,7)(9,5)}$. Decide $c$'s position with orientation tests only.
   **Solution.** Against $a$: $(12,2)\times(3,2) = 24 - 6 = 18 > 0$, so $(3,3)$ is above $a$. Against $b$: $(7,-2)\times(1,-4) = -28 + 2 = -26 < 0$, so $(3,3)$ is below $b$. Hence `T` becomes $a, c, b$ and $c$ is tested against both.
