# Optimal Binary Search Trees

## What it is
Given sorted keys `k₁<…<kₙ` with search probabilities `pᵢ` and "gaps" (unsuccessful searches that end at dummy keys `d₀…dₙ`) with probabilities `qᵢ`, build the BST with the **minimum expected search cost** `E = Σ (depth(kᵢ)+1)pᵢ + Σ (depth(dᵢ)+1)qᵢ`. Think of a spell-checker's dictionary or a compiler's keyword table: frequent words should sit near the root, and — unlike [Huffman codes](#/huffman) — the keys keep their sorted order.

**Precise setting.** Dummy key $d_i$ stands for all searches for values strictly between $k_i$ and $k_{i+1}$ ($d_0$: below $k_1$, $d_n$: above $k_n$). The $d_i$ are exactly the leaves of the tree and the $k_i$ the internal nodes, so every BST on $n$ keys has $n+1$ dummy leaves. Probabilities satisfy $\sum_{i=1}^n p_i + \sum_{i=0}^n q_i = 1$. Since depths are counted from 0 at the root, the cost of a search is the number of nodes examined, depth + 1, and
$$E[\text{cost}] = 1 + \sum_{i=1}^n \operatorname{depth}(k_i)\,p_i + \sum_{i=0}^n \operatorname{depth}(d_i)\,q_i.$$
The number of BSTs on $n$ keys is the Catalan number $C_n$, so enumeration is exponential.

## How it works
Choosing `k_r` as the root of keys `i…j` splits the problem into two independent sub-trees, each one level deeper, so the sum of all probabilities `w(i,j)` is added once:

`e[i,j] = min_{i≤r≤j} ( e[i,r−1] + e[r+1,j] + w(i,j) )`, `e[i,i−1] = q_{i−1}`.

Fill by increasing interval length and remember the best `r` in `root[i,j]`. Knuth's observation `root[i,j−1] ≤ root[i,j] ≤ root[i+1,j]` restricts the inner loop and drops the total to Θ(n²).

```mermaid
flowchart TB
  k2["k2"] --> k1["k1"]
  k2 --> k5["k5"]
  k1 --> d0["d0"]
  k1 --> d1["d1"]
  k5 --> k4["k4"]
  k5 --> d5["d5"]
  k4 --> k3["k3"]
  k4 --> d4["d4"]
  k3 --> d2["d2"]
  k3 --> d3["d3"]
```
(Figure 15.10: expected cost 2.75.)

Here $w(i,j) = \sum_{l=i}^{j} p_l + \sum_{l=i-1}^{j} q_l$ is the total probability of the subtree holding keys $k_i..k_j$ and dummies $d_{i-1}..d_j$. It is computed incrementally: $w(i,i-1) = q_{i-1}$ and $w(i,j) = w(i,j-1) + p_j + q_j$. The "empty" subproblem $e[i,i-1]$ is the single leaf $d_{i-1}$, cost $q_{i-1}$.

### Pseudocode
```text
OPTIMAL-BST(p[1..n], q[0..n])
  for i = 1 to n+1
      e[i,i-1] = q[i-1];  w[i,i-1] = q[i-1]
  for len = 1 to n
      for i = 1 to n - len + 1
          j = i + len - 1
          e[i,j] = ∞
          w[i,j] = w[i,j-1] + p[j] + q[j]
          for r = i to j                    // Knuth: r = root[i,j-1] .. root[i+1,j] when len > 1
              t = e[i,r-1] + e[r+1,j] + w[i,j]
              if t < e[i,j]
                  e[i,j] = t;  root[i,j] = r
  return e, root
```
Tables are indexed $e[1..n+1, 0..n]$ so that the empty ranges $e[i,i-1]$ (including $e[n+1,n]$) exist.

## Correctness
**Why $w(i,j)$ is added once.** If $k_r$ is the root of the subtree for $i..j$, every node in the left and right subtrees sits one level deeper than it would as the root of its own subtree. Increasing every depth by 1 adds exactly the total probability of those nodes. Together with the root's own contribution $p_r$ (depth 0, cost 1) this gives
$e[i,j] = p_r + (e[i,r-1] + w(i,r-1)) + (e[r+1,j] + w(r+1,j)) = e[i,r-1] + e[r+1,j] + w(i,j)$.

**Cut-and-paste.** If an optimal tree for $i..j$ has root $k_r$, its left subtree (keys $i..r-1$, dummies $d_{i-1}..d_{r-1}$) must be optimal for that range: replacing it by a cheaper one lowers the total. Likewise the right subtree. Note the subtree must contain the right dummies: the left subtree of $k_r$ always ends with leaf $d_{r-1}$.

**Knuth's monotonicity** (stated, proof omitted; companion material): for these weights some optimal root of $i..j$ lies between the optimal roots of $i..j-1$ and $i+1..j$. Then the work for all intervals of one length telescopes: $\sum_i (\text{root}[i+1,j] - \text{root}[i,j-1] + 1) = O(n)$ per length, $O(n^2)$ overall.

## Running time
Three nested loops over $len$, $i$ and $r$ with at most $n$ iterations each: $O(n^3)$; the number of $(i,j,r)$ triples is $\sum_{len}(n-len+1)\,len = \Theta(n^3)$, so $\Theta(n^3)$. Space $\Theta(n^2)$ for `e`, `w`, `root`. With Knuth's bounds, $\Theta(n^2)$ time.

## Worked example
Three keys (my own): $p_1, p_2, p_3 = 0.25, 0.20, 0.05$ and $q_0..q_3 = 0.10, 0.15, 0.15, 0.10$ (total 1).

Weights: $w(1,1) = 0.10+0.25+0.15 = 0.50$, $w(2,2) = 0.50$, $w(3,3) = 0.30$, $w(1,2) = 0.85$, $w(2,3) = 0.65$, $w(1,3) = 1.00$.

- Length 1: $e[1,1] = 0.10 + 0.15 + 0.50 = 0.75$; $e[2,2] = 0.15 + 0.15 + 0.50 = 0.80$; $e[3,3] = 0.15 + 0.10 + 0.30 = 0.55$.
- $e[1,2]$: $r=1$: $0.10 + 0.80 + 0.85 = 1.75$; $r=2$: $0.75 + 0.15 + 0.85 = 1.75$. Tie; strict `<` keeps root 1.
- $e[2,3]$: $r=2$: $0.15 + 0.55 + 0.65 = 1.35$; $r=3$: $0.80 + 0.10 + 0.65 = 1.55$. Root 2, $1.35$.
- $e[1,3]$: $r=1$: $0.10 + 1.35 + 1 = 2.45$; $r=2$: $0.75 + 0.55 + 1 = \mathbf{2.30}$; $r=3$: $1.75 + 0.10 + 1 = 2.85$.

Optimal tree: $k_2$ at the root with children $k_1$ and $k_3$; all dummies at depth 2. Check directly: $1\cdot0.20 + 2\cdot(0.25+0.05) + 3\cdot(0.10+0.15+0.15+0.10) = 0.20 + 0.60 + 1.50 = 2.30$. ✓ Note that the most probable key $k_1$ is *not* the root.

## Complexity
Θ(n³) time, Θ(n²) space; Θ(n²) time with Knuth's refinement.

## When to use it
Static dictionaries with known access frequencies, decision trees, index design. If frequencies change use self-adjusting structures instead.

It is the third classic interval DP alongside [matrix-chain](#/matrix_chain) and [polygon triangulation](#/polygon_triangulation); the difference is that the root is an element (range $i \le r \le j$) rather than a gap between elements ($i \le k < j$).

## In this implementation
Both the cubic DP and Knuth's speed-up, plus a pretty-printer for the resulting tree; the book's example (2.75, root `k2`) is a test.

`optimal_bst(p, q)` expects `p[0]` unused and `q[0..n]`, builds `e`, `w`, `root` with $n+2$ rows exactly as above, and `describe(root, 1, n)` prints the tree as nested text such as `k2(k1(d0,d1),k3(d2,d3))`. `optimal_bst_knuth` restricts `r` to `root[i][j-1]..root[i+1][j]` for lengths above 1.

## Exam traps
- Greedy "most probable key at the root" is not optimal (see practice 3), nor is a perfectly balanced tree.
- Forgetting the dummy probabilities in $w(i,j)$, or using $q_i..q_j$ instead of $q_{i-1}..q_j$.
- The base case is $e[i,i-1] = q_{i-1}$, not 0 (unless all $q = 0$).
- Root range is $i \le r \le j$ (inclusive) — contrast matrix-chain's $i \le k < j$.
- Expected cost counts nodes examined (depth + 1), so the minimum is at least 1.
- Unlike Huffman coding, keys keep their order, so the greedy merge of the two smallest weights does not apply.

## Practice problems
1. Two keys with $p_1 = 0.3$, $p_2 = 0.4$, $q_0 = q_1 = q_2 = 0.1$. Find the optimal tree and its cost.
   **Solution.** $w(1,1) = 0.5$, $w(2,2) = 0.6$, $w(1,2) = 1$. $e[1,1] = 0.1+0.1+0.5 = 0.7$, $e[2,2] = 0.1 + 0.1 + 0.6 = 0.8$. $e[1,2] = \min(0.1 + 0.8 + 1,\ 0.7 + 0.1 + 1) = \min(1.9, 1.8) = 1.8$ with root $k_2$ and $k_1$ as its left child.
2. Keys only ($q_i = 0$) with $p = 0.1, 0.2, 0.7$. Find the optimal cost.
   **Solution.** $e[1,1]=0.1$, $e[2,2]=0.2$, $e[3,3]=0.7$; $e[1,2] = \min(0+0.2,\ 0.1+0) + 0.3 = 0.4$; $e[2,3] = \min(0+0.7,\ 0.2+0) + 0.9 = 1.1$; $e[1,3] = \min(0 + 1.1,\ 0.1+0.7,\ 0.4+0) + 1 = 1.4$, root $k_3$, then $k_2$, then $k_1$ — a chain: $0.7\cdot1 + 0.2\cdot2 + 0.1\cdot3 = 1.4$. ✓
3. Show that putting the most probable key at the root can be suboptimal.
   **Solution.** $p = 0.34, 0.33, 0.33$, all $q = 0$. Root $k_1$ forces $k_2, k_3$ into the right subtree, best cost $0.34 + 2\cdot0.33 + 3\cdot0.33 = 1.99$. Root $k_2$ with children $k_1, k_3$ costs $0.33 + 2(0.34 + 0.33) = 1.67$, which is optimal.
4. How many $(i, j, r)$ triples does the cubic algorithm examine for $n = 4$?
   **Solution.** $\sum_{len=1}^{4}(5 - len)\,len = 4 + 6 + 6 + 4 = 20$.
5. Explain why $e[i,j] = e[i,r-1] + e[r+1,j] + w(i,j)$ and not $+\,p_r$.
   **Solution.** Hanging the two subtrees under $k_r$ adds 1 to the depth of every node in them, costing $w(i,r-1) + w(r+1,j)$; the root itself costs $p_r$. The sum $p_r + w(i,r-1) + w(r+1,j)$ is exactly $w(i,j)$.
