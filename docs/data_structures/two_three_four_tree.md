# 2-3-4 Trees

## What it is
A **2-3-4 tree** is a [B-tree](#/b_tree) with minimum degree `t = 2`: every node holds 1, 2 or 3 keys (so 2, 3 or 4 children) and all leaves are at the same depth. Problem 18-2 uses them to explain B-trees and to show how they relate to [red-black trees](#/red_black_tree): every red-black tree is a 2-3-4 tree in disguise (a black node with its red children is one 2-, 3- or 4-node), and that correspondence is how many textbooks justify the red-black rules.

**Definitions.** A *k-node* has `k − 1` sorted keys `key₁ < … < key_{k−1}` and, if internal, `k` children `c₁ … c_k` such that every key in `cᵢ` lies between `key_{i−1}` and `keyᵢ`. A node with 3 keys is **full**. *Splitting* a full node moves its middle key into the parent and leaves two 2-nodes.

**Learning outcomes.**
* Search and insert (one top-down pass with preemptive splits) by hand.
* Derive the height bounds and the $O(\lg n)$ costs.
* Translate between a 2-3-4 tree and a red-black tree.

## How it works
**Top-down insertion in a single pass.** Walk from the root toward the leaf where the new key belongs. Whenever the node about to be entered is **full** (3 keys), split it first: its middle key moves up into the parent (which is guaranteed to have room, because we split full nodes on the way down) and the other two keys form two separate 1-key nodes. Finally the key goes into a leaf with at most 2 keys. Because splits are made before descending, no upward propagation (and no second pass) is ever needed. The tree grows in height only when the **root** is split.

```mermaid
flowchart TB
  A["parent …"] --> F["full node [a b c]"]
  A2["parent … b …"] --> L["[a]"]
  A2 --> R["[c]"]
  F -. "split: b moves up" .-> A2
```

### Pseudocode

```text
SEARCH(x, k)
  i = smallest index with k ≤ x.keyᵢ (or x.n + 1 if none)
  if i ≤ x.n and k = x.keyᵢ: return (x, i)
  if x is a leaf: return NIL
  return SEARCH(x.cᵢ, k)

SPLIT-CHILD(x, i)              // x not full, y = x.cᵢ full: keys a < b < c
  z = new node with key c (and y's last two children)
  y keeps key a (and its first two children)
  insert b into x at position i, with z as child i + 1

INSERT(T, k)
  if T.root is full:             // the only place the height grows
      s = new empty root with child T.root;  SPLIT-CHILD(s, 1);  T.root = s
  x = T.root
  while x is not a leaf:
      i = child index for k
      if x.cᵢ is full:
          SPLIT-CHILD(x, i)
          if k > x.keyᵢ: i = i + 1     // k belongs right of the promoted key
      x = x.cᵢ
  insert k into the leaf x in sorted position
```

**Deletion** (companion material; same scheme as B-tree deletion with `t = 2`): walk down and make sure every node you enter has at least 2 keys, either by **borrowing** a key through the parent from an adjacent sibling with ≥ 2 keys (a rotation) or by **merging** with a 1-key sibling and pulling the separating parent key down. A key in an internal node is replaced by its predecessor or successor from a leaf. The height shrinks only when the root loses its last key.

## Correctness and height
**Invariant of INSERT:** at every step the current node `x` is not full. It holds initially because a full root is split first, and it is maintained because a full child is split before we enter it — and the split has room in `x` since `x` is not full. So the final leaf has ≤ 2 keys before the insertion. Splits keep keys in order and keep all leaves at the same depth; a root split adds one level above *all* leaves.

**Height bounds** (height $h$ = number of edges from root to a leaf). Fewest keys: all 2-nodes, $2^{h+1} - 1$ keys. Most keys: all 4-nodes, $4^{h+1} - 1$ keys. Hence
$$\log_4(n+1) - 1 \le h \le \lg(n+1) - 1,$$
i.e. between $\lceil\log_4(n+1)\rceil$ and $\lceil\lg(n+1)\rceil$ levels.

**Splits are O(1) amortised** over a sequence of insertions. Use the potential $\Phi = 2\cdot(\#\text{4-nodes}) + (\#\text{3-nodes})$. A split turns a 4-node into two 2-nodes (−2) and adds one key to the parent (at most +1), and the final leaf insertion adds at most +1. So each split lowers $\Phi$ by at least 1, $\Phi \ge 0$ starts at 0, and the total number of splits is at most the number of insertions.

## Red-black correspondence
Map each 2-3-4 node to a black node with 0–2 red children:
* 2-node `[b]` ↔ black `b`;
* 3-node `[a b]` ↔ black `a` with red right child `b` (or black `b` with red left child `a`);
* 4-node `[a b c]` ↔ black `b` with red children `a` and `c`.

Red nodes never have red children (they are always the inner part of one 2-3-4 node), and every root–leaf path passes through exactly one black node per 2-3-4 level, so the black-height equals the number of 2-3-4 levels. A 4-node split corresponds to the red-black **recolouring** case (uncle red); adding a key to a 3-node corresponds to the **rotation** cases.

## Worked example
Insert `5, 12, 18, 3, 9, 25, 30, 15, 1, 20` into an empty tree.
* `5, 12, 18` fill the root: `[5 12 18]`.
* `3`: the root is full → split: root `[12]`, children `[5]`, `[18]`; then 3 goes into `[5]` → `[3 5]`.
* `9` → `[3 5 9]`. `25`, `30` → `[18 25 30]`.
* `15`: descending into `[18 25 30]` (full) → split it: 25 moves up, root `[12 25]`, children `[3 5 9] [18] [30]`; 15 < 25 → into `[18]` → `[15 18]`.
* `1`: descending into `[3 5 9]` (full) → split: 5 moves up, root `[5 12 25]`; 1 goes into `[3]` → `[1 3]`.
* `20`: the root `[5 12 25]` is full → split it: new root `[12]`, children `[5]` and `[25]` (height grows to 2); descend into `[25]` (not full), then into `[15 18]` → `[15 18 20]`.

```text
                    [12]
                 /        \
             [5]            [25]
            /   \          /    \
        [1 3]   [9]  [15 18 20]  [30]
```
Check: inorder `1 3 5 9 12 15 18 20 25 30`; all leaves at depth 2; 10 keys, and $\log_4 11 - 1 \approx 0.73 \le 2 \le \lg 11 - 1 \approx 2.46$. As a red-black tree: blacks 12, 5, 25, 3 (red child 1), 9, 18 (red children 15, 20), 30, with black-height 3 levels. (The sequence was replayed with the implementation.)

## Complexity
`O(lg n)` for search and insert; height between `⌈log₄(n+1)⌉` and `⌈lg(n+1)⌉`. Splits cost `O(1)` each and at most `lg n` happen per insertion; amortised over a sequence of insertions the number of splits is `O(1)` per insertion.

Search examines at most 3 keys per node on one root–leaf path: $O(h) = O(\lg n)$. Insert does $O(1)$ work per level. Deletion is also $O(\lg n)$.

## When to use it
Mainly as a teaching device and as the model of red-black and left-leaning red-black trees; in practice the B-tree with a large branching factor (disk pages) is what is deployed.

## In this implementation
Keys are distinct `i64`s. `validate` checks key counts, ordering, child counts and equal leaf depth. Tests compare the tree with `BTreeSet` on 100 random insertion sequences (including repeated keys) and check logarithmic height for 5 000 sorted insertions.

Only search and insertion are implemented; inserting an existing key returns `false`; `height()` counts edges from the root to a leaf.

## Exam traps
* Split full nodes **on the way down**, including a full root before the descent even if the new key would not have needed it.
* After splitting child `cᵢ`, compare `k` with the promoted key to decide whether to go to `cᵢ` or `cᵢ₊₁`.
* The tree grows at the **root**, never at the leaves; all leaves stay at one depth.
* A 3-node has two valid red-black encodings (red child left or right); a 4-node has one.
* $t = 2$: the minimum number of keys in a non-root node is $t - 1 = 1$, the maximum $2t - 1 = 3$.

## Practice problems
1. Insert `40, 10, 30, 20` into an empty 2-3-4 tree.
   **Solution.** `[10 30 40]` after three insertions. Inserting 20: the root is full → split: root `[30]`, children `[10]` and `[40]`; 20 < 30 → `[10 20]`. Result `[30]( [10 20], [40] )`.
2. What is the largest number of keys in a 2-3-4 tree of height 2 (edges)? The smallest?
   **Solution.** Largest $4^3 - 1 = 63$ ($1 + 4 + 16 = 21$ nodes with 3 keys each). Smallest $2^3 - 1 = 7$ (7 one-key nodes).
3. Convert the worked-example tree's right subtree `[25]([15 18 20], [30])` into red-black form and give its black-height.
   **Solution.** 25 black; 18 black with red children 15 and 20; 30 black. Every path from 25 to a NIL meets two black nodes (25 and 18, or 25 and 30), the same for all paths.
4. In the worked-example final tree, insert 16 and 17. Which splits happen?
   **Solution.** 16: root `[12]` not full; go right to `[25]` (not full); child `[15 18 20]` is full → split: 18 moves up, `[18 25]` with children `[15] [20] [30]`; 16 < 18 → `[15 16]`. 17: path `[12]` → `[18 25]` → `[15 16]`, no full node → `[15 16 17]`. One split in total.
5. Show that a sequence of $m$ insertions into an empty 2-3-4 tree performs at most $m$ splits.
   **Solution.** With $\Phi = 2\cdot\#4\text{-nodes} + \#3\text{-nodes}$: each split decreases $\Phi$ by at least 1, each final leaf insertion increases it by at most 1, $\Phi$ starts at 0 and stays $\ge 0$. So the number of splits ≤ total increase ≤ $m$.
