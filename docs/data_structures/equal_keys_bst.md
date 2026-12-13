# Binary Search Trees with Equal Keys

## What it is
The textbook [binary search tree](#/binary_search_tree) assumes distinct keys. What if a key can occur many times? Problem 12-1 compares four insertion policies for a key `z` equal to the key of the node `x` being examined, and asks for the cost of inserting `n` **identical** items.

The BST property with duplicates reads: keys in the left subtree are $\le x.\text{key}$ and keys in the right subtree are $\ge x.\text{key}$. So when the new key equals $x.\text{key}$, *either* direction is legal; the policy only decides the shape — and the shape decides the cost.

**Learning outcomes.**
- Compute the exact cost of inserting $n$ identical keys under each policy.
- Explain why alternation yields a balanced tree and why random choice yields expected logarithmic depth.
- Choose a policy for a real multiset and know how searching for all copies is affected.

## How it works
1. **Always go right** (`TREE-INSERT` with `≤`): the tree degenerates into a right-going chain; inserting `n` identical keys costs `Θ(n²)`.
2. **Alternate** left and right using a boolean flag stored at each node: the copies spread evenly, giving a perfectly balanced tree of equal keys and `Θ(n lg n)` total work.
3. **Keep a list/count at the node**: the first copy is a node; later copies are appended in `O(1)` after reaching it: `Θ(n)` total, and searching for the key stays logarithmic in the number of *distinct* keys. The best choice when duplicates are common.
4. **Choose left or right randomly**: also `Θ(n lg n)` expected (it behaves like a randomly built tree of identical keys).

```mermaid
flowchart TB
  subgraph "(a) always right"
    a1((7)) --> a2((7)) --> a3((7)) --> a4((7))
  end
  subgraph "(b) alternate"
    b1((7)) --> b2((7)) & b3((7))
    b2 --> b4((7))
  end
  subgraph "(c) count"
    c1(("7 ×4"))
  end
```
In every policy the in-order sequence remains sorted, because equal keys may legally sit on either side.

### The modified insertion loop (own notation)
```text
INSERT-WITH-POLICY(T, z)
  y = NIL; x = T.root
  while x ≠ NIL:
     y = x
     if z.key < x.key:      x = x.left
     elif z.key > x.key:    x = x.right
     else (equal):
        (a) x = x.right
        (b) x = (x.b ? x.left : x.right); x.b = not x.b      // flag stored at the node
        (c) append z to x's list (or x.count += 1); return
        (d) x = (RANDOM(0,1) == 0 ? x.left : x.right)
  attach z as the appropriate child of y
```

## Analysis for n identical keys
Measure cost as the number of nodes visited by each insertion (the new element's depth + 1).

**(a) Always right.** The $i$-th copy walks the whole chain of $i-1$ copies: cost $i$. Total $\sum_{i=1}^{n} i = n(n+1)/2 = \Theta(n^2)$.

**(b) Alternate.** *Claim:* at every node, the two subtrees' sizes differ by at most 1. The copies that reach a node $x$ after it was created alternate between $x$'s right and left child (the flag flips each time), so if $s - 1$ copies have passed through $x$, its subtrees received $\lceil (s-1)/2 \rceil$ and $\lfloor (s-1)/2 \rfloor$; apply the claim recursively. A tree in which sibling subtrees differ by at most one node has height $\lfloor \lg n \rfloor$, so each insertion costs $O(\lg n)$, total $\Theta(n \lg n)$. For $n = 2^k - 1$ the tree is perfect and the total is exactly $\sum_{d=0}^{k-1} (d+1)2^d = (k-1)2^k + 1$.

**(c) List/count at the node.** The first copy costs 1 (empty tree); every later copy stops at the root: cost 1 each, total $n = \Theta(n)$. In a tree with other keys, reaching the node costs $O(h)$ where $h$ depends only on the *distinct* keys.

**(d) Random.** Each copy follows a random left/right path until it falls off the tree. The expected depth of the $i$-th copy is $\Theta(\lg i)$ (the shape behaves like a random digital-search tree), so the expected total is $\Theta(n \lg n)$. The worst case is still $\Theta(n^2)$ (a chain), but that has probability only $2^{-(n-1)(n-2)/2}$ (see problem 4).

## Worked example
Insert seven copies of 7 (the implementation starts the alternation with "right"):

| policy | depths of copies 1..7 | total nodes visited |
|---|---|---|
| (a) always right | 0 1 2 3 4 5 6 | 1+2+…+7 = 28 |
| (b) alternate | 0 1 1 2 2 2 2 | 1+2+2+3+3+3+3 = 17 |
| (c) count at node | (one node, count 7) | 7 |
| (d) random (seeded run) | – | 17 |

Check for (b): copies 2 and 3 go right then left from the root; copies 4–7 reach depth 2, filling the four grandchild positions in the order right-right, left-right, right-left, left-left — a perfect tree of height 2, and $(3-1)2^3 + 1 = 17$ ✓. For larger $n$ the repository measures, for $n = 1000$: (a) 500 500, (b) 8 987, (c) 1 000, (d) 9 293 — the random policy is within a few per cent of the balanced one.

## Complexity
Total cost of `n` equal keys: (a) `Θ(n²)`, (b) `Θ(n lg n)`, (c) `Θ(n)`, (d) `Θ(n lg n)` expected.

**Searching for all copies.** Under (a) the copies of $x$ form a run along right pointers just below the first copy: $O(h + k)$ for $k$ copies. Under (b) and (d) copies are scattered on both sides, so a "find all" must descend into *both* subtrees of every node with key $x$ — still $O(h + k)$ if the tree stays balanced, but the code is more involved. Under (c) all copies sit in one node's list: $O(h + k)$ and the simplest code. Deleting one copy under (c) is $O(1)$ after the search.

## When to use it
Any ordered multiset (database indexes with non-unique keys, sorted event logs); `std::collections::BTreeMap<K, Vec<V>>` is policy (c).

Policy (c) is what production systems do: either store a count (multiset of plain values) or a list of records per key (secondary index). A balanced tree such as a [red-black tree](#/red_black_tree) also avoids the $\Theta(n^2)$ disaster for policy (a), because rebalancing rotations move equal keys to both sides automatically.

## In this implementation
An arena-based unbalanced BST with a strategy enum; `insert` returns the number of nodes visited. Tests assert the exact costs for (a) and (c), the bounds for (b) and (d), and that all four keep the in-order traversal sorted and complete.

## Exam traps
- **"Always right" is the standard TREE-INSERT**: the textbook code with `<` going left already implements policy (a) for equal keys.
- **The flag in (b) lives in each node**, not one global flag; a global flag does not balance all subtrees.
- **(d) is $\Theta(n \lg n)$ in expectation only**; its worst case is quadratic.
- **Policy (c) changes what a "node" is**: the tree has as many nodes as distinct keys, which is why its cost is linear.
- **Duplicates on both sides do not violate the BST property**, because it uses $\le$ and $\ge$.

## Practice problems
1. Give the exact total cost of inserting 15 identical keys under policies (a), (b) and (c).

   **Solution.** (a) $15\cdot16/2 = 120$. (b) $n = 15 = 2^4 - 1$, so $(4-1)\cdot 2^4 + 1 = 49$. (c) 15.

2. Under policy (b), what is the height of the tree after inserting 1000 identical keys, and how many nodes are at the deepest level?

   **Solution.** Height $\lfloor \lg 1000 \rfloor = 9$. Levels 0–8 are full with $2^9 - 1 = 511$ nodes, so $1000 - 511 = 489$ nodes are at depth 9.

3. A tree already contains the distinct keys 1..1023 arranged as a perfect BST. Then $n = 1000$ copies of key 512 (the root's key) are inserted under policy (a). What does each insertion cost?

   **Solution.** The $i$-th copy goes right at the root and at each previous copy of 512, and among the keys 513..1023 it always goes left until it falls off below the smallest key greater than 512 (key 513, at the bottom). The path has length about $\lg 1024 = 10$ plus the number of previous copies on it, so cost grows like $10 + i$: total about $10n + n^2/2$ — still quadratic.

4. Under policy (d), show that the probability that $n$ identical keys form a chain (height $n-1$) is $2^{-(n-1)(n-2)/2}$.

   **Solution.** Copies 1 and 2 always form a chain. Copy $i \ge 3$ keeps the chain only if, at each of the first $i-2$ copies on the path, it turns the same way the chain continues (probability $1/2$ each, independently); at the last copy either side is fine. Multiplying over $i = 3..n$: $\prod_{i=3}^{n} 2^{-(i-2)} = 2^{-(n-1)(n-2)/2}$. (The all-right chain alone has probability $2^{-n(n-1)/2}$.)

5. Which policy would you use for a sorted log of timestamps where many events share the same second, and why?

   **Solution.** Policy (c): store one node per distinct timestamp with a list of events. Insertion is $O(h)$ plus $O(1)$ append, the tree size equals the number of distinct seconds, and listing all events in a second is a single list scan; with a balanced tree underneath, $h = O(\lg(\text{distinct keys}))$.
