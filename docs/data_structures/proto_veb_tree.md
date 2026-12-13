# Proto van Emde Boas Structure

## What it is
Section 20.2 of the 3rd edition builds the [van Emde Boas tree](#/van_emde_boas_tree) in stages. The **proto-vEB structure** is the first stage: a recursive structure over the universe `{0, …, u−1}` with `u = 2^(2^k)` (so that `√u` is again of that form) that supports MEMBER, INSERT, DELETE, MINIMUM, MAXIMUM, SUCCESSOR and PREDECESSOR.

**Learning outcomes.**
* Compute `high(x)`, `low(x)` and `index(h, l)` and draw a proto-vEB(16).
* Write the recursive MEMBER, INSERT, MINIMUM and SUCCESSOR procedures.
* Solve recurrences of the form $T(u) = a\,T(\sqrt u) + f(u)$ by substituting $m = \lg u$.
* Explain exactly which costs the full vEB tree removes, and how.

## How it works
* `u = 2`: just an array of two bits.
* `u > 2`: a **summary** proto-vEB(√u) whose bit `i` says whether cluster `i` is non-empty, and an array of `√u` **clusters**, each a proto-vEB(√u). A key `x` splits into `high(x) = ⌊x/√u⌋` (cluster number) and `low(x) = x mod √u` (position inside).
* `MEMBER` recurses into **one** cluster: `T(u) = T(√u) + Θ(1) = Θ(lg lg u)`. `INSERT` recurses into the cluster *and* the summary: `T(u) = 2T(√u) + Θ(1) = Θ(lg u)`.
* `SUCCESSOR(x)`: look inside `x`'s cluster; if nothing larger, ask the **summary** for the next non-empty cluster and take its minimum. That needs *three* recursive calls (two SUCCESSOR calls, on the cluster and on the summary, plus a MINIMUM of the target cluster), so `T(u) = 2T(√u) + Θ(lg √u) = Θ(lg u · lg lg u)`; `MINIMUM` similarly costs `2T(√u) + Θ(1) = Θ(lg u)`.
The full vEB tree fixes this by **storing the minimum and maximum explicitly** (and not in the clusters), reducing every operation to a single non-trivial recursive call: `O(lg lg u)`.

```mermaid
flowchart TB
  P["proto-vEB(16)"] --> S["summary: proto-vEB(4)"]
  P --> C0["cluster 0: proto-vEB(4)"]
  P --> C1["cluster 1"]
  P --> C2["cluster 2"]
  P --> C3["cluster 3"]
```

**Why `u = 2^(2^k)`?** Then $\lg u = 2^k$, and $\sqrt u = 2^{2^{k-1}}$ is an integer of the same form, so the recursion bottoms out exactly at $u = 2$ after $k = \lg\lg u$ levels. Keys are $\lg u$-bit numbers; `high` is the top half of the bits and `low` the bottom half, and `index(h, l) = h·√u + l` reassembles them.

### Pseudocode

```text
MEMBER(V, x)
  if V.u = 2: return V.A[x]
  return MEMBER(V.cluster[high(x)], low(x))

INSERT(V, x)
  if V.u = 2: V.A[x] = 1; return
  INSERT(V.cluster[high(x)], low(x))
  INSERT(V.summary, high(x))

MINIMUM(V)
  if V.u = 2: return 0 if A[0] else (1 if A[1] else NIL)
  c = MINIMUM(V.summary)                  // first non-empty cluster
  if c = NIL: return NIL
  return index(c, MINIMUM(V.cluster[c]))

SUCCESSOR(V, x)
  if V.u = 2: return 1 if x = 0 and A[1] else NIL
  off = SUCCESSOR(V.cluster[high(x)], low(x))
  if off ≠ NIL: return index(high(x), off)
  c = SUCCESSOR(V.summary, high(x))      // next non-empty cluster
  if c = NIL: return NIL
  return index(c, MINIMUM(V.cluster[c]))
```
MAXIMUM and PREDECESSOR are symmetric. DELETE must clear the summary bit when a cluster becomes empty, but a cluster's bits do not say cheaply whether it is now empty: one option is to ask MINIMUM of the cluster after deleting, giving `T(u) = 2T(√u) + Θ(lg √u)`.

## Correctness
The invariant is: for every structure $V$ and every $x < V.u$, $x \in V$ iff $low(x) \in V.cluster[high(x)]$, and $i \in V.summary$ iff cluster $i$ is non-empty. MEMBER and INSERT follow it directly. MINIMUM is right because the smallest element lives in the smallest non-empty cluster, at that cluster's minimum position. SUCCESSOR is right because a larger key in the same cluster beats any key in a later cluster; otherwise the answer is the minimum of the first non-empty cluster after `high(x)`.

## Solving the recurrences
Substitute $m = \lg u$ (so $\sqrt u$ becomes $m/2$) and write $S(m) = T(2^m)$:

| operation | recurrence in u | in m | solution |
|---|---|---|---|
| MEMBER | $T(\sqrt u) + O(1)$ | $S(m/2)+O(1)$ | $\Theta(\lg m) = \Theta(\lg\lg u)$ |
| INSERT, MINIMUM, MAXIMUM | $2T(\sqrt u) + O(1)$ | $2S(m/2) + O(1)$ | $\Theta(m) = \Theta(\lg u)$ |
| SUCCESSOR, PREDECESSOR, DELETE | $2T(\sqrt u) + \Theta(\lg \sqrt u)$ | $2S(m/2) + \Theta(m)$ | $\Theta(m \lg m) = \Theta(\lg u \lg\lg u)$ |

Each line is a [master theorem](#/master_theorem) case in $m$: with $a=b=2$ we have $m^{\log_b a} = m$, so $f = O(1)$ is case 1 and $f = \Theta(m)$ is case 2; MEMBER ($a = 1$) is case 2 with $m^0 = 1$.

**Space.** $P(u) = (\sqrt u + 1) P(\sqrt u) + \Theta(\sqrt u)$, which solves to $\Theta(u)$: every universe element appears once at the bottom level, and the summaries and pointer arrays add a lower-order amount.

## Worked example
`u = 16`, `√u = 4`, set `{1, 6, 7, 13}`.

| x | high(x) | low(x) |
|---|---|---|
| 1 | 0 | 1 |
| 6 | 1 | 2 |
| 7 | 1 | 3 |
| 13 | 3 | 1 |

Clusters (each a proto-vEB(4)): cluster 0 = `{1}`, cluster 1 = `{2, 3}`, cluster 2 = `{}`, cluster 3 = `{1}`. Summary = `{0, 1, 3}`. Inside the summary (u = 4, √u = 2): 0 → (0,0), 1 → (0,1), 3 → (1,1), so its clusters are `{0,1}` and `{1}` and its own summary is `{0,1}`.

**SUCCESSOR(7):** `high = 1, low = 3`. Successor of 3 in cluster 1 (largest position in a universe of 4): NIL. Successor of 1 in the summary: 3. Minimum of cluster 3: 1. Answer `index(3, 1) = 3·4 + 1 = 13` ✓. Three recursive calls at the top level, each of which recurses again — this is the blow-up the full vEB tree removes.

**SUCCESSOR(1):** cluster 0 has nothing after position 1; the summary's successor of 0 is 1; minimum of cluster 1 is 2; answer `4 + 2 = 6` ✓.

**DELETE(13):** remove position 1 from cluster 3; cluster 3 is now empty, so delete 3 from the summary, leaving `{0, 1}`. Now SUCCESSOR(7) = NIL. (These results match the implementation.)

## Complexity
Space `Θ(u)`. MEMBER `Θ(lg lg u)`; INSERT, MINIMUM, MAXIMUM `Θ(lg u)`; SUCCESSOR, PREDECESSOR and DELETE (as above) `Θ(lg u · lg lg u)` — worse than the final vEB tree, which is the point of the section.

## When to use it
As a teaching stepping stone: it explains why the min/max trick is necessary. For real use choose the full [vEB tree](#/van_emde_boas_tree) or a [direct-address table](#/direct_address_table) when `u` is small.

## In this implementation
Universes must be `2^(2^k)` (2, 4, 16, 256, …) as in the book; randomised tests compare every operation with `BTreeSet`.

DELETE removes the key from its cluster and then asks that cluster for its MINIMUM to decide whether to clear the summary bit, so it has the `Θ(lg u · lg lg u)` recurrence above. Inserting a key twice is harmless (bits, not counts).

## Exam traps
* MEMBER is the only operation with **one** recursive call; it is already $\Theta(\lg\lg u)$ in the proto structure.
* INSERT makes two calls (cluster and summary), so it is $\Theta(\lg u)$, not $\Theta(\lg\lg u)$.
* For SUCCESSOR, the extra MINIMUM call contributes $\Theta(\lg\sqrt u)$ *additive* work, giving $\Theta(\lg u\lg\lg u)$; do not solve it as $3T(\sqrt u)$.
* Always solve $T(u)=aT(\sqrt u)+f$ by the substitution $m = \lg u$; $\sqrt u$ halves $m$.
* The cluster number is the *high* half of the bits, not the low half.

## Practice problems
1. For `u = 256`, compute `high(200)`, `low(200)` and check with `index`.
   **Solution.** `√u = 16`. `high = ⌊200/16⌋ = 12`, `low = 200 mod 16 = 8`, `index = 12·16 + 8 = 200` ✓. In binary 200 = `1100 1000`: high half `1100` = 12, low half `1000` = 8.
2. Solve $T(u) = T(\sqrt u) + O(1)$ and $T(u) = 2T(\sqrt u) + O(1)$.
   **Solution.** With $m = \lg u$: $S(m) = S(m/2) + O(1) = O(\lg m) = O(\lg\lg u)$; $S(m) = 2S(m/2) + O(1) = \Theta(m) = \Theta(\lg u)$ (master theorem case 1).
3. In the worked example, trace MINIMUM of the whole structure and count how many proto-vEB(2) base cases are reached.
   **Solution.** MINIMUM(summary of 16): inside it, MINIMUM(its summary {0,1}) = 0 (base case 1), then MINIMUM(its cluster 0 = {0,1}) = 0 (base case 2), so the summary's minimum is 0. Then MINIMUM(cluster 0 of 16 = {1}): its summary (u=2) has min 0 (base 3), its cluster 0 (u=2) has min 1 (base 4); result 1. Answer 1 with 4 = lg 16 base cases, matching $\Theta(\lg u)$.
4. How many proto-vEB(2) base structures does a proto-vEB(16) contain? A proto-vEB(256)?
   **Solution.** Let $B(u)$ be the count: $B(2) = 1$ and $B(u) = (\sqrt u + 1)\,B(\sqrt u)$ (summary plus $\sqrt u$ clusters). $B(4) = 3$, $B(16) = 5\cdot3 = 15$, $B(256) = 17 \cdot 15 = 255$. In general $B(u) = u - 1$, since $(\sqrt u+1)(\sqrt u-1) = u-1$; with two bits each that is $\Theta(u)$ space.
5. Show that the space recurrence $P(u) = (\sqrt u + 1)P(\sqrt u) + \Theta(\sqrt u)$ has $P(u) = O(u)$.
   **Solution.** Guess $P(u) \le c u - d$. Then $(\sqrt u+1)(c\sqrt u - d) + e\sqrt u = cu + (c - d + e)\sqrt u - d \le cu - d$ whenever $d \ge c + e$. Choose $d = c + e$ and $c$ large enough for the base case $u = 2$.
