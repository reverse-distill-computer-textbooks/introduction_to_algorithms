# Stacks on Secondary Storage

## What it is
A stack too large for main memory is kept on disk in **pages** of `m` items. Problem 18-1 studies how many **disk accesses** (page reads and write-backs) are needed — the question B-trees answer for search trees ([B-trees](#/b_tree)). It illustrates how a tiny change in the buffering policy changes the cost from `Θ(1)` per operation to `O(1/m)`.

**The cost model.** As in the B-tree chapter, a disk access (DISK-READ or DISK-WRITE of one page) is far more expensive than any in-memory work, so we count accesses and treat CPU time separately. A page is read when it is needed and not in memory; a page modified in memory (**dirty**) must be written back when it is evicted; a brand-new page needs no read. Item `i` of the stack (counting from 1 at the bottom) lives on page `⌈i/m⌉`.

**Learning outcomes.**
* Count disk accesses for a sequence of PUSH/POP operations under a given buffering policy.
* Explain why one buffered page can thrash at a page boundary and why two pages cannot.
* Separate disk-access cost from CPU cost, and worst-case from amortised bounds.

## How it works
Requirement: the page containing the top of the stack must be in memory after each operation.
* **One buffered page.** Fill the stack exactly to a page boundary. A `PUSH` moves the top onto a new page (evicting and writing back the old one); the next `POP` moves the top back onto the old page (evicting and reading it again). Alternating push/pop **thrashes**: `Θ(1)` disk accesses per operation, forever.
* **Two buffered pages** (LRU): both pages around the boundary stay resident. An access to a *new* page happens only once per `m` pushes (or pops), so `n` operations cost at most `O(n/m)` accesses — **amortised `O(1/m)`** per operation, which can be proven with the potential method (potential = number of pages not yet written, or accounting credits placed on boundary crossings).

```mermaid
flowchart LR
  P0["page 0 (full)"] <-- "boundary" --> P1["page 1 (top)"]
  B1["1 buffer: swap every op"] -. thrash .-> P0
  B2["2 buffers: both resident"] -. no I/O .-> P1
```

### Operations in the buffered model

```text
TOUCH(page, modify)               // make page resident (LRU order)
  if page is resident: mark most recently used; if modify: mark dirty; return
  if page already exists on disk: DISK-READ(page)       // new pages need no read
  if the buffer is full:
      evict the least recently used page; if it is dirty: DISK-WRITE(it)
  load page as most recently used, dirty = modify

PUSH(x):  len = len + 1; TOUCH(⌈len/m⌉, modify);  store x
POP():    TOUCH(⌈len/m⌉, modify);  x = top item;  len = len − 1
          if len > 0: TOUCH(⌈len/m⌉, read-only)        // new top must be resident
          return x
```

## Why the two policies differ
**Thrashing with one page.** Let the stack hold exactly `km` items, so the top page is full. PUSH needs page `k+1`; the only buffer holds page `k`, which is dirty, so it is written (1 access). POP returns to page `k`, which must be read back (1 access) while page `k+1`, dirty, is written (1 access). Repeating PUSH, POP costs a constant number of accesses per operation indefinitely, so `n` operations can cost $\Theta(n)$ accesses: the cost per operation does not shrink as `m` grows.

**Two pages.** Now crossing the boundary in either direction finds both neighbouring pages resident. To cause any access, the top must move to a page that is not one of the two buffered ones, which takes at least about `m` operations moving in one direction (the whole of a page must be pushed or popped). So each access is preceded by $\Omega(m)$ operations, and `n` operations cost $O(n/m + 1)$ accesses: amortised $O(1/m)$ per operation.

**CPU time** is $O(1)$ per operation (plus $O(m)$ for a page transfer if copying is counted), independent of the policy.

## Worked example
Page size `m = 4`. All counts below were produced by the implementation's simulator.

**Boundary oscillation.** Push 4 items (page 1 full, no access yet), then repeat PUSH, POP three times.

| step | 1 buffered page | 2 buffered pages |
|---|---|---|
| PUSH #5 (new page 2) | write page 1 → 1 access | nothing evicted → 0 |
| POP | read page 1, write page 2 → 2 | 0 |
| PUSH | read page 2 → 1 (page 1 is clean now) | 0 |
| POP | read page 1, write page 2 → 2 | 0 |
| PUSH, POP | 1 + 2 | 0 |
| **total for 6 ops** | **9 accesses** | **0 accesses** |

With one page, about 1.5 accesses per operation, for any `m`. With two pages, none.

**Full sweep.** Push 12 items, then pop all 12 (pages 1, 2, 3).

| policy | accesses during pushes | during pops | total for 24 ops |
|---|---|---|---|
| 1 page | 2 writes (pages 1, 2 evicted) | 2 reads + 2 writes | 6 |
| 2 pages | 1 write (page 1 evicted when page 3 starts) | 1 read (page 1) + 1 write (page 3) | 3 |

Both are cheap here because the stack moves monotonically; only oscillation separates them.

## Complexity
1 buffer page: `Θ(1)` I/Os per op (worst case); 2 pages: `O(1/m)` amortised.

Worst case for a *single* operation is O(1) accesses in both policies (at most one read and one write); the difference is entirely in how often those happen over a sequence.

## When to use it
Design of external-memory algorithms (on-disk stacks for DFS on huge graphs, undo logs), and the general lesson that a **hysteresis** (keeping a spare page) prevents oscillation costs — the same idea as the 1/4-load shrink rule in [dynamic tables](#/dynamic_table).

## In this implementation
`PagedStack` models an LRU buffer with dirty bits and counts reads and write-backs; tests show ≥ 2000 I/Os for 2000 boundary operations with one page, ≤ 4 with two pages, and about `3n/m` for a full push-then-pop sweep.

Pages are numbered from 0 in the code (page `⌊(len−1)/m⌋`); a POP marks the page it removes from as dirty and then touches the new top's page read-only.

## Exam traps
* Count only disk accesses for the I/O bound; a bound like "O(1) per operation" means nothing until you say *what* is counted.
* A clean page (unchanged since it was read) is evicted **without** a write.
* Amortised $O(1/m)$ does not mean every operation is cheap: a single operation may still do one read and one write.
* The adversarial sequence is oscillation **at a page boundary**; random or monotone sequences hide the difference.
* Keeping two pages is enough; LRU vs. other replacement rules matter only in which page is evicted when a third is needed.

## Practice problems
1. With `m = 100` and one buffered page, a stack of exactly 500 items receives 1000 alternating PUSH/POP operations, starting with PUSH. About how many disk accesses occur?
   **Solution.** Each PUSH after the first costs about one read, each POP one read plus one write (as in the worked example: 1 + 2 per pair after the first push's single write). For 500 pairs: about $1 + 2 + 499\cdot3 = 1500$ accesses, $\Theta(n)$.
2. Same as problem 1 but with two buffered pages.
   **Solution.** Items 401–500 fill page 5; pages 4 and 5 are resident. The first PUSH creates page 6 and evicts dirty page 4: **1 write**. From then on pages 5 and 6 stay resident, so the remaining 999 operations cost nothing (the simulator also reports 1 access in total).
3. Start from 8 items with `m = 4` and two buffered pages (pages 1 and 2, both dirty). Perform PUSH×5, POP×5, PUSH×5, POP×5, PUSH×4 (24 operations). Count the disk accesses.
   **Solution.** First PUSH×5: page 3 is new and evicts page 1 (write 1); item 13 starts new page 4 and evicts page 2 (write 2). POP×5 back to 8 items: the new top is on page 2, so read page 2 (3) and evict dirty page 4 (write 4). PUSH×5: page 3 is resident; item 13 needs page 4, read it (5), evicting page 2, which is clean (no write). POP×5: read page 2 (6), write dirty page 4 (7). PUSH×4 stays within pages 2–3: nothing. Total **7** accesses (one buffered page: 14), because each run of 5 crosses a page boundary twice.
4. Why does the B-tree chapter count DISK-READs and DISK-WRITEs separately from CPU time, and what is the CPU time per stack operation here?
   **Solution.** A disk access costs milliseconds while an in-memory step costs nanoseconds, so the number of accesses dominates running time and is analysed on its own. The CPU work per PUSH/POP is $O(1)$ (index arithmetic and one store), plus $O(m)$ per page transfer if the copying is counted.
