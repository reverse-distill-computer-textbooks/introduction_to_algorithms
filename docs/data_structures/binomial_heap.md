# Binomial Heaps

## What it is
A **binomial heap** is a mergeable priority queue made of **binomial trees**. The binomial tree `B_k` has `2^k` nodes: `B_k` is two copies of `B_{k−1}` with one root made the leftmost child of the other. A heap with `n` nodes contains at most one `B_k` for each bit set in the binary representation of `n`. Binomial heaps appear in the first two editions (Chapter 20/19) and were dropped in the third.

A **mergeable heap** supports MAKE-HEAP, INSERT, MINIMUM, EXTRACT-MIN and UNION; binomial heaps add DECREASE-KEY and DELETE. A binomial heap is a list of binomial trees, each **min-heap-ordered** (a node's key is $\ge$ its parent's key), with at most one tree of each degree, kept in a **root list** sorted by increasing degree.

**Learning outcomes.**
- State and prove the four properties of $B_k$ (size, height, $\binom{k}{i}$ nodes at depth $i$, root degree).
- Explain why an $n$-node heap has at most $\lfloor \lg n \rfloor + 1$ trees and why its structure mirrors $n$ in binary.
- Perform UNION, INSERT, EXTRACT-MIN and DECREASE-KEY by hand.
- Derive the $O(\lg n)$ worst-case and $O(1)$ amortized INSERT bounds.

## How it works
* **UNION** merges the two root lists (sorted by degree) and then walks them like **binary addition**: whenever two trees have the same degree, link them (the one with the larger root becomes the leftmost child of the other) — a "carry".
* **INSERT** = union with a one-node heap. **EXTRACT-MIN** removes the smallest root, reverses its child list (which is a valid root list of binomial trees) and unions it back. **DECREASE-KEY** bubbles the node up by exchanging keys with its parents. **DELETE** = decrease to −∞ and extract.

```mermaid
flowchart LR
  B0["B0"] --> B1["B1: root + B0"]
  B1 --> B2["B2: root + B1"]
  B2 --> B3["B3: root + B2"]
  n13["13 = 1101₂"] --> t["trees B0, B2, B3"]
```

### Properties of binomial trees
For $B_k$:
1. it has $2^k$ nodes;
2. its height is $k$;
3. exactly $\binom{k}{i}$ nodes lie at depth $i$ (hence the name);
4. the root has degree $k$, larger than any other node, and its children from left to right are roots of $B_{k-1}, B_{k-2}, \dots, B_0$.

*Proof sketch (induction on $k$).* $B_0$ is a single node. $B_k$ is two copies of $B_{k-1}$: sizes add ($2\cdot 2^{k-1}$); the linked copy hangs one level lower, so height grows by 1; a node at depth $i$ in $B_k$ is at depth $i$ in the top copy or at depth $i-1$ in the lower copy, giving $\binom{k-1}{i} + \binom{k-1}{i-1} = \binom{k}{i}$ (Pascal); the root gains exactly one child (the root of a $B_{k-1}$) placed leftmost.

**Corollary.** The maximum degree of any node in an $n$-node binomial heap is at most $\lfloor \lg n \rfloor$, and the heap consists of at most $\lfloor \lg n \rfloor + 1$ trees — one $B_k$ per 1-bit of $n$, because $n = \sum 2^k$ over the trees present and binary representations are unique.

### Pseudocode (own notation)
```text
LINK(y, z)                      // y, z roots of B_{k−1}; z.key ≤ y.key
  y.p = z; y.sibling = z.child; z.child = y; z.degree += 1

UNION(H1, H2)
  H = MERGE(root lists of H1, H2)        // one list sorted by degree, like merge sort
  prev = NIL; x = H.head; next = x.sibling
  while next ≠ NIL:
     if x.degree ≠ next.degree                       // case 1: nothing to add here
        or (next.sibling ≠ NIL and next.sibling.degree == x.degree):   // case 2: three equal; move on
        prev = x; x = next
     elif x.key ≤ next.key:                          // case 3: x stays a root
        x.sibling = next.sibling; LINK(next, x)
     else:                                           // case 4: next stays a root
        unlink x from the list (prev.sibling or H.head = next); LINK(x, next); x = next
     next = x.sibling
  return H

EXTRACT-MIN(H)
  find root x with minimum key; remove x from the root list
  H' = heap whose root list is x's children in reversed order
  H = UNION(H, H'); return x

DECREASE-KEY(H, x, k)           // requires k ≤ x.key
  x.key = k
  while x.p ≠ NIL and x.key < x.p.key: exchange keys (and satellite data) of x and x.p; x = x.p
```
Case 2 handles the moment after a carry, when three trees of the same degree are adjacent: the first one is left alone and the last two are linked.

## Worked example
Notation `Bk:root(children…)`, children listed left to right.

Heap $A$ from inserting 12, 7, 25, 15, 28, 33, 41 ($n = 7 = 111_2$):
```text
B0:41   B1:28(33)   B2:7(15(25) 12)
```
Heap $C$ from inserting 9, 21, 14, 30, 5 ($n = 5 = 101_2$):
```text
B0:5   B2:9(14(30) 21)
```
**UNION(A, C)** — like $111_2 + 101_2 = 1100_2$:
```text
merged by degree:  B0:41  B0:5  B1:28(33)  B2:7(…)  B2:9(…)
41, 5  equal degree, next differs → 5 < 41: link → B1:5(41)          (carry)
5, 28  equal degree (B1)           → 5 < 28: link → B2:5(28(33) 41)  (carry)
5, 7, 9  three B2's in a row → case 2: skip 5
7, 9   equal degree                → 7 < 9: link → B3:7(9(14(30) 21) 15(25) 12)
result: B2:5(28(33) 41)   B3:7(9(14(30) 21) 15(25) 12)               n = 12 = 1100₂ ✓
```
**EXTRACT-MIN** returns 5. Its children, reversed, form the heap `B0:41  B1:28(33)`; uniting it with `B3:7(…)` gives
```text
B0:41   B1:28(33)   B3:7(9(14(30) 21) 15(25) 12)                     n = 11 = 1011₂ ✓
```
**DECREASE-KEY(30 → 2)** in that heap: 30 sits at depth 3 (7 → 9 → 14 → 30). Exchange with 14, then 9, then 7: three exchanges, and 2 is the new root of the $B_3$. The number of exchanges is at most the height, $\lfloor \lg n \rfloor$.

