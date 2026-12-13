# LP Feasibility, Complementary Slackness & Integer LP

## What it is
Three foundational extensions of [the Simplex algorithm](#/simplex) from Chapter 29 problems:
1. **Linear Feasibility (`check_lp_feasibility`)**: Determine whether $\{x \ge 0 : Ax \le b\}$ is nonempty without an objective function.
2. **Complementary Slackness (`verify_complementary_slackness`)**: Certify mutual optimality of primal $x$ and dual $y$ solutions directly without solving again.
3. **Integer Linear Programming (`solve_ilp_branch_and_bound`)**: Find integral optima $x \in \mathbb{Z}_{\ge 0}^n$ via LP-relaxation branch-and-bound when fractional LP optima violate integrality constraints.

Throughout, the primal is $\max\{c^Tx : Ax \le b,\ x \ge 0\}$ and the dual is $\min\{b^Ty : A^Ty \ge c,\ y \ge 0\}$ ([duality](#/simplex)). The **primal slack** of constraint $i$ is $b_i - \sum_j a_{ij}x_j \ge 0$; the **dual slack** of variable $j$ is $\sum_i a_{ij}y_i - c_j \ge 0$.

## How it works
* **Feasibility**: Solve `max 0^T x s.t. Ax <= b, x >= 0` through two-phase `simplex`, delegating Phase-I auxiliary $x_0$ minimization cleanly.
* **Complementary slackness**: Primal $x$ and dual $y$ are both optimal if and only if they are feasible ($x \ge 0, Ax \le b, y \ge 0, A^T y \ge c$) and every active variable has zero dual slack ($x_j (\sum_i a_{ij} y_i - c_j) = 0$) while every positive dual variable marks a tight primal constraint ($y_i (b_i - \sum_j a_{ij} x_j) = 0$).
* **Branch-and-bound ILP**: Solve the continuous LP relaxation; if all $x_j$ are integer, update incumbent; otherwise pick a fractional variable $x_j$ and branch into two child LPs adding $x_j \le \lfloor x_j \rfloor$ and $x_j \ge \lceil x_j \rceil$, pruning subtrees whose LP upper bound cannot beat the best integer solution found so far.

```mermaid
flowchart TD
  LP["Solve continuous LP relaxation"] -->|"Infeasible or bound <= best"| Prune["Prune branch"]
  LP -->|"All variables integer"| Best["Update best integer solution"]
  LP -->|"Fractional x_j"| Branch["Branch x_j <= floor(x_j)  OR  x_j >= ceil(x_j)"]
```

## Feasibility and its certificate
With objective 0 simplex can only answer "optimal" (feasible) or "infeasible", never "unbounded"; all the work is the initialization phase, whose auxiliary optimum is 0 exactly when the system is feasible. A feasible $x$ certifies "yes". By **Farkas' lemma** (companion material) a "no" also has a certificate: a $y \ge 0$ with $A^Ty \ge 0$ and $b^Ty < 0$, since then $0 \le (A^Ty)^Tx = y^TAx \le y^Tb < 0$ for any feasible $x$ — impossible. Example: $x_1 + x_2 \le 1$, $-x_1 - x_2 \le -3$ with $y = (1,1)$: $A^Ty = (0,0)$, $b^Ty = -2$.

## Complementary slackness
**Theorem.** Let $x$ be primal feasible and $y$ dual feasible. Both are optimal if and only if
$$y_i\Big(b_i - \sum_j a_{ij}x_j\Big) = 0 \ \text{ for all } i \qquad\text{and}\qquad x_j\Big(\sum_i a_{ij}y_i - c_j\Big) = 0 \ \text{ for all } j.$$
In words: a constraint with slack has dual price 0, and a variable that is used has a tight dual constraint.

**Why.** For feasible $x, y$:
$$c^Tx \;\le\; \sum_j x_j \sum_i a_{ij}y_i \;=\; \sum_i y_i \sum_j a_{ij}x_j \;\le\; b^Ty.$$
The first gap equals $\sum_j x_j \cdot(\text{dual slack}_j)$ and the second $\sum_i y_i \cdot (\text{primal slack}_i)$; both are sums of nonnegative terms. By strong duality $x, y$ are both optimal iff $c^Tx = b^Ty$, i.e. iff both gaps are 0, i.e. iff every term is 0.

**Uses.** Verification in $O(mn)$ time without re-running simplex; recovering $y$ from an optimal $x$ (each $x_j > 0$ makes dual constraint $j$ tight, each slack primal constraint forces $y_i = 0$; solve the linear system); and primal–dual algorithms such as the [Hungarian algorithm](#/hungarian) and primal–dual approximation (compare [LP rounding for vertex cover](#/lp_rounding_vertex_cover)).

## Worked example 1: verify and recover a dual
Primal: maximise $2x_1 + 3x_2$ s.t. $x_1 + 2x_2 \le 8$, $3x_1 + 2x_2 \le 12$, $x_1 \le 3$ (solved on the [simplex page](#/simplex): optimum 13 at $(2,3)$).
* *Recover $y$.* Primal slacks at $x = (2,3)$: $8 - 8 = 0$, $12 - 12 = 0$, $3 - 2 = 1$, so $y_3 = 0$. Both $x_j > 0$, so both dual constraints are tight: $y_1 + 3y_2 + y_3 = 2$ and $2y_1 + 2y_2 = 3$. With $y_3 = 0$: $y_1 = 1.5 - y_2$, then $1.5 - y_2 + 3y_2 = 2$ gives $y_2 = 0.25$, $y_1 = 1.25$.
* *Verify.* $y \ge 0$ ✓; dual slacks $(1.25 + 0.75 - 2,\ 2.5 + 0.5 - 3) = (0, 0)$ ✓; all products zero ✓. Values: $c^Tx = 13 = 8(1.25) + 12(0.25) = b^Ty$.
* *A failing pair.* $x' = (3, 1.5)$ is feasible (slacks $2, 0, 0$) with value 10.5. With the same $y$, constraint 1 has slack 2 but $y_1 = 1.25$: the product $2.5 \ne 0$, so the pair is not optimal — indeed $13 - 10.5 = 2.5$, exactly the sum of the nonzero products.

## Integer linear programming
An **integer linear program** adds $x \in \mathbb{Z}^n$ to an LP. Its **LP relaxation** drops integrality; for a maximisation, $\text{LP value} \ge \text{ILP value}$ because every integer solution is also a relaxation solution. The ratio between them is the **integrality gap**. ILP is NP-hard (its decision version is NP-complete, even with 0/1 variables; see the [NP-completeness reductions](#/np_reductions)), while LP is in P — integrality is what makes it hard.

Rounding the LP optimum is not enough: the rounded point may be infeasible, or feasible but far from optimal. **Branch-and-bound** searches exactly:

```text
VISIT(A, b)                // start: best = -infinity, VISIT(original A, b)
    solve the LP relaxation max c.x, Ax <= b, x >= 0
    if infeasible: return                                  // prune
    let (v, x) be its optimum
    if v <= best: return                                   // prune by bound
    if x is integral: (best, xbest) = (v, x); return       // new incumbent
    pick j with x_j fractional
    VISIT(A + [x_j <= floor(x_j)])
    VISIT(A + [x_j >= ceil(x_j)])                          // written as -x_j <= -ceil(x_j)
```

**Why it is correct.** Every integer point of a node's region lies in exactly one child (no integer lies strictly between $\lfloor x_j \rfloor$ and $\lceil x_j \rceil$), so branching loses no integer solution. Pruning is safe: an infeasible node contains no solution, and a node whose relaxation value is $\le$ best contains no integer solution better than the incumbent. If the original relaxation's feasible region is bounded, the tree is finite.

## Worked example 2: a branch-and-bound tree
Maximise $3x_1 + 4x_2$ s.t. $2x_1 + 2x_2 \le 9$, $x_1 + 3x_2 \le 12$, $x \in \mathbb{Z}_{\ge 0}^2$.

```text
root          LP 17.25 at (0.75, 3.75)      branch on x1
├─ x1 <= 0    LP 16    at (0, 4)            integral: incumbent 16
└─ x1 >= 1    LP 17    at (1, 3.5)          branch on x2
   ├─ x2 <= 3 LP 16.5  at (1.5, 3)          branch on x1
   │  ├─ x1 <= 1  LP 15 at (1, 3)           prune (15 <= 16)
   │  └─ x1 >= 2  LP 16 at (2, 2.5)         prune (16 <= 16)
   └─ x2 >= 4  infeasible (x1 + 3x2 >= 13 > 12)
```

Answer: **16 at $(0, 4)$** ($8 \le 9$, $12 \le 12$). The root point solves $2x_1 + 2x_2 = 9$, $x_1 + 3x_2 = 12$ ($x_2 = 3.75$, $x_1 = 0.75$); rounding it gives $(1,4)$, infeasible since $2 + 8 > 9$. Refinement: with integer objective coefficients every integer solution has an integer value, so a bound can be rounded down — the node at 16.5 has bound 16 and could be pruned without its children.

## Complexity
* **Feasibility / Slackness check**: Same complexity as a Simplex solve ($O(mn)$ per certificate check).
* **Integer LP**: NP-hard in general; branch-and-bound prunes fractional regions using continuous upper bounds.

Precisely: *deciding* feasibility costs one LP solve, while *checking* a certificate (feasible point, Farkas vector, slackness pair) costs $O(mn)$. Branch-and-bound may visit $2^{\text{depth}}$ nodes, one LP solve each.

## When to use it
Use feasibility and complementary slackness to certify optimal primal/dual pairs or debug custom solvers, and branch-and-bound when decision variables represent indivisible discrete units (items, schedules, vehicles).

## In this implementation
Reuses `simplex::simplex` and `simplex::dual` across all three routines, validating slackness certificates on 60 random bounded LPs and matching ILP optima against exhaustive integer grid search.

Details from the code: `check_lp_feasibility(a, b)` runs simplex with $c = 0$ and returns a feasible $x$ or `None`. `verify_complementary_slackness(a, b, c, x, y, tol)` checks both feasibilities and all $m + n$ products within `tol`, in $O(mn)$. `solve_primal_dual_pair` gets $y$ by solving the dual LP. `solve_ilp_branch_and_bound` is the procedure above: depth-first, floor branch first, branching on the **first** fractional variable (tolerance $10^{-6}$), pruning when the relaxation value is at most the incumbent, recursion depth capped at 40. It returns 16 at $(0,4)$ on worked example 2; the demo shows LP 1.5 vs ILP 1 for $\max x_1 + x_2$, $2x_1 + 2x_2 \le 3$.

## Exam traps
* Complementary slackness needs **both** solutions feasible; the products being 0 for infeasible points proves nothing.
* The condition is "slack constraint ⇒ zero dual" and "positive variable ⇒ tight dual constraint", not the converses: a tight constraint may still have $y_i = 0$ (degeneracy).
* For maximisation, the LP relaxation is an **upper** bound on the ILP; prune a node when its bound is $\le$ the incumbent.
* Rounding an LP optimum can give an infeasible or a suboptimal integer point.

## Practice problems
**1.** For max $4x_1 + x_2$ s.t. $x_1 + x_2 \le 5$, $2x_1 - x_2 \le 4$, $x \ge 0$, use complementary slackness to get the dual optimum from the primal optimum $x = (3, 2)$.

**Solution.** Both $x_j > 0$, so both dual constraints are tight: $y_1 + 2y_2 = 4$ and $y_1 - y_2 = 1$. Subtracting, $3y_2 = 3$: $y_2 = 1$, $y_1 = 2$. Both primal constraints are tight ($5 = 5$, $6 - 2 = 4$), so no $y_i$ is forced to 0. Check: $y \ge 0$, value $5\cdot2 + 4\cdot1 = 14 = 4\cdot3 + 2$. ✓

**2.** Solve the 0/1 knapsack ILP max $8x_1 + 11x_2 + 6x_3$ s.t. $5x_1 + 7x_2 + 4x_3 \le 14$, $0 \le x_j \le 1$, $x_j$ integer, by branch-and-bound (branch on the first fractional variable, floor branch first).

**Solution.** Root: fill by value per weight ($1.6, 1.57, 1.5$): $(1, 1, 0.5)$, value 22; branch on $x_3$. $x_3 = 0$: $(1,1,0)$, 19, integral — incumbent. $x_3 = 1$: $(1, 5/7, 1)$, $\approx 21.86$; branch on $x_2$: $x_2 = 0$ gives $(1,0,1)$, 14, prune; $x_2 = 1$ gives $(0.6, 1, 1)$, 21.8; branch on $x_1$: $x_1 = 0$ gives 17, prune; $x_1 = 1$ is infeasible (weight 16). Optimum **19** (items 1 and 2); the repo's procedure follows the same tree.

**3.** A student claims $x = (0, 4)$ and $y = (0, 4/3)$ are optimal for max $3x_1 + 4x_2$ s.t. $2x_1 + 2x_2 \le 9$, $x_1 + 3x_2 \le 12$ (the **LP**, not the ILP). Check with complementary slackness.

**Solution.** Primal feasibility: $8 \le 9$, $12 \le 12$ ✓. Dual feasibility: $2y_1 + y_2 = 4/3 \ge 3$? No — $4/3 < 3$, so $y$ is not dual feasible and the test fails at the first step. (Indeed the LP optimum is 17.25 at $(0.75, 3.75)$, not 16; $(0,4)$ is optimal only for the integer program.)
