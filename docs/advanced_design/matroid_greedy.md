# Matroids & Weighted Greedy

## What it is
A **matroid** `M = (S, ℐ)` is a finite set `S` with a family `ℐ` of "independent" subsets that is *hereditary* (subsets of independent sets are independent) and obeys the *exchange property* (if `|A| < |B|` are independent, some `x ∈ B∖A` has `A ∪ {x}` independent). Sections 16.4–16.5 of the 1st–3rd editions show that matroids are exactly the structures on which the **greedy algorithm** finds maximum-weight independent sets. (They were removed from the 4th edition.)

**More definitions.**
- $\mathcal{I}$ is non-empty (so $\emptyset \in \mathcal{I}$ by heredity).
- An element $x \notin A$ is an **extension** of $A \in \mathcal{I}$ if $A \cup \{x\} \in \mathcal{I}$. $A$ is **maximal** (a *basis*) if it has no extension.
- **All maximal independent sets have the same size** (the *rank*). Proof: if bases $A, B$ had $|A| < |B|$, exchange would extend $A$, contradicting maximality.
- A **weighted matroid** has $w: S \to \mathbb{R}_{>0}$, and $w(A) = \sum_{x \in A} w(x)$. An **optimal subset** is an independent set of maximum weight. With positive weights it is always a basis.

## How it works
`GREEDY(M, w)`: sort `S` by weight descending; add each element to `A` if `A ∪ {x}` stays independent.

* **Graphic matroid**: independent sets are forests. Greedy = Kruskal's algorithm on maximum weights ⇒ [minimum spanning tree](#/mst_kruskal) after negating weights.
* **Uniform matroid**: any set of ≤ `k` elements.
* **Scheduling matroid**: unit-time tasks with deadlines are independent iff for all `t` the number of tasks with deadline ≤ `t` is at most `t`. Maximising the weight of early tasks = minimising the total late penalty.

```mermaid
flowchart LR
  S["sort by weight ↓"] --> T{"A ∪ {x} independent?"}
  T -- yes --> K["keep x"]
  T -- no --> D["discard x"]
  K --> S2["next element"]
  D --> S2
```
Example (Figure 16.7): 7 tasks with deadlines `4,2,4,3,1,4,6` and penalties `70,60,50,40,30,20,10`; greedy keeps tasks 1,2,3,4,7 on time and pays 30 + 20 = **50**.

### Pseudocode
```text
GREEDY(M = (S, I), w)
  A = ∅
  sort S into non-increasing order of w
  for each x in S, in that order
      if A ∪ {x} ∈ I            // independence oracle
          A = A ∪ {x}
  return A
```
**Graphic matroid check.** A forest $F$ on $V$ has $|V| - |F|$ components; if $|A| < |B|$ are forests, $B$ has fewer components, so some edge of $B$ joins two components of $A$ and can be added.

## Correctness
Three lemmas (stated in my own words; the standard proofs are sketched).

1. **Greedy choice.** Let $x$ be the heaviest element with $\{x\} \in \mathcal{I}$. Then some optimal subset contains $x$. *Proof:* take an optimal $B$; if $x \notin B$, every $y \in B$ has $w(y) \le w(x)$ (since $\{y\}$ is independent, by heredity). Start with $A = \{x\}$ and repeatedly use exchange with $B$ to grow $A$ until $|A| = |B|$. Then $A = (B \setminus \{y\}) \cup \{x\}$ for one $y \in B$, and $w(A) = w(B) - w(y) + w(x) \ge w(B)$. So $A$ is optimal and contains $x$.
2. **Discarded elements stay useless.** If $x$ is not an extension of $\emptyset$, it is not an extension of any independent $A$ (else $\{x\} \subseteq A \cup \{x\}$ would be independent by heredity). More generally, once greedy rejects $x$ because $A \cup \{x\}$ is dependent, it never needs $x$ later, since $A$ only grows.
3. **Optimal substructure.** After choosing $x$, the rest of the problem is the *contraction* $M' = (S', \mathcal{I}')$ with $S' = \{y : \{x,y\} \in \mathcal{I}\}$ and $\mathcal{I}' = \{B \subseteq S \setminus \{x\} : B \cup \{x\} \in \mathcal{I}\}$, which is again a matroid. An optimal set containing $x$ is $x$ plus an optimal set of $M'$.

