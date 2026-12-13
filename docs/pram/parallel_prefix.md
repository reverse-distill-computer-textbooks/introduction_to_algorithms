# Parallel Prefix (Scan)

## What it is
Given `x₁,…,xₙ` and an associative operator `⊗`, the **prefix computation** produces `y_k = x₁ ⊗ x₂ ⊗ … ⊗ x_k` for every `k`. Sequentially it is a trivial loop; the first edition's PRAM chapter shows how to compute it in `O(lg n)` parallel time — one of the most useful primitives in parallel computing.

**Definitions.** $\otimes$ must be **associative**, $(a \otimes b) \otimes c = a \otimes (b \otimes c)$; it need not be commutative (string concatenation, matrix product, function composition are all fine). The *inclusive* scan gives $y_k = x_1 \otimes \dots \otimes x_k$; the *exclusive* scan gives $x_1 \otimes \dots \otimes x_{k-1}$ and needs an identity element for $k = 1$. Write $[i, j]$ for $x_i \otimes x_{i+1} \otimes \dots \otimes x_j$.

## How it works
**Recursive doubling (pointer jumping on an array).** In step `k`, every processor `i ≥ 2ᵏ` replaces `x_i` by `x_{i−2ᵏ} ⊗ x_i`. After `⌈lg n⌉` steps each position holds its full prefix. Work: `Θ(n lg n)`.

**Work-efficient (Blelloch) scan.** An *up-sweep* builds a balanced tree of partial sums (a reduction); a *down-sweep* pushes prefixes back down. `2 lg n` steps but only `O(n)` operations total.

```mermaid
flowchart TB
  subgraph "up-sweep"
    a1["x1+x2"] & a2["x3+x4"] & a3["x5+x6"] & a4["x7+x8"]
    a1 --> b1["x1..x4"]
    a2 --> b1
    a3 --> b2["x5..x8"]
    a4 --> b2
    b1 --> c["x1..x8"]
    b2 --> c
  end
```

(In the doubling step above, $k$ counts from 0 and positions from 0: processors $i \ge 2^k$ update.)

```text
PREFIX-DOUBLING(x[0..n-1])                     // EREW with care, n processors
  for k = 0, 1, ..., ceil(lg n) - 1
      for each i >= 2^k, in parallel
          x[i] = x[i - 2^k] ⊗ x[i]             // old values on both sides

SCAN-UP-DOWN(a[0..n-1])                        // n a power of 2, exclusive result
  for d = 1, 2, 4, ..., n/2                    // up-sweep
      for each i = 0, 2d, 4d, ... < n, in parallel
          a[i+2d-1] = a[i+d-1] ⊗ a[i+2d-1]     // right node := left total ⊗ right total
  a[n-1] = identity
  for d = n/2, ..., 2, 1                       // down-sweep
      for each i = 0, 2d, 4d, ... < n, in parallel
          t = a[i+d-1]                         // left child's total
          a[i+d-1]  = a[i+2d-1]                // left child gets the parent's prefix
          a[i+2d-1] = a[i+2d-1] ⊗ t            // right child: prefix ⊗ left total
```

