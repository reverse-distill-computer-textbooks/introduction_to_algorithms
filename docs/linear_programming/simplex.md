# The Simplex Algorithm & Duality

## What it is
A **linear program** optimises a linear objective subject to linear inequality constraints. The standard form used in the book is: maximise `Σ cⱼxⱼ` subject to `Ax ≤ b`, `x ≥ 0`. LP models an enormous range of problems — [shortest paths](#/difference_constraints), [maximum flow](#/ford_fulkerson), matching, resource allocation — and the **simplex algorithm** (Dantzig, 1947) is the classic method. Chapter 29 was added in the 2nd edition; the 4th edition keeps the idea but drops the detailed pivoting sections.

**Vocabulary.** An LP is **infeasible** (no $x \ge 0$ with $Ax \le b$), **unbounded** ($c^Tx$ unbounded above on feasible points), or has a finite **optimal value** — exactly one of the three. Any LP can be put into standard form (min → max of $-c^Tx$, $\ge$ → negate, $=$ → two $\le$, free variable → difference of two nonnegative ones); the [chapter overview](#/topic/linear_programming) has the conversion table and the geometry.

## How it works
* The feasible region is a convex polytope; if an optimum exists, it is attained at a **vertex**, which corresponds to a **basic feasible solution**.
* **Slack form**: introduce slack variables `x_{n+i} = bᵢ − Σ aᵢⱼxⱼ ≥ 0`. Variables on the left are *basic*, those on the right *nonbasic* (set to 0).
* **PIVOT**: pick a nonbasic variable with a positive objective coefficient (the *entering* variable), the tightest constraint limits how far it can grow (the *leaving* variable); rewrite the system exchanging their roles. Each pivot moves to an adjacent vertex with no worse objective.
* Terminate when no coefficient is positive (optimal) or no constraint limits the entering variable (**unbounded**). **Bland's rule** (always choose the smallest index) prevents cycling on degenerate vertices.
* **INITIALIZE-SIMPLEX**: if some `bᵢ < 0` the origin is infeasible; solve the auxiliary LP "minimise `x₀`" with an extra variable `x₀` to find a feasible start or prove **infeasibility**.
* **Duality**: every LP (primal) has a dual `min bᵀy, Aᵀy ≥ c, y ≥ 0`. **Strong duality** says that their optimal values are equal; the simplex tableau yields the dual solution for free.

```mermaid
flowchart LR
  I["INITIALIZE-SIMPLEX<br/>(feasible basic solution?)"] --> P{"entering variable<br/>with positive coefficient?"}
  P -- yes --> L{"tight constraint?"}
  L -- yes --> PV["PIVOT"] --> P
  L -- no --> U(["unbounded"])
  P -- no --> O(["optimal"])
  I -- "no feasible start" --> F(["infeasible"])
```

**Slack form in general** ($B$ = $m$ basic, $N$ = $n$ nonbasic variables):
$$z = v + \sum_{j \in N} c_j' x_j, \qquad x_i = b_i' - \sum_{j \in N} a_{ij}' x_j \quad (i \in B).$$
Its **basic solution** sets the nonbasic variables to 0 ($x_i = b_i'$, $z = v$); it is **feasible** when all $b_i' \ge 0$.

```text
SIMPLEX(slack form with a feasible basic solution)
    loop
        choose entering e in N with c'_e > 0       // none: OPTIMAL, value v
        for each basic i with a'_ie > 0
            ratio_i = b'_i / a'_ie                  // how far x_e can grow
        if no such i: return UNBOUNDED
        choose leaving l with the smallest ratio   // ties: smallest index (Bland)
        PIVOT(l, e)

PIVOT(l, e)
    solve row l for x_e:  x_e = b'_l/a'_le - sum_{j != e} (a'_lj/a'_le) x_j - (1/a'_le) x_l
    substitute this expression for x_e into every other row and into z
    swap: e becomes basic, l becomes nonbasic
```

## Worked example
Maximise $2x_1 + 3x_2$ subject to $x_1 + 2x_2 \le 8$, $3x_1 + 2x_2 \le 12$, $x_1 \le 3$, $x_1, x_2 \ge 0$.

Initial slack form (basic solution $x = (0,0)$, $z = 0$):
```text
z  =      2x1 + 3x2
x3 =  8 -  x1 - 2x2
x4 = 12 - 3x1 - 2x2
x5 =  3 -  x1
```
**Pivot 1** (largest coefficient rule): $x_2$ enters. Ratios: $x_3$: $8/2 = 4$; $x_4$: $12/2 = 6$; $x_5$ does not contain $x_2$. $x_3$ leaves; from its row $x_2 = 4 - \tfrac12 x_1 - \tfrac12 x_3$. Substituting:
```text
z  = 12 + 0.5x1 - 1.5x3
x2 =  4 - 0.5x1 - 0.5x3
x4 =  4 -   2x1 +    x3
x5 =  3 -    x1
```
Basic solution $(x_1,x_2) = (0,4)$, $z = 12$.
**Pivot 2**: $x_1$ is the only positive coefficient. Ratios: $x_2$: $4/0.5 = 8$; $x_4$: $4/2 = 2$; $x_5$: $3$. $x_4$ leaves: $x_1 = 2 + \tfrac12 x_3 - \tfrac12 x_4$.
```text
z  = 13 - 1.25x3 - 0.25x4
x1 =  2 +  0.5x3 -  0.5x4
x2 =  3 - 0.75x3 + 0.25x4
x5 =  1 -  0.5x3 +  0.5x4
```
All objective coefficients are negative: **optimal value 13 at $(x_1, x_2) = (2, 3)$**. Check: $2 + 6 = 8 \le 8$, $6 + 6 = 12 \le 12$, $2 \le 3$; objective $4 + 9 = 13$. Vertices visited: $(0,0) \to (0,4) \to (2,3)$ (Bland's rule takes a longer path, practice problem 1).

**Dual solution for free.** The final objective row is $z = 13 - 1.25x_3 - 0.25x_4 - 0x_5$. $y_i = -(\text{coefficient of slack } x_{n+i})$ gives $y = (1.25, 0.25, 0)$: dual feasible ($y_1 + 3y_2 + y_3 = 2 \ge 2$, $2y_1 + 2y_2 = 3 \ge 3$) with value $8y_1 + 12y_2 + 3y_3 = 13$, as strong duality promises.

## Initialization
If some $b_i < 0$, the origin is infeasible. Solve the **auxiliary LP** $\max -x_0$ s.t. $\sum_j a_{ij}x_j - x_0 \le b_i$, $x, x_0 \ge 0$: it is always feasible ($x_0$ large), and **the original LP is feasible iff its optimum is 0** (points with $x_0 = 0$ are exactly the original feasible points). One special pivot — $x_0$ enters, the row with the most negative $b_i$ leaves — gives a feasible slack form; then ordinary simplex runs. If the optimum is 0, pivot $x_0$ out of the basis if needed, delete it and restore the original objective in terms of the current nonbasic variables; otherwise report **infeasible**.

*Small example* (this repo's demo): maximise $-x_1 - x_2$ subject to $-x_1 - x_2 \le -2$. Auxiliary row: $x_3 = -2 + x_1 + x_2 + x_0$. Special pivot ($x_0$ enters, $x_3$ leaves): $x_0 = 2 - x_1 - x_2 + x_3$, auxiliary objective $-x_0 = -2 + x_1 + x_2 - x_3$. Now $x_1$ enters, $x_0$ leaves: $x_1 = 2 - x_2 + x_3 - x_0$, auxiliary objective $= -x_0$, optimum 0 ⇒ feasible. Drop $x_0$; the original objective becomes $-x_1 - x_2 = -2 - x_3$, already optimal: value $-2$ at $(2, 0)$.

## Correctness and termination
* **Feasibility is preserved**: $x_e$ grows only until the first basic variable reaches 0 (minimum ratio), so all $b'_i$ stay $\ge 0$; pivots are invertible rewritings, so every slack form describes the same LP.
* **Optimality test**: if all $c'_j \le 0$, every feasible $x$ has $z = v + \sum_j c'_jx_j \le v$. **Unboundedness**: if no row limits $x_e$, raising $x_e$ alone stays feasible and increases $z$ forever.
* **Termination**: $z$ never decreases (it rises by $c'_e \cdot \text{ratio} \ge 0$). A ratio of 0 is a **degenerate** pivot (new basis, same point); such pivots can **cycle**. **Bland's rule** (smallest index for entering and for leaving) never cycles, so no basis repeats and simplex stops within $\binom{n+m}{m}$ pivots, the number of possible bases.

## Duality
The dual of $\max\{c^Tx : Ax \le b,\ x \ge 0\}$ is $\min\{b^Ty : A^Ty \ge c,\ y \ge 0\}$. **Weak duality**: $c^Tx \le (A^Ty)^Tx = y^T(Ax) \le y^Tb$ for feasible $x, y$. **Strong duality** (proved by simplex): at termination $z = v + \sum_j c'_j x_j$ with all $c'_j \le 0$; setting $y_i = -c'_{n+i}$ and comparing coefficients of this identity with $z = c^Tx$ shows $A^Ty \ge c$, $y \ge 0$ and $b^Ty = v$. The general construction rules, the table of possible primal/dual outcomes and [complementary slackness](#/ilp_complementary_slackness) are in the [overview](#/topic/linear_programming).

## Complexity
Exponential in the worst case (Klee–Minty cubes) but fast in practice, typically `O(m)`–`O(m·n)` pivots; polynomial-time alternatives are the ellipsoid and interior-point methods.

A pivot costs $\Theta(mn)$ time on an $(m+1)\times(n+1)$ tableau. On Klee–Minty cubes the largest-coefficient rule visits all $2^n$ vertices; no pivot rule is known to be polynomial. The ellipsoid (1979) and interior-point (1984 onward) methods are polynomial, so **LP is in P**.

## When to use it
Production planning, diet and blending problems, network flows, portfolio optimisation, and LP relaxations inside branch-and-bound and [approximation algorithms](#/lp_rounding_vertex_cover). The [Hungarian algorithm](#/hungarian) is a specialised primal–dual method for assignment LPs.

## In this implementation
A tableau-based simplex with Bland's rule and a two-phase start; `dual` builds the dual LP so strong duality can be checked numerically. Tests use the book's example (optimum 28 at `(8, 4, 0)`), infeasible/unbounded cases, vertex enumeration for 2-variable LPs and the duality gap.

From the code: `simplex(a, b, c)` returns `LpOptimal(value, x)`, `LpUnbounded()` or `LpInfeasible()`. The tableau carries the $x_0$ column and an auxiliary objective row; if the smallest $b_i$ is negative it makes the special pivot on that row, runs phase 1, reports infeasibility if the auxiliary optimum is below 0, and pivots $x_0$ out of the basis before phase 2. Entering and leaving choices use smallest index (Bland's rule), tolerance $10^{-9}$. `dual(a, b, c)` returns the dual as $\max -b^Ty$ s.t. $-A^Ty \le -c$ (so negate its value); the demo prints dual value 28 at $y = (0, 1/6, 2/3)$.

## Exam traps
* The leaving variable minimises $b'_i/a'_{ie}$ over rows with $a'_{ie} > 0$ **only**; other rows never limit $x_e$.
* A degenerate pivot changes the basis, not the point; cycling can only happen through such pivots.
* "No positive coefficient" means optimal; "no limiting row" means unbounded. Do not confuse them.
* Read the dual solution with a minus sign: $y_i = -c'_{n+i}$ of the slack variable of constraint $i$.
* Simplex is not polynomial in the worst case, yet LP is in P.

## Practice problems
**1.** Solve the worked example with Bland's rule and list the pivots.

**Solution.** (1) $x_1$ enters; ratios $8, 4, 3$: $x_5$ leaves; $z = 6 + 3x_2 - 2x_5$, $x_3 = 5 - 2x_2 + x_5$, $x_4 = 3 - 2x_2 + 3x_5$. (2) $x_2$ enters; ratios $2.5, 1.5$: $x_4$ leaves; $z = 10.5 - 1.5x_4 + 2.5x_5$, $x_3 = 2 + x_4 - 2x_5$, $x_1 = 3 - x_5$. (3) $x_5$ enters; ratios 1 ($x_3$) and 3 ($x_1$); $x_2$'s row does not limit it: $x_3$ leaves; $z = 13 - 1.25x_3 - 0.25x_4$. Optimal after three pivots, 13 at $(2,3)$.

**2.** Run simplex on: maximise $x_1 + x_2$ subject to $x_1 - x_2 \le 1$, $-x_1 + x_2 \le 2$.

**Solution.** $x_1$ enters; $x_3 = 1 - x_1 + x_2$ limits it (ratio 1), $x_4 = 2 + x_1 - x_2$ does not. After the pivot: $x_1 = 1 + x_2 - x_3$, $z = 1 + 2x_2 - x_3$, $x_4 = 3 - x_3$. Now $x_2$ enters, but its coefficients in the rows of $x_1$ ($+1$) and $x_4$ (0) never decrease them: no limiting row, so the LP is **unbounded** (e.g. $x = (1+t, t)$ is feasible with $z = 1 + 2t$).

**3.** Show that the auxiliary LP for $\{x_1 + x_2 \le 1,\ -x_1 - x_2 \le -3,\ x \ge 0\}$ has a negative optimum.

**Solution.** Adding the auxiliary rows $x_1 + x_2 - x_0 \le 1$ and $-x_1 - x_2 - x_0 \le -3$ gives $-2x_0 \le -2$, so $x_0 \ge 1$ at every feasible point and the optimum of $-x_0$ is $-1 < 0$ (attained at $(x_1, x_2, x_0) = (2, 0, 1)$): infeasible.
