# Columnsort

## What it is
**Columnsort** (Tom Leighton, 1985) sorts `n = r·s` numbers arranged in a matrix of `r` rows and `s` columns, using only **column sorts** and fixed data movements — which makes it attractive for parallel machines where each processor sorts a column. Problem 8-7 of the 2nd–4th editions walks through its 8 steps and asks you to prove it correct.

**Setting.** The output is required in **column-major order**: reading column 0 top to bottom, then column 1, and so on, gives the sorted sequence. "Sort each column" may use any sorting method (each column is an independent subproblem of size $r$, so $s$ processors can do them simultaneously). All other steps are fixed permutations that do not look at the data — so columnsort is *oblivious* like a [sorting network](#/comparison_network), and the 0-1 principle applies to it.

## How it works
Requirements: `s` divides `r`, `r` is even, and `r ≥ 2(s − 1)²`.

1. Sort each column.
2. "Transpose": pick the entries up in column-major order, lay them down in row-major order (keeping the `r × s` shape).
3. Sort each column.
4. Perform the inverse of step 2.
5. Sort each column.
6. Shift the column-major sequence down by `r/2` (opening an extra column; pad with `−∞` at the top and `+∞` at the bottom).
7. Sort each column.
8. Undo the shift. The matrix is now sorted in column-major order.

**Why it works:** the proof uses the [0-1 principle](#/comparison_network): after steps 1–4 every element is within `(s−1)²` positions of its final place, and steps 5–8 clean up the "dirty" region, which fits in half a column when `r ≥ 2(s−1)²`.

```mermaid
flowchart LR
  S1["sort cols"] --> T2["transpose"] --> S3["sort cols"] --> T4["inverse transpose"] --> S5["sort cols"] --> SH6["shift r/2"] --> S7["sort cols"] --> U8["unshift"]
```

**Index maps (0-based, column-major index $k$).** Step 2 sends the element at column-major position $k$ to row $\lfloor k/s \rfloor$, column $k \bmod s$, i.e. to column-major position $(k \bmod s)\,r + \lfloor k/s \rfloor$. Step 4 applies the inverse map. Step 6 adds $r/2$ to every column-major position (the matrix becomes $r \times (s+1)$ with $r/2$ copies of $-\infty$ in front and $r/2$ copies of $+\infty$ at the end); step 8 subtracts it again.

## Worked example
$r = 4$, $s = 2$ (legal: $4 \ge 2(1)^2$, $2 \mid 4$, $4$ even), input columns $(5,8,1,7)$ and $(3,2,6,4)$. Each block shows the matrix row by row.

```text
input      1 sort     2 transpose  3 sort     4 untranspose  5 sort
 5  3       1  2       1  5         1  3       1  4           1  4
 8  2       5  3       7  8         2  5       3  6           2  6
 1  6       7  4       2  3         4  6       2  7           3  7
 7  4       8  6       4  6         7  8       5  8           5  8
```
After step 5 the column-major sequence is `1 2 3 5 | 4 6 7 8`: almost sorted, but 5 and 4 straddle the column boundary — a dirty region of length 2 in the bottom half of column 0 and the top half of column 1.

```text
6 shift by r/2        7 sort columns        8 unshift
 -inf  3   7          -inf  3   7            1  5
 -inf  5   8          -inf  4   8            2  6
   1   4  inf           1   5  inf           3  7
   2   6  inf           2   6  inf           4  8
```
The shift moved the straddling values 5 and 4 into the *same* column, so step 7 fixed them. Final column-major order: 1, 2, …, 8. (Every stage was printed by a Python re-implementation of the repo's index maps; the repo's `columnsort` also passes 300 random 0-1 inputs for each $s = 2..7$ at minimal height.)

## Correctness
By the 0-1 principle (all steps are column sorts or fixed permutations) it suffices to sort 0-1 inputs. Call a row or column **clean** if it is all 0s or all 1s, and the **dirty region** the stretch from the first 1 to the last 0 in column-major order.

1. **After step 1** each column is $0\cdots01\cdots1$.
2. **Steps 2–3.** Step 2 lays column $j$ into a block of $r/s$ consecutive rows; that block is clean-0 rows, at most one mixed row, then clean-1 rows. Each new column therefore receives from block $j$ either $q_j$ or $q_j + 1$ zeros, so the zero counts of the new columns differ by at most $s$ (one per block). After sorting (step 3) the matrix has clean-0 rows on top, clean-1 rows at the bottom, and at most $s$ dirty rows between them.
3. **Step 4** reads that matrix row by row and writes column-major: the result, in column-major order, is 0s, then a dirty stretch of length at most $s \cdot s = s^2$ (the dirty rows), then 1s. Leighton's sharper count bounds it by $(s-1)^2$.
4. **Steps 5–8.** If the dirty stretch lies inside one column, step 5 sorts it and we are done. Otherwise, since its length is at most $r/2$, it spans two adjacent columns $c, c+1$. After step 5 the leftover 1s of column $c$ sit in its bottom half and the leftover 0s of column $c+1$ in its top half. Shifting by $r/2$ places exactly the bottom half of column $c$ and the top half of column $c+1$ into one column, which step 7 sorts. Unshifting gives a sorted 0-1 sequence.

With the simple $s^2$ bound, step 4 needs $s^2 \le r/2$, i.e. $r \ge 2s^2$; the sharper $(s-1)^2$ bound gives the condition $r \ge 2(s-1)^2$ used here. The conditions $s \mid r$ (so step 2 blocks are whole rows) and $r$ even (so the shift is by whole half-columns) make the permutations well defined.

## Complexity
Four sorts of `s` columns of length `r`, so `O(n lg r)` work and four fully parallel column-sorting phases; fewer rounds than [bitonic sorting](#/bitonic_sorter) when `r` is large (the constraint `r ≥ 2(s−1)²` means `s = O(n^{1/3})`).

- The fixed permutations cost Θ(n) data movement each (on a parallel machine, an all-to-all exchange).
- With $s$ processors each sorting a column with an $O(r \lg r)$ algorithm, the parallel time is $O(r \lg r)$ for $n = rs$ items.
- Space: Θ(n) (the implementation uses scratch arrays; in-place versions exist).
- Maximum number of columns: $r \cdot s = n$ with $r \gtrsim 2s^2$ gives $s \approx (n/2)^{1/3}$; for $n = 10^6$ the largest legal $s$ (also respecting $s \mid r$, $r$ even) is $50$, with $r = 20\,000$.

## When to use it
Sorting in parallel or out-of-core machines with limited per-processor memory (each column fits in one processor or one disk block), e.g. distributed sample-sort-like pipelines.

## In this implementation
Column-major `Vec<i64>` with explicit index maps for the two permutation steps; tests sort random and reversed inputs for `s = 2…7` at the minimal legal height, a taller matrix, and check that illegal shapes panic. In the Python mirror, `columnsort(data, r, s)` asserts the three shape conditions, implements step 2 as `t[(k % s)·r + k // s] = a[k]`, pads with `±math.inf` for the shift, and `min_rows(s)` returns the smallest legal $r$ (2, 12, 20, 40, 54, 84 for $s = 2..7$).

## Exam traps
- The output order is **column-major**, not row-major.
- Step 2 keeps the matrix shape $r \times s$; it is not a true matrix transpose (which would give $s \times r$).
- The 0-1 principle applies because the data-movement steps are oblivious; the column sorts themselves may use any algorithm.
- Forgetting the shift steps: after step 5 the array is *nearly* sorted (dirty region ≤ half a column) but not sorted, as the example shows.
- The shape condition is what limits $s$; for fixed $n$ more columns means more parallelism but needs $r \ge 2(s-1)^2$.

## Practice problems
1. What is the smallest legal $r$ for $s = 4$ and for $s = 5$?

   **Solution.** $s = 4$: need $r \ge 2\cdot 3^2 = 18$, $4 \mid r$, $r$ even: $r = 20$. $s = 5$: $r \ge 32$, $5 \mid r$, $r$ even: $r = 40$. Matches `min_rows`.

2. With $r = 6$, $s = 2$, where does the element at column-major index 7 go in step 2?

   **Solution.** Row $\lfloor 7/2 \rfloor = 3$, column $7 \bmod 2 = 1$, i.e. column-major index $1 \cdot 6 + 3 = 9$.

3. A 0-1 matrix with $r = 8$, $s = 3$ has, after step 4, a dirty stretch covering column-major positions 6–9. Trace steps 5–8.

   **Solution.** Positions 6, 7 are the bottom of column 0 and 8, 9 the top of column 1 (each column has 8 entries). The stretch has length 4 = r/2, so after step 5 column 0's 1s lie in rows 6–7 and column 1's 0s in rows 0–1. Shifting by 4 moves rows 4–7 of column 0 and rows 0–3 of column 1 into one column of the shifted matrix; step 7 sorts that column, leaving all 0s before all 1s; step 8 unshifts. Sorted.

4. Why is columnsort useful when each processor can only hold $r$ items, and what fraction of the data must each processor send in a permutation step?

   **Solution.** Every operation is either a local sort of one column (fits in one processor) or a fixed global permutation. In step 2, column $j$'s $r$ items are spread evenly over all $s$ columns ($r/s$ to each), so a processor keeps only a $1/s$ fraction and sends the rest. The communication pattern is fixed in advance, which simplifies scheduling.
