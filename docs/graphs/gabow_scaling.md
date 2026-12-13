# Gabow's Scaling Algorithm

## What it is
For single-source shortest paths with **non-negative integer weights** bounded by `W`, Gabow's scaling algorithm (1985) runs in `O(E lg W)` time — faster than [Dijkstra](#/dijkstra) with a binary heap when `W` is small. Problem 24-4 develops it as a divide-and-conquer on the *bits* of the weights.

**Problem.** Input: digraph $G=(V,E)$, source $s$, integer weights $0 \le w(u,v) \le W$. Output: $\delta(s,v)$ for every $v$. Standing assumption: every vertex is reachable from $s$ (so $|E| \ge |V| - 1$); unreachable vertices are removed first.

## How it works
Let `k = ⌈lg(W+1)⌉` and define the truncated weights `wᵢ(u,v) = ⌊w(u,v) / 2^{k−i}⌋` — the `i` most significant bits. So `w₀ = 0` and `wᵢ = 2·wᵢ₋₁ + (the next bit)`. Let `δᵢ(s, v)` be shortest distances under `wᵢ`.

**Key lemma:** use the previous solution as a potential. The reweighted weights
`ŵᵢ(u,v) = wᵢ(u,v) + 2δᵢ₋₁(s,u) − 2δᵢ₋₁(s,v)`
are **non-negative** (by the triangle inequality for `δᵢ₋₁` applied to `wᵢ₋₁`, `2wᵢ₋₁(u,v) + 2δᵢ₋₁(u) − 2δᵢ₋₁(v) ≥ 0`), and the shortest-path distance in the reweighted graph is small: `δ̂ᵢ(s, v) ≤ |E|` (a shortest path under `wᵢ` is at most `2δᵢ₋₁ + |E|`, since each edge contributes at most one extra bit). Then

`δᵢ(s, v) = 2·δᵢ₋₁(s, v) + δ̂ᵢ(s, v)`.

