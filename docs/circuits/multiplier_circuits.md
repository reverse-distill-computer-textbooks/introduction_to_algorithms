# Array & Wallace-Tree Multipliers

## What it is
Multiplying two `n`-bit numbers produces `n` **partial products** `(a ∧ bᵢ) · 2ⁱ` that must be summed. How they are added determines the circuit's speed.

**Problem.** Input: $a = \sum_{j<n} a_j 2^j$ and $b = \sum_{i<n} b_i 2^i$. Output: the $2n$ bits of $p = a \cdot b$ (the product of two $n$-bit numbers is less than $2^{2n}$, so $2n$ bits always suffice). Since
$$a \cdot b = \sum_{i=0}^{n-1} b_i\, a\, 2^i = \sum_{i=0}^{n-1}\sum_{j=0}^{n-1} (a_j \wedge b_i)\, 2^{i+j},$$
the $n^2$ AND gates $a_j \wedge b_i$ (all at depth 1) produce every **partial-product bit**; bit $a_j b_i$ has weight $2^{i+j}$, i.e. lives in **column** $i+j$. Column $k$ holds $\min(k+1,\, 2n-1-k)$ bits, at most $n$ (the middle column). All the cleverness is in summing these bits.

## How it works
* **Array multiplier**: add the partial products one at a time with [ripple-carry adders](#/ripple_carry_adder) in a regular grid. Simple layout, but the longest path crosses the array: size `Θ(n²)`, depth `Θ(n)`.
* **Wallace-tree multiplier**: view the `n²` partial-product bits as columns by weight. Repeatedly apply **3:2 compressors** ([carry-save adders](#/carry_save_adder)) to groups of three bits in a column, sending the carries to the next column; the maximum column height shrinks by a factor ≈ `3/2` each level, so only `Θ(lg n)` levels reduce `n` rows to 2. A final fast adder ([carry-lookahead](#/carry_lookahead_adder)) produces the product. Size `Θ(n²)`, depth `Θ(lg n)`.

```mermaid
flowchart TB
  PP["n partial products (n rows)"] --> L1["CSA level 1: n → 2n/3 rows"]
  L1 --> L2["CSA level 2: → 4n/9 rows"]
  L2 --> Ld["… Θ(lg n) levels …"]
  Ld --> R2["2 rows"]
  R2 --> CLA["carry-lookahead adder"]
  CLA --> P["2n-bit product"]
```

```text
ARRAY-MULTIPLY(a, b, n)                   // as built in this repo
    acc[0..2n-1] = 0
    for i = 0 to n-1
        row = (a[0] AND b[i], ..., a[n-1] AND b[i])
        (acc[i..i+n-1], acc[i+n]) = RIPPLE-ADD(acc[i..i+n-1], row, 0)
    return acc

WALLACE-MULTIPLY(a, b, n)
    put a[j] AND b[i] into column i+j
    while some column has more than 2 bits
        in every column, in parallel: replace groups of 3 bits by a full adder
            (sum bit stays, carry bit goes to the next column), and pairs by
            half adders where needed
    ADD the two remaining rows with a carry-lookahead adder
```

## Worked example: 13 × 11
$a = 13 = 1101_2$, $b = 11 = 1011_2$. Partial products (rows for $b_0, b_1, b_2, b_3$):

```text
            1 1 0 1      b0 = 1 :  13
          1 1 0 1 .      b1 = 1 :  26
        0 0 0 0 . .      b2 = 0 :   0
      1 1 0 1 . . .      b3 = 1 : 104
```

**Wallace reduction by rows** (each CSA turns three rows into two, sum $s = x \oplus y \oplus z$, carry $t = 2\,\text{maj}(x,y,z)$):
* Level 1: CSA$(13, 26, 0)$: $s = 13 \oplus 26 = 23$, $t = 2(13 \wedge 26) = 2\cdot 8 = 16$. Check $23 + 16 = 39 = 13 + 26$. Rows left: $23, 16, 104$.
* Level 2: CSA$(23, 16, 104)$: $s = 23 \oplus 16 \oplus 104 = 111$; the only column with two or more 1s is the 16s column (23 and 16), so $t = 2\cdot16 = 32$. Rows left: $111, 32$.
* Final adder: $111 + 32 = 143 = 13 \times 11$. ✓

Two CSA levels, as predicted for $n = 4$ rows (heights $4 \to 3 \to 2$). The array multiplier instead performs the additions $0 + 13$, $13 + 26$, $39 + 0$, $39 + 104$ one after another.

## Analysis
**Array multiplier.** $n$ rows of $n$ ANDs plus an $n$-bit ripple adder of $5n$ gates: size exactly $6n^2$. The depth is $\Theta(n)$, not $\Theta(n^2)$: as in a chain of ripple adders ([ripple-carry adder](#/ripple_carry_adder), problem 3), row $i+1$ can start on its low bits while row $i$'s carry is still travelling up, so the carry chains run diagonally through the grid. The code measures depth $6n - 2$ (22, 46, 94, 190 for $n = 4, 8, 16, 32$). A common alternative layout chains carry-save adders down the rows and finishes with one ripple adder; it has the same $\Theta(n^2)$ size and $\Theta(n)$ depth.

**Wallace tree.** Each reduction level is one layer of full adders, depth 3 in this gate model. With height sequence $d_0 = 2$, $d_{j+1} = \lfloor 3d_j/2 \rfloor$ ($2, 3, 4, 6, 9, 13, 19, 28, 42, 63, \dots$), reducing maximum height $n$ to 2 takes $L(n) = \min\{j : d_j \ge n\}$ levels: 2, 4, 6, 8, 10 for $n = 4, 8, 16, 32, 64$, i.e. $L(n) = \Theta(\log_{3/2} n)$. The final adder on $2n$ bits adds $\Theta(\lg n)$. Total depth $3L(n) + O(\lg n) = \Theta(\lg n)$. Size: $n^2$ ANDs; every full adder removes one bit from the board (3 in, 2 out) and every half adder removes none but moves a bit left, so about $n^2$ adders; plus the final adder. Total $\Theta(n^2)$.

| $n$ | array size / depth | Wallace size / depth (this repo) |
|---|---|---|
| 4 | 96 / 22 | 111 / 12 |
| 8 | 384 / 46 | 447 / 21 |
| 16 | 1536 / 94 | 1743 / 29 |
| 32 | 6144 / 190 | 6735 / 36 |
| 64 | 24576 / 382 | 26127 / 42 |

**Lower bound.** Product bit $p_{n-1}$ depends on all $2n$ input bits, so any fan-in-2 multiplier has depth $\ge \lceil \lg 2n \rceil$ ([lower bounds](#/combinational_circuits)): the Wallace tree is optimal up to a constant factor. Its size is not: circuits based on divide-and-conquer multiplication ([Karatsuba](#/karatsuba), FFT-based methods) use asymptotically fewer than $n^2$ gates, but they are rarely worth it at hardware word sizes.

## Complexity
| | Array | Wallace tree |
|---|---|---|
| Size | Θ(n²) | Θ(n²) |
| Depth | Θ(n) | Θ(lg n) |

## When to use it
Wallace/Dadda trees are the standard in high-speed integer and floating-point multipliers; array multipliers are favoured when regular layout matters. Booth recoding halves the number of partial products.

## In this implementation
Both designs are generated as gate-level `Circuit`s and verified exhaustively on random operands up to 8 bits; the demo tabulates size and depth, and a test asserts that for `n = 32` the Wallace depth is less than half the array depth.

Details checked in the code: `array_multiplier(n)` adds row $i$ into accumulator positions $i..i+n-1$ with an $n$-bit ripple adder and stores its carry-out at position $i+n$. `wallace_multiplier(n)` works column by column with the **Dadda** schedule — target heights $\dots, 9, 6, 4, 3, 2$ from the sequence above — using full adders, and half adders only when a column must shrink by exactly one; it then adds the two remaining rows with a Kogge–Stone [lookahead adder](#/carry_lookahead_adder) and keeps the low $2n$ bits. The test multiplies 30 random operand pairs for every width $n = 1..8$.

## Exam traps
* The Wallace tree does **not** reduce size — both designs are $\Theta(n^2)$; it reduces depth.
* Tree levels grow like $\log_{3/2} n$, not $\log_2 n$, because a CSA maps 3 rows to 2.
* The final two rows still need a carry-propagating adder; using ripple-carry there would make the whole multiplier $\Theta(n)$ deep.
* The array multiplier's depth is $\Theta(n)$, not $\Theta(n^2)$: carry chains overlap diagonally.
* A product of two $n$-bit numbers needs $2n$ bits; truncating to $n$ bits computes $ab \bmod 2^n$.

## Practice problems
**1.** How many CSA levels does a Wallace/Dadda tree need for $n = 24$ partial products, and for $n = 53$ (the significand width of IEEE double precision)?

**Solution.** Heights $\dots, 13, 19, 28, 42, 63$ are $d_5, d_6, d_7, d_8, d_9$. $19 < 24 \le 28 = d_7$: 7 levels. $42 < 53 \le 63 = d_9$: 9 levels.

**2.** Reduce the four rows $9, 5, 12, 6$ to two rows with CSAs and finish the sum.

**Solution.** Level 1: CSA$(9,5,12)$: $s = 9 \oplus 5 \oplus 12 = 0$; maj: bit 0 (9, 5) = 1, bit 2 (5, 12) = 1, bit 3 (9, 12) = 1, so maj $= 13$ and $t = 26$. Check $0 + 26 = 26 = 9+5+12$. Rows: $0, 26, 6$. Level 2: CSA$(0, 26, 6)$: $s = 26 \oplus 6 = 28$, $t = 2(26 \wedge 6) = 2\cdot 2 = 4$. Final: $28 + 4 = 32 = 9+5+12+6$. ✓

**3.** Why can't any multiplier circuit with fan-in-2 gates have constant depth?

**Solution.** Product bit $p_{n-1}$ (column $n-1$, which contains $a_j b_{n-1-j}$ for every $j$) depends on every input bit: with $b = 2^{n-1-j}$ the product is $a \cdot 2^{n-1-j}$, whose bit $n-1$ is exactly $a_j$; symmetrically, with $a = 2^{n-1-i}$ bit $n-1$ equals $b_i$. An output depending on $2n$ inputs needs depth at least $\lceil \lg 2n \rceil$.
