# van Emde Boas Trees

## What it is
A **van Emde Boas (vEB) tree** maintains a dynamic subset of the integer universe `{0, …, u−1}` and supports `INSERT`, `DELETE`, `MEMBER`, `MINIMUM`, `MAXIMUM`, `SUCCESSOR` and `PREDECESSOR` in **O(lg lg u)** time — exponentially faster than the Θ(lg n) of balanced trees when `u` is polynomial in `n`. It appears as Chapter 20 of the 3rd edition only (it was dropped from the 4th).

**Learning outcomes.**
* Describe the fields of vEB(u) and compute `high`, `low`, `index` for any power of two `u`.
* Write MEMBER, SUCCESSOR, INSERT and DELETE and explain why each makes at most one non-trivial recursive call.
* Solve $T(u) = T(\sqrt u) + O(1)$ and the space recurrence.

## How it works
Split every `lg u`-bit key into a **high half** (`⌊x/√u⌋`, selects a cluster) and a **low half** (`x mod √u`, position inside the cluster). A vEB(u) structure contains
* `√u` recursive vEB(√u) **clusters**,
* one vEB(√u) **summary** recording which clusters are non-empty,
* explicit `min` and `max` — and the minimum is *not* stored in a cluster, so inserting into an empty tree and deleting the last element are O(1).

The trick that gives `T(u) = T(√u) + O(1) = O(lg lg u)` is that every operation makes **only one** non-trivial recursive call: either into a cluster or into the summary, never both. `SUCCESSOR(x)` first checks whether `x`'s cluster has a larger element (recurse in the cluster); otherwise it asks the summary for the next non-empty cluster and returns that cluster's minimum (O(1)).

```mermaid
flowchart TB
  V["vEB(u): min, max"] --> S["summary: vEB(√u)"]
  V --> C0["cluster 0: vEB(√u)"]
  V --> C1["cluster 1: vEB(√u)"]
  V --> Cd["… √u clusters"]
```

**Arbitrary powers of two.** For $u = 2^k$ with $k$ odd, $\sqrt u$ is not an integer. Use the *upper* and *lower square roots* $\sqrt[\uparrow]{u} = 2^{\lceil k/2\rceil}$ and $\sqrt[\downarrow]{u} = 2^{\lfloor k/2\rfloor}$: there are $\sqrt[\uparrow]{u}$ clusters, each a vEB($\sqrt[\downarrow]{u}$), the summary is a vEB($\sqrt[\uparrow]{u}$), and
$$high(x) = \lfloor x / \sqrt[\downarrow]{u}\rfloor,\quad low(x) = x \bmod \sqrt[\downarrow]{u},\quad index(h, l) = h\,\sqrt[\downarrow]{u} + l.$$
The base case vEB(2) has only `min` and `max`. An element equal to `min` is stored nowhere else; `max` *is* also stored in its cluster unless it equals `min`.

### Pseudocode

```text
MEMBER(V, x)
  if x = V.min or x = V.max: return TRUE
  if V.u = 2: return FALSE
  return MEMBER(V.cluster[high(x)], low(x))

SUCCESSOR(V, x)
  if V.u = 2: return 1 if x = 0 and V.max = 1 else NIL
  if V.min ≠ NIL and x < V.min: return V.min
  m = V.cluster[high(x)].max
  if m ≠ NIL and low(x) < m:                         // answer is in x's own cluster
      return index(high(x), SUCCESSOR(V.cluster[high(x)], low(x)))
  c = SUCCESSOR(V.summary, high(x))                  // next non-empty cluster
  if c = NIL: return NIL
  return index(c, V.cluster[c].min)                  // O(1): min is a field

INSERT(V, x)                                         // x not already present
  if V.min = NIL: V.min = V.max = x; return          // O(1) for an empty tree
  if x < V.min: swap(x, V.min)                       // new min stays outside clusters
  if V.u > 2:
      if V.cluster[high(x)].min = NIL:               // cluster empty:
          INSERT(V.summary, high(x))                 //   recursive call #1 ...
          V.cluster[high(x)].min = V.cluster[high(x)].max = low(x)   // ... and O(1) here
      else INSERT(V.cluster[high(x)], low(x))        // only recursive call
  if x > V.max: V.max = x

DELETE(V, x)                                         // x present
  if V.min = V.max: V.min = V.max = NIL; return
  if V.u = 2: V.min = V.max = 1 − x; return
  if x = V.min:                                      // pull up the next smallest element
      c = V.summary.min;  x = index(c, V.cluster[c].min);  V.min = x
  DELETE(V.cluster[high(x)], low(x))
  if V.cluster[high(x)].min = NIL:                   // cluster became empty
      DELETE(V.summary, high(x))                     // (the cluster call above was O(1))
      if x = V.max: s = V.summary.max
                    V.max = V.min if s = NIL else index(s, V.cluster[s].max)
  elif x = V.max: V.max = index(high(x), V.cluster[high(x)].max)
```
PREDECESSOR mirrors SUCCESSOR with one extra case: if no earlier cluster exists, the answer may be `V.min` (which lives in no cluster).