These states were reproduced with the repository's Python implementation (root degrees `[2, 3]` after the union, `[0, 1, 3]` after the extraction).

## Complexity
| Operation | Worst case |
|---|---|
| MINIMUM | O(lg n) |
| INSERT, UNION, EXTRACT-MIN, DECREASE-KEY, DELETE | O(lg n) |

(Insert is amortised O(1) by the same argument as the binary counter in [amortized analysis](#/binary_counter).) [Fibonacci heaps](#/fibonacci_heap) improve DECREASE-KEY to amortised O(1).

**Why.** MINIMUM scans $\le \lfloor \lg n \rfloor + 1$ roots (or $O(1)$ if a min pointer is maintained). UNION of heaps with $n_1 + n_2 = n$ nodes merges two lists of $O(\lg n)$ roots and performs $O(\lg n)$ constant-time links. EXTRACT-MIN creates $\le \lfloor \lg n \rfloor$ new roots and calls UNION. DECREASE-KEY climbs at most the height $\lfloor \lg n \rfloor$.

**Amortized INSERT.** Let $\Phi$ = number of trees. Inserting into a heap whose low-order bits are $t$ ones costs $1 + t$ (one new tree, $t$ links) and changes $\Phi$ by $1 - t$, so the amortized cost is $(1 + t) + (1 - t) = 2 = O(1)$. A sequence of $n$ inserts into an empty heap therefore costs $O(n)$, exactly like incrementing a binary counter $n$ times.

Space: $\Theta(n)$; each node stores key, degree, and parent/child/sibling pointers.

## When to use it
Mergeable priority queues where union dominates; also a lovely illustration of how number systems (binary addition) shape data-structure design.

Compared with a [binary heap](#/heap_priority_queue), which needs $\Theta(n)$ to merge two heaps, binomial heaps merge in $O(\lg n)$. Compared with [linked-list mergeable heaps](#/mergeable_heaps_lists), every operation is logarithmic. [Fibonacci heaps](#/fibonacci_heap) are "lazy binomial heaps": they postpone linking until EXTRACT-MIN and allow non-binomial trees after cuts.

## In this implementation
Arena nodes use the left-child / right-sibling representation. `union` appends the other arena and returns the handle offset. Tests assert that the root list always mirrors the binary representation of `n`.

MINIMUM scans the root list (no cached minimum pointer), and DELETE decreases the key to a sentinel smaller than any real key before extracting.

## Exam traps
- **Children are in decreasing degree order**, so EXTRACT-MIN must *reverse* the child list to get a valid (increasing-degree) root list.
- **The carry case with three equal degrees**: link the second and third, not the first two.
- **Ties in LINK**: either root may win when keys are equal; keep it consistent.
- **DECREASE-KEY moves keys, not nodes** in this formulation, so external handles follow the *key* only if satellite data move with it.
- **MINIMUM is $O(\lg n)$, not $O(1)$**, unless a pointer to the minimum root is maintained (then UNION/EXTRACT-MIN must update it).
- **$n = 2^k - 1$ is the worst case** for INSERT: all bits are 1, so a single insert triggers $k$ links.

## Practice problems
1. Which binomial trees make up a heap of 27 nodes? How many nodes does the largest tree have and what is its height?

   **Solution.** $27 = 11011_2 = 16 + 8 + 2 + 1$: trees $B_0, B_1, B_3, B_4$. The largest, $B_4$, has 16 nodes and height 4.

2. How many nodes are at depth 2 in $B_5$? Verify that the depth counts of $B_5$ sum to its size.

   **Solution.** $\binom{5}{2} = 10$. Depth counts $1, 5, 10, 10, 5, 1$ sum to $32 = 2^5$ ✓.

3. A heap has $n = 2^k - 1$ nodes. How many links does one INSERT perform, and how many does the next INSERT perform?

   **Solution.** All $k$ bits are 1, so the new $B_0$ links $k$ times, producing a single $B_k$ ($n = 2^k$). The next INSERT finds no $B_0$ and performs 0 links.

4. Union a heap with roots `B0:4  B1:6(9)` with a heap `B1:2(8)  B2:3(5(7) 10)`. Give the result.

   **Solution.** Merged: B0:4, B1:6(9), B1:2(8), B2:3(…). 4 and 6 differ in degree → move on. 6, 2 equal and next (B2) differs → 2 < 6, link: B2:2(6(9) 8). Now 2 and 3 are equal B2's → 2 < 3, link: B3:2(3(5(7) 10) 6(9) 8). Result `B0:4  B3:2(3(5(7) 10) 6(9) 8)`, $n = 9 = 1001_2$ ✓.

5. Show that building a binomial heap by $n$ successive INSERTs costs $\Theta(n)$ in total, even though one INSERT can cost $\Theta(\lg n)$.

   **Solution.** Each link reduces the number of trees by one and each INSERT adds one tree, so the total number of links over $n$ inserts is at most $n$. Total cost $\le n$ (new nodes) $+\ n$ (links) $= O(n)$, and $\Omega(n)$ is obvious.
