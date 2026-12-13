# AVL Trees

## What it is
The first self-balancing BST (Adelson-Velsky & Landis, 1962). An AVL tree is **height-balanced**: for every node, the heights of its left and right subtrees differ by at most 1. CLRS develops it in Problem 13-3 as an alternative to [red-black trees](#/red_black_tree).

Define the **balance factor** $\text{bf}(x) = h(x.\text{left}) - h(x.\text{right})$, with the height of an empty subtree taken as $-1$ (a single node has height 0). An AVL tree is a [binary search tree](#/binary_search_tree) in which every node has $\text{bf}(x) \in \{-1, 0, +1\}$. Each node stores its height (or just its balance factor, 2 bits).

**Learning outcomes.**
- Prove that an AVL tree with $n$ nodes has height $O(\lg n)$, using the Fibonacci-like recurrence for the sparsest tree.
- Identify the four imbalance cases (LL, LR, RR, RL) and fix each with a single or double rotation.
- Trace insertions and deletions, and explain why insertion needs at most one (single or double) rotation.
- Compare AVL and red-black trees.

## How it works
Store the height in every node. After an insertion or deletion, walk back up and call `BALANCE(x)`:
* if the left subtree is two levels taller, apply a **right rotation** (after a *left* rotation of the left child if that child leans right — the "left-right" double rotation);
* symmetrically for a right-heavy node.

```mermaid
flowchart LR
  A["left-left case"] -->|"right rotate"| B["balanced"]
  C["left-right case"] -->|"left rotate child, right rotate x"| B
```
Part (e) of the problem shows that an AVL tree with `n` nodes has height `≤ 1.4405 lg(n+2)`; the minimum number of nodes for height `h` follows the Fibonacci recurrence `N(h) = N(h−1) + N(h−2) + 1`.

### Pseudocode (own notation)
```text
HEIGHT(x)   = −1 if x == NIL else x.h
UPDATE(x):  x.h = 1 + max(HEIGHT(x.left), HEIGHT(x.right))

BALANCE(x)                                  // children of x are AVL; |bf(x)| ≤ 2
  UPDATE(x)
  if bf(x) == +2:                           // left-heavy
      if bf(x.left) < 0: x.left = ROTATE-LEFT(x.left)      // LR → LL
      return ROTATE-RIGHT(x)                                // LL
  if bf(x) == −2:                           // right-heavy
      if bf(x.right) > 0: x.right = ROTATE-RIGHT(x.right)  // RL → RR
      return ROTATE-LEFT(x)                                 // RR
  return x

AVL-INSERT(x, k)                            // returns the new subtree root
  if x == NIL: return new node(k) with height 0
  if k < x.key: x.left = AVL-INSERT(x.left, k) else x.right = AVL-INSERT(x.right, k)
  return BALANCE(x)

AVL-DELETE(x, k): ordinary BST deletion (two-child case uses the successor),
                  then BALANCE every node on the way back up
```
ROTATE-RIGHT($x$) makes $y = x.\text{left}$ the subtree root, moves $y.\text{right}$ to $x.\text{left}$, makes $x$ the right child of $y$, and updates the heights of $x$ then $y$. Rotations preserve the inorder sequence, so the BST property survives.

### The four cases
Let $z$ be the lowest node with $|\text{bf}| = 2$.

| case | situation | fix |
|---|---|---|
| LL | $\text{bf}(z) = +2$, $\text{bf}(z.\text{left}) \ge 0$ | right-rotate $z$ |
| LR | $\text{bf}(z) = +2$, $\text{bf}(z.\text{left}) = -1$ | left-rotate $z.\text{left}$, then right-rotate $z$ |
| RR | $\text{bf}(z) = -2$, $\text{bf}(z.\text{right}) \le 0$ | left-rotate $z$ |
| RL | $\text{bf}(z) = -2$, $\text{bf}(z.\text{right}) = +1$ | right-rotate $z.\text{right}$, then left-rotate $z$ |

(The child's balance factor can be 0 only after a deletion; then the single rotation is the correct fix.)

## Correctness and height bound
**Height bound.** Let $N(h)$ be the minimum number of nodes in an AVL tree of height $h$. The sparsest such tree has a root, one subtree of height $h-1$ and — to be as small as possible while staying balanced — the other of height $h-2$, both themselves sparsest:
```text
N(0) = 1,  N(1) = 2,  N(h) = N(h−1) + N(h−2) + 1
values: 1, 2, 4, 7, 12, 20, 33, 54, 88, 143, …
claim:  N(h) = F_{h+3} − 1     (F_3 − 1 = 1, F_4 − 1 = 2;
        induction: (F_{h+2} − 1) + (F_{h+1} − 1) + 1 = F_{h+3} − 1)
```
With $F_k > \varphi^k/\sqrt5 - 1$ and $n \ge N(h)$ we get $\varphi^{h+3} < \sqrt5\,(n+2)$, so
$$h < \log_\varphi(n+2) + \log_\varphi\sqrt5 - 3 \approx 1.4404\lg(n+2) - 1.328.$$
(Counting height in levels instead of edges adds 1, giving the familiar $1.4405\lg(n+2) - 0.3277$.) For $n = 10^6$ the largest possible AVL height is 27, against a minimum of 19 for any binary tree.

**Why one rotation suffices for insertion.** Suppose the insertion went into $z$'s left-left subtree and raised it from height $h$ to $h+1$, so $z$'s left subtree now has height $h+2$ against $h$ on the right. After the right rotation the new subtree root has two children of height $h+1$, so the subtree has height $h+2$ — what $z$'s subtree had *before* the insertion. The LR case ends the same way (problem 4). Since $z$'s parent sees no height change, no ancestor is unbalanced: **at most one single or double rotation per insertion**.

**Deletion** can lower a subtree's height even after rebalancing, which may unbalance the parent; rotations can cascade up to the root: $O(\lg n)$ rotations in the worst case, each $O(1)$.

## Worked example
Insert 10, 20, 30, 25, 28, 5, 3, 27 (notation `key(left,right)`):
```text
10, 20   10(., 20)
30       bf(10) = −2, bf(20) = −1 → RR: left-rotate 10            → 20(10, 30)
25       20(10, 30(25, .))                                        balanced
28       bf(30) = +2, bf(25) = −1 → LR: left-rotate 25, right-rotate 30
                                                                  → 20(10, 28(25, 30))
5        20(10(5, .), 28(25, 30))
3        bf(10) = +2, bf(5) = +1 → LL: right-rotate 10            → 20(5(3, 10), 28(25, 30))
27       20(5(3, 10), 28(25(., 27), 30))                          height 3, balanced
```
Delete 5, then 3:
```text
del 5    two children → replaced by successor 10:  20(10(3, .), 28(25(., 27), 30))
del 3    bf(20) = −2 (left height 0, right height 2), bf(28) = +1 → RL:
         right-rotate 28 → 25(., 28(27, 30)); left-rotate 20 → 25(20(10, .), 28(27, 30))
```
Every intermediate tree passes the repository's `validate()` (BST order, stored heights, balance factors).

## Complexity
Search, insert, delete: Θ(lg n) worst case; insertion needs at most one (single or double) rotation, deletion may need Θ(lg n).

Each operation walks one root-to-leaf path ($O(\lg n)$) and does $O(1)$ work per node on the way back up. Space: $\Theta(n)$ plus a height or a 2-bit balance factor per node.

## When to use it
Read-heavy ordered sets/maps — AVL trees are *more rigidly balanced* than red-black trees (height ≈ 1.44 lg n vs 2 lg n), so lookups are faster, while red-black trees do fewer rotations on updates.

| | AVL | red-black |
|---|---|---|
| worst-case height | $\approx 1.44\lg n$ | $2\lg(n+1)$ |
| rotations per insert | $\le 1$ (single or double) | $\le 2$ |
| rotations per delete | $O(\lg n)$ | $\le 3$ |
| extra data per node | height or 2-bit balance | 1 colour bit |

Every AVL tree can be coloured as a red-black tree. [Treaps](#/treap) and [B-trees](#/b_tree) are other ways to keep height logarithmic; AVL trees can be augmented exactly like red-black trees (see [order-statistic trees](#/order_statistic_tree)).

## In this implementation
Pointer-based (`Option<Box<Node>>`) recursive insert/delete returning the new subtree root; `validate()` rechecks ordering, stored heights and the balance factor, and the tests run it under random operations.

The code counts heights in levels (a leaf has height 1, an empty subtree 0), which shifts every height by one compared with the edge convention above but leaves all balance factors identical; inserting a key that is already present changes nothing.

## Exam traps
- **Rebalance at the lowest unbalanced node** after an insertion; rotating higher up is wrong.
- **LR/RL need two rotations**; a single rotation in the zig-zag case just mirrors the imbalance.
- **Update heights bottom-up**: after a rotation recompute the lower node first, then the new root.
- **Insertion: at most one rebalancing; deletion: possibly one per level.**
- **Height convention** (empty = −1 or 0) shifts the index of $N(h)$, not the balance factors.
- **AVL ≠ perfectly balanced**: subtree *sizes* may differ a lot; only *heights* differ by at most 1.

## Practice problems
1. What is the minimum number of nodes in an AVL tree of height 6 (edges)? What is the maximum height of an AVL tree with 100 nodes?

   **Solution.** $N(6) = F_9 - 1 = 34 - 1 = 33$. For 100 nodes: $N(8) = 88 \le 100 < N(9) = 143$, so the maximum height is 8.

2. Insert 1, 2, 3, 4, 5, 6, 7 into an empty AVL tree. Give the final tree and the rotations used.

   **Solution.** 3 → RR at 1: `2(1,3)`. 5 → RR at 3: `2(1,4(3,5))`. 6 → RR at 2 (bf(2) = −2, bf(4) = −1): `4(2(1,3),5(.,6))`. 7 → RR at 5: `4(2(1,3),6(5,7))`. Four single left rotations yield a perfect tree of height 2 — sorted input, which ruins a plain BST, is harmless here.

3. In `20(10, 30(25, 40))`, insert 22. Which case applies and what is the result?

   **Solution.** 22 goes left of 25; `30(25(22,.),40)` itself is fine (bf(30) = +1), but bf(20) = 0 − 2 = −2 with bf(30) = +1 → RL. Right-rotate 30: `25(22, 30(., 40))`; left-rotate 20: `25(20(10, 22), 30(., 40))`.

4. Show that the subtree height is unchanged after the LR fix of an insertion.

   **Solution.** Before the insertion let $z$ have height $h+2$: left child $y$ of height $h+1$ with children $\alpha$ (height $h$) and $w$ (height $h$), right subtree of height $h$. The insertion raised $w$ to height $h+1$, so $w$'s children have heights $h$ and $h-1$ (in some order). After the double rotation $w$ is the root, with children $y$ (over $\alpha$ and one child of $w$) and $z$ (over the other child of $w$ and $z$'s old right subtree); both have height $h+1$, so $w$ has height $h+2$ — exactly $z$'s height before the insertion.

5. Why might AVL deletion need a rotation at every level, while insertion never needs more than one?

   **Solution.** After an insertion the rebalanced subtree regains its *previous* height, so ancestors see no change. A deletion lowers a subtree's height, and rebalancing by rotation can lower it by one more (when the sibling side was the taller one), so the parent may now be unbalanced, and so on up the tree: up to one rotation per level, $O(\lg n)$.
