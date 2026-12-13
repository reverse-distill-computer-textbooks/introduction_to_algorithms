# Order-Statistic Trees

## What it is
Chapter 14 shows how to **augment** a data structure. An *order-statistic tree* is a [red-black tree](#/red_black_tree) in which each node `x` also stores `x.size`, the number of nodes in its subtree. That one extra field supports "find the i-th smallest" and "what is the rank of this key?" in O(lg n), instead of the Θ(n) a plain BST needs.

**Definitions.** The **i-th order statistic** of a set of `n` keys is its `i`-th smallest key (`i = 1` is the minimum). The **rank** of `x` is its position in sorted (inorder) order. The sentinel `T.nil` has `size = 0`, so the formula below needs no special cases.

**Learning outcomes.**
* Run OS-SELECT and OS-RANK by hand and prove OS-RANK with a loop invariant.
* Update `size` during insertion, deletion and rotations.
* State the augmentation theorem and use the four-step recipe to design new augmented trees.

## How it works
`x.size = x.left.size + x.right.size + 1`.

* `OS-SELECT(x, i)` — let `r = x.left.size + 1` be `x`'s rank in its own subtree; return `x` if `i = r`, recurse left if `i < r`, otherwise recurse right for rank `i − r`.
* `OS-RANK(T, x)` — start with `r = x.left.size + 1`, then walk up; each time we come from a right child add `parent.left.size + 1`.
* **Maintaining `size`**: insertion/deletion adjust sizes along the root path (O(lg n)); each rotation fixes the two affected nodes in O(1). This is the general recipe (Theorem 14.1): an attribute that depends only on a node and its children can be maintained without changing the asymptotic cost.

```mermaid
flowchart TB
  r["26 (size 20)"] --> a["17 (size 12)"]
  r --> b["41 (size 7)"]
  a --> a1["14 (size 7)"]
  a --> a2["21 (size 4)"]
  note["OS-SELECT(r, 10): rank of 26 is 13 → 10 < 13 → go left; 17 has rank 8, so ask the right child for rank 2"]
```

### Pseudocode

```text
OS-SELECT(x, i)                     // 1 ≤ i ≤ x.size
  r = x.left.size + 1
  if i == r: return x
  if i < r:  return OS-SELECT(x.left, i)
  return OS-SELECT(x.right, i − r)

OS-RANK(T, x)
  r = x.left.size + 1
  y = x
  while y ≠ T.root:
      if y == y.p.right: r = r + y.p.left.size + 1
      y = y.p
  return r

LEFT-ROTATE(T, x) … usual pointer changes, y = old x.right, then:
  y.size = x.size                   // y now roots the same set of nodes
  x.size = x.left.size + x.right.size + 1
```

**Insertion:** on the way down to the new leaf, increment `size` of every node passed; the new node gets `size = 1`. Fix-up recolourings do not change sizes; each of the ≤ 2 rotations is fixed in O(1) as above. **Deletion:** after the node `y` that is physically removed (or moved) is spliced out, walk from `y`'s old position to the root and decrement `size`; the ≤ 3 rotations of the fix-up are fixed in O(1) each.

## Correctness
**OS-SELECT** is correct because exactly `x.left.size` keys of `x`'s subtree are smaller than `x.key`; if `i > r` the wanted key is the `(i − r)`-th smallest of the right subtree.

**OS-RANK loop invariant:** at the start of each iteration, `r` is the rank of `x.key` within the subtree rooted at `y`.
* *Initialization:* `y = x`; the keys of `x`'s subtree smaller than `x.key` are those of `x.left`, so `r = x.left.size + 1`.
* *Maintenance:* moving to `y.p`: if `y` is a left child, nothing in `y.p`'s right part (nor `y.p` itself) precedes `x`; if `y` is a right child, all of `y.p.left` and `y.p` precede `x`, adding `y.p.left.size + 1`.
* *Termination:* `y = T.root`, so `r` is the rank in the whole tree.

Both procedures follow one root–leaf path, so each costs `O(h) = O(lg n)`.

## Augmenting data structures
**The four-step recipe:** (1) choose an underlying structure; (2) decide what extra information to keep; (3) verify it can be maintained by the basic modifying operations; (4) develop the new operations.

**Theorem (augmenting a red-black tree).** If an attribute `f` of each node `x` can be computed from `x`, `x.left`, `x.right` (including `x.left.f` and `x.right.f`) alone, then `f` can be maintained in all nodes during insertion and deletion without changing the `O(lg n)` running time.

*Why:* a change to `f(x)` affects only `x`'s ancestors, an `O(lg n)` path. Insertion changes the tree at one new leaf and performs ≤ 2 rotations; deletion changes one spliced position and performs ≤ 3 rotations; each such change triggers one upward recomputation of `O(lg n)`. `size` qualifies, and so does `max` in [interval trees](#/interval_tree). An attribute like **node depth** does not: one rotation changes the depth of a whole subtree.

## Worked example
Insert `30, 10, 50, 5, 20, 40, 60, 15, 25, 35` into an empty tree. The result (colour, size):

```text
                 30(B,10)
          /                  \
     10(R,5)                50(R,4)
     /     \                /     \
  5(B,1)  20(B,3)      40(B,2)   60(B,1)
          /    \        /
     15(R,1)  25(R,1)  35(R,1)
```
Sorted order: `5 10 15 20 25 30 35 40 50 60`.

**OS-SELECT(root, 7):** at 30, `r = 5 + 1 = 6`, `7 > 6` → right with `i = 1`. At 50, `r = 2 + 1 = 3`, `1 < 3` → left. At 40, `r = 1 + 1 = 2` → left. At 35, `r = 1 = i` → **35**. ✓ (7th key above.)

**OS-RANK(25):** `r = 0 + 1 = 1`. 25 is the right child of 20: `r += 15.size + 1 = 2` → 3. 20 is the right child of 10: `r += 5.size + 1 = 2` → 5. 10 is a left child of the root: no change. Rank **5** ✓.

**Insert 37 (rotations and sizes).** Going down, sizes become 30:11, 50:5, 40:3, 35:2, and 37 is attached as the red right child of the red 35 with a black (nil) uncle. Fix-up case 2 left-rotates at 35: `37.size = 35.size = 2`, `35.size = 0 + 0 + 1 = 1`. Case 3 right-rotates at 40 and recolours: `37.size = 40.size = 3`, `40.size = 0 + 0 + 1 = 1`. Result: `50(R,5)` has children `37(B,3)` (with `35(R,1)`, `40(R,1)`) and `60(B,1)`; every size again equals its subtree count.

## Complexity
SELECT, RANK, INSERT, DELETE: Θ(lg n).

Space: one extra integer per node, Θ(n) total.

## When to use it
Rank/percentile queries on changing data, counting inversions (Exercise 14.1-7), "k-th element" in a sliding window, or finding the Josephus-permutation survivor.

Static data needs no tree: sort once (or use [linear-time selection](#/select_linear_time) for a single query). The same size field powers implicit sequences in [treaps](#/treap).

## In this implementation
`OsTree` is a thin wrapper over the size-augmented `RedBlackTree`; `count_inversions` implements Exercise 14.1-7 and is checked against the merge-sort counter.

Ranks are 1-based; `select(i)` returns nothing for `i` outside `1…n`; `count_le(k)` returns the number of stored keys ≤ `k` by one descent, so it works for keys that are not in the tree.

## Exam traps
* The root's rank is `root.left.size + 1`, not `root.size`.
* When recursing right, subtract `r` (the node *and* its left subtree), not just `x.left.size`.
* In OS-RANK, add only when coming **from a right child**.
* After a rotation, update the lower node (`x`) first, then the new subtree root (`y.size` = old `x.size`).
* Storing ranks directly fails: inserting a new minimum changes all `n` ranks.

## Practice problems
1. In the worked-example tree (before inserting 37), trace OS-SELECT(root, 9).
   **Solution.** At 30, `r = 6`, `9 > 6` → right with `i = 3`. At 50, `r = 2 + 1 = 3 = i` → **50**. Check: the 9th smallest of `5 … 60` is 50.
2. In the same tree, how many keys are ≤ 33? Trace a single descent.
   **Solution.** At 30 (≤ 33): count `5 + 1 = 6`, go right. 50 > 33 → left. 40 > 33 → left. 35 > 33 → left: nil. Answer **6** (keys 5…30).
3. A node `x` with `size = 9` has `x.left.size = 4`, and its right child `y` has `y.left.size = 2`, `y.right.size = 1`. After LEFT-ROTATE(x), give the new sizes of `x` and `y`.
   **Solution.** `y.size` becomes the old `x.size = 9`. `x` keeps its left subtree (4) and gains `y`'s old left subtree (2): `x.size = 4 + 2 + 1 = 7`. Check: `y.size = x.size + y.right.size + 1 = 7 + 1 + 1 = 9` ✓.
4. Why is it fine for OS-RANK to walk *up* the tree while OS-SELECT walks *down*? What do both cost?
   **Solution.** Rank needs the number of keys left of `x` on the whole tree, which accumulates from the left subtrees hanging off the root-to-`x` path; walking up visits exactly that path. Select must discover the path, so it walks down. Both visit one path: `O(h) = O(lg n)`.
5. Design: we also want `SUM-LESS(k)`, the sum of keys smaller than `k`. Which attribute do you add, does the theorem apply, and how does the query work?
   **Solution.** Store `x.sum = x.left.sum + x.right.sum + x.key` (`nil.sum = 0`). It depends only on `x` and its children, so the theorem applies: insert/delete stay `O(lg n)` and each rotation recomputes two sums. Query: descend from the root; at a node with `x.key < k` add `x.left.sum + x.key` and go right, otherwise go left. One path: `O(lg n)`.
