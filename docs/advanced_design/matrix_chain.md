# Matrix-Chain Multiplication

## What it is
Matrix multiplication is associative, but the order matters enormously: multiplying a `10×100`, `100×5` and `5×50` matrix as `(AB)C` costs 7 500 scalar multiplications, whereas `A(BC)` costs 75 000. Given dimensions `p₀,p₁,…,pₙ` (matrix `A_i` is `p_{i−1}×p_i`) find the parenthesization with minimum cost. We only decide the *order*; no matrices are multiplied.

**Cost model.** Multiplying a $p \times q$ matrix by a $q \times r$ matrix with the standard algorithm takes $pqr$ scalar multiplications and yields a $p \times r$ matrix. Two matrices are *compatible* only if the inner dimensions agree, which is why a chain is described by the single sequence $p_0, \dots, p_n$. A product is *fully parenthesized* if it is a single matrix or the product of two fully parenthesized products, surrounded by parentheses.

## How it works
Optimal substructure: if the best split of `A_i…A_j` is at `k`, then both sub-chains are parenthesised optimally, giving

`m[i,j] = min_{i≤k<j} ( m[i,k] + m[k+1,j] + p_{i−1}·p_k·p_j )`.

Fill the table by increasing chain length; store the best `k` in `s[i,j]` to print the solution.

```mermaid
flowchart TB
  A["A1..A6"] --> L["A1..A3"]
  A --> R["A4..A6"]
  L --> L1["A1"]
  L --> L2["A2 A3"]
  R --> R1["A4 A5"]
  R --> R2["A6"]
```
Example (Figure 15.5): `p = ⟨30,35,15,5,10,20,25⟩` → `m[1,6] = 15125`, order `((A1(A2A3))((A4A5)A6))`.

The term $p_{i-1} p_k p_j$ is the cost of the *last* multiplication: $A_{i..k}$ is $p_{i-1} \times p_k$ and $A_{k+1..j}$ is $p_k \times p_j$. Base case $m[i,i] = 0$.

### Pseudocode
```text
MATRIX-CHAIN-ORDER(p[0..n])
  for i = 1 to n: m[i,i] = 0
  for len = 2 to n                         // chain length
      for i = 1 to n - len + 1
          j = i + len - 1
          m[i,j] = ∞
          for k = i to j - 1               // position of the last multiplication
              q = m[i,k] + m[k+1,j] + p[i-1]·p[k]·p[j]
              if q < m[i,j]
                  m[i,j] = q;  s[i,j] = k
  return m, s

PRINT-PARENS(s, i, j)
  if i == j: print "A" i
  else print "(" ; PRINT-PARENS(s, i, s[i,j]) ; PRINT-PARENS(s, s[i,j]+1, j) ; print ")"
```
The fill order matters: `m[i,k]` and `m[k+1,j]` are shorter chains, so they are already final when `m[i,j]` is computed.

## Correctness
**Cut-and-paste.** Suppose an optimal parenthesization of $A_{i..j}$ ($i<j$) splits last between $A_k$ and $A_{k+1}$. Its cost is (cost of the parenthesization it uses for $A_{i..k}$) + (cost for $A_{k+1..j}$) + $p_{i-1}p_kp_j$. If the prefix's parenthesization were not optimal, substituting an optimal one changes nothing else and lowers the total — contradiction. Same for the suffix. Hence $m[i,j] = m[i,k]+m[k+1,j]+p_{i-1}p_kp_j$ for the optimal $k$, and minimising over all $k$ finds it. The two subproblems are *independent* (they share no matrix), which is what makes cut-and-paste legal.

**Overlapping subproblems.** There are only $\binom{n}{2} + n = \Theta(n^2)$ distinct subchains $A_{i..j}$, but the plain recursion revisits them exponentially often. Writing $T(L)$ for the number of calls on a chain of length $L$: $T(1)=1$ and $T(L) = 1 + 2\sum_{k=1}^{L-1} T(k)$, so $T(L) - T(L-1) = 2T(L-1)$ and $T(L) = 3^{L-1}$. (Measured: 1, 3, 9, 27, 81, 243 calls for $L = 1..6$.)

**Counting parenthesizations.** $P(1) = 1$, $P(n) = \sum_{k=1}^{n-1} P(k)P(n-k)$, whose solution is the Catalan number $P(n) = C_{n-1} = \frac{1}{n}\binom{2n-2}{n-1}$: 1, 1, 2, 5, 14, 42, … for $n = 1..6$.

## Running time
The triple loop does, for each pair $i<j$, $j-i$ iterations:
$$\sum_{len=2}^{n} (n - len + 1)(len - 1) = \frac{n^3 - n}{6} = \Theta(n^3).$$
Space: two $n \times n$ tables, $\Theta(n^2)$. Memoized top-down has the same bounds.

## Worked example
Chain of five matrices (my own): $p = \langle 4, 10, 3, 12, 20, 7 \rangle$, i.e. $A_1: 4\times10$, $A_2: 10\times3$, $A_3: 3\times12$, $A_4: 12\times20$, $A_5: 20\times7$.

Length 2: $m[1,2] = 4\cdot10\cdot3 = 120$, $m[2,3] = 10\cdot3\cdot12 = 360$, $m[3,4] = 3\cdot12\cdot20 = 720$, $m[4,5] = 12\cdot20\cdot7 = 1680$.

