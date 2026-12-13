# Binary Search Trees

## What it is
A **binary search tree (BST)** keeps keys in a binary tree satisfying the *BST property*: for every node `x`, keys in its left subtree are `≤ x.key` and keys in its right subtree are `≥ x.key`. Most operations take time proportional to the tree's **height** `h`.

Each node stores `key`, `left`, `right` and `p` (parent); the root is the only node with `p = NIL`. The **height** of a node is the number of edges on the longest downward path to a leaf; the height of the tree is the height of the root (−1 for the empty tree, 0 for a single node). A BST supports every **dynamic-set** operation: SEARCH, MINIMUM, MAXIMUM, PREDECESSOR, SUCCESSOR, INSERT, DELETE.

**Learning outcomes.**
- Write and trace SEARCH, MINIMUM, SUCCESSOR, INSERT, TRANSPLANT and DELETE, including all three deletion cases.
- Prove that an inorder walk prints the keys in sorted order and runs in $\Theta(n)$.
- Explain why every operation is $O(h)$ and why $h$ ranges from $\lfloor \lg n \rfloor$ to $n-1$.
- Recognise where balanced trees and augmentation build on the plain BST.

## How it works
* **Inorder walk** prints keys in sorted order in Θ(n).
* **Search / minimum / maximum** follow left or right pointers — O(h).
* **Successor** is the minimum of the right subtree, or the lowest ancestor whose left subtree contains `x`.
* **Insert** walks down like a search and attaches the new leaf.
* **Delete(z)** has three cases: no left child (replace `z` with its right child), no right child (replace with left child), or two children (replace `z` with its successor `y`, first moving `y` out of the way). The helper `TRANSPLANT(u, v)` replaces the subtree rooted at `u` by the one at `v`.

```mermaid
flowchart TB
  n15["15"] --> n6["6"]
  n15 --> n18["18"]
  n6 --> n3["3"]
  n6 --> n7["7"]
  n3 --> n2["2"]
  n3 --> n4["4"]
  n7 --> n13["13"]
  n13 --> n9["9"]
  n18 --> n17["17"]
  n18 --> n20["20"]
```

### Pseudocode (own notation)
```text
INORDER(x)                         SEARCH(x, k)          // iterative
  if x ≠ NIL:                        while x ≠ NIL and k ≠ x.key:
     INORDER(x.left)                     x = (k < x.key) ? x.left : x.right
     print x.key                     return x
     INORDER(x.right)
                                   MINIMUM(x): while x.left ≠ NIL: x = x.left; return x
SUCCESSOR(x)
  if x.right ≠ NIL: return MINIMUM(x.right)
  y = x.p
  while y ≠ NIL and x == y.right:  // climb while we are a right child
     x = y; y = y.p
  return y

INSERT(T, z)                       TRANSPLANT(T, u, v)   // v replaces subtree u
  y = NIL; x = T.root                if u.p == NIL: T.root = v
  while x ≠ NIL:                     elif u == u.p.left: u.p.left = v
     y = x                           else: u.p.right = v
     x = (z.key < x.key) ? x.left : x.right
  z.p = y                            if v ≠ NIL: v.p = u.p
  if y == NIL: T.root = z
  elif z.key < y.key: y.left = z
  else: y.right = z

DELETE(T, z)
  if z.left == NIL:  TRANSPLANT(T, z, z.right)          // case 1 (also leaf)
  elif z.right == NIL: TRANSPLANT(T, z, z.left)         // case 2
  else:
     y = MINIMUM(z.right)                               // successor, has no left child
     if y.p ≠ z:                                        // case 3b: detach y first
        TRANSPLANT(T, y, y.right)
        y.right = z.right; y.right.p = y
     TRANSPLANT(T, z, y)                                // case 3a/3b: y takes z's place
     y.left = z.left; y.left.p = y
```
PREDECESSOR and MAXIMUM are the mirror images (swap left/right).