Because `δ̂` is bounded by `|E|`, each phase can use a **bucket queue** ([Dial](#/dial_dijkstra)) in `O(E)` time — and there are `k = O(lg W)` phases.

```mermaid
flowchart LR
  P0["δ₀ = 0"] -->|"reweight with δ₀, Dial"| P1["δ₁"] -->|"reweight with δ₁, Dial"| P2["δ₂"] --> Pk["δ_k = exact distances"]
```

### Pseudocode
```text
GABOW-SSSP(G, w, s):
  remove vertices not reachable from s           // one DFS
  k = number of bits of max(W, 1)
  δ[v] = 0 for all v                             // δ₀: all truncated weights are 0
  for i = 1 to k:
      for each edge (u,v):
          ŵ(u,v) = (w(u,v) >> (k − i)) + 2δ[u] − 2δ[v]     // ≥ 0 by the lemma
      δ̂ = DIAL(G, ŵ, s)                          // bucket-queue Dijkstra, buckets 0..|V|−1
      for each v: δ[v] = 2δ[v] + δ̂[v]
  return δ                                       // δ_k uses w_k = w: exact distances
```

## Correctness
Three facts, each a one-line proof:

1. **Bit recurrence.** $w_i(u,v) = \lfloor w/2^{k-i} \rfloor$ equals $2w_{i-1}(u,v)$ or $2w_{i-1}(u,v)+1$ (shifting in one more bit). Hence $2w_{i-1} \le w_i \le 2w_{i-1}+1$. Also $w_k = w$ because $w < 2^k$.
2. **Non-negativity.** $\hat w_i(u,v) \ge 2w_{i-1}(u,v) + 2\delta_{i-1}(u) - 2\delta_{i-1}(v) \ge 0$ by the triangle inequality $\delta_{i-1}(v) \le \delta_{i-1}(u) + w_{i-1}(u,v)$. So Dijkstra-style search is valid.
3. **Distances transfer.** For any path $p$ from $s$ to $v$ the potential terms telescope: $\hat w_i(p) = w_i(p) + 2\delta_{i-1}(s) - 2\delta_{i-1}(v) = w_i(p) - 2\delta_{i-1}(v)$. The correction depends only on the endpoint, so the same paths are shortest and $\delta_i(v) = \hat\delta_i(v) + 2\delta_{i-1}(v)$.

**Bounded distances (why buckets suffice).** Let $p$ be a shortest path under $w_{i-1}$; it has at most $|V|-1$ edges. Then $\delta_i(v) \le w_i(p) \le 2w_{i-1}(p) + (|V|-1) = 2\delta_{i-1}(v) + |V| - 1$, so $\hat\delta_i(v) \le |V| - 1 \le |E|$. A bucket queue with buckets $0..|V|-1$ processes a phase in $O(V + E) = O(E)$ time.

By induction on $i$, $\delta$ holds $\delta_i$ after phase $i$; after phase $k$ it holds $\delta_k = \delta$ under the true weights.

## Worked example
Edges `s→a 5`, `s→b 2`, `b→a 2`, `a→c 1`, `b→c 6` (vertices $s,a,b,c$). $W = 6 = 110_2$, so $k = 3$.

```text
edge     w   w1  w2  w3     ŵ3 = w3 + 2δ2(u) − 2δ2(v)
s→a      5   1   2   5      5 + 0 − 4 = 1
s→b      2   0   1   2      2 + 0 − 2 = 0
b→a      2   0   1   2      2 + 2 − 4 = 0
a→c      1   0   0   1      1 + 4 − 4 = 1
b→c      6   1   3   6      6 + 2 − 4 = 4

phase  δ̂ (s,a,b,c)   δ = 2δ_prev + δ̂
  1     0 0 0 0        0 0 0 0      (w1: s→b→a→c all weight 0)
  2     0 2 1 2        0 2 1 2      (δ1 = 0, so ŵ2 = w2)
  3     0 0 0 1        0 4 2 5
```
Final distances $(0, 4, 2, 5)$: $s \to b \to a$ costs $2+2 = 4$ and $s \to b \to a \to c$ costs 5. ✓ Every $\hat\delta_i$ stays $\le |V| - 1 = 3$, so four buckets per phase are enough.

## Complexity
`O(E lg W)`; compare `O(E + V lg V)` with Fibonacci heaps.

Derivation: one DFS for reachability, $O(V+E)$; $k = \lceil \lg(W+1) \rceil$ phases, each $O(E)$ to reweight plus $O(V + E)$ for the bucket queue. Total $O(E \lg W)$ (with $W \ge 2$). Space $O(V + E)$. Gabow wins when $\lg W = o(\lg V)$, e.g. polynomially bounded small weights; for huge $W$ Dijkstra with a good heap is better.

## When to use it
Integer-weighted graphs with moderate `W` (road networks, unit-cost variants), and as an instance of the *scaling* technique that also gives capacity-scaling flow algorithms ([scaling max-flow](#/scaling_max_flow)), bit-scaling for matching, and number-theoretic algorithms.

The potential trick is the same reweighting used by [Johnson's algorithm](#/johnson) and by min-cost flow with Dijkstra ([min-cost flow](#/min_cost_flow)).

## In this implementation
Reachability is computed first (unreachable vertices stay `None`); each phase reweights and calls the bucket-queue Dijkstra. Tests compare with binary-heap Dijkstra on 200 random graphs with maximum weights 1, 7, 100 and 5000.

In the Python mirror `k = max(max_w, 1).bit_length()`, the truncated weight is `w >> (k - i)`, an `assert` checks that every reweighted edge is non-negative, and the internal Dial routine grows its bucket array on demand.

## Exam traps
* The potential is **twice** the previous distance: $w_i \approx 2w_{i-1}$, so $\delta_{i-1}$ must be doubled.
* $\hat\delta_i$ is bounded by $|V|-1$ (each of at most $|V|-1$ path edges gains at most one unit), not by $W$; this bound is what makes each phase linear.
* Truncation is by the *most significant* bits ($\lfloor w / 2^{k-i} \rfloor$), not $w \bmod 2^i$.
* Requires integer, non-negative weights; it is not a negative-weight algorithm.

## Practice problems
1. For $W = 13$, list $w_1, \dots, w_4$ for an edge of weight 13 and for one of weight 6.
   **Solution.** $k = \lceil \lg 14 \rceil = 4$. $13 = 1101_2$: $w_1 = 1, w_2 = 3, w_3 = 6, w_4 = 13$. $6 = 0110_2$: $w_1 = 0, w_2 = 1, w_3 = 3, w_4 = 6$. Each step doubles and adds the next bit.

2. In the worked example, change `b→a` to weight 3. Recompute the final distance to $a$ and $c$ by the scaling phases.
   **Solution.** Truncations of 3 ($011_2$): $w_1 = 0, w_2 = 1, w_3 = 3$. Phase 1 is unchanged ($\delta_1 = 0$). Phase 2: $\hat w_2 = w_2$; $a$: $\min(2, 1 + 1) = 2$, $b$: 1, $c$: $\min(a + 0, b + 3) = 2$; $\delta_2 = (0, 2, 1, 2)$. Phase 3: $\hat w(s,a) = 5 - 4 = 1$, $\hat w(s,b) = 0$, $\hat w(b,a) = 3 + 2 - 4 = 1$, $\hat w(a,c) = 1$, $\hat w(b,c) = 4$; $\hat\delta = (0, 1, 0, 2)$, so $\delta_3 = (0, 5, 2, 6)$. Direct check: $a$ via $s \to a$ is 5 and via $b$ is 5; $c = 5 + 1 = 6$. ✓

3. When is Gabow's $O(E \lg W)$ better than Dijkstra's $O(E + V \lg V)$ with a Fibonacci heap?
   **Solution.** When $E \lg W < E + V \lg V$ asymptotically, roughly when $\lg W = o(1 + (V/E)\lg V)$. For dense graphs ($E = \Theta(V^2)$) Fibonacci-heap Dijkstra is already linear, so Gabow helps only on sparse graphs with small weights, e.g. $E = \Theta(V)$ and $W = O(1)$, where it is $O(E)$ versus $O(V \lg V)$.
