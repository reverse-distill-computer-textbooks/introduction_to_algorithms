# Boolean Matrix Multiplication

## What it is
Fast multiplication of $n \times n$ boolean matrices over $(\{\text{false}, \text{true}\}, \lor, \land)$ via ring embedding into $\mathbb{Z}$ for [Strassen's algorithm](#/strassen), word-packed **Four-Russians** block lookup, and $O(n^{\lg 7})$ triangle detection.

**Problem.** Given $n\times n$ matrices $A, B$ with entries in $\{0,1\}$, compute
$$C_{ij} = \bigvee_{k=1}^{n} (A_{ik} \land B_{kj}).$$
In words: $C_{ij} = 1$ iff some *witness* $k$ has $A_{ik} = B_{kj} = 1$. If $A$ is the adjacency matrix of a graph, then $(A^2)_{ij} = 1$ iff there is a walk of length exactly 2 from $i$ to $j$.

**Algebraic setting.**
- A *ring* has addition with inverses (subtraction), an associative multiplication, and distributivity. Strassen's algorithm works over any ring.
- The boolean structure $(\{0,1\}, \lor, \land)$ is only a **semiring**: $1 \lor y = 1$ for every $y$, so no element "undoes" an OR, and subtraction does not exist.
- The naive triple loop needs only semiring operations, so it works over booleans directly.

## How it works
Because $(\{\text{false}, \text{true}\}, \lor, \land)$ is only a semiring without additive inverses, Strassen's $-1$ subtractions cannot execute directly over booleans. Section 31.3 of the 1st edition avoids this in two ways:
* **Ring embedding**: Convert booleans to $0/1$ integers, compute the integer product $C = A \cdot B$ (where $C_{ij} \in \{0,\dots,n\}$ counts shared witnesses $k$) with Strassen, and threshold $C_{ij} > 0$.
* **Four-Russians table lookup**: Group blocks of $b \approx \lfloor \lg n \rfloor$ columns/rows into $2^b$ precomputed 64-bit word OR-combinations so each row combines chunks in $O(n^3 / (w \lg n))$ bit-parallel steps.
* **Triangle detection**: An undirected graph has a triangle iff some edge $(i, j)$ also has $(A^2)_{ij} = \text{true}$.

```mermaid
flowchart LR
  B["Boolean A, B"] -->|"0/1 embed"| S["Strassen over Z"]
  S -->|"C_ij > 0"| R["Boolean product A · B"]
  R -->|"A^2 & A"| T["Triangle witness"]
```

### Why the embedding is correct, and why $\mathbb{Z}_{n+1}$ suffices
Over the integers, $C_{ij} = \sum_k A_{ik}B_{kj}$ counts the witnesses, so $0 \le C_{ij} \le n$, and the boolean entry is $[C_{ij} > 0]$. Strassen computes this integer product exactly, because $\mathbb{Z}$ is a ring.

Reducing modulo $n+1$ is a ring homomorphism, so Strassen can run in $\mathbb{Z}_{n+1}$. It then returns $C_{ij} \bmod (n+1)$, which equals $C_{ij}$ itself because $C_{ij} \le n$. This keeps every intermediate number to $O(\lg n)$ bits. (Intermediate Strassen sums can be negative or larger than $n$ over $\mathbb{Z}$.)

Modulo $n$ would be wrong: a count of exactly $n$ would wrap to $0$ and read as false.

### Four Russians in detail
Pack each row of $B$ into $\lceil n/w\rceil$ machine words of $w$ bits. Split the index range $k = 0..n-1$ into blocks of $b$ consecutive indices. For a block $K = \{k_0, \dots, k_0+b-1\}$:
1. **Table.** For every mask $s \in \{0,1\}^b$, store $T_K[s] = \bigvee_{t\,:\,s_t = 1} B_{k_0+t,\ast}$, the OR of the selected rows. Build it incrementally: $T_K[s] = T_K[s \setminus \text{lowest bit}] \lor B_{\text{that row}}$. That is $2^b$ entries at one row-OR each.
2. **Lookup.** For each row $i$ of $A$, read the $b$ bits $A_{i,k_0..k_0+b-1}$ as a mask $s$ and OR $T_K[s]$ into row $i$ of $C$.

This is correct because $C_{i\ast} = \bigvee_k A_{ik}B_{k\ast}$, and grouping the $k$'s into blocks just regroups the OR.

### Pseudocode
```text
BOOL-MULT-VIA-RING(A, B)                    // A, B boolean n×n
  convert to 0/1 matrices over Z (or Z_{n+1}); pad n to a power of 2
  C = STRASSEN(A, B)
  return [C[i][j] > 0]

FOUR-RUSSIANS(A, B, b)
  for each block K of b consecutive indices k
      T[0] = 0-row; for s = 1 to 2^b - 1: T[s] = T[s without lowest bit] OR B[row of lowest bit]
      for i = 0 to n-1
          s = bits A[i][K];  C[i] = C[i] OR T[s]   // one word-parallel row OR
  return C

HAS-TRIANGLE(Adj)                           // undirected, no self-loops
  P = Adj ⊙ Adj  (boolean square)
  return some (i, j) with Adj[i][j] AND P[i][j]
```

## Correctness of triangle detection
Suppose $A_{ij} = 1$ and $(A^2)_{ij} = 1$. Then some $k$ has $A_{ik} = A_{kj} = 1$. Since there are no self-loops, $k \ne i$ and $k \ne j$, so $\{i, j, k\}$ is a triangle. Conversely, a triangle $\{i,j,k\}$ makes $k$ a witness for $(A^2)_{ij}$, and the edge $(i,j)$ is present.

With integer arithmetic, $\operatorname{trace}(A^3)$ equals $6\times$(number of triangles). Each triangle gives 3 starting vertices times 2 directions of closed walks of length 3.

## Worked examples
**Example 1: ring embedding.** Take $A = \begin{pmatrix}1&1&0\\0&1&1\\1&0&0\end{pmatrix}$ and compute the boolean square $A\odot A$. Over $\mathbb{Z}$,
$$A\cdot A = \begin{pmatrix}1&2&1\\1&1&1\\1&1&0\end{pmatrix}.$$
Entry $(0,1) = 2$ because there are two witnesses: $k = 0$ ($A_{00}A_{01} = 1$) and $k = 1$ ($A_{01}A_{11} = 1$). Thresholding at $>0$ gives $\begin{pmatrix}1&1&1\\1&1&1\\1&1&0\end{pmatrix}$. Entry $(2,2) = 0$: row 2 of $A$ has a 1 only at $k = 0$, but $A_{02} = 0$. Every entry is at most $n = 3$, so arithmetic modulo $4$ would give the same answer.

**Example 2: a Four-Russians table, $b = 2$, $n = 4$.** Bits are written in column order $j = 0..3$. The rows of $B$ are $r_0 = 1001$, $r_1 = 0100$, $r_2 = 0011$, $r_3 = 1100$.

```text
block K1 = {0,1}: T1[00]=0000  T1[01]=r0=1001  T1[10]=r1=0100  T1[11]=r0|r1=1101
block K2 = {2,3}: T2[00]=0000  T2[01]=r2=0011  T2[10]=r3=1100  T2[11]=r2|r3=1111
row of A = (1,1,0,1):  mask on K1 = 11 -> 1101;   mask on K2 = (a2,a3)=(0,1) -> T2[10] = 1100
C row = 1101 | 1100 = 1101
```
(Masks are written most-significant bit first, and mask bit $t$ corresponds to row $k_0 + t$.) Direct check: $r_0 \lor r_1 \lor r_3 = 1001 \lor 0100 \lor 1100 = 1101$. ✓ The repo's `bool_matmul_four_russians` agrees with the naive product on this $4\times4$ example.

**Example 3: triangle.** Take the graph with edges $0\!-\!1$, $1\!-\!2$, $2\!-\!0$, $2\!-\!3$. Then $(A^2)_{01} = 1$ (witness 2) and $A_{01} = 1$, so the triangle is $\{0,1,2\}$, which is what `has_triangle` returns. Also $\operatorname{trace}(A^3) = 6$, so there is exactly one triangle.

## Complexity
* Strassen embedding: $O(n^{\lg 7}) \approx O(n^{2.81})$ arithmetic operations.
* Four-Russians packing: $O(n^3 / \lg n)$ bit-word operations (or $O(n^3 / (w \lg n))$ packed).

**Strassen.** The recurrence is $T(n) = 7T(n/2) + \Theta(n^2)$, which gives $\Theta(n^{\lg 7})$. Over $\mathbb{Z}_{n+1}$ each operation is on $O(\lg n)$-bit numbers.

**Four Russians.** A row OR costs $\lceil n/w\rceil$ word operations. Per block, building the table costs $2^b\cdot n/w$ and the lookups cost $n\cdot n/w$. Over $n/b$ blocks the total is
$$\frac{n}{b}\Big(2^b + n\Big)\frac{n}{w}.$$
With $b = \lg n$ (so $2^b = n$) this is $O\!\big(\frac{n^3}{w\lg n}\big)$. Without word packing ($w = 1$) it is $O(n^3/\lg n)$. The table uses $2^b\cdot n/w = O(n^2/w)$ space.

**Triangle detection:** $O(M(n)) + O(n^2)$.

## When to use it
Dense transitive closures, context-free grammar CYK recognition, and triangle / short-cycle detection in dense graphs.

**Transitive closure** by repeated squaring: $R = I \lor A$, then $R \leftarrow R\odot R$, repeated $\lceil\lg(n-1)\rceil$ times. After $t$ squarings, $R$ records every path of length at most $2^t$, so the cost is $O(M(n)\lg n)$. For sparse graphs, BFS or DFS from every vertex, $O(n(n+m))$, is usually better.

## In this implementation
`bool_matmul_strassen` pads to a power of two and delegates to [`strassen_pow2`](#/strassen), `bool_matmul_four_russians` builds Gray/LSB tables over 64-bit word slices, and `has_triangle` checks $A^2 \land A$.

Details from the Python mirror:
- The Strassen path uses plain Python integers (exact, no modulus) and falls back to the naive product for blocks of size at most 4.
- The Four-Russians block width is $\max(1, \min(8, \lfloor\lg n\rfloor))$, and each table entry is built from the entry with its lowest set bit removed.
- `has_triangle` returns a witness triple $(i, j, k)$, or `None`.

## Exam traps
- Strassen is **not** applied over $(\lor,\land)$ directly. You must embed into a ring.
- Use modulus $n+1$, not $n$: a witness count of $n$ must not wrap to 0.
- Four Russians saves a $\lg n$ factor (times the word size). It does not lower the exponent below 3.
- Triangle detection needs **both** $A_{ij}$ and $(A^2)_{ij}$. $A^2$ alone only finds paths of length 2.
- Over $\mathbb{Z}$, $\operatorname{trace}(A^3)/6$ counts triangles. Over booleans, $A^3$ loses the counts.

## Practice problems
1. Give a concrete reason Strassen's formulas fail over $(\{0,1\},\lor,\land)$.
   **Solution.** Strassen forms terms like $P_1 = A_{11}(B_{12} - B_{22})$ and later cancels them by subtraction. In the boolean semiring, $1 \lor y = 1$ for every $y$, so there is no $-1$: once a 1 has been ORed in, nothing can remove it. The identities Strassen relies on hold only in a ring.
2. Show by example why computing the integer product modulo $n$ (instead of $n+1$) can give a wrong boolean answer.
   **Solution.** Take $n = 2$, $A = \begin{pmatrix}1&1\\0&0\end{pmatrix}$, $B = \begin{pmatrix}1&0\\1&0\end{pmatrix}$. Then $C_{00} = 1\cdot1 + 1\cdot1 = 2 \equiv 0 \pmod 2$, which would read as false, but the true boolean value is 1. Modulo 3, $2 \ne 0$ and the answer is correct.
3. With $n = 2^{16}$ and $w = 64$, estimate the Four-Russians word operations with $b = 16$, and compare with the naive $n^3$ bit operations.
   **Solution.** $\frac{n}{b}(2^b + n)\frac{n}{w} = \frac{2^{16}}{16}\cdot2^{17}\cdot\frac{2^{16}}{2^6} = 2^{12}\cdot2^{17}\cdot2^{10} = 2^{39} \approx 5.5\times10^{11}$. The naive count is $n^3 = 2^{48}$, which is $2^9 = 512$ times more.
4. Count the triangles of the complete graph $K_4$ using $\operatorname{trace}(A^3)$.
   **Solution.** $A = J - I$, whose eigenvalues are $3, -1, -1, -1$. So $\operatorname{trace}(A^3) = 27 - 3 = 24$, and $24/6 = 4$ triangles, which is $\binom43$. ✓
5. How many boolean squarings compute the reflexive transitive closure of a 100-vertex graph, and why?
   **Solution.** A shortest path has at most 99 edges. After $t$ squarings of $I\lor A$ all paths of length at most $2^t$ are recorded, so we need $2^t \ge 99$, i.e. $t = 7$.
