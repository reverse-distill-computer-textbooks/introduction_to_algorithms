# Selection in Worst-Case Linear Time

## What it is
Blum, Floyd, Pratt, Rivest and Tarjan (1973) showed that the i-th smallest of `n` elements can be found in **Θ(n) worst-case time**, with no randomness. CLRS presents it in Section 9.3; Rivest is a co-author of both the algorithm and the book.

The problem is the same as for [randomized select](#/randomized_select): return the element of rank `i` among `n` elements. The difference is the guarantee. Randomized select is linear in expectation but Θ(n²) in the worst case; SELECT chooses its pivot carefully enough that **every** split leaves at most about 70% of the elements.

## How it works
1. Divide the `n` elements into `⌈n/5⌉` groups of 5 and find each group's median by insertion sort.
2. Recursively find the **median of medians** `x`.
3. Partition around `x`; let `k` be its rank.
4. If `i = k` return `x`; otherwise recurse into the side containing the answer.

```mermaid
flowchart TB
  A["n elements"] --> G["groups of 5 → ⌈n/5⌉ medians"]
  G --> M["x = SELECT(medians)"]
  M --> P["partition around x"]
  P --> R{"i vs rank(x)"}
  R --> S["recurse into one side"]
```
At least `3n/10 − 6` elements are `≤ x` and as many are `≥ x`, so the recursive call is on at most `7n/10 + 6` elements: `T(n) ≤ T(⌈n/5⌉) + T(7n/10 + 6) + O(n)`. Since `1/5 + 7/10 < 1` this solves to `T(n) = O(n)` (see [Akra–Bazzi](#/akra_bazzi)).

```text
SELECT(A, i)                         // i-th smallest of the multiset A, 1 <= i <= |A|
1  if |A| <= 5 (any small constant)
2      sort A and return its i-th element
3  split A into groups of 5 (the last group may have fewer)
4  M = list of the medians of the groups          // insertion sort on each group
5  x = SELECT(M, ceil(|M| / 2))                   // median of medians
6  L = elements < x;  E = elements = x;  G = elements > x     // one pass
7  if i <= |L|                return SELECT(L, i)
8  elseif i <= |L| + |E|      return x
9  else                       return SELECT(G, i - |L| - |E|)
```

Steps 3, 4 and 6 take Θ(n): sorting a group of 5 costs O(1) comparisons (at most 10 by insertion sort), and there are `⌈n/5⌉` groups. The three-way split in line 6 handles duplicate keys.

## Why at most 7n/10 + 6 elements survive
Assume distinct keys. Arrange the groups by their medians. At least half of the `⌈n/5⌉` medians are `≥ x` (because `x` is their median). Each such group contributes **3 elements that are `≥ x`**: its median and the two larger elements. Two groups may fall short: the group containing `x` itself and the last, possibly incomplete group. So the number of elements greater than `x` is at least

$$3\left(\left\lceil \tfrac12 \lceil n/5\rceil \right\rceil - 2\right) \ge \frac{3n}{10} - 6.$$

The same count holds for elements smaller than `x`. Whichever side we recurse into therefore has at most $n - (\frac{3n}{10} - 6) = \frac{7n}{10} + 6$ elements.

## Solving the recurrence
For `n` above some threshold (140 works; below it the time is O(1)):

$$T(n) \le T(\lceil n/5\rceil) + T(7n/10 + 6) + an.$$

**Substitution.** Guess $T(n) \le cn$:

$$T(n) \le c\left(\frac n5 + 1\right) + c\left(\frac{7n}{10} + 6\right) + an = cn + \left(-\frac{cn}{10} + 7c + an\right).$$

The bracket is ≤ 0 iff $c \ge 10a \cdot \frac{n}{n-70}$. For `n ≥ 140`, $\frac{n}{n-70} \le 2$, so `c ≥ 20a` suffices; pick `c` also large enough for all `n < 140`. Hence `T(n) = O(n)`, and Ω(n) is obvious.

**Recursion-tree view.** One call on size `n` spawns calls on sizes about `n/5` and `7n/10`, whose total `9n/10` is a constant fraction smaller. The work per level shrinks geometrically, $an(1 + \frac{9}{10} + (\frac{9}{10})^2 + \dots) = 10an$, so the root's linear work dominates.

**Why groups of 5?** With groups of size `g` (odd), at least $\frac{g+1}{2}\cdot\frac{n}{2g}$ elements beat `x`, roughly:

| `g` | recursive sizes | sum of fractions | result |
|---|---|---|---|
| 3 | `n/3` and `2n/3` | 1 | the recurrence gives Θ(n lg n) |
| 5 | `n/5` and `7n/10` | 9/10 | Θ(n) |
| 7 | `n/7` and `5n/7` | 6/7 | Θ(n) |

Groups of 3 fail because the two subproblems together are as large as the original, so every level of the recursion tree costs Θ(n) and there are Θ(lg n) levels.

## Worked example
Find the 4th smallest of the 15 keys `12 3 25 7 18 | 1 30 9 14 22 | 5 27 16 11 20`.

```text
level 1 (n = 15, i = 4)
  groups (sorted)   3 7 12 18 25 | 1 9 14 22 30 | 5 11 16 20 27
  medians           12, 14, 16          -> x = SELECT({12,14,16}, 2) = 14
  partition         L = {12 3 7 1 9 5 11} (7), E = {14}, G = 7 others
  i = 4 <= |L| = 7  -> recurse on L with i = 4
level 2 (n = 7, i = 4)
  groups (sorted)   1 3 7 9 12 | 5 11
  medians           7, 5 (lower median of a 2-group) -> x = lower median of {5,7} = 5
  partition         L = {3 1} (2), E = {5}, G = {12 7 9 11} (4)
  i = 4 > |L| + |E| = 3 -> recurse on G with i = 4 - 3 = 1
level 3 (n = 4 <= 5): sort 7 9 11 12, return the 1st: 7
```

Check: sorted, the keys are `1 3 5 7 9 11 12 14 …`, and the 4th is 7. At level 1 the guarantee says at least 3 · 2 = 6 keys are `≥ x`: the groups with medians 14 and 16 give `{14, 22, 30}` and `{16, 20, 27}`.

## Complexity
Θ(n) worst case; the constant is large, so randomized select is usually faster in practice. With groups of 3 the recurrence becomes `T(n/3)+T(2n/3)` ⇒ Θ(n lg n); groups of 7 also work.

Space: Θ(n) for the lists `M`, `L`, `G` in the version above; an in-place version partitions inside the array and uses O(lg n) recursion stack for the deeper of the two recursions.

## When to use it
When a hard linear worst-case bound is needed — e.g. as the pivot rule that makes quicksort Θ(n lg n) worst case (Exercise 9.3-3), or for weighted medians ([next](#/weighted_median)).

Quicksort with the exact median as pivot satisfies $T(n) = 2T(n/2) + \Theta(n) = \Theta(n \lg n)$ in the worst case, because the Θ(n) median search fits inside the Θ(n) partitioning cost.

## In this implementation
Handles duplicate keys by three-way partitioning (`<`, `=`, `>` pivot) and is tested against sorting for all ranks.

The Python version loops while more than 5 elements remain, takes the lower median of each group of 5 by sorting it, finds the median of medians with a recursive call, and narrows the candidate list to `<` or `>` (or returns the pivot when the rank falls in the `=` block).

## Exam traps
* The recursion has **two** calls: one to find the median of medians (size `⌈n/5⌉`) and one into a side (size ≤ `7n/10 + 6`). Forgetting the first one gives the wrong recurrence.
* The master theorem does not apply directly (two different subproblem sizes); use substitution, a recursion tree, or Akra–Bazzi.
* "`1/5 + 7/10 < 1`" is the crux. With groups of 3, the fractions add to exactly 1, and the bound degrades to Θ(n lg n).
* `x` is **not** the median of the whole input; it only lands between the 30th and 70th percentiles (roughly).
* The "− 6" comes from discarding up to two groups (the one with `x` and the last partial one), each costing up to 3 elements.
* Linear selection does **not** contradict the Ω(n lg n) sorting lower bound: finding one rank reveals far less than the whole order.

## Practice problems
**1.** For `n = 35` distinct keys, how many elements at least are guaranteed to be greater than the median of medians `x`? Compare with the formula `3n/10 − 6`.

**Solution.** There are 7 groups of 5 and 7 medians; `x` is the 4th smallest median, so 4 medians (including `x`'s own) are `≥ x`. Excluding `x`'s group (there is no partial group here) leaves 3 groups contributing 3 elements each, plus `x`'s group contributing its 2 elements above `x`: at least `9 + 2 = 11`. The formula gives `10.5 − 6 = 4.5`, a weaker (but always valid) bound.

**2.** Write the recurrence for groups of 7 and show it is linear.

**Solution.** At least half of the `⌈n/7⌉` groups (minus 2) contribute 4 elements `≥ x`: at least $4(\frac12\lceil n/7\rceil - 2) \ge \frac{2n}{7} - 8$. So $T(n) \le T(\lceil n/7\rceil) + T(\frac{5n}{7} + 8) + an$. Guess `cn`: $c(\frac n7 + 1) + c(\frac{5n}{7} + 8) + an = cn - (\frac{cn}{7} - 9c - an)$, which is ≤ `cn` when `c ≥ 7a·n/(n − 63)`, e.g. `c ≥ 14a` for `n ≥ 126`.

**3.** Why can the median of each group of 5 be found in O(1) time, and how many comparisons does insertion sort use on a group of 5 at most?

**Solution.** The group size is a constant, so any method takes constant time. Insertion sort makes at most `1 + 2 + 3 + 4 = 10` comparisons on 5 elements (a cleverer method finds the median of 5 with 6 comparisons, but that only affects the constant).

**4.** Use SELECT to design a worst-case Θ(n) algorithm that, given `n` distinct numbers and `k`, returns the `k` numbers closest in value to the median.

**Solution.** Find the median `m` with SELECT (Θ(n)). Compute `dᵢ = |aᵢ − m|` for all `i` (Θ(n)). Use SELECT again to find the `k`-th smallest distance `d*` (Θ(n)), then scan once and output the elements with `dᵢ < d*`, followed by elements with `dᵢ = d*` until `k` have been output (ties can only come in pairs `m ± d*`). Every step is linear in the worst case.

**5.** A student claims: "SELECT finds the median of medians recursively, so it does at least as much work as sorting the medians, Θ((n/5) lg(n/5)), so it cannot be linear." Refute it.

**Solution.** The recursive call does not sort the medians; it is itself a linear-time selection on `n/5` elements. The total work satisfies the recurrence above, whose solution is Θ(n): each level of recursion handles at most 9/10 of the previous level's elements.
