# Approximation Algorithms

## Introduction
So you proved the problem your boss wants solved is NP-complete—now what? You can't just shrug and say "wait $2^n$ years"! **Chapter 35 of CLRS** (`Ch. 37` in 1e) shows how to design **fast polynomial-time algorithms with a mathematical guarantee**: instead of finding the 100% optimal answer, you prove your solution is **always within factor $\rho$** of the true optimum (e.g., at most $2\times$ optimal cost, or at least $(1-\varepsilon)\times$ optimal profit), even on adversarial inputs!

## What Problem Is It Solving?
- **Constant-factor approximations ($\rho = 2$):** Fast combinatorial or LP-rounded solutions within $2\times$ of OPT ([Vertex Cover 2-Approx](#/approx_vertex_cover), [Metric TSP 2-Approx](#/approx_tsp), [Weighted Vertex Cover by LP Rounding](#/lp_rounding_vertex_cover), [k-Center Clustering](#/k_center), [Parallel Machine Scheduling](#/list_scheduling), [Maximal Matching](#/weighted_cover_knapsack_ptas)).
- **Logarithmic approximation where constant is impossible:** Cover all elements cleanly within $H(n) \approx \ln n$ of OPT ([Greedy Set Cover](#/greedy_set_cover), [Weighted Set Cover](#/weighted_cover_knapsack_ptas)).
- **Arbitrarily close to optimal — FPTAS ($(1+\varepsilon)$ / $(1-\varepsilon)$):** Trade runtime polynomial in $1/\varepsilon$ for near-exact answers ([Subset Sum FPTAS](#/approx_subset_sum), [0-1 Knapsack FPTAS](#/weighted_cover_knapsack_ptas)).
- **Coin-flip & derandomized approximations:** Hit $7/8$ of clauses in MAX-3-CNF or $1/2$ of edges in MAX-CUT simply by flipping coins—then remove randomness deterministically ([Randomized Approximation](#/randomized_approximation)).

```mermaid
flowchart TD
  H["Hard Optimization Problem"] --> C{"How close to OPT\ncan we get in Poly Time?"}
  C -->|"(1 ± ε) for any ε > 0"| FPTAS["FPTAS: Subset Sum, 0-1 Knapsack\nTime grows with 1/ε"]
  C -->|"Constant factor ρ (e.g. 2)"| CONST["Vertex Cover, Metric TSP, k-Center, LPT"]
  C -->|"Logarithmic H(n) ≈ ln n"| LOG["Set Cover\n(no constant factor unless P = NP!)"]
```

## Algorithms & Trade-Offs

| Algorithm | Ratio $\rho$ | Runtime | Prerequisite | Key Trade-Off |
|---|---|---|---|---|
| [Vertex Cover (Maximal Matching)](#/approx_vertex_cover) vs. [LP Rounding](#/lp_rounding_vertex_cover) | **2-approx** (both) | $O(V + E)$ vs. LP solve | Unweighted vs. **Weighted** vertices | Picking both endpoints of a maximal matching is linear-time and super simple, **but** ignores vertex weights! LP rounding (`x_v >= 0.5`) handles arbitrary weights while keeping the factor-2 guarantee. |
| [Metric TSP (MST + Preorder)](#/approx_tsp) vs. General TSP | **2-approx** (1.5 with Christofides) | $O(V^2)$ / $O(E \lg V)$ | **Triangle inequality** must hold | If distances satisfy $d(u,w) \le d(u,v)+d(v,w)$, doubling an MST gives a fast 2-approximation; **without** triangle inequality, *no* constant-factor poly-time approximation exists unless $\mathbf{P}=\mathbf{NP}$! |
| [Greedy Set Cover](#/greedy_set_cover) / [Weighted Set Cover](#/weighted_cover_knapsack_ptas) | **$H(d) \le \ln n + 1$** | $O(\sum |S_i|)$ | Any sets | Notice the counterintuitive trap: greedy works remarkably well ($H(n)$), **yet** you cannot beat $(1-o(1))\ln n$ unless $\mathbf{P}=\mathbf{NP}$! |
| [FPTAS for Subset Sum](#/approx_subset_sum) & [0-1 Knapsack](#/weighted_cover_knapsack_ptas) | **$(1 \pm \varepsilon)$** | $O(n^2\ln t/\varepsilon)$ or $O(n^3/\varepsilon)$ | Tolerance $\varepsilon > 0$ | Trimming close numbers or rounding item values trades exactness for speed: smaller $\varepsilon$ gives tighter accuracy at $O(1/\varepsilon)$ polynomial cost. |
| [List Scheduling](#/list_scheduling) vs. LPT (sorted jobs) | $2 - 1/m$ vs. **$4/3 - 1/(3m)$** | $O(n \lg m)$ | Identical parallel machines | Scheduling jobs in arrival order can waste up to $2\times$ makespan; simply sorting longest-job-first (`LPT`) tightens the guarantee cleanly to $4/3$. |
| [MAX-3-CNF & MAX-CUT](#/randomized_approximation) | $7/8$ and $1/2$ | $O(n + m)$ | None | Simply assigning variables uniformly at random satisfies $7/8$ of 3-SAT clauses in expectation—and conditional expectation derandomizes it deterministically! |

## Quick Rules of Thumb for CS Students
- **How do you bound an optimum you can't compute?** You compare your solution against a **lower bound** on OPT (e.g., maximal matching size $\le |\text{VC}^*|$, MST weight $\le \text{TSP}^*$, or LP relaxation optimum $\le \text{ILP}^*$).
- **Triangle inequality changes everything:** With it, Metric TSP has clean 2-approx and 1.5-approx tours; without it, even finding *any* $2^n$-factor approximation is NP-hard!
- **Watch what makes an FPTAS possible:** Problems with pseudopolynomial DP solutions ([Subset Sum](#/approx_subset_sum), [Knapsack](#/weighted_cover_knapsack_ptas)) often convert into FPTASes by scaling and rounding the DP table dimensions.

## Learning outcomes
After working through this chapter you should be able to:
- define approximation ratio, $\rho(n)$-approximation algorithm, PTAS, FPTAS and randomized approximation, and classify a running time such as $O(n^{2/\varepsilon})$ or $O(n^3/\varepsilon)$;
- prove a ratio by comparing the algorithm's output with a **bound on OPT** (matching, MST, average load, LP relaxation, charging);
- state and run every algorithm of the chapter on a small instance, with its ratio, running time and a tight example;
- explain why some problems cannot be approximated (general TSP, set cover below $\ln n$, bin packing below $3/2$) and why strongly NP-hard problems have no FPTAS;
- choose a technique (greedy, LP rounding, DP with rounding, randomization, local search) for a new covering, packing or scheduling problem.

## Definitions you must know exactly
**Optimisation problem.** Each instance has feasible solutions with positive costs; we want one of minimum cost (*minimisation*) or maximum cost (*maximisation*). Write $C$ for the cost of the algorithm's solution and $C^*$ for the optimum.

**Approximation ratio.** An algorithm has ratio $\rho(n)$ if for every input of size $n$
$$\max\Bigl(\frac{C}{C^*},\ \frac{C^*}{C}\Bigr)\le\rho(n).$$
This is the book's convention: the ratio is always $\ge1$, and $\rho=1$ means optimal. For minimisation it reads $C\le\rho\,C^*$; for maximisation $C\ge C^*/\rho$. Many papers write maximisation ratios as fractions ("a $7/8$-approximation" = ratio $8/7$ here); be ready to translate.

**Approximation scheme.** An algorithm that takes the instance and $\varepsilon>0$ and is a $(1+\varepsilon)$-approximation for every fixed $\varepsilon$.
- **PTAS**: for each fixed $\varepsilon$ the time is polynomial in $n$ (e.g. $O(n^{2/\varepsilon})$ is allowed).
- **FPTAS**: the time is polynomial in **both** $n$ and $1/\varepsilon$ (e.g. $O((1/\varepsilon)^2n^3)$).

**Randomized $\rho(n)$-approximation.** The **expected** cost satisfies the ratio bound. [MAX-3-CNF](#/randomized_approximation) is the chapter's example.

**Polynomial time is required.** An exponential-time exact algorithm is trivially a 1-approximation; the whole point is speed with a guarantee on *every* input (not just on average or on typical inputs).

## The central proof pattern: compare with a bound on OPT
We cannot compute $C^*$, so every ratio proof sandwiches it. For **minimisation**: find a quantity $B$ with $B\le C^*$ that the algorithm can relate to its own cost, and show $C\le\rho B$. Then $C\le\rho B\le\rho C^*$. For **maximisation**, use an upper bound $B\ge C^*$ and show $C\ge B/\rho$.

| Algorithm | Bound on OPT used | How the output is charged to it | Ratio |
|---|---|---|---|
| [APPROX-VERTEX-COVER](#/approx_vertex_cover) | maximal matching $A$: $C^*\ge|A|$ | output $=2|A|$ vertices | 2 |
| [APPROX-TSP-TOUR](#/approx_tsp) | MST: $c(T)\le c(H^*)$ | tour $\le$ full walk $=2c(T)$ (triangle inequality) | 2 |
| [GREEDY-SET-COVER](#/greedy_set_cover) | (implicit) each optimal set absorbs $\le H(|S|)$ of the charge | charge $1/k$ per newly covered element | $H(d)$ |
| [LP-rounding VC](#/lp_rounding_vertex_cover) | LP optimum $z^*\le C^*$ | rounding at $\tfrac12$ at most doubles each variable | 2 |
| [List scheduling](#/list_scheduling) | $C^*\ge\sum p/m$ and $C^*\ge\max p$ | last job starts before the average load | $2-1/m$ |
| [First Fit](#/bin_packing) | $C^*\ge\lceil S/C\rceil$ | consecutive bins hold $>C$ together | 2 |
| [Farthest-first](#/k_center) | $k+1$ points pairwise $\ge r$ need two in one optimal cluster | triangle inequality through the shared centre | 2 |
| [Random MAX-3-CNF](#/randomized_approximation) | $C^*\le m$ (upper bound) | each clause satisfied with probability $7/8$ | $8/7$ |
| [Subset-sum FPTAS](#/approx_subset_sum) | exact list $P_i$ contains $C^*$ | each trimmed sum has a representative within $(1+\delta)^i$ | $1+\varepsilon$ |
| [Knapsack FPTAS](#/weighted_cover_knapsack_ptas) | $C^*\ge v_{\max}$ | rounding loses $<K$ per item, total $<nK=\varepsilon v_{\max}$ | $1/(1-\varepsilon)$ |

A good bound is one that the algorithm's structure makes visible. If an exam asks you to design an approximation algorithm, start by listing cheap lower (or upper) bounds on OPT, then design the algorithm so that its cost can be charged to one of them.

## Design techniques and when they apply
1. **Greedy with a charging argument.** Make the locally best choice; distribute the algorithm's cost over elements and bound the share that any optimal piece can absorb (set cover, weighted set cover). Typical ratio: logarithmic.
2. **Combinatorial structures that bound OPT.** Matchings bound covers, spanning trees bound tours, the average load bounds a makespan. Typical ratio: a small constant.
3. **LP relaxation and rounding.** Write an integer program, relax $x\in\{0,1\}$ to $0\le x\le1$, solve the LP in polynomial time, round. The LP value is a bound on OPT for free; the ratio is what rounding loses. The ratio of the best integer solution to the LP optimum on the worst instance is the **integrality gap** — no analysis against $z^*$ can beat it.
4. **Dynamic programming plus rounding or trimming.** If a pseudo-polynomial DP exists (time polynomial in the numbers' *values*), shrink the numbers — trim lists of sums, or scale values by $K$ — so the table becomes polynomial in $n$ and $1/\varepsilon$. This is how FPTASes are made.
5. **Randomization and derandomization.** A random choice often gives a good expected ratio via linearity of expectation; the method of conditional expectations turns it into a deterministic algorithm with the same guarantee.
6. **Local search.** Move to a better neighbouring solution while one exists; prove that every local optimum is near-optimal and that the number of moves is polynomial (MAX-CUT: at least half the edges, at most $|E|$ moves).

## How the algorithms relate
```mermaid
flowchart TD
  SC["Set cover: greedy H(d)"] -->|"elements = edges, sets = vertices"| VC["Vertex cover"]
  VC --> VCM["Matching 2-approx (unweighted)"]
  VC --> VCL["LP rounding 2-approx (weighted)"]
  SC --> WSC["Weighted set cover: greedy H(d)"]
  SS["Subset sum FPTAS (trimming)"] -->|"same idea: shrink numbers in a DP"| KN["Knapsack FPTAS (value scaling)"]
  BP["Bin packing"] <-->|"capacity = makespan bound"| PS["Parallel machine scheduling"]
  KC["k-center"] -->|"hardness via"| DS["Dominating set"]
  TSP["Metric TSP"] -->|"lower bound"| MST["Minimum spanning tree"]
```
- **Vertex cover is set cover** with frequency 2 (each edge lies in exactly two vertex-sets). Greedy set cover then gives $H(\Delta)$, the matching algorithm gives 2, and LP rounding with threshold $1/f$ gives $f$ for any frequency $f$.
- **Subset sum and knapsack** both have pseudo-polynomial DPs and both get FPTASes by making the numbers small, one by trimming the list of reachable sums, the other by scaling values.
- **Bin packing and scheduling** are two views of the same packing: "can the jobs fit on $m$ machines within time $T$?" is "do the items fit into $m$ bins of capacity $T$?". Both are NP-hard via PARTITION, and in both, sorting large items first (FFD, LPT) improves the worst case.
- **k-center, metric TSP and vertex cover** each have a factor-2 algorithm; for k-center 2 is provably best possible unless P = NP, for vertex cover 2 is best possible under the Unique Games Conjecture, and metric TSP has a better (3/2) algorithm.
- **Matching** appears twice: as the lower-bound certificate for vertex cover, and as a problem of its own where any maximal matching is half of the maximum.

## Hardness of approximation
Approximation has its own lower-bound theory. A **gap-introducing reduction** maps yes-instances of an NP-complete problem to instances with OPT $\le a$ and no-instances to OPT $>\rho a$ (for minimisation). A $\rho$-approximation would separate the two cases, so none exists unless P = NP.

- **General TSP:** from HAM-CYCLE, edges cost 1 and non-edges $\rho|V|+1$; Hamiltonian graphs give OPT $=|V|$, others give OPT $>\rho|V|$. So no constant (indeed no polynomial-time computable) ratio exists.
- **Bin packing:** from PARTITION with capacity $\tfrac12\sum a_i$: OPT is 2 or at least 3, so no ratio below $3/2$.
- **k-center:** from DOMINATING-SET with distances 1 and 2: OPT is 1 or 2, so no ratio below 2.
- **Strongly NP-hard problems have no FPTAS** (unless P = NP) when the objective is an integer bounded by a polynomial $q(n)$ in the instance's size and unary-coded numbers: run the FPTAS with $\varepsilon=1/(q(n)+1)$; an error smaller than 1 on an integer objective means the answer is exact, in time polynomial in $n$ and $q(n)$ — a pseudo-polynomial exact algorithm for a strongly NP-hard problem. Bin packing and $P\|C_{\max}$ with $m$ in the input fall here.

Known landscape (companion material; the deep results come from the PCP theorem and are not proved in the course):

| Problem | Best known polynomial ratio | Hardness (unless P = NP, or as noted) |
|---|---|---|
| Vertex cover | 2 | no ratio below about 1.36 (Dinur–Safra); $2-\varepsilon$ under the Unique Games Conjecture |
| Set cover | $H(n)\le\ln n+1$ | $(1-\varepsilon)\ln n$ (Dinur–Steurer) |
| General TSP | none | no constant ratio |
| Metric TSP | $3/2$ (Christofides; marginally better since 2021) | some constant $>1$ |
| Euclidean TSP | PTAS (Arora; Mitchell) | — |
| MAX-3-CNF | $8/7$ | $8/7-\varepsilon$ (Håstad) |
| MAX-CUT | $\approx1/0.878$ (Goemans–Williamson) | tight under the Unique Games Conjecture |
| k-center | 2 | $2-\varepsilon$ |
| Bin packing | asymptotic PTAS; FFD $\tfrac{11}9\mathrm{OPT}+\tfrac69$ | absolute ratio $3/2-\varepsilon$ |
| $P\|C_{\max}$ | PTAS | no FPTAS (strongly NP-hard) |
| Subset sum, 0-1 knapsack | FPTAS | — |

## Edition notes
The 1st edition's chapter (Ch. 37) covers vertex cover, TSP, set cover and the subset-sum FPTAS. The 2nd edition onward (Ch. 35 in the 2nd–4th editions) adds the randomized MAX-3-CNF algorithm and weighted vertex cover by LP rounding. Bin packing, parallel-machine scheduling, weighted set cover, maximal matching, maximum spanning trees and knapsack approximation appear as end-of-chapter problems; k-center is companion material. The individual pages carry the edition tags of their implementations.

## Common mistakes and exam traps
- **Wrong direction of the bound.** For minimisation you need a *lower* bound on OPT; an upper bound proves nothing. LP relaxations give lower bounds for minimisation and upper bounds for maximisation.
- **Ratio vs. additive error.** $C\le2\,C^*$ is multiplicative; $C\le C^*+1$ (additive) is a different, usually much stronger, statement.
- **"Within a factor" for maximisation.** Ratio $8/7$ means $C\ge\tfrac78C^*$, not $C\le\tfrac87C^*$.
- **Triangle inequality.** The TSP and k-center ratios need it; the non-metric versions have no constant-factor algorithm.
- **Maximal vs. maximum matching.** The vertex-cover algorithm needs only a maximal one, found greedily.
- **Charging on the wrong objects.** In set cover the charge goes to *elements*; a set's total is bounded because it was a *candidate* at each step.
- **PTAS vs. FPTAS.** $O(n^{1/\varepsilon})$ is a PTAS but not an FPTAS; $O(n^2\ln t/\varepsilon)$ is an FPTAS because $\ln t$ is polynomial in the input length.
- **Pseudo-polynomial is not polynomial.** $O(nt)$ or $O(nW)$ is exponential in the number of bits of $t$ or $W$.
- **Expected vs. guaranteed.** A randomized ratio holds in expectation; derandomize or repeat to get a guarantee per run.
- **Ratio of the algorithm vs. hardness of the problem.** "Greedy set cover is $\Theta(\lg n)$ off on some inputs" is a statement about the algorithm; "no algorithm beats $\ln n$" is a statement about the problem.
- **Integrality gap.** If the LP's integrality gap is $g$, rounding that LP cannot be proved better than $g$ against $z^*$ (vertex cover: gap $\to2$ on $K_n$).

## Cheat sheet
| Problem / algorithm | Ratio | Time | Key inequality | Tight or bad example |
|---|---|---|---|---|
| Vertex cover, maximal matching | 2 | $O(V+E)$ | $|C|=2|A|\le2|C^*|$ | $K_{n,n}$ |
| Weighted VC, LP rounding | 2 | one LP | $w(C)\le2z^*\le2\,\mathrm{OPT}$ | 5-cycle: $w(C)=2z^*$ |
| Metric TSP, MST preorder | 2 | $\Theta(V^2)$ | $c(H)\le2c(T)\le2c(H^*)$ | — |
| Metric TSP, Christofides | 3/2 | $O(V^3)$ (matching) | $c(M)\le\mathrm{OPT}/2$ | — |
| Set cover, greedy | $H(d)\le\ln d+1$ | $O(\sum|S|)$ with buckets | $\sum_{x\in S}c_x\le H(|S|)$ | doubling family: $k$ vs. 2 |
| Subset sum, trimming | $1+\varepsilon$ | $O(n^2\ln t/\varepsilon)$ | $(1+\frac{\varepsilon}{2n})^n\le e^{\varepsilon/2}\le1+\varepsilon$ | — |
| 0-1 knapsack, value scaling | $1/(1-\varepsilon)$ | $O(n^3/\varepsilon)$ | loss $<nK=\varepsilon v_{\max}\le\varepsilon\,\mathrm{OPT}$ | — |
| MAX-3-CNF, random | $8/7$ expected | $O(n)$; derandomized $O(nm)$ | $\Pr[\text{clause sat}]=7/8$ | all 8 sign patterns on 3 variables |
| MAX-CUT, random / local search | 2 | $O(V+E)$ / $O(E(V+E))$ | each edge cut w.p. $\tfrac12$ | — |
| Bin packing, NF / FF | 2 | $O(n)$ / $O(n\lg n)$ | consecutive bins $>C$ | NF: items $k,1,k,1,\dots$, cap $2k$ |
| Bin packing, FFD | $\tfrac{11}9\mathrm{OPT}+\tfrac69$ | $O(n\lg n)$ | — | — |
| Scheduling, list | $2-1/m$ | $O(n\lg m)$ | $s\le(\sum p-p_j)/m$ | $m(m-1)$ unit jobs then one of length $m$ |
| Scheduling, LPT | $\tfrac43-\tfrac1{3m}$ | $O(n\lg n)$ | $p_j\le C^*/3$ or $\le2$ jobs per machine | $m=2$: $3,3,2,2,2$ |
| k-center, farthest-first | 2 (best possible) | $O(nk)$ | pigeonhole on $k+1$ separated points | points $0,1,3,10,11,20,24$, $k=3$ |
| Maximal matching vs. maximum | 2 | $O(V+E)$ | $|M^*|\le2|M|$ | path $a-b-c-d$, middle edge first |

Useful facts: $H(d)=\sum_{i=1}^d\frac1i\le\ln d+1$; $(1+x/n)^n\le e^x$; $e^x\le1+x+x^2$ for $0\le x\le1$; $\ln(1+\delta)\ge\delta/(1+\delta)$; $\frac1{1+\varepsilon}\ge1-\varepsilon$.

## Practice problems
1. A minimisation algorithm with ratio $1.5$ returns a solution of cost 150. A maximisation algorithm with ratio $1.25$ returns value 200. What do you know about each optimum?
   **Solution.** Minimisation: $C\le1.5C^*$ gives $C^*\ge100$, and $C^*\le C=150$ (the output is feasible). So $100\le C^*\le150$. Maximisation: $C\ge C^*/1.25$ gives $C^*\le250$, and $C^*\ge200$. So $200\le C^*\le250$.

2. Classify each running time of an approximation scheme as FPTAS, PTAS-but-not-FPTAS, or neither: (a) $O(n^3/\varepsilon^2)$, (b) $O(n^{1/\varepsilon})$, (c) $O(2^{1/\varepsilon}n^2)$, (d) $O(n\,2^n/\varepsilon)$, (e) $O(n^2\lg W/\varepsilon)$ where $W$ is an input number.
   **Solution.** (a) FPTAS. (b) PTAS only: polynomial for each fixed $\varepsilon$ but the exponent depends on $1/\varepsilon$. (c) PTAS only: exponential in $1/\varepsilon$. (d) neither: exponential in $n$. (e) FPTAS: $\lg W$ is at most the input length.

3. Prove: if a minimisation problem is strongly NP-hard and its optimum is always an integer at most $q(n)$ for a polynomial $q$ (with numbers bounded by a polynomial), then it has no FPTAS unless P = NP.
   **Solution.** Suppose an FPTAS runs in time $p(n,1/\varepsilon)$. Choose $\varepsilon=1/(q(n)+1)$. It returns $C\le(1+\varepsilon)C^*<C^*+C^*/q(n)\le C^*+1$. Since $C$ and $C^*$ are integers, $C=C^*$. The time $p(n,q(n)+1)$ is polynomial, so we would solve a strongly NP-hard problem exactly in polynomial time on instances with polynomially bounded numbers, which implies P = NP.

4. **Hitting set with small sets.** Given sets $T_1,\dots,T_m$, each with at most 3 elements, find a minimum set $H$ of elements meeting every $T_j$. Give a 3-approximation and prove it.
   **Solution.** Scan the sets; whenever $T_j$ is not yet hit, add **all** its elements to $H$. The sets that triggered additions are pairwise disjoint (a later trigger set was not hit, so it shares no element with earlier ones). Any hitting set needs a distinct element for each of these $k$ disjoint sets, so $\mathrm{OPT}\ge k$, while $|H|\le3k$. Every set is hit when scanned or earlier, so $H$ is feasible. This is the vertex-cover matching argument with "edges" of size 3.

5. In MAX-2-CNF (each clause has exactly two literals on distinct variables), what ratio does a uniformly random assignment achieve? Generalise to clauses of exactly $k$ literals.
   **Solution.** A 2-literal clause is false with probability $\tfrac14$, so $\mathrm E[Y]=\tfrac34m\ge\tfrac34\mathrm{OPT}$: ratio $4/3$. With $k$ literals, $\Pr[\text{false}]=2^{-k}$, $\mathrm E[Y]=(1-2^{-k})m$, ratio $1/(1-2^{-k})=2^k/(2^k-1)$; $k=3$ gives $8/7$.

6. A star has a centre of weight 10 and five leaves of weight 1. Compare (a) APPROX-VERTEX-COVER ignoring weights, (b) LP rounding, (c) weighted greedy set cover.
   **Solution.** OPT $=5$ (all leaves; taking the centre costs 10). (a) The first edge picked puts the centre and one leaf in the cover, weight 11 — ratio $2.2>2$, so the unweighted algorithm has no guarantee for weights. (b) With $x_c=t$ the LP cost is at best $10t+5(1-t)=5+5t$, minimised at $t=0$: $\bar x$ puts every leaf at 1, rounding returns the leaves, weight 5. (c) Elements are the 5 edges. Ratios: centre $10/5=2$, each leaf $1/1=1$, so greedy repeatedly takes leaves: weight 5.

7. Jobs $9,7,6,5,4,3$ on $m=3$ machines. Compute $\max(\sum p/m,\ \max p,\ p_3+p_4)$ as a lower bound (jobs sorted decreasingly), LPT's makespan, and conclude.
   **Solution.** $\sum p=34$, so $\sum p/3\approx11.33$, i.e. at least 12 for integer loads; $\max p=9$; among the 4 longest jobs two share a machine, and the cheapest such pair is at least $p_3+p_4=6+5=11$. Lower bound 12. LPT: $9\to M_1$, $7\to M_2$, $6\to M_3$, $5\to M_3$ (11), $4\to M_2$ (11), $3\to M_1$ (12). Makespan $12$ equals the lower bound, so LPT is optimal here.

8. For the subset-sum FPTAS with $n=20$, $t=10^9$, $\varepsilon=0.1$: give $\delta$, the list-length bound, and compare with the exact algorithm's worst case.
   **Solution.** $\delta=\varepsilon/2n=0.1/40=0.0025$. Bound $3n\ln t/\varepsilon+2=60\cdot20.72/0.1+2\approx12{,}436$. The exact lists can hold up to $\min(2^{20},t+1)\approx10^6$ sums, so trimming gives about an 80-fold worst-case saving per list; total time is about $20\cdot12{,}436$ elementary list steps.

9. Explain why the MST-based TSP algorithm is a 2-approximation for metric costs but the same algorithm on non-metric costs can be arbitrarily bad, and why that does not contradict "general TSP has no constant-factor approximation".
   **Solution.** The bound $c(T)\le c(H^*)$ holds for any nonnegative costs, but $c(H)\le2c(T)$ uses shortcutting, which needs the triangle inequality. Example on $a,b,c,d$: $c(a,b)=c(a,c)=c(a,d)=1$, $c(b,c)=c(c,d)=1.5$, $c(b,d)=M$ (which violates $c(b,d)\le c(b,a)+c(a,d)=2$ once $M>2$). The unique MST is the star at $a$ (weight 3), and the tour $a,b,c,d$ costs $5$, so $\mathrm{OPT}\le5$. If the preorder visits the children of $a$ in the order $b,d,c$, the tour $a,b,d,c$ costs $1+M+1.5+1=M+3.5$, so the ratio grows without bound as $M\to\infty$. This is consistent with the hardness theorem: that theorem says *no* polynomial algorithm has a constant ratio on general costs, and here is one algorithm that indeed has none.

10. Show that every 3-CNF formula with $m$ clauses (distinct variables in each clause) has an assignment satisfying at least $\lceil7m/8\rceil$ clauses, and find one deterministically in polynomial time.
    **Solution.** A uniformly random assignment satisfies $7m/8$ clauses in expectation, so some assignment satisfies at least that many; the count is an integer, so at least $\lceil7m/8\rceil$. The method of conditional expectations fixes $x_1,\dots,x_n$ in turn, each time keeping the value with the larger conditional expectation; the expectation never drops below $7m/8$, and at the end it equals the number of satisfied clauses. Each step evaluates $m$ clause probabilities ($1$, or $1-2^{-k}$ with $k$ free literals), so the whole procedure is $O(nm)$.
