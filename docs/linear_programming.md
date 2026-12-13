# Linear Programming

## Introduction
Imagine running a factory or scheduling delivery trucks with limited budgets, fuel, and hours, trying to maximize profit while respecting dozens of linear inequalities (`2x + 3y <= 100`, `x >= 0`). **Linear Programming (LP)** (CLRS Ch. 29, introduced in 2e) is the universal modeling language for continuous optimization. Better yet: once you know LP, you get **Duality** (an algebraic proof that your answer really is optimal!) and a crisp contrast between easy fractional LPs and NP-hard Integer LPs.

## Learning outcomes
After this chapter you should be able to:
* convert any linear program to standard form and to slack form, and model a word problem or a graph problem as an LP;
* explain the geometry (convex feasible region, optima at vertices, basic feasible solutions) and the three possible outcomes: infeasible, unbounded, finite optimum;
* run the simplex method by hand: choose entering and leaving variables, pivot, detect optimality and unboundedness, initialize with an auxiliary LP, and explain degeneracy, cycling and Bland's rule;
* write the dual of any LP, prove weak duality, state strong duality, read a dual solution off the final simplex form, and use complementary slackness;
* explain why integer programming is hard, what an LP relaxation and an integrality gap are, and how branch-and-bound works.

## What Problem Is It Solving?
- **Optimize a linear objective under linear inequalities:** Maximize $c^T x$ subject to $Ax \le b$ and $x \ge 0$, or determine whether any feasible $x$ exists at all ([Simplex Algorithm & Duality](#/simplex), [LP Feasibility](#/ilp_complementary_slackness)).
- **Express classic graph problems declaratively:** Formulate Shortest Paths, Max Flow, and Min-Cost Flow directly as linear programs without inventing custom algorithms ([LP Graph Formulations](#/lp_formulations)).
- **Certify optimality & handle integer variables:** Check optimality in $O(mn)$ using dual prices ([Complementary Slackness](#/ilp_complementary_slackness)) or enforce whole-number decisions via Branch-and-Bound ([Integer LP](#/ilp_complementary_slackness)).

```mermaid
flowchart LR
  P{"Are variables continuous reals\nor restricted to integers?"} -->|Continuous x ∈ Rⁿ| LP["Linear Program\nSimplex (fast in practice) or Interior Point (poly worst-case)"]
  P -->|Integer x ∈ Zⁿ| ILP["Integer Linear Program (NP-hard!)\nBranch-and-Bound over LP relaxations"]
```

## Algorithms & Trade-Offs

| Method | Complexity | Guarantees | Key Trade-Off |
|---|---|---|---|
| [Simplex Algorithm](#/simplex) | Exponential worst-case (Klee-Minty cubes), polynomial smoothed / fast in practice | Exact rational/float optimum + dual multipliers | Walks edges of the feasible polytope vertex-to-vertex. Incredibly fast on real-world sparse LPs, **but** poor pivot rules can cycle (Bland's rule prevents cycling) and pathological polytopes take exponential steps. |
| [LP Formulations](#/lp_formulations) vs. Dedicated Graph Algorithms | Polynomial (via LP solver) vs. $O((V+E)\lg V)$ or $O(VE^2)$ | Exact same optimal values (by total unimodularity!) | Writing Max Flow or Min-Cost Flow as an LP takes 10 lines and handles arbitrary extra side-constraints effortlessly, **but** specialized combinatorial algorithms ([Dijkstra](#/dijkstra), [Push-Relabel](#/push_relabel)) are orders of magnitude faster on pure graph instances. |
| **LP Relaxation** vs. [Branch-and-Bound ILP](#/ilp_complementary_slackness) | Polynomial vs. Exponential worst-case | LP gives upper bound; ILP gives exact integer optimum | Rounding a fractional LP solution (`x = 0.5`) doesn't always give an optimal—or even valid—integer solution (integrality gap!). Branch-and-bound uses LP relaxations to prune huge chunks of the integer search tree. |
| [Complementary Slackness](#/ilp_complementary_slackness) | $O(mn)$ verification | Necessary & sufficient optimality certificate | Given candidate primal $x$ and dual $y$, checks in linear time whether slack $\times$ dual variable $= 0$—giving an airtight proof of optimality (and the foundation of primal-dual approximation!). |

## Quick Rules of Thumb for CS Students
- **Every LP has a twin Dual LP:** By Strong Duality, if the primal maximizes profit (`<=` constraints), the dual minimizes resource shadow prices (`>=` constraints) with the **exact same optimal value**.
- **Magic property of flow matrices:** For [Shortest Paths and Max Flow](#/lp_formulations) with integer capacities, the LP vertices are *automatically integers* (total unimodularity)—no branch-and-bound needed!
- **Continuous vs. Integer is the P vs. NP boundary:** Linear Programming is in $\mathbf{P}$; adding the innocent requirement `$x_i \in \{0, 1\}$` turns it into Integer Programming, which is **NP-complete**.

**Edition note.** The 2nd and 3rd editions develop the simplex algorithm in full (slack form, pivoting, initialization, the duality proof). The 4th edition keeps the chapter on formulations and duality but no longer walks through the pivoting details; the simplex material here is still the standard way to understand why duality holds.

## Forms of a linear program
**Standard form:** maximise $c^Tx$ subject to $Ax \le b$, $x \ge 0$, with $A \in \mathbb{R}^{m\times n}$. Any LP converts to it:

| given | replace by |
|---|---|
| minimise $c^Tx$ | maximise $-c^Tx$ |
| $a^Tx \ge \beta$ | $-a^Tx \le -\beta$ |
| $a^Tx = \beta$ | $a^Tx \le \beta$ and $-a^Tx \le -\beta$ |
| $x_j$ free (no sign constraint) | $x_j = x_j' - x_j''$ with $x_j', x_j'' \ge 0$ |
| $x_j \le 0$ | $x_j = -x_j'$ with $x_j' \ge 0$ |

**Slack form:** add one slack variable per constraint, $x_{n+i} = b_i - \sum_j a_{ij}x_j \ge 0$. Then every constraint is an equation plus nonnegativity, and the objective is written $z = v + \sum_{j \in N} c_j x_j$ in terms of the **nonbasic** variables $N$; the $m$ **basic** variables $B$ appear on the left of the equations.

**Modelling tricks** (companion material). To minimise $\max_k a_k^Tx$, add a variable $t$, minimise $t$, and require $t \ge a_k^Tx$ for every $k$. To minimise $\sum_i |e_i|$ with $e_i$ linear in $x$, write $e_i = e_i^+ - e_i^-$ with both parts nonnegative and minimise $\sum_i (e_i^+ + e_i^-)$. These keep the model linear.

## Geometry and the fundamental theorem
* Each constraint $a_i^Tx \le b_i$ is a half-space; the **feasible region** is their intersection, a convex polyhedron (possibly empty or unbounded).
* A linear objective's level sets are parallel hyperplanes; pushing them in the direction $c$ until they leave the region shows that if a finite optimum exists, one is attained at a **vertex** (a point where $n$ linearly independent constraints are tight).
* Vertices correspond to **basic feasible solutions**: choose $m$ basic variables, set the $n$ nonbasic ones to 0, solve for the rest; if all are $\ge 0$ the point is a vertex. There are at most $\binom{n+m}{m}$ of them.
* **Fundamental theorem of LP:** every LP is exactly one of infeasible, unbounded, or has a finite optimal value attained at a basic feasible solution.
* Convexity makes local optima global, which is why a method that only walks to better neighbouring vertices (simplex) can stop at the first vertex with no improving neighbour.

## The simplex method in one page
Repeat on a feasible slack form:
1. **Entering variable**: a nonbasic $x_e$ with positive objective coefficient. If none, the current basic solution is **optimal** (every feasible point has $z = v + \sum c_jx_j \le v$ because all $c_j \le 0$ and $x \ge 0$).
2. **Leaving variable**: among rows where $x_e$ has a positive coefficient $a_{ie}$ (in the form $x_i = b_i - \sum a_{ij}x_j$), the one with the smallest ratio $b_i/a_{ie}$ — the first basic variable to reach 0 as $x_e$ grows. If there is no such row, the LP is **unbounded**.
3. **Pivot**: solve the leaving row for $x_e$ and substitute everywhere. The objective rises by $c_e \cdot b_l/a_{le} \ge 0$.

**Degeneracy**: a zero ratio gives a pivot that changes the basis but not the point. Degenerate pivots can **cycle**. **Bland's rule** (smallest index for both choices) never cycles, so simplex terminates within $\binom{n+m}{m}$ pivots.

**Initialization**: if some $b_i < 0$, solve the auxiliary LP $\max -x_0$ s.t. $Ax - x_0\mathbf{1} \le b$, $x, x_0 \ge 0$, starting with one special pivot ($x_0$ enters, the most negative row leaves). The original LP is feasible iff the auxiliary optimum is 0.

**Cost**: a pivot is $\Theta(mn)$ arithmetic. The number of pivots is usually small but can be exponential (Klee–Minty cubes for the largest-coefficient rule). LP is nevertheless in P: the ellipsoid method (1979) and interior-point methods (1984 onward) run in time polynomial in the bit length of the input. The [simplex page](#/simplex) has a fully worked example.

## Duality
**Construction.** For a maximisation primal, each primal constraint gets a dual variable and each primal variable a dual constraint:

| primal (max $c^Tx$) | dual (min $b^Ty$) |
|---|---|
| constraint $i$: $a_i^Tx \le b_i$ | $y_i \ge 0$ |
| constraint $i$: $a_i^Tx = b_i$ | $y_i$ free |
| constraint $i$: $a_i^Tx \ge b_i$ | $y_i \le 0$ |
| variable $x_j \ge 0$ | constraint $j$: $\sum_i a_{ij}y_i \ge c_j$ |
| variable $x_j$ free | constraint $j$: $\sum_i a_{ij}y_i = c_j$ |
| variable $x_j \le 0$ | constraint $j$: $\sum_i a_{ij}y_i \le c_j$ |

For standard form this gives $\min\{b^Ty : A^Ty \ge c,\ y \ge 0\}$. The dual of the dual is the primal.

**Weak duality**: for feasible $x, y$, $c^Tx \le y^TAx \le b^Ty$. Any dual feasible $y$ is an upper bound certificate; equal values prove optimality of both.

**Strong duality**: if either has a finite optimum, both do and the optimal values are equal. The simplex method proves it constructively: at termination $y_i = -(\text{objective coefficient of slack } x_{n+i})$ is dual feasible with $b^Ty = v$.

| primal \ dual | finite optimum | unbounded | infeasible |
|---|---|---|---|
| finite optimum | possible (equal values) | impossible | impossible |
| unbounded | impossible | impossible | possible |
| infeasible | impossible | possible | possible |

**Complementary slackness**: feasible $x, y$ are both optimal iff $y_i \cdot(\text{slack of primal constraint } i) = 0$ for all $i$ and $x_j\cdot(\text{slack of dual constraint } j) = 0$ for all $j$ ([details](#/ilp_complementary_slackness)).

**Economic meaning.** In a production LP ($b$ = resources, $c$ = profits), $y_i$ is the **shadow price** of resource $i$: the rate at which the optimal profit grows per extra unit of $b_i$ (as long as the optimal basis does not change). Complementary slackness then says that a resource left over has price 0, and a product actually made earns exactly the value of the resources it consumes.

**Farkas' lemma** (the feasibility version of duality): exactly one of $\{x \ge 0: Ax \le b\}$ and $\{y \ge 0 : A^Ty \ge 0,\ b^Ty < 0\}$ is nonempty. A vector $y$ of the second kind is a short proof of infeasibility: it combines the constraints into $0 \le$ (negative number).

## Formulating problems as LPs
Three questions: what are the **variables**, what is the linear **objective**, what are the linear **constraints**? Key formulations ([details and worked examples](#/lp_formulations)):
* **Shortest path** $s \to t$: either minimise $\sum w_ex_e$ over a unit $s$–$t$ flow, or maximise $d_t$ subject to $d_v \le d_u + w(u,v)$ and $d_s = 0$. They are duals; the second is a system of [difference constraints](#/difference_constraints).
* **Maximum flow**: maximise net flow out of $s$ subject to $0 \le f_e \le c_e$ and conservation; its dual is a fractional min cut ([max-flow min-cut](#/ford_fulkerson)).
* **Minimum-cost flow**: minimise $\sum a_ef_e$ for a flow of value $d$ ([min-cost flow](#/min_cost_flow)).
* **Multicommodity flow**: one flow variable per commodity per edge with joint capacities; LP is the only known polynomial method.
* **Bipartite matching / assignment**: $x_{uv} \in [0,1]$, degree constraints $\le 1$; integral by total unimodularity ([Hungarian algorithm](#/hungarian), [matching](#/maximum_bipartite_matching)).

**Total unimodularity** (companion material): if every square submatrix of $A$ has determinant in $\{0, \pm1\}$ and $b$ is integral, every vertex of $\{x: Ax \le b\}$ is integral. Directed-graph incidence matrices and bipartite-graph incidence matrices have this property, which explains why flow and bipartite matching LPs have integer optima while general ILPs do not.

## Integer programming and relaxations
Adding $x \in \mathbb{Z}^n$ makes the problem NP-hard (0/1 ILP is NP-complete; see [NP reductions](#/np_reductions)). The **LP relaxation** drops integrality and gives a bound (upper bound for maximisation). Two ways to use it:
* **Exactly**: [branch-and-bound](#/ilp_complementary_slackness) splits on a fractional variable ($x_j \le \lfloor x_j^*\rfloor$ or $x_j \ge \lceil x_j^* \rceil$) and prunes subproblems whose relaxation bound is no better than the best integer solution found.
* **Approximately**: solve the relaxation and round. For weighted vertex cover, rounding every $x_v \ge 1/2$ up gives a cover of weight at most twice the LP optimum, hence at most twice the integer optimum ([LP rounding](#/lp_rounding_vertex_cover)); the integrality gap limits what any such rounding can prove.

## How the topics fit together
* Modelling ([formulations](#/lp_formulations)) produces an LP → [simplex](#/simplex) solves it (or reports infeasible/unbounded) → the final slack form also gives the dual → [complementary slackness](#/ilp_complementary_slackness) certifies the pair.
* Integrality requirements turn the LP into an ILP → relaxation + branch-and-bound (exact) or rounding (approximate, see [approximation algorithms](#/topic/approximation)).
* Graph algorithms from earlier chapters are fast special-purpose LP solvers: [Bellman–Ford](#/bellman_ford) solves the shortest-path dual, [Ford–Fulkerson](#/ford_fulkerson) proves max-flow = min-cut as a duality theorem, the [Hungarian algorithm](#/hungarian) is a primal–dual method.

## Common mistakes and exam traps
* **Leaving variable**: only rows with a **positive** coefficient of the entering variable take part in the ratio test.
* **Optimal vs unbounded**: "no positive objective coefficient" means optimal; "entering variable not limited by any row" means unbounded.
* **Dual signs**: an equality constraint gives a **free** dual variable; a free primal variable gives an **equality** dual constraint; for standard form the dual of $\max/\le/x\ge0$ is $\min/\ge/y\ge0$.
* **Reading the dual off the tableau** uses a minus sign: $y_i = -c'_{n+i}$.
* **Weak duality direction**: for a maximisation primal, every dual feasible value is an **upper** bound.
* **Infeasible primal does not imply unbounded dual**: both can be infeasible.
* **Degenerate pivots** leave the objective unchanged; cycling is possible only through them.
* **Simplex is exponential in the worst case, but LP is in P** (ellipsoid, interior point).
* **ILP vs LP**: the relaxation bounds the ILP; rounding may be infeasible or poor; branching constraints exclude the open interval $(\lfloor x_j^*\rfloor, \lceil x_j^*\rceil)$.
* **Standard-form conversions**: equality → two inequalities; free variable → difference of two nonnegative variables; min → max of the negation.

## Cheat sheet
| item | statement |
|---|---|
| standard form | $\max c^Tx$, $Ax \le b$, $x \ge 0$ |
| slack form | $x_{n+i} = b_i - \sum_j a_{ij}x_j$, $z = v + \sum_{j\in N} c_jx_j$ |
| basic solution | nonbasic $= 0$; feasible iff all $b_i \ge 0$ |
| entering / leaving | $c_e > 0$ / $\min\{b_i/a_{ie} : a_{ie} > 0\}$ |
| optimal / unbounded | all $c_j \le 0$ / no row limits $x_e$ |
| anti-cycling | Bland: smallest index for entering and leaving |
| number of bases | $\le \binom{n+m}{m}$ |
| pivot cost | $\Theta(mn)$ |
| auxiliary LP | $\max -x_0$, $Ax - x_0\mathbf 1 \le b$; feasible iff optimum 0 |
| dual of standard form | $\min b^Ty$, $A^Ty \ge c$, $y \ge 0$ |
| weak / strong duality | $c^Tx \le b^Ty$ / equal optima |
| dual from final form | $y_i = -c'_{n+i}$ |
| complementary slackness | $y_i\,(b - Ax)_i = 0$, $x_j\,(A^Ty - c)_j = 0$ |
| Farkas | $\exists x\ge0: Ax\le b$ xor $\exists y \ge 0: A^Ty \ge 0, b^Ty<0$ |
| complexity | simplex worst case exponential; LP $\in$ P; ILP NP-hard |
| integrality | TU matrix + integral $b$ ⇒ integral vertices |

## Practice problems
**1.** Solve graphically: maximise $x_1 + 2x_2$ subject to $x_1 + x_2 \le 4$, $-x_1 + x_2 \le 2$, $x_1 \le 3$, $x \ge 0$. List all vertices.

**Solution.** Vertices: $(0,0)$ value 0; $(3,0)$ value 3; $(3,1)$ (on $x_1 = 3$ and $x_1 + x_2 = 4$) value 5; $(1,3)$ (on $x_1 + x_2 = 4$ and $-x_1 + x_2 = 2$: adding gives $2x_2 = 6$) value 7; $(0,2)$ value 4. The optimum is **7 at $(1,3)$**.

**2.** Write the dual of problem 1 and find its optimum with complementary slackness.

**Solution.** Dual: minimise $4y_1 + 2y_2 + 3y_3$ s.t. $y_1 - y_2 + y_3 \ge 1$, $y_1 + y_2 \ge 2$, $y \ge 0$. At $x = (1,3)$ constraint 3 has slack ($1 < 3$), so $y_3 = 0$; $x_1, x_2 > 0$, so both dual constraints are tight: $y_1 - y_2 = 1$, $y_1 + y_2 = 2$, giving $y = (1.5, 0.5, 0)$. Dual value $6 + 1 = 7$, equal to the primal: both optimal.

**3.** Write the dual of: maximise $3x_1 - x_2$ s.t. $x_1 + x_2 = 2$, $x_1 - 2x_2 \le 1$, $x_1 \ge 0$, $x_2$ free. Solve both.

**Solution.** Using the table: $y_1$ (equality) is free, $y_2 \ge 0$; $x_1 \ge 0$ gives $y_1 + y_2 \ge 3$; $x_2$ free gives $y_1 - 2y_2 = -1$. Dual: minimise $2y_1 + y_2$. Primal: $x_2 = 2 - x_1$, so $x_1 - 2(2 - x_1) \le 1$ gives $x_1 \le 5/3$, and the objective $4x_1 - 2$ peaks at $x_1 = 5/3$: value $14/3$ at $(5/3, 1/3)$. Dual: $y_1 = 2y_2 - 1$; the inequality becomes $3y_2 \ge 4$; the objective $5y_2 - 2$ is smallest at $y_2 = 4/3$: value $14/3$ at $(5/3, 4/3)$. Equal. ✓

**4.** A bakery makes bread (profit 3 per batch, uses 2 kg flour and 1 oven hour) and cake (profit 5, uses 1 kg flour and 3 oven hours). It has 10 kg flour and 12 oven hours. Formulate, solve, and interpret the dual.

**Solution.** Maximise $3b + 5c$ s.t. $2b + c \le 10$, $b + 3c \le 12$, $b, c \ge 0$. Vertices: $(0,0)$: 0; $(5,0)$: 15; $(0,4)$: 20; intersection: $c = 10 - 2b$, $b + 30 - 6b = 12$, $b = 3.6$, $c = 2.8$: $10.8 + 14 = 24.8$. Optimum 24.8. Dual: minimise $10y_1 + 12y_2$ s.t. $2y_1 + y_2 \ge 3$, $y_1 + 3y_2 \ge 5$; both tight (both products made): $y_1 = 0.8$, $y_2 = 1.4$, value $8 + 16.8 = 24.8$. Shadow prices: one extra kg of flour is worth 0.8 profit, one extra oven hour 1.4 (while the same two constraints stay binding).

**5.** Model and solve: choose a real $x$ minimising $\max(|x - 1|, |x - 5|)$.

**Solution.** Minimise $t$ subject to $t \ge x - 1$, $t \ge 1 - x$, $t \ge x - 5$, $t \ge 5 - x$ (with $x, t \ge 0$ here harmless). The two binding constraints at the optimum are $t \ge 5 - x$ and $t \ge x - 1$; equality in both gives $x = 3$, $t = 2$. Any other $x$ makes one distance larger than 2. (The repo's simplex, on the negated objective, returns $-2$ at $(x,t) = (3,2)$.)

**6.** Prove that $\{x \ge 0 : x_1 + 2x_2 \le 2,\ -x_1 \le -3\}$ is empty by giving a Farkas vector.

**Solution.** Take $y = (1, 1)$. Then $A^Ty = (1 - 1,\ 2 + 0) = (0, 2) \ge 0$ and $b^Ty = 2 - 3 = -1 < 0$. Adding the two constraints gives $2x_2 \le -1$, impossible for $x_2 \ge 0$. Hence infeasible.

**7.** For the LP of problem 1 with Bland's rule, how many pivots does simplex make from the origin? Bound the number of bases in general for this size.

**Solution.** Initial form: $z = x_1 + 2x_2$; $x_3 = 4 - x_1 - x_2$, $x_4 = 2 + x_1 - x_2$, $x_5 = 3 - x_1$. Bland: $x_1$ enters; ratios $4$ ($x_3$) and $3$ ($x_5$); $x_4$ does not limit it. $x_5$ leaves: point $(3,0)$, $z = 3 + 2x_2 - x_5$. Then $x_2$ enters; $x_3 = 1 - x_2 + x_5$ (ratio 1), $x_4 = 5 - x_2 - x_5$ (ratio 5): $x_3$ leaves, point $(3,1)$, $z = 5 - 2x_3 + x_5$. Then $x_5$ enters; $x_1 = 3 - x_5$ (ratio 3), $x_4 = 4 + x_3 - 2x_5$ (ratio 2), $x_2 = 1 - x_3 + x_5$ (no limit): $x_4$ leaves, point $(1,3)$, $z = 7 - 1.5x_3 - 0.5x_4$ (whose slack coefficients give the dual $y = (1.5, 0.5, 0)$ of problem 2). Optimal after **3 pivots**. With $n = 2$, $m = 3$ there are at most $\binom{5}{3} = 10$ bases.

**8.** Why does the LP for bipartite matching always have an integral optimum, but the analogous LP on a triangle does not?

**Solution.** The constraint matrix of bipartite matching is the incidence matrix of a bipartite graph, which is totally unimodular, so every vertex is integral. On a triangle with edges $e_1, e_2, e_3$, the point $x_{e} = 1/2$ for all three satisfies every vertex constraint (each vertex touches two edges: $1/2 + 1/2 \le 1$) with value $3/2$, while any integral matching has at most 1 edge. The triangle's incidence matrix has a $3\times3$ submatrix with determinant $\pm 2$, so it is not totally unimodular.

**9.** Show that weak duality alone gives an optimality proof for $x = (3.6, 2.8)$ in problem 4 without running simplex.

**Solution.** $x$ is feasible ($7.2 + 2.8 = 10$, $3.6 + 8.4 = 12$) with value 24.8. $y = (0.8, 1.4)$ is dual feasible ($1.6 + 1.4 = 3 \ge 3$, $0.8 + 4.2 = 5 \ge 5$, $y \ge 0$) with value 24.8. Weak duality says every primal value is $\le 24.8$, and $x$ achieves it, so $x$ is optimal (and so is $y$).

**10.** True or false, with a reason: (a) if the primal is infeasible, the dual is unbounded; (b) simplex runs in polynomial time with Bland's rule; (c) an ILP's optimum is never better than its LP relaxation's.

**Solution.** (a) False: both can be infeasible (e.g. primal $\max x_1$ s.t. $x_1 - x_2 \le -1$, $-x_1 + x_2 \le -1$ is infeasible, and its dual $\min -y_1 - y_2$ s.t. $y_1 - y_2 \ge 1$, $-y_1 + y_2 \ge 0$ is infeasible too: adding gives $0 \ge 1$). (b) False: Bland's rule guarantees termination, not polynomial time; there are exponential examples for it as well. (c) True for the stated sense: every integer feasible point is feasible for the relaxation, so for maximisation the ILP optimum is $\le$ the LP optimum.
