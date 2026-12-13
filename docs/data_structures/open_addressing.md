# Open Addressing

## What it is
In **open addressing** every element lives in the table itself (no linked lists). A collision is resolved by *probing*: examining a sequence of slots `h(k,0), h(k,1), …` until an empty one is found. The load factor can never exceed 1.

**Definitions.** The table has `m` slots and holds `n` keys; the **load factor** is $\alpha = n/m \le 1$. The hash function takes a key and a probe number, $h : U \times \{0,\dots,m-1\} \to \{0,\dots,m-1\}$, and the **probe sequence** $\langle h(k,0), h(k,1), \dots, h(k,m-1)\rangle$ must be a permutation of $0,\dots,m-1$, so that a key can go in any slot if the table is nearly full. The analysis assumes **uniform hashing** (the 4th edition says *independent uniform permutation hashing*): each key's probe sequence is equally likely to be any of the $m!$ permutations, independently of other keys.

**Learning outcomes.**
* Write HASH-INSERT, HASH-SEARCH and tombstone deletion, and explain why deletion is delicate.
* Compute probe sequences for linear probing, quadratic probing and double hashing.
* Prove the $1/(1-\alpha)$ bound for an unsuccessful search and derive the $\frac1\alpha\ln\frac1{1-\alpha}$ bound for a successful one.
* Explain primary and secondary clustering and how many distinct probe sequences each scheme gives.

## How it works
| Strategy | Probe sequence `h(k, i)` | Notes |
|---|---|---|
| Linear | `(h'(k) + i) mod m` | simple; suffers **primary clustering** |
| Quadratic | `(h'(k) + c₁i + c₂i²) mod m` | milder **secondary clustering**; with `m = 2^p` and `c₁=c₂=½` visits all slots |
| Double hashing | `(h₁(k) + i·h₂(k)) mod m` | `h₂(k)` relatively prime to `m`; best, ≈ uniform hashing |

Deletion cannot simply empty a slot (that would break the probe chain of later keys), so the slot is marked **DELETED**; `INSERT` may reuse it, `SEARCH` skips over it.

```mermaid
flowchart LR
  k["k"] --> p0["probe 0: slot 5 (full)"] --> p1["probe 1: slot 6 (full)"] --> p2["probe 2: slot 9 (empty) → insert"]
```
Under uniform hashing an unsuccessful search needs at most `1/(1−α)` probes on average and a successful one `(1/α) ln(1/(1−α))`.

### Pseudocode

```text
HASH-INSERT(T, k)
  for i = 0 to m − 1:
      j = h(k, i)
      if T[j] is EMPTY or DELETED:  T[j] = k; return j
  error "hash table overflow"

HASH-SEARCH(T, k)
  for i = 0 to m − 1:
      j = h(k, i)
      if T[j] is EMPTY: return NIL          // k would have been placed here
      if T[j] = k:      return j            // DELETED slots are skipped
  return NIL

HASH-DELETE(T, k)
  j = HASH-SEARCH(T, k); if j ≠ NIL: T[j] = DELETED
```

**Why tombstones?** SEARCH stops at the first EMPTY slot because INSERT would have used it; emptying a deleted key's slot would strand every later key whose probe sequence passed through it. The price: search times then depend on the slots ever used, not on the current `α`, so with many deletions prefer [chaining](#/chained_hash_table) or rebuild periodically.

**Probe schemes in detail.**
* *Linear probing*: only `m` distinct sequences; an empty slot after `i` full ones is filled next with probability `(i+1)/m`, so long runs grow faster (**primary clustering**).
* *Quadratic probing*: keys with the same initial slot share the whole sequence (**secondary clustering**); still only `m` sequences, and not every `(c₁, c₂, m)` gives a permutation (triangular offsets `i(i+1)/2` with `m = 2^p` do).
* *Double hashing*: the step `h₂(k)` must be relatively prime to `m` so the sequence is a permutation. Two standard choices: `m` prime and `h₂(k) = 1 + (k mod m')` with `m' = m − 1` or `m − 2`; or `m = 2^p` and `h₂` always odd. Because the pair `(h₁(k), h₂(k))` determines the sequence, there are $\Theta(m^2)$ sequences, and in practice double hashing behaves close to uniform hashing.

