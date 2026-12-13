# Hash Tables with Chaining

## What it is
A **hash table** stores `n` keys from a huge universe in `m` slots using a hash function `h: U → {0,…,m−1}`. Two keys can map to the same slot (a **collision**); with **chaining**, every slot holds a linked list of the keys that hashed there.

Collisions are unavoidable once $|U| > m$ (pigeonhole), so the questions are how to choose $h$ ([hash functions](#/hash_functions)) and how to resolve collisions (chaining here, [open addressing](#/open_addressing) elsewhere). The **load factor** $\alpha = n/m$ is the average chain length; it may be below, equal to or above 1 with chaining.

**Learning outcomes.**
- Implement CHAINED-HASH-INSERT, -SEARCH and -DELETE and state their worst-case costs.
- State the simple uniform hashing assumption and prove the $\Theta(1+\alpha)$ bounds for unsuccessful and successful search.
- Choose $m$ and a resizing policy so that all operations are $O(1)$ expected (amortized).
- Contrast chaining with direct addressing and open addressing.

## How it works
* `INSERT` places the new element at the head of list `T[h(k)]` — Θ(1).
* `SEARCH` scans the list `T[h(k)]`.
* `DELETE` unlinks the element (O(1) with doubly linked lists).

```mermaid
flowchart LR
  k["key 37"] -->|"h(k) = 5"| T5["T[5]"]
  T5 --> a["37"] --> b["142"] --> c["9"]
  T2["T[2]"] --> d["88"]
  T0["T[0] = NIL"]
```
With **simple uniform hashing** and load factor `α = n/m`, an unsuccessful search examines `Θ(1 + α)` elements on average and so does a successful one (Theorems 11.1/11.2). Choosing `m = Θ(n)` gives O(1) expected operations.

### Pseudocode (own notation)
```text
CHAINED-INSERT(T, x)    insert x at the head of list T[h(x.key)]          O(1)  (assumes x.key absent)
CHAINED-SEARCH(T, k)    scan list T[h(k)] for an element with key k       O(length of that list)
CHAINED-DELETE(T, x)    unlink x from list T[h(x.key)]                    O(1) if doubly linked and x is given
```
Notes: INSERT is $O(1)$ only if we do not first check for duplicates (checking costs a search). DELETE takes the *element* $x$, not a key; with a singly linked list we would need $x$'s predecessor, i.e. a search.

### Simple uniform hashing
*Assumption:* every key is equally likely to hash to any of the $m$ slots, independently of where other keys hash. Under it the expected length of each list is $\alpha$. (It is an idealisation; [universal hashing](#/hash_functions) achieves the same bounds with randomness chosen by the algorithm rather than assumed of the input.)

### Theorem: unsuccessful search
*Expected time $\Theta(1 + \alpha)$.* A key $k$ not in the table is equally likely to hash to any slot, so the search scans an entire list whose expected length is $\alpha$; add $\Theta(1)$ for computing $h(k)$ and accessing the slot.

### Theorem: successful search
*Expected time $\Theta(1 + \alpha)$*, assuming the searched key is equally likely to be any of the $n$ stored keys. Let $x_1, \dots, x_n$ be the keys in insertion order. Because insertion is at the head, the elements examined when searching for $x_i$ are $x_i$ itself plus the keys inserted *after* it into the same slot. With indicator $X_{ij} = I\{h(x_i) = h(x_j)\}$ and $\Pr[X_{ij}=1] = 1/m$:
```text
E[examined] = (1/n) Σ_{i=1}^{n} (1 + Σ_{j=i+1}^{n} E[X_ij])
            = 1 + (1/(nm)) Σ_{i=1}^{n} (n − i)
            = 1 + (1/(nm)) · n(n − 1)/2
            = 1 + (n − 1)/(2m) = 1 + α/2 − α/(2n)
```
So successful search costs about half of a chain plus one.

## Worked example
$m = 7$, $h(k) = k \bmod 7$, insert 19, 44, 7, 30, 23, 61, 12, 50, 38 (each at the head of its list):
```text
h: 19→5  44→2  7→0  30→2  23→2  61→5  12→5  50→1  38→3
T[0]: 7
T[1]: 50
T[2]: 23 → 30 → 44
T[3]: 38
T[4]: NIL
T[5]: 12 → 61 → 19
T[6]: NIL
```
- $\alpha = 9/7 \approx 1.29$.
- SEARCH(44) computes slot 2 and examines 23, 30, 44: 3 elements. SEARCH(16) computes slot 2 and examines 3 elements before failing; SEARCH(18) (slot 4) examines none.
- Average over all stored keys: positions $1+1+(1+2+3)+1+(1+2+3) = 15$, so $15/9 \approx 1.67$ elements, close to the expectation $1 + 8/14 \approx 1.57$.
- Average unsuccessful search over the 7 slots: $9/7 \approx 1.29$ elements $= \alpha$ exactly (it is the mean list length).
- DELETE(element 30): set `23.next = 44`, `44.prev = 23` — $O(1)$.

A simulation with $m = 1000$, $n = 2000$ random keys gave an average successful search of 2.002 elements against the formula's $1 + 1999/2000 = 1.9995$.

## Complexity
Expected Θ(1 + α) search; Θ(1) insert; worst case Θ(n) if all keys collide. Space Θ(n + m).

**Keeping α bounded.** If $n$ is not known in advance, double $m$ and rehash every key when $\alpha$ exceeds a threshold (e.g. 1). A rehash costs $\Theta(n)$, but it happens after $\Theta(n)$ cheap insertions, so the amortized cost per insertion stays $O(1)$ — the same argument as the [dynamic table](#/dynamic_table). With $m = \Theta(n)$ maintained, every operation is $O(1)$ expected (amortized for inserts).

**Worst case is not improved by chaining.** An adversary who knows $h$ can choose $n$ keys that all land in one slot, making search $\Theta(n)$; randomising $h$ is the cure. How long the *longest* chain gets for random hashing is studied in [hashing bounds](#/hashing_bounds): $\Theta(\lg n / \lg\lg n)$ w.h.p. when $\alpha = 1$.

## When to use it
General-purpose dictionaries (symbol tables, caches, sets) where no ordering is needed. [Universal hashing](#/hash_functions) defeats adversarial inputs; [open addressing](#/open_addressing) avoids pointers; [perfect hashing](#/perfect_hashing) gives worst-case O(1) for static sets.

Compared with a [direct-address table](#/direct_address_table) (space $\Theta(|U|)$), chaining needs only $\Theta(n + m)$; compared with [open addressing](#/open_addressing), it tolerates $\alpha > 1$, deletes trivially, and degrades gracefully, at the cost of pointers and poorer cache locality. Ordered queries (successor, range) need a [balanced search tree](#/red_black_tree) instead.

## In this implementation
A multiplicative mixer feeds a modular reduction; the demo prints chain-length statistics for several load factors, and a randomised test compares behaviour with `std::collections::HashMap`.

## Exam traps
- **$\Theta(1+\alpha)$, not $\Theta(\alpha)$**: even with $\alpha \to 0$ you must compute $h(k)$ and look at the slot.
- **Successful search scans the elements inserted *after* the key** (head insertion), giving the $1 + \alpha/2 - \alpha/(2n)$ formula — not $\alpha/2$.
- **Expected vs. worst case:** chaining is $O(1)$ only on average; the worst case is $\Theta(n)$.
- **Simple uniform hashing is an assumption about the input**, while universal hashing is a guarantee from the algorithm's random choice.
- **DELETE given a key** costs a search; the $O(1)$ bound needs a pointer to the element and a doubly linked list.
- **Keeping chains sorted** speeds up unsuccessful searches by a constant factor only, and makes insertion cost a scan.

## Practice problems
1. Insert 25, 3, 14, 36, 47, 8 into a table with $m = 11$ and $h(k) = k \bmod 11$. Draw the table and give the cost of searching for 36 and for 58.

   **Solution.** Slots: 25→3, 3→3, 14→3, 36→3, 47→3, 8→8. T[3]: 47 → 36 → 14 → 3 → 25, T[8]: 8. SEARCH(36) examines 47, 36: 2 elements. SEARCH(58): $58 \bmod 11 = 3$, examines all 5 and fails. All keys $\equiv 3 \pmod{11}$ except 8: a structured input that defeats $k \bmod m$.

2. With $n = 3000$ keys and $m = 1000$ slots under simple uniform hashing, what are the expected numbers of elements examined by unsuccessful and successful searches?

   **Solution.** $\alpha = 3$. Unsuccessful: 3 elements (plus the slot access). Successful: $1 + (n-1)/(2m) = 1 + 2999/2000 \approx 2.50$.

3. Prove that the expected number of empty slots after hashing $n$ keys into $m$ slots is $m(1 - 1/m)^n \approx m e^{-\alpha}$.

   **Solution.** Slot $j$ is empty iff each of the $n$ independent keys misses it, probability $(1 - 1/m)^n$. By linearity of expectation over the $m$ slots, the expected count is $m(1-1/m)^n$, and $(1-1/m)^n \approx e^{-n/m}$.

4. A table starts with $m = 8$ and doubles (rehashing everything) whenever an insertion would make $\alpha > 1$. How many key moves do the rehashes cause during the first 100 insertions?

   **Solution.** Rehashes happen when inserting the 9th, 17th, 33rd and 65th keys, moving 8, 16, 32 and 64 keys: 120 moves in total, i.e. 1.2 per insertion — constant amortized cost.

5. Why does the successful-search analysis assume insertion at the head of the list? What changes with insertion at the tail?

   **Solution.** It makes "elements examined" equal to 1 plus the number of later insertions into the same slot. With tail insertion it is 1 plus the number of *earlier* insertions into the slot: $1 + \frac{1}{nm}\sum_{i=1}^{n}(i-1)$, which is the same value $1 + (n-1)/(2m)$; the bound is unchanged, only the proof's bookkeeping differs.
