# Pairing Heaps

## What it is
A **pairing heap** (Fredman, Sedgewick, Sleator & Tarjan, 1986) is a heap-ordered multiway tree with a very simple implementation that is nevertheless one of the fastest priority queues in practice. It serves here as a companion priority-queue alternative to [Fibonacci heaps](#/fibonacci_heap) in Chapter 19/20 (where Problem 19-2 of the 3rd edition instead studies binomial heaps).

**Definitions.** A *mergeable min-priority queue* supports MAKE-HEAP, INSERT, MINIMUM, EXTRACT-MIN, UNION (meld), DECREASE-KEY and DELETE. A pairing heap is a single tree that is **heap-ordered** (every node's key ≤ its children's keys), with no constraint at all on shape or degree. All the structure comes from *how* trees are melded.

**Learning outcomes.**
* Perform MELD, INSERT, EXTRACT-MIN (two-pass pairing) and DECREASE-KEY on a drawn heap.
* Explain why MELD is O(1) and why EXTRACT-MIN can cost Θ(n) once but O(lg n) amortised.
* Compare pairing, binary, binomial and Fibonacci heaps.

## How it works
Each node keeps a first child and a next sibling (left-child right-sibling form, cf. [rooted trees](#/rooted_trees)).
* `MELD(a, b)`: the root with the larger key becomes the **first child** of the other: `O(1)`. So `INSERT` and `UNION` are `O(1)`.
* `EXTRACT-MIN`: remove the root; its children are combined by the **two-pass heuristic**: pair them up left to right (meld each adjacent pair), then meld the results right to left into one tree.
* `DECREASE-KEY(x, k)`: lower the key; if `x` is not the root, **cut** its subtree out of the parent's child list and meld it with the root.

```mermaid
flowchart LR
  r["root min"] --> c1["c1"] & c2["c2"] & c3["c3"] & c4["c4"]
  c1 & c2 --> p1["meld(c1,c2)"]
  c3 & c4 --> p2["meld(c3,c4)"]
  p2 --> m["meld right-to-left"]
  p1 --> m
```
Known bounds: `EXTRACT-MIN` is `O(lg n)` amortised and `INSERT`/`MELD` are `O(1)`; DECREASE-KEY is `O(2^{2√(lg lg n)})` (Pettie) and `Ω(lg lg n)` (Fredman) — not the `O(1)` of Fibonacci heaps, but the constant factors are far smaller.

### Pseudocode

```text
MELD(a, b)                       // roots of two heaps
  if a = NIL: return b;  if b = NIL: return a
  if b.key < a.key: swap a, b    // a has the smaller root
  b.sibling = a.child; a.child = b
  return a

INSERT(H, k):  x = new node(k);  H.root = MELD(H.root, x);  return x
UNION(H1, H2): return MELD(H1.root, H2.root)

EXTRACT-MIN(H)
  r = H.root;  c₁ … c_d = children of r, left to right
  pass 1: t_j = MELD(c_{2j−1}, c_{2j}) for each pair (an odd last child stays alone)
  pass 2: acc = last t;  for the other t's from right to left: acc = MELD(t, acc)
  H.root = acc;  return r

DECREASE-KEY(H, x, k)            // requires k ≤ x.key
  x.key = k
  if x ≠ H.root: unlink x (with its subtree) from its sibling list
                 H.root = MELD(H.root, x)

DELETE(H, x): DECREASE-KEY(H, x, −∞); EXTRACT-MIN(H)
```
To unlink in `O(1)`, each node needs a back pointer: to its parent if it is a first child, otherwise to its left sibling.

## Correctness
Every operation preserves heap order: MELD hangs the larger root below the smaller; a cut subtree is still heap-ordered internally, and DECREASE-KEY only makes its root smaller before melding it with the global root. EXTRACT-MIN removes the minimum, and the children of the old root are exactly the remaining elements, each a heap-ordered tree, so melding them all yields a valid heap whose root is the new minimum.

## Worked example
Insert `1, 8, 4, 6, 3, 7, 5, 2`. Since 1 stays the smallest, each later key becomes the new *first* child of 1, so the root's children are, left to right, `2 5 7 3 6 4 8`.

**EXTRACT-MIN** (returns 1):
* Pass 1 (pairs, left to right): `(2,5) → 2[5]`, `(7,3) → 3[7]`, `(6,4) → 4[6]`, `8` alone.
* Pass 2 (right to left): `acc = 8`; `MELD(4[6], 8) → 4[8, 6]`; `MELD(3[7], 4[…]) → 3[4[8,6], 7]`; `MELD(2[5], 3[…]) → 2[3[…], 5]`.

```text
before:  1                 after:   2
   ┌─┬─┬─┼─┬─┬─┐                   / \
   2 5 7 3 6 4 8                  3   5
                                 / \
                                4   7
                               / \
                              8   6
```
The root went from 7 children to 2: the cost of this EXTRACT-MIN (7 children) was paid for by future operations being cheap.

**DECREASE-KEY(6 → 0)**: 6 is the second child of 4; unlink it and meld `0` with root `2`: `0 < 2`, so 2 becomes 0's first child. MINIMUM is now 0. A further EXTRACT-MIN removes 0, whose only child is 2, and the heap is back to the tree above without 6. These results were checked against the implementation.

## Complexity
Insert, meld: `O(1)`; extract-min: `O(lg n)` amortised; decrease-key: `o(lg n)` amortised.

*Worst case of a single EXTRACT-MIN:* `Θ(n)` — after `n` insertions of increasing keys the root has `n − 1` children. Two-pass pairing roughly halves the root degree each time, which is why the cost amortises.

*Amortised analysis sketch (companion material, original paper):* view the heap as its left-child right-sibling binary tree and let $\Phi = \sum_x \lg s(x)$, where $s(x)$ is the number of nodes in $x$'s binary subtree. A meld changes $s$ only at the two roots, raising $\Phi$ by $O(\lg n)$. In EXTRACT-MIN, a telescoping argument over the pairing pass shows the drop in potential pays for all but $O(\lg n)$ of the $d$ melds. Hence every operation is $O(\lg n)$ amortised; sharper analyses give $O(1)$ for INSERT and MELD.

| operation | binary heap | binomial heap | Fibonacci heap | pairing heap |
|---|---|---|---|---|
| INSERT | O(lg n) | O(1) amort. | O(1) | O(1) |
| EXTRACT-MIN | O(lg n) | O(lg n) | O(lg n) amort. | O(lg n) amort. |
| UNION | Θ(n) | O(lg n) | O(1) | O(1) |
| DECREASE-KEY | O(lg n) | O(lg n) | O(1) amort. | o(lg n) amort. |

Space: `n` nodes with three pointers each, `Θ(n)`.

## When to use it
A practical alternative to [binary heaps](#/heap_priority_queue) in [Dijkstra](#/dijkstra) and [Prim](#/mst_prim), and a frequent choice in functional languages. The exact decrease-key cost remained an open problem for decades.

## In this implementation
Arena nodes with a `prev` pointer (parent for first children, left sibling otherwise) so a node can be cut in `O(1)`; tests check heapsort order, `union`, and 3000 random insert/extract/decrease-key operations against a model.

Handles are arena indices; ties in MELD keep the first argument as the root; `decrease_key` rejects a larger key; `union` copies the other heap's arena and returns the index offset for its handles.

## Exam traps
* In pass 2 the melding goes **right to left**, starting from the last pair; doing both passes left to right loses the amortised bound.
* MELD attaches the loser as the **first** child (front of the list), which is what makes it O(1).
* A single EXTRACT-MIN is Θ(n) in the worst case; only the amortised bound is logarithmic.
* DECREASE-KEY cuts the *whole* subtree of `x`, not just `x`; its descendants stay heap-ordered below it.
* Pairing heaps do not achieve Fibonacci-heap O(1) amortised DECREASE-KEY: it is provably Ω(lg lg n) for them.

## Practice problems
1. Starting from an empty heap, insert `5, 9, 2, 7` and draw the tree.
   **Solution.** 5; then 9 becomes child of 5: `5[9]`. Insert 2: `2 < 5`, so 5 becomes child of 2: `2[5[9]]`. Insert 7: `7 > 2`, so 7 becomes 2's first child: `2[7, 5[9]]`.
2. Continue: perform EXTRACT-MIN.
   **Solution.** Children of 2: `7, 5[9]`. Pass 1 pairs them: `MELD(7, 5[9]) = 5[7, 9]` (7 becomes first child). Pass 2 has one tree. New root 5 with children `7, 9`; returned key 2.
3. Root children are `c₁ … c₈` with keys `4 9 1 6 8 3 7 5`. Which key ends up as the root after EXTRACT-MIN, and what are its children (as subtree roots)?
   **Solution.** Pass 1: `(4,9)→4[9]`, `(1,6)→1[6]`, `(8,3)→3[8]`, `(7,5)→5[7]`. Pass 2: `MELD(3[8], 5[7]) = 3[5[7], 8]`; `MELD(1[6], 3[…]) = 1[3[…], 6]`; `MELD(4[9], 1[…]) = 1[4[9], 3[…], 6]`. Root 1 with children `4, 3, 6`.
4. Give a sequence of `n` operations on which some EXTRACT-MIN takes Θ(n) time, and explain why this does not contradict the O(lg n) amortised bound.
   **Solution.** Insert `0, 1, 2, …, n−2` (0 stays the root and gets `n − 2` children), then EXTRACT-MIN: it performs about `n − 2` melds. The `n − 2` cheap insertions raised the potential (each by O(lg n)) and their real cost was O(1), so the expensive extraction is paid for by stored potential; averaged over the sequence each operation is O(lg n).
5. Why does DELETE(x) cost the same as EXTRACT-MIN asymptotically?
   **Solution.** DELETE = DECREASE-KEY to −∞ (a cut and a meld, O(1) actual work plus its amortised potential change) followed by EXTRACT-MIN (O(lg n) amortised). Total O(lg n) amortised.
