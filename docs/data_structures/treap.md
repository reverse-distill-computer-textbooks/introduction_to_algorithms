# Treaps

## What it is
A **treap** (tree + heap) gives each node a key *and* a random priority. It is a BST with respect to keys and a heap with respect to priorities. Because the priorities are random, the shape of the treap is exactly that of a [randomly built BST](#/randomly_built_bst) — **whatever order the keys arrive in** (Problem 13-4).

**Definitions.** Each node `x` has `x.key` and `x.priority` (distinct keys, priorities drawn independently and uniformly at random, assumed distinct). **BST property:** keys in `x.left` < `x.key` < keys in `x.right`. **Heap property:** a child's priority is on the "lower" side of its parent's. This page (like the implementation) uses a **max-heap**: the root has the largest priority. The book states the problem with the opposite convention (smaller priorities nearer the root); the two are mirror images.

**Learning outcomes.**
* Prove that distinct keys and priorities determine a unique treap.
* Insert and delete with rotations, and trace them by hand.
* Explain why the expected depth is $O(\lg n)$ and compute the exact expected depth of a key.

## How it works
* **Insert** the key as in an ordinary BST (as a leaf), then **rotate it upwards** while its priority exceeds its parent's.
* **Delete** by rotating the node *down* — always with the higher-priority child — until it is a leaf, then cut it off.
* Uniqueness lemma: for distinct keys and distinct priorities there is exactly one treap. Its root is the node of highest priority, which is a uniformly random key, so the expected depth is `O(lg n)` by the same argument as for [randomized quicksort](#/randomized_quicksort).

```mermaid
flowchart TB
  r["(key 50, pri 99)"] --> a["(key 20, pri 71)"]
  r --> b["(key 80, pri 64)"]
  a --> c["(key 10, pri 30)"]
  a --> d["(key 40, pri 12)"]
```

### Pseudocode

```text
TREAP-INSERT(T, k)
  x = new node(k, priority = random)
  BST-insert x as a leaf
  while x ≠ T.root and x.priority > x.p.priority:
      if x = x.p.left: RIGHT-ROTATE(T, x.p) else LEFT-ROTATE(T, x.p)

TREAP-DELETE(T, x)
  while x has two children:
      c = the child of x with the larger priority
      rotate c above x (RIGHT-ROTATE(x) if c = x.left, else LEFT-ROTATE(x))
  splice x out (it now has at most one child)
```

## Correctness
**Uniqueness (by induction on n).** The root must hold the maximum priority (heap property). The BST property then forces all smaller keys into the left subtree and all larger keys into the right, and each subtree is itself a treap of those keys, unique by induction. ∎ The same argument shows the treap equals the BST obtained by **inserting keys in decreasing priority order**: the first key inserted becomes the root, and so on.

**Insert.** After the BST insertion only the edge between `x` and its parent can violate the heap property. A rotation at `x.p` keeps the BST order and moves `x` up one level; all other parent–child pairs remain heap-ordered (the subtree that changes parent consists of old nodes that were already descendants of their new parent before the insertion, so they have smaller priorities). The loop stops when `x`'s parent has larger priority or `x` is the root.

**Delete.** Rotating up the higher-priority child keeps that child above its sibling, so the heap property holds everywhere except at `x`, which moves down until it has at most one child and can be removed.

**Random shape.** With random priorities, decreasing-priority order is a uniformly random permutation of the keys, so by uniqueness the treap has exactly the distribution of a randomly built BST — no matter in which order the user inserts the keys, and also after deletions (the remaining keys' priorities are still independent and uniform).

## Expected depth
Key `i` is an ancestor of key `k` iff `i` has the largest priority among the keys between `i` and `k` inclusive (those `|k − i| + 1` keys). That happens with probability $1/(|k-i|+1)$. Summing over $i \ne k$, for the $k$-th smallest of $n$ keys,
$$E[\text{depth}(k)] = \sum_{d=1}^{k-1}\frac{1}{d+1} + \sum_{d=1}^{n-k}\frac{1}{d+1} = H_k + H_{n-k+1} - 2 < 2\ln n.$$
For $n = 5$ this gives $77/60, 19/12, 5/3, 19/12, 77/60$ for keys 1…5, matching an enumeration of all $5!$ priority orders. Search, insert and delete therefore take expected $O(\lg n)$; the expected number of **rotations** per insertion or deletion is a constant (less than 2).

## Worked example
Insert, in this order, `(key/priority)` `50/40, 30/70, 70/20, 20/10, 40/90, 60/55`.
1. `50/40` becomes the root.
2. `30/70` goes left of 50; 70 > 40 → right-rotate at 50. Root 30, right child 50.
3. `70/20` goes right of 50; 20 < 40, no rotation.
4. `20/10` goes left of 30; no rotation.
5. `40/90` goes right of 30, then left of 50. 90 > 40 → right-rotate at 50 (40 now above 50); 90 > 70 → left-rotate at 30. 40 is the root.
6. `60/55` goes right of 40, right of 50, left of 70. 55 > 20 → right-rotate at 70; 55 > 40 → left-rotate at 50; 55 < 90 stop.

```text
                40/90
             /         \
         30/70         60/55
         /            /     \
      20/10        50/40    70/20
```
Check: inorder `20 30 40 50 60 70`; every parent's priority exceeds its children's. Inserting the keys in decreasing priority order (40, 30, 60, 50, 70, 20) into a plain BST gives the same tree, as uniqueness predicts.

**Delete 40:** both children exist; the left child 30 (priority 70) beats 60 (55) → right-rotate at 40. Now 40 has only its right child 60, so splice it out: root `30/70` with left `20/10` and right `60/55(50/40, 70/20)`. (Both traces match the implementation.)

## Complexity
Expected O(lg n) for search, insert and delete (height is O(lg n) with high probability); `O(1)` expected rotations per update.

Worst case $\Theta(n)$ if the priorities are unlucky (probability vanishingly small for random priorities). Space: one priority per node.

**Split and merge** (companion material): to split at key `k`, insert `k` with priority $+\infty$; it rotates to the root, and its subtrees are the treaps of keys `< k` and `> k`. Merging two treaps with all keys of one smaller than the other reverses this (make a dummy root, delete it). Both cost expected $O(\lg n)$.

## When to use it
A very simple balanced tree — easy to implement, supports split/merge (so it is popular for competitive programming and as an implicit sequence structure) and works in persistent/concurrent settings.

Compare: [red-black trees](#/red_black_tree) give worst-case guarantees; treaps give expected guarantees with simpler code. Treaps also support [join/split](#/rb_join_split)-style set operations.

## In this implementation
Rotation-based, with priorities drawn from the deterministic project RNG. The tests ensure the heap and BST properties after random updates and that sorted insertion still yields a short tree.

Priorities are 64-bit values and form a **max-heap**; inserting an existing key does nothing; insertion and deletion are recursive, returning the new subtree root after each rotation.

## Exam traps
* Check which heap convention is used (max-heap here, min-heap in the book's statement); the theory is identical.
* Insertion rotates **up**, deletion rotates **down** with the *higher-priority* child (max-heap); choosing the wrong child breaks the heap property.
* The expected bounds hold for **every** insertion order; the randomness is in the priorities, not the input.
* The adversary must not see the priorities; if it can, it can force a linear-depth treap.
* "Ancestor iff largest priority in the key interval" is the key lemma for depth; the interval includes both endpoints.

## Practice problems
1. Build the treap for keys `A < B < C < D` with priorities `A:3, B:8, C:5, D:9` (max-heap).
   **Solution.** Root D (9). Keys A, B, C go left; among them B (8) is the root of that subtree, with A left and C right. Tree: `D(B(A, C), –)`.
2. Insert `E` with priority 7 (`E > D`) into problem 1's treap.
   **Solution.** BST position: right child of D. 7 < 9, no rotation. Tree `D(B(A, C), E)`.
3. For $n = 7$ keys, compute the expected depth of the 1st and 4th smallest keys.
   **Solution.** Key 1: $H_1 + H_7 - 2 = 1 + 2.593 - 2 \approx 1.593$. Key 4: $H_4 + H_4 - 2 = 2(2.083) - 2 \approx 2.167$. The middle key is deeper on average because more keys lie on both sides.
4. What is the probability that key 3 is an ancestor of key 7?
   **Solution.** The keys between them inclusive are 3, 4, 5, 6, 7 (five keys); key 3 must have the largest priority among them: $1/5$.
5. Why is a treap's shape after any sequence of insertions and deletions still distributed like a randomly built BST?
   **Solution.** The shape depends only on the current keys and their priorities (uniqueness), not on the history. The priorities of the remaining keys are independent uniform draws, so decreasing-priority order is a uniformly random permutation of the current keys.
