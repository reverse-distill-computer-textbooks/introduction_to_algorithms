# Maximum Subarray

## What it is
Given an array of (possibly negative) numbers, find the **contiguous** subarray with the largest sum. CLRS motivates it with a stock-trading story: with daily price *changes*, the best buy/sell pair is the maximum subarray. The 3rd edition uses it (Section 4.1) as the first divide-and-conquer example beyond sorting; the 4th edition dropped the section but keeps the linear-time idea as Exercise 4.1-5.

**Precise statement.** Input: an array $A[1..n]$ of numbers, $n \ge 1$. Output: indices $i \le j$ maximising $S(i,j) = \sum_{k=i}^{j} A[k]$, together with that sum. The subarray must be **non-empty**, so if every entry is negative the answer is the single largest (least negative) entry. Some texts allow the empty subarray with sum $0$; then the answer is $\max(0, \text{non-empty answer})$. Negative entries are what make the problem interesting: if all $A[k] \ge 0$ the whole array wins.

**Stock reduction.** If $p_0, p_1, \dots, p_n$ are prices, buying on day $i-1$ and selling on day $j$ earns $p_j - p_{i-1} = \sum_{k=i}^{j} (p_k - p_{k-1})$. So the best trade is the maximum subarray of the change array $A[k] = p_k - p_{k-1}$. "Buy at the global minimum, sell at the global maximum" fails whenever the maximum comes before the minimum.

## How it works
**Divide and conquer.** Split at the midpoint. The best subarray is entirely in the left half, entirely in the right half, or **crosses the midpoint**. The crossing case is solved in linear time by extending left from `mid` and right from `mid+1`, keeping the best running sums.

```mermaid
flowchart TB
  P["A[low..high]"] --> L["max in A[low..mid]"]
  P --> R["max in A[mid+1..high]"]
  P --> C["best crossing mid (linear scan both ways)"]
  L --> M{"pick the largest of three"}
  R --> M
  C --> M
```
Recurrence `T(n) = 2T(n/2) + Θ(n)` ⇒ `Θ(n lg n)`.

**Linear scan (Kadane).** Track the best subarray ending at `j`: either extend it by `A[j]` or restart at `j`. Θ(n) time, O(1) space.

### Pseudocode (divide and conquer)
```text
MAX-CROSSING(A, low, mid, high)
  leftBest = -∞ ; sum = 0
  for i = mid downto low            // must contain A[mid]
      sum = sum + A[i]
      if sum > leftBest: leftBest = sum ; maxL = i
  rightBest = -∞ ; sum = 0
  for j = mid+1 to high             // must contain A[mid+1]
      sum = sum + A[j]
      if sum > rightBest: rightBest = sum ; maxR = j
  return (maxL, maxR, leftBest + rightBest)

MAX-SUBARRAY(A, low, high)
  if low == high: return (low, high, A[low])        // base case: one element
  mid = ⌊(low + high) / 2⌋
  (l1, h1, s1) = MAX-SUBARRAY(A, low, mid)
  (l2, h2, s2) = MAX-SUBARRAY(A, mid+1, high)
  (l3, h3, s3) = MAX-CROSSING(A, low, mid, high)
  return the triple with the largest sum
```

### Pseudocode (linear scan)
```text
MAX-SUBARRAY-SCAN(A[1..n])
  cur = A[1] ; curStart = 1          // best sum of a subarray ending exactly at j
  best = (1, 1, A[1])
  for j = 2 to n
      if cur < 0: cur = A[j] ; curStart = j     // a negative prefix only hurts: restart
      else:       cur = cur + A[j]              // extend
      if cur > best.sum: best = (curStart, j, cur)
  return best
```

