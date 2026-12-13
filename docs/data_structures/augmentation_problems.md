# Augmentation Problems: Maximum Overlap & Josephus

## What it is
Two problems from Chapter 14 (augmenting data structures) that are solved by the same strategy as [order-statistic](#/order_statistic_tree) and [interval trees](#/interval_tree): add a little information to a balanced tree.

* **Problem 14-1 — point of maximum overlap.** Given a set of intervals, find a point covered by the largest number of them.
* **Problem 14-2 — Josephus permutation.** `n` people stand in a circle; starting at person 1, every `m`-th person still present is eliminated until nobody remains. Output the elimination order.

**Learning outcomes.**
- Apply the four-step augmentation recipe: base structure, extra fields, maintenance under rotations, new operations.
- Solve maximum overlap offline by a sweep, and dynamically with a tree storing subtree sums and maximum prefix sums.
- Generate the Josephus permutation in $O(n \lg n)$ with OS-SELECT and compute the survivor in $\Theta(n)$ with a recurrence.

## How it works
**Maximum overlap.** Keep the endpoints in order (left endpoints before right endpoints at the same coordinate, because intervals are closed). Sweep left to right with a counter: `+1` at a left endpoint, `−1` after a right endpoint; the maximum counter value is the answer. With a [red-black tree](#/red_black_tree) augmented by "sum of ±1 in the subtree" and "maximum prefix sum in the subtree", the structure supports dynamic insertion/deletion of intervals in `O(lg n)` each.

**Josephus with an order-statistic tree.** Store `1..n` in an OS-tree. If the next victim is at (0-based) position `p` among `k` survivors, the following one is at `(p + m − 1) mod (k − 1)` after removal; each step is one `OS-SELECT` and one delete: `O(n lg n)` total. For *only the survivor* the recurrence `J(1) = 0`, `J(k) = (J(k−1) + m) mod k` solves it in `Θ(n)` (and `O(lg n)` for `m = 2`).

```mermaid
flowchart LR
  C["circle of survivors"] --> S["pos = (pos + m − 1) mod size"] --> Q["OS-SELECT(pos+1)"] --> D["delete it, record"] --> C
```

### The augmentation recipe
1. **Choose a base structure** — a red-black tree, so height is $O(\lg n)$.
2. **Choose extra fields** — information that the new queries need.
3. **Check maintenance** — if a field of node $x$ is computable from $x$'s own data and the fields of $x.\text{left}$ and $x.\text{right}$ in $O(1)$, then insertion and deletion can maintain it in $O(\lg n)$: recompute along the changed path to the root, and recompute the two nodes touched by each rotation (red-black trees use at most 3 rotations per update).
4. **Implement the new operations** using the fields.

### Dynamic maximum overlap
Store every endpoint $e$ as a node keyed by its coordinate (left endpoints ordered before right endpoints at equal coordinates), with weight $p(e) = +1$ for a left endpoint and $-1$ for a right endpoint. Each node keeps
```text
v(x) = sum of p over x's subtree
m(x) = largest prefix sum of the in-order sequence of x's subtree
o(x) = the endpoint at which that prefix sum is attained

with an empty subtree having v = 0 and m = −∞:
m(x) = max( m(x.left),                         prefix ends inside the left subtree
            v(x.left) + p(x),                  prefix ends at x
            v(x.left) + p(x) + m(x.right) )    prefix ends inside the right subtree
```
All three depend only on $x$ and its children, so step 3 applies. The answer is $o(\text{root})$ with overlap count $m(\text{root})$, read in $O(1)$. In-order prefix sums *are* the sweep counter, which is why this works.

### Why the Josephus index formula holds
Number the $k$ survivors $0..k-1$ in circle order starting from person 1's side. If the victim is at index $p$, after deleting it the survivor that was at $p+1$ now has index $p$; counting $m$ people starting with that one ends at index $p + m - 1$, wrapping modulo the new size $k-1$.

### Survivor recurrence
After the first elimination (index $(m-1) \bmod k$), relabel the remaining $k-1$ people so that the person just after the victim is 0. The survivor of the smaller game has label $J(k-1)$, which corresponds to original index $(J(k-1) + m) \bmod k$. For $m = 2$, writing $n = 2^a + \ell$ with $0 \le \ell < 2^a$, the survivor (1-based) is $2\ell + 1$.

## Worked examples
**Maximum overlap** of $[1,4], [2,6], [5,8], [3,5], [7,9]$:
```text
event:   1L  2L  3L  4R  5L  5R  6R  7L  8R  9R
counter:  1   2   3   2   3   2   1   2   1   0
```
Maximum 3, first reached at $x = 3$ (covered by $[1,4], [2,6], [3,5]$). At $x = 5$ the left endpoint of $[5,8]$ is processed before the right endpoint of $[3,5]$, so 5 is also covered three times — correct for closed intervals. A brute-force count over $x = 0..10$ gives $0,1,2,3,3,3,2,2,2,1,0$, confirming the maximum.

**Josephus** $n = 7$, $m = 3$ (positions are 0-based, OS-SELECT is 1-based):

| survivors $k$ | pos = (pos + 2) mod k | survivors in order | victim |
|---|---|---|---|
| 7 | 2 | 1 2 3 4 5 6 7 | 3 |
| 6 | 4 | 1 2 4 5 6 7 | 6 |
| 5 | 1 | 1 2 4 5 7 | 2 |
| 4 | 3 | 1 4 5 7 | 7 |
| 3 | 2 | 1 4 5 | 5 |
| 2 | 0 | 1 4 | 1 |
| 1 | 0 | 4 | 4 |

Order 3 6 2 7 5 1 4. Survivor check with the recurrence: $J = 0, 1, 1, 0, 3, 0, 3$ for $k = 1..7$, so the survivor is $3 + 1 = 4$ ✓.

## Complexity
Maximum overlap `O(n lg n)` offline; Josephus `O(n lg n)` (all eliminations) or `Θ(n)` (survivor).

If $m$ is a constant, the Josephus permutation can also be produced in $O(n)$ with a circular linked list (walk $m-1$ steps, unlink); the OS-tree wins when $m$ is large or varies, because each step costs $O(\lg n)$ regardless of $m$.

## When to use it
Scheduling conflicts (peak concurrent load of intervals), calendar capacity checks, circular elimination games, rotating queues.

## In this implementation
Both problems are verified against brute force: the sweep against a scan of all points, and the OS-tree Josephus against the recurrence for every `n < 40`, `m < 8`, plus the classic `n = 7, m = 3` order `3 6 2 7 5 1 4`.

The order-statistic tree used for Josephus is a left-leaning red-black tree with subtree sizes; the overlap function sorts `(coordinate, 0)` for left and `(coordinate, 1)` for right endpoints, which realises the "left before right" tie rule.

## Exam traps
- **Tie-breaking at equal coordinates** decides whether touching closed intervals count as overlapping; for half-open intervals the order must be reversed.
- **A maximum prefix sum needs the "ends at $x$" term.** Forgetting $v(x.\text{left}) + p(x)$ misses prefixes that end exactly at the subtree root.
- **Off-by-one in Josephus:** the step is $m - 1$ (the current person counts as 1), and the modulus shrinks after each deletion.
- **The survivor recurrence is 0-based**; add 1 to report a person's number.

## Practice problems
1. Find a point of maximum overlap of $[0,2], [1,3], [2,5], [4,6], [5,7]$.

   **Solution.** Events: 0L 1L 2L 2R 3R 4L 5L 5R 6R 7R with counters 1 2 3 2 1 2 3 2 1 0. Maximum 3, first at $x = 2$ (intervals $[0,2],[1,3],[2,5]$); $x = 5$ also achieves 3.

2. Compute the survivor for $n = 10, m = 2$ with both the recurrence and the closed form.

   **Solution.** Recurrence: $J = 0,0,2,0,2,4,6,0,2,4$ for $k=1..10$, survivor $4+1 = 5$. Closed form: $10 = 8 + 2$, so $2\cdot 2 + 1 = 5$ ✓.

3. Give the Josephus permutation for $n = 6, m = 4$.

   **Solution.** pos: $(0+3) \bmod 6 = 3$ → 4; survivors 1 2 3 5 6, $(3+3) \bmod 5 = 1$ → 2; survivors 1 3 5 6, $(1+3) \bmod 4 = 0$ → 1; survivors 3 5 6, $(0+3) \bmod 3 = 0$ → 3; survivors 5 6, $(0+3) \bmod 2 = 1$ → 6; then 5. Order 4 2 1 3 6 5.

4. In the dynamic overlap tree, a node $x$ has $p(x) = -1$, its left subtree has $v = 2, m = 3$ and its right subtree has $v = 1, m = 2$. Compute $v(x)$ and $m(x)$.

   **Solution.** $v(x) = 2 - 1 + 1 = 2$. $m(x) = \max(3,\ 2 - 1,\ 2 - 1 + 2) = \max(3, 1, 3) = 3$.

5. Why can the OS-tree Josephus not simply store each person's current position as a field?

   **Solution.** Deleting one person changes the position of every person after it — $\Theta(n)$ fields — which violates the $O(1)$-from-children condition. Subtree sizes avoid this: a position is computed on the fly by OS-RANK, and a deletion changes sizes only on one root path.