Induction on $|S|$ with these lemmas proves that GREEDY returns an optimal subset. Conversely (Rado–Edmonds, companion material): if a hereditary family is *not* a matroid, some positive weighting makes greedy fail — so the exchange property is exactly what greedy needs.

### Scheduling unit tasks
Tasks $a_1..a_n$ each take one time unit; $a_i$ has deadline $d_i$ and penalty $w_i$ paid if it finishes after $d_i$. A set $A$ is **independent** if all its tasks can be scheduled on time. For $t = 0, 1, \dots, n$ let $N_t(A)$ be the number of tasks in $A$ with deadline $\le t$. The following are equivalent: (1) $A$ is independent; (2) $N_t(A) \le t$ for all $t$; (3) scheduling $A$ in order of non-decreasing deadline meets every deadline. ((3)⇒(1) trivial; (1)⇒(2) because at most $t$ tasks fit before time $t$; (2)⇒(3) because the $k$-th task in deadline order has deadline $\ge k$.) Exchange holds: if $|A| < |B|$, take the largest $k$ with $N_k(B) \le N_k(A)$; then $B$ has more tasks with deadline in $(k, \cdot]$ and one of them can be added to $A$ without breaking (2). Minimising total late penalty = maximising the weight of the on-time set, so greedy applies; the schedule is "early tasks in deadline order, then late tasks in any order" (*canonical form*).

## Running time
Sorting $O(n \lg n)$ plus $n$ independence checks: $O(n \lg n + n f(n))$. Graphic matroid with union–find: checks are near-constant, giving Kruskal's $O(E \lg E)$. Scheduling with the naive check $O(n)$ each: $O(n^2)$; with a disjoint-set structure that assigns each task to the latest free slot $\le d_i$, $O(n \lg n)$ overall (sorting dominates).

## Worked example
**Scheduling (my own).** Six tasks:

| task | $a_1$ | $a_2$ | $a_3$ | $a_4$ | $a_5$ | $a_6$ |
|---|---|---|---|---|---|---|
| deadline | 2 | 1 | 2 | 3 | 3 | 1 |
| penalty | 50 | 40 | 35 | 30 | 25 | 10 |

Greedy by penalty: $a_1$ accept. $a_2$: deadlines {2, 1}, $N_1 = 1, N_2 = 2$ — accept. $a_3$: deadlines {2,1,2}, $N_2 = 3 > 2$ — reject. $a_4$: $N_3 = 3 \le 3$ — accept. $a_5$: $N_3 = 4$ — reject. $a_6$: $N_1 = 2 > 1$ — reject. On time: $a_2$ (slot 1), $a_1$ (slot 2), $a_4$ (slot 3); late: $a_3, a_5, a_6$, penalty $35 + 25 + 10 = \mathbf{70}$. Check: all deadlines are $\le 3$, so at most 3 tasks are on time and at least 3 are late. The only 3-task late set cheaper than 70 is $\{a_4, a_5, a_6\}$ (65), which would need $\{a_1, a_2, a_3\}$ on time — impossible since $N_2 = 3 > 2$. So 70 is optimal (exhaustive search agrees).

**Graphic matroid.** Vertices 0..3, edges $e_1 = 01$ (4), $e_2 = 12$ (7), $e_3 = 02$ (5), $e_4 = 23$ (2), $e_5 = 13$ (6). Greedy: $e_2$ ✓, $e_5$ ✓, $e_3$ ✓ (joins 0), $e_1$ ✗ (cycle 0-1-2), $e_4$ ✗ (cycle 1-2-3). Maximum spanning tree weight $7 + 6 + 5 = 18$; it has $|V| - 1 = 3$ edges, the rank.

