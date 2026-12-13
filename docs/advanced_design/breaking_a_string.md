# Breaking a String

## What it is
A language library offers an operation that splits a string at one position and costs time proportional to the **length of the string being split**. Given a string of `n` characters and `m` positions where it must be broken into pieces, in which order should the cuts be made to minimise the total cost? Problem 15-9 (3rd edition) asks for an `O(m³)` dynamic program.

**Precise statement.** Input: a length $n$ and cut positions $L = \{c_1 < c_2 < \dots < c_m\}$ with $0 < c_i < n$ (a cut at $c$ splits after character $c$). A cut applied to a current piece $[l, r]$ with $l < c < r$ costs $r - l$ and replaces the piece by $[l, c]$ and $[c, r]$. Output: an order of the $m$ cuts with minimum total cost. Any order is feasible, so there are $m!$ candidates.

## How it works
Add the endpoints `0` and `n` to the sorted cut positions, giving boundaries `b₀ < b₁ < … < b_{m+1}`. Let `C[i, j]` be the cheapest way to make all cuts strictly between `bᵢ` and `bⱼ`. The *first* cut in that segment, at `b_k`, costs the segment's length, and afterwards the two halves are independent:

`C[i, j] = (b_j − b_i) + min_{i<k<j} ( C[i, k] + C[k, j] )`,  `C[i, i+1] = 0`.

