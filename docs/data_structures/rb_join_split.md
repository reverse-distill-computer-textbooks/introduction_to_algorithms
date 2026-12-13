# Persistent Red-Black Trees: JOIN and SPLIT

## What it is
Two problems of Chapter 13 extend [red-black trees](#/red_black_tree):
* **Problem 13-1 (persistent dynamic sets):** keep *all* past versions of a set available. Instead of copying the tree on each update, copy only the nodes on the root-to-change path — `O(lg n)` new nodes — and share everything else.
* **Problem 13-2 (join operation):** `RB-JOIN(T₁, x, T₂)` takes two red-black trees with `keys(T₁) < x.key < keys(T₂)` and returns one red-black tree of all the keys in `O(lg n)` time; `SPLIT` is its inverse.

**Definitions.** In this page `bh(T)` is the number of black nodes on any path from the root of `T` down to a NIL, counting the root and not the NIL (an empty tree has `bh = 0`; for a black root this equals the book's black-height). `SPLIT(T, k)` returns `(T_<, found, T_>)`: red-black trees of the keys smaller and larger than `k`, and whether `k` was present. A data structure is **persistent** if every update returns a new version and all old versions remain valid and queryable.

**Learning outcomes.**
* Run JOIN by hand, including the red-red repair on the spine.
* Explain why JOIN costs $O(|bh(T_1) - bh(T_2)| + 1)$ and why SPLIT's joins telescope to $O(\lg n)$.
* Explain path copying and why it gives persistence in $O(\lg n)$ time and space per update.

## How it works
Store **black-heights** `bh` in the nodes (this is the extra attribute of Problem 13-2).
* **JOIN:** if the black-heights are equal, make `x` the root. Otherwise (say `bh(T₁) > bh(T₂)`), descend the **right spine of `T₁`** to a *black* node `y` with `bh(y) = bh(T₂)`, replace `y` by a **red** node with children `y` and `T₂`, and key `x`. A red-red violation can appear along the spine and is repaired by the standard rotation `black(l, k, red(a, q, red(b, r, c))) → red(black(l, k, a), q, black(b, r, c))`; the descent costs `O(|bh(T₁) − bh(T₂)|)`.
* **SPLIT(T, k):** walk down to `k`; every subtree hanging off the search path is joined back with the path's keys: left parts accumulate into `T_<`, right parts into `T_>`. The costs telescope to `O(lg n)` (black-height differences along the path add up to at most the height).
* **Persistence:** all nodes are immutable and reference-counted (`Rc`); an update returns a new root while the old one remains valid.
* Insert/delete come for free: `insert = split + join`, `delete = split + join2`.

```mermaid
flowchart LR
  T1["T1 (taller)"] -->|"descend right spine to bh = bh(T2)"| Y["black node y"]
  Y --> N["new red node x: (y, x, T2)"]
  N --> F["fix red-red by one rotation going up"]
```

### Pseudocode

```text
JOIN(L, k, R)                   // keys(L) < k < keys(R); returns a red-black tree
  blacken the roots of L and R
  if bh(L) > bh(R): T = JOIN-RIGHT(L, k, R)
  elif bh(R) > bh(L): T = JOIN-LEFT(L, k, R)      // mirror image
  else: T = red node (L, k, R)
  blacken the root of T; return T

JOIN-RIGHT(L, k, R)             // bh(L) ≥ bh(R)
  if L is black and bh(L) = bh(R): return red node (L, k, R)
  N = JOIN-RIGHT(L.right, k, R)                // descend the right spine
  if L is black and N is red and N.right is red:   // red-red below a black node
      return red node( black(L.left, L.key, N.left), N.key,
                       black(N.right.left, N.right.key, N.right.right) )
  return node(L.colour, L.left, L.key, N)       // copy L with its new right child

SPLIT(T, k)
  if T = NIL: return (NIL, false, NIL)
  if k < T.key: (A, f, B) = SPLIT(T.left, k);  return (A, f, JOIN(B, T.key, T.right))
  if k > T.key: (A, f, B) = SPLIT(T.right, k); return (JOIN(T.left, T.key, A), f, B)
  return (T.left, true, T.right)               // with roots blackened

JOIN2(A, B): m = max(A); (A', _, _) = SPLIT(A, m); return JOIN(A', m, B)
```

## Correctness
**JOIN.** The red node `x` inserted at `y` has two subtrees of equal black-height `bh(R)`, so the black-height of every ancestor is unchanged: property 5 holds everywhere. BST order holds because `x` sits after every key of `y`'s subtree (all in `L`) and before every key of `R`, and the spine above consists of keys smaller than `x`. The only possible violation is a red node with a red child. The repair rotation turns `black – red – red` into `red` with two black children: black-heights stay equal, and the violation (if any) moves two levels up, where the next spine node repeats the test. At the top, blackening a red root raises the black-height by one and fixes the last possible violation.

**SPLIT.** By induction: the recursive call splits the subtree on the search side; the key at the current node and its other subtree lie entirely on one side of `k`, so joining them with the matching half is valid.

**Persistence (path copying).** No node is ever modified: JOIN-RIGHT returns a *new* node for every spine node it passes, and SPLIT builds new nodes only through JOIN. All untouched subtrees are shared by the old and new versions, so the old root still describes the old set.

## Worked example
**JOIN without repair.** `T₁` = the tree that the implementation builds from keys `1…10` (`bh = 3`), `x = 15`, `T₂ = {20}` (`bh = 1`):

```text
          4B                                 4B
       /      \                           /      \
     2B        8B                       2B        8B
    /  \     /    \        JOIN        /  \     /    \
   1B  3B  6R      9B      ───►       1B  3B  6R      15R
          / \        \                       / \     /   \
         5B 7B       10R                    5B 7B   9B    20B
                                                      \
                                                      10R
```
The right spine is `4 (bh 3) → 8 (bh 2) → 9 (bh 1)`; 9 matches `bh(T₂) = 1`, so a red 15 replaces it with children `9` and `20`. Its parent 8 is black: done. Black-height still 3.

**JOIN with repair.** `T₁` = keys `1…7`: root `2B` with left `1B` and right `4R`, whose children are `3B` and `6B(5R, 7R)`; `bh = 2`. Join with `x = 15`, `T₂ = {20}`. The spine is `2B (bh 2) → 4R → 6B (bh 1)`; a red 15 replaces 6 with children `6` and `20`. Now `4R` has red right child `15R` under black `2`: rotate to `red(black(1, 2, 3), 4, black(6, 15, 20))`. The new root 4 is red; blacken it. Result: `4B` with children `2B(1B, 3B)` and `15B(6B(5R,7R), 20B)`, black-height 3. All properties hold (checked with the implementation's `validate`).

**SPLIT** the 10-key tree above at 6: the path is `4 → 8 → 6`. At 6 we get `(5, found, 7)`. Back at 8 (we went left): right part `= JOIN(7, 8, 9[10])`. Back at 4 (we went right): left part `= JOIN(2[1,3], 4, 5)`. Results `{1,2,3,4,5}` and `{7,8,9,10}`, both valid with `bh = 2`.

## Complexity
JOIN `O(lg n)`, SPLIT `O(lg n)`; persistent insert/delete `O(lg n)` time and extra space.

*JOIN* recurses once per spine level until black-height `bh(R)` is reached; black-heights drop by one at least every two levels (no two reds in a row), so the depth is $O(bh(L) - bh(R) + 1)$, and each level does $O(1)$ work.

*SPLIT* performs one JOIN per node on the search path. On each side the joined subtrees have black-heights growing up the path, and joining a subtree of black-height $h_i$ to the accumulated tree (black-height about $h_{i-1}$) costs $O(h_i - h_{i-1} + 1)$, which telescopes to $O(\text{height}) = O(\lg n)$.

*Space:* path copying allocates $O(1)$ nodes per recursion level, so $O(\lg n)$ new nodes per update; old versions cost nothing extra.

## When to use it
Ordered-set libraries with *union/intersection/difference* (join-based algorithms of Blelloch et al.), functional programming (persistent maps), undo histories and database snapshots. See also [treaps](#/treap) and [AVL trees](#/avl_tree), which also support join/split.

## In this implementation
A functional red-black tree (`Rc<Node>`) following the join-based approach; tests validate the red-black invariants after every operation, check split/join round trips, joins of wildly different heights, and that previous versions are unchanged.

The Python mirror uses frozen dataclasses with a stored `bh` per node; JOIN blackens both input roots first and the result's root last; `join2` uses the maximum of the left tree as the middle key.

## Exam traps
* JOIN needs **all** keys of `T₁` smaller than `x` and all of `T₂` larger; it is not a merge of interleaved sets (that needs union, built from many splits and joins).
* Descend the spine of the **taller** tree (by black-height, not by height) and stop at a **black** node of matching black-height.
* The new node is **red**, so black-heights above it are unchanged; only a red-red violation can appear.
* JOIN's cost depends on the black-height *difference*, which is why SPLIT's many joins still total $O(\lg n)$.

## Practice problems
1. `bh(T₁) = 5`, `bh(T₂) = 2`. At most how many spine nodes does JOIN-RIGHT visit before inserting the new red node?
   **Solution.** It must go down until black-height 2; black-height drops by 1 at every black node and at most every second spine node is red, so at most about $2(5-2) + 1 = 7$ nodes. Cost $O(bh(T_1) - bh(T_2) + 1)$.
2. Join `T₁ = {1, 2, 3}` (root `2B`, children `1R`, `3R`; bh 1) with `x = 4` and `T₂ = {5}` (single black node, bh 1).
   **Solution.** Equal black-heights: new red root 4 with children `T₁` and `T₂`, then blacken it: `4B(2B(1R,3R), 5B)`, bh 2. Check: all root-to-NIL paths contain 2 black nodes.
3. Split the 10-key tree of the worked example at 11 (absent).
   **Solution.** Path `4 → 8 → 9 → 10 → NIL` (all right turns), so every step joins its left subtree and key into the left part, and `found = false`. Left part = all keys `1…10`, right part empty.
4. Why is `DELETE = SPLIT + JOIN2` correct, and what does it cost?
   **Solution.** SPLIT removes `k` and returns the smaller and larger keys as two valid trees; JOIN2 removes the maximum `m` of the left tree with one more SPLIT and uses it as the middle key of a JOIN. Three $O(\lg n)$ operations, so $O(\lg n)$, with $O(\lg n)$ new nodes.
