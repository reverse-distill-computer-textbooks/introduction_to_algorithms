# 0-1 Knapsack

## What it is
A thief finds `n` items; item `i` is worth `v_i` dollars and weighs `w_i`. The knapsack holds at most weight `W`. Choose a subset (each item taken whole or left) maximising value. Section 16.2 contrasts this **0-1 knapsack**, which needs dynamic programming and is NP-hard, with the [fractional knapsack](#/fractional_knapsack), which a greedy rule solves.

**Precise statement.** Input: positive integer weights $w_1..w_n$, values $v_1..v_n \ge 0$, integer capacity $W$. Output: $S \subseteq \{1..n\}$ maximising $\sum_{i \in S} v_i$ subject to $\sum_{i \in S} w_i \le W$. There are $2^n$ subsets. The decision version ("is there a subset of value $\ge V$?") is NP-complete, since [subset sum](#/subset_sum_np) is the special case $v_i = w_i$.

## How it works
`V[i, c]` = best value using the first `i` items with capacity `c`:

`V[i,c] = max( V[i−1, c],  V[i−1, c−w_i] + v_i )`  (second option only if `w_i ≤ c`).

The table has `(n+1)(W+1)` entries; trace back from `V[n, W]` to find the chosen set.

```mermaid
flowchart LR
  A["V[i-1][c]  (skip item i)"] --> M["V[i][c] = max"]
  B["V[i-1][c-w_i] + v_i  (take item i)"] --> M
```
Greedy-by-ratio fails: with items (10 lb, \$60), (20 lb, \$100), (30 lb, \$120) and `W = 50`, taking the best ratio first gives \$160, but the optimum is \$220 (items 2 and 3).

Base cases: $V[0,c] = 0$ for all $c$ (no items, no value).

### Pseudocode
```text
KNAPSACK-01(w[1..n], v[1..n], W)
  for c = 0 to W: V[0,c] = 0
  for i = 1 to n
      for c = 0 to W
          V[i,c] = V[i-1,c]                          // skip item i
          if w[i] <= c and V[i-1,c-w[i]] + v[i] > V[i,c]
              V[i,c] = V[i-1,c-w[i]] + v[i]          // take item i
  // reconstruction
  c = W;  S = ∅
  for i = n downto 1
      if V[i,c] != V[i-1,c]:  S = S ∪ {i};  c = c - w[i]
  return V[n,W], S

KNAPSACK-ONE-ROW(w, v, W)            // value only, Θ(W) space
  A[0..W] = 0
  for i = 1 to n
      for c = W downto w[i]          // DOWNWARD: each item used at most once
          A[c] = max(A[c], A[c-w[i]] + v[i])
  return A[W]
```
Running the inner loop *upward* instead lets item $i$ be reused within the same pass, which solves the **unbounded** knapsack.

## Correctness
**Optimal substructure.** Let $S$ be optimal for items $1..i$ and capacity $c$. If $i \notin S$, then $S$ is a feasible solution for items $1..i-1$ and capacity $c$, and it must be optimal there (a better one would also be feasible for the bigger problem). If $i \in S$, then $S \setminus \{i\}$ is feasible for items $1..i-1$ with capacity $c - w_i$, and must be optimal there, otherwise swapping in a better set and adding $i$ back beats $S$. So $V[i,c]$ is the larger of the two cases.

**Why greedy fails and DP is needed.** The greedy choice "take the best value/weight ratio" can leave unusable capacity; the decision for item $i$ depends on how much room remains, which is exactly why capacity is part of the DP state. In the fractional version leftover room is filled by a fraction of the next item, so greedy is optimal there.

**Reconstruction invariant.** At step $i$, $V[i,c]$ is the optimum for the current residual capacity $c$; if it differs from $V[i-1,c]$, item $i$ must be in every optimal solution of that subproblem, so taking it and reducing $c$ keeps the invariant.

## Running time
$(n+1)(W+1)$ entries, $O(1)$ each: $\Theta(nW)$ time and space; $\Theta(W)$ space for the one-row version (value only). This is **pseudo-polynomial**: the input size is about $n \log W$ bits, and $W = 2^{\log W}$ is exponential in that. Doubling the number of bits in $W$ squares the running time. An alternative DP indexes by value: $M[i,u]$ = minimum weight achieving value exactly $u$, in $\Theta(n \sum v_i)$ time — the basis of the knapsack FPTAS (round values down, then run this DP).

## Worked example
Items (my own), as (weight, value): 1 = (2, 3), 2 = (3, 4), 3 = (4, 5), 4 = (5, 8); capacity $W = 7$.

```text
 c:        0  1  2  3  4  5  6  7
 i=0       0  0  0  0  0  0  0  0
 i=1 (2,3) 0  0  3  3  3  3  3  3
 i=2 (3,4) 0  0  3  4  4  7  7  7
 i=3 (4,5) 0  0  3  4  5  7  8  9
 i=4 (5,8) 0  0  3  4  5  8  8 11
```
Sample entries: $V[2,5] = \max(V[1,5], V[1,2] + 4) = \max(3, 7) = 7$. $V[3,7] = \max(V[2,7], V[2,3] + 5) = \max(7, 9) = 9$. $V[4,7] = \max(V[3,7], V[3,2] + 8) = \max(9, 11) = 11$.

Traceback from $(4,7)$: $11 \ne 9$, take item 4, $c = 2$. $V[3,2] = V[2,2] = 3$, skip 3. $V[2,2] = V[1,2]$, skip 2. $V[1,2] = 3 \ne V[0,2] = 0$, take item 1, $c = 0$. Answer: items {1, 4}, weight $2+5 = 7$, value $3+8 = 11$. ✓ (Brute force over all 16 subsets agrees.)

## Complexity
Θ(nW) time — **pseudo-polynomial** because `W` is exponential in its bit-length (the problem is NP-hard; see [subset sum](#/subset_sum_np) and its [FPTAS](#/approx_subset_sum)).

## When to use it
Resource budgeting, cargo loading, portfolio selection with small integer budgets.

When $W$ is huge but $n$ is small (say $n \le 40$), meet-in-the-middle over $2^{n/2}$ subsets of each half beats the DP; when values are small, use the value-indexed DP.

## In this implementation
Table-based DP with item reconstruction, plus an unbounded-knapsack variant. Randomised tests compare against exhaustive subset enumeration.

`knapsack_01(items, cap)` takes `(weight, value)` pairs and returns the best value and the 0-based indices chosen, using the traceback above; `knapsack_unbounded` uses a single array with capacity in the outer loop, so items may repeat.

## Exam traps
- Calling $\Theta(nW)$ "polynomial": it is polynomial in the *value* $W$, not in the input length.
- In the one-row version the capacity loop must run **downward** for 0-1; upward gives the unbounded variant.
- Greedy by ratio is optimal only for the fractional problem. Greedy by highest value or lowest weight also fails.
- Forgetting the guard $w_i \le c$ (negative index).
- Reconstruction must compare $V[i,c]$ with $V[i-1,c]$ at the *current* residual $c$, not at $W$.

## Practice problems
1. Items (1, 1), (3, 4), (4, 5), (5, 7) as (weight, value), $W = 7$. Find the optimum and show that greedy-by-ratio misses it.
   **Solution.** Ratios: 1, 1.33, 1.25, 1.4. Greedy takes (5,7), then only weight 2 remains: it adds (1,1). Total 8. DP: the pair (3,4)+(4,5) has weight 7 and value 9; other feasible sets: (5,7)+(1,1) = 8, (1,1)+(3,4) = 5, (1,1)+(4,5) = 6, and every three-item set weighs at least $1+3+4 = 8 > 7$. Optimum **9**.
2. With the worked example's items and $W = 7$, what does the unbounded knapsack return?
   **Solution.** Candidates: (5,8)+(2,3) = 11 at weight 7; (2,3)×2+(3,4) = 10; (3,4)+(4,5) = 9; (2,3)×3 = 9 at weight 6. Best is 11, the same as 0-1 here.
3. Why does the one-row 0-1 update iterate $c$ from $W$ down to $w_i$?
   **Solution.** When $A[c]$ is updated it reads $A[c - w_i]$. Going downward, $A[c - w_i]$ has not yet been updated in this pass, so it still holds the row-$(i-1)$ value, matching $V[i-1, c - w_i]$. Going upward it might already include item $i$, allowing a second copy.
4. An instance has $n = 50$ items and $W = 10^{12}$. Is the table DP practical? Suggest an alternative.
   **Solution.** No: $50 \times 10^{12}$ cells. If the values are small integers use the value-indexed DP ($\Theta(n \sum v_i)$); otherwise meet-in-the-middle ($2^{25} \approx 3.4 \times 10^7$ subsets per half, sort one side by weight with prefix maxima, binary-search for each subset of the other) or an FPTAS for an approximate answer.
5. Prove that the decision version of 0-1 knapsack is NP-hard.
   **Solution.** Reduce from subset sum (given integers $a_i$ and target $t$, is there a subset summing to $t$?). Set $w_i = v_i = a_i$, $W = t$, and ask for value $\ge t$. A subset of weight $\le t$ and value $\ge t$ has sum exactly $t$, and conversely. The reduction is linear time.
