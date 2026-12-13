# Radix Trees

## What it is
A **radix tree** (binary trie) stores strings of bits by their *path*: the edge taken at depth `i` is the `i`-th bit, and a node is marked when a stored string ends there. Problem 12-2 introduces it as an alternative to a [binary search tree](#/binary_search_tree) for storing bit strings and asks you to sort a set of strings with it.

**Lexicographic order.** For strings $a = a_0a_1\dots a_p$ and $b = b_0b_1\dots b_q$, $a < b$ if either (1) at the first index $j$ where they differ, $a_j < b_j$; or (2) $a$ is a proper prefix of $b$ ($p < q$ and $a_i = b_i$ for all $i \le p$). So `0 < 01 < 0110 < 1 < 11`, and the empty string precedes everything.

**Learning outcomes.**
* Insert, search and list strings in a radix tree, and explain why a node's key is implicit in its position.
* Prove that a 0-before-1 preorder walk outputs the strings in lexicographic order.
* Derive the $\Theta(n)$ bound (n = total length) and compare it with comparison sorting of strings.

## How it works
* **Insert / search** walk one edge per bit: `Θ(|s|)` regardless of how many strings are stored — no string comparisons at all.
* **Sorting**: a **preorder** traversal that visits a marked node before its children, and the 0-child before the 1-child, lists the strings in lexicographic order (a proper prefix sorts before its extensions). All distinct strings are sorted in time `Θ(Σ|sᵢ|)`, linear in the total length — contrast the `Θ(n lg n)` comparisons of a comparison sort, whose cost per comparison is up to `Θ(len)`.

```mermaid
flowchart TB
  root(("ε")) -->|0| a(("0 ✓"))
  root -->|1| b(("1 ✓"))
  a -->|1| c(("01"))
  c -->|1| d(("011 ✓"))
  b -->|0| e(("10 ✓"))
  e -->|0| f(("100 ✓"))
  e -->|1| g(("101 ✓"))
  g -->|1| h(("1011 ✓"))
```

### Pseudocode

```text
INSERT(T, s)                       // s = s_0 … s_{p}
  x = T.root
  for i = 0 to |s| − 1:
      if x.child[s_i] = NIL: x.child[s_i] = new node (unmarked)
      x = x.child[s_i]
  x.marked = TRUE

SEARCH(T, s)
  x = T.root
  for i = 0 to |s| − 1:
      x = x.child[s_i];  if x = NIL: return FALSE
  return x.marked                   // a prefix of a stored string is not a member

PREORDER(x, prefix)                // call PREORDER(T.root, ε)
  if x = NIL: return
  if x.marked: output prefix
  PREORDER(x.child[0], prefix·0)
  PREORDER(x.child[1], prefix·1)
```
To keep PREORDER linear, `prefix` should be one shared buffer to which a bit is appended on the way down and removed on the way up; copying the whole prefix at each node would cost the node's depth.

## Correctness
**Claim.** PREORDER outputs the marked strings of a subtree in lexicographic order.

*Proof by induction on subtree height.* A leaf outputs at most its own string. For an internal node with path label $w$: every string in the 0-subtree is $w0\dots$ and every string in the 1-subtree is $w1\dots$, so by rule (1) each string of the 0-subtree precedes each string of the 1-subtree; if $w$ itself is stored, it is a proper prefix of all of them and precedes them by rule (2). PREORDER outputs $w$, then the 0-subtree, then the 1-subtree, each in order by induction. ∎

**Search correctness.** The node reached after reading $s$ is the unique node whose path spells $s$; it represents a stored string iff it is marked. This is why "is `01` stored?" is answered *no* in the diagram above, although `011` passes through it.

## Worked example
Insert `110, 0, 0110, 11, 1, 010` (total length $3+1+4+2+1+3 = 14$).

```text
               (root)
            0/        \1
          [0]          [1]
          1|           1|
          01          [11]
        0/  \1         0|
     [010]   011      [110]
            0|
           [0110]          [ ] = marked
```
* Inserting `110` creates nodes 1, 11, 110; `0` creates node 0; `0110` creates 01, 011, 0110; `11` and `1` create nothing, they only mark existing nodes; `010` creates one node. Total 8 nodes plus the root, fewer than 14 because prefixes are shared.
* `SEARCH(01)`: the node exists but is unmarked → absent. `SEARCH(111)`: node 11 has no 1-child → absent.
* **Preorder** (marked first, then 0, then 1): `0`, `010`, `0110`, `1`, `11`, `110`. Check against the definition: `0` is a prefix of `010`; `010 < 0110` because they first differ at index 2 (`0 < 1`); every `0…` string precedes every `1…` string; `1 < 11 < 110` by the prefix rule. ✓ (matches the implementation's output).

## Complexity
Each operation `O(|s|)`; space `O(Σ|sᵢ|)` nodes in the worst case (shared prefixes reduce it).

**Sorting bound.** Let $n = \sum_i |s_i|$. Building the tree costs $\Theta(n)$ (one step per bit). The tree has at most $n + 1$ nodes, so the walk visits $O(n)$ nodes, and the output itself has total length $n$. Hence $\Theta(n)$ total. A comparison sort uses $\Theta(k\lg k)$ comparisons for $k$ strings and a comparison may read up to the length of the shorter string, so it can cost far more, e.g. $k$ strings of length $L$ sharing a long common prefix cost $\Theta(kL\lg k)$ versus $\Theta(kL)$.

## When to use it
IP routing tables (longest-prefix match), dictionaries/auto-complete, spell checkers, and as the idea behind [radix sort](#/radix_sort) on strings and suffix trees ([suffix arrays](#/suffix_array)). Compressed variants (Patricia / radix trees with edge labels) cut the node count to `O(n)`.

For a general alphabet of size $\sigma$ each node has $\sigma$ child slots (array: O(1) step, $\Theta(\sigma)$ space per node) or a dictionary of children. In a compressed trie storing $k$ strings, every unary unmarked node is merged into its edge, leaving at most $k$ marked nodes and at most $k - 1$ branching unmarked nodes.

## In this implementation
Arena nodes with two optional children; tests compare `sorted()` with `slice::sort` + `dedup` on 100 random string sets, and check that proper prefixes are not members unless inserted.

`insert` returns whether the string was new; `sorted()` is an iterative preorder with an explicit stack (pushing the 1-child before the 0-child so the 0-child is popped first) and builds each node's prefix string explicitly, which is simple but not the shared-buffer linear version described above.

## Exam traps
* A node's key is **not stored**; it is the path from the root. Only the *marked* flag is stored.
* A prefix of a stored string is not a member unless it was inserted itself.
* In lexicographic order a proper prefix comes *first* (`1 < 10`), unlike numeric order of the same bit patterns.
* The linear bound is in the **total length** $n$, not in the number of strings.
* Visit the node itself before its children (preorder); an inorder-style walk would place `1` after `10`.

## Practice problems
1. Sort `101, 1, 0011, 10, 00` with a radix tree. How many non-root nodes are created?
   **Solution.** Paths: 1 → 10 → 101; 0 → 00 → 001 → 0011. Nodes: `0, 00, 001, 0011, 1, 10, 101` = 7 (total length 3+1+4+2+2 = 12). Marked: `00, 0011, 1, 10, 101`. Preorder: `00, 0011, 1, 10, 101`.
2. Prove that the radix tree for strings of total length $n$ has at most $n + 1$ nodes.
   **Solution.** Each insertion of a string $s$ creates at most $|s|$ new nodes (one per bit); summing gives at most $n$ created nodes plus the root.
3. Use a radix tree of routing prefixes `0, 01, 0110, 1` to find the longest stored prefix of address `01101`.
   **Solution.** Walk 0 (marked: best = `0`), 01 (marked: best = `01`), 011 (unmarked), 0110 (marked: best = `0110`), next bit 1: no child, stop. Longest prefix `0110`. Cost: at most one step per address bit.
4. $k = 1000$ distinct strings of length 64 are to be sorted. Compare a radix-tree sort with merge sort in the worst case for both.
   **Solution.** Radix tree: $\Theta(kL) = 64{,}000$ bit steps. Merge sort: about $k\lg k \approx 10{,}000$ comparisons, each reading up to 64 bits when strings share long prefixes, so up to about $640{,}000$ bit steps, $\Theta(kL\lg k)$.
5. Why does deleting a string from a radix tree sometimes remove several nodes, and how many at most?
   **Solution.** After unmarking the string's node, any node that is unmarked and has no children is useless and is removed, repeating up the path until a node that is marked or has another child. At most $|s|$ nodes are removed, so DELETE is still $O(|s|)$.
