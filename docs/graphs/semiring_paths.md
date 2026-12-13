# Closed-Semiring All-Pairs Path Problems

## What it is
A single algebraic generalization from Section 26.4 of the 1st edition that unifies all-pairs shortest paths, transitive closure, widest bottleneck paths, and highest-reliability paths over a **closed semiring** $(S, \oplus, \odot, \bar{0}, \bar{1}, *)$.

**Definition.** A **closed semiring** $(S, \oplus, \odot, \bar 0, \bar 1)$ satisfies:
1. $(S, \oplus, \bar 0)$ is a commutative monoid and $\oplus$ is **idempotent**: $a \oplus a = a$.
2. $(S, \odot, \bar 1)$ is a monoid (associative, identity $\bar 1$; $\odot$ need not commute).
3. $\bar 0$ annihilates: $a \odot \bar 0 = \bar 0 \odot a = \bar 0$.
4. $\odot$ distributes over $\oplus$ on both sides — also over **countably infinite** sums, which must be well defined, associative, commutative and idempotent.

Then every element has a **closure** $a^* = \bar 1 \oplus a \oplus (a \odot a) \oplus \cdots$. The **label** of a path $p = \langle v_0, \dots, v_k \rangle$ is $\lambda(p) = \lambda(v_0,v_1) \odot \cdots \odot \lambda(v_{k-1},v_k)$ (the empty path has label $\bar 1$), and the goal is the **summary** $\sigma(i, j) = \bigoplus_{p : i \rightsquigarrow j} \lambda(p)$ over *all* (possibly infinitely many) paths. Idempotence of $\oplus$ is what lets an infinite family of paths through cycles have a finite, meaningful summary.

**Learning outcomes:** check the semiring axioms for a proposed path problem; run the $k$-loop by hand; prove the recurrence by path decomposition; recognise when the framework does *not* apply (counting paths, negative cycles).

