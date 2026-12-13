# Longest Monotonically Increasing Subsequence

## What it is
Given a sequence of numbers, find the longest subsequence whose values strictly increase. Exercises 15.4-5 and 15.4-6 (3rd edition numbering) develop a Θ(n²) solution (via [LCS](#/lcs) with the sorted copy of the sequence, or directly) and then a Θ(n lg n) one.

**Precise statement.** Input $a_1, \dots, a_n$. Find indices $i_1 < i_2 < \dots < i_k$ with $a_{i_1} < a_{i_2} < \dots < a_{i_k}$ and $k$ maximum. "Monotonically increasing" in some texts allows equality (non-decreasing); this page uses strict increase and notes the one-character change for the other version. The LIS need not be unique and need not be contiguous.

## How it works
**Quadratic DP.** `len[i] = 1 + max{ len[j] : j < i, a[j] < a[i] }`; remember the predecessor to rebuild the sequence.

**Patience-sorting / binary search (Exercise 15.4-6).** Maintain `tails[k]`, the smallest possible last value of an increasing subsequence of length `k+1`. This array is always sorted, so for each new element we binary-search the first tail `≥ a[i]` and overwrite it (or append if none). The number of tails at the end is the LIS length; storing predecessor links recovers one witness.

```mermaid
flowchart LR
  a["a = 5 2 8 6 3 6 9 7"] --> t1["tails: [5]"]
  t1 --> t2["[2]"] --> t3["[2,8]"] --> t4["[2,6]"] --> t5["[2,3]"] --> t6["[2,3,6]"] --> t7["[2,3,6,9]"] --> t8["[2,3,6,7]"]
```

**Via LCS.** Let $b$ be the sorted list of the *distinct* values of $a$. A strictly increasing subsequence of $a$ is exactly a common subsequence of $a$ and $b$, so $\text{LIS}(a) = \text{LCS}(a, b)$, in $\Theta(n^2)$ time.

### Pseudocode
```text
LIS-QUADRATIC(a[1..n])
  for i = 1 to n
      len[i] = 1;  prev[i] = NIL
      for j = 1 to i - 1
          if a[j] < a[i] and len[j] + 1 > len[i]
              len[i] = len[j] + 1;  prev[i] = j
  end = index of a maximum len[i]
  follow prev[] from end, output values in reverse

LIS-FAST(a[1..n])
  tails = empty;  tailIdx = empty
  for i = 1 to n
      k = first position with tails[k] >= a[i]   // binary search; k = |tails| if none
      tails[k] = a[i];  tailIdx[k] = i           // append when k = |tails|
      prev[i] = tailIdx[k-1] if k > 0 else NIL
  follow prev[] from tailIdx[last], output values in reverse
```
For the non-decreasing version, search for the first tail **strictly greater** than $a_i$ (and use $\le$ in the quadratic test).

## Correctness
**Quadratic DP.** $\text{len}[i]$ is defined as the length of the longest increasing subsequence that *ends at* $a_i$. Such a subsequence is either $a_i$ alone or some increasing subsequence ending at $a_j$ ($j<i$, $a_j<a_i$) extended by $a_i$; the part ending at $a_j$ must itself be longest (cut-and-paste). The overall answer is $\max_i \text{len}[i]$ because the LIS ends somewhere. Note the subproblem "LIS of the prefix $a_1..a_i$" does *not* work directly: you need to know the last value to decide whether $a_{i+1}$ extends it.

**Fast version — invariant.** After processing $a_1..a_i$: (1) for every $k < |\text{tails}|$, $\text{tails}[k]$ is the minimum possible last value of an increasing subsequence of length $k+1$ within $a_1..a_i$; (2) tails is strictly increasing; (3) no increasing subsequence longer than $|\text{tails}|$ exists.
- *Sortedness:* if a subsequence of length $k+2$ ends at value $v$, dropping its last element gives one of length $k+1$ ending below $v$, so $\text{tails}[k] < \text{tails}[k+1]$.
- *Maintenance:* $a_i$ can extend exactly the lengths whose best tail is $< a_i$, i.e. positions $0..k-1$ where $k$ is the first position with $\text{tails}[k] \ge a_i$. So $a_i$ creates a subsequence of length $k+1$ ending at $a_i \le \text{tails}[k]$: overwrite (or append if $k = |\text{tails}|$). No other entry can improve, since $a_i$ cannot end a longer sequence than $k+1$, and for shorter lengths the old tails are already $< a_i$.
- *Termination:* the length of tails is the LIS length. The tails array itself is generally **not** an LIS (e.g. $[2,3,6,7]$ above happens to be one, but see practice 2); the `prev` links recover a genuine one.

## Running time
Quadratic: the double loop does $n(n-1)/2$ comparisons, $\Theta(n^2)$; space $\Theta(n)$. Fast: $n$ binary searches over an array of size at most $n$, $\Theta(n \lg n)$ in the worst case ($O(n \lg L)$ where $L$ is the answer); space $\Theta(n)$. Via LCS: sorting $O(n \lg n)$ plus $\Theta(n^2)$ table. In the comparison model $\Omega(n \lg n)$ is a lower bound for computing the LIS length, so the fast version is optimal there.

## Worked example
$a = 4, 9, 2, 7, 3, 8, 5, 6$ (my own).

Quadratic values: $\text{len} = 1, 2, 1, 2, 2, 3, 3, 4$ (e.g. $\text{len}[6]$ for $a_6 = 8$: predecessors smaller than 8 are 4, 7, 3 with lens 1, 2, 2, so $1 + 2 = 3$).

Fast version:

| $a_i$ | first tail $\ge a_i$ at | tails after |
|---|---|---|
| 4 | 0 (append) | [4] |
| 9 | 1 (append) | [4, 9] |
| 2 | 0 | [2, 9] |
| 7 | 1 | [2, 7] |
| 3 | 1 | [2, 3] |
| 8 | 2 (append) | [2, 3, 8] |
| 5 | 2 | [2, 3, 5] |
| 6 | 3 (append) | [2, 3, 5, 6] |

Length 4. Following predecessors from the last appended element: 6 ← 5 (tail at position 2 when 6 arrived) ← 3 ← 2, giving **2, 3, 5, 6** (indices 3, 5, 7, 8). ✓ Both algorithms agree.

## Complexity
Quadratic DP Θ(n²) time; binary-search version Θ(n lg n) time, Θ(n) space.

## When to use it
Patience sorting of card piles, version-control merge heuristics, scheduling of nested boxes/envelopes, and the Robinson–Schensted correspondence with [Young tableaux](#/young_tableau).

The DP is also a longest path in the DAG with edges $j \to i$ whenever $j < i$ and $a_j < a_i$ — see [longest simple path in a DAG](#/longest_simple_path_dag) and [nesting boxes](#/nesting_boxes). By the Erdős–Szekeres theorem every sequence of more than $rs$ distinct numbers has an increasing subsequence of length $r+1$ or a decreasing one of length $s+1$.

## In this implementation
Both algorithms return an actual subsequence (not just its length). Random small arrays are verified against a subset-enumeration brute force.

`lis_nlogn` uses `bisect_left` (strict increase), keeps `tails` and `tails_idx`, and links each element to `tails_idx[pos-1]`, as in the pseudocode. `lis_quadratic` picks, among indices with maximum length, the earliest one.

## Exam traps
- Defining the subproblem as "LIS of $a_1..a_i$" instead of "LIS **ending at** $a_i$" — the latter is what makes the recurrence work, and the answer is then $\max_i$, not $\text{len}[n]$.
- The tails array is not, in general, an increasing subsequence of the input; only its length is meaningful.
- `bisect_left` (first $\ge$) for strict, `bisect_right` (first $>$) for non-decreasing. Mixing them up changes answers on repeated values.
- For the LCS reduction, sort the **distinct** values; with duplicates kept the LCS can count equal elements.
- Patience sorting's number of piles equals the LIS length — not the number of cards in the longest pile.

## Practice problems
1. Compute the LIS length of $10, 9, 8, 7$ and of $1, 1, 1$ (strict). What changes for non-decreasing?
   **Solution.** Strictly decreasing input: every tail is overwritten at position 0; length 1. Constant input: strict LIS 1; non-decreasing LIS 3 (search for first tail $> 1$ appends each time).
2. Run the fast algorithm on $2, 5, 3, 7, 4, 8, 6$. Is the final tails array a subsequence of the input?
   **Solution.** Tails: [2], [2,5], [2,3], [2,3,7], [2,3,4], [2,3,4,8], [2,3,4,6]. Length 4. Here [2,3,4,6] happens to be a subsequence (indices 1, 3, 5, 7), but that is luck: for $3, 4, 1$ the final tails are [1, 4], and 1 comes after 4 in the input, so tails is not a subsequence there.
3. Give a $\Theta(n \lg n)$ algorithm for the longest strictly **decreasing** subsequence.
   **Solution.** Negate every element and run the strict LIS algorithm; a strictly increasing subsequence of $-a$ is a strictly decreasing subsequence of $a$.
4. Show that LIS length can be read off the LCS of $a$ with the sorted distinct values, using $a = 3, 1, 2, 1, 3$.
   **Solution.** $b = 1, 2, 3$. LCS($a$, $b$): `1 2 3` is a subsequence of $a$ (positions 2, 3, 5) and of $b$, length 3. The LIS of $a$ is 1, 2, 3, length 3. ✓
5. Count the comparisons the quadratic algorithm makes for $n = 100$.
   **Solution.** One comparison per pair $j < i$: $\binom{100}{2} = 4950$.
