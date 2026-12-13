# Vandermonde Matrices & GF(2) Linear Permutations

## What it is
Two classic matrix-theoretic problems from CLRS Appendix D (complementing [LUP decomposition](#/lup_decomposition)):
1. **Vandermonde Matrix Determinant (Problem D-1)**: For evaluation points $x_0, \dots, x_{n-1}$, the matrix $V_{i,j} = x_i^j$ has exact determinant
   $$\det V(x_0, \dots, x_{n-1}) = \prod_{0 \le j < k < n} (x_k - x_j),$$
   proving polynomial interpolation is unique whenever the knots $x_i$ are distinct.
2. **Invertible $\mathrm{GF}(2)$ Linear Permutations (Problem D-2)**: Any $b \times b$ binary matrix $M \in \mathrm{GL}_b(\mathbb{F}_2)$ over arithmetic modulo $2$ maps $b$-bit integers $x \mapsto Mx \bmod 2$ as a **bijection** on $\{0, \dots, 2^b - 1\}$ — including bit-reversal permutations and [binary Gray code](#/gray_code) encoding.

Both topics are end-of-appendix problems in the book. This page states the results, explains what they mean, shows how to compute with them, and checks them on examples. It deliberately does not write out the book problems' proofs.

### Background definitions
- **Polynomial interpolation as a linear system.** Find $a(x) = a_0 + a_1x + \dots + a_{n-1}x^{n-1}$ with $a(x_i) = y_i$ for $i = 0..n-1$. Writing out the $n$ equations gives exactly $V\mathbf{a} = \mathbf{y}$, where $V$ is the Vandermonde matrix: row $i$ is $(1, x_i, x_i^2, \dots, x_i^{n-1})$.
- **$\mathrm{GF}(2) = \mathbb{F}_2$** is the field $\{0,1\}$ with addition = XOR and multiplication = AND. Vectors in $\mathbb{F}_2^b$ are $b$-bit words, and vector addition is bitwise XOR.
- A $b\times b$ matrix $M$ over $\mathbb{F}_2$ defines $f_M(x) = Mx$. Output bit $i$ is the parity of `row_i AND x`.
- **Rank** over $\mathbb{F}_2$ is the number of linearly independent rows, where independence is tested with XOR. $\mathrm{GL}_b(\mathbb{F}_2)$ is the set of invertible $b\times b$ matrices over $\mathbb{F}_2$.

## How it works
* **Exact Vandermonde determinant (`vandermonde_matrix`, `exact_det`, `vandermonde_det_formula`)**: Uses exact rational arithmetic (`Rat`) for Gaussian elimination so floating-point cancellation never corrupts $\det V$, matching the pairwise difference product identically.
* **$\mathrm{GF}(2)$ matrix group (`Gf2Matrix`)**: Represents each row as a packed `u64` bitmask (`apply(x)` computes row-parity dot products via `count_ones() % 2`). `inverse()` performs Gauss–Jordan elimination over $\mathbb{F}_2$ (`XOR` row operations), succeeding if and only if $M$ has full rank $b$ and induces a bijection on $\{0,\dots,2^b-1\}$.

```mermaid
flowchart LR
  M["b x b GF(2) matrix M"] --> GJ["Gauss-Jordan XOR elimination"]
  GJ -->|"Full rank b"| Inv["M^{-1} exists => bijection on {0..2^b-1}"]
  GJ -->|"Rank < b"| Sing["None => collisions occur"]
```

### Key facts to know
1. **Product formula.** $\det V = \prod_{j<k}(x_k - x_j)$. For $n = 2$ it reads $\det\begin{pmatrix}1&x_0\\1&x_1\end{pmatrix} = x_1 - x_0$.
2. **Distinct points give a nonsingular $V$.** This follows from the formula. It also has a short independent argument. If $V\mathbf{a} = 0$, the polynomial $a(x)$ of degree less than $n$ has $n$ distinct roots $x_0..x_{n-1}$. A nonzero polynomial of degree $d$ has at most $d$ roots, so $a = 0$, and the kernel of $V$ is trivial.
   *Consequence:* there is exactly one polynomial of degree less than $n$ through $n$ points with distinct $x$-coordinates. This is the foundation of [Lagrange interpolation](#/lagrange_interpolation) and of FFT-based [polynomial multiplication](#/polynomial_multiplication), where evaluation at the roots of unity is a Vandermonde matrix–vector product.
3. **Over $\mathbb{F}_2$: bijection iff full rank.** By linearity, $Mx = My \iff M(x \oplus y) = 0$. So $f_M$ is one-to-one exactly when $Mx = 0$ only for $x = 0$, i.e. when $\operatorname{rank} M = b$. On a finite set, one-to-one already means onto.
   More generally, by rank–nullity the image of $f_M$ is a subspace of size $2^{r}$ ($r = \operatorname{rank} M$), and every image point has exactly $2^{b-r}$ preimages.
4. **How many linear permutations exist.** $|\mathrm{GL}_b(\mathbb{F}_2)| = \prod_{i=0}^{b-1}(2^b - 2^i)$. Row $i$ can be any vector outside the span of the previous $i$ rows. For $b = 3$ that is $7\cdot6\cdot4 = 168$ of the $8! = 40320$ permutations of $\{0..7\}$.

### Pseudocode
```text
EXACT-DET(V)                          // Gaussian elimination over the rationals
  det = 1
  for k = 0 to n-1
      find a row p >= k with V[p][k] != 0; if none: return 0
      if p != k: swap rows p, k; det = -det
      det = det · V[k][k]
      for i = k+1 to n-1: row_i -= (V[i][k]/V[k][k]) · row_k
  return det                           // exact integer if V is an integer matrix

GF2-INVERSE(rows[0..b-1])             // rows are b-bit masks; bit j of rows[i] = M[i][j]
  right = identity masks (1 << i)
  for col = 0 to b-1
      p = some r >= col with bit col of rows[r] set; if none: return SINGULAR
      swap rows[p], rows[col] and right[p], right[col]
      for every r != col with bit col of rows[r] set
          rows[r] ^= rows[col];  right[r] ^= right[col]
  return right                         // rows has become the identity
```

## Worked examples
**Example 1: a Vandermonde determinant and an interpolation.** Take $x = (1, 2, 4)$:
$$V = \begin{pmatrix}1&1&1\\1&2&4\\1&4&16\end{pmatrix},\qquad \prod_{j<k}(x_k - x_j) = (2-1)(4-1)(4-2) = 6.$$
Cofactor expansion along row 0 agrees: $1(32-16) - 1(16-4) + 1(4-2) = 16 - 12 + 2 = 6$.

Since $6 \ne 0$, the values $y = (1, 3, 13)$ determine a unique quadratic. Solve $V\mathbf{a} = \mathbf{y}$:
- Subtract row 0 from rows 1 and 2: $a_1 + 3a_2 = 2$ and $3a_1 + 15a_2 = 12$.
- Eliminate $a_1$: $6a_2 = 6$, so $a_2 = 1$, then $a_1 = -1$, then $a_0 = 1$.

So $a(x) = x^2 - x + 1$. Check: $a(4) = 16 - 4 + 1 = 13$. ✓ A larger case: for $x = (0,1,3,5)$ the formula gives $1\cdot3\cdot5\cdot2\cdot4\cdot2 = 240$, which matches `exact_det`.

**Example 2: a GF(2) linear permutation, $b = 3$.** Let $M$ have rows $(1,1,0)$, $(0,1,1)$, $(1,0,0)$, where entry $j$ multiplies bit $x_j$ and $x_0$ is the least significant bit. As masks the rows are `0b011`, `0b110`, `0b001`. So
$$y_0 = x_0\oplus x_1,\quad y_1 = x_1 \oplus x_2,\quad y_2 = x_0.$$

```text
x    : 0 1 2 3 4 5 6 7
Mx   : 0 5 3 6 2 7 1 4          // every value appears once => bijection
Gauss–Jordan on masks (rows | right):
start  [011 110 001] | [001 010 100]
col 0  pivot row0; row2 ^= row0 -> [011 110 010] | [001 010 101]
col 1  pivot row1; row0 ^= row1, row2 ^= row1 -> [101 110 100] | [011 010 111]
col 2  pivot row2; row0 ^= row2, row1 ^= row2 -> [001 010 100] | [100 101 111]
M⁻¹ masks = [100, 101, 111]:  x0 = y2,  x1 = y0 ⊕ y2,  x2 = y0 ⊕ y1 ⊕ y2
```
Check with $x = 6$, i.e. bits $(x_0,x_1,x_2) = (0,1,1)$: $Mx = (1, 0, 0) = 1$, and applying $M^{-1}$ to $1$ gives back $(0,1,1) = 6$. ✓

Now replace the last row by $(1,0,1)$ (mask `0b101`), which is the XOR of the first two rows. The rank drops to 2. The image is $\{0, 3, 5, 6\}$, which has $2^2$ elements, and each image point is hit exactly $2^{3-2} = 2$ times. `inverse()` returns `None`.

**Example 3: Gray code.** $G(x) = x \oplus (x \gg 1)$ is linear, with output bit $i = x_i \oplus x_{i+1}$. For $b = 3$ the codes of $0..7$ are $0,1,3,2,6,7,5,4$. Its inverse has masks `111, 110, 100`: output bit $i$ is the XOR of all input bits $j \ge i$ (prefix decoding). Bit reversal is a permutation matrix and is its own inverse.

## Complexity
* **Exact rational determinant**: $O(n^3)$ scalar operations.
* **$\mathrm{GF}(2)$ apply / invert**: $O(b)$ word bit operations to evaluate $Mx$, and $O(b^2)$ XOR row operations to invert $M$.

With exact rationals, the numbers can grow during elimination, so the *bit* cost exceeds $n^3$. Fraction-free (Bareiss) elimination keeps entries bounded by the size of the minors. Evaluating the product formula directly costs $\binom n2$ multiplications. Over $\mathbb{F}_2$ with $b \le 64$, a row fits in one word, so each XOR is $O(1)$ and inversion is $O(b^2)$ word operations.

## When to use it
Vandermonde structure underpins Reed–Solomon erasure codes and Lagrange interpolation; $\mathrm{GF}(2)$ matrices model LFSRs, CRC checksums, hash mixing layers, and bit-permutation circuits.

Floating-point Vandermonde systems are notoriously ill-conditioned (for example, equispaced points of high degree). Use exact arithmetic, well-spread points such as Chebyshev nodes or roots of unity, or a different basis.

## In this implementation
Verifies exact Vandermonde identity for random integer vectors up to size 6 and confirms that every nonsingular $\mathrm{GF}(2)$ matrix (including `bit_reversal` and `gray_encode_matrix`) yields an exact bijection whose inverse recovers every $x \in [0, 2^b)$, while every singular matrix exhibits collisions.

In the Python mirror:
- `exact_det` uses `fractions.Fraction` and asserts that the result is an integer.
- `Gf2Matrix` masks rows to $b \le 32$ bits.
- `apply` uses `int.bit_count()` for the parity.
- `inverse` is exactly the Gauss–Jordan pseudocode above.

## Exam traps
- Invertible over $\mathbb{R}$ does **not** imply invertible over $\mathbb{F}_2$. Example: the matrix with rows $(1,1,0), (0,1,1), (1,0,1)$ has real determinant $2$, which is $0$ mod 2.
- Fix a bit-order convention: here $x_0$ is the least significant bit and bit $j$ of a row mask multiplies $x_j$.
- Interpolation uniqueness needs **distinct** $x_i$. A repeated $x$ gives two equal rows, so $\det V = 0$.
- The degree bound matters: through $n$ points there is a unique polynomial of degree **less than $n$**, but infinitely many of higher degree.
- Over $\mathbb{F}_2$ there is no division to worry about: every nonzero pivot equals 1.

## Practice problems
1. Compute $\det V$ for $x = (-1, 0, 2)$ by the product formula, and check it by expansion.
   **Solution.** $(0-(-1))(2-(-1))(2-0) = 1\cdot3\cdot2 = 6$. Expansion: $V = \begin{pmatrix}1&-1&1\\1&0&0\\1&2&4\end{pmatrix}$. Expanding along row 1 gives $-1\cdot\det\begin{pmatrix}-1&1\\2&4\end{pmatrix} = -1\cdot(-4-2) = 6$. ✓
2. Find the unique polynomial of degree at most 1 through $(2, 5)$ and $(4, 9)$ by solving the $2\times2$ Vandermonde system, and state $\det V$.
   **Solution.** The equations are $a_0 + 2a_1 = 5$ and $a_0 + 4a_1 = 9$. So $a_1 = 2$ and $a_0 = 1$, giving $a(x) = 1 + 2x$. Here $\det V = 4 - 2 = 2$.
3. Decide whether the GF(2) matrix with rows $(1,1,0), (0,1,1), (1,0,1)$ induces a permutation of $\{0..7\}$.
   **Solution.** The XOR of all three rows is $0$, so the rank is at most 2 and the map is not a bijection. Indeed $Mx = 0$ for $x = 7$ (bits $1,1,1$): each row has two ones, so every parity is 0. The image is $\{0,3,5,6\}$, and each value has 2 preimages.
4. Write the inverse of the 4-bit Gray encoder as row masks, and decode the Gray word `1011` (bits $x_3x_2x_1x_0$).
   **Solution.** Output bit $i$ is the XOR of input bits $j \ge i$, so the masks (rows $0..3$) are `1111, 1110, 1100, 1000`. For $g = 1011$: bit 3 = 1; bit 2 = 1⊕0 = 1; bit 1 = 1⊕0⊕1 = 0; bit 0 = 1⊕0⊕1⊕1 = 1. So $x = 1101_2 = 13$. Check: $13 \oplus (13 \gg 1) = 1101 \oplus 0110 = 1011$. ✓
5. How many invertible $2\times2$ matrices are there over $\mathbb{F}_2$? List the permutations of $\{0,1,2,3\}$ that they induce, and say which permutations of $\{0,1,2,3\}$ are linear.
   **Solution.** $(4-1)(4-2) = 6$. Every linear map fixes $0$ and permutes the three nonzero vectors $\{1,2,3\}$. Since $3 = 1\oplus2$, the map is determined by the images of 1 and 2. All $3! = 6$ permutations of $\{1,2,3\}$ arise. So the linear permutations are exactly the 6 (out of 24) that fix 0.
