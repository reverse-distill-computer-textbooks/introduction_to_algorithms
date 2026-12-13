# Binary Search

## What it is
Searching a **sorted** array by repeatedly comparing the target with the middle element and discarding half of the remaining range. Exercise 2.3-5 asks for the pseudocode and a proof that it takes Θ(lg n) in the worst case; Exercise 2.3-7 combines sorting with a sweep to decide whether two elements sum to `x`.

**Problem statement.** Input: an array $A[0..n-1]$ sorted in non-decreasing order and a value $v$. Output: an index $i$ with $A[i] = v$, or NIL. Binary search is the canonical example of **decrease-and-conquer**: one comparison throws away about half of the candidates.

## How it works
```mermaid
flowchart TB
  S["search 11 in [2 3 5 7 11 13 17 19]"] --> M1["mid = 7 → 11 > 7 → go right"]
  M1 --> M2["[11 13 17 19], mid = 13 → 11 < 13 → go left"]
  M2 --> M3["[11] → found at index 4"]
```
Recurrence: `T(n) = T(n/2) + Θ(1)`, i.e. `Θ(lg n)` by the [master theorem](#/master_theorem).

### Pseudocode (half-open interval $[lo, hi)$, as in the implementation)
```text
BINARY-SEARCH(A[0..n-1], v)
  lo = 0; hi = n                  # candidates are A[lo..hi-1]
  while lo < hi
      mid = lo + ⌊(hi - lo)/2⌋     # never overflows, unlike ⌊(lo+hi)/2⌋
      if A[mid] == v
          return mid
      else if A[mid] < v
          lo = mid + 1             # v, if present, is right of mid
      else
          hi = mid                 # v, if present, is left of mid
  return NIL
```

**Lower-bound variant** (first index whose value is $\ge v$, useful with duplicates or for insertion points):
```text
LOWER-BOUND(A[0..n-1], v)
  lo = 0; hi = n
  while lo < hi
      mid = lo + ⌊(hi - lo)/2⌋
      if A[mid] < v  then lo = mid + 1  else hi = mid
  return lo                        # in 0..n; A[lo] == v iff v is present
```

## Worked example
$A = [4, 9, 15, 23, 42, 57, 61, 70, 88]$ ($n = 9$, 0-indexed).

**Search 23:**

| iteration | lo | hi | mid | A[mid] | action |
|---|---|---|---|---|---|
| 1 | 0 | 9 | 4 | 42 | 23 < 42 → hi = 4 |
| 2 | 0 | 4 | 2 | 15 | 23 > 15 → lo = 3 |
| 3 | 3 | 4 | 3 | 23 | found, return 3 |

**Search 50 (absent):** mids 4 (42 < 50, lo = 5), 7 (70 > 50, hi = 7), 6 (61 > 50, hi = 6), 5 (57 > 50, hi = 5); now lo = hi = 5, return NIL after 4 iterations. Note $\lfloor \lg 9 \rfloor + 1 = 4$: this is a worst-case search. Also, lo = 5 is exactly where 50 would be inserted.

**Lower bound with duplicates:** $B = [1, 3, 3, 3, 5, 8, 8, 13]$, $v = 3$: mids 4 (5 ≥ 3, hi = 4), 2 (3 ≥ 3, hi = 2), 1 (3 ≥ 3, hi = 1), 0 (1 < 3, lo = 1) → returns 1, the **first** 3. Plain BINARY-SEARCH would have stopped at whichever 3 it hit first (here index 2).

## Correctness
**Invariant.** At every evaluation of the loop test: $0 \le lo \le hi \le n$, and if $v$ occurs in $A$ then it occurs in $A[lo..hi-1]$.

* **Initialization.** $[0, n)$ is the whole array.
* **Maintenance.** If $A[mid] < v$, then because $A$ is sorted every $A[i]$ with $i \le mid$ is $< v$, so any occurrence lies in $[mid+1, hi)$. Symmetrically, $A[mid] > v$ puts every occurrence in $[lo, mid)$. If $A[mid] = v$ we return a correct index.
* **Termination.** Each iteration shrinks $hi - lo$ (see below), so the loop ends. If it ends because $lo = hi$, the candidate range is empty, so by the invariant $v$ is absent and NIL is correct. ∎

For LOWER-BOUND the invariant is: every index $< lo$ holds a value $< v$, and every index $\ge hi$ holds a value $\ge v$. At exit $lo = hi$, so $lo$ is the first index with value $\ge v$.

## Complexity
Θ(lg n) comparisons worst case, Θ(1) best case; O(1) space iteratively.

**Exact worst case.** Let $m = hi - lo$. The next range has size $mid - lo = \lfloor m/2 \rfloor$ or $hi - mid - 1 = \lceil m/2 \rceil - 1 \le \lfloor m/2 \rfloor$. So after $k$ iterations the size is at most $\lfloor n / 2^k \rfloor$, and an iteration runs only while the size is $\ge 1$, i.e. only while $k \le \lfloor \lg n \rfloor$. Hence at most $\lfloor \lg n \rfloor + 1$ iterations, and some absent key attains it: $\Theta(\lg n)$. (The bound was checked by brute force for every $n < 2000$.) For $n = 10^6$ that is 20 iterations versus up to $10^6$ for [linear search](#/linear_search).

**Recurrence view:** $T(n) = T(\lfloor n/2 \rfloor) + \Theta(1)$, master theorem case 2 with $a = 1$, $b = 2$, $n^{\log_2 1} = 1$: $T(n) = \Theta(\lg n)$.

**Space:** $O(1)$ iterative; the recursive version uses $\Theta(\lg n)$ stack unless the compiler eliminates the tail call.

**Optimality.** Any comparison-based search must distinguish $n+1$ outcomes (each index, or absent); a binary decision tree with $n+1$ leaves has height $\ge \lceil \lg(n+1) \rceil$, so $\Omega(\lg n)$ comparisons are necessary in the worst case.

## When to use it
Any sorted, random-access collection; also on monotone predicates ("smallest x such that f(x) is true"). It is the engine behind the Θ(n lg n) two-sum test and many divide-and-conquer proofs.

**Binary search on the answer.** If a predicate $P(x)$ is false for all $x < x^*$ and true for all $x \ge x^*$, the same loop finds $x^*$ in $O(\lg(\text{range}))$ evaluations of $P$ — e.g. integer square roots, minimum feasible capacity, or the root bracketing used by the [Akra–Bazzi](#/akra_bazzi) implementation (bisection on reals). Related: [binary insertion sort](#/insertion_merge_hybrids), [dynamic binary search](#/dynamic_binary_search), [median of two sorted arrays](#/median_two_sorted).

## Exam traps
* The array must be **sorted** (and random-access: on a linked list, reaching the middle costs $\Theta(n)$, so the total becomes $\Theta(n)$).
* Mixing interval conventions is the classic bug: with half-open $[lo, hi)$ use `lo < hi` and `hi = mid`; with closed $[lo, hi]$ use `lo ≤ hi` and `hi = mid - 1`. Mixing them loops forever or skips elements.
* `mid = (lo + hi)/2` can overflow fixed-width integers for huge arrays; `lo + (hi - lo)/2` cannot.
* With duplicates, plain binary search returns *some* occurrence, not necessarily the first.
* Worst case is $\lfloor \lg n \rfloor + 1$ iterations, not $\lg n$ — e.g. $n = 1000$ needs up to 10.

## Practice problems
1. What is the maximum number of loop iterations of BINARY-SEARCH for $n = 1000$ and for $n = 1024$?
   **Solution.** $\lfloor \lg 1000 \rfloor + 1 = 9 + 1 = 10$; $\lfloor \lg 1024 \rfloor + 1 = 10 + 1 = 11$.
2. Trace LOWER-BOUND on $B = [1, 3, 3, 3, 5, 8, 8, 13]$ for $v = 6$ and $v = 20$.
   **Solution.** $v = 6$: (lo, hi, mid) = (0, 8, 4): 5 < 6 → lo = 5; (5, 8, 6): 8 ≥ 6 → hi = 6; (5, 6, 5): 8 ≥ 6 → hi = 5; return 5 — the position where 6 would be inserted. $v = 20$: every comparison moves lo right; returns 8 = $n$ ("past the end").
3. Use binary search on a monotone predicate to compute $\lfloor \sqrt{200} \rfloor$, keeping the invariant $lo^2 \le 200 < hi^2$ starting from $lo = 0$, $hi = 201$.
   **Solution.** Loop while $hi - lo > 1$ with $mid = \lfloor (lo+hi)/2 \rfloor$: mid 100 (10000 > 200, hi = 100), 50 (hi = 50), 25 (hi = 25), 12 (144 ≤ 200, lo = 12), 18 (324, hi = 18), 15 (225, hi = 15), 13 (169, lo = 13), 14 (196, lo = 14). Now $hi - lo = 1$: answer 14 (indeed $14^2 = 196 \le 200 < 225$).
4. Why does the closed-interval loop `while lo ≤ hi` with update `hi = mid` (instead of `mid - 1`) fail?
   **Solution.** When $lo = hi$, $mid = lo$; if $A[mid] > v$ the update sets $hi = mid = lo$ and nothing changes, so the loop never terminates. The termination argument needs every iteration to strictly shrink the range.
5. A sorted array of distinct integers has been rotated (e.g. $[15, 23, 42, 4, 9]$). Find the index of the minimum in $O(\lg n)$.
   **Solution.** Keep $[lo, hi]$ closed with the minimum inside; while $lo < hi$, let $mid = \lfloor (lo+hi)/2 \rfloor$: if $A[mid] > A[hi]$ the drop is right of $mid$, so $lo = mid + 1$; otherwise the minimum is at or left of $mid$, so $hi = mid$. The range strictly shrinks and keeps the minimum. On the example: (0, 4, 2): 42 > 9 → lo = 3; (3, 4, 3): 4 ≤ 9 → hi = 3; answer index 3 (value 4).

## In this implementation
* `binary_search` (iterative, half-open interval, overflow-safe midpoint)
* `binary_search_rec` (recursive)
* `has_pair_with_sum` — Exercise 2.3-7, done with sort + two pointers.
