# Bitonic Shortest Paths

## What it is
A sequence is **bitonic** if it monotonically increases and then monotonically decreases (either part may be empty). A path is *bitonic* if the weights of its consecutive edges form a bitonic sequence — e.g. a flight itinerary where each hop is longer and then shorter. Problem 24-6 asks for an `O(E lg V)`-time algorithm for the shortest bitonic path from `s` to every vertex, assuming all edge weights are distinct.

**Problem.** Input: a directed graph with *distinct* edge weights and a source $s$. Output: for every $v$, the minimum weight $\beta(s,v)$ of a path $s=v_0\to v_1\to\dots\to v_k=v$ whose weight sequence $w_1,\dots,w_k$ satisfies $w_1<\dots<w_j>w_{j+1}>\dots>w_k$ for some peak index $j$ (an empty path, a single edge, a purely increasing or purely decreasing path all count). The bitonic restriction can make $\beta(s,v)$ larger than the ordinary $\delta(s,v)$.

## How it works
Sort the edges by weight once (`O(E lg E)`). Then:
1. **Increasing phase.** Relax every edge **once, in ascending weight order**: `inc[v] = min(inc[v], inc[u] + w)`. Because each edge is processed after all lighter ones, any path produced uses edges in increasing weight order, and every increasing-weight path is found (its edges appear in the sorted order).
2. **Decreasing phase.** Starting from the `inc` values, relax every edge once in **descending** weight order. A path built from an increasing prefix followed by a decreasing suffix is bitonic whether or not the junction weights fit — if the first descending edge is heavier than the last ascending one the path simply peaks one edge later.

Each edge is touched twice: no priority queue is needed, so the total is the sorting cost. Distinct weights make "increasing/decreasing" strict.

```mermaid
flowchart LR
  S["sort edges by weight"] --> A["pass up: relax ascending → inc[·]"] --> D["pass down: relax descending from inc → answer"]
```

```text
BITONIC-SHORTEST-PATHS(G, w, s)
    sort E by weight: e1 < e2 < … < em
    for each v:  d[v] = ∞
    d[s] = 0
    for i = 1 to m:            RELAX(ei)     // ascending: increasing prefixes
    for i = m downto 1:        RELAX(ei)     // descending: decreasing suffixes
    return d
```
(One array suffices: after the first loop it holds `inc`, and the second loop only lowers values.)

## Correctness
**Lemma 1 (ascending pass).** After processing $e_1,\dots,e_i$, $d[v]$ is the minimum weight of a strictly increasing path to $v$ that uses only edges among $e_1,\dots,e_i$.
*Proof by induction on $i$.* Processing $e_i=(u,v)$ can only extend paths ending at $u$ that use edges lighter than $e_i$ — all of those are increasing paths, and appending the heaviest edge so far keeps them increasing. Conversely the best increasing path ending with $e_i$ is a best increasing path to $u$ over lighter edges plus $e_i$, and $d[u]$ holds exactly that value when $e_i$ is processed.

**Lemma 2 (descending pass).** After processing $e_m,\dots,e_i$ in the second loop, $d[v]$ is the minimum over paths "increasing prefix (any edges) followed by a strictly decreasing suffix whose edges are among $e_i,\dots,e_m$". Same induction, mirrored: an edge processed later is lighter than every suffix edge already used.

**Every such concatenation is bitonic and every bitonic path is such a concatenation.** Prefix $a_1<\dots<a_p$, suffix $b_1>\dots>b_q$: if $a_p<b_1$ the peak is $b_1$, otherwise it is $a_p$; either way the sequence rises then falls. Conversely split a bitonic path at its peak: the part up to and including the peak is increasing, the rest decreasing. So the final $d[v]=\beta(s,v)$.

Distinctness is used for strictness: with two equal weights the sort order between them is arbitrary, and a path using them in the "wrong" order would be missed or a non-strict path accepted.

## Worked example
Vertices $s,a,b,c,d$; edges $s\to a$ 2, $a\to c$ 3, $c\to b$ 1, $b\to d$ 4, $a\to b$ 6, $s\to d$ 11, $c\to d$ 7.

Sorted: $(c,b,1),(s,a,2),(a,c,3),(b,d,4),(a,b,6),(c,d,7),(s,d,11)$.