## Analysis
**Theorem (unsuccessful search).** Under uniform hashing with $\alpha < 1$, the expected number of probes in an unsuccessful search is at most $1/(1-\alpha)$.

*Proof.* Let $X$ be the number of probes. The first probe hits an occupied slot with probability $n/m$; given that, the second probe goes to one of the remaining $m-1$ slots, of which $n-1$ are occupied, and so on. Hence
$$\Pr[X \ge i] = \frac{n}{m}\cdot\frac{n-1}{m-1}\cdots\frac{n-i+2}{m-i+2} \le \alpha^{i-1}.$$
Using $E[X] = \sum_{i\ge1}\Pr[X\ge i]$,
$$E[X] \le \sum_{i=1}^{\infty} \alpha^{i-1} = \frac{1}{1-\alpha} = 1 + \alpha + \alpha^2 + \cdots$$
which reads: one probe always, a second with probability about $\alpha$, a third with about $\alpha^2$, … ∎

**Corollary (insertion).** Inserting needs at most $1/(1-\alpha)$ probes on average, because it probes exactly like an unsuccessful search.

**Theorem (successful search).** The expected number of probes in a successful search is at most $\frac{1}{\alpha}\ln\frac{1}{1-\alpha}$, averaged over the keys in the table.

*Proof.* Searching for a key follows the same sequence as when it was inserted. If it was the $(i+1)$-st key inserted, the load was $i/m$ then, so the insertion took at most $1/(1-i/m) = m/(m-i)$ expected probes. Averaging over the $n$ keys:
$$\frac1n\sum_{i=0}^{n-1}\frac{m}{m-i} = \frac{1}{\alpha}\sum_{k=m-n+1}^{m}\frac1k \le \frac1\alpha\int_{m-n}^{m}\frac{dx}{x} = \frac1\alpha\ln\frac{m}{m-n} = \frac1\alpha\ln\frac1{1-\alpha}.$$
∎

| α | unsuccessful ≤ 1/(1−α) | successful ≤ (1/α)ln(1/(1−α)) | linear probing, successful ≈ ½(1 + 1/(1−α)) | linear probing, unsuccessful ≈ ½(1 + 1/(1−α)²) |
|---|---|---|---|---|
| 0.5 | 2 | 1.39 | 1.5 | 2.5 |
| 0.75 | 4 | 1.85 | 2.5 | 8.5 |
| 0.9 | 10 | 2.56 | 5.5 | 50.5 |

The linear-probing columns are Knuth's classical approximations (companion material): clustering makes misses grow like $1/(1-\alpha)^2$.

## Worked example
`m = 11`, keys inserted in order `22, 1, 13, 11, 24, 33`, with `h'(k) = h₁(k) = k mod 11` and, for double hashing, `h₂(k) = 1 + (k mod 10)`.

**Linear probing:**

| key | k mod 11 | probes | slot |
|---|---|---|---|
| 22 | 0 | 0 | 0 |
| 1 | 1 | 1 | 1 |
| 13 | 2 | 2 | 2 |
| 11 | 0 | 0,1,2,3 | 3 |
| 24 | 2 | 2,3,4 | 4 |
| 33 | 0 | 0,1,2,3,4,5 | 5 |

Final table: slots 0–5 = `22, 1, 13, 11, 24, 33`, a single cluster of length 6. Total probes 1+1+1+4+3+6 = 16, so a successful search averages 16/6 ≈ 2.67 probes.

**Double hashing:** `h₂(11) = 2`: probes 0, 2, 4 → slot 4. `h₂(24) = 5`: probes 2, 7 → slot 7. `h₂(33) = 4`: probes 0, 4, 8 → slot 8. Table: `22@0, 1@1, 13@2, 11@4, 24@7, 33@8`. Total probes 1+1+1+3+2+3 = 11, average 11/6 ≈ 1.83: the keys that collided at slot 0 spread out along different sequences.

**Deletion.** In the linear-probing table, delete 13 from slot 2. If slot 2 were made EMPTY, `SEARCH(24)` would probe slot 2, see EMPTY and wrongly report "absent". With a DELETED mark the search continues to slot 3 (11) and slot 4 (24) and succeeds. A later `INSERT(35)` (35 mod 11 = 2) may reuse slot 2, but only after it has checked that 35 is not already in the table further along.

