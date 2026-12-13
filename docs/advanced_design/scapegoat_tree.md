# Scapegoat Trees

## What it is
A **scapegoat tree** (Galperin & Rivest, 1993) is a binary search tree that keeps itself balanced **without storing any balance information** — no colours, heights or priorities — only subtree sizes. Problem 17-3 presents it as an application of amortised analysis: the occasional expensive rebuild is paid for by many cheap operations.

**Definitions** (depth of the root is 0; $n$ = current number of keys).
- $\text{size}(x)$ = number of nodes in the subtree rooted at $x$ (0 for NIL).
- Node $x$ is **α-weight-balanced** if $\text{size}(x.\text{left}) \le \alpha \cdot \text{size}(x)$ and $\text{size}(x.\text{right}) \le \alpha \cdot \text{size}(x)$, for a fixed $\tfrac12 < \alpha < 1$. With $\alpha = \tfrac12$ only perfectly balanced trees qualify; with $\alpha$ near 1 almost anything does.
- $h_\alpha(n) = \lfloor \log_{1/\alpha} n \rfloor$. A tree is **loosely α-height-balanced** if its height is at most $h_\alpha(n) + 1$. A scapegoat tree guarantees this weaker property, not α-weight-balance at every node.
- The tree also stores $\text{max\_n}$, the largest $n$ since the last full rebuild.

## How it works
A BST is **α-weight-balanced** (`½ < α < 1`) if for every node `x`, `size(x.left) ≤ α·size(x)` and `size(x.right) ≤ α·size(x)`. Such a tree has height `≤ log_{1/α} n`.
* **Insert:** insert as usual; if the new node lands at depth `> log_{1/α}(n)`, walk up to the first ancestor `x` that is **not** α-weight-balanced — the **scapegoat** — and **rebuild** the subtree rooted at `x` into a perfectly balanced tree in `Θ(size(x))` time (flatten in-order, rebuild from the middle).
* **Delete:** delete as usual; if `n < α·max_n` rebuild the *whole* tree and set `max_n = n`.
* **Why amortised `O(lg n)`:** use the potential `Φ(x) = |size(x.left) − size(x.right)|` summed over nodes (≥ 0, 0 for a rebuilt perfect tree). A scapegoat has `Ω(size)` imbalance, so the `Θ(size)` rebuild is paid for by a potential drop of the same order, and each insert or delete raises `Φ` by at most `O(lg n)`.

```mermaid
flowchart LR
  I["insert lands too deep"] --> W["walk up: first ancestor with child > α·size"] --> S["scapegoat"] --> R["flatten + rebuild balanced"]
```

### Pseudocode
```text
INSERT(T, k)
  insert k as in an ordinary BST, recording the path; n = n + 1; max_n = max(max_n, n)
  increment size along the path
  if depth(new node) > h_α(n)
      x = parent of the new node
      while size(child of x on the path) <= α · size(x):   // x is balanced on that side
          x = x.parent
      REBUILD(x)                                            // x is the scapegoat

REBUILD(x)
  A = keys of subtree(x) in sorted order      // in-order walk, Θ(size(x))
  replace subtree(x) by BUILD(A, 0, |A|)

BUILD(A, lo, hi)                              // perfectly balanced from a sorted array
  if lo >= hi: return NIL
  m = floor((lo + hi) / 2)
  node = new node with key A[m], size hi - lo
  node.left = BUILD(A, lo, m);  node.right = BUILD(A, m+1, hi)
  return node

DELETE(T, k)
  delete k as in an ordinary BST, fixing sizes on the path; n = n - 1
  if n < α · max_n:  REBUILD(root);  max_n = n
```
`SEARCH` is the ordinary BST search: no extra work.

## Correctness
**Height of an α-weight-balanced tree.** Walking down from the root, each step at most multiplies subtree size by $\alpha$, so a node at depth $d$ has $1 \le \text{size} \le \alpha^d n$, giving $d \le \log_{1/\alpha} n$.

**A scapegoat always exists.** Suppose the new node $v$ has depth $d > h_\alpha(n)$ and every ancestor $x$ satisfied $\text{size}(\text{child on path}) \le \alpha \cdot \text{size}(x)$. Then $1 = \text{size}(v) \le \alpha^d n$, so $d \le \log_{1/\alpha} n$, i.e. $d \le h_\alpha(n)$ since $d$ is an integer — contradiction. So the upward walk stops at some ancestor.

**Height is restored.** Rebuilding the scapegoat's subtree makes it as short as possible; one can show (stated here, see Galperin–Rivest) that afterwards every node is again at depth at most $h_\alpha(n) + 1$, so the tree stays loosely α-height-balanced. Deletions never increase depths, and the global rebuild when $n < \alpha \cdot \text{max\_n}$ keeps $h_\alpha(\text{max\_n}) \le h_\alpha(n) + 1$.

**BST order is preserved**: REBUILD uses the in-order sequence, so keys remain sorted.

