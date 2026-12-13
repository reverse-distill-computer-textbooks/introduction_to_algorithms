# Stacks, Queues & Deques

## What it is
Section 10.1 introduces **dynamic sets with restricted operations**: a *stack* (last-in, first-out) and a *queue* (first-in, first-out). Both are stored in arrays; the interesting details are detecting **overflow/underflow** and wrapping the queue around the end of the array.

**Definitions.** A **stack** supports PUSH (insert) and POP (remove the most recently inserted element) plus STACK-EMPTY: *LIFO*. A **queue** supports ENQUEUE (insert at the tail) and DEQUEUE (remove from the head): *FIFO*. A **deque** (double-ended queue) allows insertion and deletion at both ends. *Underflow* = removing from an empty structure; *overflow* = inserting into a full array.

**Learning outcomes.**
* Write array implementations of all operations with their error checks.
* Trace a circular queue, including wrap-around and the full/empty tests.
* Use stacks and queues as building blocks (expression evaluation, DFS, BFS).

## How it works
* **Stack** — an index `top`; `PUSH` stores at `S[top+1]`, `POP` returns `S[top]`.
* **Queue** — `head` and `tail` chase each other around a circular array of fixed size: `ENQUEUE` writes at `tail`, `DEQUEUE` reads at `head`, and both advance modulo the capacity.
* **Deque** — can insert and delete at both ends (Exercise 10.1-5).
* **Queue from two stacks** (Exercise 10.1-6) — move everything from an *inbox* stack to an *outbox* stack only when the outbox is empty: each element is moved at most once ⇒ amortised O(1).

```mermaid
flowchart LR
  subgraph circular queue
    direction LR
    A["slot 0"] --- B["slot 1 ← head"] --- C["slot 2"] --- D["slot 3 ← tail"] --- E["slot 4"] --- A
  end
```

### Pseudocode
Array `S[1..n]` for the stack; array `Q[0..n−1]` for the queue, where `Q.head` is the index of the front element and `Q.tail` the index where the next element goes.

```text
STACK-EMPTY(S): return S.top = 0
PUSH(S, x):     if S.top = n: error "overflow"
                S.top = S.top + 1; S[S.top] = x
POP(S):         if STACK-EMPTY(S): error "underflow"
                S.top = S.top − 1; return S[S.top + 1]

ENQUEUE(Q, x):  if Q.head = (Q.tail + 1) mod n: error "overflow"
                Q[Q.tail] = x; Q.tail = (Q.tail + 1) mod n
DEQUEUE(Q):     if Q.head = Q.tail: error "underflow"
                x = Q[Q.head]; Q.head = (Q.head + 1) mod n; return x
```
With only `head` and `tail`, "empty" (`head = tail`) and "full" must be distinguishable, so one slot is always left unused and an `n`-slot array holds at most `n − 1` elements. The alternative stores `head` and a count `len`: then `tail = (head + len) mod n`, empty iff `len = 0`, full iff `len = n`, and all `n` slots are usable. The number of elements in the head/tail version is `(tail − head) mod n`.

**Deque** in a circular array: PUSH-BACK writes at `tail` and advances it; PUSH-FRONT first moves `head` back, `head = (head − 1) mod n`, then writes there; POP-FRONT and POP-BACK are the mirror images, with the same full/empty tests.

## Correctness
**Stack invariant:** the elements are `S[1..top]` with `S[top]` the most recent; PUSH and POP preserve it, so POP returns the last pushed element still present (LIFO).
**Queue invariant:** the elements are, in arrival order, `Q[head], Q[head+1], …, Q[tail−1]` (indices mod `n`). ENQUEUE appends at the end, DEQUEUE removes from the front, so elements leave in arrival order (FIFO). The overflow test guarantees `tail` never catches up with `head` from behind, which would make a full queue look empty.

## Worked example
**Circular queue, head/tail version, `n = 5`** (start `head = tail = 0`):

| step | operation | head | tail | contents (front → back) |
|---|---|---|---|---|
| 1–4 | ENQUEUE a, b, c, d | 0 | 4 | a b c d (full: `(4+1) mod 5 = 0 = head`) |
| 5 | ENQUEUE e | — | — | **overflow** |
| 6 | DEQUEUE → a | 1 | 4 | b c d |
| 7 | ENQUEUE e (written at slot 4) | 1 | 0 | b c d e (tail wrapped) |
| 8 | DEQUEUE → b, DEQUEUE → c | 3 | 0 | d e |
| 9 | ENQUEUE f (slot 0) | 3 | 1 | d e f |

