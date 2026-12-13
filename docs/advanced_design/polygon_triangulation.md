# Optimal Polygon Triangulation

## What it is
A **triangulation** of a convex polygon with `n` vertices is a set of `n − 3` non-crossing chords dividing it into `n − 2` triangles. Given a weight function on triangles (here the perimeter), find the triangulation of minimum total weight. The first edition of CLRS presents this problem in the dynamic-programming chapter to show that it has *exactly the structure* of [matrix-chain multiplication](#/matrix_chain); the later editions dropped the section but kept the idea as an exercise.

**Definitions.** A polygon $P = \langle v_0, v_1, \dots, v_{n-1} \rangle$ is given by its vertices in order around the boundary; it is *convex* if every segment between two of its points stays inside it. A *chord* is a segment $v_iv_j$ between non-adjacent vertices. In a convex polygon every chord lies inside, so a triangulation is just a maximal set of pairwise non-crossing chords. Counting: every triangulation has exactly $n-3$ chords and $n-2$ triangles (each chord added to a polygon splits one region into two; Euler's formula gives the same).

## How it works
Fix the polygon's edge `(v_i, v_j)`. In any triangulation it belongs to exactly one triangle `(v_i, v_k, v_j)` with `i<k<j`, which splits the polygon into two smaller polygons:

`t[i,j] = min_{i<k<j} ( t[i,k] + t[k,j] + w(v_i, v_k, v_j) )`,  `t[i,i+1] = 0`.

A parenthesisation of a matrix chain ↔ a triangulation (binary tree with `n−1` leaves ↔ polygon with `n` vertices). The number of triangulations is the Catalan number `C_{n−2}`.

```mermaid
flowchart TB
  P["polygon v0 … v5"] --> T["triangle (v0, v3, v5)"]
  P --> L["sub-polygon v0 … v3"]
  P --> R["sub-polygon v3 … v5"]
```

Here $t[i,j]$ is the minimum weight of a triangulation of the sub-polygon $\langle v_i, v_{i+1}, \dots, v_j \rangle$ (closed by the segment $v_iv_j$). A "polygon" with two vertices is degenerate and has weight 0. The answer is $t[0, n-1]$.

### Pseudocode
```text
OPTIMAL-TRIANGULATION(v[0..n-1], w)
  for i = 0 to n-2: t[i,i+1] = 0
  for len = 2 to n-1                         // j - i
      for i = 0 to n-1-len
          j = i + len
          t[i,j] = ∞
          for k = i+1 to j-1                 // apex of the triangle on side v_i v_j
              q = t[i,k] + t[k,j] + w(i, k, j)
              if q < t[i,j]: t[i,j] = q;  s[i,j] = k
  return t[0,n-1], s

COLLECT(s, i, j)                             // list the triangles
  if j - i < 2: return
  k = s[i,j];  output (i, k, j);  COLLECT(s, i, k);  COLLECT(s, k, j)
```

## Correctness
**Structure.** In any triangulation of $\langle v_i..v_j \rangle$ ($j \ge i+2$) the side $v_iv_j$ lies on exactly one triangle, whose third vertex $v_k$ satisfies $i < k < j$. That triangle cuts the polygon into $\langle v_i..v_k \rangle$, the triangle itself, and $\langle v_k..v_j \rangle$ (either part may be degenerate when $k = i+1$ or $k = j-1$). The chords inside each part form a triangulation of that part, and the two parts share no chord, so their weights add.

**Cut-and-paste.** If the triangulation of $\langle v_i..v_k\rangle$ inside an optimal solution were not optimal, replacing it by a cheaper one would keep all chords non-crossing (they stay inside their own sub-polygon) and lower the total. Hence $t[i,j] = t[i,k] + t[k,j] + w(i,k,j)$ for the optimal $k$, and minimising over $k$ finds it.

**Matrix-chain correspondence.** A polygon with $n+1$ vertices $v_0..v_n$ corresponds to a chain of $n$ matrices: side $v_{i-1}v_i$ ↔ matrix $A_i$, and $v_0v_n$ ↔ the whole product. The triangulation's dual tree (triangles as nodes, root at the triangle on $v_0v_n$) is the parse tree of a parenthesization. With the weight $w(v_i, v_k, v_j) = p_ip_kp_j$ the recurrence *is* the matrix-chain recurrence. Both counts are therefore $C_{n-1}$ for $n$ matrices, i.e. $C_{n-2}$ for an $n$-gon: 1, 2, 5, 14, 42, 132 for $n = 3..8$.

**Perimeter weight = shortest chords.** Each chord is a side of exactly two triangles and each polygon edge of exactly one, so the sum of triangle perimeters equals (polygon perimeter) $+\ 2 \times$ (total chord length). Minimising perimeter weight is the same as the *minimum-weight triangulation* that minimises total chord length.

## Running time
$\Theta(n^2)$ table entries, each a minimum over at most $n$ apexes: $\sum_{len=2}^{n-1} (n - len)(len - 1) = \Theta(n^3)$ time, assuming $w$ costs $O(1)$. Space $\Theta(n^2)$. (For non-convex polygons or point sets, the minimum-weight triangulation problem is much harder — NP-hard for general point sets; companion fact.)

## Worked example
Convex pentagon (my own) $v_0 = (0,0)$, $v_1 = (4,0)$, $v_2 = (6,3)$, $v_3 = (3,6)$, $v_4 = (-1,3)$. Diagonal lengths:

| chord | $v_0v_2$ | $v_0v_3$ | $v_1v_3$ | $v_1v_4$ | $v_2v_4$ |
|---|---|---|---|---|---|
| length | $\sqrt{45} \approx 6.708$ | $\sqrt{45} \approx 6.708$ | $\sqrt{37} \approx 6.083$ | $\sqrt{34} \approx 5.831$ | $7$ |

A pentagon has $C_3 = 5$ triangulations, each a "fan" of two chords from one vertex: from $v_0$: 13.416; from $v_1$: $6.083 + 5.831 = \mathbf{11.914}$; from $v_2$: 13.708; from $v_3$: 12.791; from $v_4$: 12.831.

The DP reaches the same answer: $t[0,4] = \min_k (t[0,k] + t[k,4] + w(0,k,4))$; for $k = 1$ the triangle $v_0v_1v_4$ leaves the quadrilateral $v_1v_2v_3v_4$, whose cheaper diagonal is $v_1v_3$ (6.083 < 7). Triangles $(v_0, v_1, v_4)$, $(v_1, v_3, v_4)$, $(v_1, v_2, v_3)$. Perimeter weight: polygon perimeter $\approx 20.010$ plus $2 \times 11.914$, total $\approx 43.838$ — exactly what the implementation reports.

## Complexity
Θ(n³) time, Θ(n²) space.

## When to use it
Mesh generation, finite-element grids, rendering pipelines (minimising total edge length), and parsing ambiguous grammars — all "interval DP" problems. See also [optimal BST](#/optimal_bst).

## In this implementation
`optimal_triangulation` returns the minimum weight and the chosen triangles; tests verify it on a triangle, a square (two equal diagonals), and against a plain recursive search for an octagon.

Vertices are indexed $0..n-1$; the table is filled by `length = j - i` from 2 to $n-1$, and `collect` emits each triangle as `(i, k, j)` from the stored apex. `count_triangulations(n)` returns $C_{n-2}$.

## Exam traps
- $n$-gon ↔ $C_{n-2}$ triangulations ↔ chain of $n-1$ matrices. Off-by-one errors here are common.
- The apex $k$ ranges strictly between $i$ and $j$; $t[i,i+1] = 0$, not a triangle.
- The recurrence relies on convexity: in a non-convex polygon some chords leave the polygon and the triangle on $v_iv_j$ might not be valid.
- Every triangulation of an $n$-gon has the same number of chords ($n-3$) and triangles ($n-2$); only the weight varies.
- Greedy "always add the shortest valid chord next" is not guaranteed optimal for this problem; use the DP.

## Practice problems
1. How many triangulations does a convex octagon have, and how many chords does each use?
   **Solution.** $C_{8-2} = C_6 = 132$ triangulations, each with $8 - 3 = 5$ chords and 6 triangles.
2. A square $ABCD$ with side 1 is triangulated with perimeter weight. Compute the optimal weight.
   **Solution.** Two triangulations, by $AC$ or $BD$, both of length $\sqrt2$. Weight $= 4 + 2\sqrt2 \approx 6.828$ either way.
3. Show that the number of triangulations $T(n)$ of an $n$-gon satisfies $T(n) = \sum_{k} T(k+1)\,T(n-k)$ for the apex choice and verify $T(6) = 14$.
   **Solution.** With $v_0v_{n-1}$ on the triangle with apex $v_k$ ($1 \le k \le n-2$), the left part has $k+1$ vertices and the right part $n-k$; define $T(2) = 1$. For $n = 6$: $k = 1..4$ gives $T(2)T(5) + T(3)T(4) + T(4)T(3) + T(5)T(2) = 5 + 2 + 2 + 5 = 14$.
4. A hexagon's vertices carry numbers $p_0..p_5$ and the weight of triangle $(i,k,j)$ is $p_ip_kp_j$. Which matrix-chain instance has the same optimum?
   **Solution.** The chain of 5 matrices with dimensions $p_0, p_1, \dots, p_5$ ($A_i$ is $p_{i-1} \times p_i$). Both recurrences are $\min_{i<k<j}(t[i,k] + t[k,j] + p_ip_kp_j)$ over the same index ranges.
5. Count the inner-loop iterations of the DP for $n = 6$.
   **Solution.** $\sum_{len=2}^{5} (6 - len)(len - 1) = 4\cdot1 + 3\cdot2 + 2\cdot3 + 1\cdot4 = 20$.
