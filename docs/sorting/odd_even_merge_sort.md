# Odd-Even Merging Network

## What it is
Batcher's second classic network (the first-edition chapter on sorting networks, and Problem 27-2 in the second) merges two sorted sequences by recursively merging their **odd-indexed** and **even-indexed** elements, then fixing up with one layer of comparators. Plugged into the usual "sort both halves, then merge" scheme it gives a sorting network with the same `Θ(lg² n)` depth as [bitonic sorting](#/bitonic_sorter) but noticeably **fewer comparators**.

**Vocabulary.** A *comparator* on wires `i < j` outputs the minimum on wire `i` and the maximum on wire `j`. A *comparison network* is a fixed sequence of comparators, independent of the data (it is *oblivious*). Its *size* is the number of comparators and its *depth* is the length of the longest chain of comparators that must run one after another; comparators touching disjoint wires can run in parallel, so depth is the parallel running time. A *merging network* turns two sorted halves into one sorted sequence; a *sorting network* sorts every input. See [comparison networks](#/comparison_network).

## How it works
To merge sorted `a` and `b`:
1. Recursively merge the even-indexed elements of both lists → `v`.
2. Recursively merge the odd-indexed elements of both lists → `w`.
3. Interleave `v` and `w` and compare adjacent pairs `(w_i, v_{i+1})`.

```mermaid
flowchart LR
  A["sorted a"] --> E["merge evens"]
  B["sorted b"] --> E
  A --> O["merge odds"]
  B --> O
  E --> F["final layer: compare-exchange (odd_i, even_{i+1})"]
  O --> F
```

Indices are 0-based here: `a₀, a₂, …` are the even-indexed elements. Steps 1 and 2 touch disjoint wires, so they run in parallel.

```text
ODD-EVEN-MERGE(x[0..n-1])           // n = 2^k; x[0..n/2-1] and x[n/2..n-1] are sorted
1  if n == 2: comparator (0, 1); return
2  ODD-EVEN-MERGE on the even-position wires 0, 2, 4, ..., n-2    // result v
3  ODD-EVEN-MERGE on the odd-position wires  1, 3, 5, ..., n-1    // result w (in parallel)
4  for i = 1, 3, 5, ..., n-3: comparator (i, i+1)                  // (w_j, v_{j+1})

ODD-EVEN-SORT(x[0..n-1])
1  if n == 1: return
2  ODD-EVEN-SORT on each half (in parallel)
3  ODD-EVEN-MERGE(x)
```

Line 2 of ODD-EVEN-MERGE is valid because the even positions of the whole input are exactly the even positions of the first half followed by those of the second half, and each of these is a sorted subsequence of a sorted list; the same holds for odd positions.

## Correctness via the 0-1 principle
By the 0-1 principle, a comparison network that sorts (here: merges) every input of 0s and 1s works for all inputs. So let `a` contain $z_a$ zeros and `b` contain $z_b$ zeros (each sorted: zeros then ones).

* The even-indexed elements of `a` include $\lceil z_a/2 \rceil$ zeros and the odd-indexed ones $\lfloor z_a/2 \rfloor$; the same for `b`.
* So `v` (sorted, by induction) has $\lceil z_a/2\rceil + \lceil z_b/2\rceil$ zeros and `w` has $\lfloor z_a/2\rfloor + \lfloor z_b/2\rfloor$ zeros. Their difference `d` is 0, 1 or 2.
* Interleave `v₀ w₀ v₁ w₁ …`. If `d = 0` or `d = 1`, the interleaved sequence is already `0…01…1`. If `d = 2`, it looks like `0 … 0 1 0 1 … 1`: exactly one pair is out of order, namely `(w_j, v_{j+1})` for the `j` where `w`'s zeros run out. The final layer compares exactly these pairs and fixes it.

Hence the merger is correct, and by induction on `n` so is the sorter.

## Worked example
**Merging `a = 2 5 7 8` and `b = 1 3 4 6`** with the 8-wire merger (9 comparators):

```text
wires (0..7)         2 5 7 8 1 3 4 6
merge evens (wires 0,2,4,6 hold 2,7,1,4):
  (0,4)              1 5 7 8 2 3 4 6
  (2,6)              1 5 4 8 2 3 7 6
  (2,4)              1 5 2 8 4 3 7 6      v = 1 2 4 7
merge odds  (wires 1,3,5,7 hold 5,8,3,6):
  (1,5)              1 3 2 8 4 5 7 6
  (3,7)              1 3 2 6 4 5 7 8
  (3,5)              1 3 2 5 4 6 7 8      w = 3 5 6 8
final layer (1,2) (3,4) (5,6):
                     1 2 3 4 5 6 7 8
```

**A 0-1 input with `d = 2`.** `a = 0 1 1 1`, `b = 0 1 1 1` (`z_a = z_b = 1`). Evens `0 1 | 0 1` merge to `v = 0 0 1 1`; odds `1 1 | 1 1` give `w = 1 1 1 1`. Interleaving gives `0 1 0 1 1 1 1 1`; the only bad pair is wires (1, 2), which the final layer swaps.

**The 4-wire sorter** consists of `(0,1) (2,3)` (sort halves), `(0,2) (1,3)` (merge evens, merge odds), `(1,2)` (final layer): 5 comparators, depth 3. This is known to be optimal for 4 inputs.

## Complexity
Depth `lg n (lg n + 1)/2`; size `Θ(n lg² n)` with a smaller constant than bitonic sort (for n = 32: 191 vs 240 comparators).

**Merger.** Depth $D_M(n) = D_M(n/2) + 1$ with $D_M(2) = 1$, so $D_M(n) = \lg n$. Size $M(n) = 2M(n/2) + (n/2 - 1)$ with $M(2) = 1$, so $M(n) = \frac n2(\lg n - 1) + 1$.

**Sorter.** Depth $D(n) = D(n/2) + \lg n$, which sums to $1 + 2 + \dots + \lg n = \frac{\lg n(\lg n + 1)}{2}$. Size $S(n) = 2S(n/2) + M(n)$, giving $S(2^k) = (k^2 - k + 4)2^{k-2} - 1 = \Theta(n\lg^2 n)$.

| n | odd-even size | bitonic size | depth (both) | merger size / depth |
|---|---|---|---|---|
| 4 | 5 | 6 | 3 | 3 / 2 |
| 8 | 19 | 24 | 6 | 9 / 3 |
| 16 | 63 | 80 | 10 | 25 / 4 |
| 32 | 191 | 240 | 15 | 65 / 5 |

Bitonic sort uses $\frac{n}{4}\lg n(\lg n + 1)$ comparators. Asymptotically better networks exist (the AKS network has depth O(lg n)), but their constants make them impractical.

## When to use it
Hardware and parallel sorting where comparator count (area) matters. The correctness argument again rests on the [0-1 principle](#/comparison_network).

The network is data-oblivious, which also makes it attractive for GPU sorting and for computations that must not leak information through their memory-access pattern.

## In this implementation
`odd_even_merge_sort_network(n)` builds the full sorter, `odd_even_merging_network(n)` just the merger; the tests assert zero-one correctness and the comparator-count advantage.

In the Python version a `Network` is a list of `(i, j)` comparators with `size()`, `depth()` (computed by tracking when each wire is free) and an exhaustive 0-1 test `is_sorting_network()` for up to 22 wires. The merge recursion works on strided subsequences (`lo, lo + r, lo + 2r, …`), which is the even/odd split above.

## Exam traps
* The final layer compares `(w_j, v_{j+1})`, i.e. wires `(1,2), (3,4), …` — **not** `(0,1), (2,3), …`.
* The merger alone has depth `lg n`; the **sorter** has depth `lg n (lg n + 1)/2`. Do not mix them up.
* Same depth as bitonic sort, **fewer comparators**; asymptotically both are Θ(n lg² n) in size.
* The 0-1 principle is applied to the **merger**: inputs are two sorted 0-1 sequences, so only the counts `z_a`, `z_b` matter.
* The difference of zero counts `d` can be 0, 1 or 2, never more, because each list's zeros split almost evenly between its even and odd positions.

## Practice problems
**1.** How many comparators and what depth does the odd-even sorter have for `n = 64`?

**Solution.** `k = 6`: size `(36 − 6 + 4)·2⁴ − 1 = 34·16 − 1 = 543`; depth `6·7/2 = 21`. (Check by the recurrence: `S(64) = 2·191 + M(64)` with `M(64) = 32·5 + 1 = 161`, so `382 + 161 = 543`.)

**2.** Run the 4-wire sorter on `[3, 1, 4, 2]`.

**Solution.** `(0,1)`: `1 3 4 2`. `(2,3)`: `1 3 2 4`. `(0,2)`: `1 3 2 4`. `(1,3)`: `1 3 2 4`. `(1,2)`: `1 2 3 4`.

**3.** For the 8-wire merger with `a = 0 0 0 1` and `b = 0 1 1 1`, compute `v`, `w`, `d` and the output.

**Solution.** `z_a = 3`, `z_b = 1`. Evens of `a`: `0 0` (2 zeros = ⌈3/2⌉); evens of `b`: `0 1` (1 zero). So `v` has 3 zeros: `0 0 0 1`. Odds: `0 1` and `1 1` give `w = 0 1 1 1` (1 zero). `d = 2`. Interleaved: `0 0 0 1 0 1 1 1`; the bad pair is `(w₁, v₂)` = wires (3, 4), swapped by the final layer to give `0 0 0 0 1 1 1 1`.

**4.** Show that the merger's size satisfies $M(n) = \frac n2(\lg n - 1) + 1$.

**Solution.** By induction. `M(2) = 1 = 1·0 + 1`. If it holds for `n/2`, then $M(n) = 2\left(\frac n4(\lg n - 2) + 1\right) + \frac n2 - 1 = \frac n2(\lg n - 2) + \frac n2 + 1 = \frac n2(\lg n - 1) + 1$.
