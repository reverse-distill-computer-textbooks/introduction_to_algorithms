# Coin Changing

## What it is
Make change for `n` cents using the fewest coins. Problem 16-1 asks you to:
1. give a greedy algorithm for US coins (quarter, dime, nickel, penny) and prove it optimal;
2. show the greedy algorithm is also optimal when the coins are powers of an integer `c`: `c⁰, c¹, …, cᵏ`;
3. give a set of denominations (including a penny) for which greedy is **not** optimal — e.g. `{1, 3, 4}` for 6 cents (greedy: 4+1+1; optimal: 3+3);
4. give an `O(nk)` dynamic program that works for *any* denominations.

**Precise statement.** Denominations $d_1 < d_2 < \dots < d_k$ (positive integers, unlimited supply of each) and an amount $A$. Find non-negative integers $x_1, \dots, x_k$ with $\sum_i x_i d_i = A$ minimising $\sum_i x_i$. If $d_1 = 1$ a solution always exists; otherwise some amounts cannot be paid at all. A denomination system is called **canonical** when greedy is optimal for every amount.

## How it works
**Greedy:** take the largest coin not exceeding the remaining amount. For powers of `c`, an optimal solution uses fewer than `c` coins of each smaller denomination (otherwise `c` of them could be replaced by one larger coin), which forces it to agree with greedy.

**DP:** `best[v] = 1 + min_{coin ≤ v} best[v − coin]`.

```mermaid
flowchart LR
  v6["6¢"] -- "greedy: 4" --> v2["2¢"] --> v1["1¢"] --> v0["0¢"]
  v6 -- "DP: 3" --> v3["3¢"] -- "3" --> v0
```

### Pseudocode
```text
GREEDY-CHANGE(d[1..k], A)          // d sorted increasingly
  coins = []
  for i = k downto 1
      while A ≥ d[i]:  append d[i] to coins;  A = A - d[i]
  return coins if A == 0 else FAIL  // may fail without a 1-coin

DP-CHANGE(d[1..k], A)
  best[0] = 0
  for v = 1 to A
      best[v] = ∞
      for i = 1 to k
          if d[i] ≤ v and best[v - d[i]] + 1 < best[v]
              best[v] = best[v - d[i]] + 1;  pick[v] = d[i]
  if best[A] = ∞: return FAIL
  coins = [];  v = A
  while v > 0:  append pick[v];  v = v - pick[v]      // reconstruction
  return coins
```
Greedy can be written with division ($x_i = \lfloor A/d_i \rfloor$, $A = A \bmod d_i$), giving $O(k)$ arithmetic operations.

## Correctness
**DP (any denominations).** *Optimal substructure:* in an optimal way to pay $v > 0$, remove any one coin $d$; the rest pays $v - d$ and must be optimal for $v - d$ (otherwise a cheaper payment of $v-d$ plus the coin $d$ beats the optimum). Since some coin is in the solution, trying every $d \le v$ and taking the minimum gives exactly $\mathrm{best}[v]$. Values are computed in increasing $v$, so $\mathrm{best}[v-d]$ is ready. Equivalently, $\mathrm{best}[A]$ is the shortest path from $A$ to $0$ in the DAG whose edges subtract one coin.

**Greedy: the shape of a proof (shown here for the system {1, 2, 5, 10}).** The standard method is to bound how many small coins an optimal solution can contain, then show those small coins are worth less than the next denomination, so the count of the largest coin is forced.
* At most one 1 (two 1s → one 2). At most two 2s (three 2s = 6 → 5 + 1, fewer coins). Not two 2s together with a 1 (2+2+1 → 5). At most one 5 (5+5 → 10).
* So in an optimal solution the coins smaller than 10 are worth at most $5 + 2 + 2 = 9 < 10$. Hence an optimal solution uses exactly $\lfloor A/10 \rfloor$ tens — the same as greedy. Apply the same argument to the remainder with the coins below 5 (worth at most $2 + 2 = 4 < 5$) and so on. Greedy and the optimum coincide.

The same template (limit the small coins, compare with the next coin) proves optimality for other canonical systems, including the powers-of-$c$ case described above.

**Greedy can fail** whenever a larger coin "blocks" a better combination of middle coins: for $\{1,3,4\}$ and 6 greedy takes 4 and is then forced into 1+1. Always check a candidate system against the DP for small amounts before trusting greedy.

## Worked example
DP table for coins $\{1, 3, 4\}$, amounts 0–10:

| v | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| best[v] | 0 | 1 | 2 | 1 | 1 | 2 | 2 | 2 | 2 | 3 | 3 |
| pick[v] | – | 1 | 1 | 3 | 4 | 1 | 3 | 3 | 4 | 1 | 3 |

