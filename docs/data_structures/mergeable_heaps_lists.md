# Mergeable Heaps with Linked Lists

## What it is
A **mergeable heap** supports `MAKE-HEAP`, `INSERT`, `MINIMUM`, `EXTRACT-MIN` and `UNION`. Problem 10-2 asks you to implement it with *linked lists* and compare the costs — a warm-up for the sophisticated structures later in the book.

UNION($H_1$, $H_2$) returns a heap containing all elements of both and destroys the inputs. Whether the two heaps may share elements matters: if a heap is a *set*, a union of overlapping sets must remove duplicates; if the sets are guaranteed **disjoint** (or the heap is a multiset), plain concatenation suffices.

**Learning outcomes.**
- Implement all five operations on sorted and on unsorted lists and give their costs.
- Explain how the disjointness guarantee changes the cost of UNION.
- Recognise why no list representation gives $O(\lg n)$ for everything, motivating binomial and Fibonacci heaps.

## How it works
| Representation | INSERT | MINIMUM | EXTRACT-MIN | UNION |
|---|---|---|---|---|
| (a) **sorted** list | `O(n)` | `O(1)` | `O(1)` | `O(n)` (merge) |
| (b) **unsorted** list | `O(1)` | `O(n)` | `O(n)` | `O(1)` (concatenate) |
| (c) **unsorted** lists, sets to be merged **disjoint** | `O(1)` | `O(n)` | `O(n)` | `O(1)` (concatenate, no duplicate check needed) |

For (b), the `O(1)` UNION assumes duplicates are allowed (multiset semantics). If the heaps are sets that may overlap, an unsorted UNION must find and drop common elements: about $O(n_1 n_2)$ by comparing all pairs, or $O(n \lg n)$ by sorting first — this is exactly the cost that the disjointness guarantee of (c) removes. Sorted lists (a) drop duplicates for free during the merge.

