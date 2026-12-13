# Amortized Analysis: Dynamic Tables

## What it is
A **dynamic table** (like C++ `std::vector` or Java `ArrayList`) grows when it is full and shrinks when it becomes sparse, so its memory use stays proportional to the number of stored items while insertions and deletions remain cheap *on average*. Section 17.4 analyses the strategy with the potential method.

**Model.** A table $T$ has a capacity $size(T)$ and holds $num(T)$ items; its **load factor** is $\alpha(T) = num(T)/size(T)$ (define $\alpha = 1$ for the empty table of size 0). Inserting or deleting one item costs 1; when the table is reallocated, every item moved costs 1. We want the total cost of any sequence of $n$ TABLE-INSERT/TABLE-DELETE operations, starting from an empty table, to be $O(n)$, while keeping $\alpha$ bounded below by a constant.

## How it works
* **Expansion:** `TABLE-INSERT` into a full table allocates a table twice as large, copies the `num` items (cost `num`) and inserts the new item.
* **Contraction:** `TABLE-DELETE` halves the table when the load factor `α = num/size` would drop **below ¼** (not below ½ — contracting at ½ would let alternating insert/delete thrash with Θ(n) cost each time).
* **Potential:** `Φ(T) = 2·num − size` if `α ≥ ½`, and `size/2 − num` if `α < ½`. It is 0 right after a resize, so a costly resize is paid for by earlier cheap operations.

Result: every operation has amortized cost at most **3** (insert: actual 1 plus ΔΦ ≤ 2; resize: actual `num+1` offset by ΔΦ = `−num + 2`).

```mermaid
flowchart LR
  A["size 4, num 4"] -->|"insert → full: copy 4"| B["size 8, num 5"]
  B --> C["…"] --> D["size 8, num 2 (α=¼)"]
  D -->|"delete → α<¼: copy 1"| E["size 4, num 1"]
```

### Pseudocode
```text
TABLE-INSERT(T, x)
  if T.size == 0
      allocate T.table with 1 slot;  T.size = 1
  if T.num == T.size                         // full: expand
      allocate new-table with 2·T.size slots
      copy all T.num items into new-table    // cost T.num
      free T.table;  T.table = new-table;  T.size = 2·T.size
  store x in T.table;  T.num = T.num + 1     // cost 1

TABLE-DELETE(T)                               // remove one item
  remove an item;  T.num = T.num - 1          // cost 1
  if T.size > 1 and T.num < T.size / 4        // too sparse: contract
      allocate new-table with T.size / 2 slots
      copy the T.num items                    // cost T.num
      T.table = new-table;  T.size = T.size / 2
```
After any resize $\alpha = \tfrac12$ (expansion: $(s+1)/2s$, just over ½; contraction: just under ½), and between resizes $\tfrac14 \le \alpha \le 1$.

## Analysis
**Insertions only — aggregate method.** Insert $i$ costs $i$ if $i - 1$ is a power of 2 (it copies $i-1$ items and inserts one) and 1 otherwise. So
$$\sum_{i=1}^{n} c_i \le n + \sum_{j=0}^{\lfloor \lg n \rfloor} 2^j < n + 2n = 3n.$$

**Insertions only — accounting method.** Charge 3 per insert: 1 pays for inserting the item, 1 is stored on the item to pay for moving it at the next expansion, and 1 is stored on an *old* item (one that was already moved at the previous expansion and has no credit left). Right after an expansion to size $2s$ there are $s$ items without credit; the next $s$ inserts deposit credits for themselves and for those $s$ items, so when the table is full again every item has 1 credit to pay for its move.

**Insertions only — potential method.** $\Phi = 2\,num - size$. It is 0 after an expansion (or $\ge 0$ in general since $num \ge size/2$) and equals $num$ when the table is full. A cheap insert: $\hat c = 1 + 2 = 3$. An expanding insert with $num = size = s$ before: actual $s + 1$, $\Phi$ goes from $s$ to $2(s+1) - 2s = 2$, so $\hat c = (s+1) + (2 - s) = 3$.

