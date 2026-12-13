# Implementing Pointers and Objects

## What it is
Some languages have no pointers or records. Section 10.3 (1st–3rd editions; removed in the 4th) shows how to simulate linked structures using **arrays**: one array per attribute (`key[]`, `next[]`, `prev[]`) with an index playing the role of a pointer.

A **pointer** is then just an integer index $x$; the attributes of "object $x$" are `key[x]`, `next[x]`, `prev[x]`; and **NIL** is any value that cannot be a valid index (−1, or 0 with 1-based arrays). Objects are allocated from a fixed pool of $m$ cells, so the programmer — not a garbage collector — decides which cells are in use.

**Learning outcomes.**
- Represent a doubly linked list in the *multiple-array* and in the *single-array* layout and translate pointer code into index code.
- Implement ALLOCATE-OBJECT and FREE-OBJECT with a free list, and state their invariant and cost.
- Trace allocations, deletions and reuse of cells by hand.
- Explain why compaction is useful and what it must preserve.

## How it works
Unused cells are linked into a **free list** (a singly linked stack through `next`). `ALLOCATE-OBJECT` pops the head of the free list; `FREE-OBJECT` pushes the cell back. All operations are O(1), so the whole list manager is O(1) per operation and needs no garbage collector.

```mermaid
flowchart LR
  subgraph arrays
    K["key  : 9 16 4 1 · · · ·"]
    N["next : … …"]
  end
  L["list head → cell 3 → 2 → 1 → 0"] --> arrays
  F["free head → cell 4 → 5 → 6 → 7"] --> arrays
```
Exercise 10.3-4 asks for a **compaction**: move all `m` live objects to the first `m` cells so the free storage is contiguous (improves locality and lets memory be returned).

### Two layouts
- **Multiple arrays** (one array per attribute). Object $x$ is the "column" $x$ across `key`, `next`, `prev`. Simple and the layout used here.
- **Single array** $A$. An object occupies a contiguous block of cells; the pointer is the index of the block's first cell and each attribute is a fixed *offset*: `key` at $x$, `next` at $x+1$, `prev` at $x+2$. This mirrors how a compiler lays out records in memory and allows objects of different sizes (at the price of harder memory management).

### Pseudocode (own notation)
```text
ALLOCATE-OBJECT()                    FREE-OBJECT(x)
  if free == NIL                       next[x] = free
      error "out of space"             free = x
  x = free
  free = next[free]
  return x

LIST-PREPEND(L, k)                   LIST-DELETE(L, x)
  x = ALLOCATE-OBJECT()                if prev[x] ≠ NIL: next[prev[x]] = next[x]
  key[x] = k                           else:             L.head = next[x]
  next[x] = L.head;  prev[x] = NIL     if next[x] ≠ NIL: prev[next[x]] = prev[x]
  if L.head ≠ NIL: prev[L.head] = x    FREE-OBJECT(x)
  L.head = x
```
Only `next` is used to chain the free list; `key` and `prev` of a free cell are garbage.

### Invariant
*Every one of the $m$ cells lies on exactly one list — either some user list or the free list.* Initially all cells are chained into the free list. ALLOCATE moves one cell from the free list to the caller; FREE moves it back; LIST-PREPEND/LIST-DELETE only rewire live cells. A violation (freeing a cell twice, or using a cell after freeing it) breaks the invariant and corrupts both lists — the array version of a dangling pointer. Several user lists can share one free list.

## Worked example
Capacity 6, cells 0–5, NIL = −1. Initially `free = 0` and `next = [1, 2, 3, 4, 5, −1]`.

| step | head | free | key | next | prev | list |
|---|---|---|---|---|---|---|
| start | −1 | 0 | – | 1 2 3 4 5 −1 | – | [] |
| prepend 5, 8, 2 (cells 0, 1, 2) | 2 | 3 | 5 8 2 · · · | −1 0 1 4 5 −1 | 1 2 −1 · · · | [2, 8, 5] |
| delete 8 (cell 1) | 2 | 1 | 5 8 2 · · · | −1 **3** 0 4 5 −1 | 2 · −1 · · · | [2, 5] |
| prepend 9 (reuses cell 1) | 1 | 3 | 5 9 2 · · · | −1 2 0 4 5 −1 | 2 −1 1 · · · | [9, 2, 5] |
| delete 2 (cell 2) | 1 | 2 | 5 9 · · · · | −1 0 **3** 4 5 −1 | 1 −1 · · · · | [9, 5] |
| compact | 0 | 2 | 9 5 · · · · | 1 −1 3 4 5 −1 | −1 0 · · · · | [9, 5] |

