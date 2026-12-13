# Bitonic Euclidean Traveling Salesman

## What it is
The general Euclidean travelling-salesman problem is NP-hard. J. L. Bentley suggested restricting to **bitonic tours**: tours that start at the leftmost point, go strictly rightwards to the rightmost point, and then strictly leftwards back. Problem 15-3 shows that the optimal bitonic tour can be found in `O(n²)`.

**Precise statement.** Input: $n$ points in the plane with distinct $x$-coordinates; distances are Euclidean, $|p_i p_j| = \sqrt{(x_i-x_j)^2 + (y_i-y_j)^2}$. A tour visits every point once and returns to its start. It is *bitonic* if, walking around it from the leftmost point $p_1$, the $x$-coordinate first strictly increases up to the rightmost point $p_n$ and then strictly decreases back to $p_1$. Output: a bitonic tour of minimum total length. Equivalently: split $p_2,\dots,p_{n-1}$ into an "upper" and a "lower" chain, each visited left to right, and close the tour through $p_1$ and $p_n$.

## How it works
Sort the points by `x` and think of the tour as **two disjoint paths** (upper and lower) that both start at `p₁`. Define `b[i,j]` for `i < j` as the shortest such pair of paths that together visit all of `p₁…p_j`, one ending at `p_i` and the other at `p_j`. Then

* `b[i, j] = b[i, j−1] + |p_{j−1} p_j|` for `i < j−1` (the point `p_j` extends the path that already contains `p_{j−1}`), and
* `b[j−1, j] = min_{k<j−1} ( b[k, j−1] + |p_k p_j| )`.

The answer is `b[n−1, n] + |p_{n−1} p_n|`.

```mermaid
flowchart LR
  p1(("p1")) --> a(("upper path")) --> pn(("pn"))
  p1 --> b(("lower path")) --> pn
```

Base case: $b[1,2] = |p_1 p_2|$ (one path is just $p_1$, the other is the edge $p_1 p_2$).

### Pseudocode
```text
BITONIC-TOUR(p, n)                 // n ≥ 3
  sort p by x-coordinate
  b[1,2] = |p1 p2|
  for j = 3 to n
      for i = 1 to j-2                       // p_{j-1} and p_j are on the same path
          b[i,j] = b[i,j-1] + |p_{j-1} p_j|;   r[i,j] = j-1
      b[j-1,j] = ∞                           // p_j's predecessor is some p_k, k < j-1
      for k = 1 to j-2
          q = b[k,j-1] + |p_k p_j|
          if q < b[j-1,j]:  b[j-1,j] = q;  r[j-1,j] = k
  return b[n-1,n] + |p_{n-1} p_n|
```
`r[i,j]` is the predecessor of $p_j$ on its path; following it back (swapping the roles of the two paths whenever the index drops below the other endpoint) recovers both chains.

## Correctness
Fix $i < j$ and consider an optimal pair of disjoint monotone paths from $p_1$ covering $p_1..p_j$, ending at $p_i$ and $p_j$. Look at the point just before $p_j$ on its path.
* **Case $i < j-1$.** Point $p_{j-1}$ must be on some path. It cannot be on the $p_i$-path: that path moves strictly right and stops at $p_i$, so all its points lie at or left of $p_i$, while $p_{j-1}$ lies right of $p_i$. So $p_{j-1}$ lies on the $p_j$-path, and since the path moves strictly right and visits nothing between them, $p_{j-1}$ is $p_j$'s immediate predecessor. Removing the edge $p_{j-1}p_j$ leaves a pair ending at $p_i$ and $p_{j-1}$ that covers $p_1..p_{j-1}$; by cut-and-paste it must be optimal, i.e. cost $b[i,j-1]$.
* **Case $i = j-1$.** The predecessor of $p_j$ is some $p_k$ with $k < j-1$ (it cannot be $p_{j-1}$, which ends the other path). Removing $p_k p_j$ leaves an optimal pair ending at $p_k$ and $p_{j-1}$, cost $b[k, j-1]$. Trying all $k$ and taking the minimum is therefore correct.

Finally, in any bitonic tour $p_{n-1}$ is adjacent to $p_n$, so the optimal tour is an optimal pair ending at $p_{n-1}$ and $p_n$ plus the closing edge $p_{n-1}p_n$.

## Worked example
Points (my own, sorted by $x$): $p_1 = (0,0)$, $p_2 = (1,3)$, $p_3 = (2,1)$, $p_4 = (4,4)$, $p_5 = (5,2)$. Distances used: $|p_1p_2| = \sqrt{10} \approx 3.162$, $|p_2p_3| = |p_1p_3| = |p_4p_5| = \sqrt5 \approx 2.236$, $|p_3p_4| = \sqrt{13} \approx 3.606$, $|p_1p_4| \approx 5.657$, $|p_2p_4| = \sqrt{10}$, $|p_1p_5| \approx 5.385$, $|p_2p_5| \approx 4.123$, $|p_3p_5| = \sqrt{10}$.

