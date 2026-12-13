# Dynamic Binary Search

## What it is
Binary search is fast on a sorted array but insertion into a sorted array costs `Θ(n)`. Problem 17-2 shows how to support `SEARCH` and `INSERT` on a *dynamic* set with only logarithmic cost by keeping **several** sorted arrays — the **logarithmic method** of Bentley and Saxe for turning static structures into dynamic ones.

**Operations.** A set $S$ of $n$ keys with SEARCH($x$) (is $x \in S$?), INSERT($x$) and, optionally, DELETE($x$). The goal: SEARCH in polylogarithmic worst-case time, INSERT in logarithmic **amortized** time, using only sorted arrays and merging.

## How it works
Let `n`'s binary representation be `⟨n_{k−1}, …, n₀⟩`. Keep `k` arrays `A₀, …, A_{k−1}`, where `A_i` has length `2^i` and is sorted if `n_i = 1`, and is empty otherwise. The arrays are independent (no ordering between them).
* **SEARCH:** binary-search each non-empty array: `Θ(lg n)` arrays × `O(lg n)` each = `O(lg² n)`.
* **INSERT:** exactly [the binary-counter increment](#/binary_counter) — create a size-1 array and, while `A_i` is full, **merge** it with the carried array (cost `Θ(2^i)`) into the next array. Worst case `Θ(n)` but **amortised `O(lg n)`**: each element takes part in at most `lg n` merges (each merge moves it into a bigger array), by the aggregate method.
* **DELETE:** remove the element from its array `A_i`, move one element from the *smallest* non-empty array `A_j` into the hole (keeping `A_i` sorted), and split what is left of `A_j` (`2^j − 1` elements) into arrays of sizes `1, 2, …, 2^{j−1}` — restoring the invariant.

```mermaid
flowchart LR
  I["insert x: [x]"] --> A0{"A0 full?"} -- yes --> M0["merge into [A0 ∪ x] (size 2)"] --> A1{"A1 full?"} -- yes --> M1["merge into size 4 …"]
  A0 -- no --> S0["A0 = [x]"]
```

**Invariant.** For every $i$: $A_i$ is empty if bit $i$ of $n$ is 0, and is a sorted array of exactly $2^i$ keys if bit $i$ is 1. Since $n = \sum_i n_i 2^i$, the sizes add up to $n$, and there are $k = \lceil \lg(n+1) \rceil$ arrays.

### Pseudocode
```text
SEARCH(x)
  for i = 0 to k-1
      if A_i non-empty and BINARY-SEARCH(A_i, x) finds x
          return (i, position)
  return NIL

INSERT(x)
  C = [x]                              // the carry: a sorted array of size 2^i
  i = 0
  while A_i is non-empty               // bit i of n is 1
      C = MERGE(A_i, C)                // Θ(2^{i+1}) work
      A_i = empty
      i = i + 1
  A_i = C                              // bit i of n becomes 1
  n = n + 1
```
Compare INSERT with INCREMENT: "bit is 1 → clear it and carry" is "array is full → merge it into the carry and empty it".

## Correctness
*SEARCH* is correct because every key lies in exactly one array and each non-empty array is sorted, so binary search in it is exact.

*INSERT* maintains the invariant: if bits $0..t-1$ of $n$ are 1 and bit $t$ is 0, the loop merges $A_0, \dots, A_{t-1}$ (sizes $1 + 2 + \dots + 2^{t-1} = 2^t - 1$) together with $x$ into one sorted array of size $2^t$ and stores it in the empty $A_t$. In binary, $n+1$ has bits $0..t-1$ equal to 0 and bit $t$ equal to 1 — exactly the new pattern of non-empty arrays.

*DELETE* removes one key and turns $A_j$ (the lowest non-empty array) into arrays of sizes $1, 2, \dots, 2^{j-1}$, i.e. the bit pattern $0\dots0\,1\,0\dots0 \to 0\dots0\,0\,1\dots1$ in positions $\le j$: exactly $n - 1$ in binary, since bit $j$ is the lowest 1 of $n$.

## Running time
**SEARCH.** Binary search in $A_i$ costs $O(i+1)$, so the worst case (all arrays full) is $\sum_{i=0}^{k-1} O(i+1) = O(k^2) = O(\lg^2 n)$.

**INSERT, worst case.** When $n = 2^k - 1$ every array is full and the insert merges all of them: Θ(n).

**INSERT, amortized (aggregate).** A merge that produces an array of size $2^{i+1}$ costs Θ($2^{i+1}$), i.e. Θ(1) per key in it. Every merge moves a key into an array of strictly larger index, and indices are below $\lg n + 1$, so each key takes part in at most $\lg n$ merges over its lifetime. For $n$ inserts the total is $O(n \lg n)$: amortized $O(\lg n)$ per insert. (Accounting view: charge $\lg n$ credits per insert, one for each future merge of the new key.) For $n = 2^k$ inserts from empty, every key is merged exactly $k$ times.

**DELETE.** Finding the key is $O(\lg^2 n)$; moving one key into $A_i$ shifts up to $2^i$ elements and splitting $A_j$ copies $2^j - 1$ elements, so a single delete is Θ(n) in the worst case. Worse, deletes and inserts **together** do not have a logarithmic amortized bound: at $n = 2^k - 1$, an insert merges everything into one array of size $2^k$ and a following delete splits it straight back, and alternating the two costs Θ(n) per operation — the same failure as increment/decrement on a [binary counter](#/binary_counter).

## Worked example
Insert 12, 4, 9, 15, 1, 7 into an empty structure (arrays listed $A_0, A_1, A_2$):

```text
insert 12: carry [12], A0 empty → A0 = [12]                       n = 1   (001)
insert 4 : A0 full: merge → [4,12]; A1 empty → A1 = [4,12]          n = 2   (010)
insert 9 : A0 = [9]                                                n = 3   (011)
insert 15: merge [9]+[15] → [9,15]; merge with A1 → [4,9,12,15] → A2 n = 4  (100)
insert 1 : A0 = [1]                                                n = 5   (101)
insert 7 : merge [1]+[7] → A1 = [1,7]                              n = 6   (110)
state: A0 = [], A1 = [1,7], A2 = [4,9,12,15]
SEARCH(9): A1 → not found (2 probes); A2 → found at index 1
DELETE(12): remove from A2 → [4,9,15]; smallest non-empty is A1 = [1,7];
            move its last key 7 into A2 → [4,7,9,15]; the remaining [1] becomes A0
state: A0 = [1], A1 = [], A2 = [4,7,9,15]                          n = 5   (101)
```

## Complexity
Search `O(lg² n)`; insert `O(lg n)` amortised (insert-only sequences); delete worst case `Θ(n)`, and mixed insert/delete sequences can cost `Θ(n)` per operation (see *Running time*).

Space is Θ(n) (plus Θ(n) scratch space for a merge).

## When to use it
Log-structured merge trees (LSM trees in databases like LevelDB/RocksDB), append-heavy indexes, and making any *static* sorted structure (suffix arrays, k-d trees) dynamic.

*Companion material:* real LSM trees avoid the delete problem by inserting "tombstone" markers instead of physically removing keys, and speed up searches with Bloom filters or fractional cascading (which brings SEARCH down to $O(\lg n)$).

## In this implementation
`DynamicSet::validate` checks the invariant `|A_i| = 2^i` iff bit `i` of `n` is set; tests run 4000 random insert/delete operations against `BTreeSet` and verify the array count equals `popcount(n)` after every insert.

The Python mirror checks against a built-in `set`. `search(x)` returns `(array index, position)` or `None`, scanning from the smallest array; `insert` merges with a hand-written two-way merge; `delete(x)` returns whether `x` was present.

## Exam traps
* The arrays are **not** ordered relative to each other; SEARCH must look in every non-empty array.
* SEARCH is $O(\lg^2 n)$, not $O(\lg n)$: $\lg n$ binary searches of up to $\lg n$ steps each.
* INSERT is $O(\lg n)$ **amortized**; one insert can cost Θ(n). State which bound you mean.
* Adding DELETE breaks the amortized bound in the same way DECREMENT breaks the counter.

## Practice problems
1. Which arrays are non-empty after 13 inserts, and how large are they?
   **Solution.** $13 = 1101_2$: $A_0$ (1 key), $A_2$ (4 keys) and $A_3$ (8 keys); $A_1$ is empty. $1 + 4 + 8 = 13$.
2. Starting from empty, what does the 16th insert cost if merging arrays of total size $s$ costs $s$?
   **Solution.** Before it, $n = 15 = 1111_2$, so the carry merges with $A_0, A_1, A_2, A_3$: sizes $1+1 = 2$, $2+2 = 4$, $4+4 = 8$, $8+8 = 16$, total $30$. The result fills $A_4$.
3. When all $k$ arrays are full, how many key comparisons can an unsuccessful SEARCH make, using $\lfloor \lg m \rfloor + 1$ comparisons for binary search in an array of size $m$?
   **Solution.** Array $A_i$ has size $2^i$ and needs $i+1$ comparisons, so the total is $\sum_{i=0}^{k-1}(i+1) = k(k+1)/2$, which is Θ(lg² n).
4. Show that $n = 2^k$ inserts from empty move each key exactly $k$ times and cost $nk$ in total under the model of problem 2.
   **Solution.** At the end there is one array $A_k$. A key enters at level 0 and each merge raises its level by exactly one, so to reach level $k$ it took part in exactly $k$ merges, paying 1 each time. Summing over $n$ keys: $nk = n \lg n$ (for $n = 1024$ that is 10240).
5. Give a sequence of $2m$ operations that costs Θ(mn) in total, $n = 2^k$.
   **Solution.** Insert $2^k - 1$ keys, then repeat $m$ times: insert a new key (merges everything, Θ(n)) and delete it (it lands in the single array $A_k$, which is split back into $A_0..A_{k-1}$, Θ(n)).
