# Heapsort

## What it is
Heapsort combines the best properties of merge sort (Θ(n lg n) worst case) and insertion sort (in place). It is built on the **binary heap**: an array viewed as a nearly complete binary tree in which every parent is at least as large as its children (max-heap property). With 0-based indexing, the children of `i` are `2i+1` and `2i+2`.

**Definitions you must know.**
- A **nearly complete binary tree** is full on every level except possibly the last, which is filled from the left. Stored level by level in an array it needs no pointers: node $i$ has parent $\lfloor (i-1)/2 \rfloor$, left child $2i+1$, right child $2i+2$ (with the book's 1-based indexing: parent $\lfloor i/2 \rfloor$, children $2i$ and $2i+1$).
- **Max-heap property:** $A[\text{parent}(i)] \ge A[i]$ for every $i > 0$. So the maximum is at the root and every root-to-leaf path is non-increasing. A **min-heap** reverses the inequality.
- The **height** of a node is the number of edges on the longest downward path to a leaf; an $n$-element heap has height $\lfloor \lg n \rfloor$.
- In an $n$-element heap the **leaves** are exactly the indices $\lfloor n/2 \rfloor, \dots, n-1$ (0-based), and there are at most $\lceil n/2^{h+1} \rceil$ nodes of height $h$.

The **sorting problem**: given $\langle a_1,\dots,a_n \rangle$, output a permutation $\langle a'_1,\dots,a'_n \rangle$ with $a'_1 \le \dots \le a'_n$. Heapsort uses a max-heap and fills the array from the right.

## How it works
* `MAX-HEAPIFY(A, i)` — swap `A[i]` with its larger child until the heap property holds below `i`. O(lg n).
* `BUILD-MAX-HEAP(A)` — call `MAX-HEAPIFY` on `⌊n/2⌋−1 … 0`. Surprisingly **Θ(n)**, not Θ(n lg n), because most nodes are near the leaves.
* `HEAPSORT(A)` — build the heap; swap the root (maximum) with the last element, shrink the heap by one, restore with `MAX-HEAPIFY`; repeat.

```mermaid
flowchart TB
  r16["16"] --> a14["14"]
  r16 --> a10["10"]
  a14 --> a8["8"]
  a14 --> a7["7"]
  a10 --> a9["9"]
  a10 --> a3["3"]
  a8 --> a2["2"]
  a8 --> a4["4"]
  a7 --> a1["1"]
```
Array form: `[16, 14, 10, 8, 7, 9, 3, 2, 4, 1]`.

Pseudocode (0-based, `size` = current heap size):

```text
MAX-HEAPIFY(A, i, size)        // pre: subtrees at 2i+1 and 2i+2 are max-heaps
  l = 2i+1 ; r = 2i+2 ; largest = i
  if l < size and A[l] > A[largest]: largest = l
  if r < size and A[r] > A[largest]: largest = r
  if largest != i:
      swap A[i], A[largest]
      MAX-HEAPIFY(A, largest, size)   // the value moved down may violate there

BUILD-MAX-HEAP(A)
  for i = floor(n/2) - 1 downto 0:    // leaves are already 1-element heaps
      MAX-HEAPIFY(A, i, n)

HEAPSORT(A)
  BUILD-MAX-HEAP(A)
  for end = n-1 downto 1:
      swap A[0], A[end]               // current maximum goes to its final slot
      MAX-HEAPIFY(A, 0, end)          // heap is now A[0..end-1]
```

## Worked example
Sort `A = [5, 13, 2, 25, 7, 17, 20, 8, 4]` ($n = 9$, internal nodes are indices 3, 2, 1, 0).

```text
BUILD-MAX-HEAP
 i=3 (25): children 8, 4 are smaller           -> no change
 i=2 (2) : larger child 20 at index 6, swap    -> [5,13,20,25,7,17,2,8,4]
 i=1 (13): larger child 25 at index 3, swap;
           13 now at 3 has children 8, 4: stop -> [5,25,20,13,7,17,2,8,4]
 i=0 (5) : swap with 25 (idx 1), then 13 (idx 3), then 8 (idx 7)
                                               -> [25,13,20,8,7,17,2,5,4]
HEAPSORT  (heap part | sorted part)
 swap 25<->4, heapify -> [20,13,17,8,7,4,2,5] | [25]
 swap 20<->5, heapify -> [17,13,5,8,7,4,2]    | [20,25]
 swap 17<->2, heapify -> [13,8,5,2,7,4]       | [17,20,25]
 swap 13<->4, heapify -> [8,7,5,2,4]          | [13,17,20,25]
 swap  8<->4, heapify -> [7,4,5,2]            | [8,13,17,20,25]
 swap  7<->2, heapify -> [5,4,2]              | [7,8,13,17,20,25]
 swap  5<->2, heapify -> [4,2]                | [5,7,8,13,17,20,25]
 swap  4<->2          -> [2]                  | [4,5,7,8,13,17,20,25]
```
Result `[2, 4, 5, 7, 8, 13, 17, 20, 25]` (checked by running the trace in Python). BUILD-MAX-HEAP made only 5 swaps in total, 3 of them for the root.

## Correctness
**MAX-HEAPIFY.** If both child subtrees are max-heaps, after the swap node $i$ holds the largest of three values, which is ≥ everything in both subtrees. Only the subtree that received the smaller value can be broken, and it again satisfies the precondition (its children's subtrees are untouched heaps). Induction on height finishes the proof.

**BUILD-MAX-HEAP**, loop invariant: *at the start of each iteration, each node $i+1, \dots, n-1$ is the root of a max-heap.*
- *Initialization:* $i = \lfloor n/2 \rfloor - 1$, so nodes $i+1, \dots$ are leaves — trivial heaps.
- *Maintenance:* the children of $i$ have larger indices, so they root heaps; MAX-HEAPIFY's precondition holds, and afterwards $i$ roots a heap too (heaps at other indices are untouched).
- *Termination:* $i = -1$, so node 0 roots a max-heap.

**HEAPSORT**, loop invariant: *$A[0..end]$ is a max-heap holding the $end+1$ smallest elements, and $A[end+1..n-1]$ holds the $n-end-1$ largest elements in sorted order.* Swapping the root (the maximum of the heap part) into position `end` extends the sorted suffix; MAX-HEAPIFY at the root restores the heap because both subtrees of the root are still heaps.

## Complexity
Θ(n lg n) worst case, O(1) extra space, not stable. `BUILD-MAX-HEAP` is Θ(n). (If all keys are equal, MAX-HEAPIFY stops at once and heapsort takes Θ(n); for distinct keys even the best case is Θ(n lg n).)

- **MAX-HEAPIFY:** Θ(1) work per level, so O(h) at a node of height h and O(lg n) at the root. As a recurrence: a child's subtree has at most $2n/3$ nodes (when the bottom level is exactly half full), so $T(n) \le T(2n/3) + \Theta(1) = O(\lg n)$ by case 2 of the [master theorem](#/master_theorem).
- **BUILD-MAX-HEAP:** the naive bound is $n/2$ calls × $O(\lg n)$. The tight bound sums heights:
$$\sum_{h=0}^{\lfloor \lg n\rfloor} \left\lceil \frac{n}{2^{h+1}} \right\rceil O(h) = O\!\left(n \sum_{h\ge 0} \frac{h}{2^h}\right) = O(2n) = O(n),$$
using $\sum_{h\ge0} h x^h = x/(1-x)^2$ at $x = 1/2$. Intuition: half the nodes are leaves (cost 0), a quarter have height 1, and so on. For a perfect tree with $n = 2^k - 1$ nodes the worst-case swap count is exactly $n - k$ (4 swaps for $n = 7$, 11 for $n = 15$).
- **HEAPSORT:** Θ(n) build + $(n-1)$ calls of $O(\lg n)$ = $O(n \lg n)$. Every comparison sort needs Ω(n lg n) in the worst case ([decision-tree lower bound](#/decision_tree_lower_bound)), so heapsort is asymptotically optimal.
- **Comparisons:** about $2n \lg n$ in the worst case (two per level of each sift-down), more than merge sort's $\approx n \lg n$ — part of why heapsort is slower in practice.
- **Space:** $O(1)$ extra with an iterative MAX-HEAPIFY ($O(\lg n)$ stack if written recursively).

## When to use it
Guaranteed worst-case time with no extra memory (embedded systems); the heap itself is the standard [priority queue](#/heap_priority_queue). Quicksort is usually faster in practice because of cache behaviour. Introsort (used by C++ `std::sort`) switches from quicksort to heapsort when the recursion gets too deep, getting quicksort's speed with heapsort's guarantee. For only the *k* largest items you need just the build plus *k* extractions — see [the i largest numbers](#/largest_i_numbers). Related: [building by insertion](#/heap_build_by_insertion) (Θ(n lg n)) and [d-ary heaps](#/d_ary_heap).

## In this implementation
`max_heapify` takes an explicit `heap_size` as in the pseudocode; the book's Figure 6.2 example is a unit test. The Python mirror's `max_heapify` is iterative (a loop instead of tail recursion), `build_max_heap` runs `i` from `n//2 − 1` down to 0, and `is_max_heap` checks `a[(i−1)//2] ≥ a[i]` for every non-root index.

## Exam traps
- BUILD-MAX-HEAP is **Θ(n)**, not Θ(n lg n). "n/2 calls of O(lg n)" is a correct but *not tight* upper bound.
- The build loop must run **downwards** from the last internal node. Running it upwards (0 → n/2) does not always produce a heap, because MAX-HEAPIFY's precondition fails.
- MAX-HEAPIFY swaps with the **larger** child; swapping with the smaller one can put a smaller value above its larger sibling.
- Index formulas depend on the base: 1-based children are `2i, 2i+1`; 0-based are `2i+1, 2i+2`.
- Heapsort is **not stable**: on `[5a, 5b, 3]` (already a heap) the output is `3, 5b, 5a`.
- An ascending array is a *min*-heap, not a max-heap; a descending array is already a max-heap, yet heapsort still takes Θ(n lg n) on distinct keys.

## Practice problems
1. Is `[30, 20, 25, 20, 5, 26]` a max-heap? If not, name the violation.

   **Solution.** Check each child against its parent: index 5 (26) has parent $\lfloor 4/2 \rfloor = 2$ holding 25 < 26, so it is not a heap. The two 20s are fine because the property uses ≥.

2. In a max-heap of $n$ distinct keys, where can the minimum be?

   **Solution.** Every internal node has a child smaller than itself, so the minimum is a leaf: one of indices $\lfloor n/2\rfloor, \dots, n-1$. Finding it still takes Θ(n) — a max-heap does not help with the minimum.

3. What is heapsort's running time on an array already sorted in decreasing order? In increasing order?

   **Solution.** Decreasing order is already a max-heap, so the build does no swaps, but each of the $n-1$ extractions moves a small leaf value to the root, where it sinks about $\lg(\text{heap size})$ levels: Θ(n lg n). Increasing order: Θ(n) build, then again Θ(n lg n) for extractions. Both are Θ(n lg n).

4. What is the largest number of swaps BUILD-MAX-HEAP can perform on 7 elements? Give an input that attains it.

   **Solution.** A node can sink at most its height: root 2, two nodes of height 1 at most 1 each, leaves 0, total $2+1+1 = 4 = n - \lg(n+1)$. Ascending `[1,2,3,4,5,6,7]` attains it: i=2 swaps 3↔7, i=1 swaps 2↔5, i=0 swaps 1↔7 then 1↔6, giving `[7,5,6,4,2,1,3]` after 4 swaps. A brute force over all 5040 permutations confirms 4 is the maximum.
