# Ghostbusters and Ghosts

## What it is
`n` ghostbusters and `n` ghosts stand at distinct points of the plane, no three collinear. Each ghostbuster must fire a proton beam in a straight line at one ghost, and a beam stops when it hits the ghost; no two beams may **cross** (that would be dangerous!). One of the chapter's end-of-chapter problems asks for a pairing of busters to ghosts whose connecting segments are pairwise disjoint.

**Formally.** Given a set $B$ of $n$ blue points and a set $G$ of $n$ red points, $2n$ points in **general position** (no three collinear), find a perfect matching $M \subseteq B \times G$ such that the $n$ segments $\overline{bg}$, $(b,g) \in M$, are pairwise disjoint. Such a matching always exists; the two arguments below each prove it, and the second is the algorithm implemented here.

## How it works
Two classical solutions:
* **Minimum total length.** A perfect matching of minimum total Euclidean length has no crossing: if two segments `ac` and `bd` crossed, replacing them by `ad` and `bc` would be strictly shorter (triangle inequality, strict since no three points are collinear). Repeated "uncrossing" therefore terminates.
* **Divide and conquer (used here).** Take the lowest point `p` (leftmost on ties) and sort the others by **polar angle** around `p`. Scan counter-clockwise keeping the balance `#(same type as p) − #(opposite type)`. Total balance of the others is `−1`, so at some point the balance is `0` just before an opposite-type point `q`: match `p` with `q`. The points before `q` and the points after `q` each contain equally many busters and ghosts and lie on opposite sides of the line `pq`, so the recursive matchings cannot cross each other or `pq`.

```mermaid
flowchart TB
  P["lowest point p"] --> S["sort others by angle around p"] --> Q["first opposite point q with balanced prefix"]
  Q --> L["recurse on points before q"]
  Q --> R["recurse on points after q"]
```

### Pseudocode (divide and conquer)

```text
MATCH(S):                                  // S has equally many busters and ghosts
    if S is empty: return ∅
    p = lowest point of S (leftmost on ties)
    ⟨r1, ..., r_{m}⟩ = S \ {p} sorted by polar angle around p   // cross-product comparator
    balance = 0
    for j = 1 to m:
        if type(rj) ≠ type(p) and balance = 0:
            return {(p, rj)} ∪ MATCH({r1..r_{j−1}}) ∪ MATCH({r_{j+1}..r_m})
        balance = balance + (1 if type(rj) = type(p) else −1)
```

