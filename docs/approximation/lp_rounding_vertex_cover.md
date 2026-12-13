# Weighted Vertex Cover by LP Rounding

## What it is
For *weighted* vertex cover (each vertex has a cost `w(v)`) the maximal-matching trick of [APPROX-VERTEX-COVER](#/approx_vertex_cover) no longer works. Section 35.4 introduces a powerful general technique: **relax the integer program to a linear program, solve it exactly with [simplex](#/simplex), and round the fractional solution**.

**Precise problem.** Input: an undirected graph $G=(V,E)$ and weights $w(v)\ge0$. Find a vertex cover $C$ minimising $w(C)=\sum_{v\in C}w(v)$. With all weights 1 this is ordinary vertex cover, so it is NP-hard. The matching algorithm fails here because it may pay for a huge-weight endpoint: on a single edge with weights 1 and 1000 it pays 1001 instead of 1.

## How it works
The 0-1 integer program: minimise `Σ w(v)x(v)` s.t. `x(u) + x(v) ≥ 1` for every edge, `x(v) ∈ {0,1}`. NP-hard. **Relax** `x(v) ∈ {0,1}` to `0 ≤ x(v) ≤ 1` — an LP solvable in polynomial time, whose optimum `z*` satisfies `z* ≤ w(C*)` (every integral cover is a feasible fractional one).

**Rounding rule:** `C = { v : x̄(v) ≥ ½ }`.
* *Feasible*: for every edge, `x̄(u) + x̄(v) ≥ 1` forces at least one of them to be ≥ ½.
* *Cost*: `z* = Σ w(v)x̄(v) ≥ Σ_{v∈C} w(v)·½ = ½ w(C)` ⇒ `w(C) ≤ 2z* ≤ 2·w(C*)`.

```mermaid
flowchart LR
  IP["integer program<br/>x ∈ {0,1}"] -->|"relax"| LP["LP: 0 ≤ x ≤ 1"] -->|"simplex"| X["fractional x̄"] -->|"round x̄ ≥ ½ up"| C["vertex cover C"]
  LP --> LB["lower bound z* ≤ OPT"]
```
For a triangle with unit weights the LP optimum is 1.5 (all `x = ½`) whereas the integral optimum is 2 — the **integrality gap**.

```text
APPROX-MIN-WEIGHT-VC(G, w):
  solve the LP   minimise   Σ_v w(v)·x(v)
                 subject to x(u) + x(v) ≥ 1   for each edge (u, v)
                            0 ≤ x(v) ≤ 1      for each vertex v
  let x̄ be an optimal solution
  C = { v : x̄(v) ≥ 1/2 }
  return C
```

**Why the cost chain holds**, written out:
$$w(C)=\sum_{v\in C}w(v)\le\sum_{v\in C}w(v)\cdot2\bar x(v)\le2\sum_{v\in V}w(v)\bar x(v)=2z^*\le2\,w(C^*).$$
The first step uses $2\bar x(v)\ge1$ on $C$; the second adds the nonnegative terms of vertices outside $C$; the last is "the relaxation of a minimisation problem has optimum at most the integer optimum". The upper bounds $x(v)\le1$ are redundant: lowering any $x(v)>1$ to 1 keeps feasibility and does not increase the cost.

## Worked example
Vertices $0,\dots,4$ with weights $w=(2,2,2,1,3)$; edges $(0,1),(1,2),(2,0)$ (a triangle), $(2,3)$ and $(3,4)$.

**LP optimum.** Adding the three triangle constraints gives $2(x_0+x_1+x_2)\ge3$, so the triangle costs at least $2\cdot1.5=3$. From $x_3+x_4\ge1$ and $w_4=3\ge w_3=1$, the last two vertices cost at least $x_3+3x_4\ge x_3+x_4\ge1$. So $z^*\ge4$, and $\bar x=(\tfrac12,\tfrac12,\tfrac12,1,0)$ achieves $1+1+1+1=4$ while satisfying every edge ($\tfrac12+\tfrac12$, $\tfrac12+1$, $1+0$). Hence $z^*=4$. (This solution is in fact the unique optimum, and it is what the repository's simplex returns.)

**Rounding.** $C=\{0,1,2,3\}$, weight $2+2+2+1=7\le2z^*=8$.

**Compare with OPT.** $\{0,1,3\}$ covers every edge with weight $5$; any cover needs two triangle vertices (weight 4) and one of $3,4$ (weight $\ge1$), so $w(C^*)=5$. The output is within ratio $7/5=1.4$, and the bracket $z^*=4\le w(C^*)=5\le w(C)=7$ is visible.

**A case where rounding hits $2z^*$ exactly.** On the 5-cycle with unit weights, all-$\tfrac12$ is optimal with $z^*=2.5$ (adding the five constraints gives $2\sum x\ge5$); rounding takes all 5 vertices $=2z^*$, while the optimum is 3.

## Complexity
Polynomial: one LP with `|V|` variables and `|E| + |V|` constraints (plus a linear-time rounding pass).

"Polynomial" refers to the ellipsoid or interior-point methods. The simplex method used here is fast in practice but has exponential worst cases, so strictly the *polynomial-time* guarantee comes from those other LP algorithms. Space: the simplex tableau is $O((|E|+|V|)\cdot|V|)$.

## When to use it
The LP-relaxation-and-rounding paradigm applies to set cover, facility location, scheduling and network design; the LP value also gives a quality certificate (lower bound) for branch-and-bound solvers.

**Related facts (companion material).**
* *Half-integrality:* every basic optimal solution of this LP has all $x(v)\in\{0,\tfrac12,1\}$ (Nemhauser–Trotter). Vertices at 1 can be taken and those at 0 dropped safely in some optimal cover; only the $\tfrac12$ part is hard.
* *Duality:* the [LP dual](#/ilp_complementary_slackness) is "maximise $\sum_e y_e$ subject to $\sum_{e\ni v}y_e\le w(v)$, $y\ge0$" — a fractional packing of edges. The **primal–dual** method raises edge variables until vertices become tight and takes the tight vertices; it is also a 2-approximation and needs no LP solver.
* *Generalisation:* for set cover where each element lies in at most $f$ sets, rounding at threshold $1/f$ gives an $f$-approximation by the same argument.
* *Limit of the method:* on $K_n$ with unit weights the LP optimum is $n/2$ (all $\tfrac12$) and the integer optimum is $n-1$, ratio $2-2/n\to2$, so no rounding of this LP can guarantee better than 2.

## In this implementation
Uses this repository's own simplex implementation (with its two-phase start for the `≥` constraints). Tests assert `LP ≤ OPT`, `weight ≤ 2·LP` and cover validity across 150 random weighted graphs.

`vertex_cover_lp` writes each edge constraint as $-x_u-x_v\le-1$ and each bound as $x_v\le1$, maximises $-\sum w_vx_v$, and returns the LP value and $\bar x$; `approx_min_weight_vc` rounds with threshold $\tfrac12$ minus a $10^{-9}$ tolerance for floating-point error and reports (cover, weight, LP bound). `optimal_weight` is the brute-force reference.

## Exam traps
* The LP gives a **lower** bound for a minimisation problem ($z^*\le\mathrm{OPT}$) — the direction is reversed for maximisation.
* Rounding at $\tfrac12$ is chosen because each edge constraint has two variables; a threshold above $\tfrac12$ may leave an edge uncovered (both at $\tfrac12$).
* The factor 2 compares with $z^*$, which is at most OPT, so the bound $w(C)\le2\,\mathrm{OPT}$ follows — not the other way round.
* "Solve the LP with simplex" is fine for the algorithm, but the polynomial-time claim needs a polynomial LP algorithm.
* Integrality gap $\ne$ approximation ratio: the gap bounds how well *any* rounding of this LP can be analysed against $z^*$.

## Practice problems
1. A star has centre weight 5 and four leaves of weight 1. Solve the LP and round.
   **Solution.** With $x_c=t$ the cheapest feasible leaves are $x_\ell=1-t$, cost $5t+4(1-t)=4+t$, minimised at $t=0$: $z^*=4$, $\bar x$ = leaves at 1. Rounding takes the four leaves, weight $4=\mathrm{OPT}$ (taking the centre costs 5).
2. Show the rounded cover need not be minimal and that deleting redundant vertices keeps the guarantee.
   **Solution.** In the 5-cycle example rounding returns all five vertices, yet any single vertex can be removed and the rest still covers. Removing vertices only lowers $w(C)$ and the cover property is checked edge by edge, so $w(C')\le w(C)\le2z^*$ still holds.
3. For set cover where each element lies in at most $f$ sets, state the LP, the rounding rule and the ratio.
   **Solution.** Minimise $\sum_S w_Sx_S$ subject to $\sum_{S\ni e}x_S\ge1$ for every element and $x\ge0$. Take every set with $\bar x_S\ge1/f$. Each element's constraint has at most $f$ terms summing to $\ge1$, so one is $\ge1/f$: feasible. Cost $\le\sum w_S\cdot f\bar x_S=f z^*\le f\cdot\mathrm{OPT}$.
4. Compute the integrality gap of the triangle with unit weights and of $K_4$.
   **Solution.** Triangle: $z^*=1.5$ (all $\tfrac12$; adding the constraints gives $\sum x\ge1.5$), OPT $=2$, gap $4/3$. $K_4$: summing the 6 edge constraints gives $3\sum x\ge6$, so $z^*\ge2$, achieved by all $\tfrac12$; OPT $=3$ (any two non-cover vertices would be an uncovered edge). Gap $3/2$.
5. Why can we not simply round the LP solution of a *maximum independent set* LP ($x_u+x_v\le1$) at $\tfrac12$ to get a 2-approximation?
   **Solution.** All-$\tfrac12$ is feasible for that LP on every graph, giving value $n/2$ even on $K_n$ where the optimum is 1; the gap is $n/2$, unbounded. Rounding "$\ge\tfrac12$ up" would also violate $x_u+x_v\le1$. The cover LP works because constraints are $\ge$ (covering) and rounding *up* preserves them.
