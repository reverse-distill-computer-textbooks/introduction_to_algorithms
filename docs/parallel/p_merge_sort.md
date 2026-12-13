# Parallel Merge Sort

## What it is
[Merge sort](#/merge_sort) parallelises naturally: the two recursive calls are independent. But the serial `MERGE` takes Θ(n) time, which caps the span at Θ(n) and the parallelism at Θ(lg n). Section 27.3 (26.3 in the 4th edition) fixes this with a **parallel merge**.

**Problem.** Sort an array of $n$ keys. The sub-problem P-MERGE: given two sorted arrays $X$ (length $n_1$) and $Y$ (length $n_2$), write their sorted union into an output array $Z$ of length $n = n_1 + n_2$.

## How it works
**P-MERGE** (merging sorted arrays `T[p₁..r₁]` and `T[p₂..r₂]`, assuming the first is the longer):
1. Take the median `x = T[q₁]` of the longer array.
2. **Binary-search** the shorter array for the position `q₂` where `x` would be inserted.
3. Write `x` directly to its final position `q₁ + q₂` in the output.
4. **Spawn** a recursive P-MERGE for everything smaller than `x`, run the other for everything larger, and **sync**.

Because the median splits the longer array in half, each subproblem has at most `3n/4` elements, giving `T∞(n) = Θ(lg² n)` for the merge and `Θ(n)` work.

**P-MERGE-SORT** spawns the two halves, then calls P-MERGE: `T∞(n) = Θ(lg³ n)`, work `Θ(n lg n)`, parallelism `Θ(n / lg² n)`.

```mermaid
flowchart TB
  A["A (longer): a1 … a_m … a_k"] --> X["x = a_m"]
  B["B (shorter)"] --> BS["binary search → split B at x"]
  X --> L["P-MERGE(A_left, B_left)  — spawn"]
  X --> R["P-MERGE(A_right, B_right)"]
  L --> O["output with x placed at m + |B_left|"]
  R --> O
```

(Positions in step 3 are offsets: $x$ goes to output index (offset of $x$ in the longer array) + (number of elements of the shorter array that precede it).)

**Pseudocode** (own formulation, 0-based slices):

```text
P-MERGE(X, Y, Z)                    // X, Y sorted; |Z| = |X| + |Y|
  if |X| < |Y|: swap X and Y        // X is the longer array
  if |X| == 0: return               // both empty
  q1 = floor(|X| / 2);  x = X[q1]
  q2 = number of elements of Y that are < x        // binary search, Θ(lg |Y|)
  Z[q1 + q2] = x
  spawn P-MERGE(X[0 .. q1-1],  Y[0 .. q2-1],  Z[0 .. q1+q2-1])
  P-MERGE(X[q1+1 .. end], Y[q2 .. end], Z[q1+q2+1 .. end])
  sync

P-MERGE-SORT(A)                     // sorts A
  if |A| <= 1: return
  m = floor(|A| / 2)
  spawn P-MERGE-SORT(A[0 .. m-1])
  P-MERGE-SORT(A[m .. end])
  sync
  let Z be a new array of length |A|
  P-MERGE(A[0 .. m-1], A[m .. end], Z)
  copy Z into A                     // a parallel for: Θ(n) work, Θ(lg n) span
```

## Correctness
*P-MERGE.* Every element of $X[0..q_1-1]$ is $\le x$ (sorted), every element of $Y[0..q_2-1]$ is $< x$, every element of $X[q_1+1..]$ is $\ge x$, and every element of $Y[q_2..]$ is $\ge x$. So exactly $q_1 + q_2$ elements belong before $x$, which places $x$ correctly; the left call receives precisely the elements that belong in $Z[0..q_1+q_2-1]$ and the right call the rest. By induction on $n$ (each call is on fewer elements because $x$ is removed), both calls produce sorted output, so $Z$ is sorted. The two calls write disjoint parts of $Z$ and only read their inputs, so there is no determinacy race.
*P-MERGE-SORT.* Standard induction: the halves are sorted by induction, P-MERGE combines them.

## Analysis
**The $3n/4$ bound.** Let $n_1 \ge n_2$, so $n_2 \le n/2$. The larger recursive call gets at most $\lfloor n_1/2 \rfloor$ elements of $X$ plus all $n_2$ elements of $Y$:
$$\frac{n_1}{2} + n_2 = \frac{n_1 + n_2}{2} + \frac{n_2}{2} \le \frac{n}{2} + \frac{n}{4} = \frac{3n}{4}.$$
Splitting the **longer** array is what makes this work.

**Span of P-MERGE.** The two calls run in parallel, so only the larger matters; the binary search costs $\Theta(\lg n)$:
$$PM_\infty(n) \le PM_\infty(3n/4) + \Theta(\lg n) = \Theta(\lg^2 n)$$
(there are $\log_{4/3} n = \Theta(\lg n)$ levels, each $O(\lg n)$; master theorem case 2 with $a = 1$, $b = 4/3$).

**Work of P-MERGE.** Each element is placed once, but binary searches add up. With $\alpha \in [1/4, 3/4]$ the fraction going left,
$$PM_1(n) = PM_1(\alpha n) + PM_1((1-\alpha) n) + O(\lg n).$$
Lower bound $\Omega(n)$ is clear. Upper bound by substitution: guess $PM_1(n) \le c_1 n - c_2 \lg n$. Then
$$PM_1(n) \le c_1 n - c_2\big(\lg(\alpha n) + \lg((1-\alpha)n)\big) + c_3 \lg n = c_1 n - c_2 \lg n - \big(c_2(\lg n + \lg(\alpha(1-\alpha))) - c_3\lg n\big),$$
and since $\alpha(1-\alpha) \ge 3/16$, the bracket is $\ge 0$ for $c_2 > c_3$ and $n$ large enough. So $PM_1(n) = \Theta(n)$.

**P-MERGE-SORT.**
$$T_1(n) = 2T_1(n/2) + \Theta(n) = \Theta(n \lg n), \qquad T_\infty(n) = T_\infty(n/2) + \Theta(\lg^2 n) = \Theta(\lg^3 n),$$
so the parallelism is $\Theta(n\lg n/\lg^3 n) = \Theta(n/\lg^2 n)$. With the serial merge instead, $T_\infty(n) = T_\infty(n/2) + \Theta(n) = \Theta(n)$ and parallelism only $\Theta(\lg n)$.

## Worked example
Merge $X = [1,4,6,9,12,15]$ and $Y = [2,3,10,14]$ ($n = 10$):

```text
merge [1,4,6,9,12,15] + [2,3,10,14]: x = X[3] = 9, 2 elements of Y are < 9  -> Z[5] = 9
  left : [1,4,6] + [2,3]   x = 4, 2 of Y < 4   -> Z[3] = 4
           [2,3] + [1]      (lengths swapped)   x = 3, 1 < 3 -> Z[2] = 3
             [2] + [1]      x = 2 -> Z[1] = 2;   [1] + [] -> Z[0] = 1
           [6] + []         -> Z[4] = 6
  right: [12,15] + [10,14]  x = 15, 2 of Y < 15 -> Z[6+3] = Z[9] = 15
           [10,14] + [12]   x = 14 -> Z[6+2] = Z[8] = 14
             [10] + [12]    x = 10 -> Z[6] = 10;  [12] + [] -> Z[7] = 12
Z = [1, 2, 3, 4, 6, 9, 10, 12, 14, 15]
```
(Right-side positions are offset by 6, the start of the right output block.) The top-level split sends 5 elements left and 4 right, within the bound $3n/4 = 7.5$. This trace was reproduced with a short Python script.

**Parallelism for a million keys.** With $n = 2^{20}$, $n/\lg^2 n = 2^{20}/400 \approx 2621$ (ignoring constants), versus $\lg n = 20$ for the serial-merge version.

## Complexity
Work Θ(n lg n); span Θ(lg³ n); parallelism Θ(n/lg² n).

Space: $\Theta(n)$ auxiliary for the output array of each merge level, as in serial merge sort.

## When to use it
Large sorts on multicore machines (e.g. Rust `rayon::par_sort`, Java `Arrays.parallelSort`). The recursion's disjoint output halves (`split_at_mut`) make it data-race free.

P-MERGE is also a stand-alone primitive (parallel merging of sorted runs). Compare [parallel quicksort](#/p_quicksort), whose partition is the bottleneck, and the scheduling bounds in [greedy scheduling](#/brent_scheduling).

## In this implementation
`p_merge` follows the median/binary-search recipe with a serial base case of 2048 elements; `p_merge_sort` uses `thread::scope` and falls back to the serial [merge sort](#/merge_sort). Tests cross-check against `slice::sort` including skewed merge sizes.

In the Rust code the binary search is `partition_point(|y| y < x)` (the number of elements of the shorter array that are $< x$), the median index of the longer array is `len / 2`, and P-MERGE-SORT merges into a temporary vector and copies it back.

## Exam traps
* Taking the median of the **shorter** array breaks the $3n/4$ bound (if the shorter array is tiny, almost everything can land on one side).
* P-MERGE's span is $\Theta(\lg^2 n)$, not $\Theta(\lg n)$: $\Theta(\lg n)$ levels, each with a binary search.
* P-MERGE-SORT's span is $\Theta(\lg^3 n)$: one more log from the sort's own recursion.
* The work of P-MERGE is $\Theta(n)$ despite the binary searches; the proof needs the "$-c_2\lg n$" strengthened guess.

## Practice problems
1. Merge $[3, 8, 20, 21]$ with $[5]$ by P-MERGE. Where does the first median go?
   **Solution.** Longer array $[3,8,20,21]$, $q_1 = 2$, $x = 20$; one element of $[5]$ is $< 20$, so $Z[2+1] = Z[3] = 20$. Left: $[3,8] + [5]$ fills $Z[0..2] = [3,5,8]$; right: $[21] + []$ gives $Z[4] = 21$. Result $[3,5,8,20,21]$.

2. Show that choosing the median of the shorter array can give a subproblem of size $n - 1$.
   **Solution.** Shorter array $[100]$ and longer array $[1, 2, \dots, n-1]$: the pivot 100 is larger than everything, so the left call gets all $n - 1$ other elements. Repeating this pattern gives $\Theta(n)$ levels and linear span.

3. Solve $T_\infty(n) = T_\infty(n/2) + \lg^2 n$ for $n = 2^m$.
   **Solution.** $\sum_{k=1}^{m} k^2 = m(m+1)(2m+1)/6 = \Theta(m^3) = \Theta(\lg^3 n)$.

4. A hybrid sorts halves in parallel but merges serially for sub-problems of size $\le n/\lg n$ and with P-MERGE above. Does the span stay polylogarithmic?
   **Solution.** No: the bottom sub-problems of size $n/\lg n$ cost $\Theta(n/\lg n)$ span (serial merge at the top of each such sub-problem), so $T_\infty = \Theta(n/\lg n)$ and the parallelism drops to $\Theta(\lg^2 n)$. A serial cutoff must be a constant (or small) size to keep polylog span.

5. On $P = 64$ processors with $n = 2^{24}$, is P-MERGE-SORT's parallelism (ignoring constants) enough for near-linear speedup?
   **Solution.** $n/\lg^2 n = 2^{24}/576 \approx 29\,127$, a slackness of about 455 for $P = 64$, so yes.
