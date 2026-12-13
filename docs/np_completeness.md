# NP-Completeness

## Introduction
Up to this point in CLRS, every problem had an efficient $O(n)$, $O(n \lg n)$, or $O(n^3)$ solution. Then you hit **Chapter 34** (`Ch. 36` in 1e)—where suddenly you meet problems like Traveling Salesman, 3-SAT, Graph Coloring, and Subset Sum for which **no known polynomial-time algorithm exists**. Understanding NP-completeness stops you from wasting weeks trying to invent a fast exact algorithm for an intractable problem, and teaches you how to *prove* hardness via **polynomial-time reductions** and spot special cases that *are* fast (like 2-SAT!).

## Learning outcomes
After this chapter you should be able to:
- state precisely what P, NP, co-NP, NP-hard and NP-complete mean, using languages, encodings and polynomial-time verification;
- write a polynomial-time verifier (certificate + checking algorithm + running time) for a problem in NP;
- carry out an NP-completeness proof: choose a known NP-complete source, build a polynomial reduction, and prove both directions;
- reproduce the chapter's reduction chain (CIRCUIT-SAT → SAT → 3-CNF-SAT → CLIQUE → VERTEX-COVER → HAM-CYCLE → TSP, and 3-CNF-SAT → SUBSET-SUM) and explain each gadget;
- tell pseudo-polynomial from polynomial, weak from strong NP-completeness, and recognise the easy side of each boundary (2-SAT, 2-COLOR, Euler tours, DAG longest paths);
- pick a sensible strategy once a problem is shown NP-hard.

