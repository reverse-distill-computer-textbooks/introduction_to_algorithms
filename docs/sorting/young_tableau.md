# Young Tableaux

## What it is
An `m × n` **Young tableau** is a matrix whose entries increase along every row and down every column; unused cells hold `∞`. Problem 6-3 shows that it behaves like a priority queue that needs no pointers: the smallest element is always the top-left corner.

**Definition.** `Y[1..m, 1..n]` with entries from a totally ordered set plus `∞`, such that $Y[i,j] \le Y[i,j+1]$ and $Y[i,j] \le Y[i+1,j]$ whenever both cells exist. Cells holding `∞` are empty, so a tableau stores between 0 and `mn` keys. Because rows and columns are sorted, the `∞` cells form a "staircase" at the bottom-right.

Immediate facts:
* `Y[1,1]` is the minimum: any cell is reachable from `(1,1)` by moves right and down, and values never decrease along such a path.
* The tableau is **empty** iff `Y[1,1] = ∞` and **full** iff `Y[m,n] < ∞` (`Y[m,n]` is the maximum).
* The structure is the 2-D analogue of a binary [heap](#/heap_priority_queue): a heap orders each node against its 2 children; a tableau orders each cell against its right and lower neighbours.

## How it works
* **EXTRACT-MIN** — take `Y[1,1]`, put `∞` there and let it "sink": repeatedly swap with the smaller of the right and lower neighbour. O(m+n).
* **INSERT** — put the new key in the bottom-right (empty) cell and let it "float" up/left past larger neighbours. O(m+n).
* **Membership** — start at the top-right corner; if the entry is too big go left, if too small go down. O(m+n).
* **Sorting** — insert `n²` numbers into an `n×n` tableau, then extract them all: O(n³) = O(N^1.5) for N numbers.

```mermaid
flowchart LR
  A["1  4  7"] --- B["2  5  8"] --- C["3  6  ∞"]
  note["rows ↑ and columns ↑ sorted<br/>min is top-left"] -.-> A
```

```text
EXTRACT-MIN(Y)                        // requires Y[1,1] < ∞
1  min = Y[1,1];  Y[1,1] = ∞;  (i, j) = (1, 1)
2  loop
3      (a, b) = (i, j)
4      if i < m and Y[i+1, j] < Y[a, b]   (a, b) = (i+1, j)     // lower neighbour
5      if j < n and Y[i, j+1] < Y[a, b]   (a, b) = (i, j+1)     // right neighbour
6      if (a, b) == (i, j)  return min
7      exchange Y[i, j] with Y[a, b];  (i, j) = (a, b)

INSERT(Y, key)                        // requires Y[m,n] = ∞
1  Y[m, n] = key;  (i, j) = (m, n)
2  loop
3      (a, b) = (i, j)
4      if i > 1 and Y[i-1, j] > Y[a, b]   (a, b) = (i-1, j)     // upper neighbour
5      if j > 1 and Y[i, j-1] > Y[a, b]   (a, b) = (i, j-1)     // left neighbour
6      if (a, b) == (i, j)  return
7      exchange Y[i, j] with Y[a, b];  (i, j) = (a, b)

SEARCH(Y, key)
1  (i, j) = (1, n)                    // top-right corner
2  while i <= m and j >= 1
3      if Y[i, j] == key  return (i, j)
4      elseif Y[i, j] > key  j = j - 1   // the whole column below is >= Y[i,j] > key
5      else  i = i + 1                   // the whole row to the left is <= Y[i,j] < key
6  return NOT-FOUND
```

**Why EXTRACT-MIN keeps the tableau valid.** Call the cell holding the sinking `∞` the hole, and let `v` be the value the hole's cell held before EXTRACT-MIN began. The cells above and to the left of the hole hold values ≤ `v`: each is either untouched (and ≤ `v` by the original order) or is `v` itself, moved up or left out of the hole's way. The cells below and to the right of the hole are untouched, so they are ≥ `v`. Moving the smaller of these two neighbours, `s`, into the hole satisfies all four constraints at that cell: `s ≥ v ≥` the cells above and left, and `s ≤` the other neighbour. The hole moves to `s`'s old cell and the argument repeats; when both neighbours are `∞` or absent, every constraint holds.

**Why INSERT keeps it valid.** Symmetric: the new key moves up or left past the *larger* of its upper and left neighbours; the neighbour that moves down or right is ≥ everything it now sits next to.

**Why SEARCH is correct.** At `(i, j)`, if `Y[i,j] > key`, every entry in column `j` from row `i` down is ≥ `Y[i,j]`, so column `j` can be discarded; if `Y[i,j] < key`, every entry in row `i` left of `j` is ≤ `Y[i,j]` and row `i` can be discarded. Rows above `i` and columns right of `j` were discarded earlier. Each step discards a row or a column.

**Cost.** Each step of all three operations moves one cell right/down (EXTRACT-MIN), up/left (INSERT) or left/down (SEARCH), so there are at most `m + n − 1` steps, O(1) each: **O(m + n)**.

## Worked example
Start with the 3 × 4 tableau below and run EXTRACT-MIN, then INSERT(6), then SEARCH(9).

```text
start            after EXTRACT-MIN      after INSERT(6)
 2  3 12 14       3  8 12 14             3  6  8 14
 4  8 16  ∞       4  9 16  ∞             4  9 12 16
 5  9  ∞  ∞       5  ∞  ∞  ∞             5  ∞  ∞  ∞
```

* EXTRACT-MIN returns 2. The hole at `(1,1)` has neighbours 4 (below) and 3 (right): 3 moves left. At `(1,2)`: 8 below, 12 right, 8 moves up. At `(2,2)`: 9 below, 16 right, 9 moves up. At `(3,2)`: no row below and `∞` to the right, so stop.
* INSERT(6) puts 6 at `(3,4)`. Up is `∞`: swap. At `(2,4)`: up 14, left 16; the larger, 16, is > 6: swap. At `(2,3)`: up 12, left 9; 12 > 6: swap. At `(1,3)`: no row above, left 8 > 6: swap. At `(1,2)`: left 3 < 6: stop. Four swaps.
* SEARCH(9): `(1,4)=14 > 9` go left; `(1,3)=8 < 9` go down; `(2,3)=12 > 9` go left; `(2,2)=9`: found after 4 probes. SEARCH(10) would continue `(2,2)=9 < 10` down to `(3,2)=∞ > 10`, left to `(3,1)=5 < 10`, down past row 3: not found.

## Complexity
Insert / extract-min / search: O(m+n). Sorting `n²` elements: O(n³).

| Operation | `m × n` tableau | `n × n` tableau holding `N = n²` keys |
|---|---|---|
| EXTRACT-MIN, INSERT, SEARCH | O(m + n) | O(√N) |
| sort `N` keys (`N` inserts + `N` extracts) | — | O(N·√N) = O(N^1.5) |
| space | `mn` cells, no pointers | Θ(N) |

For comparison a binary heap does INSERT and EXTRACT-MIN in O(lg N) and searching in Θ(N); the tableau trades slower updates for a much faster search.

## When to use it
Mostly instructive: it shows how two-dimensional order structure gives a sublinear priority queue. Young tableaux also appear in combinatorics and representation theory (RSK correspondence, longest increasing subsequences).

The SEARCH walk is the standard answer to "search a matrix whose rows and columns are sorted" and works on any such matrix, not only tableaux.

## In this implementation
`INF = i64::MAX` is the "empty" marker; tests verify the row/column invariant after every operation.

The Python class keeps a list of lists with a large integer as `INF`, raises `OverflowError` when inserting into a full tableau, and returns `None` from `extract_min` on an empty one. `sort_with_tableau` uses a ⌈√N⌉ × ⌈√N⌉ tableau.

## Exam traps
* EXTRACT-MIN swaps with the **smaller** neighbour (right or below); INSERT swaps with the **larger** neighbour (left or above). Mixing them up breaks the order.
* SEARCH must start at a corner where one direction increases and the other decreases: **top-right or bottom-left**. From the top-left both moves increase and there is no decision rule.
* An `m × n` tableau's operations are O(m + n), not O(lg(mn)).
* Sorting with an `n × n` tableau is O(n³) for `n²` keys: O(N^1.5), worse than heapsort's O(N lg N).
* Cells with `∞` count as larger than every key; an empty tableau has `Y[1,1] = ∞`.

## Practice problems
**1.** Is this a Young tableau? `[[1, 4, 9], [2, 3, 10], [6, ∞, ∞]]`

**Solution.** No. Column 2 reads 4, 3, ∞, and `4 > 3` violates the column order. (Rows are fine: 1 4 9, 2 3 10, 6 ∞ ∞.)

**2.** Insert 7, 1, 5, 3 in that order into an empty 2 × 3 tableau. Show the result.

**Solution.** 7 floats all the way to `(1,1)`. Inserting 1: it floats up to row 1 and left past `∞` and past 7, giving row 1 = `1 7 ∞`. Inserting 5: up to `(1,3)`, then left past 7: row 1 = `1 5 7`. Inserting 3 at `(2,3)`: up is 7 and left is `∞`; `∞` is larger, so move left; at `(2,2)` up is 5 and left is `∞`, move left; at `(2,1)` up is 1 < 3, stop. Result `[[1, 5, 7], [3, ∞, ∞]]`.

**3.** Give the maximum number of swaps EXTRACT-MIN can perform on a full 4 × 5 tableau.

**Solution.** Each swap moves the hole one step right or down from `(1,1)` toward `(4,5)`, so at most `(4 − 1) + (5 − 1) = 7` swaps.

**4.** Show how to find the `k`-th smallest key of an `n × n` tableau in O(kn) time, and compare with sorting.

**Solution.** Copy the tableau (O(n²)) or work on it destructively, and call EXTRACT-MIN `k` times; the `k`-th call returns the answer. Each call is O(n + n) = O(n), so O(kn) in total (plus O(n²) if a copy is needed). For small `k` this beats sorting all `n²` keys, which costs O(n³) with the tableau or O(n² lg n) with a comparison sort.