## Running time
- **Search:** height $\le h_\alpha(n) + 1 = O(\lg n)$, worst case.
- **Rebuild:** flatten and build each touch every node once: $\Theta(\text{size}(x))$ time, $\Theta(\text{size}(x))$ extra array space.
- **Amortized insert.** Use $\Phi = c \sum_x \Delta(x)$ with $\Delta(x) = |\text{size}(x.\text{left}) - \text{size}(x.\text{right})|$ (CLRS-style analyses sum only nodes with $\Delta(x) \ge 2$, so that perfectly balanced subtrees have $\Phi = 0$ exactly). An insertion changes the sizes, hence each $\Delta$, by at most 1 on the $O(\lg n)$ nodes of its path: $\Delta\Phi = O(c \lg n)$. A scapegoat $x$ with $s = \text{size}(x)$ has a child of size $> \alpha s$, the other child of size $< (1 - \alpha)s$, so $\Delta(x) > (2\alpha - 1)s - 1 = \Omega(s)$. Rebuilding sets all $\Delta$ in the subtree to at most 1, so $\Phi$ drops by $\Omega(c s)$, which pays for the $\Theta(s)$ rebuild when $c$ is a large enough constant. Amortized insert: $O(\lg n)$.
- **Amortized delete.** The global rebuild costs $\Theta(n)$, but it happens only after at least $\text{max\_n} - n > (1 - \alpha)\,\text{max\_n}$ deletions since the last one; charging each deletion $O(1/(1-\alpha))$ extra pays for it. Amortized delete: $O(\lg n)$.

## Worked example
Insert keys 1, 2, …, 7 in increasing order with $\alpha = 0.7$ (so $h_\alpha(n) = \lfloor \log_{1/0.7} n \rfloor$ gives 0, 1, 3, 3, 4, 5, 5 for $n = 1..7$).

Keys 1–6 form a right-leaning chain; key $k$ lands at depth $k - 1$, which is within the limit each time (depth 5 for $n = 6$, limit 5). Key 7 lands at depth 6 > $h_\alpha(7) = 5$. Walk up:

| ancestor | size | size of child on path | $> 0.7 \cdot$ size? |
|---|---|---|---|
| 6 | 2 | 1 | $1 > 1.4$? no |
| 5 | 3 | 2 | $2 > 2.1$? no |
| 4 | 4 | 3 | $3 > 2.8$? **yes** → scapegoat |

Rebuild the subtree {4, 5, 6, 7}: middle index $\lfloor 4/2 \rfloor = 2$ gives root 6, left part {4, 5} gives 5 with left child 4, right part {7}. Result (nested as `key(left,right)`, `.` = empty):
```text
1(., 2(., 3(., 6(5(4, .), 7))))
```
The deepest node (4) is now at depth 5 ≤ $h_\alpha(7)$. ✓ Note that node 1 is still not α-weight-balanced (its right subtree has 6 of its 7 nodes): the scheme only repairs what an insertion makes too deep. Continuing, the implementation rebuilds again at keys 10 and 12.

## Complexity
Search `O(lg n)` worst case; insert and delete `O(lg n)` amortised. Space `n` nodes plus one size field each.

## When to use it
When per-node memory must stay minimal and amortised bounds are acceptable. Compare other balancing schemes: [red-black](#/red_black_tree), [AVL](#/avl_tree) (worst-case guarantees, extra fields) and [treaps](#/treap) (random priorities).

Choosing $\alpha$: close to $\tfrac12$ gives shorter trees but more frequent rebuilds; close to 1 gives rare rebuilds but taller trees ($\log_{1/\alpha} n$ grows as $\alpha \to 1$; for $\alpha = 0.7$ and $n = 1000$ the bound is about 19.4, versus $\lg 1000 \approx 10$).

## In this implementation
α = 0.7; sizes are maintained on the insertion path, rebuilds use `flatten`/`build`. Tests compare with `BTreeSet` under 6000 random operations, check the size fields and the `log_{1/α}` height bound at every step, and that sorted insertions trigger rebuilds yet end with height < 40 for 20 000 keys.

In the Python mirror, insertion computes the depth limit $\lfloor \log_{1/\alpha}(n+1) \rfloor$ for the size after insertion, and on the way back up the recursion picks the first ancestor whose child on the path has size $> \alpha \cdot$ size. Deletion replaces a two-child node by its successor and triggers a full rebuild when $n < \alpha \cdot \text{max\_n}$.

## Exam traps
- A scapegoat tree is **not** α-weight-balanced at every node; it guarantees only height $\le h_\alpha(n) + 1$.
- Insert and delete are $O(\lg n)$ **amortized**; a single insert can cost $\Theta(n)$ (rebuilding near the root).
- The scapegoat is the *first* (lowest) unbalanced ancestor found on the way up, not the root and not the highest one.
- Rebuilding must preserve in-order sequence; building "from the middle" gives a perfectly balanced tree (sizes of the two sides differ by at most 1).

## Practice problems
1. With $\alpha = 0.6$, what is the maximum depth allowed for $n = 50$?
   **Solution.** $\log_{1/0.6} 50 = \ln 50 / \ln(5/3) \approx 3.912 / 0.511 \approx 7.66$, so $h_\alpha(50) = 7$.
2. A node $x$ has size 20 and its left child has size 15. Is $x$ 0.7-weight-balanced? What lower bound on $\Delta(x)$ follows?
   **Solution.** $15 > 0.7 \cdot 20 = 14$, so no. The right child has size $20 - 1 - 15 = 4$, so $\Delta(x) = 11$; the general bound gives $(2 \cdot 0.7 - 1) \cdot 20 - 1 = 7$.
3. Rebuild the subtree with keys 10, 20, 30, 40, 50, 60 using the "middle index $\lfloor (lo+hi)/2 \rfloor$" rule. What is its root and height?
   **Solution.** Root index 3 → 40; left {10, 20, 30} → 20 with children 10, 30; right {50, 60} → index 1 of that range → 60 with left child 50. Height 2 (edges) / 3 (nodes); sizes at the root differ by $3 - 2 = 1$.
4. Starting from max_n = 100, how many deletions (with no insertions) trigger the global rebuild when $\alpha = 0.7$?
   **Solution.** The rebuild happens when $n < 70$, i.e. at $n = 69$, after 31 deletions.