**With contraction — the full potential.** $\Phi(T) = 2\,num - size$ if $\alpha \ge \tfrac12$, and $size/2 - num$ if $\alpha < \tfrac12$. Always $\Phi \ge 0$ and $\Phi(T_0) = 0$, so amortized costs bound actual costs. Case analysis ($num$, $size$ before the operation):

| operation | case | amortized cost |
|---|---|---|
| insert | $\alpha \ge \frac12$, no expansion | $1 + 2 = 3$ |
| insert | expansion | $(num+1) + (2 - num) = 3$ |
| insert | $\alpha < \frac12$ before and after | $1 + (-1) = 0$ |
| insert | $\alpha < \frac12$ before, $\ge \frac12$ after | $3 + 3\,num - \frac32 size < 3$ |
| delete | $\alpha < \frac12$, no contraction | $1 + 1 = 2$ |
| delete | contraction ($num = size/4$ before) | $num + (1 - num) = 1$ |
| delete | $\alpha \ge \frac12$ before and after | $1 - 2 = -1$ |
| delete | $\alpha \ge \frac12$ before, $< \frac12$ after | $2 + \frac32 size - 3\,num \le 2$ |

For the contraction row: before, $\Phi = size/2 - num = num$ (because $size = 4\,num$); the actual cost is $1 + (num - 1) = num$; after, the table has $num - 1$ items in $size/2 = 2\,num$ slots, so $\Phi = num - (num - 1) = 1$. Every operation has amortized cost at most 3, so any $n$ operations cost at most $3n$.

**Why ¼ and not ½.** If the table contracted as soon as $\alpha < \tfrac12$, take $n = $ a power of 2 items in a full table: insert (expand to $2n$, cost $n+1$), delete twice (drop below ½, contract, cost about $n$), insert twice (full again, expand) … each round of a constant number of operations costs Θ(n). The gap between "expand at 1" and "contract at ¼" guarantees $\Theta(size)$ cheap operations between two resizes.

## Worked example
Nine inserts then seven deletes, using the implementation's cost model (first insert allocates a 1-slot table):

| op | num | size | actual | Φ after | amortized |
|---|---|---|---|---|---|
| I1 | 1 | 1 | 1 | 1 | 2 |
| I2 | 2 | 2 | 2 (copy 1) | 2 | 3 |
| I3 | 3 | 4 | 3 (copy 2) | 2 | 3 |
| I4 | 4 | 4 | 1 | 4 | 3 |
| I5 | 5 | 8 | 5 (copy 4) | 2 | 3 |
| I6–I8 | 6–8 | 8 | 1 each | 4, 6, 8 | 3 each |
| I9 | 9 | 16 | 9 (copy 8) | 2 | 3 |
| D1 | 8 | 16 | 1 | 0 | −1 |
| D2–D5 | 7–4 | 16 | 1 each | 1, 2, 3, 4 | 2 each |
| D6 | 3 | 8 | 4 (copy 3) | 1 | 1 |
| D7 | 2 | 8 | 1 | 2 | 2 |

Total actual cost 34, total amortized $2 + 3\cdot8 - 1 + 2\cdot4 + 1 + 2 = 36 = 34 + \Phi_{final}$ with $\Phi_{final} = 2$. The load factor never left $[\tfrac14, 1]$.

## Complexity
Amortized Θ(1) per insert/delete; a single operation can cost Θ(n) while resizing. Space ≤ 4× the number of items.

