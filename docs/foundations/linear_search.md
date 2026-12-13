# Linear Search

## What it is
Given a sequence `A` and a value `v`, return an index `i` with `A[i] = v`, or `NIL` if none exists. Exercise 2.1-3 asks the reader to write the pseudocode and prove it correct with a **loop invariant** — it is the simplest non-trivial use of that proof technique.

**Problem statement.** Input: $A[1..n]$ (any order, any element type with an equality test) and a value $v$. Output: an index $i$ with $A[i] = v$, or the special value NIL if $v$ does not appear. The version here returns the **first** such index.

## How it works
Scan left to right. Invariant: before each iteration, `v` does not occur in `A[1..i-1]`. If the loop ends without a hit the invariant gives "v is absent".

```mermaid
flowchart LR
  s([start]) --> c{"i ≤ n and A[i] ≠ v ?"}
  c -- yes --> inc["i ← i+1"] --> c
  c -- no --> r{"i ≤ n ?"}
  r -- yes --> found(["return i"])
  r -- no --> nil(["return NIL"])
```

The **sentinel** variant temporarily appends `v` to the array so the bounds check can be dropped from the loop.

### Pseudocode
```text
LINEAR-SEARCH(A[1..n], v)
  i = 1
  while i ≤ n and A[i] ≠ v        # "and" must short-circuit
      i = i + 1
  if i ≤ n
      return i
  return NIL

SENTINEL-SEARCH(A[1..n], v)        # needs one spare slot A[n+1]
  A[n+1] = v                       # the sentinel guarantees a hit
  i = 1
  while A[i] ≠ v
      i = i + 1
  restore A[n+1]
  if i ≤ n return i else return NIL
```

## Worked example
Search $A = [12, 7, 30, 7, 19]$ (1-indexed).

| target | values of $i$ tested | equality tests | result |
|---|---|---|---|
| 7 | 1 (12≠7), 2 (hit) | 2 | 2 — the *first* 7, not the one at index 4 |
| 30 | 1, 2, 3 (hit) | 3 | 3 |
| 5 | 1, 2, 3, 4, 5, then $i = 6 > n$ | 5 | NIL |

With the sentinel, searching for 5 stores 5 in $A[6]$; the loop stops at $i = 6$ after 6 equality tests and **no** bounds tests, and $6 > 5$ gives NIL. The plain loop needed 6 bounds tests plus 5 equality tests $= 11$ comparisons; the sentinel version needs $6 + 1 = 7$ (6 equality tests and the final $i \le n$ check).

## Correctness
**Invariant.** Each time the loop condition is evaluated, $v \notin A[1..i-1]$.

* **Initialization.** $i = 1$, and $A[1..0]$ is empty.
* **Maintenance.** The body runs only when $A[i] \ne v$; together with $v \notin A[1..i-1]$ this gives $v \notin A[1..i]$, which is the invariant for the new value $i+1$.
* **Termination.** $i$ increases by 1 per iteration and the loop certainly stops once $i = n+1$, so it terminates. At exit, either $i \le n$ and $A[i] = v$ — returning $i$ is correct, and by the invariant it is the first occurrence — or $i = n+1$ and the invariant says $v \notin A[1..n]$, so NIL is correct. ∎

The sentinel version has the same invariant; termination is guaranteed because $A[n+1] = v$.

## Complexity
Θ(n) worst case, Θ(1) best case; on average about n/2 comparisons for a successful search. O(1) space.

**Average case, precisely.** If $v$ is present exactly once and equally likely to be at any of the $n$ positions, the number of equality tests is $i$ with probability $1/n$, so the expectation is $\frac1n\sum_{i=1}^n i = \frac{n+1}{2}$ — still $\Theta(n)$. If $v$ is present with probability $p$ (uniform position when present), the expectation is $p\cdot\frac{n+1}{2} + (1-p)\cdot n$.

**Lower bound.** On unsorted input *every* correct algorithm must, in the worst case, look at all $n$ positions: if it answers NIL without reading some position $k$, an adversary puts $v$ at $k$. So linear search is optimal for unsorted data; only extra structure (sorting, hashing) helps.

## When to use it
Unsorted data, tiny arrays, or a one-off lookup where building an index would cost more than scanning. For sorted data use [binary search](#/binary_search).

Trade-off: sorting first costs $\Theta(n \lg n)$ and then each query is $\Theta(\lg n)$, so it pays off only after about $\lg n$ or more queries; a [hash table](#/chained_hash_table) gives expected $O(1)$ queries. On linked lists, linear search is the only option ([linked lists](#/linked_list)); self-organizing lists such as [move-to-front](#/move_to_front) reorder elements so frequent targets are found early. A randomized relative is analysed in [random search](#/random_search).

## Variants and edge cases
* **Last occurrence:** scan from $n$ down to 1.
* **All occurrences:** cannot stop early — always $\Theta(n)$.
* **Empty array** ($n = 0$): the loop test fails at once, result NIL.
* The sentinel trick needs a writable spare slot and must restore it; it is not safe on read-only or shared data.

## Exam traps
* Order of the test matters: `A[i] ≠ v and i ≤ n` reads $A[n+1]$ when $v$ is absent. Bounds test first, with short-circuit evaluation.
* The invariant must be stated **before** the loop test is evaluated, otherwise initialization (empty prefix) does not work.
* "Average $n/2$" is still $\Theta(n)$; a constant factor never changes the order of growth.
* Don't claim $O(\lg n)$ for unsorted data — the adversary argument forbids it.

## Practice problems
1. How many equality tests does linear search make on $A = [4, 4, 9, 1]$ for $v = 1$, $v = 4$ and $v = 8$?
   **Solution.** $v = 1$: tests at $i = 1,2,3,4$ → 4 (returns 4). $v = 4$: hit at $i = 1$ → 1 test (returns 1). $v = 8$: 4 tests, then $i = 5 > n$ → NIL.
2. $n = 10$, and $v$ is present with probability $0.6$ at a uniformly random position. What is the expected number of equality tests?
   **Solution.** $0.6\cdot\frac{11}{2} + 0.4\cdot 10 = 3.3 + 4 = 7.3$.
3. Count all comparisons (bounds tests and equality tests) made by the plain loop and by the sentinel version in an unsuccessful search of length $n$.
   **Solution.** Plain: the condition is evaluated $n+1$ times; each evaluation does a bounds test, and the first $n$ also do an equality test: $(n+1) + n = 2n+1$. Sentinel: $n+1$ equality tests plus one final $i \le n$ test: $n + 2$. About half as many.
4. Prove that no algorithm that only reads array entries and compares them with $v$ can decide membership in an unsorted array with fewer than $n$ reads in the worst case.
   **Solution.** Run the algorithm against an adversary that answers "$\ne v$" to every read. If it stops after fewer than $n$ reads, some position $k$ was never read. If it answers NIL, the adversary sets $A[k] = v$ (consistent with all answers), making the output wrong; if it answers an index, that index was read and reported $\ne v$, so the output is wrong for the array in which every entry differs from $v$. Hence $n$ reads are necessary.
5. Modify linear search to return the index of the last occurrence, and state the invariant.
   **Solution.** Start at $i = n$, loop `while i ≥ 1 and A[i] ≠ v: i = i - 1`, return $i$ if $i \ge 1$ else NIL. Invariant: $v \notin A[i+1..n]$ whenever the loop test is evaluated; at exit either $A[i] = v$ is the last occurrence or $i = 0$ and $v$ is absent.

## In this implementation
`linear_search` is generic over `PartialEq`; `sentinel_search` works on `Vec<i64>` and restores the vector before returning.