```text
b[1,2] = 3.162
j=3: b[1,3] = b[1,2] + |p2p3| = 5.398
     b[2,3] = b[1,2] + |p1p3| = 5.398                 (k=1)
j=4: b[1,4] = b[1,3] + |p3p4| = 9.004
     b[2,4] = b[2,3] + |p3p4| = 9.004
     b[3,4] = min(b[1,3]+|p1p4|, b[2,3]+|p2p4|)
            = min(11.055, 8.561) = 8.561              (k=2)
j=5: b[1,5] = 11.240, b[2,5] = 11.240, b[3,5] = 8.561 + 2.236 = 10.797
     b[4,5] = min(9.004+5.385, 9.004+4.123, 8.561+3.162)
            = min(14.389, 13.127, 11.723) = 11.723    (k=3)
tour = b[4,5] + |p4p5| = 11.723 + 2.236 = 13.959
```
Back-pointers: $p_5 \leftarrow p_3 \leftarrow p_1$ and $p_4 \leftarrow p_2 \leftarrow p_1$, so the tour is $p_1 \to p_2 \to p_4 \to p_5 \to p_3 \to p_1$: $3.162 + 3.162 + 2.236 + 3.162 + 2.236 = 13.959$. Exhaustive search over all $2^3$ upper/lower assignments gives the same value.

## Complexity
Θ(n²) time and Θ(n²) space (O(n) space is also possible). The restriction is what makes the problem polynomial.

Count: $O(n^2)$ entries of the form $b[i,j]$, $i<j-1$, each Θ(1); $n-2$ entries $b[j-1,j]$, each a minimum over $O(j)$ candidates, $\sum_j O(j) = O(n^2)$. Sorting adds $O(n \lg n)$. Column $j$ only reads column $j-1$, which is why the value alone needs only $O(n)$ space.

## When to use it
Circuit-board drilling when a one-pass sweep is acceptable, and as an illustration of how structure turns an NP-hard problem into DP. For unrestricted tours see the [approximation algorithm for TSP](#/approx_tsp).

The optimal bitonic tour is generally *longer* than the optimal unrestricted tour; it is optimal only among bitonic tours. Compare the exact exponential [Held–Karp DP](#/hamiltonian_cycle) and the [bitonic shortest paths](#/bitonic_shortest_paths) problem, which uses "bitonic" in the same up-then-down sense.

## In this implementation
`bitonic_tour_length` is the DP; `bitonic_tour_brute_force` enumerates all `2^{n−2}` upper/lower assignments to validate it for up to 10 points.

The Python version sorts the points internally, returns `0.0` for one point and twice the distance for two points (out and back), and returns only the length (no tour reconstruction).

## Exam traps
* Keep the order of the indices straight: $b[i,j]$ is defined only for $i < j$, and $p_j$ is always the **rightmost** point covered.
* Only the entries $b[j-1, j]$ need a minimisation; writing a min over $k$ for every $b[i,j]$ gives a correct but Θ(n³) algorithm.
* Forgetting the closing edge $|p_{n-1}p_n|$ (or adding $|p_1 p_n|$ instead) is the most common arithmetic slip.
* The $2^{n-2}$ upper/lower assignments count each undirected tour twice (swapping all upper and lower gives the same cycle), so there are $2^{n-3}$ distinct bitonic tours for $n \ge 3$.

## Practice problems
1. Compute the optimal bitonic tour of $(0,0), (1,2), (3,1), (4,3)$.
   **Solution.** $b[1,2] = \sqrt5 \approx 2.236$. $b[1,3] = 2.236 + |p_2p_3| = 2.236 + \sqrt5 = 4.472$; $b[2,3] = 2.236 + |p_1p_3| = 2.236 + \sqrt{10} = 5.398$. $b[3,4] = \min(4.472 + |p_1p_4|, 5.398 + |p_2p_4|) = \min(4.472 + 5, 5.398 + 3.162) = 8.561$. Tour $= 8.561 + |p_3p_4| = 8.561 + 2.236 = 10.797$: $p_1 \to p_2 \to p_4 \to p_3 \to p_1$.
2. How many distinct bitonic tours do 6 points have?
   **Solution.** Each of the 4 interior points is upper or lower: $2^4 = 16$ assignments, but swapping upper and lower everywhere gives the same cycle, so 8 distinct tours.
3. Why must $p_{n-1}$ and $p_n$ be adjacent in every bitonic tour?
   **Solution.** $p_n$ has two tour neighbours, one on each chain. The chain that contains $p_{n-1}$ visits points in increasing $x$ and $p_{n-1}$ is the last point before $p_n$, so the edge $p_{n-1}p_n$ is on that chain.
4. Give the order in which table entries can be filled using only $O(n)$ memory for the value.
   **Solution.** Fill column by column ($j = 2, 3, \dots, n$). Column $j$ needs only column $j-1$: $b[i,j]$ for $i<j-1$ from $b[i,j-1]$, and $b[j-1,j]$ from all $b[k,j-1]$. Keep two arrays of length $n$ and swap them; the answer needs $b[n-1,n]$ from the last column.