Check the count formula: `(1 − 3) mod 5 = 3` elements ✓.

**Stack: evaluating the postfix expression `5 1 2 + 4 * + 3 −`.** Push numbers; on an operator pop `b`, then `a`, push `a op b`.

| token | stack after (bottom → top) |
|---|---|
| 5, 1, 2 | 5 1 2 |
| + | 5 3 |
| 4 | 5 3 4 |
| * | 5 12 |
| + | 17 |
| 3 | 17 3 |
| − | 14 |

Result 14, i.e. `5 + (1 + 2)·4 − 3` ✓. A POP on an empty stack here would mean a malformed expression (underflow); more than one value left at the end also means a malformed expression.

## Complexity
All operations are Θ(1) (two-stack queue: amortised Θ(1)).

Space is Θ(n) for capacity `n`. If the capacity is not known, use a growable array that doubles when full ([dynamic tables](#/dynamic_table)): PUSH/ENQUEUE become amortised O(1), or a [linked list](#/linked_list) gives worst-case O(1) with pointer overhead.

## When to use it
Stacks: expression evaluation, recursion elimination, [DFS](#/depth_first_search). Queues: scheduling and [BFS](#/breadth_first_search). Deques: sliding-window algorithms.

On secondary storage the cost model changes: see [stacks on disk](#/stack_secondary_storage).

## In this implementation
Fixed-capacity containers return `Err("overflow")` / `Err("underflow")` exactly as the pseudocode's `error` statements do; randomised tests compare the queue and deque with `std::collections::VecDeque`.

The queue and deque store `head` and a length rather than `head` and `tail`, so a capacity-`n` queue really holds `n` elements; the two-stack queue is unbounded (built on growable vectors).

## Exam traps
* With head/tail only, an `n`-slot circular queue holds **n − 1** elements; "full" is `head = (tail + 1) mod n`, not `head = tail`.
* Increment indices **modulo n**; forgetting the wrap is the classic bug. For PUSH-FRONT, `(head − 1) mod n` must be taken as a non-negative remainder.
* POP returns the element *after* decrementing `top` in the book's style (`S[top + 1]`): the order of the two steps matters.
* In postfix evaluation the first popped value is the **right** operand (`a − b` with `b` popped first).
* LIFO vs FIFO: DFS uses a stack, BFS uses a queue.

## Practice problems
1. Starting with an empty stack of capacity 4, perform PUSH 7, PUSH 2, POP, PUSH 9, PUSH 4, PUSH 1, PUSH 8. What happens and what is the final stack?
   **Solution.** After PUSH 7, 2: `7 2`; POP returns 2: `7`; PUSH 9, 4, 1: `7 9 4 1` (top = 4 = capacity); PUSH 8 → **overflow**. Final stack `7 9 4 1`, top element 1.
2. A head/tail circular queue has `n = 8`, `head = 6`, `tail = 2`. How many elements does it hold, which slots, and how many more ENQUEUEs fit?
   **Solution.** `(2 − 6) mod 8 = 4` elements in slots 6, 7, 0, 1. Capacity is `n − 1 = 7`, so 3 more fit.
3. A deque in an array of 5 slots (head/length style) starts empty with `head = 0`. Perform PUSH-BACK x, PUSH-FRONT y, PUSH-FRONT z, POP-BACK. Give `head`, the length and the contents.
   **Solution.** PUSH-BACK x: slot 0, len 1. PUSH-FRONT y: head = 4, slot 4 = y, len 2. PUSH-FRONT z: head = 3, slot 3 = z, len 3. POP-BACK returns the element at `(head + len − 1) mod 5 = 0`, i.e. x; len 2. Contents front→back: `z y`, head = 3.
4. Evaluate the postfix expression `8 2 3 * − 4 2 / +` with a stack and give the maximum stack depth.
   **Solution.** 8, 2, 3 → `8 2 3`; * → `8 6`; − → `2`; 4, 2 → `2 4 2`; / → `2 2`; + → `4`. Result 4 (`8 − 2·3 + 4/2`). Maximum depth 3.
5. Why does BFS need a queue rather than a stack to compute shortest path lengths in an unweighted graph?
   **Solution.** BFS must finish all vertices at distance `d` before any at distance `d + 1`. A FIFO queue keeps the discovered vertices ordered by distance (the queue holds distances `d` then `d + 1` only), so a vertex is first reached along a shortest path. A stack would explore deep paths first and could reach a vertex first by a longer path.