## Correctness and the one-call argument
**Invariant:** `V.min` is the smallest element and is in no cluster; every other element `y` is in cluster `high(y)` at position `low(y)`; the summary contains exactly the indices of non-empty clusters; `V.max` is the largest element.

* **SUCCESSOR** either recurses into `x`'s cluster (when its max proves the answer is there) or into the summary — never both — and the final step reads a `min` field.
* **INSERT**: if the target cluster is empty, it recurses into the summary and fills the cluster in O(1) (an empty vEB becomes non-empty by setting `min = max`); otherwise it recurses only into the cluster.
* **DELETE**: if the cluster becomes empty after the recursive delete, that delete removed the cluster's only element, which costs O(1) (first line); so at most one call does real work.

Hence $T(u) \le T(\sqrt[\uparrow]{u}) + O(1)$. With $m = \lg u$: $S(m) \le S(\lceil m/2\rceil) + O(1)$, so $S(m) = O(\lg m)$, i.e. $T(u) = O(\lg\lg u)$. MINIMUM and MAXIMUM are $O(1)$.

**Space.** $P(u) = \sqrt[\uparrow]{u}\,P(\sqrt[\downarrow]{u}) + P(\sqrt[\uparrow]{u}) + \Theta(\sqrt[\uparrow]{u})$ (clusters, summary, cluster array) solves to $\Theta(u)$; creating an empty tree also takes $\Theta(u)$ time.

## Worked example
`u = 16` (k = 4, lower √ = 4, clusters of size 4), insert `5, 9, 0, 15, 10`.

| x | high | low |
|---|---|---|
| 5 | 1 | 1 |
| 9 | 2 | 1 |
| 10 | 2 | 2 |
| 15 | 3 | 3 |

Resulting structure: `min = 0` (inserted third: 0 < 5, so 5 was pushed down into cluster 1 and 0 became the min), `max = 15`; cluster 1 = {1}, cluster 2 = {1, 2}, cluster 3 = {3}; summary = {1, 2, 3}, in which the summary's own min (1) is again kept outside its clusters.

* **SUCCESSOR(5):** 5 ≥ min. Cluster 1 has max 1 and `low(5) = 1` is not < 1, so ask the summary: SUCCESSOR(summary, 1) = 2. Answer `index(2, cluster[2].min) = 2·4 + 1 = 9` ✓.
* **SUCCESSOR(10):** cluster 2's max is 2 = `low(10)`; summary successor of 2 is 3; answer `3·4 + 3 = 15` ✓.
* **PREDECESSOR(5):** cluster 1's min is 1 = `low(5)`; the summary has no cluster before 1, so the answer is `V.min = 0` ✓ — the extra case.
* **DELETE(0)** (the min): the summary's min is 1 and cluster 1's min is 1, so the new min is `index(1,1) = 5`, which is then deleted from cluster 1. Cluster 1 is now empty, so 1 is deleted from the summary (summary = {2, 3}). Result: `min = 5`, `max = 15`.
* **DELETE(15)**: cluster 3 becomes empty, so delete 3 from the summary; 15 was the max, so the new max is from the summary's max cluster 2: `index(2, 2) = 10`. (All results were produced by the implementation.)

