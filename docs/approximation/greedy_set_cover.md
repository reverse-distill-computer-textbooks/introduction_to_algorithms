# Greedy Set Cover

## What it is
Given a universe `X` and a family `F` of subsets whose union is `X`, the **set-covering problem** asks for the fewest subsets of `F` covering `X`. It models placing facilities, choosing test suites, or hiring a team with all required skills, and is NP-hard (it generalises [vertex cover](#/approx_vertex_cover)).

**Precise problem.** Input: a finite set $X$ and a family $\mathcal F=\{S_1,\dots,S_m\}$ of subsets of $X$ with $\bigcup_i S_i=X$. A **cover** is a subfamily $\mathcal C\subseteq\mathcal F$ with $\bigcup_{S\in\mathcal C}S=X$; its cost is $|\mathcal C|$. Goal: minimise $|\mathcal C|$. Vertex cover is the special case where $X=E$ and each vertex $v$ contributes the set of edges incident on it.

## How it works
Greedy rule: repeatedly pick the set that covers the **most uncovered elements**.

```text
GREEDY-SET-COVER(X, F):
  U = X                          // still-uncovered elements
  C = ∅
  while U ≠ ∅:
      choose S ∈ F maximising |S ∩ U|      (ties: any)
      U = U − S
      C = C ∪ {S}
  return C
```

**Guarantee (Theorem 35.4).** The greedy cover has size at most `H(d)·|C*|`, where `d` is the size of the largest set and `H(d) = 1 + 1/2 + … + 1/d ≤ ln d + 1`. Proof by *charging*: when a set `S` covers `k` new elements, give each of them cost `1/k`; the total cost equals the number of chosen sets. For any set `S ∈ C*`, the elements of `S` are charged at most `H(|S|)` in total (the `j`-th last element of `S` to be covered costs at most `1/j`, since `S` itself was a candidate). Summing over `C*` gives `|C| ≤ Σ_{S∈C*} H(|S|) ≤ |C*|·H(d)`.

```mermaid
flowchart LR
  U["uncovered elements"] --> P["pick set with max |S ∩ uncovered|"]
  P --> C["mark covered, add to solution"]
  C --> Q{"any left?"}
  Q -- yes --> U
  Q -- no --> D(["done: ≤ H(d)·OPT"])
```
This logarithmic factor is essentially optimal: unless P = NP, no polynomial algorithm beats `(1 − o(1)) ln n`.

## Correctness and the bound in detail
**Termination and feasibility.** Invariant: $U$ is exactly the set of elements not covered by $\mathcal C$. While $U\neq\emptyset$, some set meets $U$ (the union of $\mathcal F$ is $X$), so the chosen set has $|S\cap U|\ge1$ and $U$ shrinks. At most $\min(|X|,|\mathcal F|)$ iterations occur, and on exit $U=\emptyset$, i.e. $\mathcal C$ covers $X$.

**Charging, step by step.** Let $S_1,S_2,\dots$ be the sets in the order greedy picks them. When $S_i$ is picked, each element $x$ it covers for the first time receives the charge $c_x=1/|S_i\setminus(S_1\cup\dots\cup S_{i-1})|$. Each pick distributes exactly 1, so
$$|\mathcal C|=\sum_{x\in X}c_x\le\sum_{S\in\mathcal C^*}\ \sum_{x\in S}c_x ,$$
the inequality because every $x$ lies in at least one set of the optimal cover $\mathcal C^*$ and charges are nonnegative.

**Key lemma:** for every $S\in\mathcal F$, $\sum_{x\in S}c_x\le H(|S|)$. Let $u_i=|S\setminus(S_1\cup\dots\cup S_i)|$ be the number of elements of $S$ still uncovered after $i$ picks, so $u_0=|S|$ and $u_k=0$ eventually. In pick $i$, $u_{i-1}-u_i$ elements of $S$ get covered; since $S$ itself could have been chosen and would have covered $u_{i-1}$ new elements, greedy's choice covers at least that many, so each of those elements is charged at most $1/u_{i-1}$. Hence
$$\sum_{x\in S}c_x\le\sum_{i}\frac{u_{i-1}-u_i}{u_{i-1}}\le\sum_i\bigl(H(u_{i-1})-H(u_i)\bigr)=H(|S|),$$
using $\frac{a-b}{a}=\sum_{j=b+1}^{a}\frac1a\le\sum_{j=b+1}^{a}\frac1j=H(a)-H(b)$ and telescoping. Combining: $|\mathcal C|\le\sum_{S\in\mathcal C^*}H(|S|)\le H(d)\,|\mathcal C^*|$. Since $d\le|X|$, greedy is an $(\ln|X|+1)$-approximation.

## Worked example
$X=\{1,\dots,14\}$ and five sets: $A=\{1,\dots,7\}$, $B=\{8,\dots,14\}$, $G_1=\{1,2,3,4,8,9,10,11\}$, $G_2=\{5,6,12,13\}$, $G_3=\{7,14\}$.

| pick | new elements per set ($A,B,G_1,G_2,G_3$) | chosen | charge per new element |
|---|---|---|---|
| 1 | 7, 7, **8**, 4, 2 | $G_1$ | $1/8$ to $1,2,3,4,8,9,10,11$ |
| 2 | 3, 3, –, **4**, 2 | $G_2$ | $1/4$ to $5,6,12,13$ |
| 3 | 1, 1, –, –, **2** | $G_3$ | $1/2$ to $7,14$ |

Greedy returns 3 sets, but $\{A,B\}$ is a cover of size 2 (and no single set covers $X$), so $|\mathcal C^*|=2$. Charges sum to $8\cdot\frac18+4\cdot\frac14+2\cdot\frac12=3=|\mathcal C|$. Inside $A$ the charges are $4\cdot\frac18+2\cdot\frac14+\frac12=1.5\le H(7)\approx2.593$, and the same for $B$; so $3\le H(7)+H(7)$, and the theorem's bound is $H(8)\cdot2\approx5.44$. (Verified with the repository's `greedy_set_cover` and exhaustive search.) Doubling this pattern — sets of sizes $2,4,8,\dots$ each grabbing half of what remains of both rows — makes greedy use $k$ sets against an optimum of 2 on about $2^{k+1}$ elements, so the logarithmic factor is real.

## Complexity
`O(Σ|S|)` with bucket queues (naively `O(|X|·|F|·min(|X|,|F|))`).

Naively each iteration recomputes every $|S\cap U|$ in $O(\sum|S|)$ time, for $O(\min(|X|,|\mathcal F|)\cdot\sum|S|)$ total. The linear version keeps every set in a bucket indexed by its current gain and, when an element becomes covered, decrements the gain of each set containing it (via an element-to-sets index); each (element, set) incidence is touched once.

## When to use it
Sensor/facility placement, test-case selection, feature selection, set-based scheduling; also as the rounding-free alternative to LP-based covers.

**Variants.** With set weights, pick the set minimising *weight per newly covered element*; the same charging proof gives $H(d)$ — see [weighted set cover](#/weighted_cover_knapsack_ptas). If every element lies in at most $f$ sets, LP rounding gives an $f$-approximation instead ($f=2$ is [vertex cover](#/lp_rounding_vertex_cover)), which beats $H(d)$ when $f$ is small.

## In this implementation
Tests check that the greedy output covers the universe and respects the `H(d)` bound against exhaustive search on 300 random instances; a classic family shows greedy can exceed the optimum.

`greedy_set_cover(universe, sets)` works on $X=\{0,\dots,\text{universe}-1\}$, recomputes gains each round (the naive bound), breaks ties toward the lowest set index, and returns `None` if the sets cannot cover $X$. `harmonic(d)` computes $H(d)$ for the tests.

## Exam traps
* The bound is $H(\max|S|)$, not $H(|\mathcal F|)$; the number of sets plays no role.
* Charges are assigned to **elements**, and a set's total is bounded using the fact that it was a *candidate* at every step — not that it was chosen.
* "Greedy is optimal for set cover" is false (example above), and so is "greedy is within a constant factor": the doubling family gives $\Theta(\lg n)$.
* Greedy on the vertex-cover encoding is the max-degree heuristic: ratio $H(\Delta)$, worse than the simple 2-approximation for large degrees.

## Practice problems
1. Compute the guaranteed ratio when every set has at most 5 elements.
   **Solution.** $H(5)=1+\frac12+\frac13+\frac14+\frac15=\frac{137}{60}\approx2.283$. So greedy uses at most $2.283\cdot\mathrm{OPT}$ sets, i.e. at most $\lfloor2.283\,\mathrm{OPT}\rfloor$.
2. Run greedy on $X=\{1,\dots,6\}$, $\mathcal F=\{\{1,2,3\},\{3,4\},\{4,5,6\},\{1,4\},\{2,5\}\}$ with ties broken toward the earlier set. Is the result optimal?
   **Solution.** Gains $3,2,3,2,2$: pick $\{1,2,3\}$. Remaining $\{4,5,6\}$; gains $-,1,3,1,1$: pick $\{4,5,6\}$. Done with 2 sets; no single set covers 6 elements, so 2 is optimal.
3. For vertex cover on a graph of maximum degree 3, what ratio does greedy set cover guarantee? Compare with APPROX-VERTEX-COVER.
   **Solution.** Each vertex's set has at most 3 edges, so the ratio is $H(3)=\frac{11}{6}\approx1.83$, slightly better than 2. For maximum degree 4 it is $H(4)=\frac{25}{12}\approx2.08$, already worse than the matching algorithm.
4. Prove that the total charge equals the number of sets greedy picks.
   **Solution.** Each picked set $S_i$ covers $k_i\ge1$ new elements and gives each of them $1/k_i$, distributing exactly 1. Each element is charged once (when first covered) and every element is eventually covered. Summing over picks: $\sum_x c_x=\sum_i1=|\mathcal C|$.
5. Build an instance on which greedy uses 4 sets but the optimum is 2.
   **Solution.** Two rows $A=\{a_1,\dots,a_{15}\}$, $B=\{b_1,\dots,b_{15}\}$ (OPT $=\{A,B\}$). Add $G_1$ = first 8 of each row (16 elements), $G_2$ = next 4 of each (8), $G_3$ = next 2 of each (4), $G_4$ = last one of each (2). At each step the $G$-set covers $16>15$, $8>7$, $4>3$, $2>1$ new elements versus $A$ or $B$, so greedy picks $G_1,G_2,G_3,G_4$.
