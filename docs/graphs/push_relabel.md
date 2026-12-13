# Push-Relabel & Relabel-to-Front

## What it is
Augmenting-path algorithms ([Ford–Fulkerson](#/ford_fulkerson)) look at the network globally. **Push–relabel** algorithms work **locally**: they maintain a *preflow* — flow that may let a vertex receive more than it sends (**excess** `e(v) > 0`) — and move excess toward the sink using only information about a vertex and its neighbours. The method (Goldberg–Tarjan, 1988) appears in the 1st–3rd editions (Sections 26.4–26.5) and was dropped from the 4th.

**Definitions.** In a flow network $G = (V, E)$ with capacities $c$, source $s$ and sink $t$, a **preflow** is a function $f$ that satisfies the capacity constraint $0 \le f(u,v) \le c(u,v)$ and the relaxed conservation rule that the **excess** $e(u) = (\text{flow in}) - (\text{flow out}) \ge 0$ for every $u \ne s$. A vertex $u \notin \{s, t\}$ **overflows** if $e(u) > 0$. A **height function** $h : V \to \mathbb{N}$ satisfies $h(s) = |V|$, $h(t) = 0$ and
$$h(u) \le h(v) + 1 \quad \text{for every residual edge } (u, v) \in E_f.$$
A residual edge with $h(u) = h(v) + 1$ is **admissible**.

**Learning outcomes:** run push/relabel by hand; prove the height invariant and the absence of augmenting paths; derive the $2|V| - 1$ bound and the operation counts; explain relabel-to-front's $O(V^3)$.

## How it works
Every vertex has a **height** `h(v)`; initially `h(s) = |V|`, all others 0, and all edges out of `s` are saturated. Two operations:
* **PUSH(u, v)** — applicable if `u` has excess, `c_f(u,v) > 0` and `h(u) = h(v) + 1` (water flows downhill): send `min(e(u), c_f(u,v))`.
* **RELABEL(u)** — if `u` has excess but all residual neighbours are at least as high, raise `h(u)` to one more than the lowest of them.

Apply them in any order until no vertex other than `s, t` overflows. Then the preflow is a maximum flow. Heights never decrease, a height never exceeds `2|V|−1`, giving `O(V²)` relabels, `O(VE)` saturating pushes and `O(V²E)` non-saturating pushes.

**RELABEL-TO-FRONT** fixes an order: keep the vertices in a list and **discharge** each (push until its excess is 0, relabelling when stuck); if a vertex was relabelled, move it to the front and restart the scan. This gives **O(V³)**.

```mermaid
flowchart TB
  s["s (h = |V|)"] -- "saturate" --> u["u (excess)"]
  u -- "push downhill" --> v["v (h = h(u)−1)"]
  u -- "relabel when stuck" --> u2["u (h raised)"]
  v --> t["t (h = 0)"]
```

### Pseudocode
```text
INITIALIZE-PREFLOW(G, s)
  h[v] = 0, e[v] = 0 for all v;   f ≡ 0;   h[s] = |V|
  for each edge (s, v):  f(s,v) = c(s,v);  e[v] += c(s,v);  e[s] −= c(s,v)

PUSH(u, v)        // needs e[u] > 0, c_f(u,v) > 0, h[u] = h[v] + 1
  δ = min(e[u], c_f(u,v))
  send δ units along (u,v)   (cancel reverse flow first, if any)
  e[u] −= δ;  e[v] += δ       // saturating if δ = c_f(u,v), else non-saturating (then e[u] = 0)

RELABEL(u)        // needs e[u] > 0 and h[u] ≤ h[v] for every residual (u,v)
  h[u] = 1 + min{ h[v] : (u,v) ∈ E_f }

GENERIC-PUSH-RELABEL(G, s, t)
  INITIALIZE-PREFLOW(G, s)
  while some push or relabel applies:  apply it

DISCHARGE(u)      // u.current walks through u's neighbour list N[u]
  while e[u] > 0
      v = u.current
      if v = NIL:              RELABEL(u);  u.current = head of N[u]
      elif (u,v) admissible:   PUSH(u, v)
      else:                    u.current = next neighbour

RELABEL-TO-FRONT(G, s, t)
  INITIALIZE-PREFLOW(G, s);  L = list of V − {s, t} in any order
  u = head of L
  while u ≠ NIL
      old = h[u];  DISCHARGE(u)
      if h[u] > old:  move u to the front of L
      u = successor of u in L
```

## Worked example
Network: $s \to a$ (4), $s \to b$ (2), $a \to b$ (3), $a \to t$ (1), $b \to t$ (2). The cut $\{a \to t, b \to t\}$ has capacity 3, so at most 3 units can arrive while 6 leave $s$ at initialisation — 3 units must flow **back** to $s$. Relabel-to-front with $L = (a, b)$, neighbours scanned in the order $s, a, b, t$:

| # | operation | h(a) | h(b) | e(a) | e(b) | e(t) | L |
|---|---|---|---|---|---|---|---|
| 0 | initialise ($h(s) = 4$) | 0 | 0 | 4 | 2 | 0 | a, b |
| 1 | relabel a (lowest residual neighbour b or t, height 0) | 1 | 0 | 4 | 2 | 0 | |
| 2 | push 3 a→b (saturating) | 1 | 0 | 1 | 5 | 0 | |
| 3 | push 1 a→t (saturating); a relabelled → front | 1 | 0 | 0 | 5 | 1 | a, b |
| 4 | relabel b (neighbours a:1, t:0) | 1 | 1 | 0 | 5 | 1 | |
| 5 | push 2 b→t (saturating) | 1 | 1 | 0 | 3 | 3 | |
| 6 | relabel b (t now saturated; a:1, s:4) | 1 | 2 | 0 | 3 | 3 | |
| 7 | push 3 b→a (cancels flow a→b); b → front | 1 | 2 | 3 | 0 | 3 | b, a |
| 8 | relabel a (b:2) | 3 | 2 | 3 | 0 | 3 | |
| 9 | push 3 a→b; a → front | 3 | 2 | 0 | 3 | 3 | a, b |
| 10 | relabel b (a:3) | 3 | 4 | 0 | 3 | 3 | |
| 11 | push 3 b→a; b → front | 3 | 4 | 3 | 0 | 3 | b, a |
| 12 | relabel a (b:4, s:4) | 5 | 4 | 3 | 0 | 3 | |
| 13 | push 3 a→s (returns excess); a → front | 5 | 4 | 0 | 0 | 3 | a, b |

$|f| = e(t) = 3$, matching the cut ✓; 7 pushes, 6 relabels. Rows 7–12 show the characteristic **ping-pong**: trapped excess bounces between $a$ and $b$, each bounce raising a height by 2, until a height exceeds $h(s) = |V| = 4$ and the excess can drain back to the source.

## Correctness
1. **Invariant: $h$ stays a height function.** Initially every edge out of $s$ is saturated, so no residual edge leaves $s$; all other heights are 0. A push along admissible $(u,v)$ may create the residual edge $(v,u)$, and $h(v) = h(u) - 1 \le h(u) + 1$. A push may delete $(u,v)$, which removes a constraint. RELABEL sets $h(u) = 1 + \min h(v)$ over residual out-edges, so $h(u) \le h(v) + 1$ for all of them; residual edges $(w, u)$ into $u$ only get looser because $h(u)$ grows. Heights never decrease.
2. **No augmenting path, ever.** A simple residual path $s = v_0, \dots, v_k = t$ has $k \le |V| - 1$ and each edge lowers $h$ by at most 1, so $|V| = h(s) \le h(t) + k \le |V| - 1$ — contradiction.
3. **Termination ⇒ maximum flow.** When no operation applies, no vertex overflows (an overflowing vertex always admits a push or a relabel), so the preflow is a flow; by step 2 and the [max-flow min-cut theorem](#/ford_fulkerson) it is maximum.
4. **Heights are bounded.** If $u$ overflows, there is a residual path from $u$ to $s$ (decompose the preflow: the excess at $u$ arrived along flow paths from $s$, whose reverses are residual). It has $\le |V| - 1$ edges, so $h(u) \le h(s) + |V| - 1 = 2|V| - 1$.

**Operation counts** (generic method):
* *Relabels:* each raises $h(u)$ by $\ge 1$, from 0 up to $\le 2|V| - 1$: at most $2|V| - 1$ per vertex, $< 2|V|^2$ in total.
* *Saturating pushes:* after saturating $(u,v)$, another saturating push on it needs a push from $v$ back to $u$ first, which needs $h(v)$ to rise by 2, and then $h(u)$ by 2 more. Heights stay $\le 2|V| - 1$, so each edge (with its reverse) is saturated $< 2|V|$ times: $< 2|V||E|$ in total.
* *Non-saturating pushes:* potential $\Phi = \sum_{u \text{ overflowing}} h(u)$. A non-saturating push from $u$ to $v$ makes $u$ stop overflowing and maybe starts $v$, with $h(v) = h(u) - 1$: $\Phi$ drops by $\ge 1$. Relabels raise $\Phi$ by $< 2|V|^2$ in total; each saturating push raises it by $\le 2|V| - 1$. Since $\Phi \ge 0$, the number of non-saturating pushes is $< 2|V|^2 + (2|V|)(2|V||E|) = O(V^2 E)$.

**Relabel-to-front.** The *admissible network* (admissible edges only) is acyclic — heights strictly decrease along it — and $L$ is always a topological order of it: a relabel of $u$ creates admissible edges only *out of* $u$ and destroys those into $u$, so moving $u$ to the front keeps the order valid; pushes never create admissible edges. Hence when the scan passes a vertex, it can only receive excess from vertices before it, and a full pass with no relabel leaves every vertex empty. Between two relabels there are at most $|V| - 2$ discharges, each ending with at most one non-saturating push, so there are $O(V \cdot V^2) = O(V^3)$ non-saturating pushes; relabels and current-pointer scans cost $O(VE)$; total $O(V^3)$.

## Complexity
Generic `O(V²E)`; relabel-to-front `O(V³)`; with dynamic trees `O(VE lg(V²/E))`.

Space: $\Theta(V + E)$ with adjacency lists ($\Theta(V^2)$ with the dense matrices used here).

## When to use it
Fastest practical max-flow solvers use push-relabel with heuristics (global relabelling, gap heuristic); also parallelises well because operations are local.

## Exam traps
* Pushing to a neighbour that is merely *lower* — a push needs $h(u) = h(v) + 1$ **exactly**.
* Forgetting that $h(s) = |V|$ initially and that **all** source edges are saturated at once.
* Thinking excess can only move toward $t$: it returns to $s$ through reverse residual edges once the overflowing vertex rises above $|V|$.
* Saying the preflow is a flow during the run — conservation holds only at termination.

## Practice problems
1. Why can't an overflowing vertex be stuck with no residual edge at all?
   **Solution.** Its excess arrived along some edge $(w, u)$ carrying positive flow; then the reverse residual edge $(u, w)$ has $c_f(u, w) \ge f(w, u) > 0$. So RELABEL's minimum is taken over a non-empty set and either a push or a relabel applies.
2. In the worked example, why does vertex $a$ need height 5 (not 4) before it can push to $s$?
   **Solution.** A push requires $h(a) = h(s) + 1 = 4 + 1 = 5$. With $h(a) = 4$ it would be level with $s$, which is not admissible.
3. Give the exact number of relabels possible for one vertex when $|V| = 6$.
   **Solution.** Heights start at 0, each relabel raises by at least 1, and an overflowing vertex has $h \le 2|V| - 1 = 11$. So at most 11 relabels per vertex (and at most $4 \cdot 11 = 44$ in total for the 4 non-terminal vertices).

## In this implementation
Dense capacity/flow matrices (skew-symmetric flow, as in the book). Both variants are checked against Edmonds–Karp on random networks. `generic_with_stats` applies the first applicable operation to the lowest-numbered overflowing vertex and returns (flow, pushes, relabels); `relabel_to_front` uses a current-neighbour pointer that walks over **all** vertex indices (the matrix has no adjacency lists), so each relabel scan costs $\Theta(V)$ — still within $O(V^3)$.
