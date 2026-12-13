# Maximum Flow by Capacity Scaling

## What it is
Plain [Ford–Fulkerson](#/ford_fulkerson) takes time proportional to the flow value when augmenting paths are chosen badly: a network with capacities `10⁹` and one tiny cross edge can force `2·10⁹` augmentations. Problem 26-5 develops the **capacity-scaling** variant, whose running time depends only on the *number of bits* of the capacities.

**Definitions.** For a flow $f$ in a network with integer capacities, the residual capacity is $c_f(u,v) = c(u,v) - f(u,v)$ on an edge and $c_f(v,u) = f(u,v)$ on its reverse. For $\Delta \ge 1$ the **$\Delta$-residual graph** is $G_f(\Delta) = (V, \{(u,v) : c_f(u,v) \ge \Delta\})$. A **phase** is the loop that augments while $G_f(\Delta)$ contains an $s$-$t$ path.

**Learning outcomes:** run the scaling phases by hand; prove the "remaining flow < $\Delta|E|$" lemma; derive $O(E^2 \lg C)$; explain why the bound does not depend on $|f^*|$.

## How it works
Let `C` be the largest capacity and `Δ` the largest power of 2 not exceeding `C`.
1. Find augmenting paths only in the **Δ-residual graph** `G_f(Δ)` — the residual edges whose residual capacity is **at least Δ** — and augment along them.
2. When no such path exists, halve `Δ`; stop after the phase `Δ = 1`.

**Analysis.** At the end of the phase for `Δ` there is no augmenting path with bottleneck ≥ Δ, so some cut has residual capacity `< Δ·|E|`: the flow still missing is **less than `Δ·|E|` = `2(Δ/2)·|E|`** when the next phase (with `Δ/2`) begins. Each augmentation in that phase pushes ≥ `Δ/2`, hence **`O(E)` augmentations per phase** (at most `2|E|`), each `O(E)` with BFS/DFS, and `⌊lg C⌋ + 1` phases: **`O(E² lg C)`**.

```mermaid
flowchart LR
  P1["Δ = 2^k: augment while a path with all residuals ≥ Δ exists"] --> P2["Δ/2"] --> P3["…"] --> P4["Δ = 1: ordinary max flow"]
```

### Pseudocode
```text
MAX-FLOW-BY-SCALING(G, s, t)
  C = max capacity;   Δ = 2^⌊lg C⌋;   f ≡ 0
  while Δ ≥ 1
      while G_f(Δ) has an s–t path p          // BFS ignoring residual edges < Δ
          b = min{ c_f(e) : e ∈ p }           // b ≥ Δ
          augment f by b along p
      Δ = Δ / 2
  return f
```
The last phase ($\Delta = 1$) uses every residual edge with positive capacity, so the algorithm stops only when no augmenting path exists at all: the result is a maximum flow by the [max-flow min-cut theorem](#/ford_fulkerson). Integrality: all capacities and bottlenecks stay integers.

## Correctness and the key lemma
**Lemma.** If $G_f(\Delta)$ has no $s$-$t$ path, then $|f^*| - |f| < \Delta \cdot |E|$, where $f^*$ is a maximum flow.

*Proof.* Let $S$ be the set of vertices reachable from $s$ in $G_f(\Delta)$ and $T = V - S$; $t \in T$. Every residual edge from $S$ to $T$ has $c_f < \Delta$ (otherwise its head would be reachable). Each original edge contributes at most one residual edge from $S$ to $T$ (its forward copy if it points $S \to T$, its reverse copy if it points $T \to S$), so $c_f(S, T) < \Delta |E|$. The residual cut capacity bounds the amount of extra flow possible, so $|f^*| - |f| \le c_f(S,T) < \Delta|E|$. ∎

**Augmentations per phase.** The first phase starts with $|f^*| \le |E| \cdot C < 2\Delta |E|$ (since $C < 2\Delta$). Every later phase with parameter $\Delta$ starts right after the phase $2\Delta$ ended, so by the lemma less than $2\Delta|E|$ remains. Every augmentation in the phase carries $\ge \Delta$, so there are fewer than $2|E|$ of them. With $\lfloor \lg C \rfloor + 1$ phases and $O(E)$ per BFS-plus-augment, the total is $O(E^2 \lg C)$.

## Worked example
Network: $s \to a$ (13), $s \to b$ (6), $a \to b$ (5), $a \to t$ (7), $b \to t$ (10). $C = 13$, so $\Delta$ starts at 8.

| phase Δ | path found (BFS in $G_f(\Delta)$) | bottleneck | flow so far |
|---|---|---|---|
| 8 | none — only $s \to a$ (13) has residual ≥ 8 | — | 0 |
| 4 | $s \to a \to t$ | min(13, 7) = 7 | 7 |
| 4 | $s \to b \to t$ | min(6, 10) = 6 | 13 |
| 4 | $s \to a \to b \to t$ | min(6, 5, 4) = 4 | 17 |
| 4 | none (residuals: $s \to a$ 2, $a \to b$ 1, rest of the cut 0) | — | 17 |
| 2, 1 | none — $a$ can reach only $b$, whose edge to $t$ is full | — | 17 |

Maximum flow 17 after **3 augmentations**. Check: the cut $\{a \to t, b \to t\}$ has capacity $7 + 10 = 17$ ✓.

## Complexity
`O(E² lg C)`, independent of the flow value; with Dinic-style blocking flows, `O(VE lg C)`.

Space $\Theta(V + E)$. Compare: generic Ford–Fulkerson $O(E\,|f^*|)$; [Edmonds–Karp](#/ford_fulkerson) $O(VE^2)$; scaling $O(E^2 \lg C)$ — better than Edmonds–Karp when $\lg C < V$.

## When to use it
Networks with large integer capacities where unlucky augmenting paths would otherwise cost `Θ(|f*|)`; the idea of **scaling** is also used for [shortest paths](#/gabow_scaling), minimum-cost flows and bipartite matching.

## Exam traps
* Filtering by the **original** capacities instead of the **residual** ones — reverse edges with $c_f \ge \Delta$ belong to $G_f(\Delta)$, and saturated forward edges do not.
* Forgetting the final $\Delta = 1$ phase, without which the flow need not be maximum.
* Counting phases as $\lg C$ and augmentations per phase as $|E|$ without proof: the factor 2 comes from the lemma.
* The bound is **weakly polynomial**: polynomial in the input size ($\lg C$ bits per capacity) — unlike $O(E|f^*|)$, which is exponential in the bit length.

## Practice problems
1. A network has $C = 1000$. How many phases does capacity scaling run, and what is the first $\Delta$?
   **Solution.** $\Delta_0 = 2^{\lfloor \lg 1000 \rfloor} = 512$; phases for $\Delta = 512, 256, \dots, 1$: $\lfloor \lg 1000 \rfloor + 1 = 10$.
2. On the four-vertex network $s \to a, s \to b, a \to t, b \to t$ with capacity $2^{20}$ each and $a \to b$ with capacity 1, how many augmentations does scaling use?
   **Solution.** $\Delta_0 = 2^{20}$. In the first phase the paths $s a t$ and $s b t$ each have bottleneck $2^{20}$; the edge $a \to b$ (capacity $1 < \Delta$) is invisible. After these 2 augmentations the flow is $2^{21}$ = the capacity of the cut around $s$, so all later phases find nothing. Total 2 augmentations — whereas a bad DFS order could alternate through $a \to b$ and use $2^{21}$.
3. Suppose $\Delta$ is divided by 4 instead of 2 between phases (starting from the largest power of 4 that is $\le C$). Re-derive the bound.
   **Solution.** At the end of phase $\Delta$ less than $\Delta|E| = 4 \cdot (\Delta/4)|E|$ remains, so the next phase makes fewer than $4|E|$ augmentations (each carries $\ge \Delta/4$); the first phase also has $< 4\Delta|E|$ to push since $C < 4\Delta$. There are about $\tfrac12 \lg C + 1$ phases, so roughly $4|E| \cdot \tfrac12 \lg C = 2|E| \lg C$ augmentations — the same as with halving. Total still $O(E^2 \lg C)$.
4. Explain why the lemma uses $|E|$ and not $2|E|$ even though the residual graph can have $2|E|$ edges.
   **Solution.** For a fixed cut $(S, T)$, an original edge $(u,v)$ yields an $S \to T$ residual edge only via its forward copy (if $u \in S, v \in T$) or only via its reverse copy (if $v \in S, u \in T$), never both. So at most $|E|$ residual edges cross from $S$ to $T$.

## In this implementation
The method is added to `FlowNetwork` and returns the flow plus the number of augmentations. Tests compare with [Edmonds–Karp](#/ford_fulkerson) on 100 random networks (conservation also checked) and show a `2^41`-flow network solved with fewer than 10 augmentations.
