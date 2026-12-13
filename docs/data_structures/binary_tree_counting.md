# Counting Binary Trees & BST Shapes

## What it is
Problem 12-4 counts **distinct binary trees**: how many different shapes can a binary tree with `n` nodes have? The answer, the **Catalan number**, appears throughout algorithm analysis (parenthesisations in [matrix-chain multiplication](#/matrix_chain), triangulations of a polygon, [BST shapes](#/binary_search_tree)).

Two binary trees are the same **shape** if one can be laid on the other with left children on left children and right children on right children. Since a BST on the keys $\{1,\dots,n\}$ is determined by its shape (the inorder walk fixes which key sits where), $b_n$ is also the number of distinct BSTs on $n$ distinct keys.

**Learning outcomes.**
- Derive the recurrence $b_n = \sum_k b_k b_{n-1-k}$ and evaluate it.
- Solve it with a generating function to get $b_n = \frac{1}{n+1}\binom{2n}{n}$, and state the asymptotic growth.
- Count how many insertion orders produce a given BST shape and explain why random insertion favours balanced shapes.

## How it works
Let `bₙ` be the number of binary trees with `n` nodes. Pick the left subtree size `k`; the right subtree then has `n − 1 − k` nodes:

`b₀ = 1`, `bₙ = Σ_{k=0}^{n−1} b_k · b_{n−1−k}`.

Using generating functions `B(x) = Σ bₙxⁿ` satisfies `B(x) = x·B(x)² + 1`, which gives `bₙ = C(2n, n)/(n+1)` and asymptotically `4ⁿ/(√π·n^{3/2})` — exponentially many shapes.

Relation to [binary search trees](#/binary_search_tree): the `n!` insertion orders of distinct keys map onto only `bₙ` BST shapes, and *which* shapes are reached with which probability is what makes [randomly built trees](#/randomly_built_bst) shallow (the balanced shapes are hit far more often than the degenerate ones: the chain is reached by just 2^{n−1} orders).

```mermaid
flowchart LR
  A["b0 = 1"] --> B["b1 = 1"] --> C["b2 = 2"] --> D["b3 = 5"] --> E["b4 = 14"] --> F["b5 = 42"]
```

### Why the recurrence holds
A non-empty tree is a root plus an ordered pair (left subtree, right subtree) with $k$ and $n-1-k$ nodes. Different $k$ give different shapes, and for fixed $k$ the two subtrees are chosen independently: $b_k \cdot b_{n-1-k}$ ways (product rule), summed over $k$ (sum rule). The empty tree gives $b_0 = 1$.

### Solving it with a generating function
```text
B(x) = Σ_{n≥0} b_n x^n.  The coefficient of x^n in x·B(x)² is Σ_{k=0}^{n−1} b_k b_{n−1−k} = b_n (n ≥ 1),
so  B(x) = 1 + x·B(x)².
Quadratic in B:  x B² − B + 1 = 0  ⇒  B(x) = (1 ± √(1 − 4x)) / (2x).
B(0) must be finite (= b_0 = 1), so take the minus sign:  B(x) = (1 − √(1 − 4x)) / (2x).
Binomial series:  √(1 − 4x) = 1 − Σ_{n≥1} (2/n)·C(2n−2, n−1) x^n.
⇒ 1 − √(1 − 4x) = Σ_{n≥1} (2/n) C(2n−2, n−1) x^n
⇒ B(x) = Σ_{n≥1} (1/n) C(2n−2, n−1) x^{n−1} = Σ_{n≥0} (1/(n+1)) C(2n, n) x^n.
```
So $b_n = \frac{1}{n+1}\binom{2n}{n}$. With Stirling's formula $\binom{2n}{n} = \frac{4^n}{\sqrt{\pi n}}(1 + O(1/n))$, hence $b_n = \frac{4^n}{\sqrt{\pi}\, n^{3/2}}(1 + O(1/n))$. Example: $b_{10} = 16796$, the approximation gives about 18708 (the $O(1/n)$ term is still about 11 % at $n = 10$). A handy identity: $b_{n+1} = \frac{2(2n+1)}{n+2} b_n$, so successive ratios tend to 4.

### How many insertion orders build a given shape?
For a BST shape $S$ with $n$ nodes, the number of permutations of $1..n$ that build $S$ is
$$\frac{n!}{\prod_{v \in S} |S_v|},$$
where $|S_v|$ is the number of nodes in the subtree rooted at $v$. Reason: the root's key must come first among the $|S_{\text{root}}|$ keys of its subtree (probability $1/n$ for a random order), and recursively each node's key must be the first of its subtree's keys to arrive; these events are independent.
- A chain (each node has one child) has subtree sizes $n, n-1, \dots, 1$, so exactly **one** order builds it; there are $2^{n-1}$ chain shapes (each of the $n-1$ edges goes left or right), so $2^{n-1}$ orders produce height $n-1$.
- The perfect tree on 7 nodes has sizes $7, 3, 3, 1, 1, 1, 1$: $5040/63 = 80$ orders.

## Worked example
**$n = 3$ by the recurrence:** $b_3 = b_0 b_2 + b_1 b_1 + b_2 b_0 = 2 + 1 + 2 = 5$; closed form $\binom{6}{3}/4 = 20/4 = 5$ ✓. The five shapes (in the implementation's parenthesis notation, `( L R )`): `( ( ( )))`, `( (( ) ))`, `(( ) ( ))`, `(( ( )) )`, `((( ) ) )`. Of the $3! = 6$ insertion orders, the balanced shape `(( ) ( ))` (root 2) is produced by two orders (2,1,3 and 2,3,1); each of the four chains by exactly one.

**$n = 6$:** $b_4 = 1\cdot5 + 1\cdot2 + 2\cdot1 + 5\cdot1 = 14$, $b_5 = 14 + 5 + 4 + 5 + 14 = 42$, $b_6 = 42 + 14 + 10 + 10 + 14 + 42 = 132$; closed form $\binom{12}{6}/7 = 924/7 = 132$ ✓.

## Complexity
`bₙ` computed in `O(n²)` by the recurrence or `O(n)` multiplications by the closed form; enumeration is `Θ(bₙ·n)`.

(The numbers themselves have $\Theta(n)$ bits, so with big integers each multiplication is not $O(1)$; the counts above are arithmetic operations.)

## When to use it
Estimating the size of search spaces over tree structures, enumerating all parse trees or triangulations in brute-force tests, and sanity checks in combinatorics.

Other objects counted by $b_n$: full binary trees with $n$ internal nodes ($n+1$ leaves); ways to fully parenthesise a product of $n+1$ factors (so brute-force [matrix-chain](#/matrix_chain) is exponential); triangulations of a convex $(n+2)$-gon ([polygon triangulation](#/polygon_triangulation)); balanced strings of $n$ pairs of parentheses.

## In this implementation
`all_shapes(n)` enumerates shapes as parenthesised strings; tests confirm the recurrence equals the closed form up to `n = 29`, that the `n!` permutations generate exactly the `bₙ` shapes, and the first terms `1, 1, 2, 5, 14, 42, …`.

## Exam traps
- **Shapes vs. labelled trees.** $b_n$ counts unlabelled shapes; the number of BSTs on fixed distinct keys equals $b_n$, but the number of binary trees with $n$ *arbitrarily labelled* nodes is $n!\,b_n$.
- **Random BST ≠ uniformly random shape.** Random insertion orders do *not* pick each of the $b_n$ shapes with equal probability; balanced shapes are far more likely, which is why expected height is $O(\lg n)$.
- **Sign choice in the quadratic.** The plus sign makes $B(0)$ infinite; only the minus sign gives a power series.
- **Index shift:** polygon triangulations of an $n$-gon are $b_{n-2}$, parenthesisations of $n$ factors are $b_{n-1}$.

## Practice problems
1. Compute $b_7$ from the closed form and check it with the ratio identity.

   **Solution.** $\binom{14}{7}/8 = 3432/8 = 429$. Ratio: $b_7 = \frac{2(2\cdot6+1)}{8} b_6 = \frac{26}{8}\cdot 132 = 429$ ✓.

2. How many insertion orders of 1..7 produce the BST whose shape is root 4, left child 2 with children 1 and 3, right child 5 with right child 6 which has right child 7?

   **Solution.** Subtree sizes: 4 → 7, 2 → 3, 1 → 1, 3 → 1, 5 → 3, 6 → 2, 7 → 1. Product $7\cdot3\cdot1\cdot1\cdot3\cdot2\cdot1 = 126$, so $5040/126 = 40$ orders.

3. What fraction of the $n!$ insertion orders give a tree of height $n-1$? Evaluate for $n = 10$.

   **Solution.** $2^{n-1}/n!$. For $n = 10$: $512/3628800 \approx 1.41 \times 10^{-4}$.

4. Prove $b_{n+1} = \frac{2(2n+1)}{n+2}\, b_n$ from the closed form.

   **Solution.** $\frac{b_{n+1}}{b_n} = \frac{\binom{2n+2}{n+1}/(n+2)}{\binom{2n}{n}/(n+1)} = \frac{(2n+2)(2n+1)}{(n+1)^2}\cdot\frac{n+1}{n+2} = \frac{2(2n+1)}{n+2}$.

5. How many ways are there to fully parenthesise $A_1A_2A_3A_4A_5$? List the split points at the top level.

   **Solution.** Five factors → $b_4 = 14$. Top-level splits after $A_1, A_2, A_3, A_4$ contribute $b_0b_3 + b_1b_2 + b_2b_1 + b_3b_0 = 5 + 2 + 2 + 5 = 14$ ✓.