Neither list gives logarithmic time for everything. The later chapters achieve `O(lg n)` for all five operations with [binomial heaps](#/binomial_heap), and amortised `O(1)` `UNION`/`INSERT` with [Fibonacci heaps](#/fibonacci_heap) and [pairing heaps](#/pairing_heap).

```mermaid
flowchart LR
  S["sorted list"] -- "fast query, slow update" --> Q["MIN O(1)"]
  U["unsorted list"] -- "fast update, slow query" --> I["INSERT / UNION O(1)"]
```

### Pseudocode (own notation)
Sorted (ascending, head = minimum):
```text
INSERT(H, k)       walk until the first key ≥ k; splice k before it          O(n)
MINIMUM(H)         return H.head.key                                         O(1)
EXTRACT-MIN(H)     x = H.head; H.head = x.next; return x                     O(1)
UNION(H1, H2)      merge the two sorted lists (as in merge sort),            O(n1 + n2)
                   skipping an element equal to the one just output if sets must stay duplicate-free
```
Unsorted, with head and tail pointers:
```text
INSERT(H, k)       prepend                                                   O(1)
MINIMUM(H)         scan the whole list                                       O(n)
EXTRACT-MIN(H)     scan for the minimum, remember its predecessor, unlink    O(n)
UNION(H1, H2)      H1.tail.next = H2.head; H1.tail = H2.tail                 O(1)  (disjoint/multiset)
```
The tail pointer is what makes concatenation $O(1)$; without it, UNION must walk to the end of one list. A doubly linked circular list with a sentinel gives the same bounds.

## Worked example
Sorted heaps $H_1 = 3 \to 7 \to 9$ and $H_2 = 2 \to 8$:
```text
UNION: compare 3,2 → 2;  3,8 → 3;  7,8 → 7;  9,8 → 8;  rest 9
result 2 → 3 → 7 → 8 → 9     (4 comparisons, n1 + n2 = 5 nodes relinked)
INSERT 5: walk 2, 3, 7 (stop at 7 ≥ 5) → 2 → 3 → 5 → 7 → 8 → 9
EXTRACT-MIN → 2 in O(1); MINIMUM → 3
```
The same operations on unsorted heaps $H_1 = 9 \to 3 \to 7$, $H_2 = 8 \to 2$:
```text
UNION: 7.next = 8 → 9 → 3 → 7 → 8 → 2                  (one pointer write)
INSERT 5 (prepend) → 5 → 9 → 3 → 7 → 8 → 2
EXTRACT-MIN: scan all 6 keys, minimum 2 (predecessor 8) → unlink → 5 → 9 → 3 → 7 → 8
```
If $H_1$ and $H_2$ were sets sharing key 7, the sorted merge would output 7 once with no extra work, while the unsorted concatenation would contain 7 twice — fine only for a multiset or when (c) promises disjointness.

**Mixed workload.** For a sequence with $I$ inserts, $E$ extract-mins and $U$ unions on heaps of size up to $n$: sorted lists cost $O(In + E + Un)$, unsorted cost $O(I + En + U)$. Unsorted lists win when extract-mins are rare (e.g. collecting items then taking a few minima); sorted lists win when queries dominate. A [binary heap](#/heap_priority_queue) gives $O(\lg n)$ INSERT/EXTRACT-MIN but $\Theta(n)$ UNION.

## Complexity
See the table; the implementation counts list-node steps so the trade-off is visible.

All bounds are worst case; MAKE-HEAP is $O(1)$ in every representation, and space is $\Theta(n)$ with one or two pointers per element.

## When to use it
Tiny heaps or workloads dominated by one operation type. Otherwise a [binary heap](#/heap_priority_queue) (no `UNION`) or one of the mergeable structures above.

## In this implementation
`SortedListHeap` and `UnsortedListHeap` expose a `steps` counter; tests check that both behave like a priority queue and that unsorted `UNION` costs a single step.

Both heaps keep duplicates (multiset semantics), so the unsorted UNION is the disjoint/multiset concatenation of row (c); the sorted UNION charges $n_1 + n_2$ steps for the merge and INSERT charges the number of nodes walked past plus one.

## Exam traps
- **UNION's cost depends on the semantics**: concatenation is $O(1)$ only with a tail pointer *and* when duplicates need not be removed.
- **EXTRACT-MIN on an unsorted singly linked list needs the predecessor** of the minimum; track it during the scan (still $O(n)$).
- **Sorted INSERT is $O(n)$ even though MINIMUM is $O(1)$** — you cannot have both cheap with a plain list.
- **A sorted array is not better here**: binary search finds the position in $O(\lg n)$ but shifting elements is still $\Theta(n)$.

## Practice problems
1. Give the total cost of inserting $n$ keys one by one into an initially empty sorted-list heap, in the worst case and when the keys arrive in increasing order.

   **Solution.** Worst case each insert walks the whole list: $\sum_{i=0}^{n-1} i = \Theta(n^2)$. With increasing keys and insertion that walks from the head, every new key goes to the end: also $\Theta(n^2)$. With decreasing keys every insert stops at the head: $\Theta(n)$.

2. Using unsorted lists, how long do $n$ INSERTs followed by $n$ EXTRACT-MINs take? What sorting algorithm is this?

   **Solution.** Inserts: $\Theta(n)$. Extract-mins scan lists of size $n, n-1, \dots, 1$: $\Theta(n^2)$. This is selection sort.

3. Merge the duplicate-free sorted heaps $1 \to 4 \to 6$ and $4 \to 5 \to 6 \to 10$ as sets. Show the output.

   **Solution.** 1; then 4 (from either list) and the other 4 is skipped; 5; 6 once; 10. Result $1 \to 4 \to 5 \to 6 \to 10$ in $O(n_1 + n_2)$.

4. You need a structure for $10^5$ heaps that are repeatedly merged pairwise until one remains, with only one EXTRACT-MIN at the end. Which list representation should you use and what is the total cost?

   **Solution.** Unsorted lists with tail pointers (disjoint sets): each of the $10^5 - 1$ unions is $O(1)$ and the final EXTRACT-MIN scans all $N$ elements: $O(10^5 + N)$. Sorted lists would pay for every merge, up to $\Theta(N \lg(10^5))$ for balanced merging or $\Theta(N \cdot 10^5)$ for unbalanced.

5. An unsorted-list heap also caches a pointer to its minimum element. Which operations get faster, and which stay $\Theta(n)$?

   **Solution.** MINIMUM becomes $O(1)$ (read the pointer). INSERT stays $O(1)$ (compare the new key with the cached minimum) and UNION stays $O(1)$ (keep the smaller of the two cached minima). EXTRACT-MIN can unlink the cached node quickly (in $O(1)$ if the list is doubly linked), but must then scan the remaining list to find the *new* minimum, so it stays $\Theta(n)$. This is the idea Fibonacci heaps refine: keep the minimum pointer and do the expensive reorganisation only during EXTRACT-MIN.