## Complexity
`O(n lg n + n·f(n))` where `f(n)` is the time of one independence check.

## When to use it
Recognising that a problem is a matroid gives a proof of greedy correctness for free: minimum spanning trees, basis selection in linear algebra, scheduling with deadlines, spanning forests of hypergraphs. For non-matroid problems greedy may fail (e.g. [0-1 knapsack](#/knapsack_01)).

Other matroids: the **linear matroid** (linearly independent columns of a matrix) and the **partition matroid** (at most $k_i$ elements from block $i$). Bipartite matchings are an intersection of two matroids, not a matroid; they need [augmenting paths](#/maximum_bipartite_matching).

## In this implementation
A `Matroid` trait with graphic, uniform and scheduling instances; tests compare greedy against exhaustive search on random instances.

In the Python mirror, `greedy(m, weights)` tries each element in decreasing weight order through the `independent` oracle; the graphic oracle runs a fresh union–find over the candidate set, and the scheduling oracle checks $N_t(A) \le t$ for every $t$ up to the largest deadline. `schedule_unit_tasks` returns the early tasks in deadline order and the total late penalty.

## Exam traps
- Exchange is about sets of *different sizes*: $|A| < |B|$ ⇒ some $x \in B \setminus A$ extends $A$. Two sets of equal size need not exchange.
- Greedy must take elements in **non-increasing** weight order; with negative weights it should stop (or skip them), since an optimal subset need not be a basis.
- Matchings in a graph are hereditary but not a matroid: on the path $a{-}b{-}c{-}d$ with $w(ab) = 2$, $w(bc) = 3$, $w(cd) = 2$, greedy takes $bc$ (3), while $\{ab, cd\}$ weighs 4.
- Kruskal is the graphic-matroid greedy for *maximum* weight; for MST, sort ascending (equivalently negate weights).

## Practice problems
1. Tasks with deadlines 1, 1, 2, 2, 3 and penalties 9, 7, 6, 4, 3. Find the minimum total penalty.
   **Solution.** Accept $a_1$ (9). $a_2$: $N_1 = 2 > 1$, reject. Accept $a_3$ ($N_2 = 2$). $a_4$: $N_2 = 3$, reject. Accept $a_5$ ($N_3 = 3$). Late $a_2, a_4$: $7 + 4 = 11$. Schedule $a_1, a_3, a_5, a_2, a_4$.
2. A *partition matroid* splits $S$ into blocks and allows at most one element per block. With blocks $\{a, b\}$, $\{c, d, e\}$ and weights $a = 4$, $b = 6$, $c = 5$, $d = 2$, $e = 9$, what does greedy return?
   **Solution.** Order $e$ (9), $b$ (6), $c$ (5), $a$ (4), $d$ (2). Take $e$; take $b$; reject $c$ (block 2 already used); reject $a$; reject $d$. Result $\{b, e\}$, weight 15 — the heaviest element of each block, which is clearly optimal.
3. Prove that every basis of a graphic matroid of a connected graph has $|V| - 1$ edges.
   **Solution.** A forest with $f$ edges on $|V|$ vertices has $|V| - f$ components. A maximal forest of a connected graph is connected (any edge between two components could be added), so $|V| - f = 1$.
4. Give an independence family on $S = \{x, y, z\}$ that is hereditary but violates exchange, and weights where greedy fails.
   **Solution.** $\mathcal{I} = \{\emptyset, \{x\}, \{y\}, \{z\}, \{y,z\}\}$. $A = \{x\}$, $B = \{y, z\}$: neither $y$ nor $z$ extends $A$. With $w(x) = 3$, $w(y) = w(z) = 2$, greedy takes $x$ and stops (3), but $\{y, z\}$ weighs 4.
