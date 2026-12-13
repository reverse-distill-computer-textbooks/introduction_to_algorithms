# Lower Bounds for Merging

## What it is
[Merging](#/merge_sort) two sorted sequences of length `n` takes at most `2n − 1` comparisons with the usual linear-time procedure. Problem 8-6 asks how many are **necessary**. The decision-tree argument of [comparison-sort lower bounds](#/decision_tree_lower_bound) gives a first answer, and an **adversary argument** gives the exact one.

**Problem.** Input: sorted lists $a_1 < \dots < a_n$ and $b_1 < \dots < b_n$, all $2n$ keys distinct. Output: the sorted list of all $2n$ keys. Model: the algorithm learns about keys only through comparisons; we count comparisons in the worst case.

## How it works
* **Information-theoretic bound.** The merged order can be any of the `C(2n, n)` ways of interleaving the two lists, so the decision tree has that many leaves and height at least `lg C(2n, n) = 2n − ½ lg n − O(1)` by Stirling's approximation. This is *almost* `2n − 1` but not quite.
* **Adversary bound.** Take `a₁ < b₁ < a₂ < b₂ < … < aₙ < bₙ`. If an algorithm never compared two elements adjacent in the final order, say `aᵢ` and `bᵢ`, then swapping their values gives a different input that is consistent with every comparison the algorithm made, so it would produce a wrong answer for one of the two. Hence each of the `2n − 1` adjacent pairs is compared: **`2n − 1` comparisons are necessary**, and the linear merge is optimal.
* (Merging two lists of *unequal* sizes `m ≪ n` is different: `Θ(m lg(n/m))` comparisons suffice, e.g. by binary-search insertion.)

```mermaid
flowchart LR
  a1((a₁)) --- b1((b₁)) --- a2((a₂)) --- b2((b₂)) --- a3((a₃)) --- b3((b₃))
  note["every edge = one forced comparison: 2n−1 in all"] -.-> b2
```

### The upper bound: linear merge

```text
MERGE-COUNT(a[1..n], b[1..n])
1  i = 1; j = 1; out = empty
2  while i <= n and j <= n
3      if a[i] <= b[j]  append a[i] to out; i = i + 1     // one comparison
4      else             append b[j] to out; j = j + 1
5  append the rest of whichever list is non-empty
```

Each comparison outputs one key, and the loop stops while at least one key is still unoutput. So at most `2n − 1` comparisons are made. The bound is reached exactly when the last two keys of the output come from different lists, as on the interleaved input above.

### The decision-tree bound in detail
A merge algorithm must distinguish all $\binom{2n}{n}$ interleavings (choose which output positions hold `a`-keys), so its binary decision tree has at least that many leaves and height at least $\lg\binom{2n}{n}$. From $\binom{2n}{n} \ge \frac{4^n}{2\sqrt n}$ (valid for all `n ≥ 1`),

$$\lg\binom{2n}{n} \ge 2n - \tfrac12\lg n - 1.$$

This proves $2n - o(n)$ comparisons, but it falls short of $2n - 1$ by about $\frac12 \lg n$: counting leaves cannot see that the tree is forced to be unbalanced.

### The adversary bound in detail
Fix the input $a_1 < b_1 < a_2 < b_2 < \dots < a_n < b_n$. Its sorted order has $2n - 1$ adjacent pairs:
$(a_1,b_1), (b_1,a_2), (a_2,b_2), \dots, (a_n,b_n)$. Each pair has one key from each list.

**Claim.** Any correct algorithm compares every adjacent pair.

*Proof.* Suppose the pair $(u, v)$, adjacent in the sorted order with `u < v`, is never compared. Build a second input by exchanging the values of `u` and `v`. Both lists stay sorted: `u` and `v` are in different lists, and no other key lies between their values. Every comparison the algorithm made involves at most one of `u`, `v` and a third key `w`; because no key lies between `u` and `v`, `w` is on the same side of both, so the comparison has the same outcome on both inputs. The algorithm therefore follows the same path and outputs the same permutation of positions for both inputs, but the correct outputs differ (`u` and `v` change places). It is wrong on one of them. ∎

Each comparison covers at most one pair, so at least $2n - 1$ comparisons are needed, matching MERGE-COUNT exactly.

## Worked example
**Small cases of the two bounds.**

```text
n   C(2n,n)    lg C(2n,n)   ceil   adversary 2n-1
1        2        1.000       1        1
2        6        2.585       3        3
3       20        4.322       5        5
4       70        6.129       7        7
5      252        7.977       8        9
10  184756       17.495      18       19
```

Up to `n = 4` the counting bound already gives `2n − 1`; from `n = 5` on it is weaker, and the gap grows like ½ lg n.

**Linear merge on the adversary input** `a = 1 3 5`, `b = 2 4 6`:

```text
compare 1:2 -> output 1      compare 3:2 -> output 2
compare 3:4 -> output 3      compare 5:4 -> output 4
compare 5:6 -> output 5      a is empty -> output 6 without comparing
```

Five comparisons, and they are exactly the five adjacent pairs (1,2), (2,3), (3,4), (4,5), (5,6). If the algorithm skipped, say, 3:4, swapping the values 3 and 4 would give `a = 1 4 5`, `b = 2 3 6`, on which every other comparison has the same outcome.

## Complexity
Exactly `2n − 1` comparisons in the worst case for equal-size lists; the decision-tree bound is `2n − Θ(lg n)`.

For lists of sizes `m ≤ n` the counting bound is $\lg\binom{m+n}{m} \approx m\lg\frac{n}{m} + m\lg e$ (for `m ≪ n`). As companion material: binary-search insertion of the short list into the long one uses about $m\lg n$ comparisons, and Hwang and Lin's merging algorithm comes within a constant number of comparisons per short-list key of the counting bound. For `m = n` the linear merge is optimal, as proved above.

## When to use it
To justify that merge sort's merge step cannot be improved by a clever comparison strategy, and as the standard example where an adversary argument beats information theory.

## In this implementation
`merge_counting` records which values were compared. Tests check that on the adversary input every adjacent pair of values is directly compared, that no input needs `la + lb` or more comparisons, and that `lg C(2n,n)` stays within `½ lg n + 2` of `2n` for `n ≤ 200`.

`information_bound(n)` computes $\lg\binom{2n}{n}$ as $\sum_{i=1}^{n}(\lg(n+i) - \lg i)$ to avoid huge integers, and `adversary(n)` returns the lists of even and odd numbers `0, 2, 4, …` and `1, 3, 5, …`.

## Exam traps
* The counting bound is $\lg\binom{2n}{n}$, **not** $\lg((2n)!)$: the two input lists are already sorted, so only interleavings matter.
* The adversary swaps two keys **adjacent in the sorted order and in different lists**; swapping keys from the same list would break the sortedness of the input.
* "Lower bound" means every algorithm needs that many comparisons **on some input**; the linear merge uses only `n` comparisons on inputs where all `a` keys are smaller than all `b` keys.
* Information-theoretic bounds are not always tight; this problem is the standard demonstration.

## Practice problems
**1.** Compute the decision-tree lower bound for merging two sorted lists of 6 keys each and compare it with the adversary bound.

**Solution.** $\binom{12}{6} = 924$ and $\lg 924 \approx 9.85$, so at least 10 comparisons. The adversary bound is `2·6 − 1 = 11`, which is tight.

**2.** Which comparisons does MERGE-COUNT make on `a = 2 4`, `b = 1 3`? Is the worst case reached?

**Solution.** 2:1 → output 1; 2:3 → output 2; 4:3 → output 3; `b` is empty, output 4. Three comparisons `= 2·2 − 1`, so yes. The sorted order is `1 2 3 4`, alternating lists, so every adjacent pair is forced.

**3.** Prove that merging a single key `x` into a sorted list of `n` keys needs $\lceil \lg(n+1) \rceil$ comparisons in the worst case and that binary search achieves it.

**Solution.** There are `n + 1` possible positions for `x`, so any decision tree has at least `n + 1` leaves and height at least $\lceil\lg(n+1)\rceil$. Binary search halves the number of candidate positions with each comparison, so it finishes in $\lceil\lg(n+1)\rceil$ comparisons. Here, with `m = 1`, the counting bound is tight.

**4.** An algorithm merges two sorted lists of 4 keys using at most 6 comparisons. Give an input on which it must fail.

**Solution.** The interleaved input `a = 1 3 5 7`, `b = 2 4 6 8` has 7 adjacent pairs, each one needing its own comparison. With 6 comparisons some pair `(k, k+1)` is never compared, and swapping those two values gives another valid input that the algorithm cannot tell apart from this one; it outputs a wrong merge on one of them.