Length 3:
- $m[1,3] = \min(0 + 360 + 4\cdot10\cdot12,\ 120 + 0 + 4\cdot3\cdot12) = \min(840, 264) = 264$, $s=2$.
- $m[2,4] = \min(0 + 720 + 10\cdot3\cdot20,\ 360 + 0 + 10\cdot12\cdot20) = \min(1320, 2760) = 1320$, $s=2$.
- $m[3,5] = \min(0 + 1680 + 3\cdot12\cdot7,\ 720 + 0 + 3\cdot20\cdot7) = \min(1932, 1140) = 1140$, $s=4$.

Length 4: $m[1,4] = 1080$ ($s=2$), $m[2,5] = 1350$ ($s=2$).

Length 5, the answer:

| $k$ | $m[1,k] + m[k+1,5] + p_0 p_k p_5$ | total |
|---|---|---|
| 1 | $0 + 1350 + 4\cdot10\cdot7$ | 1630 |
| 2 | $120 + 1140 + 4\cdot3\cdot7$ | **1344** |
| 3 | $264 + 1680 + 4\cdot12\cdot7$ | 2280 |
| 4 | $1080 + 0 + 4\cdot20\cdot7$ | 1640 |

So $m[1,5] = 1344$ with $s[1,5]=2$; then $s[3,5] = 4$, $s[3,4]=3$, giving $((A_1A_2)((A_3A_4)A_5))$. Check by direct costing: $A_1A_2$: 120; $A_3A_4$: 720 ($3\times20$); times $A_5$: $3\cdot20\cdot7=420$ ($3\times7$); final $4\cdot3\cdot7 = 84$. Total $120+720+420+84 = 1344$. ✓

## Complexity
Θ(n³) time, Θ(n²) space. The number of parenthesizations is the Catalan number `C_{n−1} = Ω(4ⁿ/n^{3/2})`, so brute force is hopeless. (Hu–Shing gives O(n lg n).)

## When to use it
Optimising chained matrix products in numerical libraries and tensor contractions, query-plan join ordering, and any "interval DP" ([optimal BST](#/optimal_bst), [polygon triangulation](#/polygon_triangulation), parsing).

## In this implementation
Bottom-up `matrix_chain_order`, `optimal_parens`, a memoized version and the exponential recursion; all three costs are compared on random chains.

`matrix_chain_order(p)` returns 1-based tables `m` and `s`, filled by increasing chain length with a strict `<` test (the smallest optimal `k` is kept), exactly as in the pseudocode above.

## Exam traps
- The split cost is $p_{i-1}p_kp_j$, **not** $p_{i-1}p_ip_j$ or $p_ip_kp_j$. Check: the left factor has $p_{i-1}$ rows, the right has $p_j$ columns, the shared dimension is $p_k$.
- Filling row by row ($i = 1..n$, $j = i..n$) reads $m[k+1,j]$ before it is ready. Fill by chain length, or by $i$ decreasing.
- The greedy "multiply the cheapest adjacent pair first" or "split where $p_k$ is smallest" rules are not optimal in general.
- The answer is a *cost and an order*, not a product matrix; the algorithm never touches matrix entries.
- Number of parenthesizations is $C_{n-1}$, not $C_n$ (5 matrices → 14 orders).

## Practice problems
1. Find the optimal cost and parenthesization for $p = \langle 5, 4, 6, 2, 7 \rangle$.
   **Solution.** $m[1,2] = 5\cdot4\cdot6 = 120$, $m[2,3] = 4\cdot6\cdot2=48$, $m[3,4] = 6\cdot2\cdot7 = 84$. $m[1,3] = \min(0+48+5\cdot4\cdot2,\ 120+0+5\cdot6\cdot2) = \min(88, 180) = 88$ ($s=1$). $m[2,4] = \min(0+84+4\cdot6\cdot7,\ 48+0+4\cdot2\cdot7) = \min(252, 104) = 104$ ($s=3$). $m[1,4] = \min(0 + 104 + 5\cdot4\cdot7,\ 120 + 84 + 5\cdot6\cdot7,\ 88 + 0 + 5\cdot2\cdot7) = \min(244, 414, 158) = 158$, $s=3$. Order $((A_1(A_2A_3))A_4)$, cost 158.
2. How many entries $m[i,j]$ with $i \le j$ does the table have for $n = 6$, and how many inner-loop iterations are executed?
   **Solution.** $n(n+1)/2 = 21$ entries. Iterations $(n^3 - n)/6 = (216 - 6)/6 = 35$.
3. Prove $T(L) = 3^{L-1}$ for the number of calls of the plain recursion.
   **Solution.** A call on length $L \ge 2$ makes, for each $k = 1..L-1$, one call of length $k$ and one of length $L-k$, so $T(L) = 1 + \sum_{k=1}^{L-1}(T(k) + T(L-k)) = 1 + 2\sum_{k=1}^{L-1} T(k)$. Then $T(L) - T(L-1) = 2T(L-1)$ for $L \ge 3$, and $T(2) = 3 = 3T(1)$. By induction $T(L) = 3^{L-1}$.
4. Give a chain of three matrices where $(A_1A_2)A_3$ is at least 10 times cheaper than $A_1(A_2A_3)$.
   **Solution.** $p = \langle 1, 10, 1, 10 \rangle$. $(A_1A_2)A_3$: $1\cdot10\cdot1 + 1\cdot1\cdot10 = 20$. $A_1(A_2A_3)$: $10\cdot1\cdot10 + 1\cdot10\cdot10 = 200$. Ratio 10.
5. Explain why the subproblems of matrix-chain need two indices while rod cutting needs one.
   **Solution.** Removing the last multiplication leaves *two* sub-chains, a prefix and a suffix, so interior intervals $A_{i..j}$ arise. Rod cutting peels off one uncut piece and leaves a single prefix, so lengths alone suffice.
