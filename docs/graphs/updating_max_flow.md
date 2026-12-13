# Updating a Maximum Flow

## What it is
You have computed a maximum flow `f` in a network and then the capacity of a single edge changes by one unit. Recomputing from scratch takes `O(VE²)` (Edmonds–Karp); Problem 26-4 shows that the existing flow can be **repaired in `O(E)`** with a single graph search.

**Setting.** A flow network $G$ with **integer** capacities, a maximum flow $f$ (so $G_f$ has no augmenting path) and one edge $(u, v)$ whose capacity changes by $\pm 1$. Integrality matters: it guarantees that any augmentation carries at least one unit and that flow decompositions exist with integer paths.

**Learning outcomes:** explain why the max-flow value changes by at most 1; repair the flow after an increase with one search; cancel a unit through a saturated edge (path or cycle case) and repair after a decrease; bound the cost by $O(V + E)$.

## How it works
Let `(u, v)` be the edge whose capacity changes by one unit and `|f|` the current flow value.
* **Increase `c(u,v)` by 1.** The old flow is still feasible, and the maximum flow can grow by **at most 1** (any cut containing the edge grew by 1). So: add the unit of residual capacity and look for **one** augmenting path with a search of the residual graph — if found push 1 unit, otherwise the flow was already maximum. `O(E)`.
* **Decrease `c(u,v)` by 1.** If `f(u,v) < c(u,v)` nothing breaks. If the edge was **saturated**, the flow now violates the capacity by one unit: **cancel** one unit of flow through `(u,v)` — find a flow-carrying path from `s` to `u` and from `v` to `t` (or a flow-carrying cycle through the edge) and decrease flow along it — then try **one** augmenting path in the residual graph to recover whatever value can be re-routed. The flow value drops by at most 1. `O(E)`.

```mermaid
flowchart LR
  U["capacity of (u,v) changes by 1"] --> I{"increase?"}
  I -- yes --> A["one BFS augmentation"]
  I -- no --> S{"edge saturated?"}
  S -- yes --> C["cancel 1 unit via flow paths s⇝u, v⇝t"] --> A2["one BFS augmentation"]
  S -- no --> N["nothing to do"]
```

### Pseudocode
```text
INCREASE(u, v)
  c(u,v) += 1                        // f is still feasible
  if G_f has an s–t path p:  augment 1 unit along p

DECREASE(u, v)                       // requires c(u,v) ≥ 1
  if f(u,v) = c(u,v):                // saturated: one unit must leave (u,v)
      if a path v ⇝ u of flow-carrying edges exists:
          C = that path + (u,v)      // a flow cycle: cancel 1 unit around it (|f| unchanged)
      else:
          P = flow-carrying path s ⇝ u,  Q = flow-carrying path v ⇝ t
          cancel 1 unit along P, (u,v), Q          // |f| drops by 1
  c(u,v) −= 1
  if G_f has an s–t path p:  augment 1 unit along p
```
"Flow-carrying path" means a path using only edges with $f > 0$, found by BFS/DFS on those edges.

