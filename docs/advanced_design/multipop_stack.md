# Amortized Analysis: Stack with MULTIPOP

## What it is
Take an ordinary stack and add `MULTIPOP(S, k)`, which pops the top `k` objects (or the whole stack if it has fewer). A single `MULTIPOP` costs `Θ(min(s, k))`, so a naive bound says `n` operations cost `O(n²)`. Section 17.1 shows the true total is `O(n)`.

**Amortized analysis** bounds the *total* cost of any sequence of $n$ operations in the worst case, then divides by $n$. It uses no probability: the bound holds for every sequence, unlike average-case analysis. The amortized cost $\hat{c}_i$ assigned to operation $i$ is valid when $\sum_{i=1}^{n} \hat{c}_i \ge \sum_{i=1}^{n} c_i$ for every sequence and every $n$ (with $c_i$ the actual costs).

Cost model: `PUSH` and `POP` cost 1 each; `MULTIPOP(S, k)` on a stack of size $s$ costs $\min(s, k)$ (one per object popped).

## How it works
Each object can be popped (by `POP` or `MULTIPOP`) **at most once per push**. So the total number of pops is bounded by the number of pushes, which is at most `n`; total cost ≤ `2n`.

* **Accounting method:** charge 2 for `PUSH` (1 pays for the push, 1 is stored as credit on the object to pay for its eventual removal) and 0 for `POP` and `MULTIPOP`.
* **Potential method:** `Φ` = number of objects on the stack; `MULTIPOP` of `k'` objects changes `Φ` by `−k'`, cancelling its actual cost.

```mermaid
flowchart LR
  push["PUSH: actual 1, amortized 2<br/>(+1 credit stored on item)"] --> item(("item"))
  item -- "POP / MULTIPOP: actual 1, amortized 0<br/>(uses stored credit)" --> gone(("removed"))
```

### Pseudocode
```text
MULTIPOP(S, k)
  while not STACK-EMPTY(S) and k > 0
      POP(S)
      k = k - 1
```
The loop runs $\min(s, k)$ times, which is the actual cost.

## The three methods in detail
**1. Aggregate method.** Any sequence of $n$ operations on an initially empty stack performs at most $n$ pushes. An object can be popped only after it was pushed, and only once, so the number of pops (counting those inside `MULTIPOP`) is at most the number of pushes $\le n$. Total actual cost $\le$ pushes + pops $\le 2n$; every operation is assigned the same average cost $2n / n = O(1)$.

**2. Accounting method.** Charge $\hat{c}(\text{PUSH}) = 2$, $\hat{c}(\text{POP}) = \hat{c}(\text{MULTIPOP}) = 0$. Invariant: *every object on the stack carries exactly 1 unit of credit*. A push pays 1 for itself and leaves 1 on the new object. A pop (alone or within a multipop) spends the credit on the removed object. The total credit equals the stack size, which is $\ge 0$, so total amortized cost $\ge$ total actual cost, and total actual $\le 2 \cdot \#\text{pushes} \le 2n$.

**3. Potential method.** Define $\Phi(D_i)$ = number of objects on the stack after operation $i$. Then $\Phi(D_0) = 0$ and $\Phi(D_i) \ge 0$, so $\sum c_i = \sum \hat{c}_i - (\Phi(D_n) - \Phi(D_0)) \le \sum \hat{c}_i$ where $\hat{c}_i = c_i + \Phi(D_i) - \Phi(D_{i-1})$:
- `PUSH`: $\hat{c} = 1 + 1 = 2$.
- `POP` on a non-empty stack: $\hat{c} = 1 - 1 = 0$.
- `MULTIPOP(S, k)` popping $k' = \min(s,k)$ objects: $\hat{c} = k' - k' = 0$.

All amortized costs are $O(1)$, so $n$ operations cost $O(n)$ in the worst case.

## Worked example
Sequence on an empty stack (my own): PUSH, PUSH, PUSH, MULTIPOP(2), PUSH, POP, MULTIPOP(5).

| # | operation | actual $c_i$ | $\Phi$ after | $\hat{c}_i = c_i + \Delta\Phi$ |
|---|---|---|---|---|
| 1 | PUSH | 1 | 1 | 2 |
| 2 | PUSH | 1 | 2 | 2 |
| 3 | PUSH | 1 | 3 | 2 |
| 4 | MULTIPOP(2) | 2 | 1 | 0 |
| 5 | PUSH | 1 | 2 | 2 |
| 6 | POP | 1 | 1 | 0 |
| 7 | MULTIPOP(5) | 1 | 0 | 0 |

