# Priority Queue (Binary Heap)

## What it is
A **max-priority queue** maintains a set `S` of keyed elements and supports `INSERT`, `MAXIMUM`, `EXTRACT-MAX` and `INCREASE-KEY`. The binary heap of [heapsort](#/heapsort) implements all of them in O(lg n); a min-priority queue is symmetric.

**Operations (max version), precisely:**
- `INSERT(S, x)` — $S \leftarrow S \cup \{x\}$.
- `MAXIMUM(S)` — return the element with the largest key (without removing it).
- `EXTRACT-MAX(S)` — remove and return the element with the largest key; error ("heap underflow") if $S$ is empty.
- `INCREASE-KEY(S, x, k)` — set $x$'s key to $k$, where $k$ must be **at least** the current key; otherwise it is an error.

The min version has `INSERT`, `MINIMUM`, `EXTRACT-MIN`, `DECREASE-KEY`. Elements usually carry satellite data (a job, a graph vertex); the application needs a **handle** — the element's current array index, updated on every swap — to call INCREASE-KEY on a particular element.

## How it works
* `INSERT` appends at the end and **sifts up** while the parent is smaller.
* `EXTRACT-MAX` swaps the root with the last element, removes it, and **sifts down** the new root.
* `INCREASE-KEY(i, k)` overwrites the key and sifts up.
* `DELETE(i)` (Exercise 6.5-8) swaps with the last element then repairs in whichever direction is needed.

```mermaid
flowchart LR
  I["INSERT 10"] --> U["append at leaf"] --> S["sift up while parent < key"]
  E["EXTRACT-MAX"] --> R["move last element to root"] --> D["sift down (MAX-HEAPIFY)"]
```

```text
HEAP-MAXIMUM(A)        return A[0]                       // error if empty

HEAP-EXTRACT-MAX(A)
  if size == 0: error "underflow"
  max = A[0]
  A[0] = A[size-1] ; size = size - 1
  MAX-HEAPIFY(A, 0, size)               // sift down
  return max

HEAP-INCREASE-KEY(A, i, key)
  if key < A[i]: error "new key is smaller than current key"
  A[i] = key
  while i > 0 and A[parent(i)] < A[i]:  // sift up
      swap A[i], A[parent(i)] ; i = parent(i)

MAX-HEAP-INSERT(A, key)
  size = size + 1 ; A[size-1] = -infinity
  HEAP-INCREASE-KEY(A, size-1, key)

HEAP-DELETE(A, i)
  swap A[i], A[size-1] ; size = size - 1
  if i < size: sift A[i] up, then sift it down   // only one of them moves it
```

## Worked example
Start from the max-heap `[25, 13, 20, 8, 7, 17, 2, 5, 4]` (indices 0–8).

```text
INSERT 22        : place at index 9; parent 4 holds 7  -> swap
                   index 4; parent 1 holds 13          -> swap
                   index 1; parent 0 holds 25 >= 22    -> stop
                   [25, 22, 20, 8, 13, 17, 2, 5, 4, 7]
EXTRACT-MAX      : return 25; move last (7) to root: [7, 22, 20, 8, 13, 17, 2, 5, 4]
                   7 vs children 22, 20 -> swap with 22 (index 1)
                   7 vs children 8, 13  -> swap with 13 (index 4); index 4 is a leaf
                   [22, 13, 20, 8, 7, 17, 2, 5, 4]
INCREASE-KEY(7, 30): A[7] = 30; swap with 8 (idx 3), 13 (idx 1), 22 (idx 0)
                   [30, 22, 20, 13, 7, 17, 2, 8, 4]
DELETE(2)        : remove 20: last element 4 moves to index 2: [30, 22, 4, 13, 7, 17, 2, 8]
                   sift up: parent 30 >= 4, no move; sift down: swap with 17
                   [30, 22, 17, 13, 7, 4, 2, 8]
```
Every state above was produced by the repo's Python `PriorityQueue` and passes `is_max_heap`.

**Why DELETE may need to sift *up*:** in `[10, 3, 9, 2, 1, 8, 7]` delete index 4 (value 1). The last element 7 comes from the *right* subtree and lands under 3, so it must rise: result `[10, 7, 9, 2, 3, 8]`. Sifting down alone would leave 3 above 7.

## Correctness
- **EXTRACT-MAX:** after moving the last element to the root, both subtrees of the root are still heaps, which is exactly MAX-HEAPIFY's precondition.
- **INCREASE-KEY** loop invariant: *the array is a max-heap except that $A[i]$ may be larger than $A[\text{parent}(i)]$; moreover, if $i$ has a parent, $A[\text{parent}(i)] \ge$ the keys of $i$'s children.* Initially only $A[i]$ changed (it grew), so it can only conflict with its parent. A swap moves the parent's old value down to $i$; that value was ≥ the old $A[i]$ ≥ $i$'s children, so the heap holds at $i$, and the only possible violation moves up one level. The loop ends at the root or when $A[\text{parent}(i)] \ge A[i]$: a valid heap.
- **INSERT** = append $-\infty$ (which never violates the property) and then INCREASE-KEY.
- **DELETE:** the replacement value can be too large for its new parent (if it came from another subtree) or too small for its children, never both; one sift repairs it.

## Complexity
| Operation | Time |
|---|---|
| MAXIMUM | Θ(1) |
| INSERT, EXTRACT-MAX, INCREASE-KEY, DELETE | O(lg n) |
| Build from n items | Θ(n) |

Each sift moves one level per step and the height is $\lfloor \lg n \rfloor$. Space: Θ(n) for the array, O(1) extra. Comparison with alternatives:

| Structure | INSERT | EXTRACT-MAX | INCREASE-KEY |
|---|---|---|---|
| unsorted array | Θ(1) | Θ(n) | Θ(1) |
| sorted array | Θ(n) | Θ(1) | Θ(n) |
| binary heap | O(lg n) | O(lg n) | O(lg n) |
| [d-ary heap](#/d_ary_heap) | O(log_d n) | O(d log_d n) | O(log_d n) |
| [Fibonacci heap](#/fibonacci_heap) (amortized) | O(1) | O(lg n) | O(1) |

Lower bound: a priority queue in the comparison model cannot make both INSERT and EXTRACT-MAX $o(\lg n)$, because $n$ inserts followed by $n$ extracts would sort in $o(n \lg n)$ comparisons, contradicting the [decision-tree bound](#/decision_tree_lower_bound).

## When to use it
Job scheduling, event-driven simulation, Huffman coding ([greedy](#/huffman)), [Dijkstra](#/dijkstra), [Prim](#/mst_prim), and k-way merging (Exercise 6.5-9: merge `k` sorted lists in O(n lg k)). Max-queues schedule highest-priority jobs first; min-queues drive event simulation (next event time) and Dijkstra (DECREASE-KEY on a tentative distance; $O((V+E)\lg V)$ with a binary heap).

**k-way merge.** Put the head of each of the $k$ lists into a min-heap keyed by value (with the list number as satellite data). Repeatedly EXTRACT-MIN, output it, and INSERT the next element of the same list. The heap never holds more than $k$ items, and each of the $n$ output elements costs one extract and at most one insert: $O(n \lg k)$ total, $O(k)$ extra space. Example: merging `[1,6,9]`, `[2,3,11]`, `[4,5]` gives `[1,2,3,4,5,6,9,11]` (repo output).

## In this implementation
`PriorityQueue<T>` is generic over `PartialOrd`; wrapping keys in `std::cmp::Reverse` gives a min-queue, which `merge_sorted_lists` uses. In the Python mirror `extract_max` returns `None` on an empty queue, `increase_key` raises `ValueError` if the new key is smaller, and `delete(i)` swaps with the last element, pops, then calls both `_sift_up` and `_sift_down` at `i`; `merge_sorted_lists` stores `(value, list index, position)` triples in a reversed-order wrapper.

## Exam traps
- INSERT's sift-up and EXTRACT-MAX's sift-down are different directions; the **build** procedure uses sift-down from the bottom, not repeated inserts ([that costs Θ(n lg n)](#/heap_build_by_insertion)).
- INCREASE-KEY in a **max**-heap only moves up. To *decrease* a key in a max-heap you must sift down instead.
- A heap is **not** a search structure: finding an element by key is Θ(n). INCREASE-KEY needs the element's index (a handle).
- The k-way merge heap has size $k$, not $n$: the bound is $O(n \lg k)$, and $O(n \lg n)$ is a weaker answer.
- After EXTRACT-MAX the array still physically contains the old maximum past `size`; only `size` decides what is in the heap.

## Practice problems
1. Starting from an empty max-heap, perform INSERT 5, 9, 3, 7, then EXTRACT-MAX, INSERT 8, EXTRACT-MAX. Give each returned value and the final array.

   **Solution.** Inserts: `[5]` → `[9,5]` (9 rises) → `[9,5,3]` → 7 goes to index 3 under 5 and rises: `[9,7,3,5]`. EXTRACT-MAX returns 9; 5 moves to the root and sinks below 7: `[7,5,3]`. INSERT 8 at index 3 under 5, rises past 5 and 7: `[8,7,3,5]`. EXTRACT-MAX returns 8; 5 to the root, sinks below 7: final `[7,5,3]`. Returned values: 9, 8.

2. Show how to implement a FIFO queue and a stack with a priority queue.

   **Solution.** Keep a counter $t$ incremented on every insertion. For a **stack** insert with priority $t$ into a max-queue (the newest has the largest priority, so it leaves first). For a **queue** use priority $-t$ (or a min-queue with priority $t$), so the oldest leaves first. Each operation costs O(lg n), so this is a reduction, not an efficient implementation.

3. Give an O(lg n) DECREASE-KEY for a max-heap and justify its correctness.

   **Solution.** Set $A[i] \leftarrow k$ (with $k \le A[i]$) and call MAX-HEAPIFY$(A, i)$. The parent of $i$ was ≥ the old key ≥ $k$, so nothing above breaks; below $i$ both subtrees are heaps, which is MAX-HEAPIFY's precondition. Cost O(height) = O(lg n).

4. You must merge $k = 1000$ sorted lists with $n = 10^6$ elements in total. Estimate heap comparisons for the heap method versus repeatedly scanning all list heads.

   **Solution.** Heap: about $2\lg k \approx 20$ comparisons per sift-down, ~$n \cdot 2 \lg k \approx 2 \times 10^7$. Scanning heads: $k - 1 = 999$ comparisons per output element, ~$10^9$. The heap is about 50 times better, matching $O(n \lg k)$ versus $O(nk)$.

5. (Companion) Given a max-heap of $n$ elements stored in an array, find the $k$-th largest in $O(k \lg k)$ time without modifying it.

   **Solution.** Use a second max-heap $H$ of *indices*, keyed by $A[\cdot]$. Insert index 0. Repeat $k$ times: extract the index $j$ with the largest key; on the $k$-th extraction return $A[j]$; otherwise insert $j$'s children $2j+1, 2j+2$ (if they exist). The candidates are always the "frontier" below the elements already removed, so the next largest is among them. $H$ grows by at most one per round, so it has at most $k+1$ entries and each operation costs $O(\lg k)$.
