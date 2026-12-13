# Building a Heap by Insertion vs. BUILD-MAX-HEAP

## What it is
[Heapsort](#/heapsort)'s `BUILD-MAX-HEAP` heapifies from the bottom up in `Θ(n)`. Problem 6-1 considers the obvious alternative, `BUILD-MAX-HEAP′`, which builds the heap by calling `MAX-HEAP-INSERT` on each element in turn, and asks you to compare them.

**Problem.** Given an unordered array $A[0..n-1]$, rearrange it in place into a max-heap ($A[\lfloor (i-1)/2 \rfloor] \ge A[i]$ for all $i > 0$). Both procedures solve it; they differ in direction of repair and in cost.

## How it works
* **Insertion version:** element `i` sifts **up** along a path of length up to `⌊lg i⌋`. For increasing input every element climbs to the root: `Σ lg i = Θ(n lg n)` swaps. (A matching `Ω(n lg n)` lower bound shows the analysis is tight.)
* **Bottom-up version:** most nodes are near the leaves and sift down only a short distance: `Σ_h ⌈n/2^{h+1}⌉·h = O(n)`.
* The two procedures **do not always create the same heap**: for `⟨1, 2, 3⟩` insertion gives `⟨3, 1, 2⟩` while heapify gives `⟨3, 2, 1⟩`.

```mermaid
flowchart LR
  A["1 2 3"] -->|"insert 2: swap with 1"| B["2 1 3"] -->|"insert 3: swap with 2"| C["3 1 2"]
  A -->|"heapify root: swap with larger child 3"| D["3 2 1"]
```

```text
BUILD-MAX-HEAP'(A)                 // insertion version, in place
  for i = 1 to n-1:                // A[0..i-1] is already a heap
      j = i
      while j > 0 and A[parent(j)] < A[j]:
          swap A[j], A[parent(j)] ; j = parent(j)

BUILD-MAX-HEAP(A)                  // bottom-up version
  for i = floor(n/2)-1 downto 0:
      MAX-HEAPIFY(A, i, n)         // sift down
```

The key asymmetry: sifting **up** costs the *depth* of a node, sifting **down** costs its *height*. In a heap almost all nodes are deep (half are leaves) but have small height, so summing depths gives $n \lg n$ while summing heights gives $n$.

## Worked example
Input `[4, 1, 3, 2, 5]`.

```text
Insertion (BUILD-MAX-HEAP')                  Bottom-up (BUILD-MAX-HEAP)
 i=1: 1 under 4, ok        [4,1,3,2,5]        i=1: 1 vs children 2,5 -> swap 5
 i=2: 3 under 4, ok        [4,1,3,2,5]                           [4,5,3,2,1]
 i=3: 2 > parent 1, swap   [4,2,3,1,5]        i=0: 4 vs children 5,3 -> swap 5
 i=4: 5 > parent 2, swap;                          4 vs children 2,1 -> stop
      5 > parent 4, swap   [5,4,3,1,2]                           [5,4,3,2,1]
 3 swaps, heap [5,4,3,1,2]                     2 swaps, heap [5,4,3,2,1]
```
Both outputs are valid max-heaps, but they differ (positions 3 and 4). Checked with the repo's `build_by_insertion` / `build_by_heapify`.

**Ascending input** (worst case for insertion) — swap counts measured with the repo code:

| n | insertion swaps | formula $\sum_{i=2}^{n}\lfloor \lg i\rfloor$ | bottom-up swaps |
|---|---|---|---|
| 7 | 10 | 10 | 4 |
| 8 | 13 | 13 | 6 |
| 16 | 38 | 38 | 13 |
| 1000 | 7987 | 7987 | 992 |

## Correctness
**Insertion version**, loop invariant: *before iteration $i$, $A[0..i-1]$ is a max-heap.* Initially $A[0..0]$ is a one-element heap. Iteration $i$ is exactly MAX-HEAP-INSERT of $A[i]$ into the heap $A[0..i-1]$ (equivalently, INCREASE-KEY from $-\infty$), whose correctness is shown in [priority queue](#/heap_priority_queue). At termination $A[0..n-1]$ is a heap. The bottom-up version's invariant ("nodes $i+1..n-1$ root heaps") is proved in [heapsort](#/heapsort).

## Complexity
Insertion build `Θ(n lg n)` worst case; bottom-up build `Θ(n)`.

**Upper bound, insertion.** Element at 1-based position $i$ has depth $\lfloor \lg i \rfloor$, so the total number of swaps is at most
$$\sum_{i=1}^{n} \lfloor \lg i \rfloor = (n+1)\lfloor \lg n\rfloor - 2^{\lfloor \lg n\rfloor+1} + 2 = O(n \lg n).$$

**Lower bound, insertion.** On ascending input each new element is the largest so far, so it climbs all the way to the root: exactly $\lfloor \lg i \rfloor$ swaps. The last $n/2$ elements each have $\lfloor \lg i\rfloor \ge \lg n - 2$, so the total is at least $(n/2)(\lg n - 2) = \Omega(n \lg n)$. Hence the worst case is Θ(n lg n).

**Bottom-up**, by summing heights: $\sum_h \lceil n/2^{h+1} \rceil h \le n \sum_h h/2^h + O(\lg^2 n) = O(n)$; at most about $n$ swaps.

**Average case (companion material).** On random permutations the insertion build is also linear on average, because a random new element rarely climbs far; repo experiments give about 1.28 swaps per element for insertion versus 0.74 for bottom-up ($n = 10^5$, five trials). The Θ(n lg n) gap is a *worst-case* statement.

Space: both are in place, $O(1)$ extra.

## When to use it
Bottom-up heapify whenever all data is available at once (heapsort, `heapq.heapify`); insertion when elements arrive online ([priority queue](#/heap_priority_queue)).

## In this implementation
Both builders count swaps; tests assert validity, that results differ for many random inputs, and that ascending input shows the `n lg n` versus `n` gap. In the Python mirror, `build_by_insertion` sifts each `a[i]` up for `i = 1 … n−1`, `build_by_heapify` sifts down from `n//2 − 1` to 0, and both return their swap counts.

## Exam traps
- "Both build a heap, so they give the same heap" — false; a counterexample with 3 elements suffices.
- Insertion build is Θ(n lg n) in the **worst** case, not on every input: on a descending array it makes 0 swaps.
- When proving the Ω(n lg n) bound you must exhibit a bad input (ascending order) — an upper-bound argument alone does not prove tightness.
- Do not confuse depth (sift-up cost) with height (sift-down cost).

## Practice problems
1. How many swaps does BUILD-MAX-HEAP′ make on the ascending array `1..8`? On the descending array `8..1`?

   **Solution.** Ascending: each element at 1-based position $i$ rises $\lfloor \lg i\rfloor$ levels: $0+1+1+2+2+2+2+3 = 13$ (matches the table). Descending: every new element is smaller than everything already there, so 0 swaps — the array is already a heap.

2. Give a 3-element input on which both procedures produce the **same** heap, and one on which they differ.

   **Solution.** `[1, 3, 2]`: insertion swaps 3 above 1 giving `[3,1,2]`; 2 is under 3, fine → `[3,1,2]`. Bottom-up: root 1 swaps with larger child 3 → `[3,1,2]`. Same. `[1, 2, 3]` differs: `[3,1,2]` versus `[3,2,1]` (shown above).

3. Prove that the total number of swaps made by BUILD-MAX-HEAP′ is at most $\sum_{i=1}^n \lfloor \lg i \rfloor$ and evaluate it for $n = 31$.

   **Solution.** Element $i$ starts at depth $\lfloor \lg i\rfloor$ and each swap moves it up one level, so it makes at most that many swaps; sum over $i$. For $n = 31$, $\lfloor \lg n\rfloor = 4$: $(32)(4) - 2^5 + 2 = 128 - 32 + 2 = 98$.

4. An online system receives $n$ readings one at a time and must be able to report the maximum after each arrival. Which build should it use and what is the total cost?

   **Solution.** The data is not available at once, so it must insert one element at a time: Θ(n lg n) worst case in total, O(lg n) per arrival, with MAXIMUM in O(1). If the readings could be buffered and only the final maximum mattered, a single bottom-up build (or just a linear scan) would be Θ(n).
