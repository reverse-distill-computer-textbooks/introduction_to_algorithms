# Weighted Median

## What it is
For distinct elements `x₁…xₙ` with positive weights `w₁…wₙ` summing to 1, the **weighted (lower) median** is the element `xₖ` such that the weight of the smaller elements is `< ½` and the weight of the larger elements is `≤ ½`. With equal weights it is the ordinary median. Problem 9-2 covers it, together with its application to the **1-D post-office location problem**: placing a post office at the weighted median minimises total weighted distance to all points.

In symbols, $x_k$ is the weighted median when

$$\sum_{x_i < x_k} w_i < \frac12 \quad\text{and}\quad \sum_{x_i > x_k} w_i \le \frac12 .$$

**Equivalent form.** List the elements in increasing order and add up the weights. The weighted median is the first element at which the running total reaches at least ½: before it the total is `< ½` (first condition), and from it on the total is `≥ ½`, so what lies beyond is `≤ ½` (second condition). This shows the weighted median always exists and is unique.

**Equal weights.** With $w_i = 1/n$ the running total first reaches ½ at position $\lceil n/2 \rceil$, which is the ordinary lower median $\lfloor (n+1)/2 \rfloor$.

## How it works
* **Sorting:** sort by value, accumulate weights until the running total first reaches half.
* **Linear time:** find the median value `m` with [SELECT](#/select_linear_time); compute the weight below and at `m`; if the lower side already has half the weight, discard `m` and everything above; if adding `m` still falls short, discard `m` and everything below (remembering the weight removed) — each round halves the input, so total work is `T(n) = T(n/2) + Θ(n) = Θ(n)`.

```mermaid
flowchart LR
  A["items"] --> M["m = median value"]
  M --> W{"weight(<m) ≥ ½ ?"}
  W -- yes --> L["keep values < m"]
  W -- no --> E{"weight(≤m) ≥ ½ ?"}
  E -- yes --> R(["answer m"])
  E -- no --> G["keep values > m, carry weight"]
  L --> A
  G --> A
```

```text
WEIGHTED-MEDIAN(S, total)            // S = list of (x, w); below = weight already discarded on the left
1  below = 0
2  loop
3      m = SELECT(values of S, lower median)          // Θ(|S|) worst case
4      wl = sum of w over (x, w) in S with x < m       // one pass
5      we = weight of m
6      if below + wl >= total / 2      S = items with x < m          // answer is left of m
7      elseif below + wl + we >= total / 2   return m
8      else  below = below + wl + we;  S = items with x > m           // answer is right of m
```

**Correctness.** Invariant: the weighted median of the original input is in `S`, and `below` is the total weight of discarded elements smaller than everything in `S`. The answer is the first element, in sorted order, at which the running total reaches half. If the running total *before* `m`, which is `below + wl`, already reaches half, that element comes before `m` (line 6). If it reaches half exactly at `m`, the answer is `m` (line 7). Otherwise it comes after `m`, and all weight up to and including `m` moves into `below` (line 8).

**Running time.** `m` is the median of `S`, so each discard removes at least about half of `S`: $T(n) \le T(\lceil n/2\rceil) + \Theta(n)$, which is $\Theta(n)$ by the master theorem (case 3) or by summing $n + n/2 + n/4 + \dots \le 2n$.

## Why the weighted median solves the post-office problem
Points $x_i$ with weights $w_i$ on a line; choose `p` to minimise $f(p) = \sum_i w_i |p - x_i|$.

`f` is convex and piecewise linear. Between consecutive points its slope is

$$f'(p) = W(<p) - W(>p),$$

the weight to the left minus the weight to the right, because moving `p` right by `δ` increases the distance to every point on its left by `δ` and decreases it to every point on its right by `δ`. The slope rises from `−1` (far left) to `+1` (far right) and the minimum is where it changes from negative to non-negative. At the weighted median $x_k$: just left of $x_k$ the slope is $W(<x_k) - W(\ge x_k) < \frac12 - \frac12 = 0$, and just right of it the slope is $W(\le x_k) - W(>x_k) \ge \frac12 - \frac12 = 0$. So $x_k$ is a minimiser. If $W(>x_k) = \frac12$ exactly, the slope is 0 on the segment up to the next point and every point of that segment is optimal too.

In two dimensions with the Manhattan distance $|x - x_i| + |y - y_i|$ the cost splits into an `x` part and a `y` part, so the weighted medians of the `x`-coordinates and of the `y`-coordinates, taken separately, give an optimal location.

## Worked example
Values with integer weights (total 100, so "half" means 50):

```text
item      (12,10) (3,25) (8,5) (20,30) (5,15) (15,15)
sorted    3:25   5:15   8:5   12:10   15:15   20:30
running   25     40     45    55      70      100
```

The running total first reaches 50 at **12**. Check: weight below 12 is 45 < 50; weight above is 45 ≤ 50. The unweighted lower median of the six values is 8; the heavy point 20 pulls the weighted median to the right.

**Linear-time version on the same input:**

```text
round 1: S has 6 items, m = lower median of values = 8
         wl = 25 + 15 = 40, we = 5; below + wl = 40 < 50; below + wl + we = 45 < 50
         -> below = 45, keep {12:10, 20:30, 15:15}
round 2: m = median of {12, 20, 15} = 15
         wl = 10; below + wl = 55 >= 50 -> keep {12:10}
round 3: m = 12, wl = 0, we = 10; 45 < 50 but 45 + 10 = 55 >= 50 -> return 12
```

**Post-office costs** $f(p) = \sum w_i|p - x_i|$ for this input: `f(8) = 675`, `f(10) = 655`, `f(12) = 635`, `f(13) = 645`, `f(15) = 665`. The minimum among all candidates is at 12, as the theory predicts.

## Complexity
Θ(n lg n) by sorting; Θ(n) worst-case with linear-time select.

Using [randomized select](#/randomized_select) instead of SELECT gives expected Θ(n) with smaller constants. Space is Θ(n) for the filtered lists (an in-place version partitions the array instead).

## When to use it
Facility location on a line, robust statistics (weighted percentiles), minimising `Σ wᵢ|x − xᵢ|`.

The same scheme finds any **weighted percentile**: replace "half" by the fraction `q` of the total weight.

## In this implementation
Weights are integers to avoid floating-point comparison issues (`2·cum ≥ total` replaces `cum ≥ ½`); the two implementations are cross-checked on random inputs.

`weighted_median_linear` follows the pseudocode above, with its own worst-case linear `_select` for the median value and `below` carrying the discarded weight; equal values are grouped into the `= m` weight, so duplicate values are handled.

## Exam traps
* The two conditions are **asymmetric**: `< ½` below, `≤ ½` above. Swapping them defines the *upper* weighted median.
* The weighted median is an element of the input, not an average of two elements.
* In the linear algorithm the split point is the **median of the values**, not a point that balances the weights; that is what guarantees halving.
* Carry the discarded left weight (`below`) into later rounds; comparing only the weights inside the current subset gives wrong answers.
* With equal weights the definition gives the **lower** median for even `n`.

## Practice problems
**1.** Find the weighted median of `(4, 0.1), (1, 0.3), (7, 0.2), (2, 0.15), (9, 0.25)`.

**Solution.** Sorted with running totals: `1:0.30`, `2:0.45`, `4:0.55`, … The total first reaches 0.5 at **4**. Check: below 4 the weight is 0.45 < 0.5; above it is 0.45 ≤ 0.5.

**2.** Show that with equal weights `1/n` the weighted median is the element of rank ⌊(n+1)/2⌋.

**Solution.** The running total after `k` elements is `k/n`, which first reaches ½ at `k = ⌈n/2⌉`. For odd `n`, ⌈n/2⌉ = (n+1)/2; for even `n`, ⌈n/2⌉ = n/2 = ⌊(n+1)/2⌋. In both cases `k = ⌊(n+1)/2⌋`, the lower median.

**3.** Points `1, 2, 9` have weights `0.4, 0.1, 0.5`. Where should the post office go? Is the answer unique?

**Solution.** Running totals 0.4, 0.5, 1.0: the weighted median is **2** (weight below 0.4 < 0.5, above 0.5 ≤ 0.5). The weight above is exactly ½, so the slope of `f` is `0.5 − 0.5 = 0` on `[2, 9]`: every point there is optimal, with cost `0.4·1 + 0.5·7 = 3.9` at `p = 2` and `0.4·8 + 0.1·7 = 3.9` at `p = 9`.

**4.** Why does the linear-time algorithm need SELECT (or randomized select) rather than any convenient pivot?

**Solution.** The analysis needs each round to discard a constant fraction of the elements. With the median of the values as pivot, at least half are discarded, giving `T(n) = T(n/2) + Θ(n) = Θ(n)`. With an arbitrary pivot, a round might discard only one element, giving Θ(n²) in the worst case, as in quicksort with bad pivots.
