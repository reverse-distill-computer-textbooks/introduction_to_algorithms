# Red-Black Trees

## What it is
A **red-black tree** is a binary search tree in which every node carries one extra bit — its colour — chosen so that no root-to-leaf path is more than twice as long as any other. The tree is therefore *approximately balanced* and all dictionary operations take `O(lg n)` worst case.

**Learning outcomes.**
* State the five properties and prove $h \le 2\lg(n+1)$.
* Perform rotations and run RB-INSERT and RB-DELETE with their fix-up cases on a drawn tree.
* Give the loop invariant of RB-INSERT-FIXUP and explain the "extra black" of RB-DELETE-FIXUP.
* Count rotations and running time of each operation.

## How it works
Five properties (Chapter 13):
1. Every node is red or black.
2. The root is black.
3. Every leaf (`NIL`) is black.
4. A red node has two black children.
5. All simple paths from a node to descendant leaves have the same number of black nodes (its **black-height**).

These imply `height ≤ 2 lg(n+1)`.

* **Rotations** (`LEFT-ROTATE`, `RIGHT-ROTATE`) change local pointer structure in O(1) and preserve BST order.
* **RB-INSERT** adds a red leaf and calls `RB-INSERT-FIXUP`: if the uncle is red, recolour (case 1) and move up; otherwise 1–2 rotations finish (cases 2–3).
* **RB-DELETE** splices out a node (as in [BST delete](#/binary_search_tree)) and, if a black node vanished, `RB-DELETE-FIXUP` repairs the "double black" with at most 3 rotations (cases 1–4).

```mermaid
flowchart TB
  subgraph "insert fix-up, uncle red"
    g["grandparent (black)"] --> p["parent (red)"]
    g --> u["uncle (red)"]
    p --> z["z (red)"]
  end
  subgraph "after recolouring"
    g2["grandparent (RED)"] --> p2["parent (black)"]
    g2 --> u2["uncle (black)"]
    p2 --> z2["z (red)"]
  end
```

**Black-height** $bh(x)$ counts the black nodes on any path from $x$ down to a leaf, *not* counting $x$ itself (counting the NIL). All NILs are one shared sentinel `T.nil`.

### Height lemma
**Lemma.** A red-black tree with $n$ internal nodes has height $h \le 2\lg(n+1)$.

*Proof.* (1) By induction on height, the subtree rooted at $x$ contains at least $2^{bh(x)} - 1$ internal nodes: a NIL has $bh = 0$ and $2^0 - 1 = 0$ nodes; each child of $x$ has black-height $bh(x)$ or $bh(x) - 1$, so the subtree has at least $2(2^{bh(x)-1} - 1) + 1 = 2^{bh(x)} - 1$ nodes. (2) By property 4, at least half the nodes on any root-to-leaf path (excluding the root) are black, so $bh(root) \ge h/2$. Hence $n \ge 2^{h/2} - 1$, i.e. $h \le 2\lg(n+1)$. ∎

So SEARCH, MINIMUM, MAXIMUM, SUCCESSOR and PREDECESSOR run in $O(\lg n)$ unchanged from [BSTs](#/binary_search_tree).

### Pseudocode

```text
LEFT-ROTATE(T, x)                     // x.right = y ≠ T.nil
  y = x.right;  x.right = y.left
  if y.left ≠ T.nil: y.left.p = x
  y.p = x.p                           // link x's parent to y
  if x.p = T.nil: T.root = y
  elif x = x.p.left: x.p.left = y else x.p.right = y
  y.left = x;  x.p = y               // RIGHT-ROTATE is symmetric

RB-INSERT(T, z):  BST-insert z as a leaf; z.left = z.right = T.nil; z.color = RED
                  RB-INSERT-FIXUP(T, z)

RB-INSERT-FIXUP(T, z)
  while z.p.color = RED:              // z.p is then not the root, so z.p.p exists
      if z.p = z.p.p.left:
          y = z.p.p.right             // uncle
          if y.color = RED:           // case 1: recolour, move up two levels
              z.p.color = BLACK; y.color = BLACK; z.p.p.color = RED; z = z.p.p
          else
              if z = z.p.right:       // case 2: make z a left child
                  z = z.p; LEFT-ROTATE(T, z)
              z.p.color = BLACK; z.p.p.color = RED      // case 3
              RIGHT-ROTATE(T, z.p.p)
      else (same with left and right exchanged)
  T.root.color = BLACK
```

**Loop invariant** (start of each iteration): (a) `z` is red; (b) if `z.p` is the root, it is black; (c) at most one property is violated — either property 2 (`z` is the red root) or property 4 (`z` and `z.p` are both red). *Initialization:* inserting a red leaf can break only property 2 (empty tree) or 4 (red parent). *Maintenance:* case 1 pushes the red-red problem two levels up while keeping black-heights; cases 2–3 fix it with rotations and the loop ends (case 3 leaves `z.p` black). *Termination:* `z.p` is black, so property 4 holds; the last line fixes property 2.

**Deletion.** RB-DELETE removes node `z` as in a BST, tracking `y` (the node that is removed or moved: `z` itself if it has < 2 children, otherwise its successor, which takes `z`'s place and colour) and `x` (the node that moves into `y`'s old position, possibly `T.nil`, whose `p` is set even if it is the sentinel). If `y`'s original colour was **red**, no property breaks. If it was **black**, every path through `x` lost one black: think of `x` as carrying an **extra black** ("doubly black" or "red-and-black"). If `x` is red-and-black, colour it black and stop. Otherwise RB-DELETE-FIXUP moves the extra black up, with `w` = sibling of `x` (for `x` a left child):

| case | situation | action | effect |
|---|---|---|---|
| 1 | `w` red | colour `w` black, `x.p` red, left-rotate `x.p` | new `w` is black → case 2, 3 or 4 |
| 2 | `w` black, both children black | colour `w` red, `x = x.p` | extra black moves up (loop) |
| 3 | `w` black, `w.left` red, `w.right` black | swap colours of `w` and `w.left`, right-rotate `w` | → case 4 |
| 4 | `w` black, `w.right` red | `w.color = x.p.color`, `x.p` and `w.right` black, left-rotate `x.p`, `x = root` | done |

Only case 2 loops, and case 2 performs no rotation; case 1 followed by case 2 terminates because then `x.p` is red. Hence **at most 3 rotations** per deletion (1 → 3 → 4).

## Worked example
**Insert** `10, 20, 30, 15, 25, 5, 1, 18, 17` into an empty tree.
* 10: becomes the black root. 20: red child, parent black, nothing to fix.
* 30: parent 20 red, uncle (10's left) NIL black, `z` is a right child of a right child → case 3 (mirror): recolour 20 black, 10 red, left-rotate 10. Root 20 with red children 10, 30.
* 15: parent 10 red, uncle 30 red → case 1: 10 and 30 black, 20 red, then the root is recoloured black.
* 25, 5: black parents, nothing to fix.
* 1: parent 5 red, uncle 15 red → case 1: 5, 15 black, 10 red; 10's parent 20 is black → stop.
* 18: parent 15 black, nothing.
* 17: parent 18 red, uncle (15's left) NIL black, `z` is a *left* child of a *right* child → case 2 (mirror): right-rotate 18; now `z` = 18 below 17 → case 3 (mirror): 17 black, 15 red, left-rotate 15.

```text
               20B
            /       \
         10R         30B
        /    \       /
      5B     17B   25R
     /      /   \
    1R    15R   18R
```
Check: every root-to-NIL path meets exactly 2 black internal nodes (e.g. 20→10→5→1→NIL meets 20 and 5; 20→30→25→NIL meets 20 and 30), and no red node has a red child.

**Delete 25** (red leaf): `y = 25` was red, nothing to fix. **Delete 30** (black leaf): `x = NIL` (right child of 20), extra black. Sibling `w = 10` is red → case 1 (mirror): 10 black, 20 red, right-rotate 20; the new sibling is 17 (black) whose *left* child 15 is red → case 4 (mirror): 17 takes 20's colour (red), 20 and 15 become black, right-rotate 20. Done with 2 rotations:

```text
          10B
        /     \
      5B       17R
     /        /   \
    1R      15B    20B
                  /
                18R
```
Black-heights: 10→5→NIL, 10→17→15→NIL and 10→17→20→18→NIL each meet two black nodes. (Both traces were checked against the implementation.)

## Complexity
Search, insert, delete, min, max, successor: Θ(lg n) worst case; insert uses ≤ 2 rotations and delete ≤ 3.

INSERT: $O(\lg n)$ descent; case 1 may repeat $O(\lg n)$ times (recolouring only), then ≤ 2 rotations. DELETE: $O(\lg n)$ splice; case 2 may repeat $O(\lg n)$ times; ≤ 3 rotations. Space: one colour bit per node plus the shared sentinel.

## When to use it
Default ordered map/set in many standard libraries (C++ `std::map`, Java `TreeMap`), the Linux kernel's `rbtree`, and as the base for [order-statistic](#/order_statistic_tree) and [interval](#/interval_tree) trees.

Every red-black tree is a [2-3-4 tree](#/two_three_four_tree) in disguise (merge each black node with its red children). Alternatives: [AVL trees](#/avl_tree) (stricter balance, height ≤ 1.44 lg n), [treaps](#/treap) (expected bounds); extension: [join/split](#/rb_join_split).

## In this implementation
A direct port of the book's pseudocode with the shared sentinel at arena index 0. Each node additionally stores `size` and `max(aux)` and maintains them through rotations/insert/delete, so Chapter 14's augmentations reuse this file. `validate()` checks all red-black properties and the augmentations; tests call it after random operations.

## Exam traps
* New nodes are **red** (inserting black would break property 5 on one path).
* In INSERT-FIXUP the case is decided by the **uncle's** colour; in DELETE-FIXUP by the **sibling** and its children.
* Case 1 of insertion does no rotation and may move up to the root; it is the reason the root is recoloured black at the end.
* In deletion the colour that matters is `y`'s **original** colour, not `z`'s.
* `x` may be the sentinel; the code relies on `T.nil.p` being set during the splice.

## Practice problems
1. What is the largest and smallest possible number of internal nodes in a red-black tree of black-height $k$ (at the root)?
   **Solution.** Smallest: all black, a perfect tree of height $k$: $2^k - 1$ nodes. Largest: alternate black and red levels, height $2k$: $2^{2k} - 1 = 4^k - 1$ nodes.
2. Insert `50, 40, 30` into an empty tree and give the final tree.
   **Solution.** 50 black root; 40 red left child; 30: parent 40 red, uncle NIL black, left child of a left child → case 3: 40 black, 50 red, right-rotate 50. Result: `40B(30R, 50R)`.
3. Continue: insert 20 and then 25.
   **Solution.** 20: parent 30 red, uncle 50 red → case 1: 30, 50 black, 40 red → root recoloured black: `40B(30B(20R), 50B)`. 25: parent 20 red, uncle (30's right) NIL black, 25 is a right child of a left child → case 2: left-rotate 20; case 3: 25 black, 30 red, right-rotate 30: `40B(25B(20R, 30R), 50B)`.
4. Show that LEFT-ROTATE preserves the inorder sequence.
   **Solution.** Before: subtree `x(α, y(β, γ))` has inorder `α x β y γ`. After: `y(x(α, β), γ)` has inorder `α x β y γ`. Nodes outside the subtree are unaffected because `y` is attached exactly where `x` was.
5. Can DELETE-FIXUP run case 1 and then case 2 and continue looping? Explain.
   **Solution.** No. After case 1, `x.p` is red. If case 2 follows, `x` becomes `x.p`, which is red, so the loop condition (`x` black) fails and `x` is coloured black — termination. Hence the case-2 loop only continues when entered without case 1.
