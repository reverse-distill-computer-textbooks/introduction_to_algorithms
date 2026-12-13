# Representing Rooted Trees

## What it is
A binary tree needs only `left` and `right` pointers, but a general **rooted tree** may have unbounded branching, so storing a child array in every node wastes space. The **left-child, right-sibling** representation uses exactly two pointers per node for any number of children, and the space is `O(n)`.

**Definitions.** A *rooted tree* has one distinguished root; every other node has exactly one parent. The children of a node are *ordered* (first, second, …) in an ordered tree. A *binary tree* distinguishes left from right child even when only one exists. Common linked representations:

| representation | fields per node | children of x | parent of x | space |
|---|---|---|---|---|
| binary | `p, left, right` | O(1) | O(1) | Θ(n) |
| child array, bound k | `p, child[1..k]` | O(k) | O(1) | Θ(nk), mostly NIL |
| left-child, right-sibling | `p, left-child, right-sibling` | O(deg x) | O(1) with `p` | Θ(n) |
| parent array only | `p` | Θ(n) scan | O(1) | Θ(n) |

**Learning outcomes.**
* Convert a general tree to left-child right-sibling (LCRS) form and back.
* Iterate over children, compute degree and subtree height in that form.
* Relate traversals of a general tree to traversals of its LCRS binary tree.

## How it works
Each node `x` stores `x.left-child` (its leftmost child) and `x.right-sibling` (the next child of the same parent). To visit all children, follow `left-child` once and then `right-sibling` repeatedly.

```mermaid
flowchart TB
  r["10"] -->|left-child| a["20"]
  a -->|right-sibling| b["30"]
  b -->|right-sibling| c["40"]
  a -->|left-child| d["50"]
  d -->|right-sibling| e["60"]
  c -->|left-child| f["70"]
```
Exercises 10.4-2…5 develop traversals:
* recursive print of all keys;
* the same with an explicit **stack** (no recursion);
* an **O(1)-extra-space** inorder walk of a binary tree with parent pointers, tracking where we came from (`prev`) to decide whether to go left, right or up.

### Pseudocode

```text
CHILDREN(x)                        // in order, O(deg x)
  c = x.left-child
  while c ≠ NIL: yield c; c = c.right-sibling

ADD-FIRST-CHILD(x, y)              // O(1)
  y.p = x; y.right-sibling = x.left-child; x.left-child = y

HEIGHT(x)                          // edges on the longest downward path
  h = 0
  for each c in CHILDREN(x): h = max(h, 1 + HEIGHT(c))
  return h
```
Appending a child at the *end* needs a walk along the sibling list (`O(deg x)`) unless a last-child pointer is kept.

**The natural correspondence.** Read the LCRS pointers as a binary tree: `left` = first child, `right` = next sibling. This is a bijection between ordered forests and binary trees, and it maps traversals as follows:
* preorder of the general tree = **preorder** of the binary tree;
* postorder of the general tree = **inorder** of the binary tree.

*Why:* in the binary tree, the left subtree of `x` holds exactly `x`'s descendants and the right subtree holds `x`'s later siblings and their descendants. Preorder visits `x`, then its descendants, then later siblings — the general preorder. Inorder visits the descendants, then `x`, then later siblings — the general postorder.

## Worked example
General tree: root 1 with children 2, 3, 4; node 2 has children 5, 6; node 4 has child 7; node 7 has children 8, 9.

| node | left-child | right-sibling |
|---|---|---|
| 1 | 2 | NIL |
| 2 | 5 | 3 |
| 3 | NIL | 4 |
| 4 | 7 | NIL |
| 5 | NIL | 6 |
| 6 | NIL | NIL |
| 7 | 8 | NIL |
| 8 | NIL | 9 |
| 9 | NIL | NIL |

