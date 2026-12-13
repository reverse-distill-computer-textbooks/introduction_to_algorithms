# B-Trees

## What it is
B-trees are balanced search trees designed for **secondary storage**: each node is one disk page that holds many keys, so the tree is very shallow and a search touches only `O(log_t n)` pages. They are the index structure of databases and file systems.

**Cost model.** A disk access (DISK-READ / DISK-WRITE of one page) is orders of magnitude slower than CPU work on a page already in memory, so a B-tree algorithm is judged by two numbers: the number of **disk accesses** and the **CPU time**. Making a node exactly one page large lets one access bring in up to $2t-1$ keys.

**Learning outcomes.**
- State the B-tree properties for minimum degree $t$ and prove the height bound $h \le \log_t \frac{n+1}{2}$.
- Search, insert (with proactive splitting) and delete (with borrowing and merging) by hand, in one downward pass.
- Count disk accesses and CPU time of each operation.
- Relate 2-3-4 trees ($t = 2$) to red-black trees and B⁺-trees to real database indexes.

## How it works
A B-tree with **minimum degree** `t ≥ 2`:
* every node other than the root has at least `t − 1` keys and every node at most `2t − 1`;
* an internal node with `k` keys has `k + 1` children, whose key ranges are separated by its keys;
* all leaves have the same depth.

**Insert** splits any *full* node (`2t−1` keys) on the way down, pushing its median key up — so the algorithm never has to back up.

**Delete** guarantees every node it descends into has at least `t` keys: if the key sits in an internal node, replace it by its predecessor/successor (if that child has ≥ `t` keys) or merge the two children around it; if the child to visit is minimal, *borrow* from a sibling or *merge* with one.

```mermaid
flowchart TB
  root["P  T"] --> a["C G M"]
  root --> b["Q S"]
  root --> c["V X"]
  a --> a1["A B"]
  a --> a2["D E F"]
  a --> a3["J K L"]
  a --> a4["N O"]
```
(Only the children of the leftmost internal node are drawn; in a real B-tree `Q S` and `V X` also have leaf children at the same depth as `A B`.)

Inside a node the keys are sorted: $x.\text{key}_1 < \dots < x.\text{key}_{x.n}$, and every key $k_i$ stored in the subtree of child $c_i$ satisfies $k_1 \le x.\text{key}_1 \le k_2 \le \dots \le x.\text{key}_{x.n} \le k_{x.n+1}$. The root may have as few as 1 key (or 0 when the tree is empty). A node with $2t-1$ keys is **full**; with $t-1$ keys it is **minimal**.

### Pseudocode (own notation)
```text
SEARCH(x, k)
  i = smallest index with k ≤ x.key[i]   (or x.n + 1)
  if i ≤ x.n and k == x.key[i]: return (x, i)
  if x.leaf: return NIL
  DISK-READ(x.c[i]); return SEARCH(x.c[i], k)

SPLIT-CHILD(x, i)                 // x not full, y = x.c[i] full (2t−1 keys)
  z = new node; z.leaf = y.leaf
  z gets y.key[t+1..2t−1] (t−1 keys) and, if internal, y.c[t+1..2t]
  y keeps y.key[1..t−1] and y.c[1..t]
  insert y.key[t] (the median) into x at position i, and z as child i+1
  DISK-WRITE(y, z, x)

INSERT(T, k)
  if root r is full:                // the only way the tree grows taller
      s = new root with child r; SPLIT-CHILD(s, 1); T.root = s
  INSERT-NONFULL(T.root, k)

INSERT-NONFULL(x, k)                // invariant: x is not full
  if x.leaf: put k in sorted position; DISK-WRITE(x); return
  i = child index for k; DISK-READ(x.c[i])
  if x.c[i] is full:
      SPLIT-CHILD(x, i)
      if k > x.key[i]: i = i + 1    // the median moved up; pick the correct half
  INSERT-NONFULL(x.c[i], k)
```

### Deletion cases (single downward pass)
Let $x$ be the current node, which (unless it is the root) has at least $t$ keys.
1. **$k$ in leaf $x$:** delete it.
2. **$k$ in internal node $x$** at index $i$, with children $y$ (before $k$) and $z$ (after $k$):
   - (a) $y$ has $\ge t$ keys: replace $k$ by its predecessor $k'$ (max of $y$'s subtree) and recursively delete $k'$ from $y$;
   - (b) else $z$ has $\ge t$ keys: symmetric, with the successor;
   - (c) else both are minimal: merge $y$, $k$, $z$ into one node of $2t-1$ keys and recursively delete $k$ from it.
