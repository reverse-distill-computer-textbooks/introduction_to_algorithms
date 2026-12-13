# Subset Sum

## What it is
Given a set of integers `S` and a target `t`, is there a subset summing to exactly `t`? The decision problem is **NP-complete** (Theorem 34.15, by reduction from 3-CNF-SAT) — and yet "easy" for small numbers, a standard example of a **pseudo-polynomial** algorithm.

**Language.** SUBSET-SUM $= \{\langle S, t\rangle : S \subset \mathbb{N}$ finite, $\exists S' \subseteq S$ with $\sum_{s \in S'} s = t\}$, numbers written in **binary**. It is in NP: the certificate is $S'$ (a list of indices), checked by one addition pass ([verifier](#/np_verification)).

## How it works
* **Dynamic programming** `R[i][s]` = "some subset of the first `i` numbers sums to `s`": `R[i][s] = R[i−1][s] ∨ R[i−1][s − xᵢ]`. Time and space `O(n·t)`. The input encodes `t` in `lg t` bits, so `t` is *exponential* in the input size — that's why this does not contradict NP-completeness.
* **Meet in the middle**: split `S` into two halves, list all `2^{n/2}` subset sums of each, sort, and find a pair summing to `t` with two pointers: `O(2^{n/2}·n)` time — a square-root speed-up over brute force.
* **Approximation:** the [FPTAS](#/approx_subset_sum) trades exactness for polynomial time in `n` and `1/ε`.

```mermaid
flowchart LR
  A["left half sums (sorted ↑)"] -- "i →" --> M{"a + b vs t"}
  B["right half sums (sorted)"] -- "← j" --> M
  M -- "< t" --> I["i++"]
  M -- "> t" --> J["j--"]
  M -- "= t" --> F(["solution"])
```

### DP pseudocode and correctness
```text
SUBSET-SUM-DP(x[1..n], t)
  R[0][0] = TRUE; R[0][s] = FALSE for s = 1..t
  for i = 1 to n:
      for s = 0 to t:
          R[i][s] = R[i-1][s] or (x[i] ≤ s and R[i-1][s - x[i]])
  if not R[n][t]: return NONE
  S' = ∅; s = t
  for i = n downto 1:                 // walk back through the table
      if not R[i-1][s]: S' = S' ∪ {i}; s = s - x[i]
  return S'
```
Claim: $R[i][s]$ is true iff some subset of $x_1..x_i$ sums to $s$. Induction on $i$: a subset of the first $i$ numbers either omits $x_i$ (sum $s$ from the first $i-1$) or contains it (sum $s - x_i$ from the first $i-1$). The walk-back takes $x_i$ exactly when $s$ is not reachable without it, so it always stays on true entries and ends at $s = 0$.

### Why SUBSET-SUM is NP-hard (3-CNF-SAT ≤ₚ SUBSET-SUM)
Given $\varphi$ with variables $x_1..x_n$ and clauses $C_1..C_k$, build decimal numbers with $n + k$ digits — one digit per variable, then one per clause:
* for each variable $x_i$: $v_i$ has a 1 in digit $x_i$ and a 1 in digit $C_j$ for every clause containing $x_i$; $v_i'$ likewise for clauses containing $\lnot x_i$;
* for each clause $C_j$: slack numbers $s_j$ (a 1 in digit $C_j$) and $s_j'$ (a 2 in digit $C_j$);
* target $t$: 1 in every variable digit, 4 in every clause digit.

A column holds at most $1 + 1 = 2$ (variable digit) or $3 + 1 + 2 = 6$ (clause digit), so additions never **carry** and each digit can be read independently.
*(⇒)* From a satisfying assignment take $v_i$ if $x_i$ is true, else $v_i'$. Each variable digit is 1; clause digit $j$ receives 1, 2 or 3 from true literals and is topped up to 4 with $s_j + s_j'$ (3), $s_j'$ (2) or $s_j$ (1).
*(⇐)* Variable digit $= 1$ forces exactly one of $v_i, v_i'$: read it as the assignment. Slacks add at most 3 to a clause digit, so at least one chosen literal number has a 1 there: every clause has a true literal.
The construction writes $2n + 2k$ numbers of $n + k$ digits: polynomial. (The book additionally assumes no clause contains both $x_i$ and $\lnot x_i$ and every variable occurs somewhere, which keeps all numbers distinct.)

## Worked example
**DP.** $x = (4, 6, 7, 9)$, $t = 13$. Reachable sums ($\le 13$) after each row:

| $i$ | adds | reachable $s$ |
|---|---|---|
| 0 | — | 0 |
| 1 | 4 | 0, 4 |
| 2 | 6 | 0, 4, 6, 10 |
| 3 | 7 | 0, 4, 6, 7, 10, 11, 13 |
| 4 | 9 | 0, 4, 6, 7, 9, 10, 11, 13 |

$R[4][13]$ is true. Walk back: $R[3][13]$ true → skip 9; $R[2][13]$ false → take 7, $s = 6$; $R[1][6]$ false → take 6, $s = 0$; $R[0][0]$ true → skip 4. Answer $\{6, 7\}$, exactly what `dp` returns (indices `[1, 2]`). The other solution $\{4, 9\}$ is found by meet-in-the-middle.

**Meet in the middle.** $x = (5, 8, 11, 14, 17, 20)$, $t = 36$. Left sums of $\{5,8,11\}$: $0,5,8,11,13,16,19,24$. Right sums of $\{14,17,20\}$: $0,14,17,20,31,34,37,51$. Two pointers ($i$ at the left start, $j$ at the right end): $0+51$, $0+37$ too big → $j$ down; $0+34 < 36$ → $i$ up; $5+34 = 39$ → $j$ down; $5+31 = 36$ ✓ → $\{5, 14, 17\}$. Eight + eight sums instead of 64 subsets.

**Reduction.** $\varphi = (x_1 \lor \lnot x_2 \lor x_3)(\lnot x_1 \lor \lnot x_2 \lor \lnot x_3)$, digits $x_1 x_2 x_3 C_1 C_2$:

| | number | | number |
|---|---|---|---|
| $v_1$ | 10010 | $v_1'$ | 10001 |
| $v_2$ | 01000 | $v_2'$ | 01011 |
| $v_3$ | 00110 | $v_3'$ | 00101 |
| $s_1$ | 00010 | $s_1'$ | 00020 |
| $s_2$ | 00001 | $s_2'$ | 00002 |

Target 11144. Assignment all false: $v_1' + v_2' + v_3' = 11113$; clause 1 has one true literal → add $s_1 + s_1'$; clause 2 has three → add $s_2$: total $11144$ ✓. Exhaustive search finds exactly 6 subsets hitting 11144 — one per satisfying assignment of $\varphi$ (6 of the 8 assignments satisfy it), since the slacks are forced once the literals are chosen.

## Complexity
Exhaustive `Θ(2ⁿ)`; DP `Θ(nt)`; meet-in-the-middle `Θ(2^{n/2})`. Strongly NP-complete problems (e.g. [clique](#/np_reductions)) have no pseudo-polynomial algorithm unless P = NP.
The DP uses $\Theta(nt)$ space as written (this module keeps the table to reconstruct the subset); a single row of $t+1$ booleans suffices for the yes/no answer if $s$ is scanned downward. Meet-in-the-middle needs $\Theta(2^{n/2})$ space; with $b$-bit numbers the input size is about $nb$, while $t$ may be near $2^b$ — so $\Theta(nt)$ is exponential in $b$.

## When to use it
Partition and knapsack-type budgeting ([0-1 knapsack](#/knapsack_01) is a generalisation), cryptographic knapsack systems (broken), load balancing, change-making with exact totals.

## In this implementation
All three solvers return an index set that is validated with the NP verifier; 300 random instances are cross-checked for agreement. The DP handles non-negative numbers and returns `None` for a negative target.

## Exam traps
* "$O(nt)$ is polynomial" — only in the numeric *value* $t$, not in the input length $\Theta(n \lg t)$. Written in unary the problem is in P.
* The reduction relies on **no carries**; base 10 works because no column exceeds 6. A careless base-2 version breaks.
* Forgetting the slack numbers, or giving a clause digit target 3 with slacks 1 and 1, lets clauses with no true literal sneak through or makes satisfied clauses unreachable.
* Subset sum is *weakly* NP-complete; that is why an FPTAS exists. Strongly NP-hard problems admit no FPTAS unless P = NP.

## Practice problems
1. Fill the DP for $x = (3, 5, 8)$, $t = 11$ and list all solutions.
   **Solution.** Rows: $\{0\}$; $\{0,3\}$; $\{0,3,5,8\}$; $\{0,3,5,8,11\}$ (adding 8 gives 8, 11; 13 and 16 exceed $t$). $R[3][11]$ true; walk back: $R[2][11]$ false → take 8, $s = 3$; $R[1][3]$ true → skip 5; $R[0][3]$ false → take 3. Solution $\{3, 8\}$, the only one.
2. Show PARTITION (split a multiset into two halves of equal sum) is NP-complete.
   **Solution.** In NP (certificate: one half). SUBSET-SUM ≤ₚ PARTITION: with $\sigma = \sum S$ and $0 \le t \le \sigma$, add $a = 2\sigma - t$ and $b = \sigma + t$. The new total is $4\sigma$, so each half is $2\sigma$; $a + b = 3\sigma > 2\sigma$ puts them on opposite sides, and the side with $a$ needs elements of $S$ summing to $t$. Conversely a subset summing to $t$ plus $a$ forms one half. (Checked by brute force on 400 random instances.)
3. In the reduction, how many numbers and digits does a formula with 10 variables and 40 clauses produce?
   **Solution.** $2 \cdot 10 + 2 \cdot 40 = 100$ numbers, each with $10 + 40 = 50$ decimal digits; the target is $1^{10}4^{40}$ — polynomial in the formula size, even though the numbers themselves are around $10^{49}$.
