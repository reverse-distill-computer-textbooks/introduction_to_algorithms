# Approximate Metric TSP

## What it is
The **travelling-salesman problem** is NP-hard — and in general it cannot even be approximated within any constant factor unless P = NP. If the distances satisfy the **triangle inequality** (`c(u,w) ≤ c(u,v) + c(v,w)`, true for Euclidean distances) a simple algorithm gets within a factor of **2** of optimal (Section 35.2). Christofides' refinement achieves 3/2.

**Precise problem.** Input: a complete undirected graph $G=(V,E)$ with nonnegative edge costs $c(u,v)$. A **tour** is a Hamiltonian cycle (visits every vertex exactly once and returns); its cost $c(H)$ is the sum of its edge costs. Goal: a tour $H^*$ of minimum cost. *Metric TSP* additionally assumes the triangle inequality for all triples. The decision version is NP-complete by reduction from [Hamiltonian cycle](#/hamiltonian_cycle), and it stays NP-hard with the triangle inequality (use costs 1 and 2), so even metric TSP needs approximation.

## How it works
1. Compute a **minimum spanning tree** `T` (use [Prim](#/mst_prim) from a root `r`).
2. List the vertices in a **preorder walk** of `T`.
3. Return that cyclic order as the tour `H`.

```text
APPROX-TSP-TOUR(G, c):
  r = any vertex
  T = MST-PRIM(G, c, r)
  L = list of vertices in the order a preorder walk of T (from r) first visits them
  return the cycle  L[1] → L[2] → … → L[|V|] → L[1]
```

**Proof of the factor 2.** Deleting one edge from an optimal tour leaves a spanning tree, so `c(T) ≤ c(H*)`. A *full* walk `W` of the tree traverses every edge twice: `c(W) = 2c(T) ≤ 2c(H*)`. The preorder tour `H` is obtained from `W` by **shortcutting** repeated vertices; by the triangle inequality shortcuts never increase cost, so `c(H) ≤ c(W) ≤ 2c(H*)`.

```mermaid
flowchart LR
  P["points"] --> T["MST T:  c(T) ≤ OPT"]
  T --> W["full walk W:  c(W) = 2c(T)"]
  W --> H["shortcut repeats (preorder):  c(H) ≤ c(W)"]
  H --> R["c(H) ≤ 2·OPT"]
```

Two details in that proof are worth spelling out. (a) The first inequality needs **nonnegative** costs: removing an edge from $H^*$ gives a spanning path, a spanning tree, so $c(T)\le c(H^*)-c(e)\le c(H^*)$. (b) Shortcutting: if the full walk goes $\dots,u,v,w,\dots$ and $v$ was already visited, replace $u\to v\to w$ by $u\to w$; the triangle inequality gives $c(u,w)\le c(u,v)+c(v,w)$, and repeating this deletes every repeated vertex. The order of first visits that remains is exactly the preorder.

## Worked example
Five points in the plane: $a=(0,0)$, $b=(3,0)$, $c=(3,4)$, $d=(7,4)$, $e=(0,8)$, Euclidean costs (rounded to 3 decimals):

| | a | b | c | d | e |
|---|---|---|---|---|---|
| a | 0 | 3 | 5 | 8.062 | 8 |
| b | 3 | 0 | 4 | 5.657 | 8.544 |
| c | 5 | 4 | 0 | 4 | 5 |
| d | 8.062 | 5.657 | 4 | 0 | 8.062 |
| e | 8 | 8.544 | 5 | 8.062 | 0 |

**Prim from $a$.** Add $b$ (key 3). Keys now: $c=4$ via $b$, $d=5.657$ via $b$, $e=8$ via $a$; add $c$ (4). Keys: $d=4$ via $c$, $e=5$ via $c$; add $d$ (4), then $e$ (5). Tree edges $ab, bc, cd, ce$, $c(T)=3+4+4+5=16$.

**Walks.** Full walk $a,b,c,d,c,e,c,b,a$ costs $2\cdot16=32$. Preorder (children of $c$ in the order $d,e$): $a,b,c,d,e$. Tour $a\to b\to c\to d\to e\to a$ costs $3+4+4+8.062+8=27.062$.

**Check.** The exact optimum (Held–Karp DP, confirmed by trying all $4!$ orders from $a$) is $a\to b\to d\to c\to e\to a$ with cost $3+5.657+4+5+8=25.657$. Indeed $16\le25.657\le27.062\le32\le2\cdot25.657$; the actual ratio is $27.062/25.657\approx1.055$, far better than the guarantee — typical in practice.

## Correctness
The preorder lists every vertex of the spanning tree exactly once, so the returned cycle is a valid tour. The cost bound is the chain $c(H)\le c(W)=2c(T)\le 2c(H^*)$ above. Nothing in the argument depends on the root or on the order of children, so every choice gives a 2-approximation.

## Complexity
`Θ(V²)` with Prim on a dense (complete) graph.

The preorder walk is $O(V)$, so the MST dominates. For points in the plane one can instead build the Euclidean MST from a Delaunay triangulation in $O(n\lg n)$.

## When to use it
Fast tours for routing, drilling, plotting where the solution is later refined by 2-opt / Lin–Kernighan local search. With *non*-metric costs, no polynomial approximation exists (Theorem 35.3) — which is the point of the reduction from [Hamiltonian cycle](#/np_reductions).

**Why general TSP is inapproximable (gap reduction).** Suppose a polynomial algorithm $A$ had ratio $\rho\ge1$. Given a graph $G=(V,E)$ for HAM-CYCLE, build the complete graph with $c(u,v)=1$ if $(u,v)\in E$ and $c(u,v)=\rho|V|+1$ otherwise. If $G$ is Hamiltonian, $c(H^*)=|V|$, so $A$ returns cost $\le\rho|V|$. If not, every tour uses a non-edge and costs $\ge(\rho|V|+1)+(|V|-1)>\rho|V|$. Comparing $A$'s answer with $\rho|V|$ decides HAM-CYCLE, so $\mathrm{P}=\mathrm{NP}$. The big costs are what break the triangle inequality.

**Christofides (3/2).** Replace "double every tree edge" by "add a minimum-weight perfect matching $M$ on the odd-degree vertices of $T$" (there is an even number of them); $T\cup M$ has all degrees even, so it has an [Euler tour](#/euler_tour); shortcut it. Bound: $c(T)\le\mathrm{OPT}$, and $c(M)\le\mathrm{OPT}/2$ because shortcutting $H^*$ down to the odd vertices gives a cycle of cost $\le\mathrm{OPT}$ that splits into two perfect matchings on them, the cheaper of which costs $\le\mathrm{OPT}/2$. Total $\le\tfrac32\mathrm{OPT}$. (Companion material; Euclidean TSP even has a PTAS.)

## In this implementation
Verified on random Euclidean instances against the exact Held–Karp optimum from [`hamiltonian_cycle`](#/hamiltonian_cycle): `OPT ≤ tour ≤ 2·OPT` and `MST ≤ OPT`.

`approx_tsp_tour(pts)` runs the $O(V^2)$ array version of Prim rooted at point 0, records parents, and walks the tree in preorder with an explicit stack (children in increasing index order); it returns the tour length and the vertex order. `mst_weight` gives the lower bound.

## Exam traps
* The MST bound $c(T)\le c(H^*)$ does **not** need the triangle inequality; the shortcutting step does.
* The preorder tour is not the full walk: the full walk repeats vertices and costs exactly $2c(T)$; the tour costs *at most* that.
* "No constant-factor approximation for TSP" is about **general** costs; metric TSP has ratio 2 (and 3/2). Hardness proofs use costs violating the triangle inequality.
* The ratio is relative to the optimal tour, not the MST: $c(H)\le 2c(T)$ is also true, but the statement to remember is $c(H)\le 2c(H^*)$.

## Practice problems
1. An MST of a metric instance weighs 40 and APPROX-TSP-TOUR returns a tour of cost 66. Give the best interval you can for OPT.
   **Solution.** $\mathrm{OPT}\ge c(T)=40$, and $\mathrm{OPT}\ge c(H)/2=33$ (weaker), and $\mathrm{OPT}\le66$ (the tour is feasible). So $40\le\mathrm{OPT}\le66$.
2. All points lie on a line, at coordinates $x_1<x_2<\dots<x_n$. Show the algorithm returns an optimal tour for every choice of root.
   **Solution.** The MST is the path $x_1-x_2-\dots-x_n$. Any tour must reach $x_1$ and $x_n$ and return, so $\mathrm{OPT}\ge2(x_n-x_1)$. Rooted at $x_r$, the preorder goes $x_r$ down to $x_1$ through the left part, jumps to $x_{r+1}$, runs right to $x_n$ and returns to $x_r$: cost $(x_r-x_1)+(x_{r+1}-x_1)+(x_n-x_{r+1})+(x_n-x_r)=2(x_n-x_1)$. Visiting the right child first gives the mirror-image sum, also $2(x_n-x_1)$; for $r=1$ or $r=n$ the tour simply sweeps and returns, same cost. Hence optimal.
3. In the hardness proof, why does the cost $\rho|V|+1$ suffice, and what goes wrong if non-edges cost only 2?
   **Solution.** With $\rho|V|+1$ a single non-edge already pushes a tour above $\rho|V|$, so the two cases are separated by more than the factor $\rho$. With cost 2 a non-Hamiltonian $G$ may still have a tour of cost $|V|+1$, within ratio $(|V|+1)/|V|$ of the Hamiltonian case, so an approximation algorithm could not tell the cases apart. Costs 1 and 2 do satisfy the triangle inequality — that construction shows metric TSP is NP-hard, not that it is inapproximable.
4. Prove that in any tree the number of odd-degree vertices is even, and explain where Christofides needs it.
   **Solution.** The degree sum is $2(|V|-1)$, even; a sum of integers with an odd number of odd terms is odd, so the odd-degree vertices come in an even number. Christofides needs a perfect matching on exactly these vertices, which requires an even count.
5. Show that $c(H)\le 2c(T)$ can fail without the triangle inequality, using three vertices.
   **Solution.** Costs $c(a,b)=c(b,c)=1$, $c(a,c)=10$. MST $=\{ab,bc\}$, weight 2. Any tour on three vertices uses all three edges: cost 12 $>2\cdot2$. Here $c(a,c)>c(a,b)+c(b,c)$, so the shortcut $a\to c$ is more expensive than the walk $a\to b\to c$ it replaces.