3. **$k$ not in internal node $x$**; let $c$ be the child whose range contains $k$. If $c$ is minimal, first fix it:
   - (a) an adjacent sibling has $\ge t$ keys: **rotate** — move the separator key from $x$ down into $c$, move the sibling's extreme key up into $x$, and move the sibling's adjacent child pointer over to $c$;
   - (b) both adjacent siblings are minimal: **merge** $c$ with one sibling and the separator key from $x$.
   Then recurse into $c$.

If the root ends up with 0 keys and one child, that child becomes the new root — the only way the tree gets shorter.

## Height bound
**Theorem.** A B-tree with $n \ge 1$ keys and minimum degree $t \ge 2$ has height $h \le \log_t \frac{n+1}{2}$.

*Proof.* The root has $\ge 1$ key, so $\ge 2$ children; every other internal node has $\ge t$ children. Hence there are $\ge 2$ nodes at depth 1, $\ge 2t$ at depth 2, …, $\ge 2t^{h-1}$ at depth $h$, each holding $\ge t-1$ keys:
```text
n ≥ 1 + (t − 1) · Σ_{i=1}^{h} 2t^{i−1} = 1 + 2(t − 1)·(t^h − 1)/(t − 1) = 2t^h − 1
⇒ t^h ≤ (n + 1)/2  ⇒  h ≤ log_t((n + 1)/2).
```
Example: with $t = 1000$ and $n = 10^9$, $\log_{1000}(5 \times 10^8) \approx 2.90$, so $h \le 2$ — any key is at most 3 page reads away (and the root page usually stays cached). A binary tree on the same keys needs height $\ge 29$.

## Worked example ($t = 2$, nodes hold 1–3 keys)
Insert 8, 3, 12, 5, 9, 15, 1, 7, 20, 4 (notation `[keys | children]`):
```text
8, 3, 12   [3 8 12]                                   root full now
5          root full → split, median 8 up:  [8 | [3 5] [12]]
9, 15      [8 | [3 5] [9 12 15]]
1          [8 | [1 3 5] [9 12 15]]
7          child [1 3 5] full → split, 3 up: [3 8 | [1] [5] [9 12 15]]; 7 goes to [5 7]
20         child [9 12 15] full → split, 12 up: [3 8 12 | [1] [5 7] [9] [15 20]]
4          root [3 8 12] full → split root, height becomes 2:
           [8 | [3 | [1] [4 5 7]]  [12 | [9] [15 20]]]
```
Note that 4 itself landed in a non-full leaf; the root was split only because the descent passes through it.

Now delete 12, 8, 1, 3:
```text
del 12  root [8]: child [12] is minimal, sibling [3] minimal → case 3b, merge around 8:
        [3 8 12 | [1] [4 5 7] [9] [15 20]]  (old root empty → height shrinks to 1)
        12 is internal; left child [9] minimal, right child [15 20] has t keys → case 2b:
        replace by successor 15:  [3 8 15 | [1] [4 5 7] [9] [20]]
del 8   left child [4 5 7] has ≥ t keys → case 2a, predecessor 7:
        [3 7 15 | [1] [4 5] [9] [20]]
del 1   child [1] minimal, right sibling [4 5] has t keys → case 3a (rotate):
        3 moves down, 4 moves up: [4 7 15 | [1 3] [5] [9] [20]] → delete 1 → [3]
del 3   child [3] minimal, sibling [5] minimal → case 3b, merge around 4:
        [7 15 | [3 4 5] [9] [20]] → delete 3 → [7 15 | [4 5] [9] [20]]
```
All four results satisfy the key-count bounds (1..3 keys per non-root node) and every leaf is at depth 1 — the trace was checked with the repository's Python B-tree.

## Complexity
Height `h ≤ log_t((n+1)/2)`. Search, insert, delete: `Θ(t · log_t n)` CPU time and `Θ(log_t n)` disk accesses.

| operation | disk accesses | CPU time |
|---|---|---|
| SEARCH | $O(h) = O(\log_t n)$ | $O(t h)$ (linear scan in node), $O(h \lg t) = O(\lg n)$ with binary search |
| SPLIT-CHILD | $O(1)$ | $\Theta(t)$ |
| INSERT | $O(h)$ | $O(t h)$ |
| DELETE | $O(h)$ | $O(t h)$ |

