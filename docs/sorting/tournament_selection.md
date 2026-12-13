# Second Smallest via a Tournament

## What it is
Section 9.1 shows `n − 1` comparisons are necessary and sufficient to find the minimum — every element except the winner must lose at least once. Exercise 9.1-1 asks for the **second smallest** with only `n + ⌈lg n⌉ − 2` comparisons, which is optimal.

The naive approach, finding the minimum and then the minimum of the other `n − 1` elements, costs `(n − 1) + (n − 2) = 2n − 3`. The tournament reuses what the first pass learned and saves almost `n` comparisons.

## How it works
Run a **knockout tournament**: pair up elements, the smaller advances, repeat until one champion remains (`n − 1` comparisons). The second smallest must have been beaten **directly by the champion** — otherwise whoever beat it would be smaller and the champion could not be the minimum of the remainder. The champion played only `⌈lg n⌉` matches, so the runner-up is the minimum of these `⌈lg n⌉` opponents: `⌈lg n⌉ − 1` more comparisons.

```mermaid
flowchart TB
  a["27"] & b["4"] --> ab["4"]
  c["91"] & d["15"] --> cd["15"]
  e["8"] & f["63"] --> ef["8"]
  g["2"] & h["40"] --> gh["2"]
  ab & cd --> abcd["4"]
  ef & gh --> efgh["2"]
  abcd & efgh --> champ["2 (champion)"]
  champ -. "opponents: 40, 8, 4  →  second smallest = 4" .-> sec(["4"])
```

```text
TOURNAMENT(A, lo, hi)              // returns (winner, list of keys the winner beat)
1  if hi - lo == 1
2      return (A[lo], empty list)
3  mid = floor((lo + hi) / 2)
4  (w1, L1) = TOURNAMENT(A, lo, mid)
5  (w2, L2) = TOURNAMENT(A, mid, hi)
6  if w1 <= w2  append w2 to L1; return (w1, L1)       // one comparison
7  else         append w1 to L2; return (w2, L2)

SECOND-SMALLEST(A[0..n-1])         // n >= 2
1  (champ, beaten) = TOURNAMENT(A, 0, n)
2  return the minimum of beaten     // |beaten| - 1 comparisons
```

**Why the runner-up is among the champion's opponents.** Let `s` be the second smallest and `m` the minimum. `s` loses only to elements smaller than itself, and the only such element is `m`. In a knockout, `s` keeps winning until it meets `m`, and `s` meets `m` at some point because the champion `m` must beat (directly or indirectly) the subtree containing `s`; whoever represents that subtree against `m` is the subtree's minimum, which is `s`. So `s` is in `m`'s list of beaten opponents.

**Counting.** Each comparison eliminates one element from the tournament, so building it costs exactly `n − 1`. The champion plays once per level of the bracket. With the balanced split above, the bracket has depth ⌈lg n⌉, so the champion's list has at most ⌈lg n⌉ entries and the final minimum costs at most ⌈lg n⌉ − 1. Total at most

$$(n - 1) + (\lceil \lg n\rceil - 1) = n + \lceil \lg n \rceil - 2.$$

When `n` is not a power of 2 some elements get a "bye" in a round, and if the champion is one of them it plays fewer than ⌈lg n⌉ matches.

## Worked example
**n = 8** (the diagram): the tournament costs 7 comparisons. The champion 2 beat 40, then 8, then 4. The minimum of `{40, 8, 4}` costs 2 comparisons: 4. Total `7 + 2 = 9 = 8 + 3 − 2`. The naive method would use `7 + 6 = 13`.

**n = 6** with byes: `A = [14, 6, 20, 3, 11, 9]`, split into `[14, 6, 20]` and `[3, 11, 9]`.

```text
left half:  [14] vs ([6] vs [20])   6 beats 20, then 6 beats 14     -> winner 6, beat {20, 14}
right half: [3]  vs ([11] vs [9])   9 beats 11, then 3 beats 9      -> winner 3, beat {9}
final:      6 vs 3                  3 wins                           -> champion 3, beat {9, 6}
runner-up:  min{9, 6} = 6           1 comparison
total 5 + 1 = 6 comparisons   (bound n + ceil(lg n) - 2 = 6 + 3 - 2 = 7)
```

The champion 3 had a bye in the first round, so it played only 2 matches and the bound was not reached. Check: sorted `3 6 9 11 14 20`, second smallest 6.

