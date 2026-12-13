# Stooge Sort

## What it is
Professor Howard, Fine and Howard propose **STOOGE-SORT** in Problem 7-3: a cute but terrible algorithm named after the Three Stooges. Its purpose is to practise proving correctness of a recursion and solving a recurrence.

It is a comparison sort that works in place, uses only compare-and-swap of the two end elements as its basic step, and is correct for every input, yet it takes about $n^{2.71}$ time.

## How it works
1. If the first element is larger than the last, swap them.
2. If there are at least three elements, sort the first ⌈2n/3⌉, then the last ⌈2n/3⌉, then the first ⌈2n/3⌉ again.

Correctness: after step 2a the largest `n/3` elements must end up in the last third because the second pass puts them there and the first/third passes fix the rest.

```mermaid
flowchart TB
  A["A[1..n]"] --> S["swap ends if out of order"]
  S --> P1["sort first 2n/3"]
  P1 --> P2["sort last 2n/3"]
  P2 --> P3["sort first 2n/3"]
```

```text
STOOGE(A, i, j)                     // sorts A[i..j]
1  if A[i] > A[j]
2      exchange A[i] with A[j]
3  if j - i + 1 >= 3
4      k = floor((j - i + 1) / 3)    // size of one "third", rounded down
5      STOOGE(A, i, j - k)           // first n - k = ceil(2n/3) elements
6      STOOGE(A, i + k, j)           // last  n - k elements
7      STOOGE(A, i, j - k)           // first n - k elements again
```

## Correctness
Induction on `n = j − i + 1`.

* **n = 1:** nothing to do. **n = 2:** lines 1–2 sort the two elements.
* **n ≥ 3:** let `k = ⌊n/3⌋`, so `n − k ≥ 2k` and each recursive call is on `n − k < n` elements; by induction each call sorts its range. Let `T` be the set of the `k` largest elements.
  1. *After line 5.* The prefix `A[i..j−k]` is sorted. At most `k` elements of `T` lie in it, and they are its largest, so they sit in its last `k` positions `j−2k+1 .. j−k`. The rest of `T` is in the suffix `j−k+1 .. j`. So all of `T` is in the last `2k` positions.
  2. *After line 6.* The range `A[i+k..j]` contains the last `2k` positions (because `n − k ≥ 2k`), hence all of `T`. Sorting it puts `T`, in order, into the last `k` positions `j−k+1..j`. These hold the `k` largest elements in sorted order and are never touched again.
  3. *After line 7.* The remaining `n − k` elements occupy `A[i..j−k]`, and sorting that range finishes the job.

The swap in lines 1–2 is needed only for the base case `n = 2`; for larger `n` it is harmless. The proof fails if the thirds are rounded the other way: with sizes `⌊2n/3⌋` the two segments may not overlap enough (`n − k ≥ 2k` is what makes step 2 work).

## Worked example
`A = [6, 5, 2, 4, 1, 3]`, `n = 6`, `k = 2`, so each recursive call sorts 4 elements. Treating the three calls as black boxes:

```text
start                    6 5 2 4 1 3
6 > 3: swap ends         3 5 2 4 1 6
sort first 4 [3 5 2 4]   2 3 4 5 1 6      the 2 largest (5, 6) are now in positions 3..6
sort last 4  [4 5 1 6]   2 3 1 4 5 6      5, 6 are final
sort first 4 [2 3 1 4]   1 2 3 4 5 6      done
```

**How many calls?** Let `C(n)` be the number of calls on `n` elements: `C(1) = C(2) = 1` and `C(n) = 1 + 3C(n − ⌊n/3⌋)`. Then `C(3) = 4`, `C(4) = 1 + 3C(3) = 13`, `C(5) = 1 + 3C(4) = 40`, `C(6) = 1 + 3C(4) = 40` (since `6 − 2 = 4`), and `C(100) = 265 720`, against $100^{2.71} \approx 262\,000$.

## Complexity
`T(n) = 3T(2n/3) + Θ(1)` ⇒ `Θ(n^(log_{3/2} 3)) = Θ(n^2.71)` — slower than insertion sort.

