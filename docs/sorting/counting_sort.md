# Counting Sort

## What it is
Comparison sorts need Ω(n lg n) comparisons (decision-tree lower bound, Section 8.1). Counting sort sidesteps the bound by **not comparing**: if the keys are integers in `0…k` it sorts in Θ(n + k) time.

**Problem.** Input: $n$ records $A[0..n-1]$, each with an integer key in $\{0, 1, \dots, k\}$. Output: an array $B[0..n-1]$ holding the same records in nondecreasing key order. The algorithm *indexes* an array by the key, which is not an operation available to a comparison sort — that is why the [lower bound](#/decision_tree_lower_bound) does not apply.

**Stable** means records with equal keys appear in the output in the same relative order as in the input. Stability matters when records carry satellite data or when the sort is one pass of [radix sort](#/radix_sort).

## How it works
1. `C[i]` ← number of elements equal to `i`.
2. Prefix sums make `C[i]` = number of elements `≤ i`, i.e. the last output position of key `i`.
3. Scan the input **right to left**, placing each element at `B[C[A[j]]]` and decrementing the counter. The right-to-left scan makes the sort **stable**, which [radix sort](#/radix_sort) relies on.

```mermaid
flowchart LR
  A["A = 2 5 3 0 2 3 0 3"] --> C["counts: 0:2 1:0 2:2 3:3 4:0 5:1"]
  C --> P["prefix: 2 2 4 7 7 8"]
  P --> B["B = 0 0 2 2 3 3 3 5"]
```

```text
COUNTING-SORT(A, n, k)              // 0-based output positions
  C[0..k] = 0
  for j = 0 to n-1:  C[key(A[j])] += 1          // C[v] = #keys equal to v
  for v = 1 to k:    C[v] += C[v-1]             // C[v] = #keys <= v
  for j = n-1 downto 0:                         // right to left => stable
      v = key(A[j])
      C[v] -= 1
      B[C[v]] = A[j]                            // last free slot for key v
  return B
```
(With 1-based arrays, as in the book, write `B[C[v]] = A[j]` *before* decrementing.)

## Worked example
Sort `A = [3a, 1a, 4, 1b, 0, 3b, 2, 1c]` with $k = 4$ (letters tag equal keys so we can check stability).

```text
counts      C = [1, 3, 1, 2, 1]        (one 0, three 1s, one 2, two 3s, one 4)
prefix sums C = [1, 4, 5, 7, 8]        (e.g. 4 keys are <= 1, so the 1s occupy B[1..3])
right-to-left placement (C shown after the decrement):
 j=7  1c -> B[3]   C=[1,3,5,7,8]
 j=6  2  -> B[4]   C=[1,3,4,7,8]
 j=5  3b -> B[6]   C=[1,3,4,6,8]
 j=4  0  -> B[0]   C=[0,3,4,6,8]
 j=3  1b -> B[2]   C=[0,2,4,6,8]
 j=2  4  -> B[7]   C=[0,2,4,6,7]
 j=1  1a -> B[1]   C=[0,1,4,6,7]
 j=0  3a -> B[5]   C=[0,1,4,5,7]
B = [0, 1a, 1b, 1c, 2, 3a, 3b, 4]
```
The tags stay in input order (1a, 1b, 1c and 3a, 3b): the sort is stable. After the last loop, $C[v]$ equals the *first* output index of key $v$ (the number of keys $< v$). Trace reproduced in Python.

## Correctness
After the prefix loop, $C[v] = \lvert\{j : \text{key}(A[j]) \le v\}\rvert$. Loop invariant for the placement loop: *just before processing index $j$, for every $v$,*
$$C[v] = \#\{\text{keys} < v\} + \#\{\, t \le j : \text{key}(A[t]) = v \,\}.$$
- *Initialization* ($j = n-1$): that is #keys ≤ v. ✓
- *Maintenance:* $A[j]$ with key $v$ is the last of the keys equal to $v$ in $A[0..j]$, so its correct stable output position is $\#\{\text{keys} < v\} + \#\{t \le j : \text{key}(A[t]) = v\} - 1 = C[v] - 1$, exactly where it is written. Decrementing $C[v]$ re-establishes the invariant for $j-1$.
- *Termination:* every record has been written to its stable rank, so $B$ is sorted and stable.

## Complexity
Θ(n + k) time and space. Linear when `k = O(n)`.

The four loops cost Θ(k), Θ(n), Θ(k) and Θ(n). Extra space: $C$ has $k+1$ entries and $B$ has $n$. There is no "best case": the cost is the same for every input of given $n$ and $k$. If $k \gg n$ (say $k = n^2$) the Θ(k) terms dominate and counting sort loses to an $O(n \lg n)$ comparison sort; use [radix sort](#/radix_sort) with small digits instead.

## When to use it
Small integer key ranges (ages, grades, byte values), as the digit-sorting subroutine of radix sort, and for answering "how many keys fall in `[a, b]`" in O(1) after preprocessing (Exercise 8.2-4, implemented as `RangeCounter`). Keys in a range $[m, m+k]$ (including negative numbers) are handled by subtracting $m$ first. If you only need sorted *keys* without satellite data you can skip $B$ and write each value $C[v]$ times, but that version has no notion of stability.

## In this implementation
`counting_sort_by_key` sorts any `Clone` records by a `usize` key and is stable — verified in the tests. The Python mirror's `counting_sort_by_key(a, k, key)` follows the 0-based pseudocode above (decrement, then write), `counting_sort(a, k)` sorts plain integers, and `RangeCounter` stores prefix counts `c[v+1] = #keys ≤ v` so that `count(lo, hi) = c[hi+1] − c[lo]`.

## Exam traps
- Counting sort is linear only when $k = O(n)$. "Counting sort is O(n)" without the condition is wrong.
- Scanning **left to right** with the "last position" counters reverses equal keys — still sorted, but **not stable**, which breaks radix sort.
- It does **not** contradict the Ω(n lg n) bound: it never compares two keys.
- Space is Θ(n + k), not in place (see [in-place linear sorting](#/in_place_linear_sort) for the trade-offs).
- Off-by-one: decide whether $C[v]$ is "number ≤ v" (last position + 1) or "number < v" (first position) and use it consistently.

## Practice problems
1. Counting-sort `[2, 0, 2, 1, 0, 2]` with $k = 2$. Give $C$ after counting, after prefix sums, and the output.

   **Solution.** Counts $[2, 1, 3]$; prefix $[2, 3, 6]$. Right to left: 2 → B[5], 0 → B[1], 1 → B[2], 2 → B[4], 0 → B[0], 2 → B[3]. Output `[0, 0, 1, 2, 2, 2]`.

2. Modify the placement loop to scan left to right while staying stable.

   **Solution.** Convert $C$ to *first* positions: after computing counts, set $C[v] = \#\{\text{keys} < v\}$ by an exclusive prefix sum ($C[0] = 0$, $C[v] = C[v-1] + \text{count}[v-1]$). Then for $j = 0, \dots, n-1$: `B[C[v]] = A[j]; C[v] += 1`. The first equal key gets the first slot, so input order is preserved.

3. You must sort $10^6$ records whose keys are integers in $[0, 10^9)$. Why is plain counting sort a bad idea, and what would you do?

   **Solution.** $k = 10^9$: the counter array alone is $10^9$ entries and the Θ(k) loops cost 1000× more than the Θ(n) loops. Instead write each key in base $1000$ (three digits, since $10^9 = 1000^3$) and run [radix sort](#/radix_sort): three stable counting-sort passes of cost Θ(n + 1000) each, about $3 \times 10^6$ steps of real work.

4. With the `RangeCounter` preprocessing on `[3, 1, 4, 1, 0, 3, 2, 1]` ($k = 4$), how many keys lie in $[1, 3]$?

   **Solution.** Prefix array $c = [0, 1, 4, 5, 7, 8]$ where $c[v+1] = \#\{\text{keys} \le v\}$. Answer $c[4] - c[1] = 7 - 1 = 6$ (the keys 1, 1, 1, 2, 3, 3). Preprocessing Θ(n + k), each query O(1).

5. Sort the temperatures `[-3, 5, 0, -3, 2]` (known to lie in $[-10, 10]$) with counting sort.

   **Solution.** Shift by $+10$: keys `[7, 15, 10, 7, 12]` with $k = 20$. Counting sort gives `[7, 7, 10, 12, 15]`; shift back: `[-3, -3, 0, 2, 5]`. Time Θ(n + 21).