**Prefix on a linked list** (the PRAM chapter's setting). Objects of a list carry values; give object $i$ the value $y[i] = x[i]$ and repeat $\lceil \lg n \rceil$ times, for every object $i$ with $next[i] \ne$ NIL in parallel:
$$y[next[i]] \leftarrow y[i] \otimes y[next[i]], \qquad next[i] \leftarrow next[next[i]].$$
The left operand comes from earlier in the list, so the order is right for non-commutative $\otimes$. Every object has a distinct successor, so this runs on an EREW PRAM, exactly like [list ranking](#/list_ranking) (which is the case $x_i = 1$, ranked from the head).

## Correctness
**Doubling.** Invariant: after $k$ rounds, $x_i = [\max(1, i - 2^k + 1),\ i]$ (1-based). Initially ($k = 0$) $x_i = [i, i]$. In round $k+1$, for $i > 2^k$ the new value is $[\max(1, i-2^{k+1}+1),\ i-2^k] \otimes [i - 2^k + 1,\ i]$, the two adjacent blocks joined by associativity; positions $i \le 2^k$ already hold $[1, i]$ and are unchanged. Once $2^k \ge n$, every $x_i = [1, i]$.
**Up-down.** After the up-sweep each tree node stores the total of its leaves. The down-sweep maintains: *a node receives the total of everything to the left of its subtree.* The root receives the identity; a left child inherits its parent's value; a right child receives parent's value $\otimes$ left sibling's total. At the leaves this is the exclusive prefix.

## Worked example
**Doubling** on $x = [1,2,3,4,5,6,7,8]$ with $+$:

| after round | values |
|---|---|
| 0 (input) | 1 2 3 4 5 6 7 8 |
| 1 (shift 1) | 1 3 5 7 9 11 13 15 |
| 2 (shift 2) | 1 3 6 10 14 18 22 26 |
| 3 (shift 4) | 1 3 6 10 15 21 28 36 |

Operations: $7 + 6 + 4 = 17$ in 3 rounds (serial needs 7).

**Up-down** on $a = [3,1,4,1,5,9,2,6]$ with $+$:

```text
up   d=1: [3, 4, 4, 5, 5,14, 2, 8]
up   d=2: [3, 4, 4, 9, 5,14, 2,22]
up   d=4: [3, 4, 4, 9, 5,14, 2,31]     root total 31
set last: [3, 4, 4, 9, 5,14, 2, 0]
down d=4: [3, 4, 4, 0, 5,14, 2, 9]
down d=2: [3, 0, 4, 4, 5, 9, 2,23]
down d=1: [0, 3, 4, 8, 9,14,23,25]     exclusive prefix sums
```
Operations: $4+2+1 = 7$ up and $1+2+4 = 7$ down, 14 in total over 6 rounds; adding $x_k$ to each output gives the inclusive scan $[3,4,8,9,14,23,25,31]$.

## Complexity
Doubling: `O(lg n)` time, `n` processors, `Θ(n lg n)` work. Blelloch: `O(lg n)` time, `O(n/lg n)` processors suffices, `Θ(n)` work.

**Why $n/\lg n$ processors suffice** (an instance of Brent-style processor reduction): give each processor a block of $\lg n$ consecutive elements. (1) Each processor scans its block serially: $O(\lg n)$ time. (2) Run the up-down scan on the $n/\lg n$ block totals: $O(\lg n)$ time. (3) Each processor adds its block's exclusive offset to its elements: $O(\lg n)$. Total $O(\lg n)$ time with $p\cdot t = O(n)$: **work-optimal**. Doubling, by contrast, does $\Theta(n\lg n)$ operations however you schedule it. Space: $\Theta(n)$.

## When to use it
Parallel sorting (radix sort), stream compaction, adder design ([carry-lookahead](#/carry_lookahead_adder) is a prefix computation over carry-propagate pairs!), polynomial evaluation, lexical analysis, and GPU primitives (CUDA `thrust::inclusive_scan`).

Other standard uses: computing output positions for parallel partition ([parallel quicksort](#/p_quicksort)), evaluating linear recurrences $y_k = a_k y_{k-1} + b_k$ by scanning affine maps under composition (non-commutative!), and segmented scans. The fork-join version of the two-pass scan is in [Parallel Scan, Stencil & LU](#/p_scan_stencil_lu).

## In this implementation
Each round copies the previous values to mimic synchronous reads. The operator is a closure, so sums, maxima, or any associative operation work. Round counts and work are asserted in the tests.

A detail verified by running the Python mirror: the doubling scan handles non-commutative operators correctly (`"abcdefgh"` under concatenation gives `a, ab, abc, …`), but the work-efficient routine combines `left total ⊗ prefix` in its down-sweep, so it is correct only for **commutative** operators such as `+`, `max`, `min`; with concatenation it returns `'cab'` where `'abc'` is expected. The textbook order is `prefix ⊗ left total`. The routine pads to a power of two with the supplied identity and returns the exclusive scan.

## Exam traps
* Associativity is required; commutativity is not — but then the **order** of operands in every combine step matters.
* Doubling is fast but not work-efficient ($\Theta(n\lg n)$); the up-down scan is work-efficient with twice the number of rounds.
* Exclusive versus inclusive: up-down naturally produces the exclusive scan.
* Every round must use the old values; updating left to right in place serially computes the right answer but is not the parallel algorithm.

## Practice problems
1. Run the doubling scan with $\max$ on $[3,1,4,1,5,9,2,6]$.
   **Solution.** Round 1: $[3,3,4,4,5,9,9,6]$. Round 2: $[3,3,4,4,5,9,9,9]$. Round 3: unchanged, $[3,3,4,4,5,9,9,9]$.

2. Count exactly the operations of the doubling scan for $n = 2^m$.
   **Solution.** Round $k$ ($0 \le k < m$) updates $n - 2^k$ positions: $\sum_{k=0}^{m-1}(n - 2^k) = mn - (n - 1) = n\lg n - n + 1$. For $n = 8$: $24 - 7 = 17$.

3. Compute the 2×2 matrix products $M_1 M_2 \cdots M_k$ for all $k$ in $O(\lg n)$ time. What must you be careful about?
   **Solution.** Matrix multiplication is associative, so any scan works, but it is not commutative: every combine must multiply the earlier block on the left. In the up-down scan, a right child must receive (parent prefix) × (left total), not the reverse.

4. Use a scan to evaluate $y_k = 2y_{k-1} + 1$, $y_0 = 0$, for $k = 1..4$.
   **Solution.** Represent step $k$ as the affine map $f(y) = 2y + 1$, i.e. the pair $(2, 1)$; composition "first $(a,b)$ then $(c,d)$" is $(ac,\ cb + d)$, which is associative. Prefix compositions: $(2,1), (4,3), (8,7), (16,15)$; applying to $y_0 = 0$ gives $y = 1, 3, 7, 15$.
