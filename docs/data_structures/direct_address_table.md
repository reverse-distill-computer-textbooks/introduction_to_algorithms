# Direct-Address Tables & Bit Vectors

## What it is
When keys are drawn from a small universe `U = {0, 1, …, m−1}` (and are distinct) we can store the dynamic set in an array `T[0..m−1]` with the key itself as the index. This is a **direct-address table**; it is the starting point from which [hash tables](#/chained_hash_table) are derived.

Each **slot** $T[k]$ either points to the element with key $k$ or holds NIL. Satellite data can live in a separate object pointed to by the slot, or directly in the slot (then we need some way, e.g. a flag, to mark a slot as empty).

**Learning outcomes.**
- Implement the three dictionary operations in $\Theta(1)$ worst-case time and state the space cost.
- Pack a key set into a bit vector and compute word and bit positions.
- Analyse MINIMUM/MAXIMUM/SUCCESSOR on a bit vector.
- Explain when direct addressing is the right choice and why hashing is needed otherwise.

## How it works
* `SEARCH(T, k)` returns `T[k]`; `INSERT(T, x)` sets `T[x.key] = x`; `DELETE(T, x)` sets `T[x.key] = NIL`.
* Exercise 11.1-2 shrinks the satellite-less version to a **bit vector** of `m` bits: bit `k` is 1 iff `k` is in the set. Maximum is found by scanning words from the top.

```mermaid
flowchart LR
  subgraph T["T[0..9]"]
    t3["3 → record"]
    t7["7 → record"]
    t0["others: NIL"]
  end
  K["key k"] -->|"index"| T
```

### Bit-vector arithmetic
With $w$-bit machine words (here $w = 64$), key $k$ lives in word $\lfloor k / w \rfloor$ = `k >> 6` at bit position $k \bmod w$ = `k & 63`.
```text
INSERT(k):   W[k >> 6] |=  (1 << (k & 63))
DELETE(k):   W[k >> 6] &= ~(1 << (k & 63))
MEMBER(k):  (W[k >> 6] >> (k & 63)) & 1
MAXIMUM:    scan words from the highest index down; in the first non-zero word
            return 64·index + (position of its highest 1-bit)
```
The three dictionary operations are $\Theta(1)$. MINIMUM, MAXIMUM, SUCCESSOR and PREDECESSOR scan words, costing $O(m/w)$ in the worst case (assuming the position of the highest/lowest set bit of a word can be found in $O(1)$, e.g. with a count-leading-zeros instruction; otherwise add a factor $w$ or $\lg w$).

## Worked example
Universe $m = 192$ (three 64-bit words), set $S = \{3, 64, 70, 130\}$:
```text
key   word = k >> 6   bit = k & 63
  3        0              3
 64        1              0
 70        1              6
130        2              2

W[0] = 2^3            = 8
W[1] = 2^0 + 2^6      = 65
W[2] = 2^2            = 4
```
- MEMBER(70): word 1, bit 6: $(65 \gg 6)\ \&\ 1 = 1$ ✓. MEMBER(71): $(65 \gg 7)\ \&\ 1 = 0$.
- MAXIMUM: $W[2] = 4 \ne 0$, highest bit 2, answer $128 + 2 = 130$.
- DELETE(64): $W[1] = 65\ \&\ \sim 1 = 64$; now MINIMUM is still 3 (word 0, bit 3).
- Space: 192 bits = 24 bytes, versus 192 pointers (1536 bytes on a 64-bit machine) for a table of pointers.

## Complexity
All dictionary operations are Θ(1) worst case. Space is Θ(|U|) — impractical if the universe is large (e.g. all 64-bit integers).

| operation | pointer table | bit vector |
|---|---|---|
| SEARCH / INSERT / DELETE | $\Theta(1)$ | $\Theta(1)$ |
| MINIMUM / MAXIMUM / SUCCESSOR | $O(m)$ | $O(m/w)$ |
| space | $m$ pointers + elements | $m$ bits |
| initialisation | $\Theta(m)$ to fill with NIL | $\Theta(m/w)$ |

Space is wasted when $n \ll m$: a set of 1 000 student IDs out of a universe of $10^9$ would need a billion slots. That is exactly the situation hashing solves, with $\Theta(n)$ space and $O(1)$ *expected* time.

## When to use it
Small bounded universes: byte values, ASCII characters, small IDs, bitmap indexes, presence flags. For sparse universes use [hashing](#/hash_functions); for ordered successor queries on integer universes see [van Emde Boas trees](#/van_emde_boas_tree).

Direct addressing also appears inside other algorithms: [counting sort](#/counting_sort) is a direct-address table of counters; the "summary" bits of a [proto-vEB](#/proto_veb_tree) structure are a bit vector over clusters; graph algorithms keep `visited[v]` arrays indexed by vertex number.

## In this implementation
`DirectAddressTable<V>` stores `Option<V>` per slot; `BitVectorSet` packs 64 keys per word and is checked against `BTreeSet` under random operations.

## Exam traps
- **Keys must be distinct** (or each slot must hold a list) — direct addressing has no collision handling.
- **$\Theta(1)$ is worst case here**, not expected; hashing gives only expected $O(1)$.
- **Initialisation costs $\Theta(m)$**, which can dominate if only a few operations are performed.
- **Word/bit index:** word $= \lfloor k/w \rfloor$, bit $= k \bmod w$ — swapping them is a classic bug.
- **Ordered queries are not $O(1)$** on a bit vector; they scan.

## Practice problems
1. With 32-bit words, in which word and bit is key 100 stored? Which keys does a word value $W[3] = 2^{31} + 5$ represent?

   **Solution.** $100 = 3\cdot 32 + 4$: word 3, bit 4. $W[3] = 2^{31} + 2^2 + 2^0$ represents keys $96 + 31 = 127$, $96 + 2 = 98$ and $96 + 0 = 96$.

2. A table of pointers over $U = \{0, \dots, 2^{20}-1\}$ uses 8-byte pointers. How much memory does it need, and how much does a bit vector need?

   **Solution.** $2^{20} \cdot 8$ bytes = 8 MiB for pointers; $2^{20}$ bits $= 2^{17}$ bytes = 128 KiB for the bit vector.

3. Give an algorithm for SUCCESSOR($k$) on a bit vector and its worst-case cost.

   **Solution.** Mask word $i = k \gg 6$ to keep bits above position $k \bmod 64$: `x = W[i] & ~((2 << (k & 63)) − 1)` (bits $\le k \bmod 64$ cleared). If $x \ne 0$ return $64i$ + lowest set bit of $x$; otherwise scan $W[i+1], W[i+2], \dots$ for the first non-zero word and return its lowest set bit. Worst case $O(m/w)$ words.

4. You must store records for employees whose IDs are 6-digit numbers (000000–999999); 2 000 employees exist. Direct addressing or hashing?

   **Solution.** Direct addressing needs $10^6$ slots for 2 000 records — 500 slots per record. With 8-byte pointers that is 8 MB, which may be acceptable on a server and gives worst-case $O(1)$; on a memory-constrained device a hash table with $m \approx 2000$–$4000$ slots uses about 250× less space at the price of expected (not worst-case) $O(1)$.

5. Show how to represent a set of $n$ distinct keys from $\{0,\dots,m-1\}$ with satellite data when slots can hold the satellite data directly, and explain how to mark empty slots.

   **Solution.** Store each element's data in $T[k]$ itself and reserve either a separate bit array `used[k]` or a special value that no real record can take (e.g. key field $= -1$). SEARCH checks the flag before returning the slot. This saves one pointer and one indirection per element but needs every slot to be large enough for a whole record.