**Solving the recurrence.** Master theorem with `a = 3`, `b = 3/2`, `f(n) = Θ(1)`: $n^{\log_b a} = n^{\log_{3/2} 3}$ and $\log_{3/2} 3 = \frac{\ln 3}{\ln 1.5} \approx 2.7095$. Since $f(n) = O(n^{\log_b a - \epsilon})$, case 1 gives $T(n) = \Theta(n^{\log_{3/2} 3})$. (The ceiling `⌈2n/3⌉` does not change the answer.)

**Recursion-tree view.** Depth $\log_{3/2} n$, branching factor 3, constant work per node: $3^{\log_{3/2} n} = n^{\log_{3/2} 3}$ leaves dominate.

| Algorithm | Worst-case time |
|---|---|
| [insertion sort](#/insertion_sort), [quicksort](#/quicksort) | Θ(n²) |
| [heapsort](#/heapsort), [merge sort](#/merge_sort) | Θ(n lg n) |
| stooge sort | Θ(n^2.71) — also its best case: the calls happen whatever the data |

Space: in place, recursion depth $\log_{3/2} n + O(1) = O(\lg n)$.

## When to use it
Never, except to illustrate how an elegant-looking recursion can still be slow, and as a master-theorem exercise ([case 1](#/master_theorem)).

## In this implementation
The recursion uses sizes `n − ⌊n/3⌋ = ⌈2n/3⌉`; `calls(n)` reproduces the call-count recurrence for the run log.

The Python `stooge_sort(a, lo, hi)` follows the pseudocode with 0-based inclusive bounds and `k = n // 3`.

## Exam traps
* The overlapping segment sizes must be **⌈2n/3⌉** (that is, `n − ⌊n/3⌋`); with `⌊2n/3⌋` the algorithm can fail (try `n = 4`: segments of 2 do not overlap).
* The running time does not depend on the input: the best case is also Θ(n^2.71).
* `log_{3/2} 3 ≈ 2.71`, not `log_3 2` or `log_2 3 ≈ 1.58`; `a` is the number of subproblems (3) and `b` the shrink factor (3/2).
* Correctness hinges on the **largest third** moving into the overlap; it is not enough to say "each pass sorts something".

## Practice problems
**1.** Compute `C(9)`, the number of calls on 9 elements, and `C(10)`.

**Solution.** `9 − ⌊9/3⌋ = 6`, so `C(9) = 1 + 3C(6) = 1 + 3·40 = 121`. For `n = 10`: `10 − 3 = 7`, and `7 − 2 = 5`, so `C(7) = 1 + 3C(5) = 1 + 3·40 = 121` and `C(10) = 1 + 3·121 = 364`. The counts jump by a factor of 3 roughly every time `n` grows by a factor of 3/2.

**2.** Show that sorting the first ⌊2n/3⌋, last ⌊2n/3⌋, first ⌊2n/3⌋ elements fails for some input with `n = 4`.

**Solution.** `⌊8/3⌋ = 2`: the segments are positions 1–2 and 3–4, which do not overlap, so no element can move from the front half to the back half. Input `[3, 4, 1, 2]`: the end swap (3 > 2) gives `[2, 4, 1, 3]`; sorting positions 1–2, then 3–4, then 1–2 changes nothing because each pair is already in order. Result `[2, 4, 1, 3]`, not sorted.

**3.** Suppose we split into overlapping quarters: sort the first 3/4, the last 3/4, the first 3/4. Is it still correct, and what is the running time?

**Solution.** With `k = ⌊n/4⌋` it is correct by the same argument, since `n − k ≥ 2k` holds, provided sizes `n ≤ 3` are sorted directly (there `k = 0` and the recursion would never shrink). The recurrence is $T(n) = 3T(3n/4) + \Theta(1)$, giving $\Theta(n^{\log_{4/3} 3}) \approx \Theta(n^{3.82})$, even slower: larger overlaps mean less shrinkage per call.