## Complexity
Expected O(1) for constant `α < 1`; Θ(n) worst case. Space Θ(m) with no pointers — good cache behaviour (linear probing is fastest in practice, and the 4th edition analyses it using 5-independent hashing).

Worst case: all keys share one probe sequence, so a search inspects every occupied (and DELETED) slot. To keep `α` bounded, double `m` and reinsert (amortised O(1) per insertion, as in [dynamic tables](#/dynamic_table)); rebuilding also discards tombstones.

## When to use it
Memory-tight or cache-sensitive dictionaries (symbol tables in compilers, hash sets in runtimes). Keep `α ≲ 0.75`.

Prefer chaining when deletions are frequent or `α` may exceed 1. See also [hash functions](#/hash_functions) for choosing `h'`, [perfect hashing](#/perfect_hashing) for static sets with worst-case O(1) lookups, and [hashing bounds](#/hashing_bounds).

## In this implementation
`OpenAddressTable` with three probe strategies on a power-of-two table; the tests verify set semantics under random insert/delete/search and that a table can be filled to 100%.

The base hash is multiplicative (64-bit odd constant, high bits kept); quadratic probing uses triangular offsets `(i + i²)/2`; double hashing forces `h₂(k)` odd, hence coprime to `m = 2^p`. INSERT searches first, so duplicates are ignored. The demo compares measured successful-search probes at α = 0.5, 0.75, 0.9 with the uniform-hashing bound.

## Exam traps
* SEARCH stops at EMPTY, **not** at DELETED; INSERT may reuse DELETED.
* The bounds use $\alpha$ computed with the occupied slots; with tombstones the effective load is higher.
* $1/(1-\alpha)$ is for *unsuccessful* search/insert; the successful bound is smaller ($\frac1\alpha\ln\frac1{1-\alpha}$). At $\alpha=0.9$: 10 vs ≈ 2.56.
* Double hashing needs $\gcd(h_2(k), m) = 1$; with `m` even and `h₂(k)` even, only part of the table is probed.
* Linear and quadratic probing have only `m` distinct probe sequences, so they are *not* uniform hashing.

## Practice problems
1. Insert `5, 16, 27, 8` into an 11-slot table with linear probing and `h'(k) = k mod 11`. List the probes for each key.
   **Solution.** 5 → slot 5. 16 mod 11 = 5: probes 5, 6 → slot 6. 27 mod 11 = 5: probes 5, 6, 7 → slot 7. 8 mod 11 = 8 → slot 8. Final: `5@5, 16@6, 27@7, 8@8`; total probes 1+2+3+1 = 7.
2. With `m = 8`, is `h(k,i) = (h₁(k) + 2i) mod 8` a valid probe sequence? What about step 3?
   **Solution.** Step 2: $\gcd(2,8)=2$, so starting at slot 1 it visits only 1, 3, 5, 7 and repeats; invalid. Step 3: $\gcd(3,8)=1$, so from slot 1 it visits 1, 4, 7, 2, 5, 0, 3, 6, all 8 slots; valid.
3. A table is 80% full. Bound the expected probes for an unsuccessful and a successful search under uniform hashing.
   **Solution.** Unsuccessful: $1/(1-0.8) = 5$. Successful: $\frac{1}{0.8}\ln 5 = 1.25 \times 1.609 \approx 2.01$.
4. (Companion material: tombstone-free deletion for linear probing.) Delete 13 from the worked example's linear-probing table by *backward shifting*: empty slot `j`, then scan right; a key at slot `i` whose home slot is not cyclically in `(j, i]` moves to `j`, and `j` becomes `i`; stop at an EMPTY slot.
   **Solution.** `j = 2`. Slot 3 holds 11 (home 0, not in (2,3]) → move to 2, `j = 3`. Slot 4: 24 (home 2, not in (3,4]) → move to 3, `j = 4`. Slot 5: 33 (home 0) → move to 4, `j = 5`. Slot 6 is EMPTY: stop. Result `22, 1, 11, 24, 33` in slots 0–4. Check: 11 is found by probes 0, 1, 2; 24 by 2, 3; 33 by 0…4.