## Correctness
**Divide and conquer** (induction on $n = high - low + 1$). Base: one element, one candidate. Step: any subarray $A[i..j]$ of $A[low..high]$ satisfies exactly one of $j \le mid$, $i > mid$, or $i \le mid < j$. The recursive calls handle the first two cases by induction. In the third, $S(i,j) = S(i, mid) + S(mid+1, j)$ and the two parts can be chosen **independently**: the left loop maximises $S(i, mid)$ over all $i$ and the right loop maximises $S(mid+1, j)$ over all $j$, so their sum is the best crossing subarray. The largest of the three answers is the overall maximum.

**Linear scan.** Let $E_j$ be the largest sum of a subarray *ending at* $j$. Such a subarray is either $A[j]$ alone or a subarray ending at $j-1$ extended by $A[j]$, so
$$E_1 = A[1], \qquad E_j = A[j] + \max(E_{j-1}, 0).$$
Loop invariant: after iteration $j$, `cur` $= E_j$ and `best` is $\max(E_1, \dots, E_j)$, the best subarray inside $A[1..j]$. Initialization is the case $j = 1$; maintenance is the recurrence; at termination $j = n$, and since every subarray ends somewhere, `best` is the answer. This is the smallest example of dynamic programming over prefixes (see [dynamic programming problems](#/dp_problems)).

## Worked example
$A = [2, -5, 4, -1, 3, -6, 4, -2]$ (0-based indices 0..7, as in the code). Answer: indices 2..4, sum $4 - 1 + 3 = 6$.

**Divide and conquer, top level** ($low = 0$, $mid = 3$, $high = 7$):
```text
left half  [2, -5, 4, -1]  → best is index 2 alone, sum 4
right half [3, -6, 4, -2]  → best is index 6 alone, sum 4
crossing, scan left from 3:  i=3: -1   i=2: 3 (best)   i=1: -2   i=0: 0   → maxL = 2, sum 3
crossing, scan right from 4: j=4: 3 (best)  j=5: -3   j=6: 1    j=7: -1  → maxR = 4, sum 3
crossing sum 3 + 3 = 6 > 4  → answer (2, 4, 6)
```
Inside the left half ($mid = 1$) the crossing candidate is $A[0..2]$ with sum $-3 + 4 = 1$, which loses to the single element 4.

**Linear scan:**
```text
j       :  0   1   2   3   4   5   6   7
A[j]    :  2  -5   4  -1   3  -6   4  -2
cur=E_j :  2  -3   4   3   6   0   4   2     (restart at j=2 because E_1 < 0)
best    :  2   2   4   4   6   6   6   6
```
At $j = 6$ the previous value $E_5 = 0$ is not negative, so the scan extends rather than restarts; both give 4. All three implementations (divide and conquer, scan, brute force) return `(2, 4, 6)`.

## Complexity
| Method | Time |
|---|---|
| Brute force | Θ(n²) |
| Divide & conquer | Θ(n lg n) |
| Scan / Kadane | Θ(n) |

**Brute force** reaches $\Theta(n^2)$ only with a running sum per start index (or prefix sums $P_j = A[1] + \dots + A[j]$, $S(i,j) = P_j - P_{i-1}$); recomputing every sum from scratch costs $\Theta(n^3)$.

**Divide and conquer.** The crossing step touches each of the $high - low + 1$ entries once, so $T(1) = \Theta(1)$ and $T(n) = 2T(n/2) + \Theta(n)$. In the recursion tree, level $d$ has $2^d$ subproblems of size $n/2^d$, costing $cn$ per level over $\lg n + 1$ levels: $\Theta(n \lg n)$. This is case 2 of the [master theorem](#/master_theorem), the recurrence of [merge sort](#/merge_sort). It is $\Theta(n \lg n)$ on *every* input because both halves are always explored. Space: $\Theta(\lg n)$ recursion stack.

**Scan.** One pass with constant work per element: $\Theta(n)$ time, $\Theta(1)$ extra space. Nothing beats $\Omega(n)$: an unread entry could be a huge positive number.

## When to use it
Stock/price analysis, genomic segment scoring, image-processing "brightest rectangle" (2-D generalisation), and as a template for dynamic-programming over prefixes.

The divide-and-conquer version matters mainly as a teaching pattern ("solve both halves, then handle what straddles the split", also used by [counting inversions](#/inversions) and [closest pair](#/closest_pair)); in practice use the scan.

## In this implementation
`find_max_crossing_subarray`, `find_maximum_subarray` (the book's pseudocode), `kadane`, and a `brute_force` oracle used by the tests. Indices are inclusive.

Details checked in `python/algorithms/foundations/max_subarray.py`: indices are 0-based; `find_maximum_subarray` raises `ValueError` on an empty array; on ties it prefers the left answer, then the right, then the crossing one, while `kadane` and `brute_force` keep the earliest subarray that reaches the maximum, so the methods can return different index pairs with the same sum. The demo runs all three on a 16-element price-change array.

## Exam traps
- The crossing subarray **must contain both $A[mid]$ and $A[mid+1]$**. Starting the left scan at $mid - 1$, or letting either side be empty, breaks all-negative inputs.
- Initialise best sums to $-\infty$ (or the first element), not $0$; otherwise an all-negative array returns $0$, the sum of a forbidden empty subarray.
- The scan restarts when the running sum is **negative**, not when the current element is: $[3, -1, 4]$ must give 6.
- Divide and conquer is $\Theta(n \lg n)$ even in the best case; there is no early exit.
- In the stock version, apply the algorithm to the *changes*, not to the prices.

## Practice problems
**1.** Run the scan on $[-3, -7, -1, -4]$. What does it return, and what would a version allowing the empty subarray return?

**Solution.** $E$ values: $-3$; restart (since $-3 < 0$): $-7$; restart: $-1$; restart: $-4$. The best is $-1$ at index 2 (0-based). Allowing the empty subarray, the answer is $\max(0, -1) = 0$.

**2.** Prices on seven days are $10, 13, 8, 12, 14, 9, 11$. Find the best single buy-then-sell trade.

**Solution.** Changes: $[3, -5, 4, 2, -5, 2]$. Scan: $E = 3, -2, 4, 6, 1, 3$; best $6$, from the changes $+4, +2$. So buy at 8 (day 3) and sell at 14 (day 5) for profit 6. Check by brute force on prices: the largest later-minus-earlier difference is $14 - 8 = 6$.

**3.** Give a different $\Theta(n)$ algorithm using prefix sums $P_0 = 0$, $P_j = P_{j-1} + A[j]$, and run it on the worked example.

**Solution.** $S(i,j) = P_j - P_{i-1}$, so the best subarray ending at $j$ subtracts the smallest earlier prefix: answer $= \max_j \left(P_j - \min_{t<j} P_t\right)$, keeping a running minimum. For the worked example, $P = 0, 2, -3, 1, 0, 3, -3, 1, -1$. Before $P_5 = 3$ the running minimum is $P_2 = -3$, giving $3 - (-3) = 6$, the maximum. The subarray is 1-based positions 3..5, i.e. 0-based 2..4, as before.

**4.** *Circular arrays.* If a subarray may run off the end and continue at the start, show how to get the answer with two linear scans, and apply it to $[4, -6, 1, -2, 5]$.

**Solution.** A wrapping subarray is the whole array minus a non-wrapping "gap", so its best sum is $\text{total} - (\text{minimum subarray sum})$, where the minimum subarray is the scan run on $-A$. Answer $= \max(\text{ordinary scan}, \text{total} - \text{min subarray})$, except when every element is negative: then the second option corresponds to an empty subarray and the ordinary answer must be used. Here the ordinary scan gives 5, the total is 2, the minimum subarray is $-6 + 1 - 2 = -7$, so the wrapping candidate is $2 + 7 = 9$ (the elements $5, 4$). Answer 9, confirmed by brute force over all cyclic windows.
