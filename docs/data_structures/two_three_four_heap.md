# 2-3-4 Heaps

## What it is
A **2-3-4 heap** (CLRS Problem 19-1 / 20-1) adapts the balanced height invariants of a [2-3-4 tree](#/two_three_four_tree) to implement a **mergeable priority queue** where **all 6 heap operations** — `minimum`, `insert`, `decrease_key`, `extract_min`, `delete`, and `union` (meld) — run in **$O(\lg n)$ worst-case time**, trading the $O(1)$ amortized `insert`/`decrease_key` of a [Fibonacci heap](#/fibonacci_heap) for strict worst-case logarithmic guarantees in main memory.

**Invariants:** (1) keys only in leaves, all at the same depth $h$; (2) every internal node has 2, 3 or 4 children; (3) every internal node $x$ stores $x.small$, the minimum over its children's $small$ (a leaf's $small$ is its key). There is **no left-to-right order** on keys: the tree is a balanced container whose $small$ fields lead to the minimum.

**Learning outcomes.**
* Explain how the invariants give height $\le \lg n$ and $O(1)$ MINIMUM.
* Perform INSERT (with top-down splitting), EXTRACT-MIN (with borrow/merge) and UNION of different heights.
* Argue the $O(\lg n)$ worst-case bound for each operation.

## How it works
Unlike search trees, keys are not ordered left-to-right across leaves:
* **Leaves only hold elements**; every leaf sits at the exact same depth `height`.
* **Internal nodes have degree $2$, $3$, or $4$** and cache `small`: the minimum key anywhere in that subtree.
* **`minimum` / `extract_min`**: Return `root.small` in $O(1)$, or follow `small` ties down from root to leaf in $O(\lg n)$ and delete that leaf.
* **`insert` / `decrease_key`**: Split full 4-nodes top-down along an insertion path to append a leaf at depth `height`, or update a leaf key and bubble `small` up to the root.
* **`delete`**: Remove the leaf and rebalance underflowing 1-child internal nodes by borrowing from a 3/4-sibling or merging with a 2-sibling upward.
* **`union` (meld)**: If the two heaps have heights $h_1 \ge h_2$, walk down the taller tree splitting any 4-nodes along the path to height $h_2 + 1$, attach the shorter root as a child so all leaves remain at uniform depth, and bubble `small` up.

```mermaid
flowchart TD
  R["Internal node (deg 2..4, small = min subtree)"] --> C1["Subtree h-1"]
  R --> C2["Subtree h-1"]
  R -->|"union(h2) splices at height h2+1"| C3["Meld root (height h2)"]
  C1 --> L1["Leaf (key)"]
  C1 --> L2["Leaf (key)"]
```

### Pseudocode

```text
SPLIT(x)                  // x has 4 children, its parent (if any) has ≤ 3
  y = new internal node with x's last two children; keep the first two in x
  recompute x.small, y.small
  if x is the root: new root with children x, y (height grows by 1)
  else: insert y right after x in x.p's child list; recompute x.p.small

INSERT(H, k)
  leaf ℓ = k
  if H empty: root = ℓ;  if root is a leaf: root = node(root, ℓ); return
  if root has 4 children: SPLIT(root)
  x = root
  while height(x) > 1:
      c = some child of x (here: one of least degree)
      if c has 4 children: SPLIT(c)
      x = c
  append ℓ to x's children; update small from x up to the root

DECREASE-KEY(H, ℓ, k): ℓ.key = k; update small from ℓ.p up to the root

DELETE(H, ℓ)
  remove ℓ from its parent x
  while x is not the root and x has 1 child:
      s = an adjacent sibling of x
      if s has ≥ 3 children: move one child of s to x; break      // borrow
      else: move x's only child to s; remove x; x = x.p          // merge (s now has 3)
  if x is the root and has 1 child: that child becomes the root (height shrinks)
  update small from x up to the root

EXTRACT-MIN(H): ℓ = follow from the root the child whose small equals the node's small,
                down to a leaf; DELETE(H, ℓ); return ℓ.key

UNION(H1, H2)             // assume h1 ≥ h2 (else swap roles)
  if h1 = h2: new root with children root1, root2
  else: from root1, walk down (splitting 4-nodes, root first) to a node x of height h2 + 1;
        append root2 to x; update small from x up
```

## Correctness and height
**Height.** Every internal node has at least 2 children and all leaves are at depth $h$, so $n \ge 2^h$, i.e. $h \le \lg n$. With degree at most 4, $n \le 4^h$, so $h \ge \frac12\lg n$.

**INSERT** keeps all leaves at depth $h$ because the new leaf is attached to a node of height 1. Splitting on the way down guarantees that the node we append to has at most 3 children, and that every split's parent has room (it was split earlier if it was full). A split preserves leaf depths; only splitting the root increases the height, by one, for all leaves at once.

**DELETE** may leave a node with one child. Borrowing gives it a second child from a sibling with $\ge 3$; merging gives its only child to a 2-child sibling (which then has 3) and removes the node, possibly underflowing the parent — the loop repeats upward. Leaf depths never change except when the root is left with a single child and is removed, which shortens every path by one.