## What Problem Is It Solving?
- **Checking answers quickly vs. finding answers (`P` vs. `NP`):** Verify a candidate certificate (tour, clique, assignment) in polynomial time ([NP Verification](#/np_verification)).
- **Proving a problem is at least as hard as everything in `NP`:** Transform known NP-complete problems into your target problem in polynomial time ([Polynomial-Time Reductions](#/np_reductions): `3-CNF-SAT ≤_p CLIQUE ≤_p VERTEX-COVER`, `HAM-CYCLE ≤_p TSP`).
- **Solving small instances or tractable special cases cleanly:** Contrast polynomial-time [2-CNF-SAT](#/two_cnf_sat) against exponential [DPLL 3-SAT](#/cnf_sat), [Held-Karp Exact TSP](#/hamiltonian_cycle), [Graph Coloring](#/graph_coloring), and pseudopolynomial [Subset Sum](#/subset_sum_np).

```mermaid
flowchart LR
  SAT["3-CNF-SAT"] -->|"Gadget reduction"| CLQ["CLIQUE"]
  CLQ -->|"Complement graph"| VC["VERTEX-COVER"]
  HC["HAMILTONIAN-CYCLE"] -->|"0 / 1 edge weights"| TSP["TSP"]
  C["Contrast: 2-CNF-SAT"] -->|"Implication graph SCC"| P["In P: O(V + E)!"]
```

## Algorithms & Trade-Offs

| Problem / Solver | Complexity | Class / Boundary | Key Trade-Off |
|---|---|---|---|
| [2-CNF-SAT](#/two_cnf_sat) vs. [3-CNF-SAT (DPLL)](#/cnf_sat) | **$O(V + E)$** vs. Exponential worst-case | **In P** vs. **NP-complete** | Changing clause length from 2 literals to 3 flips the problem from linear-time SCCs on an implication graph to the canonical NP-complete problem! DPLL uses unit propagation & pure-literal pruning to beat raw $2^n$ brute force on structured formulas. |
| **Backtracking TSP** vs. **Held-Karp DP** ([Hamiltonian & TSP](#/hamiltonian_cycle)) | $O(n!)$ vs. **$O(n^2 2^n)$** | **NP-hard** | Exponentially better than $n!$: Held-Karp caches `(visited_bitmask, last_city)` so $n=20$ finishes in milliseconds instead of $20! \approx 2.4 \times 10^{18}$ steps, **but** uses $\Theta(n 2^n)$ RAM. |
| [Subset Sum Exact DP](#/subset_sum_np) vs. Exponential Search | $O(n \cdot T)$ vs. $O(2^{n/2})$ (meet-in-the-middle) / $O(2^n)$ | Weakly NP-complete (**pseudopolynomial**) | DP in target sum $T$ looks "polynomial", **but** $T$ can be $2^{100}$ when encoded in 100 bits—fast only when numbers are small! |
| **Greedy Coloring** vs. **Exact Coloring** ([Graph Coloring](#/graph_coloring)) | $O(V + E)$ vs. Exponential backtracking | $\le \Delta + 1$ colors vs. exact $\chi(G)$ | Greedy coloring in one pass uses at most `max_degree + 1` colors (and exact 2-coloring via BFS is in P!), **whereas** telling 3-colorable from non-3-colorable is NP-complete. |
| [NP Verification](#/np_verification) vs. Solving | Polynomial $O(V + E)$ vs. Exponential | Certificate check vs. Search | Even when *finding* a Hamiltonian cycle or satisfying assignment seems impossible at $n=200$, **checking** one takes milliseconds! |

## Quick Rules of Thumb for CS Students
- **Direction of a reduction matters!** To prove a *new* problem $B$ is NP-hard, reduce **FROM a known NP-complete problem $A$ TO $B$** ($A \le_p B$)—never the other way around! ("If $B$ were fast, $A$ would be fast too.")
- **Weakly vs. Strongly NP-complete:** [Subset Sum](#/subset_sum_np) runs in polynomial time *if* numbers are bounded (`<= 10^5`), whereas [Graph Coloring](#/graph_coloring) and [3-SAT](#/cnf_sat) stay hard even when every number in the input is tiny!
- **Next step when stuck with an NP-hard problem:** Either restrict input structure (trees, DAGs, 2-SAT), use Held-Karp / branch-and-bound for small $n$, or switch to [Approximation Algorithms](#/topic/approximation).

## 1. The formal framework
**Problems as languages.** An *abstract problem* relates instances to solutions; a *decision problem* answers yes/no. Optimisation problems become decision problems by adding a threshold ("is there a clique of size $\ge k$?"). The decision version is never harder than the optimisation version, so showing the decision version hard shows the optimisation version hard; conversely, binary search on $k$ plus self-reduction usually recovers the optimum and a witness from a decision oracle.

An instance is presented as a binary string through an **encoding**. Two encodings are *polynomially related* if each can be computed from the other in polynomial time; all reasonable encodings are (adjacency matrix vs lists, binary vs decimal). Unary numbers are the exception — they make a pseudo-polynomial algorithm look polynomial. A decision problem is then the **language** $L \subseteq \{0,1\}^*$ of encodings of yes-instances.

| Class | Definition | Example |
|---|---|---|
| **P** | decided by an algorithm in time $O(n^c)$ | PATH, 2-CNF-SAT, 2-COLOR |
| **NP** | $L = \{x : \exists y, \lvert y\rvert = O(\lvert x\rvert^c), A(x,y) = 1\}$ for a polynomial-time verifier $A$ | HAM-CYCLE, CLIQUE, SAT |
| **co-NP** | $\{L : \overline{L} \in \mathrm{NP}\}$ | TAUTOLOGY, "no Hamiltonian cycle" |
| **NP-hard** | every $L' \in \mathrm{NP}$ has $L' \le_p L$ (need not be in NP) | TSP-optimisation, halting problem |
| **NP-complete** | NP-hard **and** in NP | 3-CNF-SAT, VERTEX-COVER, SUBSET-SUM |

Known inclusions: $\mathrm{P} \subseteq \mathrm{NP} \cap \mathrm{co\text{-}NP}$ and $\mathrm{NP} \cup \mathrm{co\text{-}NP} \subseteq \mathrm{EXP}$ (see [NP verification](#/np_verification) for the proofs). Unknown: whether P = NP, whether NP = co-NP, whether P = NP ∩ co-NP.

**Reductions.** $L_1 \le_p L_2$ if there is a polynomial-time computable $f$ with $x \in L_1 \iff f(x) \in L_2$ for **all** $x$. Two lemmas carry the whole theory ([proofs](#/np_reductions)):
1. If $L_1 \le_p L_2$ and $L_2 \in \mathrm{P}$ then $L_1 \in \mathrm{P}$ (and likewise with NP in place of P).
2. $\le_p$ is transitive.

Hence: **if any NP-complete language is in P, then P = NP**; and if $L$ is NP-complete, $L \in \mathrm{NP}$ and $L \le_p L'$ for some $L' \in \mathrm{NP}$, then $L'$ is NP-complete too.

```mermaid
flowchart TB
  subgraph EXP["EXP"]
    subgraph NP["NP"]
      NPC["NP-complete: SAT, 3-CNF-SAT, CLIQUE, VC, HAM-CYCLE, TSP, SUBSET-SUM, 3-COLOR"]
      PP["P: sorting, shortest paths, 2-SAT, 2-COLOR, matching"]
    end
  end
  H["NP-hard (may lie outside NP)"] -.contains.-> NPC
```
(The picture assumes P ≠ NP; if P = NP the NP region collapses to P.)

## 2. The first NP-complete problem and the reduction tree
**CIRCUIT-SAT** — "does this Boolean combinational circuit (AND, OR, NOT gates, one output) have an input making the output 1?" — is NP-complete. *In NP:* the certificate is the value on every wire; check each gate locally. *NP-hard (Cook–Levin idea):* for $L \in \mathrm{NP}$ with verifier $A$ running in time $T(n)$, the whole computation of $A$ on input $(x, y)$ is a sequence of $T(n)$ machine configurations, each of polynomial size, and one step of the machine is a fixed combinational circuit $M$. Chaining $T(n)$ copies of $M$, hard-wiring $x$ and leaving the bits of $y$ as inputs, gives a polynomial-size circuit that outputs 1 iff some certificate $y$ makes $A(x,y) = 1$, i.e. iff $x \in L$.

From there every new proof needs just one reduction:

```mermaid
flowchart TD
  CS["CIRCUIT-SAT"] --> SAT["SAT"] --> T["3-CNF-SAT"]
  T --> CL["CLIQUE"] --> VC["VERTEX-COVER"] --> HC["HAM-CYCLE"] --> TSP["TSP"]
  T --> SS["SUBSET-SUM"]
  T -.->|"companion"| COL["3-COLOR"]
  CL -.->|"companion"| IS["INDEPENDENT-SET"]
  VC -.->|"companion"| SC["SET-COVER"]
  SS -.->|"companion"| PART["PARTITION / KNAPSACK"]
```

| Reduction | Gadget idea | Size | Page |
|---|---|---|---|
| CIRCUIT-SAT ≤ₚ SAT | a variable per wire, a clause-like formula "output ↔ gate(inputs)" per gate | linear | [SAT](#/cnf_sat) |
| SAT ≤ₚ 3-CNF-SAT | parse tree → one 3-variable formula per node → CNF via truth table → pad to 3 literals | linear | [SAT](#/cnf_sat) |
| 3-CNF-SAT ≤ₚ CLIQUE | vertex per literal occurrence; edges between consistent literals of different clauses; $k$ = #clauses | $O(m^2)$ | [reductions](#/np_reductions) |
| CLIQUE ≤ₚ VERTEX-COVER | complement graph, $k \mapsto \lvert V\rvert - k$ | $O(V^2)$ | [reductions](#/np_reductions) |
| VERTEX-COVER ≤ₚ HAM-CYCLE | a 12-vertex widget per edge, threaded by $k$ selector vertices | $12\lvert E\rvert + k$ vertices | [Hamiltonian](#/hamiltonian_cycle) |
| HAM-CYCLE ≤ₚ TSP | cost 0 on edges, 1 on non-edges, bound 0 | $O(V^2)$ | [reductions](#/np_reductions) |
| 3-CNF-SAT ≤ₚ SUBSET-SUM | decimal digits per variable and per clause; slack numbers; no carries | $2n+2m$ numbers | [subset sum](#/subset_sum_np) |

**The recipe** for "prove $B$ is NP-complete":
1. $B \in$ NP — give the certificate, the verifier and its polynomial running time.
2. Choose a known NP-complete $A$ that "looks like" $B$ (formulas → SAT/3-SAT; selecting vertices → CLIQUE/VC/IS; orderings → HAM-CYCLE; numbers → SUBSET-SUM).
3. Describe $f$ and argue it is polynomial in the input length.
4. $x \in A \Rightarrow f(x) \in B$ (turn a solution of $x$ into one of $f(x)$).
5. $f(x) \in B \Rightarrow x \in A$ (turn **any** solution of $f(x)$ back into one of $x$). This is usually the harder direction.

**Three styles of reduction.** *Restriction*: $A$ is a special case of $B$ (HAM-CYCLE is TSP with 0/1 costs; HAM-PATH is LONGEST-PATH with $k = n - 1$). *Local replacement*: replace each piece of the instance by a small structure (clause splitting in SAT → 3-CNF, complement graph). *Component design*: build gadgets that force choices (variable gadgets) and check constraints (clause gadgets) — CLIQUE, SUBSET-SUM, 3-COLOR, HAM-CYCLE.

## 3. Boundaries between easy and hard
| In P | NP-complete | What changes |
|---|---|---|
| [2-CNF-SAT](#/two_cnf_sat) | [3-CNF-SAT](#/cnf_sat) | 2-clauses are implications → SCCs |
| 2-COLOR (bipartite test) | [3-COLOR](#/graph_coloring) | two colours alternate along paths; three do not |
| [Euler tour](#/euler_tour) (every edge once) | [HAM-CYCLE](#/hamiltonian_cycle) (every vertex once) | local degree test vs global ordering |
| shortest simple path ([Dijkstra](#/dijkstra), [Bellman–Ford](#/bellman_ford)) | longest simple path | no negative cycles vs every cycle "positive" |
| longest path in a DAG ([DAG shortest paths](#/dag_shortest_paths)) | longest simple path in a general graph | acyclicity removes the "simple" constraint |
| min cut ([max flow](#/ford_fulkerson)) | max cut | max-flow/min-cut duality has no analogue for max cut |
| [bipartite matching](#/maximum_bipartite_matching) | 3-dimensional matching | augmenting paths work for pairs, not triples |
| CLIQUE with fixed $k$ ($O(n^k)$) | CLIQUE with $k$ in the input | $k$ in the exponent is polynomial only for constant $k$ |
| SUBSET-SUM with unary / bounded numbers | SUBSET-SUM in binary | pseudo-polynomial $O(nt)$ |

**Pseudo-polynomial and strong NP-completeness.** An algorithm is *pseudo-polynomial* if its running time is polynomial in the input length and the **numeric value** of the largest number (e.g. $O(nt)$ for subset sum, $O(nW)$ for [0-1 knapsack](#/knapsack_01)). A problem that stays NP-complete even when all numbers are bounded by a polynomial in the input length is **strongly NP-complete** (3-SAT, CLIQUE, HAM-CYCLE, TSP, 3-PARTITION). Unless P = NP, strongly NP-complete problems have no pseudo-polynomial algorithm and no FPTAS; weakly NP-complete ones (SUBSET-SUM, PARTITION, KNAPSACK) may have both.

## 4. Coping with NP-hardness
1. **Exact but exponential, done cleverly.** Dynamic programming over subsets ([Held–Karp](#/hamiltonian_cycle), $\Theta(n^2 2^n)$), meet in the middle ([subset sum](#/subset_sum_np), $O(2^{n/2} n)$), branch and bound, DPLL/CDCL for [SAT](#/cnf_sat), ILP solvers.
2. **Exploit structure.** Trees, bipartite or planar graphs, DAGs, bounded treewidth, 2-literal clauses, small numbers.
3. **Parameterise.** Running time $f(k) \cdot \mathrm{poly}(n)$ for a small parameter $k$: e.g. vertex cover of size $\le k$ by a bounded search tree (pick an uncovered edge $uv$; one of $u, v$ is in the cover; branch) in $O(2^k (V + E))$ time — polynomial for each fixed $k$, with the exponential part confined to $k$.
4. **Approximate with a guarantee.** [Vertex cover](#/approx_vertex_cover) within 2, [metric TSP](#/approx_tsp) within 2, [set cover](#/greedy_set_cover) within $\ln n + 1$, [subset sum](#/approx_subset_sum) within $1 + \varepsilon$ — see [Approximation Algorithms](#/topic/approximation). General TSP has no constant-factor approximation unless P = NP.
5. **Heuristics.** Local search, simulated annealing, greedy with restarts — no guarantee, often excellent in practice.

## Common mistakes and exam traps
- **Reducing in the wrong direction.** To show $B$ hard: (known hard $A$) $\le_p B$. Showing $B \le_p$ SAT proves only $B \in$ NP.
- **Forgetting membership in NP.** NP-hard + in NP = NP-complete; without step 1 you have only NP-hardness (TSP-optimisation is NP-hard but, as a function problem, not in NP).
- **One-directional correctness.** "If $\varphi$ is satisfiable, the graph has a $k$-clique" is half a proof; the converse must handle *every* clique, including ones that do strange things.
- **Using the answer inside the reduction.** $f$ must be computable without knowing whether $x \in A$.
- **Exponential-size constructions.** Writing numbers in unary, one gadget per assignment, or a formula that duplicates subformulas at fan-out.
- **"NP = not polynomial", "NP-hard problems are in NP", "NP-complete means exponential".** All false (or unknown).
- **Calling $O(nt)$ polynomial** for subset sum, or $O(n^k)$ polynomial for CLIQUE with $k$ in the input.
- **Mixing up Euler and Hamilton, 2-SAT and 3-SAT, 2-COLOR and 3-COLOR.**
- **Believing approximation transfers through reductions.** A polynomial reduction preserves yes/no answers, not solution quality: vertex cover has a 2-approximation, but its complement INDEPENDENT-SET has no constant-factor approximation unless P = NP.

## Cheat sheet
| Fact | Statement |
|---|---|
| Verifier | $A(x,y)$ poly in $\lvert x\rvert$, certificate $\lvert y\rvert = O(\lvert x\rvert^c)$; sound and complete |
| Inclusions | $\mathrm{P} \subseteq \mathrm{NP} \subseteq \mathrm{EXP}$; $\mathrm{P} \subseteq \mathrm{co\text{-}NP}$ |
| Reduction | $x \in A \iff f(x) \in B$, $f$ poly-time; transitive; $B \in \mathrm{P} \Rightarrow A \in \mathrm{P}$ |
| NPC test | in NP + one reduction from a known NPC problem |
| Key consequence | some NPC problem in P $\iff$ P = NP |
| Chain | CIRCUIT-SAT → SAT → 3-CNF-SAT → {CLIQUE → VC → HAM-CYCLE → TSP, SUBSET-SUM} |
| SAT → CLIQUE | $3m$ vertices, edges between non-complementary literals of different clauses, $k = m$ |
| CLIQUE → VC | $\langle \overline{G}, \lvert V\rvert - k\rangle$ |
| HAM → TSP | cost 0 / 1, bound 0 (or 1 / 2, bound $\lvert V\rvert$ for metric TSP) |
| 3-SAT → SUBSET-SUM | digits: 1 per variable, 4 per clause; slacks 1 and 2; max column sum 6 |
| Easy sides | 2-SAT $O(n+m)$; 2-COLOR $O(V+E)$; Euler $O(V+E)$; DAG longest path $O(V+E)$ |
| Exact exponential | brute-force SAT $O(2^n m)$; Held–Karp $\Theta(n^2 2^n)$ time, $\Theta(n 2^n)$ space; subset-sum DP $\Theta(nt)$; MITM $O(2^{n/2} n)$ |
| Greedy colouring | $\le \Delta + 1$ colours; $\omega \le \chi \le \Delta + 1$ |

## Practice problems
**1.** Assume P ≠ NP. True or false, with a reason: (a) if $A \le_p B$ and $B \in$ NP then $A \in$ NP; (b) if $A \le_p B$ and $A \in$ P then $B \in$ P; (c) if $A$ is NP-complete and $A \le_p B$ then $B$ is NP-hard; (d) every NP-hard problem is in NP.

**Solution.** (a) True: compute $f(x)$, then verify a certificate for $f(x)$; the composite is a polynomial verifier for $A$. (b) False: everything in P reduces to everything non-trivial; e.g. PATH $\le_p$ SAT, yet SAT ∉ P (under the assumption). (c) True: every $L \in$ NP has $L \le_p A \le_p B$ by transitivity. (d) False: the halting problem is NP-hard (SAT reduces to it: map $\varphi$ to a program that searches for a satisfying assignment, halts if it finds one and loops forever otherwise) but undecidable, so not in NP.

**2.** Show that 4-CLIQUE = $\{G : G$ has a clique of 4 vertices$\}$ is in P. Why does this not contradict the NP-completeness of CLIQUE?

**Solution.** Check all $\binom{n}{4} = O(n^4)$ quadruples, each with 6 adjacency look-ups: $O(n^4)$. For CLIQUE, $k$ is part of the input and can be $n/2$; $\binom{n}{n/2} \approx 2^n/\sqrt{n}$ is exponential. A fixed exponent is polynomial; an exponent that grows with the input is not.

**3.** DOUBLE-SAT asks whether a CNF formula has at least two satisfying assignments. Prove it NP-complete.

**Solution.** In NP: certificate = two distinct assignments; check both satisfy $\varphi$ and differ. Hardness, SAT ≤ₚ DOUBLE-SAT: $\varphi \mapsto \varphi' = \varphi \land (y \lor \lnot y)$ with a fresh variable $y$. If $\varphi$ has a model $\alpha$, then $\alpha \cup \{y = T\}$ and $\alpha \cup \{y = F\}$ are two models of $\varphi'$. If $\varphi'$ has two models, each restricted to the original variables satisfies $\varphi$, so $\varphi$ is satisfiable. The construction is linear.

**4.** HALF-CLIQUE asks whether an $n$-vertex graph ($n$ even) has a clique of size $n/2$. Reduce CLIQUE to it.

**Solution.** Given $\langle G, k\rangle$ with $n$ vertices. If $2k \ge n$, add $2k - n$ isolated vertices: $n' = 2k$, and a clique of size $k = n'/2$ must lie in $G$ (isolated vertices join no clique of size ≥ 2). If $2k < n$, add $n - 2k$ new vertices adjacent to everything (including each other): $n' = 2n - 2k$; a $k$-clique of $G$ plus the new vertices has size $n - k = n'/2$, and conversely any clique of size $n - k$ contains at most $n - 2k$ new vertices, so at least $k$ old ones forming a clique of $G$. Polynomial; brute-force checked on 300 random instances. HALF-CLIQUE ∈ NP is immediate, so it is NP-complete.

**5.** Suppose `SATDECIDE(φ)` answers SAT in polynomial time. Find a satisfying assignment with at most $n + 1$ calls.

**Solution.** If `SATDECIDE(φ)` is false, stop. Otherwise for $i = 1..n$: if `SATDECIDE(φ[x_i := T])` is true, fix $x_i = T$ and replace $\varphi$ by $\varphi[x_i := T]$; else fix $x_i = F$ and replace $\varphi$ by $\varphi[x_i := F]$ (which must be satisfiable, since $\varphi$ was). Invariant: the current $\varphi$ is satisfiable. After $n$ steps all variables are fixed and the assignment satisfies the original formula. This *self-reducibility* is why decision versions capture the difficulty of search versions.

**6.** LONGEST-PATH = $\{\langle G, u, v, k\rangle :$ $G$ has a simple $u$–$v$ path with at least $k$ edges$\}$. Show it is NP-complete, and explain why longest paths in a DAG are easy.

**Solution.** In NP: certificate = the path; check simplicity, edges and length. Hardness from HAM-PATH with fixed ends (NP-complete; a variant of HAM-CYCLE): $\langle G, u, v\rangle \mapsto \langle G, u, v, |V| - 1\rangle$; a simple path with $|V|-1$ edges visits every vertex. In a DAG every path is simple, so "longest path" has optimal substructure and is solved by DP in topological order in $O(V + E)$ (negate weights and run [DAG shortest paths](#/dag_shortest_paths)). In general graphs, cycles break that substructure.

**7.** Prove: if P = NP, then every language $L \in$ P with $L \ne \emptyset$ and $L \ne \{0,1\}^*$ is NP-complete.

**Solution.** Pick fixed strings $y \in L$ and $n \notin L$. For any $L' \in$ NP = P, define $f(x) = y$ if $x \in L'$ (decided in polynomial time) and $f(x) = n$ otherwise. $f$ is polynomial and $x \in L' \iff f(x) \in L$, so $L' \le_p L$. With $L \in$ P ⊆ NP, $L$ is NP-complete. (So proving that some problem in P is *not* NP-complete would prove P ≠ NP.)

**8.** Show TAUTOLOGY (formulas true under every assignment) is in co-NP, and that if TAUTOLOGY ∈ NP then NP = co-NP.

**Solution.** The complement, "some assignment falsifies $\varphi$", has a certificate (the falsifying assignment) checked in linear time, so it is in NP and TAUTOLOGY ∈ co-NP. Moreover $\varphi \mapsto \lnot\varphi$ reduces SAT to the complement of TAUTOLOGY ($\varphi$ satisfiable iff $\lnot\varphi$ is not a tautology), so TAUTOLOGY is co-NP-complete. If it were in NP, every $L \in$ co-NP would satisfy $L \le_p$ TAUTOLOGY ∈ NP, hence co-NP ⊆ NP; taking complements gives NP ⊆ co-NP, so NP = co-NP.

**9.** A vertex-cover instance has $V = 10^6$, $E = 5 \times 10^6$ and asks for a cover of size $k = 20$. Estimate the bounded-search-tree running time and compare with trying all $\binom{V}{k}$ subsets.

**Solution.** The search tree has depth $\le k$ and branching 2, so at most $2^{20} \approx 10^6$ leaves, each costing $O(V + E) \approx 6 \times 10^6$ steps: about $6 \times 10^{12}$ in the crude bound (and far less with simple reductions such as "a vertex of degree $> k$ must be in the cover"). $\binom{10^6}{20} \approx 10^{120}/20! \approx 4 \times 10^{101}$ — hopeless. The problem is still NP-complete because $k$ may grow with $n$.

**10.** For $\varphi = (x_1 \lor x_2 \lor \lnot x_3)(\lnot x_1 \lor x_2 \lor x_3)$, how many vertices and edges does the SAT → CLIQUE graph have, and what clique size is asked for? Exhibit a clique if one exists.

**Solution.** 6 vertices, $k = 2$. Cross-clause pairs $3 \times 3 = 9$; complementary ones: $x_1/\lnot x_1$ and $\lnot x_3/x_3$, so 7 edges. The assignment $x_2 = T$ satisfies both clauses; the vertices "$x_2$ in clause 1" and "$x_2$ in clause 2" are joined, forming a 2-clique ✓.
