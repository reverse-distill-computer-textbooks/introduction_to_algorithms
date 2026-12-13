# Perfect Hashing (FKS)

## What it is
Chained and open-addressing tables give expected O(1) lookups. If the key set is **static** (e.g. the reserved words of a language) we can do better: **worst-case O(1)** lookups with O(n) space. The construction of Fredman, Komlós and Szemerédi is Section 11.5 of the 2nd and 3rd editions (removed in the 4th).

**Definitions.** A hash function is **perfect** for a key set $K$ if it maps the keys of $K$ to distinct slots (no collisions). A family $\mathcal H$ of functions $U \to \{0,\dots,m-1\}$ is **universal** if for any two distinct keys $k \ne \ell$, $\Pr_{h\in\mathcal H}[h(k)=h(\ell)] \le 1/m$. We use the family from [hash functions](#/hash_functions): pick a prime $p$ larger than every key and set
$$h_{a,b}(k) = ((a k + b) \bmod p) \bmod m, \qquad a \in \{1,\dots,p-1\},\; b \in \{0,\dots,p-1\}.$$

**Learning outcomes.**
* Describe the two-level FKS structure and perform a lookup.
* Prove that $m = n^2$ slots give no collisions with probability > ½.
* Prove $E\left[\sum_j n_j^2\right] < 2n$ and conclude $O(n)$ expected space and construction time.

## How it works
Two levels of hashing, both chosen from a universal family:
1. Hash the `n` keys into `m = n` buckets with `h`. Retry until `Σ nⱼ² < 4n` (Markov's inequality: succeeds with probability ≥ ½ because `E[Σ nⱼ²] < 2n`).
2. Bucket `j` with `nⱼ` keys gets a **secondary table of size `nⱼ²`** and its own hash `hⱼ`. With `nⱼ²` slots the probability of any collision among `nⱼ` keys is `< ½`, so a few random tries find a collision-free `hⱼ`.

```mermaid
flowchart TB
  k["key"] --> H["h(k) → bucket j"]
  H --> B["bucket j: (a_j, b_j, size n_j²)"]
  B --> H2["h_j(k) → slot"]
  H2 --> V{"slot == k ?"}
```

### Pseudocode

```text
BUILD(K)                                 // n = |K| distinct keys
  repeat: pick h at random from H_{p,n}; nⱼ = |{k ∈ K : h(k) = j}|
  until Σ nⱼ² < 4n                       // expected ≤ 2 tries
  for each bucket j with nⱼ > 0:
      mⱼ = nⱼ²
      repeat: pick hⱼ at random from H_{p,mⱼ}
      until hⱼ is injective on bucket j  // expected ≤ 2 tries
      store each key k of bucket j in Sⱼ[hⱼ(k)]

LOOKUP(k)
  j = h(k)
  if mⱼ = 0: return false
  return Sⱼ[hⱼ(k)] = k                   // two hashes, one comparison
```

## Why it works
**Theorem A (square table).** Store $n$ keys in $m = n^2$ slots with $h$ drawn from a universal family. Then $\Pr[\text{some collision}] < 1/2$.

*Proof.* There are $\binom n2$ pairs, each colliding with probability $\le 1/m$. Let $X$ = number of colliding pairs. By linearity
$$E[X] \le \binom{n}{2}\frac{1}{n^2} = \frac{n-1}{2n} < \frac12,$$
and by Markov's inequality $\Pr[X \ge 1] \le E[X] < 1/2$. ∎

So each secondary trial succeeds with probability > ½ and the expected number of trials is < 2 (geometric distribution).

**Theorem B (first level).** With $m = n$ buckets and universal $h$, $E\left[\sum_j n_j^2\right] < 2n$.

*Proof.* Use $a^2 = a + 2\binom a2$:
$$\sum_j n_j^2 = \sum_j n_j + 2\sum_j \binom{n_j}{2} = n + 2X,$$
where $X$ is again the number of colliding pairs. $E[X] \le \binom n2 \frac1n = \frac{n-1}{2}$, so $E\left[\sum n_j^2\right] \le n + (n-1) = 2n - 1 < 2n$. ∎

**Corollary.** $\Pr\left[\sum n_j^2 \ge 4n\right] \le \frac{2n}{4n} = \frac12$ (Markov), so the first-level retry loop runs at most 2 times on average, and once it stops the total space is $n + \sum n_j^2 < 5n$ slots plus two hash parameters per bucket.

**Construction time.** One first-level trial costs $O(n)$; one trial for bucket $j$ costs $O(n_j^2)$ to clear the table and hash. Expected total $O(n + \sum n_j^2) = O(n)$.

**Lookup is worst-case O(1)** regardless of the key: two hash evaluations, one array access, one comparison. Keys not in $K$ are rejected by the final comparison.

## Worked example
$p = 97$, $K = \{12, 25, 31, 46, 58, 63, 77, 89\}$, $n = 8$, first-level hash $a = 3, b = 1$: $h(k) = ((3k+1) \bmod 97) \bmod 8$.

| k | 3k+1 | mod 97 | mod 8 |
|---|---|---|---|
| 12 | 37 | 37 | 5 |
| 25 | 76 | 76 | 4 |
| 31 | 94 | 94 | 6 |
| 46 | 139 | 42 | 2 |
| 58 | 175 | 78 | 6 |
| 63 | 190 | 93 | 5 |
| 77 | 232 | 38 | 6 |
| 89 | 268 | 74 | 2 |

Buckets: 2 → {46, 89}, 4 → {25}, 5 → {12, 63}, 6 → {31, 58, 77}. $\sum n_j^2 = 4 + 1 + 4 + 9 = 18 < 32$, accept. (Averaged over all $96 \cdot 97$ choices of $(a,b)$, $\sum n_j^2$ for this set is ≈ 14.49, below the bound $2n = 16$.)

Secondary tables:
* Bucket 2, size 4, $h_2(k) = (k \bmod 97) \bmod 4$: 46 → 2, 89 → 1. No collision.
* Bucket 4, size 1: 25 → slot 0.
* Bucket 5, size 4, same $a=1,b=0$: 12 → 0, 63 → 3.
* Bucket 6, size 9: try $a=1, b=0$: 31 → 4, 58 → 4, collision, retry. Try $a=1, b=39$: 31 → 70 mod 9 = 7; 58 → 97 mod 97 = 0 → 0; 77 → 116 mod 97 = 19 → 1. Accept.

Total slots $8 + 18 = 26 < 5n = 40$.

**Lookups.** `LOOKUP(77)`: $h(77) = 6$; $h_6(77) = 1$; slot 1 holds 77 → found. `LOOKUP(50)`: $3\cdot50+1 = 151$, mod 97 = 54, mod 8 = 6; $h_6(50) = (50+39) \bmod 97 = 89$, mod 9 = 8; slot 8 is empty → absent. Each took two hashes and one comparison.

## Complexity
Lookup: Θ(1) worst case (two hash evaluations + one comparison). Space: expected Θ(n) (this code asserts ≤ 5n). Construction: expected O(n).

## When to use it
Read-only dictionaries: compiler keyword tables, routing tables, static spell-check sets, lookup tables in firmware. Dynamic variants exist (cuckoo hashing, dynamic FKS).

Insertions are not supported: adding a key may require rebuilding a bucket (or everything). For a dynamic set with expected O(1) operations use [chaining](#/chained_hash_table) or [open addressing](#/open_addressing).

## In this implementation
The prime is the Mersenne number 2⁶¹−1, so keys up to 2⁶⁰ hash correctly; `PerfectHash::build` retries both levels with the project RNG and exposes `top_level_retries` and `total_slots`.

Duplicate keys are removed before building; empty buckets store no table; `total_slots` counts the `n` first-level buckets plus all `nⱼ²` secondary slots.

## Exam traps
* The secondary table has $n_j^2$ slots, not $n_j$: with only $n_j$ slots a collision is likely (birthday paradox).
* Space is linear only because $\sum n_j^2$ is $O(n)$ in expectation; one bucket with all $n$ keys would cost $n^2$, which is why the first level is retried (or the expectation is used).
* Universality gives collision probability $\le 1/m$ for each **pair**; the proofs only need pairwise bounds plus linearity of expectation and Markov.
* The lookup bound is worst case; the construction bound is expected.
* $a = 0$ is excluded from the family (it would send every key to $b \bmod m$).

## Practice problems
1. In the worked example, perform `LOOKUP(63)` and `LOOKUP(40)`.
   **Solution.** 63: $3\cdot63+1 = 190 \equiv 93 \pmod{97}$, $93 \bmod 8 = 5$; $h_5(63) = 63 \bmod 4 = 3$; slot 3 holds 63 → found. 40: $121 \equiv 24$, $24 \bmod 8 = 0$; bucket 0 is empty → absent.
2. With $n = 10$ keys in $100$ slots, bound the expected number of colliding pairs and the probability of any collision.
   **Solution.** $E[X] \le \binom{10}{2}/100 = 45/100 = 0.45$; $\Pr[X\ge1] \le 0.45$.
3. A first-level hash produces bucket sizes $3, 3, 2, 0, 0, 0, 0, 0$ for $n = 8$. Is it accepted, and how many slots does the structure use?
   **Solution.** $\sum n_j^2 = 9 + 9 + 4 = 22 < 32$: accepted. Slots: $8 + 22 = 30$.
4. Why not use a single table of size $n^2$ for everything?
   **Solution.** It would also give worst-case O(1) lookups with fewer than 2 expected trials (Theorem A), but it uses $\Theta(n^2)$ space. The two-level scheme spends $n^2$-style space only inside small buckets, where $\sum n_j^2 = O(n)$.
5. Show that the expected number of first-level trials is at most 2 and the expected total construction time is $O(n)$.
   **Solution.** Each trial independently succeeds with probability $\ge 1/2$, so the number of trials is geometric with mean $\le 2$, each costing $O(n)$. For bucket $j$, each trial succeeds with probability $> 1/2$ (Theorem A with $n_j$ keys), so the expected cost is $\le 2\cdot O(n_j^2 + 1)$. Summing with $\sum n_j^2 < 4n$ gives $O(n)$.
