# Sorting in Place in Linear Time

## What it is
An exploration of the three-way trade-off posed in CLRS Problem 8-2 for sorting $n$ records with keys in $\{0,\dots,k\}$:
1. $O(n)$ worst-case running time,
2. **Stability** (equal keys preserve input order), and
3. **$O(1)$ auxiliary space** (sorting in place).

No single comparison-free method cleanly optimizes all three simultaneously without restricting $k$ or paying quadratic shift cost.

**Definitions.** *In place* means only $O(1)$ words of storage outside the input array (some authors also allow an $O(\lg n)$ recursion stack; we say so when used). *Stable* means records with equal keys leave in the order they arrived. Records are pairs `(key, payload)`; the payload is what makes stability observable. For keys in $\{0, 1\}$ the problem is **partitioning**: all 0-records before all 1-records.

## How it works
* **Stable $O(n + k)$ (`stable_linear_sort`)**: Delegates to [counting sort](#/counting_sort), using an auxiliary output array of size $n$ and scanning backward so equal keys remain in original order.
* **In-place $O(n)$ 0–1 partition (`in_place_binary_partition`)**: Hoare-style two-pointer swap moves all `0`s before `1`s in $O(1)$ extra space, breaking stability.
* **In-place stable 0–1 sort (`stable_in_place_binary_sort`)**: Rotates contiguous `1`-blocks right whenever a `0` arrives, preserving ties in $O(1)$ space at $\Theta(n^2)$ worst-case time.
* **In-place cycle-chasing counting sort (`in_place_counting_sort`)**: Computes bucket cursor bounds `[pos[v], limit[v])` using $O(k)$ space (which is $O(1)$ extra space when $k = O(1)$) and swaps each element directly into its target bucket cursor, reordering ties.
* **In-place MSD binary [radix sort](#/radix_sort) (`in_place_msd_radix_sort`)**: Recursively partitions on bit $b-1$ down to bit $0$ using the $O(1)$-space binary partition in $O(bn)$ time and $O(b)$ call stack.

```mermaid
flowchart TD
  Tradeoff["Three Goals: O(n) Time · Stable · O(1) Space"]
  Tradeoff -->|"O(n) + Stable"| CS["Counting Sort (O(n) space)"]
  Tradeoff -->|"O(n) + O(1) space"| Cycle["Cycle-Chasing / 0-1 Partition (Unstable)"]
  Tradeoff -->|"Stable + O(1) space"| Shift["Block Rotation / Insertion (O(n^2) time)"]
```

```text
BINARY-PARTITION(A)                       // O(n), O(1) space, unstable
  lo = 0 ; hi = n
  while lo < hi:
      while lo < hi and key(A[lo]) == 0: lo++
      while lo < hi and key(A[hi-1]) == 1: hi--
      if lo < hi: swap A[lo], A[hi-1] ; lo++ ; hi--

STABLE-BINARY-SORT(A)                     // stable, O(1) space, Theta(n^2)
  z = 0                                   // A[0..z-1] are the 0s seen so far, in order
  for i = 0 to n-1:
      if key(A[i]) == 0:
          x = A[i] ; shift A[z..i-1] right by one ; A[z] = x ; z++

IN-PLACE-COUNTING-SORT(A, k)              // O(n+k), O(k) extra, unstable
  count keys; pos[v] = first slot of bucket v; limit[v] = pos[v] + count[v]
  for v = 0 to k:
      while pos[v] < limit[v]:
          w = key(A[pos[v]])
          if w == v: pos[v]++                         // already home
          else: swap A[pos[v]], A[pos[w]] ; pos[w]++  // send it home
```

## Worked example
**Cycle chasing** on keys `2a 0b 1c 2d 0e 1f 0g` ($k = 2$). Counts 3, 2, 2, so buckets are slots [0,3), [3,5), [5,7): `pos = [0,3,5]`, `limit = [3,5,7]`.

```text
v=0, slot 0 holds 2a: swap with slot pos[2]=5 -> 1f 0b 1c 2d 0e 2a 0g   pos=[0,3,6]
v=0, slot 0 holds 1f: swap with slot pos[1]=3 -> 2d 0b 1c 1f 0e 2a 0g   pos=[0,4,6]
v=0, slot 0 holds 2d: swap with slot pos[2]=6 -> 0g 0b 1c 1f 0e 2a 2d   pos=[0,4,7]
v=0, slots 0,1 hold 0s: advance                                        pos=[2,4,7]
v=0, slot 2 holds 1c: swap with slot pos[1]=4 -> 0g 0b 0e 1f 1c 2a 2d   pos=[2,5,7]
v=0, slot 2 holds 0e: advance; buckets 1 and 2 are already full -> done
result: 0g 0b 0e 1f 1c 2a 2d
```
Sorted by key, but **not stable**: 0g now precedes 0b, and 1f precedes 1c. Stable counting sort on the same input gives `0b 0e 0g 1c 1f 2a 2d`. (Both runs use the repo's Python functions.)

**Binary partition** on `1a 0b 1c 0d 0e 1f`: swap slots 0↔4 (1a with 0e), then 2↔3 (1c with 0d), giving `0e 0b 0d 1c 1a 1f` — linear and in place, but the 0s and the 1s are both reordered. The stable rotation version gives `0b 0d 0e 1a 1c 1f`.

## Correctness
- **Binary partition** invariant: $A[0..lo-1]$ are all 0s and $A[hi..n-1]$ all 1s. The inner loops extend these regions; a swap fixes one misplaced 1 (at `lo`) and one misplaced 0 (at `hi-1`). When `lo ≥ hi` the regions cover the array.
- **Stable binary sort** invariant: $A[0..z-1]$ holds the 0s among $A[0..i-1]$ in input order, followed by the 1s among them in input order. Moving a new 0 to position $z$ and shifting the 1-block right by one keeps both groups in order.
- **Cycle chasing** invariant: for each $v$, slots $[\text{start}_v, pos[v])$ hold only keys equal to $v$. Each swap sends an element to the next free slot of *its own* bucket and increments that cursor, so every swap places one element permanently. When all cursors reach their limits, every bucket is full of its own key.
- **MSD binary radix**: partitioning on the top bit puts every key with bit $b-1 = 0$ before every key with bit $= 1$; recursing on each part for the remaining bits sorts each part, and keys in different parts already compare correctly.

## Complexity
| Variant | Time | Extra Space | Stable |
|---|---|---|---|
| `stable_linear_sort` | $\Theta(n+k)$ | $\Theta(n+k)$ | Yes |
| `in_place_binary_partition` | $\Theta(n)$ | $\Theta(1)$ | No |
| `stable_in_place_binary_sort` | $\Theta(n^2)$ | $\Theta(1)$ | Yes |
| `in_place_counting_sort` | $\Theta(n+k)$ | $\Theta(k)$ | No |
| `in_place_msd_radix_sort` | $\Theta(bn)$ | $O(b)$ stack | No |

- Binary partition: `lo` only increases and `hi` only decreases, so there are at most $n$ pointer moves: Θ(n).
- Stable binary sort: each 0 shifts all 1s seen so far; on input $1^{n/2}0^{n/2}$ that is $(n/2)^2$ moves: Θ(n²) worst case.
- Cycle chasing: at most $n$ swaps (each places an element for good) plus at most $n$ cursor advances plus Θ(k) setup: Θ(n + k).
- MSD radix: each of the $b$ levels partitions disjoint ranges of total size ≤ $n$: Θ(bn).
- **Companion:** a divide-and-conquer stable partition (stable-partition each half recursively, then rotate the 1s of the left half past the 0s of the right half with three reversals) takes $T(n) = 2T(n/2) + O(n) = O(n \lg n)$ time with $O(\lg n)$ stack. Linear-time stable in-place partitioning is possible but needs intricate algorithms (Katajainen and Pasanen, 1992), far beyond exam scope.

## When to use it
Use auxiliary [counting sort](#/counting_sort) when stability is required (for LSD [radix sort](#/radix_sort)), or cycle-chasing / MSD binary partitioning when memory is constrained and tie order is irrelevant.

## In this implementation
`in_place_linear_sort.rs` implements all five variants with satellite tags `(key, payload)` and asserts both key ordering against `slice::sort` and stability/permutation invariants across randomized small-key and multi-bit inputs. The Python mirror has the same five functions; `stable_in_place_binary_sort` performs the shift with a slice assignment, and `in_place_msd_radix_sort(items, bits)` recurses from bit `bits−1` down to 0.

## Exam traps
- Counting sort is **not** in place: it needs the output array $B$ (Θ(n)) as well as $C$ (Θ(k)).
- The cycle-chasing version is in place only when $k = O(1)$; for general $k$ it uses Θ(k) extra words.
- A Hoare-style partition is linear and in place but scrambles equal keys — do not use it as the digit sort of LSD radix sort.
- MSD radix with an unstable partition is still a correct sort (it does not need stability), unlike LSD radix.

## Practice problems
1. For keys in $\{0,1\}$, which of the three properties (linear, stable, in place) do insertion sort, counting sort and two-pointer partitioning have?

   **Solution.** Insertion sort: stable and in place, Θ(n²). Counting sort: linear and stable, not in place. Two-pointer partition: linear and in place, not stable. Each misses exactly one property.

2. Run the stable rotation sort on `1a 1b 0c 1d 0e`. Count element moves.

   **Solution.** $z=0$. $i=2$ (0c): shift `1a 1b` right, 0c to slot 0 → `0c 1a 1b 1d 0e`, 2 shifts, $z = 1$. $i=4$ (0e): shift `1a 1b 1d` right, 0e to slot 1 → `0c 0e 1a 1b 1d`, 3 shifts. Total 5 shifts (plus 2 placements). Stable: 1a, 1b, 1d keep their order.

3. Show that the divide-and-conquer stable partition runs in $O(n \lg n)$, and explain the rotation step.

   **Solution.** After recursion the left half is $0^{p}1^{q}$ and the right half $0^{s}1^{t}$. We need $1^{q}0^{s}$ in the middle to become $0^{s}1^{q}$: a rotation, done in place by reversing the $1^q$ block, reversing the $0^s$ block, then reversing the whole $q+s$ stretch — $O(q+s) = O(n)$ moves and order-preserving within each block. So $T(n) = 2T(n/2) + O(n) = O(n \lg n)$ by the [master theorem](#/master_theorem).

4. Why can the cycle-chasing counting sort not be made stable just by processing buckets in a different order?

   **Solution.** An element is sent to the next free slot of its bucket at the moment it is *encountered*, and elements are encountered in the order the cycles are followed, not in input order (in the example, 0g is reached before 0b and lands first). Stability would require knowing each element's rank among equal keys, which needs either an extra pass with extra memory or a different algorithm.

