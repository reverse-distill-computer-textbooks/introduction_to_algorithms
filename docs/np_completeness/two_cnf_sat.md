# 2-CNF Satisfiability in Polynomial Time

## What it is
[3-CNF-SAT](#/cnf_sat) is NP-complete (Section 34.4), but restricting each clause to **two** literals makes satisfiability easy. Exercise 34.4-7 asks you to show that **2-CNF-SAT is in P**. It marks the sharp boundary between tractable and intractable satisfiability: 2 literals per clause — polynomial; 3 — NP-complete.

**Problem.** Input: variables $x_1, \ldots, x_n$ and $m$ clauses, each $(a \lor b)$ with literals $a, b$ (a unit clause $(a)$ is written $(a \lor a)$). Output: an assignment satisfying every clause, or "unsatisfiable". The method below is the standard implication-graph algorithm of Aspvall, Plass and Tarjan (1979).

## How it works
A clause `(a ∨ b)` is equivalent to both implications `¬a → b` and `¬b → a`. Build the **implication graph** with a vertex per literal (`2n` vertices) and two edges per clause. Then:
* If some variable `x` and its negation `¬x` lie in the **same strongly connected component**, then `x ⇔ ¬x`: the formula is **unsatisfiable**.
* Otherwise it is satisfiable, and an assignment is obtained from the component order: process components in topological order of the condensation and set literal `ℓ` true if its component comes *after* that of `¬ℓ` (so implications never go from true to false).

The proof of sufficiency uses the fact that the implication graph is *skew-symmetric* (`u → v` implies `¬v → ¬u`). It relies on [strongly connected components](#/strongly_connected_components) — here Tarjan's algorithm, which numbers components in reverse topological order.

```mermaid
flowchart LR
  A["(x ∨ y)"] --> I["¬x → y, ¬y → x"] --> G["implication graph on 2n literals"] --> S["SCCs"] --> D{"x and ¬x together?"}
  D -- yes --> U["UNSAT"]
  D -- no --> T["assign by component order"]
```

### Pseudocode
```text
TWO-SAT(n, clauses)
  G = graph with vertices x1..xn, ¬x1..¬xn and no edges
  for each clause (a ∨ b):
      add edge ¬a → b and edge ¬b → a
  compute the SCCs of G and a topological order of the component DAG
  for i = 1 to n:
      if comp(xi) = comp(¬xi): return UNSATISFIABLE
      xi = TRUE if comp(xi) comes after comp(¬xi) in topological order, else FALSE
  return the assignment
```
With Tarjan's algorithm, components are produced sinks first, so "comes later in topological order" means "smaller Tarjan component number" — exactly the test `comp[x] < comp[¬x]` in the code.

## Correctness
Write $\mathrm{pos}(\ell)$ for the position of $\ell$'s component in the topological order. Every edge $u \to v$ satisfies $\mathrm{pos}(u) \le \mathrm{pos}(v)$ (equal inside a component).

* **Paths are implications.** If $u \leadsto v$ and an assignment satisfies every clause, then $u$ true forces $v$ true (follow the path edge by edge).
* **Necessity.** If $x$ and $\lnot x$ share a component, there are paths $x \leadsto \lnot x$ and $\lnot x \leadsto x$. A satisfying assignment with $x$ true would make $\lnot x$ true, and with $x$ false would make $x$ true. Neither is possible: unsatisfiable.
* **Sufficiency.** Assume no variable shares a component with its negation and let the algorithm's assignment falsify some clause $(a \lor b)$, i.e. $a$ and $b$ are both false. By the rule, a false literal sits *earlier* than its negation: $\mathrm{pos}(a) < \mathrm{pos}(\lnot a)$ and $\mathrm{pos}(b) < \mathrm{pos}(\lnot b)$. The clause's edges give $\mathrm{pos}(\lnot a) \le \mathrm{pos}(b)$ and $\mathrm{pos}(\lnot b) \le \mathrm{pos}(a)$. Chaining: $\mathrm{pos}(a) < \mathrm{pos}(\lnot a) \le \mathrm{pos}(b) < \mathrm{pos}(\lnot b) \le \mathrm{pos}(a)$, a contradiction. So every clause is satisfied.

Skew symmetry ($u \to v$ iff $\lnot v \to \lnot u$) guarantees the assignment is well defined: $\lnot x$'s component is the "mirror" of $x$'s, so exactly one of $x, \lnot x$ is set true.

## Worked example
**Satisfiable.** $\varphi = (x_1 \lor \lnot x_2)(\lnot x_1 \lor x_3)(x_2 \lor x_3)(\lnot x_3 \lor \lnot x_2)$.

| Clause | Edges |
|---|---|
| $(x_1 \lor \lnot x_2)$ | $\lnot x_1 \to \lnot x_2$, $x_2 \to x_1$ |
| $(\lnot x_1 \lor x_3)$ | $x_1 \to x_3$, $\lnot x_3 \to \lnot x_1$ |
| $(x_2 \lor x_3)$ | $\lnot x_2 \to x_3$, $\lnot x_3 \to x_2$ |
| $(\lnot x_3 \lor \lnot x_2)$ | $x_3 \to \lnot x_2$, $x_2 \to \lnot x_3$ |

Cycles: $x_3 \to \lnot x_2 \to x_3$ and $x_2 \to \lnot x_3 \to x_2$. Components: $A = \{x_2, \lnot x_3\}$, $B = \{\lnot x_1\}$, $C = \{x_1\}$, $D = \{x_3, \lnot x_2\}$. Tarjan (scanning $x_1, \lnot x_1, x_2, \ldots$) numbers them $D=0, C=1, B=2, A=3$, i.e. topological order $A, B, C, D$.
* $x_1$: $C$ comes after $B$ → $x_1 = T$.
* $x_2$: $A$ comes before $D = \mathrm{comp}(\lnot x_2)$ → $x_2 = F$.
* $x_3$: $D$ comes after $A = \mathrm{comp}(\lnot x_3)$ → $x_3 = T$.

Check $(T \lor T)(F \lor T)(F \lor T)(F \lor T)$ ✓. Brute force finds two models, $(F,F,T)$ and $(T,F,T)$: $x_1$ is unconstrained once $x_2 = F, x_3 = T$, matching the fact that $B$ and $C$ are not connected by a path.

**Unsatisfiable.** $(x_1 \lor x_2)(x_1 \lor \lnot x_2)(\lnot x_1 \lor x_3)(\lnot x_1 \lor \lnot x_3)$. Paths $x_1 \to x_3 \to \lnot x_1$ and $\lnot x_1 \to x_2 \to x_1$ put $x_1$ and $\lnot x_1$ in one component (in fact all six literals form a single SCC) → UNSAT. In words: the first two clauses force $x_1$, the last two forbid it.

## Complexity
`O(n + m)` for `n` variables and `m` clauses. By contrast, MAX-2-SAT (satisfy as many clauses as possible) is NP-hard.
The graph has $2n$ vertices and $2m$ edges; building it, Tarjan's SCC and the final scan are each linear, and the space is $O(n + m)$.

## When to use it
Constraint propagation in compilers and type systems, scheduling with pairwise exclusions, tile/grid puzzles, and as a subroutine in many algorithms (for example, 2-colouring-like problems and certain layout problems).

## In this implementation
Variables are numbered `1…n`, literals `±v`. Tests compare with brute force on 400 random small formulas (verifying every returned assignment) and solve a 5000-variable implication chain, then make it unsatisfiable by adding the opposite unit clause. Literal $x_v$ is vertex $2(v-1)$ and $\lnot x_v$ is vertex $2(v-1)+1$; the SCC routine is an iterative Tarjan (no recursion-depth limit), and $x_v$ is set true iff its component number is smaller than that of $\lnot x_v$.

## Exam traps
* Each clause gives **two** edges; drawing only $\lnot a \to b$ breaks skew symmetry and the proof.
* The unsatisfiability test is "same SCC", not "there is a path $x \leadsto \lnot x$". A one-way path only forces $x$ false.
* The truth rule compares the components of $x$ and $\lnot x$; it does not say "set every literal in a source component true" (that can make both $\ell$ and $\lnot\ell$ true).
* 2-SAT ∈ P does not contradict 3-SAT being NP-complete: no polynomial reduction from 3-CNF-SAT to 2-CNF-SAT is known (one would prove P = NP). And the optimisation variant MAX-2-SAT is NP-hard.

## Practice problems
1. Decide $(x_1 \lor x_2)(\lnot x_1 \lor x_3)(\lnot x_3 \lor x_4)(\lnot x_4 \lor \lnot x_2)(x_2 \lor \lnot x_3)$.
   **Solution.** Edges include $x_1 \to x_3 \to x_4 \to \lnot x_2 \to x_1$ (from clauses 2, 3, 4, 1) and the cycle $x_2 \to \lnot x_4 \to \lnot x_3 \to \lnot x_1 \to x_2$, entered from the first cycle by the edge $x_3 \to x_2$. SCCs: $\{x_1, x_3, x_4, \lnot x_2\}$ and $\{\lnot x_1, \lnot x_3, \lnot x_4, x_2\}$, no variable with its negation → satisfiable. The second component is the sink, so its literals are true: $x_1 = F, x_2 = T, x_3 = F, x_4 = F$ — the unique model (brute force agrees).
2. Show that a 2-CNF formula in which every variable appears only positively, or only negatively, is always satisfiable, and relate this to the graph.
   **Solution.** Set each variable to the polarity in which it appears; every literal is then true. In the graph every edge goes from a false literal to a true one, so no true literal reaches a false one — consistent with the theorem.
3. Model "exactly one of $x, y$" and "at most one of $x, y, z$" in 2-CNF.
   **Solution.** Exactly one: $(x \lor y)(\lnot x \lor \lnot y)$. At most one of three: $(\lnot x \lor \lnot y)(\lnot x \lor \lnot z)(\lnot y \lor \lnot z)$. ("At least one of three" needs a 3-literal clause — which is where 2-SAT stops being enough.)
