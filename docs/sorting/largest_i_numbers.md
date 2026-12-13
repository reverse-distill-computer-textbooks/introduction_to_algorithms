# The i Largest Numbers in Sorted Order

## What it is
Given `n` numbers, list the `i` largest in sorted order. Problem 9-1 compares three natural approaches using the tools of Part II — a good exercise in choosing an algorithm by the *relationship between `i` and `n`*.

**Problem.** Input: an unsorted array $A$ of $n$ numbers and an integer $0 \le i \le n$. Output: the $i$ largest elements, in decreasing order (with ties, an element value appears as many times as it occurs among the top $i$). This is the top-$k$ query; with $i = 1$ it is the maximum and with $i = n$ it is sorting.

## How it works
| Method | Idea | Time |
|---|---|---|
| (a) sort | sort all numbers, take the top `i` | `Θ(n lg n)` |
| (b) heap | [build a max-heap](#/heapsort), call `EXTRACT-MAX` `i` times | `Θ(n + i lg n)` |
| (c) selection | find the `i`-th largest with [SELECT](#/select_linear_time), partition around it, sort only the `i` winners | `Θ(n + i lg i)` |

Method (c) is asymptotically best; (b) is simplest and usually fastest in practice for small `i`. The three coincide at `i = Θ(n)` (all `Θ(n lg n)`).

```mermaid
flowchart LR
  A["n numbers"] --> S["(a) sort all"] --> T["take top i"]
  A --> H["(b) heapify + i extractions"]
  A --> Q["(c) select i-th largest, partition, sort i"]
```

```text
TOP-BY-SORT(A, i):   MERGE-SORT(A) ; return A[n-1], A[n-2], ..., A[n-i]

TOP-BY-HEAP(A, i):   BUILD-MAX-HEAP(A)                        // Theta(n)
                     repeat i times: output HEAP-EXTRACT-MAX(A) // O(lg n) each

TOP-BY-SELECT(A, i): t = SELECT(A, n-i+1)       // i-th largest = (n-i+1)-th smallest, Theta(n)
                     W = elements > t ; pad W with copies of t up to i elements   // Theta(n)
                     sort W decreasingly        // Theta(i lg i)
                     return W

TOP-STREAMING(A, i): H = empty min-heap
                     for x in A:                                // one pass, O(i) memory
                         if |H| < i: INSERT(H, x)
                         else if x > MIN(H): replace the minimum by x and sift down
                     return H's elements in decreasing order
```

## Worked example
`A = [15, 3, 27, 8, 27, 11, 4, 19, 6, 22]`, $n = 10$, $i = 4$.

```text
(a) sort: 3 4 6 8 11 15 19 22 27 27 -> top 4 reversed: 27 27 22 19
(b) BUILD-MAX-HEAP -> [27, 22, 27, 19, 15, 11, 4, 8, 6, 3]
    EXTRACT-MAX x4 -> 27, 27, 22, 19
(c) SELECT the (10-4+1) = 7th smallest -> 19
    elements > 19: 27, 27, 22 (3 of them) ; pad with one 19 -> {27, 27, 22, 19}
    sort 4 items -> 27 27 22 19
streaming min-heap of size 4 (contents after each element, sorted for display):
    15:[15] 3:[3,15] 27:[3,15,27] 8:[3,8,15,27] 27:[8,15,27,27] 11:[11,15,27,27]
    4: unchanged  19:[15,19,27,27]  6: unchanged  22:[19,22,27,27]
```
All four methods give `27, 27, 22, 19` (checked with the repo's `by_sorting`, `by_heap`, `by_order_statistic` and a `heapq` streaming loop). The duplicate 27 shows why (c) must handle ties: "elements ≥ 19" would also work here, but with several copies of the threshold it could return more than $i$ items.

## Correctness
- (a) is immediate.
- (b) the $j$-th EXTRACT-MAX returns the $j$-th largest element, because the heap always holds exactly the elements not yet extracted and its root is their maximum.
- (c) let $t$ be the $i$-th largest. Every element $> t$ is among the top $i$, and there are fewer than $i$ of them (counting $t$ itself, at least $i$ elements are ≥ $t$). The top $i$ are exactly the elements $> t$ plus enough copies of $t$.
- Streaming: invariant — after processing a prefix, $H$ holds the $\min(i, \text{prefix length})$ largest elements of the prefix. A new $x$ belongs to the new top $i$ iff it beats the smallest of the current top $i$, which is MIN($H$).

## Complexity
See the table; space `Θ(n)` for all three (or `O(i)` for a size-`i` min-heap streaming variant).

- (a) $\Theta(n \lg n)$ for a comparison sort, regardless of $i$.
- (b) $\Theta(n)$ build + $i$ extractions at $O(\lg n)$ each.
- (c) $\Theta(n)$ worst-case SELECT + $\Theta(n)$ partition + $\Theta(i \lg i)$ sort. (Using [randomized select](#/randomized_select) makes the first term *expected* $\Theta(n)$.)
- Streaming: $O(n \lg i)$ time (each element costs one comparison with the root and possibly an $O(\lg i)$ replacement) and $O(i)$ space — the right choice when the data does not fit in memory.

**A subtle point.** $\Theta(n + i \lg i)$ and $\Theta(n + i \lg n)$ are actually the **same** class for every $i$: if $i \le n/\lg n$ both are $\Theta(n)$; if $i > n/\lg n$ then $\lg i > \lg n - \lg\lg n$, so $\lg i = \Theta(\lg n)$. Method (c) is never asymptotically worse than (b), but it is not asymptotically better either — the difference is in constants (it sorts only $i$ items). Both beat (a) exactly when $i = o(n)$.

**Rough comparison counts** for $n = 10^6$, $i = 100$: (a) $\approx n \lg n \approx 2\times10^7$; (b) $\approx 2n + 2 i \lg n \approx 2\times10^6 + 4000$; (c) a few times $n$ for SELECT (median-of-medians has a large constant) $+ \; i \lg i \approx 700$; streaming $\approx n + (\text{few replacements}) \cdot 2\lg i$.

## When to use it
Top-k queries: leaderboards, search ranking, "k nearest" candidates — streaming implementations keep a min-heap of size `k` for `O(n lg k)`. For a single order statistic without the sorted list, use [SELECT](#/select_linear_time) or [randomized select](#/randomized_select) alone.

## In this implementation
Ties are handled (`by_order_statistic` repeats the threshold value the right number of times); all three methods are cross-checked on 200 random inputs including `i = 0` and `i > n`. In the Python mirror the results are in decreasing order, `i > n` is clamped to $n$, `by_heap` runs `_build_max_heap` then repeated root swaps with `_max_heapify`, and `_select` is a median-of-medians select (groups of 5) that partitions into `<`, `=` and `>` the pivot so duplicates are safe.

## Exam traps
- The $i$-th **largest** is the $(n - i + 1)$-th **smallest**; off-by-one here returns $i+1$ or $i-1$ elements.
- Method (b) is $\Theta(n + i\lg n)$, not $\Theta(i \lg n)$: the Θ(n) build is unavoidable, and every algorithm must read all $n$ inputs.
- Heaps give $\Theta(n)$ build, not $\Theta(n \lg n)$ — see [heapsort](#/heapsort).
- With duplicate values, "take everything ≥ threshold" can return too many items.
- For the streaming method use a **min**-heap of the current winners (to evict the smallest), not a max-heap.

## Practice problems
1. For which $i$ (as a function of $n$) are methods (b) and (c) linear time?

   **Solution.** (b) is $\Theta(n)$ iff $i \lg n = O(n)$, i.e. $i = O(n / \lg n)$. (c) is $\Theta(n)$ iff $i \lg i = O(n)$, which (since $\lg i = \Theta(\lg n)$ in that range) is again $i = O(n/\lg n)$.

2. Run the streaming method with $i = 3$ on `[4, 9, 1, 7, 3, 8]`. What does the heap contain at the end, and how many replacements occurred?

   **Solution.** After 4, 9, 1 the heap is {1, 4, 9}. 7 > 1: replace → {4, 7, 9}. 3 < 4: skip. 8 > 4: replace → {7, 8, 9}. Two replacements; output `9, 8, 7`.

3. Show that any algorithm for this problem needs at least $n - 1$ comparisons even for $i = 1$, and argue why method (b)'s Θ(n) part is therefore unavoidable.

   **Solution.** For $i = 1$ (the maximum), every element except the winner must lose at least one comparison — otherwise an element that never lost could be the true maximum, so the algorithm cannot be sure. Each comparison produces at most one loser, so $n - 1$ comparisons are needed. Hence every method costs $\Omega(n)$, and (b)'s build is optimal up to a constant.

4. You must report the top 1000 of $10^9$ log entries that arrive over the network and cannot be stored. Which method do you use, and what are its time and memory?

   **Solution.** The streaming min-heap: $O(n \lg i) = O(10^9 \cdot 10)$ comparisons in the worst case (much less in practice, since most entries lose to the root after one comparison) and memory for 1000 entries. Methods (a)–(c) all need the whole array in memory.
