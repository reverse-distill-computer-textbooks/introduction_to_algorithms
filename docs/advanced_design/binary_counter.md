# Amortized Analysis: Binary Counter

## What it is
**Amortized analysis** averages the cost of a *sequence* of operations, giving a bound per operation that holds even for the worst-case sequence (no probability involved). The `k`-bit binary counter is the book's showcase: a single `INCREMENT` may flip `k` bits (`0111…1 → 1000…0`), yet `n` increments cost only `O(n)` in total.

**The data structure.** An array $A[0..k-1]$ of bits holds $x = \sum_i A[i]\,2^i$, starting at $x = 0$. `INCREMENT` adds 1 modulo $2^k$. The cost of an operation is the number of bits it flips.

**What "amortized cost" means.** We assign each operation $i$ an amortized cost $\hat c_i$ such that for **every** sequence of $n$ operations $\sum_{i=1}^n \hat c_i \ge \sum_{i=1}^n c_i$ (the actual costs). Then $\sum \hat c_i$ is an upper bound on the true total, and $\max \hat c_i$ is a per-operation guarantee "on average over the worst sequence".

## How it works
Three methods prove the same bound:
1. **Aggregate**: bit `i` flips once every `2^i` increments, so the total is `Σ ⌊n/2^i⌋ < 2n`.
2. **Accounting**: charge **2 credits** per increment — 1 pays for setting a bit to 1, the other is stored on that bit to pay for resetting it to 0 later.
3. **Potential**: let `Φ` = number of 1-bits. An increment that resets `t` bits has actual cost `t + 1` and changes `Φ` by `1 − t`, so the amortized cost is `(t+1) + (1−t) = 2`.

```mermaid
flowchart LR
  a["0111"] -->|"INCREMENT: 3 resets + 1 set (cost 4)"| b["1000"]
  b -->|"cost 1"| c["1001"]
  c -->|"cost 2"| d["1010"]
```
Exact total after `n` increments: `2n − (number of 1-bits in n)`.

### Pseudocode
```text
INCREMENT(A, k)
  i = 0
  while i < k and A[i] == 1      // clear the run of trailing 1s
      A[i] = 0
      i = i + 1
  if i < k
      A[i] = 1                   // set the lowest 0 bit
  // actual cost = (number of 1s cleared) + (1 if a bit was set)
```

## The three methods in detail
**Aggregate method.** Compute the worst-case total $T(n)$ directly and divide by $n$. Bit $A[0]$ flips on every increment, $A[1]$ on every second, and in general $A[i]$ flips exactly $\lfloor n/2^i \rfloor$ times in the first $n$ increments (it flips whenever the count passes a multiple of $2^i$). So
$$T(n) = \sum_{i=0}^{k-1} \left\lfloor \frac{n}{2^i} \right\rfloor < n \sum_{i=0}^{\infty} \frac{1}{2^i} = 2n.$$
*Exact value (for $n < 2^k$).* Write $n = \sum_j b_j 2^j$. Then $\lfloor n/2^i \rfloor = \sum_{j \ge i} b_j 2^{j-i}$, and summing over $i$ gives $\sum_j b_j (2^j + 2^{j-1} + \dots + 1) = \sum_j b_j (2^{j+1} - 1) = 2n - s(n)$, where $s(n)$ is the number of 1-bits of $n$.

**Accounting method.** Charge each operation a fixed amount; when the charge exceeds the actual cost, the surplus is stored as *credit* on specific objects and spent later. The total credit must never become negative. Here: charge 2 per increment. Setting a bit to 1 uses 1 credit and leaves 1 credit on that bit. Every 1-bit therefore always carries one credit, which pays when the while-loop clears it. Each increment sets at most one bit, so the charge 2 always suffices, and credit = number of 1s ≥ 0.

**Potential method.** Define a potential $\Phi(D_i)$ of the data structure after operation $i$ and set $\hat c_i = c_i + \Phi(D_i) - \Phi(D_{i-1})$. The sum telescopes:
$$\sum_{i=1}^n \hat c_i = \sum_{i=1}^n c_i + \Phi(D_n) - \Phi(D_0),$$
so if $\Phi(D_n) \ge \Phi(D_0)$ for all $n$ the amortized costs bound the actual total. With $\Phi$ = number of 1-bits, $\Phi(D_0) = 0 \le \Phi(D_n)$. If increment $i$ clears $t_i$ bits it sets at most one, so $c_i \le t_i + 1$ and $\Delta\Phi \le 1 - t_i$, giving $\hat c_i \le 2$. (When the counter wraps from all-ones to zero, $c_i = t_i = k$ and $\Delta\Phi = -k$, so $\hat c_i = 0$.)

