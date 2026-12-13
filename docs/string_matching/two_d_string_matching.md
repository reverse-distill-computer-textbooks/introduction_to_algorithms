# Two-Dimensional Pattern Matching (Rabin-Karp)

## What it is
Given an `n × n` array of characters (an image, a game board, a map) and an `m × m` pattern array, find every position at which the pattern occurs as a contiguous block. Exercise 32.2-3 extends the [Rabin–Karp](#/rabin_karp) rolling hash to two dimensions.

**Precise statement.** Text $A[0..n_1-1][0..n_2-1]$, pattern $B[0..m-1][0..m-1]$ (0-based, like the code). The pattern occurs at $(r, c)$, with $0 \le r \le n_1 - m$ and $0 \le c \le n_2 - m$, if $A[r+i][c+j] = B[i][j]$ for all $0 \le i, j < m$. There are $(n_1 - m + 1)(n_2 - m + 1)$ candidate positions, and checking one directly costs up to $m^2$ comparisons, so the naive method is $O(n_1 n_2 m^2)$ — $O(n^2 m^2)$ for a square text.

## How it works
1. **Rows first.** For every row of the text compute the hash of every window of `m` consecutive characters with the usual rolling update `h' = d·(h − t·d^{m−1}) + t_new (mod q)`. This is `O(n²)` total. The pattern's own rows are hashed the same way.
2. **Columns next.** The `m` row-window hashes stacked in a column of the text form a sequence of `m` numbers; treat it as the digits of an `m`-digit number in base `D = d^m` (not base `d` — see *Choosing the column base* below) and slide it down each column with the same rolling update — `O(1)` per position.
3. A position is a candidate if its combined hash equals the pattern's; **verify** the candidate character by character (needed for correctness because hashes can collide).

```mermaid
flowchart TB
  T["text rows"] -->|"rolling hash along each row"| H["window hash h[r][c]"]
  H -->|"rolling hash down each column"| C["block hash H[r][c]"]
  C --> V{"= pattern hash?"} -- yes --> X["verify m² characters"]
```

**Choosing the column base.** A row-window value is an $m$-digit base-$d$ number, i.e. a "digit" in base $D = d^m$. Combining the $m$ row values of a block in base $D$ reads the whole block row by row as one $m^2$-digit base-$d$ number, which is injective (before reducing mod $q$). If the columns are combined in base $d$ itself, the block value becomes $\sum_{i,j} B[i][j]\, d^{(m-1-i) + (m-1-j)}$: two cells on the same anti-diagonal ($i + j$ equal) get the same weight, so for instance a block and its transpose always have equal hashes, whatever $d$ and $q$ are. Use $D = d^m \bmod q$, or an independent random base, for the second direction.

### Pseudocode
```text
RK-2D(A, B, d, q)                       // A is n1 × n2, B is m × m
  D ← d^m mod q                          // base for combining row values
  for each text row r:                   // step 1, O(n1 · n2)
      R[r][c] ← value of A[r][c..c+m−1] mod q, for all c, by rolling in base d
  pb ← (value of B, rows combined in base D) mod q
  for c ← 0 to n2 − m                    // step 2, O(n1) per column
      H ← (R[0][c]·D^(m−1) + … + R[m−1][c]) mod q     // Horner in base D
      for r ← 0 to n1 − m
          if r > 0
              H ← (D·(H − R[r−1][c]·D^(m−1)) + R[r+m−1][c]) mod q
          if H = pb and block at (r, c) equals B     // verify m² characters
              report (r, c)
```

## Worked example
Binary text ($n_1 = 4$, $n_2 = 5$) and pattern ($m = 2$), $d = 2$:
```text
A = 1 0 1 1 0        B = 1 0
    0 1 1 0 1            0 1
    1 1 0 1 1
    1 0 1 1 0
```
**Step 1 (row windows, base 2).** Each 2-character window is a number 0–3:
```text
row 0: 10 01 11 10  ->  2 1 3 2
row 1: 01 11 10 01  ->  1 3 2 1
row 2: 11 10 01 11  ->  3 2 1 3
row 3: 10 01 11 10  ->  2 1 3 2
```
Pattern rows: `10` = 2, `01` = 1, so $p_B = 2 \cdot 4 + 1 = 9$ (base $D = 2^2 = 4$).

**Step 2 (columns, base 4).** Column 0 starts with $H = 2 \cdot 4 + 1 = 9$; rolling down: $H = 4(9 - 2 \cdot 4) + 3 = 7$, then $4(7 - 1 \cdot 4) + 2 = 14$. All block values:

| | $c = 0$ | $c = 1$ | $c = 2$ | $c = 3$ |
|---|---|---|---|---|
| $r = 0$ | **9** | 7 | 14 | **9** |
| $r = 1$ | 7 | 14 | **9** | 7 |
| $r = 2$ | 14 | **9** | 7 | 14 |

Value 9 appears at $(0,0), (0,3), (1,2), (2,1)$ and every one verifies: four occurrences. (The repo's `match_2d` returns exactly these.)

**With a modulus.** Reduce mod $q = 5$: values 9, 7, 14 become 4, 2, 4 and $p_B \equiv 4$. Now the four positions holding 14 — $(0,2), (1,1), (2,0), (2,3)$ — are hits too, and verification rejects them as **spurious**. This is why the check in the last step cannot be skipped and why $q$ must be large.

## Correctness
**No occurrence is missed:** the block hash is computed by a fixed function of the block's characters (the rolling updates keep the invariant "H equals the Horner value of the current block mod $q$", exactly as in the 1-D case), so an occurrence has $H \equiv p_B$ and is then verified. **Nothing false is reported:** every report passes the explicit $m^2$-character check. The hash only decides which positions are worth checking.

## Complexity
`O(n² + m²)` expected time with a good modulus; each false positive costs `O(m²)` for verification, and a match costs `O(m²)`, so `O(n² + k·m²)` for `k` matches.

In detail, for an $n_1 \times n_2$ text: step 1 is $O(n_1 n_2)$ (one $O(m)$ start plus $O(1)$ per roll in each row), the pattern hash is $O(m^2)$, step 2 is $O(n_1 n_2)$, and verification costs $m^2$ per hit. With $k$ true occurrences and spurious hits occurring with probability about $1/q$ per position (random-hash heuristic, and only with a sound column base as above), the expected total is $O(n_1 n_2 + m^2 + (k + n_1 n_2/q)\,m^2)$, i.e. $O(n_1 n_2 + k m^2)$ once $q \ge m^2$. Worst case (every position a hit) is $O(n_1 n_2 m^2)$, no better than naive. Space: $O(n_1 n_2)$ for all row hashes; processing one column at a time with only the current $m$ rows of hashes reduces this to $O(m \cdot n_2)$.

## When to use it
Template matching in images and maps, finding sub-boards in games, and the same rolling-hash idea in plagiarism detection and rsync-style block matching (see also [multi-pattern matching](#/rabin_karp)).

## In this implementation
Modulus `10⁹ + 7` and base 257. Tests compare with the naive `O(n²m²)` search on 300 random small instances over 2–3 letter alphabets and with a planted random pattern in a 40×40 array. `match_2d(text, pattern)` accepts a rectangular text (list of equal-length byte rows) and a square pattern and returns sorted 0-based `(row, col)` positions. Note that it combines the row hashes with the **same** base 257 down the columns, so its block hash is the anti-diagonal form described above: a block and its transpose always collide (checked: the 2×2 blocks `ab/cd` and `ac/bd` get the same hash). Results stay correct because every hit is verified, but texts containing many such rearrangements of the pattern cause extra verification work.

## Exam traps
- Hashing rows and then columns is two nested 1-D Rabin–Karps; the second direction treats each row-window hash as one digit, so its base must be at least the range of those digits ($d^m$) or be chosen independently — base $d$ again loses information.
- Verification costs $m^2$, not $m$.
- The candidate count is $(n_1 - m + 1)(n_2 - m + 1)$, not $n_1 n_2$.
- Expected linear time needs a large modulus and few true occurrences; the worst case is still $O(n_1 n_2 m^2)$.

## Practice problems
1. In the worked example, compute the block value at $(1, 0)$ directly from the definition and compare with the rolled value.
   **Solution.** The block is rows `01` / `11`, read row by row as the binary number $0111_2 = 7$. The rolled value was $4(9 - 2 \cdot 4) + 3 = 7$. ✓
2. Show that combining columns in base $d$ makes the $2 \times 2$ blocks `ab/cd` and `ac/bd` collide for every base $d$ and modulus $q$.
   **Solution.** Write the four characters as numbers $a, b, c, e$ (to keep $d$ for the base). The first block's rows have values $ad + b$ and $cd + e$; combined in base $d$: $(ad + b)d + (cd + e) = ad^2 + (b + c)d + e$. For the second block: $(ad + c)d + (bd + e) = ad^2 + (b + c)d + e$. Equal as polynomials, hence equal mod any $q$.
3. A $1000 \times 1000$ image is searched for a $20 \times 20$ template that occurs 5 times, with $q \approx 10^9$ and a sound column base. Estimate the work.
   **Solution.** Rolling: about $2 \cdot 10^6$ steps. Expected spurious hits $\approx 981^2/10^9 \approx 0.001$. Verification: $5 \cdot 400 = 2000$ comparisons. Total about $2 \cdot 10^6$ — linear in the image size.
4. How would you adapt the algorithm to an $m_1 \times m_2$ (non-square) pattern?
   **Solution.** Hash row windows of width $m_2$ (base $d$, $h = d^{m_2 - 1}$), then combine $m_1$ consecutive row values down each column in base $D = d^{m_2}$ (leading weight $D^{m_1 - 1}$). Candidates: $(n_1 - m_1 + 1)(n_2 - m_2 + 1)$; verification $m_1 m_2$ per hit. Everything else is unchanged.
5. Give an input on which RK-2D takes $\Theta(n^2 m^2)$ time even with a perfect hash.
   **Solution.** All-`a` text and all-`a` pattern: every one of the $(n - m + 1)^2$ positions is a true occurrence and costs $m^2$ to verify. With $m = n/2$ that is $\Theta(n^4)$, i.e. $\Theta(n^2 m^2)$. Output size forces this unless occurrences are reported without verification.