Each operation touches one node per level plus $O(1)$ siblings, and the work per node is proportional to its $\Theta(t)$ keys. Main memory needs only $O(1)$ pages at a time (plus the root), because the algorithms never back up.

## When to use it
Databases, file systems (ext4 HTree, NTFS, HFS+), key-value stores. Variants: B⁺-trees (data only in leaves) and B*-trees. The 2-3-4 tree is the case `t = 2` and is isomorphic to a [red-black tree](#/red_black_tree).

- **B⁺-tree:** internal nodes hold only routing keys, all records live in leaves linked left-to-right, so range scans read consecutive leaves. This is what most database indexes use.
- **B\*-tree:** nodes are kept at least 2/3 full by redistributing keys with siblings before splitting.
- **Choosing $t$:** make a node fill one page, e.g. a 4 KiB page with 8-byte keys and 8-byte child pointers gives $t \approx 128$.
- See also [2-3-4 trees](#/two_three_four_tree) and the [stack on secondary storage](#/stack_secondary_storage) for the same disk-access cost model, and [binary search trees](#/binary_search_tree) for the in-memory analogue.

## In this implementation
Vec-based nodes with owned children. `validate()` checks key-count bounds, ordering and uniform depth; the tests compare with `BTreeSet` for `t = 2, 3, 5, 8` and check the `log_t` height bound.

Insert first checks membership and ignores duplicates; when deleting from a minimal child the code tries the left sibling before the right one when borrowing, and merges with the right sibling unless the child is the last one.

## Exam traps
- **Minimum degree vs. order.** CLRS's $t$ bounds *children* between $t$ and $2t$; some texts use the "order" $m$ = maximum number of children. A $t = 2$ B-tree has 2–4 children (a 2-3-4 tree), not 2–3.
- **The root is exempt** from the lower bound (it may hold a single key).
- **Splits happen on the way down**, even when the inserted key would have fit — insert can split a full root although the target leaf has room.
- **Height grows only at the root** (root split) and shrinks only at the root (empty root after a merge); this is why all leaves stay at the same depth.
- **Case 2c merges before descending**: you delete $k$ from the merged child, not from $x$.
- **Disk accesses are $O(\log_t n)$, CPU is $O(t \log_t n)$** — do not quote $O(\lg n)$ disk accesses.

## Practice problems
1. What are the minimum and maximum number of keys in a B-tree of minimum degree $t = 3$ and height 2?

   **Solution.** Minimum: $2t^h - 1 = 2\cdot 9 - 1 = 17$ (root 1 key; 2 nodes at depth 1 and 6 leaves, each with 2 keys: $1 + 2\cdot 2 + 6 \cdot 2 = 17$). Maximum: every node has $2t-1 = 5$ keys and 6 children: $5(1 + 6 + 36) = 215$.

2. Insert keys 1, 2, …, 10 in order into an empty B-tree with $t = 3$. Show the final tree.

   **Solution.** 1–5 fill the root. Inserting 6 splits it (median 3): `[3 | [1 2] [4 5]]`, then 6, 7, 8 go to the right leaf, making `[4 5 6 7 8]` full. Inserting 9 splits it (median 6): `[3 6 | [1 2] [4 5] [7 8]]`, then 9 and 10 join the right leaf. Final: `[3 6 | [1 2] [4 5] [7 8 9 10]]`.

3. Bound the height of a B-tree with $t = 100$ holding $10^6$ keys, and the number of disk reads for a search.

   **Solution.** $h \le \log_{100}(500000.5) \approx 2.85$, so $h \le 2$: at most 3 nodes on a root-to-leaf path, i.e. at most 3 disk reads (2 if the root is cached).

4. Why does INSERT split a full child *before* descending into it, instead of inserting into the leaf and splitting upward as needed?

   **Solution.** Splitting a child pushes its median into the parent, which must have room. Proactive splitting guarantees every node on the path is non-full when we reach it, so a single downward pass suffices and no node needs to be re-read from disk on the way back up; the cost is occasionally splitting a node that would not have needed it.

5. In the final tree of the worked example, `[7 15 | [4 5] [9] [20]]` ($t = 2$), delete 9. Name the case and give the result.

   **Solution.** At the root, 9 is not present; the child `[9]` is minimal. Its left sibling `[4 5]` has $t = 2$ keys, so case 3a applies with the left sibling: separator 7 moves down (`[7 9]`), 5 moves up (root `[5 15]`), then 9 is deleted from the leaf: `[5 15 | [4] [7] [20]]`.
