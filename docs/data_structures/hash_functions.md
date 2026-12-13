# Hash Functions & Universal Hashing

## What it is
A good hash function distributes keys evenly over the slots and is independent of patterns in the data. Section 11.3 describes three constructions.

Formally a hash function maps keys, interpreted as natural numbers, to slots $\{0, \dots, m-1\}$. Ideally it would satisfy *simple uniform hashing* (each key equally likely in each slot, independently), but that depends on the unknown key distribution. Fixed functions (division, multiplication) are heuristics that work well on typical data; **universal hashing** gives a provable guarantee for *every* input by choosing the function at random.

**Learning outcomes.**
- Compute division-method and multiplication-method hash values, including the word-level (multiply-shift) version.
- State the definition of a universal family and prove that it yields expected chain length $\le 1 + \alpha$.
- Prove that $h_{ab}(k) = ((ak + b) \bmod p) \bmod m$ is universal.
- Convert strings to integers and hash them without overflow.

## How it works
* **Division method** `h(k) = k mod m`. Pick `m` prime and not near a power of two; `m = 2^p` just keeps the low `p` bits.
* **Multiplication method** `h(k) = ⌊m · (kA mod 1)⌋` with `A ≈ (√5−1)/2 ≈ 0.618`. Works with any `m`, so `m = 2^p` is fine; the word version multiplies by `⌊A·2^w⌋` and keeps the top `p` bits.
* **Universal hashing** — choose the function *at random* from a family so that for any distinct keys `Pr[h(x) = h(y)] ≤ 1/m`. The classic family is `h_ab(k) = ((ak + b) mod p) mod m` with prime `p > |U|`, `a ∈ {1…p−1}`, `b ∈ {0…p−1}`.
* **Strings** are converted to integers in radix 128 and then hashed.

```mermaid
flowchart LR
  K["key (string/int)"] --> N["natural number k"]
  N --> D["division / multiplication / universal"]
  D --> S["slot 0 … m−1"]
```
With universal hashing, the expected chain length for **any** fixed set of keys is `1 + α` — an adversary cannot pick a bad set in advance.

### Why these choices of $m$ and $A$
- **Division, $m = 2^p$:** $k \bmod 2^p$ is the low $p$ bits, ignoring all others; keys that differ only in high bits collide. $m = 2^p - 1$ is also bad for strings in radix $2^p$: permuting characters does not change the hash.
- **Multiplication:** the fractional part of $kA$ mixes all bits of $k$; any $A$ in $(0,1)$ works, and $A \approx (\sqrt5 - 1)/2$ spreads consecutive keys well. With $m = 2^p$ and word size $w$, let $s = \lfloor A \cdot 2^w \rfloor$; then $k \cdot s = r_1 2^w + r_0$ and $h(k)$ is the top $p$ bits of the low word $r_0$, i.e. `((k * s) mod 2^w) >> (w − p)` — one multiplication and one shift ("multiply-shift").

### Universal families
A family $\mathcal H$ of functions $U \to \{0..m-1\}$ is **universal** if for every pair of distinct keys $k \ne l$, at most $|\mathcal H|/m$ functions make them collide; equivalently $\Pr_{h \in \mathcal H}[h(k) = h(l)] \le 1/m$ for $h$ chosen uniformly.

**Theorem (expected chain length).** Hash $n$ keys into a chained table of $m$ slots with $h$ drawn from a universal family. For a key $k$ not in the table the expected length of the list $T[h(k)]$ is $\le \alpha = n/m$; for a key in the table it is $\le 1 + \alpha$.

*Proof.* Let $X_{kl} = I\{h(k) = h(l)\}$, so $E[X_{kl}] \le 1/m$. The number of *other* keys in $k$'s slot is $Y_k = \sum_{l \ne k} X_{kl}$ and $E[Y_k] \le (\text{number of other keys})/m$: at most $n/m$ if $k$ is absent, $(n-1)/m < \alpha$ if present, and then the list also contains $k$ itself. ∎

**Corollary.** Any sequence of $s$ INSERT/SEARCH/DELETE operations containing $O(m)$ inserts takes expected $\Theta(s)$ time, whatever the keys are — the expectation is over the choice of $h$ only.

**Theorem.** For a prime $p$ with all keys in $\{0..p-1\}$ and any $m < p$, the family $\mathcal H_{pm} = \{h_{ab} : 1 \le a \le p-1,\ 0 \le b \le p-1\}$ is universal.

*Proof.* Fix $k \ne l$. Let $r = (ak + b) \bmod p$ and $s = (al + b) \bmod p$. Then $r - s \equiv a(k - l) \not\equiv 0 \pmod p$ because $p$ is prime and neither factor is divisible by $p$, so $r \ne s$: there are no collisions *before* the final "mod $m$". Conversely, given $r \ne s$ we can solve $a = (r - s)(k - l)^{-1} \bmod p$, $b = (r - ak) \bmod p$ uniquely, so $(a, b) \mapsto (r, s)$ is a bijection between the $p(p-1)$ functions and the $p(p-1)$ ordered pairs with $r \ne s$. A random $h_{ab}$ therefore gives a uniformly random pair $r \ne s$. A collision happens iff $r \equiv s \pmod m$; for fixed $r$ at most $\lceil p/m \rceil - 1 \le (p-1)/m$ of the $p-1$ values $s \ne r$ qualify. Hence $\Pr[\text{collision}] \le \frac{(p-1)/m}{p-1} = \frac1m$. ∎

