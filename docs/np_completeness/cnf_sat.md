# Satisfiability: Brute Force, DPLL and 2-SAT

## What it is
**SAT** asks whether the variables of a Boolean formula can be assigned truth values making it true. In conjunctive normal form (CNF) the formula is an AND of **clauses**, each an OR of literals. SAT was the first problem proved **NP-complete** (Cook–Levin theorem); Chapter 34 shows circuit-SAT → SAT → **3-CNF-SAT**, from which many other reductions start. Yet restricting clauses to **two** literals makes it easy.

**Vocabulary.** A *literal* is a variable $x$ or its negation $\lnot x$. A *clause* is an OR of literals; a formula is in **CNF** if it is an AND of clauses and in **3-CNF** if every clause has exactly three distinct literals. An assignment *satisfies* a formula if it makes it true. The languages are SAT = {satisfiable formulas} and 3-CNF-SAT = {satisfiable 3-CNF formulas}. Both are in NP: the certificate is an assignment, checked in time linear in the formula's length ([verification](#/np_verification)).

## How it works
* **Brute force**: try all `2ⁿ` assignments, verifying each in polynomial time (cf. [verification](#/np_verification)).
* **DPLL** (Davis–Putnam–Logemann–Loveland): choose a variable, branch on true/false, and after each choice *simplify*: drop satisfied clauses, shrink clauses, and apply **unit propagation** (a clause with a single literal forces its value); backtrack on an empty clause. Modern CDCL solvers (MiniSat, Kissat) add clause learning and handle millions of variables in practice.
* **2-SAT**: clause `(a ∨ b)` is equivalent to the implications `¬a → b` and `¬b → a`. Build the implication graph; the formula is satisfiable **iff no variable lies in the same strongly connected component as its negation**. A satisfying assignment follows from the topological order of the [SCC DAG](#/strongly_connected_components). Time `Θ(n + m)`.

```mermaid
flowchart LR
  c["(x ∨ y)"] --> i1["¬x → y"]
  c --> i2["¬y → x"]
  x((x)) -.same SCC as.- nx((¬x)) --> U(["unsatisfiable"])
```

### DPLL pseudocode
```text
DPLL(F, α)                          // F: clause list, α: partial assignment
  repeat
      remove from F every clause containing a literal true under α
      delete from the remaining clauses every literal false under α
      if some clause is empty: return FAIL            // conflict
      if F is empty: return α                         // all clauses satisfied
      if some clause is a single literal ℓ: α = α ∪ {ℓ = true}   // unit propagation
  until no unit clause was found
  pick an unassigned variable x occurring in F
  for v in (true, false):
      r = DPLL(F, α ∪ {x = v});  if r ≠ FAIL: return r
  return FAIL
```
**Correctness.** Simplification keeps exactly the assignments extending α that satisfy F. A unit clause $(\ell)$ can be satisfied only by $\ell$ = true, so propagation never discards a solution. The branch tries both values of $x$, so the search is exhaustive: DPLL returns FAIL only if no extension of α works. It terminates because every recursive call assigns at least one more variable.

### From circuits to 3-CNF (why 3-CNF-SAT is NP-complete)
1. **CIRCUIT-SAT ≤ₚ SAT.** Give every wire of a Boolean circuit a variable; for each gate write "output ↔ gate(inputs)"; AND all of these with the output variable. Size linear in the circuit. (Writing the circuit as one nested formula instead could blow up exponentially when wires fan out.)
2. **SAT ≤ₚ 3-CNF-SAT.** (a) Parse the formula into a binary tree; introduce a variable $y$ for each internal node and the clause-like formula $y \leftrightarrow (\text{left} \circ \text{right})$; each such piece has at most 3 variables, so (b) its CNF can be read off its 8-row truth table (one clause per falsifying row, by De Morgan). (c) Pad clauses to exactly three literals with fresh variables: $(a \lor b) \equiv (a \lor b \lor p)(a \lor b \lor \lnot p)$ and $(a) \equiv$ the four clauses $(a \lor \pm p \lor \pm q)$. Every step is polynomial and preserves satisfiability (the new formula is *equisatisfiable*, not equivalent).
3. Long clauses can also be split directly: $(a \lor b \lor c \lor d)$ is equisatisfiable with $(a \lor b \lor y)(\lnot y \lor c \lor d)$ for a fresh $y$.

## Worked example
**DPLL trace** (the order used by `dpll`: branch on the first variable of the first remaining clause, true first).
$F = (x_1 \lor x_2 \lor x_3)(\lnot x_1 \lor x_2)(\lnot x_1 \lor \lnot x_2)(\lnot x_2 \lor x_3 \lor x_4)(\lnot x_3 \lor \lnot x_4)(x_1 \lor \lnot x_3)$.

| Step | Action | Remaining clauses |
|---|---|---|
| 1 | no unit clause; branch $x_1 = T$ | $(x_2)(\lnot x_2)(\lnot x_2 \lor x_3 \lor x_4)(\lnot x_3 \lor \lnot x_4)$ |
| 2 | unit $(\lnot x_2)$ → $x_2 = F$ | $(x_2)$ becomes empty → **conflict**, undo |
| 3 | branch $x_1 = F$ | $(x_2 \lor x_3)(\lnot x_2 \lor x_3 \lor x_4)(\lnot x_3 \lor \lnot x_4)(\lnot x_3)$ |
| 4 | unit $(\lnot x_3)$ → $x_3 = F$ | $(x_2)(\lnot x_2 \lor x_4)$ |
| 5 | unit $(x_2)$ → $x_2 = T$ | $(x_4)$ |
| 6 | unit $(x_4)$ → $x_4 = T$ | empty → **satisfied** |

Result $(F, T, F, T)$; check: $T, T, T, T, T, T$ clause by clause. Exhaustive search over all 16 assignments confirms it is the *only* model, and DPLL found it after one conflict and two branch decisions instead of 16 checks.

**Tseitin encoding** of $\psi = (x_1 \land x_2) \lor \lnot x_3$ with $y_1 \leftrightarrow x_1 \land x_2$, $y_2 \leftrightarrow \lnot x_3$, $y_3 \leftrightarrow y_1 \lor y_2$:
$$(\lnot y_1 \lor x_1)(\lnot y_1 \lor x_2)(y_1 \lor \lnot x_1 \lor \lnot x_2)\;(y_2 \lor x_3)(\lnot y_2 \lor \lnot x_3)\;(y_3 \lor \lnot y_1)(y_3 \lor \lnot y_2)(\lnot y_3 \lor y_1 \lor y_2)\;(y_3).$$
$\psi$ has 5 models over $x_1..x_3$; the CNF has exactly 5 models over all six variables, each extending one model of $\psi$ (the $y$'s are forced). Padding the 2-literal clauses then gives 3-CNF.

## Complexity
Brute force `O(2ⁿ · m)`; DPLL exponential worst case but fast on structured instances; 2-SAT linear. **3-SAT is NP-complete.**
More precisely, brute force is $O(2^n \cdot L)$ for formula length $L$; one DPLL simplification pass is $O(L)$ and there are at most $n$ propagations per node, so each search node costs $O(nL)$; the number of nodes is at most $2^{n+1}$. No algorithm with running time $2^{o(n)}$ is known for 3-SAT.

## When to use it
Hardware and software verification (bounded model checking), planning, configuration and dependency resolution (package managers), cryptanalysis, scheduling. The [reductions](#/np_reductions) show why a fast 3-SAT solver would solve [clique, vertex cover and more](#/hamiltonian_cycle).

## In this implementation
Formulas are lists of signed variable numbers (`+v` / `−v`, 1-based). Randomised tests compare DPLL and 2-SAT with exhaustive search on hundreds of small satisfiable and unsatisfiable formulas. The DPLL here uses unit propagation and branching only (no pure-literal rule, no clause learning); variables left unassigned when all clauses are satisfied are reported as `False`. The 2-SAT routine builds the implication graph and runs an iterative Tarjan SCC; see [2-CNF-SAT](#/two_cnf_sat) for its correctness proof.

## Exam traps
* SAT for **DNF** formulas (OR of ANDs) is trivial — a DNF is satisfiable iff some term has no complementary pair. Converting CNF to DNF can be exponential, so this does not help.
* The SAT → 3-CNF transformation yields an *equisatisfiable* formula, not an equivalent one; "equivalent" would need exponential blow-up in general.
* "3-SAT is NP-complete" is about clauses of size 3; 2-SAT is in P, and so is Horn-SAT.
* DPLL is *complete* (always answers correctly) but exponential in the worst case; local-search solvers (WalkSAT) are fast but cannot prove unsatisfiability.

## Practice problems
1. Convert $(a \lor b \lor c \lor d \lor e)$ to 3-CNF with fresh variables and state how many clauses a $k$-literal clause needs.
   **Solution.** $(a \lor b \lor y_1)(\lnot y_1 \lor c \lor y_2)(\lnot y_2 \lor d \lor e)$. In general a $k$-literal clause ($k \ge 4$) needs $k-2$ clauses and $k-3$ new variables. If some original literal is true, set the $y$'s to make the chain work; if all are false, the chain forces $y_1, y_2, \ldots$ true and the last clause fails.
2. Run unit propagation alone on $(x)(\lnot x \lor y)(\lnot y \lor z)(\lnot z \lor \lnot x)$.
   **Solution.** $x = T$ → $(y)$ → $y = T$ → $(z)$ and $(\lnot z)$; propagating $z = T$ empties $(\lnot z)$: conflict with no branching, so the formula is unsatisfiable.
3. Why is CIRCUIT-SAT ≤ₚ SAT done with one variable per wire rather than by substituting each gate's formula into its successors?
   **Solution.** A wire feeding several gates would be copied into each successor's formula; along a chain of fan-out-2 gates the formula doubles at each level, giving exponential size. Per-wire variables keep the output linear in the circuit size.