## Correctness
**The value moves by at most one.** Changing $c(u,v)$ by $\pm 1$ changes the capacity of every cut by $0$ or $\pm 1$ (only cuts with $(u,v)$ crossing forwards are affected). So the minimum cut, and by the [max-flow min-cut theorem](#/ford_fulkerson) the maximum flow, changes by at most 1.

**Increase.** $f$ stays feasible with value $|f|$, and the new maximum is $|f|$ or $|f| + 1$. If $G_f$ (with the extra residual unit) has an augmenting path, pushing along it gives $|f| + 1$ — optimal. If not, $f$ is maximum by the max-flow min-cut theorem. With integer capacities the push is exactly 1 unit: it is at least 1 and cannot exceed the new maximum.

**Decrease, unsaturated.** $f(u,v) \le c(u,v) - 1$, so $f$ is still feasible and still has no augmenting path (residual capacities only shrank on one edge) — still maximum.

**Decrease, saturated.** By conservation, the unit on $(u,v)$ continues from $v$ and arrives at $u$ along flow-carrying edges. Decompose $f$ into paths and cycles: the unit lies on a flow cycle through $(u,v)$ or on an $s \rightsquigarrow t$ flow path through it. If no flow path $v \rightsquigarrow u$ exists, the flow paths $s \rightsquigarrow u$ and $v \rightsquigarrow t$ are vertex-disjoint (a shared vertex $x$ would give $v \rightsquigarrow x \rightsquigarrow u$), so cancelling one unit on both keeps every flow non-negative. Cancelling keeps conservation at every vertex and lowers $f(u,v)$ by 1, making $f$ feasible for the new capacity with value $|f|$ (cycle) or $|f| - 1$ (path). The new maximum is $\ge |f| - 1$ and $\le |f|$, so one more augmenting search decides it: if a path exists, push 1 unit and reach the maximum; otherwise the current flow is maximum.

## Worked example
Network: $s \to a$ (2), $s \to b$ (2), $a \to b$ (1), $a \to t$ (2), $b \to t$ (3). A maximum flow: $f(s,a) = f(a,t) = 2$, $f(s,b) = f(b,t) = 2$, $f(a,b) = 0$; value 4 (the cut around $s$ has capacity 4).

1. **Decrease $c(a,t)$ to 1.** $(a,t)$ is saturated. No flow path $t \rightsquigarrow a$ (no flow leaves $t$), so cancel along $s \to a$ (flow-carrying path $s \rightsquigarrow a$), $a \to t$ and the empty path $t \rightsquigarrow t$: now $f(s,a) = 1$, $f(a,t) = 1$, value 3. Augment: $s \to a$ (residual 1) $\to b$ (residual 1) $\to t$ (residual 1): value **4** again. Flow: $sa{:}2, sb{:}2, ab{:}1, at{:}1, bt{:}3$.
2. **Increase $c(a,t)$ back to 2.** Residual $a \to t$ is 1, but both edges out of $s$ are saturated, so BFS from $s$ reaches nothing: value stays **4**, consistent with the cut around $s$.
3. **Increase $c(s,b)$ to 3.** BFS finds $s \to b$ (residual 1) $\to a$ (the *reverse* residual edge of $a \to b$, capacity 1) $\to t$ (residual 1). Pushing cancels the flow on $a \to b$: value **5**, flow $sa{:}2, sb{:}3, ab{:}0, at{:}2, bt{:}3$. Check: the cut around $s$ now has capacity $2 + 3 = 5$ ✓.

## Complexity
`O(E)` per unit update (for a change of `k` units, `k` repetitions or `O(kE)`).

**Derivation.** Each update performs at most three graph searches (flow path $s \rightsquigarrow u$, flow path $v \rightsquigarrow t$ or the cycle test, and one augmenting-path BFS) and walks paths of length $< |V|$: $O(V + E)$, which is $O(E)$ for connected networks. Recomputing from scratch with [Edmonds–Karp](#/ford_fulkerson) would cost $O(VE^2)$.

## When to use it
Dynamic networks (traffic, bandwidth reservations), incremental max-flow/min-cut for image segmentation as the user paints more seeds, and any situation where a flow is maintained under small changes — the same *residual repair* idea powers [capacity scaling](#/scaling_max_flow).

## Exam traps
* Running a full max-flow after an increase "to be safe": one search suffices because the value can grow by at most 1.
* Decreasing a saturated edge without cancelling flow — the result violates the capacity constraint.
* Cancelling along an arbitrary path from $s$ to $t$: the cancelled unit must go **through** $(u,v)$.
* Forgetting the cycle case: if the unit circulates on a cycle, cancelling it does not lower the flow value, and the follow-up search finds nothing new.
* Forgetting that an augmenting path may use reverse residual edges (step 3 above).

## Practice problems
1. Why can't increasing one capacity by 1 raise the maximum flow by 2?
   **Solution.** Take a minimum cut $(S, T)$ of the old network, capacity $|f|$. After the change its capacity is at most $|f| + 1$, so the new maximum flow is at most $|f| + 1$.
2. The capacity of $(u,v)$ increases by $k$. How many augmentations can the repair need?
   **Solution.** Raise $c(u,v)$ by $k$ and keep augmenting from the current flow. The value grows by at most $k$ (cut argument) and each augmentation adds at least 1, so at most $k$ augmentations of $O(V + E)$ each; with shortest (BFS) paths the Edmonds–Karp bound of $O(VE)$ augmentations also applies, so $O(\min(k, VE) \cdot E)$ overall.
3. In the worked example after step 3, decrease $c(s,a)$ to 1. What happens?
   **Solution.** $(s,a)$ is saturated (flow 2). No flow path $a \rightsquigarrow s$. Flow path $s \rightsquigarrow s$ is empty and $a \rightsquigarrow t$ is $a \to t$. Cancel one unit on $s \to a \to t$: value 4. Search: $s \to a$ has residual 0, $s \to b$ is saturated (3/3), so no augmenting path. New maximum **4**; check with the cut around $s$: $1 + 3 = 4$ ✓.
4. Prove: decreasing a capacity by 1 lowers the maximum flow value **iff** $(u,v)$ crosses some minimum cut forwards.
   **Solution.** Cuts containing $(u,v)$ forwards lose 1 unit of capacity; all others are unchanged. If some minimum cut (capacity $|f|$) contains it, that cut drops to $|f| - 1$, so the value drops. If none does, every cut containing it had capacity $\ge |f| + 1$ and now has $\ge |f|$, while the minimum cuts keep capacity $|f|$: the value stays $|f|$. (In step 1 of the example, $a \to t$ crossed no minimum cut — the cut around $s$ — so the value stayed 4.)

## In this implementation
Methods are added to `FlowNetwork`; tests apply 12 random `±1` updates to each of 100 random networks, comparing the repaired flow value with a from-scratch [Edmonds–Karp](#/ford_fulkerson) run, and checking flow conservation after every update. Edges are stored in pairs (`e` and its reverse `e ^ 1`, residual capacities only); `flow_path` is a BFS over forward edges whose reverse residual is positive (i.e. edges carrying flow), `decrease_capacity` first tries the flow cycle $v \rightsquigarrow u$ and otherwise cancels along $s \rightsquigarrow u$, $(u,v)$, $v \rightsquigarrow t$, and both update methods finish with one `augment_once` BFS and return the new flow value.
