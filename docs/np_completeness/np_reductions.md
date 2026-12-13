# Polynomial-Time Reductions

## What it is
Problem `A` **reduces** to `B` (`A ≤ₚ B`) if a polynomial-time function `f` maps instances of `A` to instances of `B` with `x ∈ A ⇔ f(x) ∈ B`. A fast algorithm for `B` would then solve `A` fast. A problem is **NP-complete** if it is in NP and *every* NP problem reduces to it; once [SAT](#/cnf_sat) is known to be NP-complete, proving a new problem NP-complete only requires (1) membership in NP via a [verifier](#/np_verification) and (2) **one** reduction from a known NP-complete problem.

### Definitions and the three facts everything rests on
* $f$ is a **reduction function** and the algorithm computing it a **reduction algorithm**. It must run in time polynomial in $|x|$ (so $|f(x)|$ is polynomial too) and must be correct in **both** directions for **every** instance.
* **Lemma 1 (closure).** If $A \le_p B$ and $B \in \mathrm{P}$ then $A \in \mathrm{P}$. *Proof:* to decide $x$, compute $f(x)$ in time $p(|x|)$, then run $B$'s decider in time $q(|f(x)|) \le q(p(|x|))$ — a polynomial of a polynomial.
* **Lemma 2 (transitivity).** $A \le_p B$ and $B \le_p C$ imply $A \le_p C$, via $g \circ f$ (same argument).
* $B$ is **NP-hard** if $A \le_p B$ for every $A \in \mathrm{NP}$; **NP-complete (NPC)** if additionally $B \in \mathrm{NP}$.
* **Theorem.** If any NP-complete problem is in P, then P = NP; equivalently, if any problem in NP is not in P, no NP-complete problem is in P. (Lemma 1 applied to every $A \in$ NP.)
* **Method.** To show $B$ is NPC: (1) $B \in$ NP; (2) pick a known NPC problem $A$; (3) give $f$ and its running time; (4) prove $x \in A \Rightarrow f(x) \in B$; (5) prove $f(x) \in B \Rightarrow x \in A$. By Lemma 2 every NP language then reduces to $B$.

## How it works
Three of the book's classic reductions, implemented as instance transformations:

1. **3-CNF-SAT ≤ₚ CLIQUE.** For a formula with `k` clauses, create a vertex for every literal occurrence `(clause i, literal ℓ)` and an edge between vertices of *different* clauses whose literals are not complements. A `k`-clique picks one consistent literal per clause — exactly a satisfying assignment.
2. **CLIQUE ≤ₚ VERTEX-COVER.** `G` has a clique of size `k` iff its **complement** graph has a vertex cover of size `|V| − k` (the vertices outside the clique cover every complement edge).
3. **HAM-CYCLE ≤ₚ TSP.** Put cost 0 on the edges of `G` and 1 on non-edges of a complete graph; `G` has a Hamiltonian cycle iff the TSP instance has a tour of cost ≤ 0.

```mermaid
flowchart LR
  SAT["3-CNF-SAT"] --> CL["CLIQUE"] --> VC["VERTEX-COVER"] --> HC["HAM-CYCLE"] --> TSP["TSP"]
  SAT --> SS["SUBSET-SUM"]
```

The chain in the diagram starts at CIRCUIT-SAT (NP-complete directly from the definition, by simulating a verifier's computation as a polynomial-size Boolean circuit), then CIRCUIT-SAT ≤ₚ SAT ≤ₚ 3-CNF-SAT (see [satisfiability](#/cnf_sat)). VERTEX-COVER ≤ₚ HAM-CYCLE uses a 12-vertex "widget" per edge and is the most intricate step; 3-CNF-SAT ≤ₚ SUBSET-SUM builds decimal numbers digit by digit (see [subset sum](#/subset_sum_np)).

### Reduction 1 in detail
```text
SAT-TO-CLIQUE(φ = C1 ∧ … ∧ Ck, each Cr has 3 literals)
  V = { (r, ℓ) : ℓ is a literal occurrence in Cr }        // 3k vertices
  E = { {(r, ℓ), (s, ℓ')} : r ≠ s and ℓ' ≠ ¬ℓ }            // ≤ 9·k(k−1)/2 edges
  return (G = (V, E), k)
```
*(⇒)* Fix a satisfying assignment; from each clause choose one true literal occurrence. The $k$ chosen vertices are in different clauses, and two true literals can never be complements, so every pair is joined: a $k$-clique.
*(⇐)* A $k$-clique has no edge inside a clause, so it has exactly one vertex per clause. No two of its literals are complementary, so setting each of them true is consistent (unmentioned variables arbitrary). Every clause then contains a true literal: $\varphi$ is satisfied.

### Reduction 2 in detail
$\overline{G} = (V, \overline{E})$ with $\overline{E}$ = all non-edges. *(⇒)* If $C$ is a clique of $G$, take $V \setminus C$. Any edge $uv \in \overline{E}$ is a non-edge of $G$, so $u, v$ are not both in $C$: one of them is in $V \setminus C$. *(⇐)* If $V'$ covers $\overline{E}$ with $|V'| = |V| - k$, then for $u, v \in V \setminus V'$ the pair $uv$ is not in $\overline{E}$ (it would be uncovered), i.e. $uv \in E$: $V \setminus V'$ is a $k$-clique. Building $\overline{G}$ takes $O(V^2)$.

### Reduction 3 in detail
Costs $c(i,j) = 0$ if $ij \in E$, else $1$; bound $0$. A Hamiltonian cycle of $G$ uses only cost-0 edges: tour cost 0. Conversely a tour of cost $\le 0$ uses only cost-0 edges, all of which are edges of $G$, so it is a Hamiltonian cycle of $G$. These 0/1 costs break the triangle inequality ($1 > 0 + 0$ is possible). Using costs 1 for edges and 2 for non-edges, with bound $|V|$, gives an equivalent instance that **is** metric, so even metric TSP is NP-hard — which is why [approximation](#/approx_tsp) is the practical route.

## Worked example
$\varphi = (x_1 \lor \lnot x_2 \lor x_3) \land (\lnot x_1 \lor x_2 \lor x_3) \land (\lnot x_1 \lor \lnot x_2 \lor \lnot x_3)$, $k = 3$.

1. Vertices: 3 per clause, 9 in total. Cross-clause pairs: $3 \cdot 3 \cdot 3 = 27$. Complementary cross-clause pairs that get **no** edge: $x_1/\lnot x_1$ (C1–C2, C1–C3), $\lnot x_2/x_2$ (C1–C2), $x_3/\lnot x_3$ (C1–C3), $x_2/\lnot x_2$ (C2–C3), $x_3/\lnot x_3$ (C2–C3) — six pairs, so $|E| = 21$.
2. Assignment $x_1 = T, x_2 = F, x_3 = T$ satisfies $\varphi$: choose $x_1$ from C1, $x_3$ from C2, $\lnot x_2$ from C3. Pairs $(x_1, x_3)$, $(x_1, \lnot x_2)$, $(x_3, \lnot x_2)$ are non-complementary → a 3-clique ✓.
3. Reduction 2 on this graph: $\overline{G}$ has $\binom{9}{2} - 21 = 15$ edges (9 inside clauses + 6 complementary pairs); the question becomes "vertex cover of size $9 - 3 = 6$?" — the six unchosen vertices. Exhaustive search confirms the minimum cover is 6.
4. Reduction 3 sanity check: the 5-cycle maps to a 5-city instance with tour cost 0 (Hamiltonian); the star $K_{1,4}$ maps to an instance whose best tour costs 3 (every tour must use three of the six cost-1 leaf–leaf pairs, because the centre is entered and left only once).

All three numbers (21 edges, cover 6, cost 0) are what the module's `demo()` and exact solvers report.

## Complexity
Each construction is polynomial: `O(m²)` vertices/edges for SAT→CLIQUE (m clauses), `O(V²)` for the others. The target problems stay exponential in the worst case.

## When to use it
Prove hardness (so you stop searching for an exact polynomial algorithm and use [approximation](#/approx_vertex_cover), heuristics, or parameterised methods), and also solve problems *with* a SAT/ILP solver by reducing to it.

## In this implementation
All three transformations plus exact (exponential) `max_clique`, `min_vertex_cover` and the Held-Karp TSP to verify **equivalence** on hundreds of random instances: SAT ⇔ k-clique, clique ⇔ complement cover, Hamiltonian ⇔ zero-cost tour. `sat_to_clique` returns the graph, the vertex labels `(clause index, literal)` and $k$; `max_clique` is branch-and-bound, `min_vertex_cover` enumerates all $2^n$ subsets.

## Exam traps
* **Direction.** "$B$ is hard" needs known-hard $\le_p B$. Reducing $B$ *to* SAT only shows that $B$ is no harder than SAT (hence $B \in$ NP), never that $B$ is hard.
* Proving only one direction of "$x \in A \Leftrightarrow f(x) \in B$". The reverse direction is where a sloppy gadget fails (e.g. a clique that uses two vertices of one clause).
* The reduction may not know the answer: $f$ cannot "find a satisfying assignment, then build…". It transforms the instance blindly in polynomial time.
* Forgetting that the parameter is part of the output: CLIQUE maps to $\langle \overline{G}, |V|-k\rangle$, not just $\overline{G}$.
* Polynomial in the **input length**: a reduction that writes a number in unary, or creates $2^n$ gadgets, is not polynomial.

## Practice problems
1. Show INDEPENDENT-SET is NP-complete.
   **Solution.** In NP: verifier from the [verification page](#/np_verification). Hardness: CLIQUE ≤ₚ INDEPENDENT-SET by $\langle G, k\rangle \mapsto \langle \overline{G}, k\rangle$; a set is a clique in $G$ iff it is independent in $\overline{G}$ (pairs adjacent in $G$ ⇔ non-adjacent in $\overline{G}$). $O(V^2)$.
2. Show SET-COVER (given sets over a universe and $k$, can $k$ sets cover the universe?) is NP-hard.
   **Solution.** VERTEX-COVER ≤ₚ SET-COVER: universe $U = E$; for each vertex $v$ the set $S_v$ = edges incident to $v$; same $k$. $k$ vertices cover all edges iff the corresponding $k$ sets cover $U$. Linear-size construction.
3. A student proves "SHORTEST-PATH is NP-hard" by reducing it to TSP. What is wrong?
   **Solution.** The direction: SHORTEST-PATH ≤ₚ TSP shows shortest paths are no harder than TSP, which says nothing (shortest paths are in P via [Dijkstra](#/dijkstra)). Hardness needs a known NPC problem reduced *to* the target.
4. For $\varphi$ with $m$ clauses of exactly 3 literals, give exact bounds on the number of edges of the SAT→CLIQUE graph.
   **Solution.** Cross-clause pairs: $9\binom{m}{2}$. Each complementary pair removes one edge, so $0 \le$ removed $\le 9\binom{m}{2}$; hence $0 \le |E| \le 9\binom{m}{2} = 4.5\, m(m-1)$. The upper bound is attained when no variable appears both positively and negatively.