## Complexity
`n + ⌈lg n⌉ − 2` comparisons in the worst case; `Θ(n)` time. Generalises to the i-th smallest via a heap-ordered tournament, e.g. in external merging of sorted runs.

**Optimality (companion material).** No comparison-based algorithm can find the second smallest with fewer than `n + ⌈lg n⌉ − 2` comparisons in the worst case. This is not a counting (decision-tree) bound, which would only give about `lg(n(n−1))`; it is a classical **adversary** result (Kislitsyn, 1964). The adversary answers so that the eventual minimum must play at least ⌈lg n⌉ matches against elements that have never lost, and every candidate other than the runner-up must lose once more.

**Space.** The beaten-lists hold `n − 1` entries in total (each comparison appends one loser to one list), so Θ(n) extra space; only the champion's list is used at the end.

**More ranks.** After the runner-up is found, remove the champion and replay only the matches along its path, about ⌈lg n⌉ comparisons per further rank. This "tournament sort" idea underlies heap-based `k`-way merging and finding the `k` smallest in about `n + (k − 1)⌈lg n⌉` comparisons.

## When to use it
Selecting a few extremes with the fewest comparisons, ranking in tournaments or sports brackets, and as an example of an adversary argument being tight. For arbitrary ranks use [randomized select](#/randomized_select) or [SELECT](#/select_linear_time).

Comparison count matters when comparisons are expensive: comparing long strings, records on slow storage, or asking a human ("which of these two do you prefer?").

## In this implementation
Each winner keeps the list of elements it beat; tests verify correctness and the exact comparison bound for all `n` from 2 to 199.

The recursion splits the range at `mid = ⌊(lo + hi)/2⌋` as in the pseudocode, and `second_smallest` returns `(second smallest, comparisons used)`. Ties go to the left element (`<=`), so with duplicate keys the "second smallest" may equal the smallest, which is the right answer for a multiset.

## Exam traps
* The runner-up need **not** be the other finalist: in the 8-element example the final was 4 vs 2 by chance, but in general it can be beaten by the champion in the first round.
* The extra cost is **⌈lg n⌉ − 1**, not ⌈lg n⌉: finding the minimum of `k` items takes `k − 1` comparisons.
* The bound needs a **balanced** bracket. A linear "king of the hill" scan is also a tournament (`n − 1` comparisons), but the minimum may have beaten up to `n − 1` opponents, giving `2n − 3` total.
* The lower bound `n + ⌈lg n⌉ − 2` comes from an adversary argument, not from counting leaves.

## Practice problems
**1.** How many comparisons does the tournament method use for the second smallest of 1000 elements, compared with the naive method?

**Solution.** `n + ⌈lg n⌉ − 2 = 1000 + 10 − 2 = 1008` in the worst case (⌈lg 1000⌉ = 10, since 2⁹ = 512 < 1000 ≤ 1024). Naive: `999 + 998 = 1997`.

**2.** Run the method on `[9, 3, 7, 1, 8, 2, 6, 5]` with the bracket (9,3), (7,1), (8,2), (6,5). List the champion's opponents and the answer.

**Solution.** Round 1 winners: 3, 1, 2, 5. Round 2: 3 vs 1 → 1; 2 vs 5 → 2. Final: 1 vs 2 → 1. The champion 1 beat 7, 3 and 2. The minimum of `{7, 3, 2}` is 2 (2 comparisons). Total `7 + 2 = 9`. Check: sorted `1 2 3 5 6 7 8 9`.

**3.** Explain why a linear scan that keeps the current minimum cannot be combined with "minimum of the champion's opponents" to beat `2n − 3` in the worst case.

**Solution.** In a scan the current minimum is compared with every later element. If the minimum is the first element, it beats all `n − 1` others, so the runner-up search must examine `n − 1` candidates, costing `n − 2` more. Total `2n − 3`. The tournament's advantage is that every element, the champion included, plays at most ⌈lg n⌉ matches.

**4.** Describe how to find both the smallest and the third smallest of 16 elements, and count comparisons in the worst case.

**Solution.** Tournament: 15 comparisons; the champion has 4 opponents, and their minimum (3 comparisons) is the runner-up `s`. The third smallest lost directly to the champion or directly to `s`. The candidates are the champion's other 3 opponents plus the opponents `s` beat before it lost, at most 3 of them (it lost to the champion in some round ≤ 4). Picking the minimum of at most 6 candidates costs at most 5. Total at most `15 + 3 + 5 = 23`.