| ascending pass | effect |
|---|---|
| $(c,b,1)$ | $d[c]=\infty$: nothing |
| $(s,a,2)$ | $a=2$ |
| $(a,c,3)$ | $c=5$ |
| $(b,d,4)$ | $d[b]=\infty$: nothing |
| $(a,b,6)$ | $b=8$ |
| $(c,d,7)$ | $d=12$ |
| $(s,d,11)$ | $d=11$ |

After the ascending pass: $(s,a,b,c,d)=(0,2,8,5,11)$.

| descending pass | effect |
|---|---|
| $(s,d,11)$, $(c,d,7)$, $(a,b,6)$, $(b,d,4)$, $(a,c,3)$, $(s,a,2)$ | no improvement ($11$, $5+7$, $2+6$, $8+4$, … are not smaller) |
| $(c,b,1)$ | $b=5+1=6$ via $s\to a\to c\to b$ (2, 3, 1: bitonic) |

Answer: $\beta=(0,2,6,5,11)$. The ordinary shortest path to $d$ is $s\to a\to c\to b\to d$ of weight 10, but its weights $2,3,1,4$ fall and then rise again, so it is not bitonic; the best bitonic path is the single edge $s\to d$ (11). Exhaustive enumeration agrees.

## Complexity
`O(E lg E)` (sorting) plus `O(E)` relaxations — better than Dijkstra's `O(E lg V)` when the weights are pre-sorted.

Since $E\le V^2$, $\lg E\le 2\lg V$, so $O(E\lg E)=O(E\lg V)$. Initialisation $O(V)$; space $O(V+E)$. With small integer weights, counting sort makes the whole algorithm $O(V+E+W)$.

## When to use it
Itinerary/route problems with monotonicity constraints (e.g. "climb then descend" mountain routes, ordered-fare routing), and as an illustration that restricting path structure can replace the priority queue by *sorting the edges* — compare [DAG shortest paths](#/dag_shortest_paths).

Indeed the ascending pass is DAG shortest paths on the implicit DAG whose "vertices" are edges ordered by weight. For unrestricted shortest paths see [Dijkstra](#/dijkstra) and [Bellman–Ford](#/bellman_ford).

## In this implementation
Tests compare with exhaustive enumeration of all simple bitonic paths on 300 random graphs with distinct weights.

## Exam traps
* **Each edge is relaxed exactly once per pass** — repeating passes would build non-monotone paths.
* **The two phases must be in this order** (up, then down). Down-then-up finds "valley" paths instead.
* **Bitonic shortest ≥ ordinary shortest**; they differ whenever the best path wiggles.
* **Distinct weights** are part of the problem statement for a reason (strictness and a well-defined sorted order).

## Practice problems
1. Edges $s\to x$ 3, $x\to y$ 1, $s\to y$ 5, $y\to z$ 2, $x\to z$ 6. Compute $\beta$ from $s$ and compare with ordinary shortest paths.
   **Solution.** Sorted: 1 $(x,y)$, 2 $(y,z)$, 3 $(s,x)$, 5 $(s,y)$, 6 $(x,z)$. Ascending: $x=3$, $y=5$, $z=9$. Descending: $(x,z)$ no, $(s,y)$ no, $(s,x)$ no, $(y,z)$: $z=7$, $(x,y)$: $y=4$. $\beta=(s0,x3,y4,z7)$. Ordinary $\delta(s,z)=6$ via $3,1,2$, which falls then rises — not bitonic.
2. How would you compute shortest paths whose weights are strictly *increasing* only? Strictly decreasing only?
   **Solution.** Increasing: just the ascending pass. Decreasing: just a descending pass starting from $d[s]=0$, others $\infty$. Each costs $O(E\lg E)$ for the sort plus $O(E)$.
3. Shortest "valley" paths (weights decrease, then increase)?
   **Solution.** Run the descending pass first and then the ascending pass from its results. The correctness proof is the mirror image of the one above.
4. Why does the second pass start from the `inc` values rather than from $d[s]=0$ alone?
   **Solution.** A bitonic path may have a non-empty increasing prefix; starting from `inc` lets the descending suffix be attached after any increasing prefix. Starting from $s$ alone would find only purely decreasing paths.
