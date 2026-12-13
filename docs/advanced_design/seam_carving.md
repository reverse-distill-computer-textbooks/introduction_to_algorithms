# Image Compression by Seam Carving

## What it is
To shrink a picture without squashing important content, **seam carving** (Avidan & Shamir) repeatedly deletes a *seam*: one pixel per row, with consecutive pixels in adjacent columns, chosen to minimise the sum of per-pixel "disruption" measures. Problem 15-8 formulates the seam search as a dynamic program.

**Precise statement.** The image is an $m \times n$ array of pixels $A[1..m, 1..n]$ ($m$ rows, $n$ columns), and each pixel has a real disruption $d[i,j] \ge 0$ (how noticeable removing it would be; in practice a gradient/"energy" measure, companion material). A **vertical seam** picks one column $c_i$ in every row $i$ such that $|c_{i+1} - c_i| \le 1$ for all $i$. Its cost is $\sum_{i=1}^m d[i, c_i]$. Output: a seam of minimum cost. Removing it leaves an $m \times (n-1)$ image in which every row has lost exactly one pixel and the picture stays connected. The number of seams grows exponentially with $m$ (whenever $n \ge 2$), so we cannot enumerate them.

## How it works
Let `best[i, j]` be the cheapest seam ending at pixel `(i, j)`:

`best[i,j] = d[i,j] + min( best[i−1, j−1], best[i−1, j], best[i−1, j+1] )`.

The last row's minimum gives the cost; backtrack through the argmins to read the seam. Delete it, recompute disruptions near the seam, and repeat to remove as many columns as desired. (The problem also asks for the extension to *non-negative* constraints on how much the seam may bend.)

```mermaid
flowchart TB
  r0["row 0:  . ■ . . ."] --> r1["row 1:  . ■ . . ."]
  r1 --> r2["row 2:  . . ■ . ."]
  r2 --> r3["row 3:  . . ■ . ."]
```

Base row: $\text{best}[1, j] = d[1, j]$. Neighbours outside the image ($j - 1 < 1$ or $j + 1 > n$) are simply left out of the minimum.

### Pseudocode
```text
MIN-SEAM(d[1..m, 1..n])
  for j = 1 to n: best[1,j] = d[1,j]
  for i = 2 to m
      for j = 1 to n
          best[i,j] = d[i,j] + min{ best[i-1,k] : k in {j-1, j, j+1}, 1 <= k <= n }
  c[m] = argmin_j best[m,j]
  for i = m downto 2                         // backtrack
      c[i-1] = argmin{ best[i-1,k] : k in {c[i]-1, c[i], c[i]+1}, 1 <= k <= n }
  return best[m, c[m]], c[1..m]

REMOVE-SEAM(A, c)
  for i = 1 to m: delete A[i, c[i]] and shift the rest of row i left
```
Backtracking can recompute the argmin as above or read a stored predecessor table; both cost $O(m)$.

## Correctness
**Optimal substructure.** A minimum seam ending at $(i, j)$ consists of a seam ending at some $(i-1, k)$ with $|k - j| \le 1$, followed by pixel $(i,j)$. That prefix must be a cheapest seam ending at $(i-1,k)$; otherwise substituting a cheaper one (still a valid seam, since validity only constrains consecutive rows) lowers the cost. So $\text{best}[i,j] = d[i,j] + \min_k \text{best}[i-1,k]$.

**Invariant.** After processing row $i$, $\text{best}[i, j]$ is the minimum cost of a seam through rows $1..i$ ending at column $j$, for every $j$. *Initialization* row 1 trivially; *maintenance* by the recurrence using only row $i-1$; *termination* the minimum over row $m$ is the optimum since every seam ends somewhere in row $m$.