## How it works
Replacing matrix addition and multiplication with semiring summary $\oplus$ and path extension $\odot$ (with Kleene closure $a^* = \bar{1} \oplus a \oplus a^2 \oplus \dots$ for cycles) yields the identical $O(V^3)$ recurrence as [Floyd-Warshall](#/floyd_warshall):
$$m_{ij}^{(k)} = m_{ij}^{(k-1)} \oplus \bigl(m_{ik}^{(k-1)} \odot (m_{kk}^{(k-1)})^* \odot m_{kj}^{(k-1)}\bigr)$$

| Problem | Carrier & Identity | $\oplus$ | $\odot$ |
| --- | --- | --- | --- |
| Reachability | `bool`, `false` / `true` | `\|\|` | `&&` |
| Shortest paths | `i64 ∪ {∞}`, `∞` / `0` | `min` | `+` |
| Widest capacity | `i64`, `0` / `∞` | `max` | `min` |
| Most reliable | `[0, 1]`, `0.0` / `1.0` | `max` | `*` |

```mermaid
flowchart LR
  Base["Adjacency matrix M^(0) + 1"] --> Loop["For k = 0..V-1"]
  Loop --> Star["Compute (M_kk)* closure"]
  Star --> Relax["M_ij <- M_ij (+) (M_ik (x) M_kk* (x) M_kj)"]
```

### Pseudocode
```text
SEMIRING-APSP(Λ)                     // Λ[i][j] = label of edge (i,j), or 0̄ if absent
  M = Λ;  for each i: M[i][i] = 1̄ ⊕ M[i][i]
  for k = 1 to n
      M' = copy of M
      c = (M'[k][k])*
      for i = 1 to n
          for j = 1 to n
              M[i][j] = M'[i][j] ⊕ (M'[i][k] ⊙ c ⊙ M'[k][j])
  return M                          // M[i][j] = σ(i, j)
```
Copying $M'$ keeps the update in terms of $M^{(k-1)}$, which matters when $\odot$ is not idempotent or $(m_{kk})^* \ne \bar 1$.

## Correctness
**Claim.** $m_{ij}^{(k)} = \bigoplus \{\lambda(p) : p \text{ goes from } i \text{ to } j \text{ with all intermediate vertices in } \{1, \dots, k\}\}$.

* *Base* $k = 0$: the only such paths are the edge $(i,j)$ and, when $i = j$, the empty path (label $\bar 1$) — exactly $M^{(0)}$.
* *Step:* split the paths allowed at level $k$ by how often they visit $k$ as an intermediate vertex. Paths that never do contribute $m_{ij}^{(k-1)}$. A path that visits $k$ exactly $r \ge 1$ times cuts uniquely into $i \rightsquigarrow k$, then $r - 1$ cycles $k \rightsquigarrow k$, then $k \rightsquigarrow j$, each piece avoiding $k$ inside. By (infinite) distributivity, the summary of all of them is $m_{ik}^{(k-1)} \odot \big(\bigoplus_{r \ge 0} (m_{kk}^{(k-1)})^r\big) \odot m_{kj}^{(k-1)} = m_{ik}^{(k-1)} \odot (m_{kk}^{(k-1)})^* \odot m_{kj}^{(k-1)}$. Combining both groups with $\oplus$ gives the recurrence.
* At $k = n$ every path is allowed, so $M^{(n)} = \sigma$.

**Instances.** For shortest paths, $a^* = \min(0, a, 2a, \dots)$ equals $0$ if $a \ge 0$ and $-\infty$ if $a < 0$: with no negative cycles every closure is $\bar 1 = 0$ and the recurrence is exactly [Floyd–Warshall](#/floyd_warshall). For reachability and widest paths, $a^* = \bar 1$ for every $a$ (going round a cycle never helps), and for reliabilities in $[0,1]$, $a^* = 1$.

## Worked example
Three vertices; edges $1 \to 2$: 4, $2 \to 3$: 6, $1 \to 3$: 3, $3 \to 1$: 5. Read the numbers once as **capacities** (widest paths, $\oplus = \max$, $\odot = \min$, $\bar 0 = 0$, $\bar 1 = \infty$) and once as **lengths** (shortest paths).

Widest paths, rows $i$, columns $j$:
```text
M(0)          k=1            k=2            k=3
∞  4  3       ∞  4  3        ∞  4  4        ∞  4  4
0  ∞  6       0  ∞  6        0  ∞  6        5  ∞  6
5  0  ∞       5  4  ∞        5  4  ∞        5  4  ∞
```
* $k = 1$: $m_{32} = \max(0, \min(m_{31}, m_{12})) = \min(5, 4) = 4$ (path 3→1→2).
* $k = 2$: $m_{13} = \max(3, \min(4, 6)) = 4$ — the detour 1→2→3 is wider than the direct edge.
* $k = 3$: $m_{21} = \max(0, \min(6, 5)) = 5$ (path 2→3→1).

Shortest paths ($\bar 0 = \infty$, $\bar 1 = 0$): $M^{(0)}$ has rows $(0, 4, 3)$, $(\infty, 0, 6)$, $(5, \infty, 0)$. After $k = 1$: $m_{32} = 5 + 4 = 9$. After $k = 2$: no change ($m_{13} = \min(3, 4 + 6) = 3$). After $k = 3$: $m_{21} = 6 + 5 = 11$. Final rows $(0, 4, 3)$, $(11, 0, 6)$, $(5, 9, 0)$. Same edges, different semiring, different answers — and the same code.

## Complexity
$O(V^3)$ semiring operations and $O(V^2)$ space.

**Derivation.** Three nested loops of $n$ iterations, each doing two $\odot$ and one $\oplus$, plus $n$ closures: $\Theta(n^3)$ semiring operations. The copy $M'$ costs $\Theta(n^2)$ per $k$ (it can be avoided for idempotent cases such as Floyd–Warshall, giving $\Theta(n^2)$ total extra space).

## When to use it
Whenever an all-pairs graph query aggregates weights associatively along paths (`min/+`, `max/min`, `max/*`, `||/&&`) without wanting to re-implement path enumeration separately.

## Exam traps
* **Counting paths** with $(\mathbb{N}, +, \times)$ is *not* a closed semiring: $+$ is not idempotent and a cycle gives infinitely many paths. Counting works only on DAGs (see [topological sort](#/topological_sort)).
* **Negative cycles:** $(\min, +)$ over the reals needs $-\infty$ for closures; ignoring this (setting $a^* = 0$) silently gives wrong answers.
* Mixing up identities: for widest paths $\bar 0 = 0$ (no path, no capacity) but $\bar 1 = \infty$ (the empty path restricts nothing).
* For non-commutative $\odot$ (e.g. concatenating strings), the order $m_{ik} \odot c \odot m_{kj}$ matters.

## Practice problems
1. Verify that (max, min) on $\mathbb{N} \cup \{\infty\}$ with $\bar 0 = 0$, $\bar 1 = \infty$ satisfies distributivity.
   **Solution.** Need $\min(a, \max(b, c)) = \max(\min(a,b), \min(a,c))$. If $a \ge \max(b,c)$ both sides are $\max(b,c)$; if $a \le \min(b,c)$ both are $a$; if $b \le a \le c$ the left is $\min(a, c) = a$ and the right $\max(b, a) = a$ (symmetric for $c \le a \le b$). Also $\min(a, 0) = 0$ (annihilator) and $\min(a, \infty) = a$ (identity).
2. Show how to solve the most-reliable-path problem with a shortest-path algorithm.
   **Solution.** Give each edge length $\ell = -\ln p \ge 0$ for reliability $p \in (0, 1]$. Then $\prod p$ is maximised exactly when $\sum \ell = -\ln \prod p$ is minimised, and all lengths are non-negative, so [Dijkstra](#/dijkstra) or Floyd–Warshall applies.
3. In the worked example, add the edge $2 \to 1$ with capacity 7. Which widest-path entries change?
   **Solution.** $m_{21}$ becomes $\max(5, 7) = 7$. Then $m_{23}$: paths 2→3 (6) or 2→1→3 ($\min(7, 4) = 4$, where 4 is the widest 1→3): stays 6. $m_{31}$, $m_{32}$, $m_{12}$, $m_{13}$ are unchanged (5, 4, 4, 4), because a path from another vertex that uses the new edge must first enter 2, and the only edge into 2 is 1→2 with capacity 4, a width those entries already achieve. Only $m_{21}$ changes.
4. Explain why replacing $(m_{kk})^*$ by $\bar 1$ is correct for widest paths but not for the "longest simple path" problem phrased as $(\max, +)$.
   **Solution.** For widest paths $a^* = \max(\infty, a, \min(a,a), \dots) = \infty = \bar 1$, so cycles never help. Under $(\max, +)$ any positive cycle makes $a^* = +\infty$: the framework summarises *all* paths, not simple ones, and longest simple path is NP-hard — no semiring trick fixes that.

## In this implementation
`ClosedSemiring` defines the trait and `semiring_apsp` implements the generic $O(V^3)$ recurrence, verified against `floyd_warshall` and `transitive_closure` on the textbook's directed graphs. The four semirings are `BooleanClosure`, `TropicalMinPlus`, `BottleneckMaxMin` and `ReliabilityMaxMul`, each with `zero`, `one`, `add`, `mul` and `closure`; `TropicalMinPlus.closure` always returns 0, so the min-plus instance assumes no negative cycles.
