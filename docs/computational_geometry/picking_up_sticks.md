# Picking Up Sticks

## What it is
Given $n$ line segments ("sticks") lying in 3D space whose 2D projections cross in the $xy$-plane, **Picking Up Sticks** asks whether all $n$ sticks can be lifted straight up one by one without colliding with an overlying stick — and, if so, outputs a valid lifting order.

**Definitions.** Stick $i$ is a segment with endpoints $(x, y, z)$. Its *projection* is the 2-D segment obtained by dropping $z$. If the projections of sticks $a$ and $b$ cross at a point $c$, then $a$ is **above** $b$ (written $a \to b$) when $a$'s height at $c$ exceeds $b$'s. A stick can be lifted vertically exactly when no remaining stick is above it. A **legal order** removes every stick only after all sticks above it are gone. Standard assumptions: two projections meet in at most one point (no collinear overlaps) and sticks never touch in 3-D, so heights at a crossing differ.

## How it works
1. **Crossing geometry**: Sweep segments sorted by $x_{\min}$ (using `segments_intersect` from [line-segment intersection](#/segment_intersection) and related sweep ideas in [any segments intersect](#/any_segments_intersect)). Whenever two 2D projections cross properly, solve the exact rational $t, u$ intersection parameters using `i128` arithmetic to compare $z_a$ vs $z_b$ at the crossing point without floating-point error.
2. **Precedence DAG & [topological sort](#/topological_sort)**: Whenever stick $a$ lies strictly above stick $b$ at their crossing, add directed constraint $a \to b$ ("$a$ must be lifted before $b$"). Run Kahn's in-degree topological sort (`pick_up_sticks`); a valid sequence exists if and only if the constraint graph is acyclic (an interlocking 3-stick Escher pinwheel forms a 3-cycle and returns `None`).

```mermaid
flowchart LR
  S["3D Sticks"] --> Sweep["2D x-interval sweep + exact i128 z-comparison"]
  Sweep --> DAG["Above -> Below constraint graph"]
  DAG -->|"Kahn topo sort"| Res{"Acyclic?"}
  Res -->|"Yes"| Order["Valid pickup sequence"]
  Res -->|"No"| Cycle["None (interlocked)"]
```

**Heights at the crossing, exactly.** Write $a = P_1P_2$, $b = P_3P_4$, and in the plane $r = P_2 - P_1$, $s = P_4 - P_3$, $w = P_3 - P_1$ (2-D parts). With $D = r \times s \ne 0$, the crossing is at parameters
$$t = \frac{w \times s}{D}, \qquad u = \frac{w \times r}{D}, \qquad z_a = z_1 + t(z_2 - z_1), \quad z_b = z_3 + u(z_4 - z_3).$$
Multiplying both heights by $|D| > 0$ keeps their order and leaves only integers: compare $z_1|D| + \mathrm{sgn}(D)(w\times s)(z_2-z_1)$ with $z_3|D| + \mathrm{sgn}(D)(w\times r)(z_4-z_3)$.

### Pseudocode

```text
PICK-UP-STICKS(sticks[1..n]):
    G = graph on vertices 1..n, no edges
    for each pair i < j whose x-ranges overlap:
        if the projections of i and j intersect (SEGMENTS-INTERSECT):
            compare heights at the crossing with the exact formula
            if z_i > z_j: add edge i → j  else: add edge j → i
    // Kahn's algorithm
    Q = all vertices with in-degree 0;  order = ⟨⟩
    while Q not empty:
        v = remove from Q; append v to order
        for each edge v → w: decrement indeg[w]; if indeg[w] = 0: add w to Q
    return order if |order| = n else "impossible" (G has a cycle)
```

## Correctness
**Claim.** A legal order exists iff $G$ is acyclic, and then the legal orders are exactly the topological orders of $G$.

* If $v_1 \to v_2 \to \dots \to v_k \to v_1$ is a cycle, the first stick of the cycle to be lifted still has its predecessor on the cycle above it — impossible. So a cycle means no legal order.
* Conversely, in a topological order every stick comes after all sticks with an edge into it, i.e. after every stick above it; when its turn comes nothing is on top, so it can be lifted.
* Kahn's algorithm outputs a topological order iff one exists (it removes all vertices exactly when there is no cycle); see [topological sort](#/topological_sort).

Only *direct* crossings create edges. The "above" relation need not be transitive (see the pinwheel), which is why a graph and not a sort by some key is required.

## Worked example
Sticks: $A = (0,0,0)\text{–}(6,6,6)$, $B = (0,6,2)\text{–}(6,0,2)$, $C = (0,2,0)\text{–}(6,2,0)$, $D = (7,0,5)\text{–}(9,3,5)$.

```text
A×B: projections y = x and x + y = 6 cross at (3,3):  z_A = 3, z_B = 2  →  A → B
A×C: y = x meets y = 2 at (2,2):                      z_A = 2, z_C = 0  →  A → C
B×C: x + y = 6 meets y = 2 at (4,2):                  z_B = 2, z_C = 0  →  B → C
D: x-range [7,9] overlaps no other x-range [0,6]       →  no edges
in-degrees: A 0, B 1, C 2, D 0
Kahn: Q = [A, D]; take A → B's in-degree 0, C's 1; take D; take B → C's 0; take C
order: A, D, B, C
```

**Interlocked example (pinwheel).** $P_1 = (0,0,0)\text{–}(6,0,6)$, $P_2 = (5,-1,0)\text{–}(2,5,6)$, $P_3 = (3,5,0)\text{–}(0,-1,6)$.
$P_1 \times P_2$ at $(4.5, 0)$: $z_{P_1} = 4.5$, $z_{P_2} = 1$ ⇒ $P_1 \to P_2$. $P_2 \times P_3$ at $(2.5, 4)$: $z_{P_2} = 5$, $z_{P_3} = 1$ ⇒ $P_2 \to P_3$. $P_3 \times P_1$ at $(0.5, 0)$: $z_{P_3} = 5$, $z_{P_1} = 0.5$ ⇒ $P_3 \to P_1$. The 3-cycle means every stick is pinned by another: **impossible**, and Kahn's queue starts empty.

## Complexity
* **Topological sort**: $O(n + |E_{\text{cross}}|)$ time.
* **Geometric intersection detection**: $O((n + k) \lg n)$ with event-queue sweep-line; $O(n^2)$ worst-case when $k = \Theta(n^2)$ crossings exist.

Overall the pairwise version runs in $\Theta(n^2)$ time in the worst case: at most $\binom{n}{2}$ constant-time crossing tests, at most $\binom{n}{2}$ edges, and a linear-time topological sort; space $O(n + |E|)$. Since $|E|$ itself can be $\Theta(n^2)$ (all projections pairwise crossing), building the whole graph cannot be done faster in the worst case.

## When to use it
In 3D CAD disassembly planning, painter's algorithm visibility ordering, and geometric scheduling whenever spatial overlaps induce partial-order dependencies.

## In this implementation
`pick_up_3d_sticks` and `pick_up_sticks` check 50 randomized multi-layer 3D piles verifying all `pos[above] < pos[below]` invariants, and confirm cyclic detection on an explicit 3D interlocking pinwheel triangle. In the Python version, `above_at_crossing(a, b)` returns `True`/`False` for "a above b" and `None` when the projections do not meet, are parallel ($D = 0$) or the heights are equal; pairs are pruned by sorting on $x_{\min}$ and stopping when the next stick starts right of the current stick's $x_{\max}$ (still $O(n^2)$ in the worst case). `pick_up_sticks(n, edges)` runs Kahn's algorithm with a FIFO queue and returns the order or `None`.

## Exam traps
* Compare heights **at the crossing point**, not by average or maximum $z$.
* "Above" is not transitive; a valid order exists iff there is no cycle, which a sort by any single key cannot detect.
* Only sticks whose projections intersect constrain each other; overlapping $x$-ranges alone mean nothing.
* Avoid floating point: the crossing parameters are ratios of integers; scale by $|D|$ and mind the sign of $D$.

## Practice problems
1. $X = (0,0,0)\text{–}(10,0,100)$ and $Y = (1,-1,20)\text{–}(1,1,20)$. Which stick must be lifted first? Would "highest endpoint first" work?
   **Solution.** The projections meet at $(1,0)$, where $z_X = 0 + \tfrac{1}{10}\cdot100 = 10$ and $z_Y = 20$, so $Y \to X$: lift $Y$ first. "Highest endpoint first" would pick $X$ (max $z = 100$), which is pinned by $Y$ — illegal.
2. For $a = (0,0,1)\text{–}(4,4,9)$ and $b = (0,4,3)\text{–}(4,0,7)$, compute $D$, $t$, $u$ and decide which is on top.
   **Solution.** $r = (4,4)$, $s = (4,-4)$, $w = (0,4)$. $D = 4\cdot(-4) - 4\cdot4 = -32$. $w \times s = 0\cdot(-4) - 4\cdot4 = -16$, so $t = 1/2$; $w \times r = 0\cdot4 - 4\cdot4 = -16$, so $u = 1/2$. Heights: $z_a = 1 + \tfrac12\cdot8 = 5$, $z_b = 3 + \tfrac12\cdot4 = 5$ — equal, the sticks touch at $(2,2,5)$, violating the assumption; the code's `above_at_crossing` returns `None` for this pair.
3. Ten sticks have pairwise crossing projections. How many edges does the graph have, and what does that imply for any algorithm that builds it?
   **Solution.** Every pair crosses, so $|E| = \binom{10}{2} = 45$; in general $\binom{n}{2} = \Theta(n^2)$, so building the graph explicitly needs $\Omega(n^2)$ time on such inputs, matching the pairwise algorithm.
4. Show that removing any one stick from the pinwheel makes the rest pickable, and give the order.
   **Solution.** The only edges are $P_1 \to P_2$, $P_2 \to P_3$, $P_3 \to P_1$. Remove $P_3$: remaining edge $P_1 \to P_2$, order $P_1, P_2$. Remove $P_1$: edge $P_2 \to P_3$, order $P_2, P_3$. Remove $P_2$: edge $P_3 \to P_1$, order $P_3, P_1$.