## Correctness
**Inorder walk is sorted.** By induction on subtree size: the left subtree's keys (all $\le x.\text{key}$) are printed in sorted order, then $x.\text{key}$, then the right subtree's keys (all $\ge x.\text{key}$) in sorted order — the concatenation is sorted.

**Inorder walk is $\Theta(n)$.** It visits each node once, so $\Omega(n)$. For the upper bound let $T(n)$ be the time on an $n$-node subtree whose left part has $k$ nodes: $T(0) = c$ and $T(n) \le T(k) + T(n-k-1) + d$. Guess $T(n) \le (c+d)n + c$:
```text
T(n) ≤ (c+d)k + c + (c+d)(n−k−1) + c + d = (c+d)n − (c+d) + 2c + d = (c+d)n + c  ✓
```

**Successor.** If $x$ has a right subtree, the keys just above $x$ in sorted order live there, and the smallest of them is its minimum. Otherwise every node of $x$'s subtree is $\le x$; climbing, while $x$ is a right child, we only meet ancestors smaller than $x$. The first ancestor $y$ reached from its *left* subtree is larger than everything in that subtree (which contains $x$) and is the smallest such ancestor — so it is the successor. If no such $y$ exists, $x$ is the maximum.

**Delete.** In cases 1–2, $z$'s only subtree moves up one level; its keys were on the correct side of every ancestor of $z$, so the BST property holds. In case 3 the successor $y$ is the smallest key of $z$'s right subtree: it is larger than everything in $z.\text{left}$ and smaller than everything else in $z.\text{right}$, so it may sit in $z$'s position. $y$ has no left child (it is a minimum), so detaching it is a case-1 removal.

## Worked example
Insert 50, 30, 70, 20, 40, 60, 80, 35, 45, 33, 34 (notation `key(left,right)`, `.` = NIL):
```text
50(30(20, 40(35(33(., 34), .), 45)), 70(60, 80))         height 5 (50→30→40→35→33→34)
```
Queries:
- SUCCESSOR(45): no right child; 45 is the right child of 40, 40 the right child of 30, 30 the *left* child of 50 → **50**.
- SUCCESSOR(30): right subtree rooted at 40, its minimum is **33**.
- PREDECESSOR(60): no left child; 60 is the left child of 70, 70 the right child of 50 → **50**.

Deletions:
```text
DELETE 30 (two children, successor y = 33, y.p = 35 ≠ z → case 3b)
   TRANSPLANT(33, 34):   35.left = 34
   33.right = 40; TRANSPLANT(30, 33); 33.left = 20
   → 50(33(20, 40(35(34, .), 45)), 70(60, 80))
DELETE 70 (two children, successor 80 is 70's right child → case 3a)
   → 50(33(20, 40(35(34, .), 45)), 80(60, .))
DELETE 20 (leaf: case 1 with z.right = NIL)
   → 50(33(., 40(35(34, .), 45)), 80(60, .))
DELETE 50 (root, successor 60 = leaf child of 80 → case 3b)
   → 60(33(., 40(35(34, .), 45)), 80)
```
After each step the inorder sequence is still sorted (final: 33 34 35 40 45 60 80); the trace was replayed with the repository's Python BST.

