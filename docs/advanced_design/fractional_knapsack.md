# Fractional Knapsack

## What it is
The **fractional knapsack** problem is the "divisible goods" version of [0-1 knapsack](#/knapsack_01): the thief may take any fraction of an item (gold dust rather than gold bars). Section 16.2 uses the pair to illustrate when a greedy strategy works and when dynamic programming is required.

**Precise statement.** Items $i = 1..n$ with weight $w_i > 0$ and value $v_i \ge 0$, capacity $W$. Choose fractions $0 \le x_i \le 1$ with $\sum_i x_i w_i \le W$ maximising $\sum_i x_i v_i$. The *value density* (ratio) of item $i$ is $r_i = v_i / w_i$. In the 0-1 version each $x_i \in \{0, 1\}$. Fractional knapsack is a linear program; 0-1 knapsack is its integer version and is NP-hard.

## How it works
Greedy rule: sort items by value per unit weight `vᵢ/wᵢ` (descending) and take as much of each as will fit.

**Why it is optimal:** suppose an optimal solution leaves some of a higher-ratio item while carrying a lower-ratio one; swapping a small weight `δ` from the lower to the higher item strictly increases value (greedy-choice property) — an exchange argument.

```mermaid
flowchart LR
  A["items sorted by v/w:<br/>$6/lb · $5/lb · $4/lb"] --> B["take all of item 1 (10 lb)"]
  B --> C["take all of item 2 (20 lb)"]
  C --> D["take 20/30 of item 3"]
  D --> E["value $240 (the 0-1 problem allows only $220)"]
```

### Pseudocode
```text
FRACTIONAL-KNAPSACK(w, v, n, W)
  sort items so that v1/w1 ≥ v2/w2 ≥ … ≥ vn/wn
  left = W;  total = 0
  for i = 1 to n
      if left == 0: break
      x[i] = min(1, left / w[i])          // whole item, or the fraction that fits
      total = total + x[i]·v[i]
      left = left - x[i]·w[i]
  (all remaining x[i] = 0)
  return total, x
```
The solution has the shape $x = (1, 1, \dots, 1, f, 0, \dots, 0)$: at most **one** item (the "split item") is taken fractionally.

## Correctness
**Greedy choice / exchange argument in full.** Sort by ratio, $r_1 \ge r_2 \ge \dots \ge r_n$, and let $g$ be the greedy solution. If $\sum_i w_i \le W$ greedy takes everything, which is clearly optimal. Otherwise greedy fills the knapsack exactly, and so does some optimal solution $x$ (if an optimal solution had spare capacity it could add more of some item it does not fully take, never decreasing value). Suppose $x \ne g$ and let $j$ be the first index with $x_j \ne g_j$. Greedy takes as much of item $j$ as possible given items $1..j-1$, so $x_j < g_j$. Both fill the knapsack exactly, so $x$ must carry more than $g$ of some later item $k > j$: $x_k > g_k \ge 0$. Move $\delta = \min\big(w_j (g_j - x_j),\ w_k x_k\big) > 0$ units of weight from item $k$ to item $j$: the weight is unchanged and the value changes by $\delta (r_j - r_k) \ge 0$. The new solution is still optimal and agrees with $g$ on more weight; repeating finitely often turns $x$ into $g$, so $g$ is optimal. ∎

**Optimal substructure.** If an optimal load contains $u$ units of weight of item $j$, then removing them leaves an optimal load of capacity $W - u$ for the other items and the remaining $w_j - u$ units of item $j$.

**Why greedy fails for 0-1 knapsack.** The exchange step moves an *arbitrary small* amount of weight; with indivisible items that is impossible. Example: items (weight 1, value 2) and (weight 10, value 15), capacity 10. Greedy by ratio takes the first item (ratio 2 > 1.5) and then cannot fit the second: value 2, while the optimum takes the second item alone: 15. The fractional optimum is $2 + 0.9 \cdot 15 = 15.5$.

**Upper bound.** Every 0-1 solution is also a fractional solution, so the fractional optimum is an upper bound on the 0-1 optimum — the LP-relaxation bound used in branch-and-bound.

## Worked example
Capacity 12; items (my own) A (w 4, v 24), B (w 6, v 30), C (w 5, v 15), D (w 3, v 12).

```text
ratios: A 6, B 5, C 3, D 4   →  order A, B, D, C
take all of A:  left 12 - 4 = 8,   total 24
take all of B:  left 8 - 6 = 2,    total 54
take 2/3 of D:  left 0,            total 54 + (2/3)·12 = 62
C untouched.    x = (A 1, B 1, C 0, D 2/3), value 62
```
Check: weight $4 + 6 + 2 = 12$. The 0-1 optimum for the same items is 54 (A + B); 62 ≥ 54 as the upper-bound property requires.

## Complexity
Θ(n lg n) for the sort; Θ(n) with a linear-time selection of the "split" item ([weighted median](#/weighted_median)).

The greedy pass itself is Θ(n) and needs Θ(n) space for the fractions (Θ(1) extra if only the value is wanted). Any algorithm must read every item, so Θ(n) is optimal.

## When to use it
Divisible resources: bandwidth sharing, blending ingredients, LP relaxation bounds inside branch-and-bound for 0-1 knapsack. Its value is always an upper bound on the 0-1 optimum.

Compare the other greedy problems of the chapter ([activity selection](#/activity_selection), [Huffman](#/huffman)) and the general theory of when greedy works ([matroids](#/matroid_greedy)); fractional knapsack is not a matroid problem — its proof is a direct exchange of weight.

## In this implementation
Floating-point weights/values; tests check feasibility and the bound against the exact 0-1 DP.

`fractional_knapsack(items, cap)` takes `(weight, value)` pairs and returns `(total value, fraction of each item)` in the original item order; the module contains its own small 0-1 DP (`_knapsack_01`) for the comparison.

## Exam traps
* Sort by **ratio** $v_i/w_i$, not by value or by weight. Sorting by value fails, e.g. capacity 10, items (10, 10) and (5, 9) and (5, 9): by value takes the first (10), by ratio takes both small ones (18).
* At most one item is fractional; if your solution has two fractional items, it can be improved.
* The greedy algorithm is **not** correct for 0-1 knapsack, even though it is for the fractional version; this pair is the standard exam contrast.
* The fractional value is an upper bound for 0-1, never the other way round.

## Practice problems
1. Capacity 6; items (w 2, v 10), (w 3, v 12), (w 4, v 14). Solve the fractional and 0-1 versions.
   **Solution.** Ratios 5, 4, 3.5. Fractional: take the first two fully (weight 5, value 22) and 1/4 of the third (+3.5): 25.5. 0-1: candidate pairs (2,3) → 22, (2,4) → 24, (3,4) too heavy, so 24. Greedy-by-ratio applied to the 0-1 version would stop at 22.
2. Prove that some optimal fractional solution has at most one item with $0 < x_i < 1$.
   **Solution.** The greedy solution is optimal (exchange argument) and has the form $(1, \dots, 1, f, 0, \dots, 0)$ in ratio order, so it has at most one fractional entry.
3. All items have the same ratio $r$. What is the optimum and which choice is optimal?
   **Solution.** Any load that fills $\min(W, \sum w_i)$ units of weight has value $r \cdot \min(W, \sum w_i)$, so every full load is optimal; greedy in any order is one of them.
4. Give an instance where the fractional optimum is close to twice the 0-1 optimum.
   **Solution.** Capacity $W$, items (weight $W/2 + 1$, value $W/2 + 1$) twice (ratio 1 each). 0-1: only one fits, value $W/2 + 1$. Fractional: one item plus a fraction filling the rest gives exactly $W$. The ratio $W / (W/2 + 1) \to 2$ as $W$ grows.
5. If the items are already sorted by ratio, how fast can the problem be solved, and why can't one do better?
   **Solution.** Θ(n): one pass. Each item may be the split item or change the answer, so every item must be read: Ω(n).
