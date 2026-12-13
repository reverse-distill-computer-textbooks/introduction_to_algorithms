# Strassen's Algorithm

## What it is
In 1969 Volker Strassen showed that matrix multiplication can be done with fewer than n³ scalar multiplications. It is the textbook example that a clever algebraic trick can change the exponent of a recurrence.

**Problem.** Given $n \times n$ matrices $A$ and $B$, compute $C = AB$ with $c_{ij} = \sum_{k=1}^{n} a_{ik} b_{kj}$. The definition uses $n^3$ scalar multiplications and $n^2(n-1)$ additions, $\Theta(n^3)$ in total. The [recursive block method](#/matrix_multiply) splits each matrix into four $n/2 \times n/2$ quadrants and computes
$$C_{11} = A_{11}B_{11} + A_{12}B_{21}, \quad C_{12} = A_{11}B_{12} + A_{12}B_{22}, \quad C_{21} = A_{21}B_{11} + A_{22}B_{21}, \quad C_{22} = A_{21}B_{12} + A_{22}B_{22},$$
eight half-size products, so $T(n) = 8T(n/2) + \Theta(n^2) = \Theta(n^{\lg 8}) = \Theta(n^3)$: no gain. Strassen's insight is that **one product can be traded for a constant number of extra additions**, and additions of $n/2 \times n/2$ matrices cost only $\Theta(n^2)$.

## How it works
Split into quadrants like the [recursive method](#/matrix_multiply) but compute only **seven** products of `n/2 × n/2` matrices, using extra additions/subtractions:

```
P1 = A11·(B12 − B22)        P5 = (A11 + A22)·(B11 + B22)
P2 = (A11 + A12)·B22        P6 = (A12 − A22)·(B21 + B22)
P3 = (A21 + A22)·B11        P7 = (A11 − A21)·(B11 + B12)
P4 = A22·(B21 − B11)

C11 = P5 + P4 − P2 + P6     C12 = P1 + P2
C21 = P3 + P4               C22 = P5 + P1 − P3 − P7
```

```mermaid
flowchart LR
  A["T(n) = 8·T(n/2) + Θ(n²)"] -->|"drop one product"| B["T(n) = 7·T(n/2) + Θ(n²)"]
  B --> C["Θ(n^lg 7) = Θ(n^2.807)"]
```

**Outline of one call** (for $n$ a power of 2):
```text
1. If n is at or below the cutoff, multiply with the triple loop and return.
2. Partition A, B and C into n/2 × n/2 quadrants.
3. Form the 10 sums and differences that appear inside the products above.
4. Compute P1 … P7 by 7 recursive calls on n/2 × n/2 matrices.
5. Form the four quadrants of C with 8 more additions and subtractions.
```
That is $10 + 8 = 18$ matrix additions/subtractions of size $n/2$ per call.

## Correctness
Only the ring laws are used (associativity, distributivity, additive inverses), never commutativity of multiplication: every product keeps an $A$-block on the left and a $B$-block on the right. So the identities hold for blocks, and induction on $n$ proves the recursion correct. Expanding the combinations:
```text
C12: P1 + P2 = A11·B12 − A11·B22 + A11·B22 + A12·B22             = A11·B12 + A12·B22  ✓
C21: P3 + P4 = A21·B11 + A22·B11 + A22·B21 − A22·B11             = A21·B11 + A22·B21  ✓
C11: P5 + P4 − P2 + P6
   = (A11·B11 + A11·B22 + A22·B11 + A22·B22) + (A22·B21 − A22·B11)
     − (A11·B22 + A12·B22) + (A12·B21 + A12·B22 − A22·B21 − A22·B22)
   = A11·B11 + A12·B21                                                                 ✓
C22: P5 + P1 − P3 − P7
   = (A11·B11 + A11·B22 + A22·B11 + A22·B22) + (A11·B12 − A11·B22)
     − (A21·B11 + A22·B11) − (A11·B11 + A11·B12 − A21·B11 − A21·B12)
   = A21·B12 + A22·B22                                                                 ✓
```

## Worked example
$A = \begin{pmatrix} 2 & 1 \\ 3 & 4 \end{pmatrix}$, $B = \begin{pmatrix} 1 & 5 \\ 2 & -3 \end{pmatrix}$ (the "blocks" are numbers):
```text
P1 = 2·(5 − (−3))   = 16        P5 = (2 + 4)·(1 + (−3)) = −12
P2 = (2 + 1)·(−3)   = −9        P6 = (1 − 4)·(2 + (−3)) = 3
P3 = (3 + 4)·1      = 7         P7 = (2 − 3)·(1 + 5)    = −6
P4 = 4·(2 − 1)      = 4
C11 = −12 + 4 − (−9) + 3 = 4     C12 = 16 + (−9) = 7
C21 = 7 + 4 = 11                 C22 = −12 + 16 − 7 − (−6) = 3
```
Directly: $c_{11} = 2 + 2 = 4$, $c_{12} = 10 - 3 = 7$, $c_{21} = 3 + 8 = 11$, $c_{22} = 15 - 12 = 3$. ✓ Seven multiplications instead of eight, but 18 additions instead of 4: for $2 \times 2$ numbers Strassen is slower. It pays off only when the "multiplications" are themselves large matrix products.

## Complexity
Θ(n^lg 7) ≈ Θ(n^2.81) arithmetic operations; Θ(n²) extra space per level. Asymptotically faster than Θ(n³) once n is a few hundred, which is why the implementation switches to the plain loop below a cutoff.

**Solving the recurrence.** $T(n) = 7T(n/2) + \Theta(n^2)$. Master theorem: $a = 7$, $b = 2$, $n^{\log_b a} = n^{\lg 7} \approx n^{2.807}$, and $f(n) = \Theta(n^2) = O(n^{\lg 7 - \epsilon})$ with $\epsilon \approx 0.8$: case 1, so $T(n) = \Theta(n^{\lg 7})$. Recursion-tree view: level $d$ has $7^d$ nodes each costing $c(n/2^d)^2$, a total of $cn^2(7/4)^d$. The level costs **grow** geometrically, so the leaves dominate: $7^{\lg n} = n^{\lg 7}$ of them.

**Exact counts down to $1 \times 1$** (for $n = 2^k$): multiplications $M(n) = 7M(n/2)$, $M(1) = 1$, so $M(n) = 7^k = n^{\lg 7}$. Additions $S(n) = 7S(n/2) + 18(n/2)^2$, $S(1) = 0$, which solves to
$$S(n) = 6\left(n^{\lg 7} - n^2\right).$$
Check: $S(2) = 6(7 - 4) = 18$ ✓, $S(4) = 6(49 - 16) = 198 = 7 \cdot 18 + 18 \cdot 4$ ✓. Ignoring memory traffic, full recursion costs $7n^{\lg 7} - 6n^2$ operations versus $2n^3 - n^2$ classically; at $n = 1024$ that is about $1.97 \times 10^9$ versus $2.15 \times 10^9$, a small win, which is why practical versions stop recursing at a cutoff and use the classical loop below it.

**Space.** Each call holds $O(1)$ temporary $n/2 \times n/2$ matrices, $\Theta(n^2)$ words; down one branch the sizes form a geometric series, so total extra space is $\Theta(n^2)$ if temporaries are freed on return.

## When to use it
Large dense matrices over rings (including exact integer arithmetic). It is numerically less stable than the classical method, so floating-point libraries rarely use it. Better exponents (Coppersmith–Winograd and successors, ≈ n^2.37) are known but impractical.

Strassen needs **subtraction**, so it does not apply directly over semirings such as $(\min, +)$ used for [shortest paths](#/semiring_paths) or Boolean OR/AND; [Boolean matrix multiplication](#/boolean_matrix_multiply) gets around this by computing over the integers and thresholding. The same "fewer multiplications, more additions" trick speeds up integer multiplication ([Karatsuba](#/karatsuba): 3 products instead of 4).

## In this implementation
`strassen_pow2` handles power-of-two sizes with a configurable cutoff; `strassen` pads arbitrary sizes with zeros (the book's Exercise 4.2-3). Verified against the triple loop for n = 1…12.

In `python/algorithms/foundations/strassen.py`, `strassen_pow2(a, b, cutoff)` copies quadrants into new lists and falls back to the triple loop when $n \le \max(\text{cutoff}, 1)$; `strassen` pads to the next power of two and calls it with cutoff 2. The demo multiplies a $2 \times 2$ example and checks a padded $6 \times 6$ product against the triple loop.

## Exam traps
- The count that changes is **multiplications** (8 → 7); the extra additions only change the constant, because they cost $\Theta(n^2)$ at each node.
- The exponent is the base-2 logarithm $\lg 7 \approx 2.807$, and the recurrence is case 1 of the master theorem (leaves dominate), not case 2.
- The identities must not rely on commutativity (blocks are matrices). Writing $P_4$ as $(B_{21} - B_{11})A_{22}$ would be wrong for blocks.
- Adding levels of recursion is not free: below a few dozen rows the classical method wins on operation count and memory traffic.
- Strassen does not work over the $(\min, +)$ semiring.

## Practice problems
**1.** Verify $C_{21} = P_3 + P_4$ and $C_{12} = P_1 + P_2$ symbolically for blocks.

**Solution.** $P_3 + P_4 = (A_{21} + A_{22})B_{11} + A_{22}(B_{21} - B_{11}) = A_{21}B_{11} + A_{22}B_{11} + A_{22}B_{21} - A_{22}B_{11} = A_{21}B_{11} + A_{22}B_{21}$. $P_1 + P_2 = A_{11}B_{12} - A_{11}B_{22} + A_{11}B_{22} + A_{12}B_{22} = A_{11}B_{12} + A_{12}B_{22}$. Only distributivity and cancellation are used, with $A$-blocks always on the left.

**2.** How many scalar multiplications does full Strassen recursion use for $n = 1024$, compared with the definition?

**Solution.** $n = 2^{10}$: $7^{10} = 282\,475\,249$ versus $8^{10} = 1\,073\,741\,824$, a factor $(8/7)^{10} \approx 3.80$ fewer.

**3.** Suppose someone found a way to multiply $2 \times 2$ block matrices with 6 block products and $\Theta(n^2)$ extra work, or with 4. What running times would follow?

**Solution.** Six products: $T(n) = 6T(n/2) + \Theta(n^2)$, case 1 with $n^{\lg 6} \approx n^{2.585}$, so $\Theta(n^{2.585})$. Four products: $T(n) = 4T(n/2) + \Theta(n^2)$, now $n^{\log_2 4} = n^2$ matches $f(n)$, case 2: $\Theta(n^2 \lg n)$. (It is known that 7 is the minimum for $2 \times 2$ matrices, so improvements come from larger base cases.)

**4.** Counting one scalar operation per multiplication or addition, the classical method costs $2n^3 - n^2$ for $n \times n$ matrices. For even $n$, when does one level of Strassen (7 classical products of size $n/2$ plus 18 additions of size $n/2$) cost less?

**Solution.** One level costs $7\left(2(n/2)^3 - (n/2)^2\right) + 18(n/2)^2 = \tfrac74 n^3 + \tfrac{11}{4} n^2$. This is smaller than $2n^3 - n^2$ iff $\tfrac14 n^3 > \tfrac{15}{4} n^2$, i.e. $n > 15$. Check: $n = 14$ gives $5341 > 5292$ (classical wins); $n = 16$ gives $7872 < 7936$ (Strassen wins). Real crossovers are larger because the additions also move a lot of memory.

**5.** Solve $S(n) = 7S(n/2) + 18(n/2)^2$, $S(1) = 0$, for $n = 2^k$.

**Solution.** Unroll: $S(n) = \frac{18}{4}n^2 \sum_{d=0}^{k-1} (7/4)^d = \frac{9}{2} n^2 \cdot \frac{(7/4)^k - 1}{3/4} = 6n^2\left((7/4)^k - 1\right)$. Since $n^2 (7/4)^k = 4^k (7/4)^k = 7^k = n^{\lg 7}$, $S(n) = 6(n^{\lg 7} - n^2)$.