## Complexity
All dictionary operations are O(h): Θ(lg n) for a balanced tree, Θ(n) in the worst case (keys inserted in sorted order). [Randomly built trees](#/randomly_built_bst) have expected height O(lg n); [red-black trees](#/red_black_tree), [AVL trees](#/avl_tree), [treaps](#/treap) and [B-trees](#/b_tree) guarantee it.

- Every operation follows one root-to-leaf path (SUCCESSOR goes down *or* up, DELETE calls MINIMUM once), hence $O(h)$.
- A binary tree of height $h$ has at most $2^{h+1} - 1$ nodes, so $h \ge \lfloor \lg n \rfloor$; a chain gives $h = n - 1$.
- **Tree sort** (insert all, then inorder walk) costs $\Theta(n \lg n)$ for balanced shapes but $\Theta(n^2)$ for sorted input: $\sum_{i=0}^{n-1} i = n(n-1)/2$ comparisons.
- Walking the whole tree with MINIMUM followed by $n-1$ SUCCESSOR calls takes $\Theta(n)$ total: every edge is traversed at most twice.
- Space: $\Theta(n)$ (three pointers per node).

## When to use it
Ordered dictionaries needing min/max/successor queries and range scans, as the base for balanced trees and augmented structures such as [order-statistic trees](#/order_statistic_tree).

Related pages: [counting BST shapes](#/binary_tree_counting), [duplicate keys](#/equal_keys_bst), [interval trees](#/interval_tree), [radix trees](#/radix_tree) for string keys.

## In this implementation
An arena (`Vec<Node>`) with parent indices avoids `unsafe`; deleted nodes are unlinked but stay in the arena. A randomized test checks every operation against `BTreeSet`.

INSERT sends keys equal to a node's key to the right (as in the pseudocode above), and the key listing iterates MINIMUM + SUCCESSOR instead of recursion, so degenerate trees do not overflow the call stack.

## Exam traps
- **Case 3 uses the successor, which has no left child** — it may have a right child, which must be re-attached to the successor's old parent (case 3b).
- **TRANSPLANT does not update `v.left`/`v.right`**; the caller must do it.
- **Heap property ≠ BST property.** A min-heap cannot print keys in sorted order in $O(n)$ (that would beat the $\Omega(n \lg n)$ sorting bound); a BST can.
- **Height counts edges.** A single node has height 0.
- **"BST operations are $O(\lg n)$" is false** for a plain BST — they are $O(h)$, and $h$ can be $n-1$.
- **Deletion is not commutative:** deleting $x$ then $y$ may give a different shape than $y$ then $x$ (only the key set is the same).

## Practice problems
1. Insert 10, 5, 15, 3, 7, 12, 18, 6 into an empty BST. Give the preorder and postorder sequences and the height.

   **Solution.** Tree `10(5(3, 7(6, .)), 15(12, 18))`. Preorder: 10 5 3 7 6 15 12 18. Postorder: 3 6 7 5 12 18 15 10. Height 3 (10 → 5 → 7 → 6).

2. In the tree of problem 1, delete 5 and then 10. Show each result.

   **Solution.** 5 has two children; its successor is 6 (minimum of `7(6,.)`), whose parent 7 ≠ 5: replace 6 by its right child NIL, set `6.right = 7`, put 6 in 5's place with `6.left = 3` → `10(6(3, 7), 15(12, 18))`. Then 10 has two children; successor 12 is a leaf with parent 15: detach it, `12.right = 15`, `12.left = 6` → `12(6(3, 7), 15(., 18))`.

3. Can the search path for key 50 visit keys 20, 70, 30, 65, 40, 50 in that order?

   **Solution.** Track the allowed interval: after 20 (go right) keys > 20; after 70 (go left) keys in (20, 70); after 30 (right) (30, 70); 65 lies in the interval, go left → (30, 65); 40 in it, go right → (40, 65); 50 in it ✓. Yes.

4. Show that if a node has two children, its successor has no left child and its predecessor has no right child.

   **Solution.** The successor is MINIMUM(x.right); a node with a left child is not a minimum because its left child is smaller and lies in the same subtree. Symmetrically the predecessor is MAXIMUM(x.left), which has no right child.

5. Give an insertion order of keys 1..7 that produces a tree of height 2 and one that produces height 6. How many comparisons does each order cost in total?

   **Solution.** 4, 2, 6, 1, 3, 5, 7 gives the perfect tree (height 2): depths 0,1,1,2,2,2,2, so $0+1+1+2+2+2+2 = 10$ comparisons with existing nodes. 1, 2, …, 7 gives a chain (height 6): $0+1+\dots+6 = 21$ comparisons.