**As a shortest path.** Pixels are vertices of a layered DAG with edges $(i-1, k) \to (i, j)$ for $|k - j| \le 1$; vertex weights $d$. The DP is the [DAG shortest-path](#/dag_shortest_paths) relaxation in row order.

## Running time
$mn$ entries, each a minimum over at most 3 values: $\Theta(mn)$ time. Space $\Theta(mn)$ for the table if the seam is reconstructed (or two rows plus an $m \times n$ predecessor table of small integers); cost only: $\Theta(n)$ space. Removing $k$ seams one at a time costs $\Theta(kmn)$ in total, since disruptions near the removed seam change and the DP must be rerun (in practice incrementally).

## Worked example
Disruption grid (my own), rows 0..3 and columns 0..3 (0-based, as in the implementation):

```text
 d:            best:
 3 1 4 1       3  1  4  1
 5 9 2 6       6 10  3  7
 5 3 5 8      11  6  8 11
 9 7 9 3      15 13 15 11
```
Row 1: $\text{best}[1,0] = 5 + \min(3,1) = 6$; $\text{best}[1,2] = 2 + \min(1,4,1) = 3$. Row 2: $\text{best}[2,1] = 3 + \min(6,10,3) = 6$; $\text{best}[2,3] = 8 + \min(3, 7) = 11$. Row 3: $\text{best}[3,3] = 3 + \min(8, 11) = 11$.

Minimum of the last row: 11 at column 3. Backtrack: row 2 neighbours of column 3 are columns 2, 3 with values 8, 11 → column 2; row 1 neighbours of column 2 are 10, 3, 7 → column 2; row 0 neighbours of column 2 are 1, 4, 1 → column 1 (first minimum). Seam columns $[1, 2, 2, 3]$, cost $1 + 2 + 5 + 3 = 11$. ✓ Each step moves at most one column. Removing it gives
```text
 3 4 1
 5 9 6
 5 3 8
 9 7 9
```

## Complexity
Θ(mn) time and space per seam for an `m × n` image.

## When to use it
Content-aware image resizing, video retargeting, and any "min-cost monotone path through a grid" (e.g. dynamic time warping, route planning on a layered DAG).

**Variants.** Horizontal seams: transpose the image (or swap the roles of rows and columns). Bend limit $b$ (consecutive columns may differ by up to $b$): take the minimum over $2b + 1$ predecessors, $\Theta(mnb)$ time. Enlarging an image: find the $k$ cheapest seams and duplicate them.

## In this implementation
`min_seam` returns the cost and the column of the seam in each row; `remove_seam` produces the carved grid. Randomised tests compare with exhaustive recursion.

`min_seam(d)` uses 0-based rows and columns, keeps the full `best` table, and recomputes the argmin among the up-to-three neighbours while backtracking (the first minimum wins on ties), exactly as in the worked example.

## Exam traps
- A seam has exactly one pixel **per row**, and consecutive pixels differ by at most one column; a cheapest pixel per row independently is not a valid seam.
- Edge columns have only two predecessors; do not read outside the array.
- Greedy "start at the cheapest top pixel and always step to the cheapest of three below" is not optimal.
- The answer is the minimum over the **whole last row**, not $\text{best}[m, n]$.
- Each removal changes the image, so the disruptions near the seam must be recomputed before the next seam.

## Practice problems
1. Grid rows `2 8 1`, `7 3 6`, `4 9 2`. Find the minimum seam.
   **Solution.** Row 0: 2, 8, 1. Row 1: $7 + \min(2,8) = 9$, $3 + \min(2,8,1) = 4$, $6 + \min(8,1) = 7$. Row 2: $4 + \min(9,4) = 8$, $9 + \min(9,4,7) = 13$, $2 + \min(4,7) = 6$. Minimum 6 at column 2; back to column 1 (value 4), then column 2 (value 1). Seam $[2, 1, 2]$, cost $1 + 3 + 2 = 6$.
2. Show that the greedy top-down seam can be arbitrarily worse than the optimum.
   **Solution.** Two rows, three columns: `0 1 1` over `M M 0` with a large $M$. Greedy starts at the cheapest top pixel, column 0, and can then reach only columns 0 and 1 below, both costing $M$: total $M$. The optimum starts at column 1 (cost 1) and steps to column 2 (cost 0): total 1. The ratio $M$ is unbounded.
3. Give the recurrence when a seam may move up to 2 columns per row.
   **Solution.** $\text{best}[i,j] = d[i,j] + \min\{\text{best}[i-1,k] : |k - j| \le 2,\ 1 \le k \le n\}$, $\Theta(5mn)$ time.
4. How much memory is needed to compute only the cost of the minimum seam of a $1000 \times 2000$ image?
   **Solution.** Two rows of 2000 values ($\Theta(n)$); the full table ($2 \times 10^6$ entries) is needed only for backtracking, or a compact predecessor table storing an offset in $\{-1, 0, 1\}$ per pixel.
5. Removing 300 vertical seams from a $1000 \times 2000$ image: estimate the number of table entries computed.
   **Solution.** Seam $t$ is computed on a $1000 \times (2000 - t + 1)$ image: $1000 \times \sum_{w=1701}^{2000} w = 1000 \times 555\,150 = 5.5515 \times 10^8$ entries, $\Theta(kmn)$.