This is the same interval structure as [matrix-chain multiplication](#/matrix_chain) and [optimal BSTs](#/optimal_bst).

```mermaid
flowchart TB
  A["[0,20] cost 20"] -->|"cut at 10"| B["[0,10] cost 10"]
  A --> C["[10,20]"]
  B -->|"cut at 8"| D["[0,8] cost 8"]
  B --> E["[8,10]"]
  D -->|"cut at 2"| F["[0,2], [2,8]"]
```
For the book's example (length 20, cuts at 2, 8, 10) the best order costs 38, while cutting left to right costs 20+18+12 = 50.

### Pseudocode
```text
BREAK-STRING(n, L)                   // L = sorted cut positions, |L| = m
  b = [0] + L + [n]                  // b[0..m+1]
  for i = 0 to m:  C[i,i+1] = 0
  for len = 2 to m+1                 // number of gaps spanned
      for i = 0 to m+1-len
          j = i + len
          C[i,j] = ∞
          for k = i+1 to j-1         // first cut inside (b_i, b_j)
              q = C[i,k] + C[k,j]
              if q < C[i,j]:  C[i,j] = q;  s[i,j] = k
          C[i,j] = C[i,j] + (b[j] - b[i])
  return C[0,m+1], s

PRINT-ORDER(s, i, j)                 // preorder of the split tree
  if j - i ≥ 2
      k = s[i,j];  print b[k]
      PRINT-ORDER(s, i, k);  PRINT-ORDER(s, k, j)
```
Any order that performs a parent cut before the cuts inside its two halves is valid; preorder is one such order.

## Correctness
**Optimal substructure.** Consider any order of the cuts inside segment $(b_i, b_j)$ and let $b_k$ be the one performed first. It costs $b_j - b_i$ whatever happens later. Afterwards every remaining cut lies in exactly one of $(b_i, b_k)$ or $(b_k, b_j)$, and the cost of a cut depends only on the piece it is applied to, so the two halves are independent subproblems. If the work done on a half were not optimal for that half, replacing it by an optimal one would lower the total (cut-and-paste). Hence the optimum is $(b_j - b_i) + \min_k (C[i,k] + C[k,j])$.

**Overlapping subproblems.** Only $\binom{m+2}{2} = O(m^2)$ segments $(b_i, b_j)$ exist, but the recursion tree for all orders revisits them many times; tabulating by increasing segment length guarantees both halves are ready before they are needed.

**Tree view.** An order corresponds to a full binary tree whose leaves are the $m+1$ pieces in left-to-right order and whose internal nodes are cuts; the cost is $\sum_{\text{pieces}} (\text{length}) \times (\text{depth})$. Read backwards, cutting is *merging adjacent pieces* at cost equal to the merged length — an "alphabetic" variant of [Huffman coding](#/huffman) in which only neighbours may be merged.

## Worked example
String length 12, cuts at 3, 5, 9 (my own instance). Boundaries $b = (0, 3, 5, 9, 12)$.

```text
len 2:  C[0,2] (0..5)  = 5 + 0 = 5        (only cut 3)
        C[1,3] (3..9)  = 6 + 0 = 6        (only cut 5)
        C[2,4] (5..12) = 7 + 0 = 7        (only cut 9)
len 3:  C[0,3] (0..9)  = 9 + min(C01+C13, C02+C23) = 9 + min(6, 5) = 14   k → cut 5
        C[1,4] (3..12) = 9 + min(C12+C24, C13+C34) = 9 + min(7, 6) = 15   k → cut 9
len 4:  C[0,4] (0..12) = 12 + min(C01+C14, C02+C24, C03+C34)
                       = 12 + min(15, 12, 14) = 24                       k → cut 5
order: cut 5 (cost 12), then cut 3 in [0,5] (cost 5), then cut 9 in [5,12] (cost 7)
total 12 + 5 + 7 = 24
```
Check by brute force over all $3! = 6$ orders: (3,5,9) 28, (3,9,5) 27, (5,3,9) 24, (5,9,3) 24, (9,3,5) 27, (9,5,3) 26. The minimum is 24, reached by both orders that start with 5.

## Complexity
`Θ(m³)` time, `Θ(m²)` space.

There are Θ(m²) table entries and each minimises over $O(m)$ split points: $\sum_{len} (m+2-len)(len-1) = Θ(m^3)$. Note the running time is independent of $n$ (only the cut positions matter), so it is truly polynomial, not pseudo-polynomial. *Companion material:* because the segment cost $b_j - b_i$ satisfies the quadrangle inequality, Knuth's speed-up (restricting $k$ to between $s[i,j-1]$ and $s[i+1,j]$) brings this down to Θ(m²).

## When to use it
Planning splits of ropes/files/arrays with linear-cost splits, divide-and-conquer scheduling, and any problem whose optimal solution is a binary tree over a sequence.

## In this implementation
The DP also reconstructs an optimal order; tests compare with exhaustive search over **all** cut orders (up to 6 cuts) and verify the reported order's cost by simulation.

`break_string(n, cuts)` returns `(cost, order)` with the order produced by a preorder walk of the split table (for the example above: `[5, 3, 9]`); `cost_of_order(n, order)` simulates any order and raises an error for a position that is not strictly inside a current piece.

## Exam traps
* The cost of a cut is the length of the **current piece**, not of the original string and not of the smaller part.
* Remember to add the sentinel boundaries 0 and $n$; without them the outermost segment has no length.
* Base case is $C[i,i+1] = 0$ (no cut inside an elementary piece), not $b_{i+1} - b_i$.
* Greedy rules ("cut nearest the middle", "cut left to right") are not optimal in general; Huffman is not either, because it may merge pieces that are not adjacent (problem 3).
* The answer depends only on the gaps between cut positions; fill the table by increasing segment length so subproblems are ready.

## Practice problems
1. A string of length 16 must be cut at 4, 8 and 12. Find the optimal cost.
   **Solution.** Boundaries $(0,4,8,12,16)$. Length-2 segments cost 8 each. $C[0,3] = 12 + \min(0+8, 8+0) = 20$, similarly $C[1,4] = 20$. $C[0,4] = 16 + \min(C_{01}+C_{14}, C_{02}+C_{24}, C_{03}+C_{34}) = 16 + \min(20, 16, 20) = 32$: cut 8 first (16), then 4 and 12 (8 each).
2. Length 10 with cuts at 1, 2, 3, 4. Compute the optimum and an optimal order.
   **Solution.** $b = (0,1,2,3,4,10)$. Length 2: $C_{02} = 2, C_{13} = 2, C_{24} = 2, C_{35} = 7$. Length 3: $C_{03} = 3 + 2 = 5$, $C_{14} = 3 + 2 = 5$, $C_{25} = 8 + \min(0+7, 2+0) = 10$. Length 4: $C_{04} = 4 + \min(5, 2+2, 5) = 8$; $C_{15} = 9 + \min(10, 2+7, 5+0) = 14$. Full: $C_{05} = 10 + \min(C_{01}+C_{15}, C_{02}+C_{25}, C_{03}+C_{35}, C_{04}+C_{45}) = 10 + \min(14, 12, 12, 8) = 18$. Order: cut 4 (10), then 2 in [0,4] (4), then 1 and 3 (2 each): $10+4+2+2 = 18$.
3. Pieces must come out with lengths 1, 5, 1 (cuts at 1 and 6 in a string of length 7). Compare the true optimum with what Huffman's algorithm on the multiset {1, 5, 1} would report.
   **Solution.** Either cut first costs 7 and the second costs 6, so the optimum is 13. Huffman would merge the two 1s (cost 2) and then everything (cost 7), total 9 — but that merges non-adjacent pieces, which no cutting order can realise. Huffman only gives a lower bound here.
4. How many cutting orders are there for $m$ cuts, and how many distinct table entries does the DP use?
   **Solution.** $m!$ orders (several may have equal cost). The DP uses one entry per pair $0 \le i < j \le m+1$, i.e. $\binom{m+2}{2}$ entries, of which $m+1$ are base cases.
