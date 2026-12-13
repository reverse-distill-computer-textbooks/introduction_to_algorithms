# Linear-Time Suffix Array & Burrows-Wheeler Transform

## What it is
Two cornerstone linear-time string indexing and compression algorithms introduced in the 4th edition (extending [suffix arrays](#/suffix_array) from $O(n \lg^2 n)$ prefix doubling to $\Theta(n)$):
1. **DC3 / Skew Suffix Array (`dc3_suffix_array`)**: Kärkkäinen–Sanders divide-and-conquer construction sorting all suffixes in $\Theta(n)$ worst-case time on integer alphabets.
2. **Burrows–Wheeler Transform (`bwt_encode` & `bwt_decode`)**: An invertible permutation placing all cyclic predecessors of sorted suffixes together, boosting run-length and entropy compression while remaining exactly invertible in $\Theta(n)$ time via LF-mapping.

**Definitions.**
- Append a **sentinel** `$` that does not occur in $T$ and is smaller than every character; write $S = T\,\$$, of length $n + 1$. The sentinel makes all suffixes distinct and gives the transform a fixed starting point.
- **Integer alphabet:** characters are integers in $\{0, \dots, n^{O(1)}\}$, so a constant number of counting-sort passes sorts tuples of them in linear time. DC3's linear bound assumes this.
- **BWT:** sort the $n + 1$ cyclic rotations of $S$ (equivalently, since the sentinel is unique and smallest, sort its suffixes). The first column of this sorted matrix is $F$, the last column is $L = \text{BWT}(T)$. Row $r$ starts with suffix $SA[r]$, so $L[r] = S[SA[r] - 1]$, the character *preceding* that suffix (cyclically, `$` for the row of suffix 0).
- $C[c]$ = number of characters in $S$ smaller than $c$ (where the block of $c$ starts in $F$); $\text{Occ}(c, r)$ = number of occurrences of $c$ in $L[0..r-1]$.

## How it works
* **DC3 / Skew (`dc3_rec`)**:
  1. Partition positions modulo 3 into sample indices $S_{12} = \{i : i \bmod 3 \ne 0\}$ and non-sample $S_0 = \{i : i \bmod 3 = 0\}$.
  2. Radix-sort triples $(T[i], T[i+1], T[i+2])$ for $i \in S_{12}$ in $O(n)$ time; if duplicates occur, assign lexicographic rank names and recurse on the $2n/3$-length string of names.
  3. Induce $S_0$ order in one counting-sort pass by pairing $T[i]$ with the known rank of $i+1 \in S_{12}$.
  4. Merge sorted $S_{12}$ and $S_0$ in $O(n)$ comparisons using at most $1$–$2$ character reads and one rank lookup.
* **BWT encode & decode**: Compute the DC3 suffix array over `text + $`, emit each predecessor byte `text[sa[r] - 1]` plus the sentinel row, and invert in $O(n)$ via cumulative character offsets $C[c]$ and occurrence ranks (`LF(r) = C[L[r]] + rank(r)`).

```mermaid
flowchart LR
  S["Text T[0..n]"] -->|"i mod 3 != 0"| S12["Radix sort 3-tuples & recurse (2n/3)"]
  S12 -->|"induce i mod 3 == 0"| S0["Counting sort S_0"]
  S12 --> Merge["O(n) linear merge -> SA"]
  S0 --> Merge
```

### DC3 in more detail
```text
DC3(T)                                    // T padded with three 0s (0 < every real character)
  if |T| is tiny: sort directly
  S12 ← positions i with i mod 3 ≠ 0
  radix-sort S12 by the triple (T[i], T[i+1], T[i+2])     // 3 counting-sort passes
  name each triple by its rank among distinct triples
  if some names repeat
      R ← names of positions ≡ 1 (mod 3), then names of positions ≡ 2 (mod 3)
      recursively sort the suffixes of R      // |R| ≈ 2n/3
      read off the order of S12 from it
  rank[i] ← position of i in the sorted S12 (rank of anything beyond the end = 0)
  S0 ← positions ≡ 0, radix-sorted by (T[i], rank[i+1])  // one pass on T[i], stable on the
                                                         // S12 order, which already orders i+1
  MERGE the sorted S12 and S0, comparing i ∈ S0 with j ∈ S12 by
      j ≡ 1:  (T[i], rank[i+1])          vs (T[j], rank[j+1])
      j ≡ 2:  (T[i], T[i+1], rank[i+2])  vs (T[j], T[j+1], rank[j+2])
```
**Why the merge comparisons work.** For $j \equiv 1$: $i + 1 \equiv 1$ and $j + 1 \equiv 2$, both sample positions, so their ranks are known and comparable. For $j \equiv 2$: one character later, $i + 2 \equiv 2$ and $j + 2 \equiv 1$ are both sample positions. A suffix is determined by its first character(s) followed by the rest, so each comparison takes $O(1)$. This is the reason for "mod 3": with a mod-2 split, positions $i$ even and $j$ odd stay of opposite parity after any shift, so their remainders are never both in the sample.

**Why recursion sorts the sample suffixes.** Replacing each triple by its name preserves the order of triples, so comparing the name sequences starting at $i$ and $j$ compares the suffixes three characters at a time. Placing all positions $\equiv 1$ before all positions $\equiv 2$ in $R$ is harmless because the last triple of the first half contains padding zeros and so gets a name that occurs nowhere else; a comparison reaching it is decided there and never runs into the second half. The code adds a dummy triple when needed to guarantee this.

### Inverting the BWT: LF-mapping
**LF property.** The $k$-th occurrence of character $c$ in $L$ and the $k$-th occurrence of $c$ in $F$ are the same character of $S$. *Reason:* take two rows $r_1 < r_2$ with $L[r_1] = L[r_2] = c$, i.e. rotations $X_1 c$ and $X_2 c$ with $X_1 < X_2$. Rotating each right by one gives $c X_1$ and $c X_2$, which start with $c$ and are still in the order $c X_1 < c X_2$. So the relative order of the $c$'s is the same in both columns. Hence the row of the rotation that starts with $L[r]$ is
$$LF(r) = C[L[r]] + \text{Occ}(L[r], r).$$
Since $L[r]$ precedes $F[r]$ in $S$, walking $r \leftarrow LF(r)$ reads $S$ **backwards**.

```text
BWT-INVERT(L)                       // L includes the sentinel, length n+1
  compute C[c] and Occ(L[r], r) for every r in one pass   // Θ(n + |Σ|)
  r ← 0 ; out ← empty                // row 0 is the rotation "$T"
  while L[r] ≠ $
      append L[r] to out ; r ← C[L[r]] + Occ(L[r], r)
  return reverse(out)
```

## Worked example 1: DC3 on `banana`
$n = 6$. Sample positions $S_{12} = \{1, 2, 4, 5\}$ with triples (padding written `·`): 1 `ana`, 2 `nan`, 4 `na·`, 5 `a··`. Radix sort: `a··` (5) < `ana` (1) < `na·` (4) < `nan` (2). All names differ, so no recursion; $\text{rank}[5] = 1, \text{rank}[1] = 2, \text{rank}[4] = 3, \text{rank}[2] = 4$.

Non-sample $S_0 = \{0, 3\}$: keys $(T[0], \text{rank}[1]) = (\texttt{b}, 2)$ and $(T[3], \text{rank}[4]) = (\texttt{a}, 3)$, so the order is 3, 0.

Merge $[5, 1, 4, 2]$ with $[3, 0]$:
- 5 vs 3 ($5 \equiv 2$): (`a`, `·`, rank[7] = 0) vs (`a`, `n`, rank[5] = 1): 5 first.
- 1 vs 3 ($1 \equiv 1$): (`a`, rank[2] = 4) vs (`a`, rank[4] = 3): 3 first.
- 1 vs 0: (`a`, 4) vs (`b`, 2): 1 first.
- 4 vs 0: (`n`, rank[5] = 1) vs (`b`, rank[1] = 2): 0 first. Then append 4, 2.

$SA = [5, 3, 1, 0, 4, 2]$ — the order `a`, `ana`, `anana`, `banana`, `na`, `nana`, the same as prefix doubling (both checked by running the repo's code).

## Worked example 2: BWT of `banana` and its inverse
Sorted suffixes of `banana$` start at $6, 5, 3, 1, 0, 4, 2$, so $L$ = `annb$aa` and $F$ = `$aaabnn`. $C$: `$`→0, `a`→1, `b`→4, `n`→5. Decoding from row 0:

| $r$ | $L[r]$ | Occ$(L[r], r)$ | $LF(r)$ | output so far |
|---|---|---|---|---|
| 0 | a | 0 | 1 | a |
| 1 | n | 0 | 5 | an |
| 5 | a | 1 | 2 | ana |
| 2 | n | 1 | 6 | anan |
| 6 | a | 2 | 3 | anana |
| 3 | b | 0 | 4 | ananab |
| 4 | `$` | — | stop | |

Reversed: `banana`. The repo stores $L$ without the sentinel plus the sentinel's row: `bwt_encode(b"banana")` returns `(b"annbaa", 4)`.

**Counting with the BWT (FM-index backward search, companion material).** To count occurrences of `ana`, keep a row interval $[lo, hi)$ of rows whose rotation starts with the part of the pattern processed so far, reading the pattern right to left: start with all rows $[0, 7)$; for `a`: $[C[a] + \text{Occ}(a, 0),\ C[a] + \text{Occ}(a, 7)) = [1, 4)$; for `n`: $[5 + \text{Occ}(n, 1),\ 5 + \text{Occ}(n, 4)) = [5, 7)$; for `a`: $[1 + \text{Occ}(a, 5),\ 1 + \text{Occ}(a, 7)) = [2, 4)$. Two rows, so two occurrences (positions 3 and 1) — found in $O(m)$ steps given an Occ table.

## Complexity
* **DC3 suffix array**: $T(n) = T(\lceil 2n/3 \rceil) + \Theta(n) = \Theta(n)$ time and space.
* **BWT encode & decode**: $\Theta(n)$ time and $\Theta(n)$ space.

**Solving the recurrence.** Unrolling $T(n) \le T(2n/3) + cn$ gives $cn\,(1 + \tfrac23 + (\tfrac23)^2 + \cdots) \le cn \cdot \frac{1}{1 - 2/3} = 3cn$, so $T(n) = O(n)$; the top level alone is $\Omega(n)$. (It is case 3 of the [master theorem](#/master_theorem) with $a = 1$, $b = 3/2$.) Each level does a constant number of counting-sort passes over keys smaller than $n + |\Sigma|$, which is where the integer-alphabet assumption enters. BWT encoding is one suffix-array construction plus one pass; decoding is one pass to build $C$ and Occ ranks plus $n$ LF steps.

## When to use it
Use DC3 when building large full-text substring indices without $O(n \lg n)$ doubling overhead, and BWT as the reversible front-end for `bzip2`-style compressors and FM-indexes.

**Why BWT helps compression.** Rows that begin with the same context (say `he ` in English text) are adjacent after sorting, and the characters preceding a given context are highly predictable (often `t`), so $L$ contains long runs. A move-to-front plus run-length/entropy coder then compresses $L$ well ([move-to-front](#/move_to_front)). The BWT itself does not shrink anything — it is a permutation plus one index.

## In this implementation
`dc3_suffix_array` is verified against `suffix_array::suffix_array` across periodic strings, Fibonacci words, and 80 random inputs; `bwt_encode` / `bwt_decode` roundtrip arbitrary binary byte slices across lengths `0..120`. Details read from the Python code: bytes are shifted up by one (two for the BWT) so that 0 can serve as padding (and 1 as the sentinel), `_radix_pass` is one stable counting-sort pass, the sample string is formed as names of positions $\equiv 1$ followed by names of positions $\equiv 2$, and `bwt_decode` skips the sentinel row via the stored `sentinel_row` instead of storing a `$` byte. Only DC3 is implemented (no SA-IS).

## Exam traps
- Without a unique smallest sentinel, rotations can coincide and the BWT is not invertible (`abab` and `baba` have the same rotation multiset).
- $L[r]$ is the character **before** suffix $SA[r]$, not $T[SA[r]]$ (that is $F[r]$).
- LF uses the **rank of $L[r]$ among equal characters above row $r$**; using its overall position is wrong.
- Decoding produces the text **backwards**.
- DC3 recurses on about $2n/3$ characters, not $n/3$; the recursion is only needed when triple names repeat.
- "Linear time" for DC3 assumes an integer alphabet of polynomial size; for general comparison-based alphabets sorting the characters alone needs $\Omega(n \lg n)$.

## Practice problems
1. Compute the BWT of `cacao` and invert it with LF-mapping.
   **Solution.** Sorted suffixes of `cacao$` start at $5, 1, 3, 0, 2, 4$ (`$`, `acao$`, `ao$`, `cacao$`, `cao$`, `o$`), so $L$ = `occ$aa`. $C$: `$`→0, `a`→1, `c`→3, `o`→5. From row 0: o ($LF = 5$), a (Occ 1, $LF = 2$), c (Occ 1, $LF = 4$), a (Occ 0, $LF = 1$), c (Occ 0, $LF = 3$), then `$`. Output `oacac`, reversed `cacao`.
2. Solve $T(n) = T(2n/3) + n$ exactly enough to give the leading constant.
   **Solution.** $T(n) = n \sum_{i \ge 0} (2/3)^i \to 3n$, so $T(n) \approx 3n$: the whole recursion costs about three times the top level.
3. In the DC3 merge, why can a position $i \equiv 0$ be compared with $j \equiv 2$ after reading two characters, but not after one?
   **Solution.** After one character we would need ranks of $i + 1 \equiv 1$ (known) and $j + 1 \equiv 0$ (not a sample position, unknown). After two characters the positions are $i + 2 \equiv 2$ and $j + 2 \equiv 1$, both in the sample.
4. Count the occurrences of `ab` in `abaaba` with backward search, given $L$ = `abba$aa`.
   **Solution.** $C$: `$`→0, `a`→1, `b`→5. For `b`: $[5, 7)$. For `a`: $[1 + \text{Occ}(a, 5),\ 1 + \text{Occ}(a, 7)) = [1 + 2,\ 1 + 4) = [3, 5)$: two occurrences (positions 0 and 3), matching the [suffix array](#/suffix_array) search.
5. The BWT of $a^k b$ is computed. Describe $L$ and explain what it shows about runs.
   **Solution.** Sorted suffixes of $a^k b\$$: `$`, then $a^k b\$$ (whole text), $a^{k-1}b\$$, …, $ab\$$, then $b\$$. Preceding characters: `b` (before `$`), `$` (before the whole text), then $a$ for each of the $k-1$ shorter $a$-suffixes, then $a$ before $b\$$. So $L = b\,\$\,a^k$ (e.g. `aaaab` → `b$aaaa`): one long run, ideal for run-length coding.