Totals: actual $= 8$, amortized $= 8$, and indeed $\sum \hat{c}_i - \sum c_i = \Phi_7 - \Phi_0 = 0$. The aggregate bound $2n = 14$ holds with room to spare; the tightest version is $2 \times (\text{number of pushes}) = 8$. Note step 7 asks for 5 objects but finds only 1, so it costs 1.

## Complexity
Amortized O(1) for every operation; the cost of a single `MULTIPOP` can still be Θ(n).

Space: $\Theta(s)$ for a stack of $s$ objects; the credits and potential exist only in the analysis, not in memory.

## When to use it
The same "each element pays for its own removal" argument proves linear time for the monotonic-stack trick, for [queue via two stacks](#/stack_queue), for the linked-structure rebuilds inside the [convex hull Graham scan](#/convex_hull_graham), and for the KMP prefix function ([KMP](#/kmp)).

Sibling examples of the same chapter: the [binary counter](#/binary_counter) (potential = number of 1 bits) and [dynamic tables](#/dynamic_table) (potential tied to how full the table is).

## In this implementation
Costs are counted explicitly; the tests run thousands of random operation sequences and assert `total_cost ≤ 2 × operations`.

`MultipopStack` keeps `total_cost` and `operations` counters: `push` adds 1, `pop` adds 1 (even on an empty stack, where it returns `None`), and `multipop(k)` adds the number actually popped and returns it.

## Exam traps
- Amortized ≠ average case: no probability distribution is involved; the bound holds for the worst sequence.
- A single `MULTIPOP` can still cost $\Theta(n)$; amortized $O(1)$ does not change worst-case cost per operation.
- The potential must satisfy $\Phi(D_i) \ge \Phi(D_0)$ for all $i$; otherwise the amortized total may not bound the actual total.
- The argument relies on starting from an empty stack (or adding $\Phi(D_0)$ to the bound).
- The credit is stored on *objects*, not on operations: an operation that pops nothing has no credit to spend and must be charged its own (constant) cost if it does any work.

## Practice problems
1. A sequence has 30 PUSHes, 5 POPs and 10 MULTIPOPs, in some order, from an empty stack, and POP is never applied to an empty stack. Give the best upper bound on total cost.
   **Solution.** Every pop (inside POP or MULTIPOP) removes an object that was pushed earlier, so pops total at most 30. Total $\le 30 + 30 = 60$, achieved e.g. by 30 PUSHes, 5 POPs, then MULTIPOP(25) and nine MULTIPOPs on the empty stack (which cost 0).
2. Why does charging 1 to PUSH and 1 to MULTIPOP not give a valid accounting scheme?
   **Solution.** A MULTIPOP may pop many objects. With amortized cost 1 it cannot pay for $k' > 1$ actual pops unless the objects carry credit, and with PUSH charged only 1 they carry none. The sequence PUSH ×$n$, MULTIPOP($n$) has amortized total $n + 1$ but actual total $2n$.
3. A sequence of $n$ operations ends with the stack holding $h$ objects. Give an exact formula for the total actual cost in terms of the number of pushes $u$ and $h$, assuming POP is never applied to an empty stack.
   **Solution.** Exactly $u - h$ objects were popped, each costing 1, and the $u$ pushes cost 1 each: total $= u + (u - h) = 2u - h$. This matches the potential method: $\sum \hat{c}_i - (\Phi_n - \Phi_0) = 2u - h$.
4. Suppose each MULTIPOP also has a fixed overhead, costing $\min(s, k) + 1$. Is the amortized cost still $O(1)$?
   **Solution.** Yes. With $\Phi$ = stack size, PUSH has amortized cost $1 + 1 = 2$, POP $1 - 1 = 0$, and MULTIPOP popping $k'$ objects $(k' + 1) - k' = 1$. All are constants, so $n$ operations cost at most $2n$.
5. Show that the stack size is a valid potential but the *number of operations so far* is not useful as a potential.
   **Solution.** Stack size starts at 0 and is never negative, so it is valid, and it drops exactly by the work a MULTIPOP does. The operation count also starts at 0 and never drops, so it is formally valid, but a MULTIPOP of $k'$ items then has amortized cost $k' + 1$ — no better than the actual cost, so it proves nothing.