## Correctness
**Uncrossing argument.** Let $\overline{ac}$ and $\overline{bd}$ (with $a, b$ busters, $c, d$ ghosts) cross at $x$. Then
$$|ac| + |bd| = |ax| + |xc| + |bx| + |xd| = (|ax| + |xd|) + (|bx| + |xc|) > |ad| + |bc| ,$$
strictly, because $a, x, d$ are not collinear (else $a, c, d$ would be) and likewise $b, x, c$. So the finitely many perfect matchings have a minimum-length one, and it cannot contain a crossing. It can be computed as a minimum-weight bipartite matching, e.g. with the [Hungarian algorithm](#/hungarian) in $O(n^3)$, but with irrational (square-root) weights.

**Divide and conquer.**
1. *A balanced partner exists.* Let $s_j$ be the balance after the first $j$ sorted points. $s_0 = 0$, and over all $2n-1$ other points there are $n-1$ of $p$'s type and $n$ of the other, so $s_{2n-1} = -1$. At the first $j$ with $s_j = -1$ we have $s_{j-1} = 0$ and $r_j$ of the opposite type: that is the $q$ chosen. The prefix before $q$ is balanced, and so is the suffix after it (subtract the prefix and $q$ from the totals).
2. *Separation.* Because $p$ is the lowest point, all angles lie in $[0, \pi)$. Points with angle smaller than $q$'s lie strictly to the right of the directed line $p \to q$, points with larger angle strictly to the left (none lie on it — no three collinear). Each group lies in an open half-plane, which is convex, so all of that group's segments stay inside it; $\overline{pq}$ lies on the dividing line. Segments from different groups, or a group segment and $\overline{pq}$, therefore never meet.
3. By induction on $|S|$, each recursive call returns a non-crossing perfect matching of its group; together with $(p,q)$ this is a non-crossing perfect matching of $S$.

## Worked example
Busters $(3,0), (6,5), (0,1)$; ghosts $(7,2), (1,4), (4,4)$ (no three collinear).

```text
level 0: p = (3,0) buster. Others by angle: (7,2)G 26.6°, (6,5)B 59.0°, (4,4)G 76.0°,
         (1,4)G 116.6°, (0,1)B 161.6°
         first point is a ghost and balance = 0  →  match (3,0)–(7,2)
         before: {} ; after: {(6,5)B, (4,4)G, (1,4)G, (0,1)B}
level 1: p = (0,1) buster. Others: (6,5)B 33.7°, (4,4)G 36.9°, (1,4)G 71.6°
         (6,5)B → balance 1;  (4,4)G with balance 1 → skip, balance 0
         (1,4)G with balance 0  →  match (0,1)–(1,4)
         before: {(6,5)B, (4,4)G} ; after: {}
level 2: p = (4,4) ghost, only other (6,5)B  →  match (4,4)–(6,5)
result: (3,0)–(7,2), (0,1)–(1,4), (6,5)–(4,4)
```
The three segments pairwise do not cross (checked with orientation tests). Total length $\approx 9.870$, which here happens to equal the minimum over all $3! = 6$ matchings.

## Complexity
`O(n lg n)` per level of recursion; `O(n² lg n)` worst case (unbalanced splits), often much less on random inputs, and `O(n lg n)` is possible with a ham-sandwich cut.

Derivation: one call on $m$ points costs $O(m)$ to find $p$, $O(m \lg m)$ to sort and $O(m)$ to scan, and splits into groups of sizes $a + b = m - 2$:
$$T(m) = T(a) + T(m-2-a) + O(m \lg m).$$
In the worst case $a = 0$ every time (the partner is the first point), giving $\sum_{i} O((2n - 2i)\lg n) = O(n^2 \lg n)$. If the split were always balanced the bound would be $O(n \lg^2 n)$. A *ham-sandwich cut* — one line halving both colours, computable in linear time — gives $T(m) = 2T(m/2) + O(m)$, i.e. $O(n \lg n)$.

## When to use it
Non-crossing bichromatic matchings arise in routing (connecting sources to sinks without wire crossings), in matching red/blue point sets, and as an elegant application of angular sweeps and the [cross product](#/segment_intersection).

## In this implementation
Coordinates are integers and orientation tests are exact. Tests generate 200 random inputs with no three collinear points and verify that the pairing is perfect, bichromatic and that no two segments cross. The Python `match_no_crossing` takes a list of `((x, y), is_buster)` entries and returns index pairs `(pivot, partner)`; it sorts by angle with a cross-product comparator (valid because the pivot is the lowest point) and raises an error if no balanced partner exists, which cannot happen for balanced input.

## Exam traps
* The pivot must be an **extreme** point (lowest); with an interior pivot the angular order wraps around and the "before" and "after" groups are not separated by a line.
* Matching to the first opposite-type point in angular order is wrong unless the prefix before it is balanced.
* General position matters: with three collinear points a beam could pass through a third person, and the strict triangle inequality in the uncrossing argument fails.
* Uncrossing one pair can create other crossings; termination follows from the strictly decreasing total length, not from the number of crossings.

## Practice problems
1. Busters $a = (0,0)$, $b = (0,4)$; ghosts $c = (4,4)$, $d = (4,0)$. Show that pairing $a$–$c$, $b$–$d$ crosses and that uncrossing shortens it.
   **Solution.** Both diagonals of the square meet at $(2,2)$. Their total length is $2 \cdot 4\sqrt2 \approx 11.31$. The uncrossed pairing $a$–$d$, $b$–$c$ uses two sides: $4 + 4 = 8 < 11.31$, and these segments are disjoint.
2. In the worked example, why could $(0,1)$ not be matched with $(4,4)$ at level 1, although $(4,4)$ is the first ghost in angular order?
   **Solution.** The prefix before $(4,4)$ is $\{(6,5)\}$, one buster and no ghost. Matching $(0,1)$–$(4,4)$ would leave that buster alone on the right side of the line through $(0,1)$ and $(4,4)$, with no ghost on its side to pair with without crossing the line.
3. Give a family of inputs on which the divide-and-conquer algorithm takes $\Theta(n^2 \lg n)$ time with a comparison sort.
   **Solution.** Arrange the points so that, at every level, the lowest point's angularly first neighbour has the opposite colour: e.g. points on a convex curve rising to the right, with colours alternating along the curve, so the lowest point is always matched with its neighbour on the curve and the rest form one group of size $m-2$. Each level then sorts $\Theta(m)$ points, and $\sum_{m} m\lg m = \Theta(n^2 \lg n)$.
4. Prove that the suffix after $q$ is balanced.
   **Solution.** The other $2n-1$ points contain $n-1$ of $p$'s type and $n$ of the opposite type. The prefix contains $k$ of each, and $q$ is of the opposite type. The suffix therefore has $(n-1) - k$ of $p$'s type and $n - k - 1$ of the opposite type: equal.