Checks: after "delete 8", cell 1 was pushed on the free list, so `next[1] = 3` (the old free head) and `free = 1`; the next allocation pops cell 1 again — the free list is LIFO. After compaction the live objects occupy cells 0 and 1 in list order and the free cells 2–5 form one contiguous run.

## Complexity
Allocate / free: Θ(1). Compaction: Θ(n) (this implementation copies; the exercise's in-place variant uses O(1) extra storage).

Space: $m$ cells × (number of attributes), fixed in advance. Overflow happens when the free list is empty even if the program logically needs only a few more objects — the price of static allocation.

## When to use it
Embedded or GPU code without dynamic allocation, arena allocators, and the index-based graph/tree structures used throughout this repository.

The same idea underlies [linked lists](#/linked_list) stored in arenas, the array-based [compact list search](#/compact_list_search), the left-child/right-sibling arenas of [binomial heaps](#/binomial_heap), and the parent arrays of [disjoint-set forests](#/disjoint_set).

## In this implementation
`MultiArrayList` stores the three attribute arrays and the free-list head explicitly; the tests check reuse of freed cells and that compaction preserves list order.

The compaction walks the list once, writes its keys into cells $0..m-1$ in list order with `next[i] = i+1` and `prev[i] = i−1`, and rebuilds the free list as $m \to m+1 \to \dots$; it is the copying variant, Θ(capacity) time.

## Exam traps
- **The free list is a stack, not a queue:** the most recently freed cell is reused first.
- **FREE-OBJECT does not clear `key`.** A freed cell still shows its old key; only membership in the free list says it is free.
- **Deleting the head** must update `L.head` (no sentinel here); deleting the tail must not touch `prev[NIL]`.
- **Single-array offsets:** with a 3-field record at index $x$, `next` is $A[x+1]$, not $A[x]+1$.
- **Out of space is not the same as out of memory:** the pool has a fixed capacity chosen at start-up.

## Practice problems
1. In the worked example, continue from the compacted state: prepend 4, then delete 9. Give `head`, `free` and the list.

   **Solution.** Prepend 4 pops cell 2 (`free` becomes `next[2] = 3`), sets `key[2] = 4`, `next[2] = 0`, `prev[0] = 2`, `head = 2`: list [4, 9, 5]. Delete 9 (cell 0): its predecessor is cell 2, so `next[2] = next[0] = 1`; its successor is cell 1, so `prev[1] = prev[0] = 2`; then cell 0 is pushed: `next[0] = 3`, `free = 0`. Result: head 2, free 0, list [4, 5].

2. Write the multiple-array version of searching for key $k$ and give its cost.

   **Solution.** `x = L.head; while x ≠ NIL and key[x] ≠ k: x = next[x]; return x`. Θ(n) worst case for a list of $n$ elements; the representation changes nothing about asymptotic cost.

3. Show that a sequence of $s$ ALLOCATE/FREE calls costs Θ(s) total and that, if every FREE is valid, no ALLOCATE fails while fewer than $m$ objects are live.

   **Solution.** Each call does a constant number of array reads and writes, so Θ(s). By the invariant, the free list always holds exactly $m - (\text{live objects})$ cells; with fewer than $m$ live objects it is non-empty, so ALLOCATE succeeds.

4. A program keeps two lists $L_1, L_2$ in the same arrays with one free list. Explain what goes wrong if a cell is freed while still linked in $L_1$.

   **Solution.** The cell is now on both $L_1$ and the free list. The next ALLOCATE hands it out (e.g. to $L_2$) and overwrites `next`, so $L_1$'s traversal follows the new `next` into $L_2$ — the two lists become entangled. It is the index analogue of a use-after-free.

5. Lay out a binary-tree node with fields `key, left, right, parent` in the single-array representation and give the index of the right child's key of the node stored at $x$.

   **Solution.** Offsets 0..3 for key, left, right, parent. The right child pointer is $r = A[x+2]$ and its key is $A[r]$ (offset 0), i.e. $A[A[x+2]]$.
