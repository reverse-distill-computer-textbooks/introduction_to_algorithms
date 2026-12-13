# Fibonacci Heaps

## What it is
A **Fibonacci heap** is a collection of heap-ordered trees designed so that `INSERT`, `MINIMUM`, `UNION` and `DECREASE-KEY` take only **amortised O(1)** time, while `EXTRACT-MIN` and `DELETE` take amortised O(lg n). It was the key to speeding up [Dijkstra](#/dijkstra) and [Prim](#/mst_prim) to `O(E + V lg V)`. The 4th edition removed the chapter ("rarely taught"), but 1st–3rd editions include it.

Every node $x$ stores `key`, `degree` (number of children), a boolean `mark`, a parent pointer, a pointer to *one* child, and `left`/`right` pointers that link it into a circular doubly linked list of its siblings. The heap stores `H.min` (a pointer to the minimum root) and `H.n` (number of nodes). The trees are min-heap-ordered but, unlike in a [binomial heap](#/binomial_heap), not required to be binomial trees, and several roots may have the same degree.

**Learning outcomes.**
- Describe the structure and perform INSERT, UNION, EXTRACT-MIN (with CONSOLIDATE) and DECREASE-KEY (with cascading cuts) by hand.
- Use the potential $\Phi(H) = t(H) + 2m(H)$ to derive every amortized bound.
- Prove that the maximum degree is $D(n) \le \lfloor \log_\varphi n \rfloor$ via the Fibonacci size lemma.
- Explain why the bounds give $O(E + V \lg V)$ for Dijkstra and Prim.

## How it works
* Roots live in a circular doubly linked **root list** with a pointer to the minimum. `INSERT` and `UNION` are *lazy*: just splice into the root list.
* `EXTRACT-MIN` removes the minimum, promotes its children to roots, then **consolidates**: link roots of equal degree (the larger key becomes a child) until all root degrees are distinct (≤ `⌊log_φ n⌋`).
* `DECREASE-KEY` lowers a key; if it now violates heap order with its parent, **cut** it and move it to the root list. A node that has lost a child is *marked*; losing a second child triggers a **cascading cut**.

The potential function `Φ = t(H) + 2·m(H)` (root trees + 2·marked nodes) yields the amortised bounds. Marking guarantees a node of degree `k` has at least `F_{k+2}` descendants — the Fibonacci numbers behind the name.

```mermaid
flowchart LR
  subgraph "root list (circular)"
    r1["3"] --- r2["17"] --- r3["24"] --- r1
  end
  r1 --> c1["18"] --> c2["52"]
  r1 --> c3["39"]
  r3 --> c4["26"] --> c5["35"]
```

### Pseudocode (own notation)
```text
INSERT(H, x)      x.degree = 0; x.p = NIL; x.child = NIL; x.mark = false
                  add x to the root list; if H.min == NIL or x.key < H.min.key: H.min = x
                  H.n += 1
UNION(H1, H2)     concatenate the two root lists; H.min = smaller of H1.min, H2.min
EXTRACT-MIN(H)
  z = H.min
  for each child x of z: add x to the root list, x.p = NIL
  remove z from the root list
  if z was the only node: H.min = NIL
  else: H.min = any remaining root; CONSOLIDATE(H)
  H.n −= 1; return z
CONSOLIDATE(H)
  A[0..D(H.n)] = NIL                      // A[d] = the root of degree d seen so far
  for each root w in the root list:
     x = w; d = x.degree
     while A[d] ≠ NIL:
        y = A[d]; if x.key > y.key: swap x, y
        LINK(y, x)                        // y becomes a child of x, y.mark = false, x.degree += 1
        A[d] = NIL; d = d + 1
     A[d] = x
  rebuild the root list from A and set H.min to its minimum
DECREASE-KEY(H, x, k)                     // requires k ≤ x.key
  x.key = k; y = x.p
  if y ≠ NIL and x.key < y.key: CUT(x, y); CASCADING-CUT(y)
  if x.key < H.min.key: H.min = x
CUT(x, y)          remove x from y's child list, y.degree −= 1, add x to root list, x.mark = false
CASCADING-CUT(y)
  z = y.p
  if z ≠ NIL:
     if y.mark == false: y.mark = true
     else: CUT(y, z); CASCADING-CUT(z)
DELETE(H, x)       DECREASE-KEY(H, x, −∞); EXTRACT-MIN(H)
```

## Amortized analysis
Let $t(H)$ be the number of roots and $m(H)$ the number of marked nodes, $\Phi(H) = t(H) + 2\,m(H) \ge 0$, with $\Phi = 0$ for the empty heap. $D(n)$ denotes an upper bound on the degree of any node in an $n$-node heap.

- **INSERT:** actual $O(1)$; $t$ grows by 1, so $\Delta\Phi = 1$; amortized $O(1)$.
- **MINIMUM:** read `H.min`, $O(1)$, $\Delta\Phi = 0$.
- **UNION:** actual $O(1)$; $\Phi(H) = \Phi(H_1) + \Phi(H_2)$, so $\Delta\Phi = 0$.
- **EXTRACT-MIN:** before consolidation the root list has at most $D(n) + t(H) - 1$ roots. Each link takes $O(1)$ and removes one root, so the actual cost is $O(D(n) + t(H))$. Afterwards at most $D(n) + 1$ roots remain (distinct degrees $0..D(n)$) and no node gets newly marked. Scaling the potential's unit to cover the $O(1)$ per root:
```text
amortized ≤ O(D(n) + t(H)) + [(D(n) + 1) + 2m(H)] − [t(H) + 2m(H)] = O(D(n))
```
- **DECREASE-KEY:** suppose it makes $c$ calls to CASCADING-CUT in total (the last one stops at an unmarked node or a root). Actual cost $O(c)$. There are $c$ new roots ($x$ plus $c - 1$ cascading cuts), each cascading cut except the last unmarks a node, and the last call may mark one node:
```text
ΔΦ ≤ c + 2(−(c − 1) + 1) = 4 − c       ⇒  amortized ≤ O(c) + 4 − c = O(1)
```
  This is why marked nodes are weighted 2: one unit pays for the cut, the other for the new root it creates.
- **DELETE:** $O(1) + O(D(n)) = O(D(n))$.

### The degree bound $D(n) \le \lfloor \log_\varphi n \rfloor$
**Lemma 1.** Let $x$ have degree $k$, with children $y_1, \dots, y_k$ in the order they were linked to $x$. Then $y_1.\text{degree} \ge 0$ and $y_i.\text{degree} \ge i - 2$ for $i \ge 2$. *Why:* when $y_i$ was linked, $x$ already had $y_1, \dots, y_{i-1}$, so both had degree $\ge i-1$ (LINK joins equal degrees). Since then $y_i$ has lost at most one child — a second loss would have cut it from $x$.

**Lemma 2.** Let $s_k$ be the minimum possible size (nodes in the subtree, including the root) of a node of degree $k$. Then $s_0 = 1$, $s_1 = 2$, and by Lemma 1
$$s_k \ge 2 + \sum_{i=2}^{k} s_{i-2}.$$
With $F_{k+2} = 1 + \sum_{i=0}^{k} F_i$ (induction on Fibonacci numbers) this gives $s_k \ge F_{k+2} \ge \varphi^k$, where $\varphi = (1 + \sqrt 5)/2 \approx 1.618$.

**Corollary.** A node of degree $k$ in an $n$-node heap satisfies $n \ge s_k \ge \varphi^k$, so $k \le \log_\varphi n$ and $D(n) = O(\lg n)$. For example $D(1000) \le 14$ and $D(10^6) \le 28$.

## Worked example
Insert 9, 4, 12, 7, 15, 2, 10, 6, 13 (each new root is spliced just right of the current minimum). Root list: `2 13 6 10 15 7 12 9 4`, $t = 9$, $\Phi = 9$.

**EXTRACT-MIN** removes 2 (no children). CONSOLIDATE visits 13, 6, 10, 15, 7, 12, 9, 4:
```text
13           A[0] = 13
6            meets 13 (deg 0) → 6(13), deg 1 → A[1]
10           A[0] = 10
15           meets 10 → 10(15) deg 1, meets 6(13) → 6(13, 10(15)) deg 2 → A[2]
7            A[0] = 7
12           meets 7 → 7(12) deg 1 → A[1]
9            A[0] = 9
4            meets 9 → 4(9) deg 1, meets 7(12) → deg 2, meets 6(…) → deg 3
result: one tree  4(9, 7(12), 6(13, 10(15)))      t = 1, Φ = 1, min = 4
```
8 nodes in one tree of degree 3, and $8 \ge F_5 = 5$ ✓.

**DECREASE-KEY** steps (`*` = marked):
```text
15 → 5 : 5 < parent 10 → cut 5 to root; CASCADING-CUT(10): unmarked → mark
         roots: 4(9, 7(12), 6(13, 10*)), 5                      t = 2, m = 1, Φ = 4
13 → 3 : 3 < parent 6 → cut; CASCADING-CUT(6): unmarked → mark; min = 3
         roots: 3, 5, 4(9, 7(12), 6*(10*))                      t = 3, m = 2, Φ = 7
10 → 1 : 1 < parent 6 → cut (10's mark cleared); CASCADING-CUT(6): marked → cut 6, unmark;
         CASCADING-CUT(4): 4 is a root → stop; min = 1
         roots: 1, 6, 5, 4(9, 7(12)), 3                         t = 5, m = 0, Φ = 5
```
The last operation made $c = 2$ CASCADING-CUT calls; $\Delta\Phi = 5 - 7 = -2 \le 4 - c = 2$ ✓. A final EXTRACT-MIN removes 1 and consolidates to `3  4(9, 7(12))  5(6)` with $\Phi = 3$. All states were reproduced with the repository's Python implementation.

## Complexity
| Operation | Amortised |
|---|---|
| INSERT, MINIMUM, UNION, DECREASE-KEY | O(1) |
| EXTRACT-MIN, DELETE | O(lg n) |

Actual (worst-case) costs of single operations can be large: EXTRACT-MIN can take $\Theta(n)$ after $n$ inserts (all $n$ roots are consolidated), and a cascading cut can climb $\Theta(\lg n)$ levels — the amortized bounds hold for every *sequence* starting from an empty heap. Space $\Theta(n)$, with four pointers, a degree and a mark per node.

**Graph algorithms.** Dijkstra and Prim perform $V$ INSERTs, $V$ EXTRACT-MINs and up to $E$ DECREASE-KEYs: $O(V \cdot 1 + V \lg V + E \cdot 1) = O(E + V \lg V)$, versus $O((V + E)\lg V)$ with a binary heap.

## When to use it
Theoretically optimal graph algorithms; in practice binary/pairing/4-ary heaps are often faster because of constant factors.

Related structures: [pairing heaps](#/pairing_heap) (simpler, excellent in practice), [2-3-4 heaps](#/two_three_four_heap), [binomial heaps](#/binomial_heap) (the eager ancestor), and [MST with mergeable heaps](#/mst_mergeable_heaps).

## In this implementation
An arena-based version of the book's pseudocode. `union` appends the other heap's arena (handles shift by the returned offset); tests check heap-sort order, random decrease-key/delete behaviour against a model, and the Fibonacci degree bound.

## Exam traps
- **Why weight marks by 2?** One unit pays for the cut work, the other for the root the cut creates (which later costs in CONSOLIDATE). With weight 1 the DECREASE-KEY amortized cost is not $O(1)$.
- **A cut clears the cut node's mark**, and roots are never marked by CASCADING-CUT (it stops at a root).
- **LINK also clears the mark** of the node that becomes a child.
- **$D(n)$ uses $\log_\varphi$**, about $1.44 \lg n$, not $\lg n$; trees need not be binomial.
- **INSERT does not consolidate**: after $n$ inserts the root list has $n$ trees.
- **Amortized ≠ worst case:** a single EXTRACT-MIN may cost $\Theta(n)$.
- **Fibonacci heaps do not support fast SEARCH**; DECREASE-KEY needs a handle to the node.

## Practice problems
1. Starting from an empty heap, insert 5, 3, 8, 1 and call EXTRACT-MIN. Assuming CONSOLIDATE visits the roots in the order 3, 8, 5 (after 1 is removed), give the resulting tree and $\Phi$.

   **Solution.** 3 → A[0]. 8 meets 3: 3 < 8, 3(8) of degree 1 → A[1]. 5 → A[0]. Roots 3(8) and 5: degrees differ, done. $t = 2$, $m = 0$, $\Phi = 2$, min = 3.

2. Compute $s_k$ lower bounds for $k = 0..5$ from the recurrence and compare with $F_{k+2}$.

   **Solution.** $s_0 = 1$, $s_1 = 2$, $s_2 \ge 2 + s_0 = 3$, $s_3 \ge 2 + s_0 + s_1 = 5$, $s_4 \ge 2 + 1 + 2 + 3 = 8$, $s_5 \ge 2 + 1 + 2 + 3 + 5 = 13$. These equal $F_2..F_7 = 1, 2, 3, 5, 8, 13$.

3. A DECREASE-KEY causes 6 cuts in total (the cut of $x$ plus 5 cascading cuts) and finally marks one node. What is the change in potential and the amortized cost?

   **Solution.** $c = 6$ CASCADING-CUT calls (5 that cut, 1 that marks). $\Delta t = +6$, $\Delta m = -5 + 1 = -4$ (if $x$ itself was unmarked), $\Delta\Phi = 6 - 8 = -2 \le 4 - c = -2$. Amortized $= O(6) - 2$ units, i.e. $O(1)$ once the potential unit is scaled to the per-cut cost.

4. What is the largest possible degree of a node in a Fibonacci heap with 100 nodes?

   **Solution.** Need $F_{k+2} \le 100$: $F_{11} = 89 \le 100 < F_{12} = 144$, so $k + 2 \le 11$, $k \le 9$ (consistent with $\lfloor \log_\varphi 100 \rfloor = 9$).

5. Explain why the degree bound fails without cascading cuts (cutting only $x$ itself).

   **Solution.** A node's degree drops only when one of its *children* is cut; losing grandchildren leaves its degree unchanged. Without cascading cuts we could build a root of degree $k$ by consolidation and then cut every grandchild by DECREASE-KEYs, leaving a root of degree $k$ whose children are all leaves: $k + 1$ nodes in total. Sizes are then no longer exponential in degree, $D(n)$ can be $n - 1$, and EXTRACT-MIN loses its $O(\lg n)$ amortized bound. Cascading cuts ensure each child loses at most one child, which is exactly what Lemma 1 needs.
