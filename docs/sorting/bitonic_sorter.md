# Bitonic Sorting Network

## What it is
A **bitonic sequence** first monotonically increases and then monotonically decreases (or is a cyclic shift of such a sequence). Batcher's bitonic sorter sorts any such sequence with a network of depth `lg n`; stacked recursively it yields a full sorting network of depth `Θ(lg² n)`.

**Examples.** $\langle 1,4,6,5,2\rangle$ (up then down), $\langle 5,2,1,3,4\rangle$ (down then up: a cyclic shift of $\langle 1,3,4,5,2\rangle$) and any monotone sequence are bitonic; $\langle 1,5,2,6,3\rangle$ is not (it changes direction three times, even cyclically). A **0-1 bitonic** sequence has the form $0^a1^b0^c$ or $1^a0^b1^c$, i.e. its 1s (or its 0s) form one cyclically contiguous block. Throughout, $n$ is a power of 2. The networks are built from [comparators](#/comparison_network) and proved correct with the 0-1 principle.

## How it works
* **HALF-CLEANER[n]** compares `i` with `i + n/2` for `i < n/2`. For a bitonic input, *every* element of the upper half is ≤ *every* element of the lower half, and both halves are bitonic.
* **BITONIC-SORTER[n]** = half-cleaner followed by two BITONIC-SORTER[n/2] in parallel. Depth `lg n`.
* **MERGER[n]** merges two *sorted* sequences: flip the second half (compare `i` with `n−1−i`), which produces two bitonic halves, then bitonic-sort each.
* **SORTER[n]** = two SORTER[n/2] in parallel, followed by MERGER[n].

```mermaid
flowchart LR
  A["SORTER[n/2]"] --> M["MERGER[n]"]
  B["SORTER[n/2]"] --> M
  M --> H["HALF-CLEANER"] --> S1["BITONIC-SORTER[n/2]"]
  H --> S2["BITONIC-SORTER[n/2]"]
```

```text
HALF-CLEANER(lo, n):     for i = 0 to n/2-1: comparator(lo+i, lo+i+n/2)
BITONIC-SORTER(lo, n):   if n > 1:
                             HALF-CLEANER(lo, n)
                             BITONIC-SORTER(lo, n/2) ; BITONIC-SORTER(lo+n/2, n/2)   // parallel
MERGER(lo, n):           for i = 0 to n/2-1: comparator(lo+i, lo+n-1-i)              // "flip"
                         BITONIC-SORTER(lo, n/2) ; BITONIC-SORTER(lo+n/2, n/2)
SORTER(lo, n):           if n > 1:
                             SORTER(lo, n/2) ; SORTER(lo+n/2, n/2)                   // parallel
                             MERGER(lo, n)
```

## Worked example
**Half-cleaner on a bitonic input** `[2, 5, 8, 9, 7, 4, 3, 1]` (up to 9, then down): compare positions (0,4), (1,5), (2,6), (3,7): pairs (2,7), (5,4), (8,3), (9,1) → `[2, 4, 3, 1 | 7, 5, 8, 9]`. Every top value (max 4) ≤ every bottom value (min 5), and both halves are bitonic. Two more levels of half-cleaners finish BITONIC-SORTER[8]: `[1, 2, 3, 4, 5, 7, 8, 9]` — 12 comparators, depth 3.

**Full SORTER[8]** on `[7, 3, 9, 1, 8, 2, 6, 4]` (states after each block, from the repo's network):

```text
SORTER[2] x4 (sort pairs)            [3, 7, 1, 9, 2, 8, 4, 6]
MERGER[4] x2 (merge pairs of pairs)  [1, 3, 7, 9, 2, 4, 6, 8]
MERGER[8]: flip i <-> 7-i            [1, 3, 4, 2, 9, 7, 6, 8]   top 4 <= bottom 4
           BITONIC-SORTER[4] x2      [1, 2, 3, 4, 6, 7, 8, 9]
```
After the flip, the top half `1 3 4 2` and bottom half `9 7 6 8` are each bitonic and separated, exactly as the lemma below promises.

## Correctness
By the 0-1 principle it suffices to consider 0-1 inputs.

**Half-cleaner lemma.** If the input is 0-1 bitonic, then after HALF-CLEANER[n] both halves are bitonic, every element of the top half is ≤ every element of the bottom half, and at least one half is *clean* (all 0s or all 1s).
*Proof sketch.* Overlay the top half $T$ and bottom half $U$: the comparator at $i$ outputs $T[i] \wedge U[i]$ on top and $T[i] \vee U[i]$ below. Suppose the block of 1s has length ≤ $n/2$. Being one cyclic block of length ≤ $n/2$, it never covers both $T[i]$ and $U[i]$, so every minimum is 0: the top is clean 0s. The bottom receives all the 1s, and the two pieces of the block, overlaid modulo $n/2$, form one cyclic block again: bitonic. If the 1-block is longer than $n/2$, the 0-block is shorter and the symmetric argument makes the bottom clean 1s. In both cases top ≤ bottom.

**BITONIC-SORTER** by induction on $n$: after the half-cleaner the top holds the $n/2$ smallest values, both halves are bitonic, so the recursive sorters sort each half and the concatenation is sorted.

**MERGER:** if $a$ and $b$ are sorted, then $a$ followed by *reversed* $b$ is bitonic. Comparing $i$ with $n-1-i$ in $a\,b$ is exactly the half-cleaner applied to $a\,b^{R}$ (up to the order of wires inside the bottom half, and a reversed bitonic sequence is still bitonic). So the lemma applies and the two bitonic sorters finish the merge.

**SORTER** by induction: the halves are sorted recursively, then merged.

## Complexity
Depth `lg n (lg n + 1)/2`, size `(n/4) lg n (lg n + 1)`, i.e. `Θ(lg² n)` depth with `Θ(n lg² n)` comparators.

Derivations (write $k = \lg n$):
- BITONIC-SORTER and MERGER: $D(n) = D(n/2) + 1$, $D(1) = 0$ ⇒ depth $k$; each of the $k$ levels has $n/2$ comparators ⇒ size $\frac n2 k$.
- SORTER depth: $D_S(n) = D_S(n/2) + k$ ⇒ $D_S(n) = 1 + 2 + \dots + k = \frac{k(k+1)}2$.
- SORTER size: $S(n) = 2S(n/2) + \frac n2 k$. Level $j$ of the recursion contributes $2^{j}\cdot\frac{n}{2^{j+1}}(k - j) = \frac n2 (k-j)$, so $S(n) = \frac n2 \sum_{m=1}^{k} m = \frac n4 k(k+1)$.

Repo measurements: $n = 2, 4, 8, 16, 32, 64$ give sizes 1, 6, 24, 80, 240, 672 and depths 1, 3, 6, 10, 15, 21 — exactly the formulas. Sequentially simulated, the network does $\Theta(n \lg^2 n)$ work, a $\lg n$ factor more than an optimal comparison sort; its value is the $\Theta(\lg^2 n)$ parallel time.

## When to use it
Sorting on GPUs, SIMD units and FPGAs: the regular, data-independent structure maps well to hardware, even though AKS networks are asymptotically deeper-optimal (O(lg n) depth) but impractical. Requires `n` a power of two (pad with +∞ otherwise). Compare [odd-even merge sort](#/odd_even_merge_sort) (same depth, slightly fewer comparators) and [columnsort](#/columnsort) (few rounds of large column sorts).

## In this implementation
`bitonic_sorting_network(n)` returns a [`Network`](#/comparison_network); tests verify it with the 0-1 principle and check depth/size against the closed forms. The Python mirror builds it with recursive helpers `_half_cleaner`, `_bitonic_sorter`, `_merger` (whose first layer is the "flip" `i ↔ n−1−i`) and `_sorter`, asserts that $n$ is a power of 2, and provides `is_bitonic`, which counts cyclic local extrema (at most 2 for a bitonic sequence).

## Exam traps
- A half-cleaner does **not** sort a bitonic sequence; it only splits it into two bitonic halves with top ≤ bottom.
- The half-cleaner's guarantee needs a **bitonic** input; on two sorted halves you must use the flip (or reverse the second half first).
- Depth of SORTER is $\frac{\lg n(\lg n+1)}{2}$, not $\lg^2 n$ and not $\lg n$.
- Bitonic includes cyclic shifts: a "down then up" sequence counts.
- Size is $\Theta(n \lg^2 n)$, so as a *sequential* algorithm it is worse than merge sort.

## Practice problems
1. Which are bitonic: (a) `[3, 3, 3]`, (b) `[6, 2, 1, 4, 5]`, (c) `[2, 6, 1, 7]`?

   **Solution.** (a) Yes (constant is monotone). (b) Yes: down to 1 then up — a cyclic shift of `[1, 4, 5, 6, 2]`. (c) No: up, down, up, and cyclically the wrap from 7 to 2 adds a fourth turn.

2. Give the depth and size of SORTER[16] and SORTER[1024].

   **Solution.** $n = 16$, $k = 4$: depth $4\cdot5/2 = 10$, size $\frac{16}{4}\cdot4\cdot5 = 80$. $n = 1024$, $k = 10$: depth 55, size $256 \cdot 10 \cdot 11 = 28\,160$. (Odd-even transposition would need depth 1024.)

3. Apply HALF-CLEANER[8] to `0 0 1 1 1 1 0 0` and check the lemma.

   **Solution.** Comparators (0,4), (1,5), (2,6), (3,7) see pairs (0,1), (0,1), (1,0), (1,0); the last two swap. Output `0 0 0 0 | 1 1 1 1`: the 1-block had length 4 ≤ n/2, so the top is clean 0s, the bottom is bitonic (here also clean), and top ≤ bottom.

4. You must sort 6 values with a bitonic network. What do you do and what does it cost?

   **Solution.** Pad to 8 wires with two $+\infty$ values (they end on wires 6 and 7) and use SORTER[8]: depth 6, 24 comparators (comparators touching only padding can be deleted, but the depth stays 6).
