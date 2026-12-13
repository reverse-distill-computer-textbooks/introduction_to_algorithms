# Undirected Global Minimum Cut

## What it is
Given an undirected weighted graph $G = (V, E, w)$, the **global minimum cut** problem seeks a nonempty proper bipartition $(S, V \setminus S)$ minimizing total crossing edge weight — with **no fixed source or sink**.

Formally, for $\emptyset \ne S \subsetneq V$ let $w(S, V\setminus S) = \sum_{\{u,v\} \in E,\ u \in S,\ v \notin S} w(u,v)$, with weights $w \ge 0$. The answer $\lambda(G) = \min_S w(S, V \setminus S)$ is the **edge connectivity** when all weights are 1 (the fewest edges whose removal disconnects $G$). A disconnected graph has $\lambda = 0$. Notation: $\lambda(s,t)$ is the minimum weight of a cut separating $s$ from $t$, which equals the max flow between them (each undirected edge becomes two opposite arcs of capacity $w$).

## How it works
1. **$|V| - 1$ $s$-$t$ max-flow reduction (`global_min_cut_flows`)**: Fix an arbitrary vertex $v_0 = 0$. Every nonempty bipartition puts $0$ on one side and at least one vertex $t \ne 0$ on the other side, so taking $\min_{1 \le t < n} \mathrm{max\_flow}(0, t)$ using [Ford–Fulkerson / Edmonds–Karp](#/ford_fulkerson) (with symmetric undirected edge capacities) finds the global minimum cut in $|V|-1$ flow calls.
2. **Stoer–Wagner contraction (`stoer_wagner`)**: In each of $V - 1$ phases, grow a vertex set $A$ starting from an arbitrary vertex by greedily adding the remaining vertex with highest total edge weight into $A$ (maximum adjacency ordering). The **cut-of-the-phase** separating the last added vertex $t_{\text{last}}$ from the rest is guaranteed to be a minimum $s$-$t_{\text{last}}$ cut for its predecessor $s$; record it, contract $\{s, t_{\text{last}}\}$ into a single super-node summing weights, and repeat without ever running max-flow!

```mermaid
flowchart LR
  G["Undirected weighted graph (n nodes)"] --> MA["Grow set A by max connectivity to A"]
  MA --> Cut["Candidate cut = weight around last vertex t"]
  Cut --> Merge["Contract last two vertices s & t; repeat n-1 phases"]
```

### Pseudocode
```text
GLOBAL-MIN-CUT-BY-FLOWS(G):
  return min over t ≠ v0 of MAX-FLOW(G, v0, t)        // and the residual-reachable side

STOER-WAGNER(G):                       // G given by a weight matrix, contracted in place
  best = ∞
  repeat |V| − 1 times:
      A = [any vertex];  key[v] = w(v, A) for v ∉ A
      while some vertex is outside A:
          append to A the outside vertex with the largest key   // maximum adjacency order
          update key[v] += w(v, newest) for v ∉ A
      let s, t be the last two vertices added
      best = min(best, key[t])           // key[t] = w({t}, rest): the cut-of-the-phase
      merge t into s (add t's edge weights to s's; t's original vertices join s's group)
  return best (and the group of t in the phase that achieved it)
```

## Correctness
**Flow reduction.** Any cut $(S, V\setminus S)$ separates $v_0$ from some $t$, so $w(S, V\setminus S) \ge \lambda(v_0, t)$; conversely each $\lambda(v_0,t)$ is the weight of some cut. Hence $\lambda(G) = \min_{t \ne v_0} \lambda(v_0, t)$, and each term is a max flow by the max-flow min-cut theorem.

**Stoer–Wagner, key lemma.** In a maximum adjacency order $a_1, \dots, a_m$ ending with $s = a_{m-1}$, $t = a_m$, the cut $(\{t\}, \text{rest})$ is a minimum $s$-$t$ cut.
*Proof sketch.* Fix any $s$-$t$ cut $C$. Call $a_i$ **active** if $a_i$ and $a_{i-1}$ lie on different sides of $C$; $t$ is active. Write $A_i = \{a_1..a_{i-1}\}$ and $C_i$ for the weight of $C$'s edges inside $A_i \cup \{a_i\}$. Claim: $w(A_i, a_i) \le C_i$ for every active $a_i$. For the first active vertex all of $A_i$ is on the other side, so equality holds. If $a_j$ is the next active vertex after $a_i$:
$$w(A_j, a_j) = w(A_i, a_j) + w(A_j \setminus A_i, a_j) \le w(A_i, a_i) + w(A_j \setminus A_i, a_j) \le C_i + w(A_j\setminus A_i, a_j) \le C_j,$$
using the maximum-adjacency choice ($a_i$ was picked when $a_j$ was also available) and the fact that $a_i, \dots, a_{j-1}$ are all on the side opposite $a_j$, so those edges cross $C$. Applying the claim to $t$ gives $w(\{t\}, \text{rest}) = w(A_m, t) \le C_m = w(C)$.

**Phases.** Let $C^*$ be a global min cut. If $C^*$ separates the phase's $s$ and $t$, the cut-of-the-phase has weight $\le w(C^*)$, so it is optimal. Otherwise $s,t$ are on the same side and $C^*$ survives contracting them. By induction over the $|V|-1$ phases, the minimum recorded cut-of-the-phase equals $\lambda(G)$.

## Worked example
Vertices 0–4 with edges `0–1 3`, `0–2 1`, `1–2 3`, `1–3 1`, `2–3 1`, `3–4 4`. Ties broken by smallest index; every phase starts from vertex 0.

```text
phase  order (keys when added)               cut-of-phase        merge
1      0, 1(3), 2(4), 3(2), 4(4)              {4}       weight 4   4 into 3
2      0, 1(3), 2(4), {3,4}(2)                {3,4}     weight 2   {3,4} into 2
3      0, 1(3), {2,3,4}(5)                    {2,3,4}   weight 5   into 1
4      0, {1,2,3,4}(4)                        {1,2,3,4} weight 4   done
```
Phase 1 detail: after adding 0 the keys are $1{:}3,\ 2{:}1$; add 1, keys become $2{:}1+3=4,\ 3{:}0+1=1$; add 2, key of 3 becomes $1+1 = 2$; add 3, key of 4 becomes 4; add 4. The minimum is **2**, with $S = \{3,4\}$: the crossing edges are `1–3` and `2–3`, total $1 + 1 = 2$. ✓ Enumerating all 15 bipartitions confirms 2, and the flow method gives the same value (with the other side $\{0,1,2\}$ reported as the source side).

## Complexity
* **$|V| - 1$ flow calls**: $O(V^2 E^2)$ using Edmonds–Karp.
* **Stoer–Wagner**: $O(V^3)$ with array scan (implemented here) or $O(V E + V^2 \lg V)$ with a priority queue, much faster than $|V|-1$ general max-flow runs.

Stoer–Wagner derivation: phase $i$ orders $n-i+1$ super-vertices, each selection scanning $O(n)$ keys, so $O(n^2)$ per phase and $O(n^3)$ total, plus $O(n)$ per contraction; space $O(n^2)$ for the matrix. With a Fibonacci heap the selection is EXTRACT-MAX and key updates are INCREASE-KEY, giving $O(E + V\lg V)$ per phase.

A companion randomized method is Karger's contraction: contract uniformly random edges until two super-vertices remain; a fixed min cut survives with probability at least $\binom{n}{2}^{-1}$, so $O(n^2 \lg n)$ repetitions find it with high probability.

## When to use it
For network reliability (minimum bottleneck failure capacity), image segmentation, and VLSI/graph clustering when endpoints are unconstrained.

## In this implementation
Both `global_min_cut_flows` and `stoer_wagner` are verified against exhaustive enumeration of all $2^{n-1} - 1$ bipartitions on 50 random weighted undirected graphs, including disconnected graphs and parallel edge accumulations.

Both functions return `(weight, side)` where `side[v]` marks one shore. The flow version adds each undirected edge as two arcs of capacity $w$ (ignoring self-loops and zero weights) and returns the residual-reachable set of vertex 0; Stoer–Wagner sums parallel edges into an adjacency matrix, tracks the original vertices merged into each super-vertex in `group`, and returns the group of the last vertex of the best phase.

## Exam traps
* A global cut needs **both** sides nonempty, and no vertex is fixed on either side; an $s$-$t$ min cut is a different problem.
* Only $|V|-1$ flows are needed, not $\binom{|V|}{2}$: fix one endpoint.
* For a directed graph the flow reduction needs both directions: $\min_t \min(\lambda(v_0,t), \lambda(t,v_0))$; Stoer–Wagner is for undirected graphs only.
* The cut-of-the-phase is a min $s$-$t$ cut only for the **last two** vertices of a maximum adjacency order, not for arbitrary pairs.
* Weights must be non-negative (otherwise min cut is NP-hard in general, like max cut).

## Practice problems
1. What is the global min cut of a cycle $C_n$ with unit weights? Of the complete graph $K_n$?
   **Solution.** $C_n$: any cut crosses the cycle an even number of times, at least 2, and cutting two edges achieves 2, so $\lambda = 2$. $K_n$: a side with $k$ vertices has $k(n-k)$ crossing edges, minimised at $k = 1$, so $\lambda = n - 1$ (isolate one vertex).

2. Show that $\lambda(G) \le \min_v \deg_w(v)$, and give a graph where the inequality is strict.
   **Solution.** The cut $(\{v\}, V - \{v\})$ has weight $\deg_w(v)$. Strict example: two triangles joined by a single edge (unit weights): every vertex has degree $\ge 2$, but the bridge alone is a cut of weight 1.

3. In the worked example, raise the weight of `2–3` to 3. Find the new global minimum cut.
   **Solution.** Candidates: $\{4\}$ has weight 4; $\{3,4\}$ now has $1 + 3 = 4$; $\{0\}$ has $3 + 1 = 4$; $\{1\}$ has $3+3+1 = 7$; $\{2\}$ has $1 + 3 + 3 = 7$; $\{3\}$ has $1+3+4 = 8$; $\{0,1\}$ has $1 + 3 + 1 = 5$; $\{0,2\}$ has $3 + 3 + 3 = 9$. The minimum is **4**, attained by several cuts, e.g. $\{4\}$ or $\{0\}$.

