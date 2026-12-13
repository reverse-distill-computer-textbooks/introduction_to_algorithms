# Widest Augmenting Path Max Flow

## What it is
Unlike shortest-hop [Edmonds–Karp](#/ford_fulkerson) or threshold-based [capacity scaling](#/scaling_max_flow), the **widest augmenting path** strategy always chooses a residual $s$-$t$ path maximizing its **bottleneck capacity** $\min_{e \in p} c_f(e)$, bounding total augmentations to $O(E \lg |f^*|)$ regardless of residual graph topology.

**Definitions.** For an $s$-$t$ path $p$ in the residual network $G_f$, its **bottleneck** (width) is $c_f(p) = \min_{e \in p} c_f(e)$. A **widest augmenting path** maximises $c_f(p)$ over all $s$-$t$ paths. Capacities are integers; $|f^*|$ is the maximum flow value and $C$ the largest capacity.

**Learning outcomes:** find a widest path with a max-bottleneck Dijkstra and justify the greedy choice; prove the "remaining flow shrinks by a factor $1 - 1/|E|$" lemma; derive the augmentation bound; compare with Edmonds–Karp and capacity scaling.

## How it works
At each step on the residual graph $G_f$:
1. Run a bottleneck variant of [Dijkstra's algorithm](#/dijkstra) using a max-heap (`BinaryHeap`), maintaining `best_bot[v]` = largest bottleneck capacity from $s$ to $v$.
2. Relax edge $(u, v)$ with positive residual capacity $c_f(u, v) > 0$ via $\min(\mathrm{best\_bot}[u], c_f(u, v))$.
3. Once $t$ is popped, follow predecessor edges back to $s$ and augment by `best_bot[t]`. Because every flow decomposition breaks the remaining flow $F$ into at most $|E|$ paths, the widest path carries at least $F / |E|$ flow per step!

```mermaid
flowchart LR
  Init["best_bot[s] = INF, max-heap"] --> Pop["Pop u with max best_bot[u]"]
  Pop -->|"u == t"| Aug["Augment s ~> t by best_bot[t]"]
  Pop -->|"relax edges"| Heap["Update best_bot[v] = max(..., min(best_bot[u], cap))"]
  Heap --> Pop
```

### Pseudocode
```text
WIDEST-PATH(G_f, s, t)                    // Dijkstra with (max, min) instead of (min, +)
  width[v] = 0 for all v;  width[s] = ∞;  Q = max-priority queue of (width, vertex)
  while Q ≠ ∅
      u = EXTRACT-MAX(Q)                  // width[u] is now final
      if u = t: break
      for each residual edge (u, v) with c_f(u,v) > 0
          if min(width[u], c_f(u,v)) > width[v]
              width[v] = min(width[u], c_f(u,v));  π[v] = u;  INCREASE-KEY(Q, v)
  return width[t] and the path given by π

MAX-FLOW-WIDEST(G, s, t)
  f ≡ 0
  repeat
      (b, p) = WIDEST-PATH(G_f, s, t)
      if b = 0: return f
      augment f by b along p
```

## Correctness
**Widest path by Dijkstra.** Extending a path can only keep or lower its width, just as extending a path with non-negative weights can only keep or raise its length. The Dijkstra argument therefore carries over with $\max$ for $\min$ and $\min$ for $+$: when $u$ is extracted, no unexplored route can give it a larger width, because any such route leaves the set of extracted vertices through some vertex whose width is $\le width[u]$, and continuing cannot increase it. (The same (max, min) algebra appears in [closed-semiring paths](#/semiring_paths).) The final flow is maximum because the loop stops only when $G_f$ has no augmenting path.

**Each augmentation removes a $1/|E|$ fraction of what is left.** Let $F = |f^*| - |f|$ be the value of a maximum flow $g$ in $G_f$. Cancel any pair of opposite residual edges both carrying $g$, so $g$ uses at most one direction per original edge — at most $|E|$ edges. A flow decomposes into at most (number of edges it uses) paths and cycles; drop the cycles. Some path then carries at least $F/|E|$, so the widest augmenting path has $c_f(p) \ge F/|E|$, and afterwards
$$F' \le F\left(1 - \frac{1}{|E|}\right).$$

**Counting augmentations.** After $k$ augmentations, $F_k \le |f^*|(1 - 1/|E|)^k < |f^*| e^{-k/|E|}$. Once $k \ge |E| \ln |f^*|$ this is $< 1$, and integrality forces $F_k = 0$. Hence at most $1 + |E| \ln |f^*| = O(E \lg |f^*|)$ augmentations, and since $|f^*| \le |E| C$ also $O(E \lg(EC))$.

## Worked example
Network: $s \to a$ (10), $s \to b$ (4), $a \to b$ (6), $a \to t$ (5), $b \to t$ (8).

| # | widest path | widths found ($a$, $b$, $t$) | push | flow |
|---|---|---|---|---|
| 1 | $s\,a\,b\,t$ | 10, 6, 6 | 6 | 6 |
| 2 | $s\,a\,t$ | 4, 4, 4 | 4 | 10 |
| 3 | $s\,b\,t$ | 4, 4, 2 | 2 | 12 |
| 4 | $s\,b\,a\,t$ (uses reverse of $a \to b$) | 2, 2, 1 | 1 | 13 |

After step 1 the residuals are $s \to a$ 4, $a \to b$ 0, $b \to t$ 2; in step 2 the direct route $s \to a \to t$ (width 4) beats $s \to b \to t$ (width 2). Step 4 sends one unit $s \to b$, cancels one unit of the earlier $a \to b$ flow, and uses the last unit of $a \to t$. Maximum flow **13** after 4 augmentations. Check: the cut $\{a \to t, b \to t\}$ has capacity $5 + 8 = 13$ ✓. The bound: $1 + 5 \ln 13 \approx 13.8$, comfortably above 4.

## Complexity
* **Per augmentation**: $O(E \lg V)$ via binary heap bottleneck Dijkstra.
* **Augmentations**: $O(E \lg |f^*|)$ (since remaining max flow shrinks by factor $\ge 1 - 1/E$ each step).
* **Total time**: $O(E^2 \lg V \lg |f^*|)$, avoiding $\Omega(|f^*|)$ tiny-bridge oscillations on unit shortcuts.

Space $\Theta(V + E)$.

## When to use it
When capacities are large integers and sparse networks have narrow low-capacity shortcuts alongside wide trunk pipelines.

Compared with capacity scaling ($O(E^2 \lg C)$ total, $O(E)$ per BFS) the widest-path rule needs a heap per search, so it is usually slower per augmentation but needs no phase structure. Compared with Edmonds–Karp ($O(VE)$ augmentations), it is better when $\lg |f^*| \ll V$.

## Exam traps
* Taking the path with the largest **sum** of capacities, or the largest first edge — width is the **minimum** edge.
* Forgetting reverse residual edges in the widest-path search (step 4 above needs one).
* Using $2|E|$ vs $|E|$ inconsistently: either works in the bound (it changes only the constant), but state which and why.
* Concluding the algorithm is strongly polynomial — its bound depends on $\lg |f^*|$, so it is only weakly polynomial (Edmonds–Karp's $O(VE^2)$ is strongly polynomial).

## Practice problems
1. On $s \to a$ (1000), $s \to b$ (1000), $a \to b$ (1), $a \to t$ (1000), $b \to t$ (1000), how many augmentations does the widest-path rule use?
   **Solution.** The widest paths are $s\,a\,t$ and $s\,b\,t$, each of width 1000; any path through $a \to b$ has width 1. Two augmentations reach 2000, the capacity of the cut around $s$. The bad Ford–Fulkerson order alternating through $a \to b$ would need 2000.
2. Several widest paths may tie. Does the augmentation bound depend on which one is chosen?
   **Solution.** No. The lemma only uses that the chosen path has width $\ge F/|E|$, and *every* widest path has the same (maximum) width, which is at least the flow on the heaviest path of a decomposition. Any tie-breaking rule gives at most $1 + |E| \ln |f^*|$ augmentations.
3. A network has $|E| = 50$ and $|f^*| = 10^6$. Bound the number of widest-path augmentations.
   **Solution.** $1 + 50 \ln 10^6 = 1 + 50 \cdot 13.8 \approx 692$.
4. Why is a plain BFS not enough to find the widest path?
   **Solution.** BFS minimises the number of edges and ignores capacities; in the worked example BFS returns the 2-edge path $s\,a\,t$ (width 5) instead of the widest $s\,a\,b\,t$ (width 6). One can instead binary-search the width $w$ and run BFS on edges with $c_f \ge w$: $O(E \lg C)$ per path.

## In this implementation
`widest_augmenting_path_flow` reuses `FlowNetwork`, returns `(max_flow, augmentations, final_network)`, verifies flow conservation at all intermediate vertices, and checks exact agreement with `edmonds_karp` on 80 random capacitated networks.
