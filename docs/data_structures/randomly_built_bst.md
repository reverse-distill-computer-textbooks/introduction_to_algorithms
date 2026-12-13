# Randomly Built Binary Search Trees

## What it is
The worst-case height of a [binary search tree](#/binary_search_tree) is `n − 1`, yet in practice trees built from *random* insertion orders are very shallow. Section 12.4 (1st–3rd editions; removed in the 4th) proves that a **randomly built BST** — one obtained by inserting the keys in a uniformly random order — has expected height `O(lg n)`.

**Definitions.** Take `n` distinct keys and insert them into an empty BST in an order chosen uniformly from the `n!` permutations (no deletions). Let $X_n$ be the height of the resulting tree, $R_n$ the rank (1…n) of the root, and the **exponential height** $Y_n = 2^{X_n}$, with $Y_0 = 0$ and $Y_1 = 1$.

**Learning outcomes.**
* Explain why the root's rank is uniform and why both subtrees are again randomly built.
* Carry out the exponential-height proof that $E[X_n] \le 3\lg n + O(1)$.
* Relate total node depth to quicksort comparisons and compute the average depth.

## How it works
The proof is a beautiful link to [quicksort](#/randomized_quicksort): the first key inserted is the root, exactly as a pivot splits an array; a random permutation makes the root rank uniform in `1…n`. Define the *exponential height* `Yₙ = 2^{Xₙ}`; Jensen's inequality plus the recurrence

`E[Yₙ] ≤ (4/n) Σ_{i<n} E[Yᵢ]`

gives `E[Yₙ] ≤ ¼·C(n+3, 3)`, so `E[Xₙ] ≤ 3 lg n + O(1)`. The true constant (Reed, 2003) is `4.311 ln n − 1.953 ln ln n ≈ 2.99 lg n`, and the **average node depth** is `2(1 + 1/n)Hₙ − 4 ≈ 2 ln n`.

```mermaid
flowchart LR
  P["random permutation"] --> R["first key = root<br/>(like a random pivot)"]
  R --> L["left subtree: smaller keys"]
  R --> Rt["right subtree: larger keys"]
  L --> Q["same distribution recursively"]
  Rt --> Q
```

## The proof in full
**Step 1 (structure).** The root is the first key of the permutation, so $\Pr[R_n = i] = 1/n$ for each $i$. Given $R_n = i$, the left subtree is built from the $i-1$ smaller keys in the order they appear in the permutation, and that relative order is again uniformly random; likewise the $n-i$ larger keys. So the subtrees are randomly built trees of sizes $i-1$ and $n-i$, independent of each other given $i$.

**Step 2 (recurrence for $Y_n$).** Height is one more than the taller subtree, so if $R_n = i$,
$$Y_n = 2\cdot\max(Y_{i-1}, Y_{n-i}).$$
Using indicators $Z_{n,i} = I\{R_n = i\}$ with $E[Z_{n,i}] = 1/n$ and independence of $Z_{n,i}$ from the subtree heights,
$$E[Y_n] = \sum_{i=1}^{n}\frac{1}{n}\,2\,E[\max(Y_{i-1},Y_{n-i})] \le \frac{2}{n}\sum_{i=1}^{n}\bigl(E[Y_{i-1}]+E[Y_{n-i}]\bigr) = \frac{4}{n}\sum_{i=0}^{n-1}E[Y_i],$$
since $\max(a,b) \le a + b$ for non-negative values and each $E[Y_i]$ appears twice.

**Step 3 (solve).** Claim $E[Y_n] \le \frac14\binom{n+3}{3}$. Base: $E[Y_1] = 1 = \frac14\binom43$. Induction, using the identity $\sum_{i=0}^{n-1}\binom{i+3}{3} = \binom{n+3}{4}$:
$$E[Y_n] \le \frac4n\sum_{i=0}^{n-1}\frac14\binom{i+3}{3} = \frac1n\binom{n+3}{4} = \frac{(n+3)(n+2)(n+1)}{24} = \frac14\binom{n+3}{3}.$$

**Step 4 (back to $X_n$).** $2^x$ is convex, so by Jensen $2^{E[X_n]} \le E[2^{X_n}] = E[Y_n] \le \frac{(n+3)^3}{24}$. Taking logarithms, $E[X_n] \le 3\lg(n+3) - \lg 24 = 3\lg n + O(1)$. ∎

**Why not work with $X_n$ directly?** $E[\max(X_{i-1}, X_{n-i})]$ has no simple bound; replacing max by sum on heights would give a linear bound. Exponentiating makes "max ≤ sum" lose only a constant factor.

**Average depth.** Inserting key $x$ compares it with each of its ancestors, exactly the comparisons quicksort makes when the pivots are chosen in insertion order. Hence total depth = quicksort comparisons, whose expectation is $2(n+1)H_n - 4n$; dividing by $n$ gives $2(1+1/n)H_n - 4 \approx 2\ln n \approx 1.39\lg n$.

## Worked example
**All orders of 3 keys** `{1,2,3}`. The orders `213` and `231` give the balanced tree (height 1); the other four (`123, 132, 312, 321`) give chains (height 2).
* $E[X_3] = (2\cdot1 + 4\cdot2)/6 = 5/3$.
* $E[Y_3] = (2\cdot2 + 4\cdot4)/6 = 10/3 \le \frac14\binom63 = 5$ ✓.
* Total depths: balanced 0+1+1 = 2, chain 0+1+2 = 3; average depth $= (2\cdot2+4\cdot3)/(6\cdot3) = 8/9$, and the formula gives $2(4/3)(11/6) - 4 = 8/9$ ✓.

**Exact values by enumerating all permutations** (checked by brute force):

| n | E[Xₙ] | E[Yₙ] | bound ¼·C(n+3,3) | average depth |
|---|---|---|---|---|
| 4 | 7/3 ≈ 2.33 | 16/3 ≈ 5.33 | 8.75 | 29/24 ≈ 1.21 |
| 5 | 14/5 = 2.8 | 116/15 ≈ 7.73 | 14 | 37/25 = 1.48 |
| 7 | ≈ 3.67 | ≈ 14.79 | 30 | 472/245 ≈ 1.93 |

The bound on $E[Y_n]$ is loose, but after taking logarithms the looseness is only an additive constant in the height bound.

## Complexity
Expected height Θ(lg n); search, insert and delete are therefore expected Θ(lg n) *if the insertions are random* — an assumption that deletions can break, which is why guaranteed balancing schemes exist.

Building the tree costs $\Theta(n)$ plus the total depth, so expected $\Theta(n\lg n)$; the worst case (sorted input) is $\Theta(n^2)$ with height $n-1$. The lower bound $\Omega(\lg n)$ holds for every BST since a binary tree of height $h$ has at most $2^{h+1}-1$ nodes.

## When to use it
As analysis rather than a data structure; it justifies using plain BSTs for shuffled data and underlies [treaps](#/treap), which make the randomness part of the structure.

## In this implementation
`simulate` builds random trees, measuring height and average depth, and compares them with the closed forms; the demo contrasts sorted insertion (height 199).

## Exam traps
* "Random BST" means random **insertion order** of fixed keys, not a tree chosen uniformly among all shapes (those have height $\Theta(\sqrt n)$ on average).
* The recurrence gives an *upper bound* on $E[Y_n]$ (because max ≤ sum), not an equality.
* Jensen goes the right way: $2^{E[X]} \le E[2^X]$ because $2^x$ is convex.
* Average depth ($\approx 1.39\lg n$) and expected height ($\approx 2.99\lg n$) are different quantities.
* The result says nothing about trees with interleaved deletions.

## Practice problems
1. What is the probability that a randomly built BST on $n$ keys is a chain (height $n-1$)?
   **Solution.** Each insertion must be the current minimum or maximum of the remaining keys, except the last, which is forced: $2^{n-1}$ of the $n!$ orders. For $n = 4$: $8/24 = 1/3$; for $n = 7$: $64/5040 \approx 1.3\%$ (enumeration confirms 8 and 64).
2. Verify the identity $\sum_{i=0}^{n-1}\binom{i+3}{3} = \binom{n+3}{4}$ for $n = 3$.
   **Solution.** $\binom33 + \binom43 + \binom53 = 1 + 4 + 10 = 15 = \binom64$ ✓. (In general it is the hockey-stick identity.)
3. Using $E[Y_n] \le (n+3)^3/24$, bound the expected height for $n = 1000$ and compare with a simulation.
   **Solution.** $E[X_{1000}] \le 3\lg 1003 - \lg 24 \approx 29.91 - 4.58 \approx 25.3$. Averaging 400 random trees with $n = 1000$ gave height ≈ 22.1 (and average depth ≈ 11.0, close to $2(1+1/n)H_n - 4 \approx 11.0$). The bound holds; Reed's asymptotic formula ($\approx 26.0$ here) is not accurate at this size because of lower-order terms.
4. Explain why total node depth equals the number of comparisons made by quicksort when pivots are taken in insertion order.
   **Solution.** In both processes, keys $x$ and $y$ are compared iff one of them is the first key chosen (inserted/pivoted) among all keys with values between them, inclusive; then that one is an ancestor of the other. Each comparison during insertion of $x$ is with one ancestor, so total comparisons = $\sum_x \text{depth}(x)$.
5. Why does the proof bound $E[Y_n]$ rather than $E[X_n]$ via $E[\max(X_{i-1},X_{n-i})] \le E[X_{i-1}] + E[X_{n-i}]$?
   **Solution.** For heights that inequality is far too weak: it yields $E[X_n] \le 1 + \frac2n\sum E[X_i]$, whose solution grows linearly. For exponential heights, $2^{\max(a,b)} \le 2^a + 2^b$ loses at most a factor 2, which becomes an additive constant after taking logarithms.
