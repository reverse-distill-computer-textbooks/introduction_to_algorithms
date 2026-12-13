# Matrix Multiplication (Naive & Recursive)

## What it is
Multiplying two `n × n` matrices is the running example of Chapter 4's divide-and-conquer discussion (Chapter 28 in the first three editions). `C = A·B` has `cᵢⱼ = Σₖ aᵢₖ bₖⱼ`.

**Problem statement.** Input: $A = (a_{ik})$ and $B = (b_{kj})$, both $n \times n$. Output: $C = AB$ with
$$c_{ij} = \sum_{k=1}^{n} a_{ik}\,b_{kj}, \qquad 1 \le i, j \le n.$$
More generally a $p \times q$ matrix times a $q \times r$ matrix is $p \times r$ and costs $pqr$ scalar multiplications by the definition — the cost model behind [matrix-chain multiplication](#/matrix_chain). The cost measure is scalar arithmetic operations, each $O(1)$ in the [RAM model](#/ram_model).

## How it works
**Definition (triple loop):** n² output entries, each a dot product of length n ⇒ Θ(n³).

**Recursive blocks:** partition each matrix into four `n/2 × n/2` quadrants:

```
| C11 C12 |   | A11 A12 |   | B11 B12 |
| C21 C22 | = | A21 A22 | · | B21 B22 |
```
with `C11 = A11·B11 + A12·B21` and similarly for the other three blocks — **8 recursive multiplications** plus Θ(n²) additions.

```mermaid
flowchart TB
  M["A·B  (n×n)"] --> P1["A11·B11"]
  M --> P2["A12·B21"]
  M --> P3["A11·B12"]
  M --> P4["A12·B22"]
  M --> P5["A21·B11"]
  M --> P6["A22·B21"]
  M --> P7["A21·B12"]
  M --> P8["A22·B22"]
```
Recurrence `T(n) = 8T(n/2) + Θ(n²)` solves to Θ(n³) — no gain over the loop. [Strassen's algorithm](#/strassen) cuts the 8 multiplications to 7.

### Pseudocode
```text
MATRIX-MULTIPLY(A, B)                       # n × n
  C = new n × n matrix
  for i = 1 to n
      for j = 1 to n
          s = 0
          for k = 1 to n
              s = s + A[i][k] * B[k][j]
          C[i][j] = s
  return C

MATRIX-MULTIPLY-REC(A, B)                   # n a power of 2
  if n == 1: return [[A[1][1] * B[1][1]]]
  split A, B into quadrants (by index ranges, or by copying)
  C11 = REC(A11, B11) + REC(A12, B21)
  C12 = REC(A11, B12) + REC(A12, B22)
  C21 = REC(A21, B11) + REC(A22, B21)
  C22 = REC(A21, B12) + REC(A22, B22)
  return C assembled from C11, C12, C21, C22
```

### Why the block formula is right
For $i, j$ in the top-left quadrant, split the sum over $k$ at $n/2$:
$c_{ij} = \sum_{k \le n/2} a_{ik}b_{kj} + \sum_{k > n/2} a_{ik}b_{kj}$. The first sum is entry $(i,j)$ of $A_{11}B_{11}$ (row $i$ of $A_{11}$, column $j$ of $B_{11}$), the second is entry $(i,j)$ of $A_{12}B_{21}$. The other three quadrants are identical with different index ranges. Block matrices multiply like scalars — except that the blocks do **not** commute, so the order $A_{12}B_{21}$ matters.

## Worked examples
**$2 \times 2$ by the definition.** $\begin{pmatrix}1&2\\3&4\end{pmatrix}\begin{pmatrix}5&6\\7&8\end{pmatrix} = \begin{pmatrix}1\cdot5+2\cdot7 & 1\cdot6+2\cdot8\\ 3\cdot5+4\cdot7 & 3\cdot6+4\cdot8\end{pmatrix} = \begin{pmatrix}19&22\\43&50\end{pmatrix}$: 8 multiplications, 4 additions ($n^3$ and $n^2(n-1)$).

**One block step on a $4 \times 4$.** Let $A$ have rows $(1,2,3,4), (5,6,7,8), (9,10,11,12), (13,14,15,16)$ and compute $A\cdot A$. The top-left quadrant needs $A_{11} = \begin{pmatrix}1&2\\5&6\end{pmatrix}$, $A_{12} = \begin{pmatrix}3&4\\7&8\end{pmatrix}$, $A_{21} = \begin{pmatrix}9&10\\13&14\end{pmatrix}$:
$$A_{11}A_{11} = \begin{pmatrix}11&14\\35&46\end{pmatrix},\quad A_{12}A_{21} = \begin{pmatrix}79&86\\167&182\end{pmatrix},\quad C_{11} = \begin{pmatrix}90&100\\202&228\end{pmatrix}.$$
The triple loop (the repo's demo) gives first rows $(90, 100, 110, 120)$ and $(202, 228, 254, 280)$ — the same top-left block. ✓

## Complexity
Θ(n³) time; the recursive version also copies blocks (Θ(n²) extra space per level in this implementation).

**Exact operation counts.** The triple loop does $n^3$ multiplications and $n^2(n-1)$ additions. The recursive version does the same: multiplications satisfy $M(n) = 8M(n/2)$, $M(1) = 1$, so $M(n) = 8^{\lg n} = n^3$; additions satisfy $S(n) = 8S(n/2) + 4(n/2)^2$, $S(1) = 0$, whose solution is $S(n) = n^3 - n^2$ (check: $S(2) = 4$, $S(4) = 8\cdot 4 + 16 = 48 = 64 - 16$).

**Recurrence and its solution.** The non-recursive work per call is the four quadrant additions, $\Theta(n^2)$, plus partitioning: $\Theta(1)$ with index arithmetic, $\Theta(n^2)$ if quadrants are copied. Either way $T(n) = 8T(n/2) + \Theta(n^2)$; since $n^{\log_2 8} = n^3$ dominates $n^2$ polynomially, case 1 of the [master theorem](#/master_theorem) gives $\Theta(n^3)$. (If $C$ is updated in place, $C \leftarrow C + AB$, the additions happen at the leaves and the per-call overhead is $\Theta(1)$: $T(n) = 8T(n/2) + \Theta(1)$, still $\Theta(n^3)$.) The recursion tree has $8^{\lg n} = n^3$ leaves of constant cost, so the leaves dominate whatever the $\Theta(n^2)$ or $\Theta(1)$ overhead — which is why only reducing the **number of subproblems** helps: Strassen's $7T(n/2) + \Theta(n^2) = \Theta(n^{\lg 7})$.

**Space.** Triple loop: $\Theta(1)$ beyond the output. Recursive with copies: $\Theta(n^2)$ live at the top level and a geometric series below, $\Theta(n^2)$ overall; recursion depth $\lg n$.

**Sizes that are not powers of 2.** Pad with zeros to the next power of two $m < 2n$; the cost is at most $(2n)^3 = 8n^3 = \Theta(n^3)$. Alternatively split into $\lceil n/2 \rceil$ and $\lfloor n/2 \rfloor$ blocks.

**Lower bound.** Any algorithm must at least read the $2n^2$ inputs and write $n^2$ outputs, so $\Omega(n^2)$; the true exponent $\omega$ is known to be below 2.38 but above 2 is not proven. Over the Boolean semiring the same algorithms compute reachability ([Boolean matrix multiplication](#/boolean_matrix_multiply)); over (min, +) they give [all-pairs shortest paths](#/apsp_matrix_mult).

## When to use it
The triple loop is the right choice for small dense matrices. Divide-and-conquer structure matters for cache-oblivious layouts and parallelism ([parallel matrix multiply](#/p_matrix_multiply)).

Practical note (companion material): the order of the three loops changes the memory-access pattern but not the operation count. In row-major storage the order $i, k, j$ (fix $a_{ik}$, sweep row $k$ of $B$ and row $i$ of $C$) touches memory sequentially and is usually several times faster than $i, j, k$, which walks down columns of $B$. The recursive blocking automatically creates sub-problems that fit in cache.

## Exam traps
* The recursive algorithm is **not** faster: $8T(n/2) + \Theta(n^2) = \Theta(n^3)$. Divide-and-conquer only pays when it reduces the number or size of subproblems.
* Do not confuse the $n^2$ entries (output size) with the running time $n^3$; each entry costs $\Theta(n)$.
* Rectangular cost is $pqr$; the result of $(p\times q)(q\times r)$ is $p \times r$, and the inner dimensions must agree.
* Matrix multiplication is associative but not commutative: $C_{11} = A_{11}B_{11} + A_{12}B_{21}$, never $B_{21}A_{12}$.
* Partitioning by copying costs $\Theta(n^2)$ per call; it does not change the asymptotic answer here, but it matters for Strassen's constant factors.

## Practice problems
1. How many scalar multiplications and additions does the definition use for a $3\times 4$ matrix times a $4 \times 2$ matrix?
   **Solution.** The result is $3 \times 2$ (6 entries), each a dot product of length 4: $6\cdot 4 = 24$ multiplications and $6 \cdot 3 = 18$ additions.
2. For $A$ of size $20\times 2$, $B$ of size $2\times 30$, $C$ of size $30 \times 4$, compare the cost of $(AB)C$ and $A(BC)$.
   **Solution.** $(AB)C$: $20\cdot2\cdot30 = 1200$ to form the $20\times30$ product, then $20\cdot30\cdot4 = 2400$: total 3600. $A(BC)$: $2\cdot30\cdot4 = 240$ for the $2\times4$ product, then $20\cdot2\cdot4 = 160$: total 400 — nine times cheaper. Choosing the parenthesization is the [matrix-chain](#/matrix_chain) problem.
3. Solve $T(n) = 8T(n/2) + cn^2$ exactly for $n = 2^m$ with $T(1) = d$.
   **Solution.** Unrolling, level $j$ costs $8^j c (n/2^j)^2 = c n^2 2^j$, so $T(n) = d n^3 + cn^2\sum_{j=0}^{m-1} 2^j = dn^3 + cn^2(n - 1) = \Theta(n^3)$.
4. You must multiply $33 \times 33$ matrices with an implementation that requires powers of two. By what factor does padding increase the number of scalar multiplications?
   **Solution.** Pad to $64 \times 64$: $64^3/33^3 = (64/33)^3 \approx 7.29$. Splitting into $17 + 16$ blocks avoids most of this waste.
5. Suppose a recursive scheme multiplied $3 \times 3$ block matrices using $m$ block products instead of 27. How small must $m$ be to beat Strassen asymptotically?
   **Solution.** $T(n) = mT(n/3) + \Theta(n^2)$ gives $\Theta(n^{\log_3 m})$ when $\log_3 m > 2$. Beating $\lg 7 \approx 2.807$ needs $\log_3 m < 2.807$, i.e. $m < 3^{2.807} \approx 21.9$: at most 21 products. (A scheme with 23 products is known for $3\times3$, which does not beat Strassen.)

## In this implementation
`Matrix = Vec<Vec<i64>>`; recursion requires `n` to be a power of two (as in the book). Tests cross-check both versions.

Detail verified by reading the Python mirror: `square_matrix_multiply_recursive` extracts each quadrant as a copied block (`_block`), recurses on the 8 products, and adds each product into the output with `_add_into`.