* `CHILDREN(1)`: 2 → (sibling) 3 → 4 → NIL. Degree 3, found in 3 steps.
* `HEIGHT(1)`: leaves 5, 6, 3, 8, 9 have height 0; 2 → 1; 7 → 1; 4 → 2; 1 → max(1+1, 1+0, 1+2) = 3.
* Preorder of the general tree: `1 2 5 6 3 4 7 8 9`; preorder of the binary (LCRS) tree gives the same sequence.
* Postorder of the general tree: `5 6 2 3 8 9 7 4 1`; inorder of the LCRS binary tree gives the same (checked by running both).
* Space: 9 nodes × 2 child pointers = 18 pointers, of which 8 are non-NIL (one per non-root node). A child-array representation sized for degree 3 would use 27 child slots.

## Complexity
Traversals are Θ(n). The constant-space walk trades the stack for extra pointer comparisons but never exceeds 3 visits per node.

Every non-root node is pointed to by exactly one `left-child` or `right-sibling` field, so there are exactly $n - 1$ non-NIL child/sibling pointers and any traversal following them does $\Theta(n)$ work. Finding the `i`-th child costs $O(i)$, the trade-off against child arrays. A recursive traversal uses stack space proportional to the height (with LCRS recursion on siblings it can reach $n$; iterate along siblings instead).

## When to use it
File-system/DOM-like trees with many children, parse trees, and the "first-child/next-sibling" trick in [binomial heaps](#/binomial_heap) and [Fibonacci heaps](#/fibonacci_heap).

The same representation underlies [pairing heaps](#/pairing_heap) (melding adds a first child in O(1)). When only upward queries are needed (e.g. [disjoint-set forests](#/disjoint_set)), the parent pointer alone suffices.

## In this implementation
`RootedTree` is built from child lists; `BinTree` keeps parent pointers for the iterative inorder walk, which is tested against the recursive one on random trees.

`RootedTree` stores keys, `left_child` and `right_sibling` as parallel arrays (no parent array); its `depth(x)` method returns the number of levels in `x`'s subtree (a single node counts as 1).

## Exam traps
* The right-sibling pointer links children of the **same parent**; it never points to a cousin.
* An LCRS tree drawn as a binary tree looks very different from the original: the root never has a right pointer, and "right" means "next sibling", not "larger key".
* General postorder corresponds to binary **inorder** (not binary postorder).
* Height in edges vs. levels differs by one; check which convention a question uses.
* Without a parent pointer, LCRS cannot find a node's parent faster than a search from the root.

## Practice problems
1. Give the LCRS table for the tree with root A, children B, C; B has children D, E, F; C has child G.
   **Solution.** A: lc B, rs NIL. B: lc D, rs C. C: lc G, rs NIL. D: lc NIL, rs E. E: lc NIL, rs F. F: lc NIL, rs NIL. G: lc NIL, rs NIL.
2. For problem 1's tree, write the preorder and postorder of the general tree and verify them against preorder and inorder of the LCRS binary tree.
   **Solution.** General preorder `A B D E F C G`; general postorder `D E F B G C A`. Binary tree: A.left = B; B.left = D, B.right = C; D.right = E; E.right = F; C.left = G. Binary preorder `A B D E F C G` ✓; binary inorder: inorder(B) = inorder(D…) B inorder(C), with inorder(D) = `D E F`, inorder(C) = `G C`, giving `D E F B G C A` ✓.
3. A tree has $n$ nodes and maximum degree $k$. Compare the space of child arrays with LCRS, and the time to visit all children of every node.
   **Solution.** Child arrays: $nk$ child slots, only $n-1$ used; LCRS: $2n$ pointers. Visiting all children of all nodes: child arrays $\Theta(nk)$ (scan every slot), LCRS $\Theta(n)$ (one step per non-root node plus one NIL check per node).
4. How do you compute the number of leaves of a general tree in LCRS form, and in what time?
   **Solution.** A node is a leaf iff `left-child = NIL`; visit every node once (e.g. preorder) and count: $\Theta(n)$. In problem 1's tree the leaves are D, E, F, G: 4.