```text
best[6] = 1 + min(best[5], best[3], best[2]) = 1 + min(2, 1, 2) = 2   (coin 3)
best[7] = 1 + min(best[6], best[4], best[3]) = 1 + min(2, 1, 1) = 2   (coin 3: 3 + 4)
reconstruct 10: pick 3 → 7, pick 3 → 4, pick 4 → 0      10 = 3 + 3 + 4 (3 coins)
greedy on 10: 4, 4, 1, 1                                (4 coins)
```

US coins, 67¢: greedy gives 25, 25, 10, 5, 1, 1 (6 coins), which is optimal because the US system is canonical.

## Complexity
Greedy Θ(k) after sorting; DP Θ(n·k) for amount `n` and `k` denominations.

The DP uses Θ(n) space (the `best` and `pick` arrays). Θ(nk) is **pseudo-polynomial**: $n$ is a number whose input size is $\lg n$ bits, so the running time is exponential in the input length. (Deciding whether a system is canonical can itself be done in polynomial time in $k$, a known result beyond this course.)

## When to use it
Cash registers (most real currencies are "canonical", meaning greedy is optimal), and as the classic example of *when greedy fails*, motivating dynamic programming (cf. [0-1 knapsack](#/knapsack_01)).

Related DPs: the same recurrence with "unbounded" items is unbounded knapsack; [rod cutting](#/rod_cutting) has the same one-dimensional shape. Contrast with the greedy successes in [activity selection](#/activity_selection) and [Huffman codes](#/huffman).

## In this implementation
`greedy_change`, `dp_change` and `power_coins`; the tests verify greedy = DP for powers of 2…5 and the US system, and exhibit the `{1,3,4}` counterexample.

Both functions return the list of coins used, or `None` when the amount cannot be paid (e.g. `greedy_change([5, 10], 3)`); `power_coins(c, k)` builds $[c^0, \dots, c^k]$.

## Exam traps
* A counterexample to greedy must include the 1-coin if the question says so; otherwise greedy might simply *fail to pay*, which is a different failure (problem 5).
* Minimising the number of coins and **counting the number of ways** to pay are different DPs. For counting combinations, loop over coins in the *outer* loop; looping over amounts outside counts ordered sequences instead.
* $O(nk)$ is not polynomial in the input size; don't use the DP to argue the problem is in P for binary-encoded amounts.
* "Greedy works for US coins" does not mean it works after adding a coin: adding a 20¢ coin to {1, 5, 10, 25} breaks it (40 = 25+10+5 greedily, but 20+20 is better).

## Practice problems
1. Coins {1, 5, 6, 9}, amount 11. Compare greedy and DP.
   **Solution.** Greedy: 9, then 1, 1 → 3 coins. DP: $\mathrm{best}[11] = 1 + \min(\mathrm{best}[10], \mathrm{best}[6], \mathrm{best}[5], \mathrm{best}[2]) = 1 + \min(2, 1, 1, 2) = 2$, e.g. 5 + 6.
2. Is {1, 7, 10} canonical?
   **Solution.** No: for 14 greedy gives 10 + 1 + 1 + 1 + 1 (5 coins) while 7 + 7 uses 2.
3. In how many ways (unordered) can 5 be paid with {1, 2, 5}? Give the DP.
   **Solution.** $W[0] = 1$; for each coin $c$ in turn, for $v = c..5$: $W[v] \mathrel{+}= W[v-c]$. After coin 1: all ones. After coin 2: $W = 1,1,2,2,3,3$. After coin 5: $W[5] = 3 + W[0] = 4$. The four ways: 5; 2+2+1; 2+1+1+1; 1+1+1+1+1.
4. Prove that the DP's running time is Θ(Ak) and its space Θ(A), and explain why this does not make the problem polynomial-time when $A$ is part of the input.
   **Solution.** The outer loop runs $A$ times and the inner loop $k$ times with Θ(1) work, giving Θ(Ak); two arrays of length $A+1$ give Θ(A) space. The input encodes $A$ in about $\lg A$ bits, and $A = 2^{\lg A}$ is exponential in that length.
5. Coins {3, 5}, amount 9. What do greedy and DP do?
   **Solution.** Greedy takes 5, leaving 4, takes 3, leaving 1, and fails. The DP finds $\mathrm{best}[9] = \mathrm{best}[6] + 1 = \mathrm{best}[3] + 2 = 3$: 3 + 3 + 3. Without a 1-coin, greedy can fail even to find a solution.