## Worked examples
**Division.** $m = 13$: $h(1000) = 1000 - 76\cdot13 = 12$. With $m = 16$ the keys 16, 32, 48, 80 all hash to 0 (their low 4 bits are 0000); with $m = 13$ they go to 3, 6, 9, 2.

**Multiplication, word version.** $m = 2^{10}$, $w = 32$, $s = \lfloor A\cdot 2^{32}\rfloor = 2654435769$, $k = 2500$:
```text
k · s = 6 636 089 422 500 = 1545 · 2^32 + 364 950 180      (r1 = 1545, r0 = 364 950 180)
h(k)  = r0 >> (32 − 10) = 364 950 180 >> 22 = 87
check with the real-number formula: 2500·A = 1545.0849…, ⌊1024 · 0.0849…⌋ = 87 ✓
```

**Universal.** $p = 23$, $m = 5$, $a = 7$, $b = 11$: $h(10) = ((70 + 11) \bmod 23) \bmod 5 = (81 \bmod 23) \bmod 5 = 12 \bmod 5 = 2$. Exhaustively over all $22 \cdot 23 = 506$ functions in $\mathcal H_{23,5}$, every pair of distinct keys collides under at most 84 of them: probability $84/506 \approx 0.166 \le 1/5$ ✓.

**Strings.** "ab" in radix 128: $97 \cdot 128 + 98 = 12514$, and $12514 \bmod 13 = 8$. For long strings evaluate by Horner's rule and reduce modulo $m$ (or $p$) after every step, $h \leftarrow (128h + c) \bmod m$, so intermediate values stay below $128m$.

## Complexity
O(1) per key for numeric keys; O(length) for strings.

Choosing a random member of $\mathcal H_{pm}$ costs $O(1)$ (two random numbers); evaluating it needs arithmetic on numbers up to $p^2$, so $p$ must fit the word size (or use 128-bit products, as here).

## When to use it
Always when you build a [hash table](#/chained_hash_table), [open-addressing table](#/open_addressing) or [perfect hash](#/perfect_hashing); universal hashing is mandatory for security-sensitive inputs (hash-flooding attacks) and for provable bounds.

Universal families are also the first level and the per-slot second level of [perfect hashing](#/perfect_hashing); stronger notions such as $k$-universal families, used for [message authentication](#/universal_auth_hash), appear in cryptography.

## In this implementation
Both multiplication variants, `UniversalHash` (128-bit arithmetic avoids overflow) and a collision counter. A statistical test checks that the observed collision probability is at most ≈ `1/m`.

The word-level variant uses $w = 64$ with the 64-bit golden-ratio constant `0x9E3779B97F4A7C15`, and string conversion wraps modulo $2^{64}$.

## Exam traps
- **Universal ≠ uniform.** Universality bounds only *pairwise* collision probability; it does not claim each key is uniformly distributed.
- **The randomness is in choosing $h$, once, before any key is seen.** Re-drawing $h$ per operation breaks the table.
- **$a \ne 0$** in $\mathcal H_{pm}$; with $a = 0$ every key would collide.
- **$p$ must exceed every key**, not just $m$; otherwise distinct keys can be congruent mod $p$.
- **A fixed hash function can always be defeated** by an adversary who knows it ($|U| > nm$ guarantees $n$ keys in one slot).
- **Division by $m = 2^p$ is poor; multiplication with $m = 2^p$ is fine** — do not swap these.

## Practice problems
1. Compute $h(k) = \lfloor m (kA \bmod 1) \rfloor$ for $k = 7$, $m = 100$, $A = 0.618034$.

   **Solution.** $7A = 4.326238$, fractional part $0.326238$, times 100 is $32.62$, so $h(7) = 32$.

2. With $m = 2^4$ and the division method, give three distinct keys that collide, and three keys that do *not* collide under $m = 13$ but do under $m = 16$.

   **Solution.** 5, 21, 37 all have low bits 0101: slot 5 for $m = 16$. Under $m = 13$ they map to 5, 8, 11 — distinct.

3. Show that the family of all functions $U \to \{0..m-1\}$ is universal, and explain why it is useless in practice.

   **Solution.** For a uniformly random function, $h(k)$ and $h(l)$ are independent and uniform, so $\Pr[h(k) = h(l)] = 1/m$. But describing one such function needs $|U| \lg m$ bits — as much as a direct-address table — so it cannot be stored or chosen efficiently.

4. In $\mathcal H_{pm}$ with $p = 7$, $m = 3$, how many of the 42 functions map keys 1 and 4 to the same slot? Check against the bound.

   **Solution.** The pairs $(r, s)$ with $r \ne s$ and $r \equiv s \pmod 3$ among $0..6$: for $r = 0$: $s \in \{3, 6\}$; $r = 1$: $\{4\}$; $r = 2$: $\{5\}$; $r = 3$: $\{0, 6\}$; $r = 4$: $\{1\}$; $r = 5$: $\{2\}$; $r = 6$: $\{0, 3\}$ — 10 pairs. By the bijection, 10 functions collide, probability $10/42 \approx 0.238 \le 1/3$ ✓.

5. An attacker sends 10 000 keys to a web server whose hash table uses $h(k) = k \bmod 1024$. How can they make every lookup slow, and how does universal hashing stop them?

   **Solution.** Send keys that are all congruent mod 1024 (e.g. multiples of 1024): they share one chain of length 10 000, and each lookup costs $\Theta(n)$. If the server draws $h$ at random from a universal family at start-up (and keeps it secret), any fixed key set has expected chain length $\le 1 + \alpha$, so the attacker cannot prepare a bad set in advance.