## When to use it
Every growable array, hash-table resizing ([chained](#/chained_hash_table), [open addressing](#/open_addressing)), string builders and I/O buffers. Growth factors other than 2 (e.g. 1.5) trade copying cost against slack space.

## In this implementation
`DynamicTable` counts every copy/insert/delete as cost units, exposes the potential `Φ`, and the tests verify `total_cost ≤ 3 × operations` for sequences of inserts and random mixed operations, along with the load-factor invariant `¼ ≤ α ≤ 1`.

In the Python mirror the capacity is tracked in `_size` on top of a Python list; `delete()` pops the last item and contracts when `4·num < size`; `potential()` uses $\alpha = 1$ for the empty table, so $\Phi = 0$ there.

## Exam traps
* The constant 3 in the accounting method is not arbitrary: one credit for the insert, one for moving the new item later, one for moving an old item. Explain all three.
* Growing by a **constant** amount $c$ (not a factor) costs Θ(n²/c) in total — Θ(n) amortized per insert. For $c = 10$, 1000 inserts already cost 50 500 units.
* Contracting at ½ instead of ¼ breaks the bound (thrashing). Contracting at ¼ *to half the size* is what restores $\alpha = \tfrac12$.
* The potential must be non-negative and start at 0; $2\,num - size$ alone goes negative after deletions, which is why the piecewise $\Phi$ is needed.
* Amortized bounds do not limit a single operation: real-time systems may still see a Θ(n) pause.

## Practice problems
1. Starting from an empty table (1 slot at the first insert, doubling when full), what is the total cost of 16 inserts? Of 17?
   **Solution.** 16 inserts: 16 unit inserts + copies at inserts 2, 3, 5, 9 of 1 + 2 + 4 + 8 = 15 items: total 31. The 17th insert finds the 16-slot table full and copies 16 more: $31 + 17 = 48$.
2. Compute $\Phi$ for a table with $num = 6$, $size = 16$, and for $num = 12$, $size = 16$.
   **Solution.** $6/16 < \tfrac12$, so $\Phi = 8 - 6 = 2$. $12/16 \ge \tfrac12$, so $\Phi = 24 - 16 = 8$.
3. Suppose the table grows by a factor $c > 1$ when full (ignore rounding). Using $\Phi = \frac{c}{c-1}\,(num - size/c)$, show the amortized insert cost is at most $1 + \frac{c}{c-1}$.
   **Solution.** A cheap insert raises $num$ by 1: $\hat c = 1 + \frac{c}{c-1}$. An expansion with $num = size = s$: actual $s + 1$; before, $\Phi = \frac{c}{c-1}(s - s/c) = s$; after, $num = s+1$ and $size = cs$, so $\Phi = \frac{c}{c-1}(s+1-s) = \frac{c}{c-1}$. Hence $\hat c = (s+1) + \frac{c}{c-1} - s = 1 + \frac{c}{c-1}$. For $c = 2$ this is 3; for $c = 1.5$ it is 4 — less copying slack, more copying.
4. Show that growing by a fixed amount $c$ makes $n$ inserts cost Θ(n²/c).
   **Solution.** Expansions happen at sizes $c, 2c, 3c, \dots$, copying $c, 2c, \dots$ items, i.e. $c \sum_{j=1}^{\lfloor n/c \rfloor} j \approx n^2/(2c)$ copies, plus $n$ inserts: Θ(n²/c).
5. A full table has $num = size = 8$. Repeat the cycle insert, delete, delete, insert. What does one cycle cost if the table contracts as soon as $\alpha < \tfrac12$, and what does it cost under the ¼ rule?
   **Solution.** ½ rule: insert expands to 16 (copy 8, cost 9, $num = 9$); delete ($num = 8$, $\alpha = \tfrac12$, cost 1); delete ($num = 7 < 8$: contract to 8, copy 7, cost 8); insert ($num = 8$, full, cost 1). The table is back where it started, so every cycle of 4 operations costs 19 ≈ $2\,size$ — Θ(n) per operation. ¼ rule: the first insert still expands (cost 9), but afterwards $num$ moves between 7 and 9 in a 16-slot table, never below 4 and never full, so each later cycle costs 4.