**UNION** attaches a tree of height $h_2$ to a node of height $h_2 + 1$, so the new leaves sit at the same depth as the old ones.

**small** is recomputed on exactly the nodes whose subtrees changed, which lie on one root-to-node path (plus $O(1)$ siblings touched by splits, borrows and merges).

## Worked example
Insert `8, 3, 6, 1, 9, 4, 7` (each child list written left to right; `[h, small]` for internal nodes):
* `8`: a single leaf is the root. `3`: root becomes `[1, 3](8, 3)`. `6`, `1`: appended → `[1, 1](8, 3, 6, 1)`, a 4-node.
* `9`: the root is a 4-node → split into `[1,3](8,3)` and `[1,1](6,1)` under a new root `[2,1]`. Descend to the child of least degree (the first) and append 9: `[1,3](8,3,9)`.
* `4`: both children have degree 3 and 2; the second has fewer → `[1,1](6,1,4)`. `7`: both now have degree 3; the first is chosen → `[1,3](8,3,9,7)`.

```text
                 [2, small 1]
               /              \
   [1, small 3]                [1, small 1]
   8   3   9   7               6   1   4
```
* **MINIMUM** = root.small = 1 in $O(1)$.
* **EXTRACT-MIN**: the root's small 1 matches the right child; there, leaf 1. Remove it; the node keeps 2 children (6, 4), no rebalancing; small becomes 4, root small becomes min(3, 4) = 3.
* **DECREASE-KEY(9 → 2)**: change the leaf, then update small along its path: left node small 2, root small 2.
* **UNION** with a heap `[1,0](5, 0)` of height 1: our height is 2 = 1 + 1, so the other root becomes the third child of our root; root small = 0. All leaves remain at depth 2. (Each step was checked with the implementation's invariant checker.)

## Complexity
* **`minimum`**: $O(1)$ (or $O(\lg n)$ to locate the minimum handle).
* **`insert`, `decrease_key`, `extract_min`, `delete`, `union`**: $O(\lg n)$ **worst-case** time, improving on [binomial heap](#/binomial_heap) `union`/`extract_min` when handle deletions and melds are mixed.

Each operation walks one root–leaf path of length $h \le \lg n$ doing $O(1)$ work per level (a split, borrow or merge touches at most 4 + 4 children). UNION costs $O(h_1 - h_2 + 1)$ for the walk plus $O(h_1)$ to update small, so $O(\lg n)$ with $n$ the total size. Space $\Theta(n)$: $n$ leaves and fewer than $n$ internal nodes.

## When to use it
When a system needs worst-case $O(\lg n)$ latency per call — including `union` and arbitrary handle `decrease_key`/`delete` — without amortized spikes.

## In this implementation
`TwoThreeFourHeap` uses an arena of opaque leaf handles so node splits and merges never invalidate caller handles, verified with full tree-invariant checks (`degree in 2..=4`, uniform leaf depth, exact `small`) over 2,000 randomized operations against a `BTreeMap` oracle plus multi-height `union` tests.

INSERT descends to a child of least degree; UNION walks down the leftmost children of the taller heap; DELETE borrows from or merges with the left sibling when there is one, otherwise the right.

## Exam traps
* Keys live **only in leaves**; internal nodes hold only `small` (no search keys), so you cannot search for an arbitrary key — you need a handle.
* MINIMUM is $O(1)$ but EXTRACT-MIN must walk down to the leaf, then repair upward.
* Splits happen **before** descending (top-down), so a split never cascades upward.
* UNION attaches the shorter root at height $h_2 + 1$ of the taller tree, **not** at the root (unless $h_1 = h_2 + 1$).
* After DECREASE-KEY only the `small` fields change; no restructuring is needed.

## Practice problems
1. What are the minimum and maximum heights of a 2-3-4 heap with 64 elements?
   **Solution.** $h \le \lg 64 = 6$ (all internal nodes binary) and $4^h \ge 64$ gives $h \ge 3$. So $3 \le h \le 6$.
2. In the worked example (before EXTRACT-MIN), insert 5. Where does it go?
   **Solution.** The root has degree 2, not full. Its children have degree 4 (left) and 3 (right). The descent picks the least-degree child, the right one, which is not full, and appends 5 there: `[1,1](6,1,4,5)`. Smalls unchanged (root 1).
3. A height-1 node with children `(8, 3)` loses leaf 3 by DELETE; its only sibling is `(6, 1, 4)`. What happens?
   **Solution.** The node has one child (8): borrow from the 3-child sibling, which gives up a child adjacent to it, leaving degrees 2 and 2. Smalls are recomputed for both nodes and their ancestors.
4. Heaps of heights 5 and 2 are melded. At which height is the shorter root attached, and how many levels are walked?
   **Solution.** At a node of height 3 in the taller heap; the walk passes the nodes of heights 5, 4, 3 (splitting 4-nodes on the way), i.e. $h_1 - h_2 = 3$ levels, plus updating small back up to the root.