## Complexity
O(lg lg u) per operation; space Θ(u) as presented here (can be reduced to O(n) with hashing).

| operation | vEB tree | balanced BST | proto-vEB |
|---|---|---|---|
| MIN, MAX | O(1) | O(lg n) | Θ(lg u) |
| MEMBER | O(lg lg u) | O(lg n) | Θ(lg lg u) |
| SUCC, PRED, INSERT, DELETE | O(lg lg u) | O(lg n) | Θ(lg u) to Θ(lg u lg lg u) |

With $u = 2^{32}$: $\lg\lg u = 5$ levels of recursion versus $\lg n \approx 20$ for a million keys in a balanced tree. See the [proto-vEB structure](#/proto_veb_tree) for why storing min and max explicitly is the key improvement.

## When to use it
Integer priority queues with a bounded universe — e.g. IP routing, event simulation with integer timestamps, and as the building block for faster shortest-path algorithms on integer weights.

When $u \gg n$ the $\Theta(u)$ space is the main drawback; hashing the clusters (or y-fast tries) fixes it.

## In this implementation
Universe sizes need only be a power of two (high/low split uses `⌊lg u/2⌋` low bits, like the book's `√u` rounding). Randomised tests compare all seven operations with `BTreeSet` for universes from 2² to 2¹⁰.

`insert` and `delete` first check membership, so duplicate inserts and deletes of absent keys are no-ops; high/low use shifts and masks on the low `⌊k/2⌋` bits, and the summary has `2^{⌈k/2⌉}` entries.

## Exam traps
* The minimum is **not** stored in any cluster; the maximum is (unless it equals the minimum).
* In SUCCESSOR, compare `low(x)` with the cluster's **max** to decide whether to recurse there; in PREDECESSOR compare with the cluster's **min**, and remember the `V.min` fallback.
* Inserting into an empty cluster is O(1) (set its min and max), which is why INSERT still has only one real recursive call.
* $T(u) = T(\sqrt u) + O(1)$ gives $O(\lg\lg u)$, not $O(\lg u)$; substitute $m = \lg u$.
* Θ(u) space and creation time, independent of $n$.

## Practice problems
1. For `u = 32` give the number of clusters, their size, the summary's universe, and `high(21)`, `low(21)`.
   **Solution.** $k = 5$: lower √ = $2^2 = 4$, upper √ = $2^3 = 8$. There are 8 clusters of size 4 and the summary is vEB(8). $high(21) = \lfloor 21/4\rfloor = 5$, $low(21) = 1$; $index(5,1) = 21$ ✓.
2. In the worked example (after the five insertions), compute SUCCESSOR(0) and PREDECESSOR(15).
   **Solution.** SUCCESSOR(0): `x = 0` is not < min (= 0); cluster 0 is empty (max NIL), so ask the summary: SUCCESSOR(summary, 0) = 1 (the summary's min, returned because 0 < 1); answer `index(1, cluster[1].min) = 5`. PREDECESSOR(15): cluster 3's min is 3 = `low(15)`, so ask the summary for the predecessor of 3, which is 2; answer `index(2, cluster[2].max) = 10`.
3. How many levels of recursion does an operation on vEB($2^{16}$) go through before reaching vEB(2)?
   **Solution.** Universes $2^{16} \to 2^8 \to 2^4 \to 2^2 \to 2^1$: 4 levels, $\lg\lg 2^{16} = 4$.
4. Sort the integers `12, 3, 7, 0, 9` (universe 16) using a vEB tree and count the SUCCESSOR calls at the top level.
   **Solution.** Insert all five, then start at MINIMUM = 0 and call SUCCESSOR repeatedly: 0 → 3 → 7 → 9 → 12 → NIL. That is 5 SUCCESSOR calls (the last returns NIL), each O(lg lg 16) = O(2) levels, plus Θ(16) to create the tree. Output `0 3 7 9 12`.