**Starting from a non-zero value.** If the counter starts with $b_0$ ones and ends with $b_n$ ones, the telescoping sum gives $\sum c_i \le 2n - b_n + b_0 \le 2n + k$, which is still $O(n)$ once $n = \Omega(k)$.

## Worked example
Eight increments on a 4-bit counter from 0000:

| n | value after | bits flipped $c_n$ | running total | Φ (ones) | $\hat c_n = c_n + \Delta\Phi$ |
|---|---|---|---|---|---|
| 1 | 0001 | 1 | 1 | 1 | 2 |
| 2 | 0010 | 2 | 3 | 1 | 2 |
| 3 | 0011 | 1 | 4 | 2 | 2 |
| 4 | 0100 | 3 | 7 | 1 | 2 |
| 5 | 0101 | 1 | 8 | 2 | 2 |
| 6 | 0110 | 2 | 10 | 2 | 2 |
| 7 | 0111 | 1 | 11 | 3 | 2 |
| 8 | 1000 | 4 | 15 | 1 | 2 |

Checks: aggregate $8 + 4 + 2 + 1 = 15$; formula $2\cdot 8 - s(8) = 16 - 1 = 15$; potential $\sum \hat c = 16 = 15 + \Phi(D_8) - \Phi(D_0) = 15 + 1$.

## Complexity
Amortized O(1) per increment; worst-case single operation Θ(k). (Allowing decrement too breaks it: alternating `+1/−1` around `2^k` costs Θ(k) each — a standard exercise.)

Total for $n$ increments from zero: exactly $2n - s(n) < 2n$ when $n < 2^k$. Space: $k$ bits.

## When to use it
Reasoning about [dynamic tables](#/dynamic_table), [Fibonacci heaps](#/fibonacci_heap), [disjoint-set forests](#/disjoint_set), and anything with an expensive-but-rare reorganisation step.

The same carry pattern drives the [logarithmic method](#/dynamic_binary_search), [binomial heaps](#/binomial_heap) (linking trees of equal rank is a carry) and the [bit-reversed counter](#/bit_reversal_counter); compare also the [multipop stack](#/multipop_stack).

## In this implementation
`BinaryCounter` records actual cost; `amortized_cost` uses the potential method; the tests prove `≤ 2` per increment and the exact `2n − popcount(n)` identity.

The class also has a `decrement` (borrowing mirror of increment) used by a test showing that alternating increment/decrement around a power of two costs Θ(k) flips per pair (2k = 20 for the 10-bit counter it uses, between 511 and 512).

## Exam traps
* **Amortized ≠ average case.** No probability is involved; the bound holds for every sequence.
* The accounting invariant must be stated: *each 1-bit holds one credit*. Without it the argument is incomplete.
* In the potential method you must check $\Phi(D_n) \ge \Phi(D_0)$; $\Phi$ = number of 1s works because it starts at 0 and is never negative.
* The amortized bound needs a starting state; from an arbitrary start add the initial potential ($\le k$).
* The bound is per *increment*. Adding DECREMENT or ADD(arbitrary value) destroys it.

## Practice problems
1. What is the exact number of bit flips for 20 increments starting at 0 (k large)?
   **Solution.** $20 = 10100_2$ has two 1-bits, so $2\cdot 20 - 2 = 38$. Aggregate check: $20 + 10 + 5 + 2 + 1 = 38$.
2. Show that charging only 1 credit per increment cannot work in the accounting method.
   **Solution.** The first two increments cost $1 + 2 = 3$ (0→1, then 1→10) but would be charged only 2, so credit would be negative after the second operation.
3. Would $\Phi$ = number of 0-bits give a constant amortized cost?
   **Solution.** No. An increment that clears $t$ ones and sets one bit increases the zeros by $t - 1$, so $\hat c = (t+1) + (t-1) = 2t$, which can be $\Theta(k)$. A good potential must *drop* during expensive operations.
4. A base-3 counter increments its lowest digit; a digit 2 becomes 0 with a carry. Each digit change costs 1. Bound the amortized cost.
   **Solution.** Let $\Phi$ = number of digits equal to 2. An increment that turns $t$ trailing 2s into 0s and then raises one digit by 1 costs $t + 1$; $\Phi$ drops by $t$ and rises by at most 1, so $\hat c \le (t+1) + (1 - t) = 2$. Aggregate check: digit $i$ changes $\lfloor n/3^i \rfloor$ times, total $< 1.5n$.
5. A 6-bit counter starts at 101111. Bound the cost of the next 4 increments with the potential method, then verify by simulation.
   **Solution.** $\Phi_0 = 5$, so total $\le 2\cdot 4 + \Phi_0 - \Phi_4$. Simulation: 101111→110000 (5 flips), →110001 (1), →110010 (2), →110011 (1): total 9, ending with $\Phi_4 = 4$. Bound: $8 + 5 - 4 = 9$ — tight here because every increment set a bit.
