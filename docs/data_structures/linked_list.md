# Linked Lists

## What it is
A **linked list** keeps its elements in linear order using *pointers* rather than array indices. CLRS presents the general case — a *doubly linked, circular list with a sentinel* — because the sentinel `L.nil` removes every boundary check from `LIST-DELETE`.

Variants: **singly** linked (only `next`) or **doubly** linked (`next` and `prev`); **sorted** or unsorted; **circular** (the tail's `next` is the head) or not. Without a sentinel, `L.head` points to the first element and `NIL` ends the list. A **sentinel** is a dummy node that is always present and stands for NIL at both ends.

**Learning outcomes.**
- Write LIST-SEARCH, LIST-PREPEND/INSERT and LIST-DELETE with and without a sentinel and state their costs.
- Explain exactly what the sentinel simplifies and what it costs.
- Reverse a singly linked list in place and prove it with a loop invariant.
- Choose between lists and arrays for a given access pattern.

## How it works
Each node has `key`, `prev` and `next`. The sentinel sits between the tail and the head, so `L.nil.next` is the head and `L.nil.prev` is the tail.

```mermaid
flowchart LR
  nil(["L.nil"]) <--> n1["1"] <--> n2["4"] <--> n3["16"] <--> n4["9"] <--> nil
```
* `LIST-SEARCH` walks `next` until the key is found or it returns to `nil` — Θ(n).
* `LIST-INSERT` splices at the front — Θ(1).
* `LIST-DELETE(x)` redirects the neighbours' pointers — Θ(1) given `x`.

Exercise 10.2-7 reverses a singly linked list in place by flipping each `next` pointer while walking down the list.

### Pseudocode (own notation)
Without a sentinel:
```text
SEARCH(L, k)                   PREPEND(L, x)                DELETE(L, x)
  x = L.head                     x.next = L.head              if x.prev ≠ NIL: x.prev.next = x.next
  while x ≠ NIL and x.key ≠ k:   if L.head ≠ NIL:             else:            L.head = x.next
      x = x.next                     L.head.prev = x          if x.next ≠ NIL: x.next.prev = x.prev
  return x                       L.head = x; x.prev = NIL
```
With a sentinel (circular, doubly linked):
```text
SEARCH'(L, k)                  INSERT-AFTER'(x, y)          DELETE'(x)
  x = L.nil.next                 // put x just after y       x.prev.next = x.next
  while x ≠ L.nil and x.key ≠ k:  x.next = y.next            x.next.prev = x.prev
      x = x.next                  x.prev = y
  return x                        y.next.prev = x
                                  y.next = x
PREPEND'(L, x) = INSERT-AFTER'(x, L.nil)      APPEND'(L, x) = INSERT-AFTER'(x, L.nil.prev)
```
`DELETE'` has no special cases: the head's `prev` and the tail's `next` are the sentinel, a real node. The empty list is `L.nil.next = L.nil.prev = L.nil`.

**Sentinel trade-offs.** It simplifies code and can shave a constant factor (e.g. store the search key in `L.nil.key` so the search loop needs only one test). It does *not* improve asymptotic time, and with many small lists the extra node per list wastes memory.

### Reversing a singly linked list in place
```text
REVERSE(head)
  prev = NIL; cur = head
  while cur ≠ NIL:
      nxt = cur.next
      cur.next = prev        // flip one pointer
      prev = cur; cur = nxt
  return prev                // new head
```
*Invariant:* at the start of each iteration, `prev` heads the reversal of the nodes already visited, and `cur` heads the untouched remainder of the original list. **Initialisation:** nothing visited, `prev = NIL` (empty reversed list), `cur = head`. **Maintenance:** flipping `cur.next` to `prev` prepends `cur` to the reversed part; advancing keeps the remainder intact because `nxt` was saved first. **Termination:** `cur = NIL`, so every node is in the reversed list headed by `prev`. Θ(n) time, Θ(1) extra space.

## Worked example
Start with an empty sentinel list and run PREPEND' 9, PREPEND' 16, PREPEND' 4, PREPEND' 1:
```text
after PREPEND' 9 : nil ⇄ 9 ⇄ nil
after PREPEND' 16: nil ⇄ 16 ⇄ 9 ⇄ nil
after PREPEND' 4 : nil ⇄ 4 ⇄ 16 ⇄ 9 ⇄ nil
after PREPEND' 1 : nil ⇄ 1 ⇄ 4 ⇄ 16 ⇄ 9 ⇄ nil        (the list in the diagram above)
```
- SEARCH'(16) visits 1, 4, 16: three nodes. SEARCH'(7) visits all four and returns `L.nil` (not found).
- DELETE'(node 4): `1.next = 16`, `16.prev = 1` → `nil ⇄ 1 ⇄ 16 ⇄ 9 ⇄ nil`. Deleting the head (1) or the tail (9) runs the *same* two assignments.
- APPEND' 25: `INSERT-AFTER'(25, L.nil.prev = 9)` → `… 9 ⇄ 25 ⇄ nil`.

Reversal of the singly linked list 1 → 2 → 3 → 4:
```text
prev  cur   list state
NIL   1     1→2→3→4
1     2     1→NIL,  2→3→4
2     3     2→1→NIL, 3→4
3     4     3→2→1→NIL, 4
4     NIL   4→3→2→1→NIL      return 4
```

## Complexity
| Operation | Time |
|---|---|
| Insert at head | Θ(1) |
| Delete given node | Θ(1) |
| Search | Θ(n) |

| operation | singly linked | doubly linked | array (dynamic) |
|---|---|---|---|
| access $i$-th element | $\Theta(i)$ | $\Theta(i)$ | $\Theta(1)$ |
| insert/delete at front | $\Theta(1)$ | $\Theta(1)$ | $\Theta(n)$ |
| insert after a given node | $\Theta(1)$ | $\Theta(1)$ | $\Theta(n)$ |
| delete a given node | $\Theta(n)$ (needs predecessor) | $\Theta(1)$ | $\Theta(n)$ |
| delete by key | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ |
| append at tail | $\Theta(1)$ with a tail pointer | $\Theta(1)$ | $\Theta(1)$ amortized |

Space: $\Theta(n)$ plus one or two pointers per element. Sorted lists do not allow binary search (no random access): search stays $\Theta(n)$, though randomisation helps for [compact lists](#/compact_list_search).

## When to use it
Frequent insertions/deletions at known positions, LRU caches, adjacency lists for [graphs](#/breadth_first_search), chaining in [hash tables](#/chained_hash_table). Poor cache locality makes arrays preferable for scanning.

Lists also implement [stacks and queues](#/stack_queue) with $O(1)$ operations and no capacity limit, [mergeable heaps](#/mergeable_heaps_lists), and the linked-list version of [disjoint sets](#/disjoint_set).

## In this implementation
The sentinel list lives in an index-based arena (the safe-Rust way to get pointer semantics; see [Implementing pointers and objects](#/array_pointers_objects) for the book's own array version). The singly list uses `Option<Box<Node>>`.

The arena's `insert` prepends (like PREPEND'), `delete` takes a node handle, and `to_vec` walks from `L.nil.next` back to the sentinel.

## Exam traps
- **DELETE takes a node, not a key.** Deleting by key costs a search first, so it is $\Theta(n)$.
- **Singly linked delete needs the predecessor**; with only `x` you cannot fix `prev.next` (unless you copy the successor's key into `x` and delete the successor — which fails for the tail).
- **Order of pointer updates in INSERT-AFTER':** read `y.next` before overwriting it.
- **The sentinel is not an element**: SEARCH' returns `L.nil`, not NIL, for a missing key, and the length excludes it.
- **Circular lists need a stopping condition** (`x ≠ L.nil`), otherwise traversals never end.
- **Reversal must save `cur.next` before flipping** — otherwise the rest of the list is lost.

## Practice problems
1. Starting from `nil ⇄ 5 ⇄ 8 ⇄ 13 ⇄ nil`, perform DELETE'(8), APPEND'(21), PREPEND'(2). Give the final list and all pointer assignments of DELETE'.

   **Solution.** DELETE'(8): `5.next = 13`, `13.prev = 5`. APPEND'(21) inserts after 13. PREPEND'(2) inserts after `L.nil`. Final: `nil ⇄ 2 ⇄ 5 ⇄ 13 ⇄ 21 ⇄ nil`.

2. Implement a queue with a singly linked list so that ENQUEUE and DEQUEUE are $O(1)$. Which end is which?

   **Solution.** Keep `head` and `tail` pointers. DEQUEUE removes at the head (`head = head.next`, $O(1)$); ENQUEUE appends at the tail (`tail.next = x; tail = x`, $O(1)$). Removing at the tail would need the predecessor, $\Theta(n)$, so the tail must be the enqueue end.

3. Write the "search with the key stored in the sentinel" trick and explain the saving.

   **Solution.** Set `L.nil.key = k`, `x = L.nil.next`, `while x.key ≠ k: x = x.next`, return `x` (it is `L.nil` iff not found). The loop tests one condition per node instead of two (`x ≠ L.nil` and `x.key ≠ k`), a constant-factor saving; the asymptotic cost stays $\Theta(n)$.

4. Give an $O(n)$-time, $O(1)$-space algorithm that determines whether a singly linked list has a cycle.

   **Solution.** Move a slow pointer one step and a fast pointer two steps per iteration. If the fast pointer reaches NIL there is no cycle; if the two pointers ever meet there is one. Inside a cycle of length $\lambda$ the gap shrinks by 1 per step, so they meet within $\lambda$ steps of the slow pointer entering it: $O(n)$ total.

5. Merge two sorted singly linked lists of lengths $p$ and $q$ into one sorted list without allocating new nodes. Cost?

   **Solution.** Use a dummy head `d` and a tail pointer `t = d`; while both lists are non-empty, unlink the smaller head and attach it at `t.next`, advance `t`; finally attach the non-empty remainder. Each step moves one node: $\Theta(p + q)$ time, $O(1)$ extra space.
