# Randomized Approximation: MAX-3-CNF & MAX-CUT

## What it is
A **randomized approximation algorithm** has an *expected* approximation ratio. For **MAX-3-CNF satisfiability** — satisfy as many clauses of a 3-CNF formula as possible, an NP-hard optimisation version of [SAT](#/cnf_sat) — the simplest possible algorithm already achieves ratio `8/7`.

**Definitions.** A randomized algorithm has approximation ratio $\rho(n)$ if, for every input of size $n$, the **expected** cost $C$ of its solution satisfies $\max(C/C^*,\,C^*/C)\le\rho(n)$. With this convention ratios are $\ge1$ for maximisation too: satisfying $7/8$ of the optimum is "ratio $8/7$". In **MAX-3-CNF** the input is a CNF formula with $m$ clauses over $n$ variables, each clause having exactly three literals on three *distinct* variables (no clause contains both $x$ and $\neg x$); the goal is an assignment maximising the number of satisfied clauses. **MAX-CUT**: given an undirected graph, split $V$ into two sides to maximise the number of edges crossing the split.

## How it works
**Random assignment.** Set each variable independently to true or false with probability ½. A clause with three literals on distinct variables is unsatisfied only if all three literals are false: probability `(1/2)³ = 1/8`. By **linearity of expectation** (indicator variables, as in the [hiring problem](#/hire_assistant)) the expected number of satisfied clauses is `7m/8`. Since `OPT ≤ m`, the expected ratio is at most `8/7`; and this is optimal unless P = NP (Håstad).

In symbols: let $Y_i=1$ if clause $i$ is satisfied and $0$ otherwise, and $Y=\sum_{i=1}^mY_i$. Then $\Pr[Y_i=1]=1-(1/2)^3=7/8$, so $\mathrm E[Y]=\sum_i\mathrm E[Y_i]=7m/8$ — linearity holds even though the $Y_i$ are dependent (clauses share variables). Distinct variables inside a clause are what make the three literals independent fair coins.

**Derandomisation by conditional expectations.** Fix the variables one by one, each time choosing the value that does *not decrease* the conditional expected number of satisfied clauses (given the partial assignment, free variables remain fair coins). Because the expectation is an average of its two conditional expectations, one choice is always ≥ the average, so the final deterministic assignment satisfies at least `7m/8` clauses.

```text
DERANDOMIZED-MAX-3-CNF(φ with variables x1..xn):
  for i = 1 to n:
      eT = E[ #satisfied | x1..x(i-1) as fixed, xi = true  ]
      eF = E[ #satisfied | x1..x(i-1) as fixed, xi = false ]
      xi = true if eT ≥ eF else false
  return x

E[#satisfied | partial assignment] = Σ over clauses of
      1                       if some fixed literal is true
      1 − (1/2)^k             otherwise, where k = number of unfixed literals
```
**Invariant:** after fixing $x_1..x_i$, the conditional expectation is $\ge7m/8$. It holds initially ($\mathrm E[Y]=7m/8$); since $\mathrm E[Y\mid\dots]=\tfrac12e_T+\tfrac12e_F\le\max(e_T,e_F)$, picking the larger value never lowers it; at the end nothing is random, so the expectation *is* the number of satisfied clauses.

**MAX-CUT**: put each vertex on a random side; each edge is cut with probability ½, so the expected cut has `|E|/2` edges. A local-search variant (flip vertices with more uncut than cut edges) also guarantees `≥ |E|/2`.

Since $\mathrm{OPT}\le|E|$, both are $2$-approximations. **Why local search reaches $|E|/2$:** each flip turns more uncut edges at $v$ into cut ones than the reverse, so the cut grows by at least 1; hence at most $|E|$ flips happen. When no flip helps, every vertex $v$ has at least $\deg(v)/2$ of its edges cut; summing over $v$ counts each cut edge twice, so $2\cdot\mathrm{cut}\ge\sum_v\deg(v)/2=|E|$. Derandomising the random cut by conditional expectations gives the greedy rule "place each vertex on the side opposite most of its already-placed neighbours".

```mermaid
flowchart LR
  R["random x"] --> E["E[#sat] = 7m/8"]
  E --> D["fix x1, x2, … choosing the larger conditional expectation"] --> A["deterministic assignment with ≥ 7m/8"]
```

## Worked example
Formula with $m=4$ clauses on $x_1..x_4$:
$C_1=(x_1\lor x_2\lor x_3)$, $C_2=(\neg x_1\lor x_2\lor\neg x_4)$, $C_3=(\neg x_2\lor x_3\lor x_4)$, $C_4=(\neg x_1\lor\neg x_3\lor\neg x_4)$.

Random assignment: $\mathrm E[Y]=4\cdot\tfrac78=3.5$. Derandomisation (each entry is $\sum$ over $C_1..C_4$):

| fix | if true | if false | choose |
|---|---|---|---|
| $x_1$ | $1+\tfrac34+\tfrac78+\tfrac34=3.375$ | $\tfrac34+1+\tfrac78+1=3.625$ | $x_1=$ F |
| $x_2$ | $1+1+\tfrac34+1=3.75$ | $\tfrac12+1+1+1=3.5$ | $x_2=$ T |
| $x_3$ | $1+1+1+1=4$ | $1+1+\tfrac12+1=3.5$ | $x_3=$ T |
| $x_4$ | $4$ | $4$ | tie: T |

Each pair averages to the previous value ($\tfrac{3.375+3.625}2=3.5$, $\tfrac{3.75+3.5}2=3.625$, $\tfrac{4+3.5}2=3.75$), as the invariant predicts. The assignment F,T,T,T satisfies all 4 clauses ($C_1,C_2$ via $x_2$ or $\neg x_1$, $C_3$ via $x_3$, $C_4$ via $\neg x_1$) — at least $3.5$, as guaranteed. (Values computed with the repository's `derandomized` logic.)

**MAX-CUT by local search.** Graph: 4-cycle $0-1-2-3-0$ plus chord $(0,2)$, $|E|=5$, all vertices start on side F. Vertex 0 has 3 same-side neighbours and 0 across: flip. Vertex 1 now has 1 and 1: keep. Vertex 2 has 2 same (1, 3) and 1 across (0): flip. Vertex 3 has both neighbours across: keep. A second pass changes nothing. Sides $\{0,2\}$ vs. $\{1,3\}$ cut 4 edges $\ge|E|/2=2.5$; 4 is optimal (the triangle $0,1,2$ forces at least one uncut edge among its three).

## Complexity
Random assignment `O(n)`; derandomisation `O(n·m)`.

Each conditional expectation is a pass over the $m$ clauses, done twice per variable. Local search for MAX-CUT makes at most $|E|$ improving flips, each found in $O(V+E)$ time, so $O(E(V+E))$ in the worst case.

## When to use it
Baselines and warm starts for SAT/MAX-SAT solvers, rounding schemes in approximation algorithms (randomised rounding of LPs), and as a model of the probabilistic method in existence proofs.

**Beyond this page (companion material).** The probabilistic method: since $\mathrm E[Y]=7m/8$, *some* assignment satisfies $\ge7m/8$ clauses. For MAX-CUT, semidefinite-programming rounding (Goemans–Williamson) achieves about $0.878$ of the optimum. Håstad's theorem says that for every $\varepsilon>0$ satisfying a $7/8+\varepsilon$ fraction of the optimum is NP-hard, so the trivial algorithm is best possible.

## In this implementation
Tests confirm the empirical expectation `≈ 7m/8`, the deterministic guarantee `8s ≥ 7m` on 100 random formulas, and that local search cuts at least half the edges.

Clauses are lists of nonzero integers ($+i$ for $x_i$, $-i$ for $\neg x_i$). `random_assignment` flips one fair coin per variable using the repository's seeded `Rng`; `derandomized` breaks ties toward true; `local_search_cut` starts with every vertex on one side and sweeps the vertices until a full pass makes no flip.

## Exam traps
* The $7/8$ probability needs **three distinct variables** per clause. A clause like $(x\lor x\lor y)$ is false with probability $1/4$, and $(x\lor\neg x\lor y)$ is always true.
* Linearity of expectation needs no independence between clauses; independence is used only *inside* a clause.
* The ratio is "$8/7$" in the $\ge1$ convention, equivalently "$7/8$ of OPT". Comparing with $m$ instead of OPT is legitimate because $\mathrm{OPT}\le m$.
* An expected guarantee says nothing about a single run; to get a guarantee with high probability, repeat and keep the best, or derandomise.
* In the conditional-expectation step, choose the value with the **larger** conditional expectation — not the one that satisfies the most clauses right now.

## Practice problems
1. A formula has 2 one-literal clauses, 3 two-literal clauses and 5 three-literal clauses, each on distinct variables within the clause. What does a random assignment satisfy in expectation?
   **Solution.** A clause with $k$ literals fails with probability $2^{-k}$. $\mathrm E[Y]=2\cdot\tfrac12+3\cdot\tfrac34+5\cdot\tfrac78=1+2.25+4.375=7.625$.
2. Prove that every 3-CNF formula (distinct variables per clause) with at most 7 clauses is satisfiable.
   **Solution.** Some assignment satisfies at least $\mathrm E[Y]=7m/8$ clauses. For $m\le7$, $7m/8>m-1$ because this rearranges to $m<8$. The count is an integer greater than $m-1$, so it equals $m$: all clauses are satisfied.
3. Show the bound in problem 2 is tight.
   **Solution.** Take all $8$ clauses on $x_1,x_2,x_3$ with every sign pattern. An assignment falsifies exactly the one clause whose literals are all false under it, so every assignment satisfies exactly 7 of 8. The formula is unsatisfiable and has 8 clauses; it also shows $7m/8$ cannot be improved as a guarantee relative to $m$.
4. Derandomise the random cut on the path $1-2-3-4$ by conditional expectations, placing vertices in order $1,2,3,4$.
   **Solution.** Edges with both ends placed contribute 0 or 1, the others $\tfrac12$. Place 1 on side A (symmetric). For 2: on B the edge $(1,2)$ is cut, expectation $1+\tfrac12+\tfrac12=2$; on A it is $0+\tfrac12+\tfrac12=1$; choose B. For 3: on A (opposite 2) the expectation is $1+1+\tfrac12=2.5$, on B it is $1+0+\tfrac12=1.5$; choose A. For 4: B gives $3$, A gives $2$; choose B. Sides $\{1,3\}$ vs. $\{2,4\}$ cut all 3 edges ($\ge|E|/2$, and optimal).
5. Bound the number of passes of `local_search_cut` and argue it terminates.
   **Solution.** Every flip raises the cut by at least 1 (more edges at $v$ become cut than become uncut), and the cut never exceeds $|E|$, so there are at most $|E|$ flips. A pass with no flip ends the loop, so there are at most $|E|+1$ passes, each $O(V\cdot E)$ in this simple implementation that scans the edge list per vertex.
