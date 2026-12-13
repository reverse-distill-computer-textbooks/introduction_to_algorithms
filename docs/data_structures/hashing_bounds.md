# Hashing Bounds: Longest Chain & Probe Tails

## What it is
The expected cost of hashing is `O(1)`, but what about the *worst* slot or the *unlucky* operation? Problems 11-1 and 11-2 prove high-probability bounds for the two collision-resolution schemes; this module checks them by simulation.

"With high probability" (w.h.p.) means with probability at least $1 - 1/n^c$ for some constant $c > 0$. Both bounds use the same two tools: a **tail bound for one slot or one operation**, then a **union bound** ($\Pr[\bigcup A_i] \le \sum \Pr[A_i]$) over all $n$ slots or operations, and finally $E[X] \le k_0 + (\max X)\cdot\Pr[X > k_0]$ to turn the tail into an expectation.

**Learning outcomes.**
- Bound the probability that one slot receives $\ge k$ of $n$ uniformly hashed keys, and derive the $O(\lg n / \lg \lg n)$ longest-chain bound.
- Bound the probability that an open-addressing insertion needs more than $k$ probes when $\alpha \le 1/2$, and derive the $O(\lg n)$ longest-probe bound.
- Use the union bound and the "split the expectation" trick correctly.

## How it works
* **Chaining (Problem 11-2).** Hash `n` keys into `n` slots uniformly. The probability that a given slot gets `≥ k` keys is at most `C(n,k)(1/n)^k ≤ 1/k!`. Choosing `k = c·lg n / lg lg n` (for a suitable constant `c`) makes this `≤ 1/n²`, and a union bound over `n` slots shows the longest chain is **`O(lg n / lg lg n)` with probability ≥ `1 − 1/n`** — and this is tight (`Θ`). So the worst-case lookup of a random hash table is *not* `O(1)` but grows very slowly.
* **Open addressing (Problem 11-1).** With load factor `α = n/m ≤ 1/2` and uniform hashing, the probability that an unsuccessful search needs more than `k` probes is at most `α^k`; hence the longest probe sequence over all `n` insertions is `O(lg n)` w.h.p.

```mermaid
flowchart LR
  K["n keys"] --> T["n slots"] --> M["longest chain ≈ lg n / lg lg n"]
  A["α = ½"] --> P["P(> k probes) = αᵏ"] --> L["max probes = O(lg n)"]
```
Two-choice hashing ("power of two choices") improves the longest chain to `Θ(lg lg n)`.

## Derivation 1: longest chain with chaining
**One slot.** A slot receives $\ge k$ keys only if some $k$-subset of the keys all hash there. There are $\binom{n}{k}$ subsets, each succeeding with probability $(1/n)^k$:
```text
Pr[slot has ≥ k keys] ≤ C(n,k) / n^k ≤ (n^k / k!) / n^k = 1/k! ≤ (e/k)^k        (using k! ≥ (k/e)^k)
```
**Choosing $k_0$.** We want $(e/k_0)^{k_0} \le 1/n^2$, i.e. $k_0(\ln k_0 - 1) \ge 2\ln n$. Try $k_0 = c \ln n / \ln\ln n$:
```text
ln k0 = ln c + ln ln n − ln ln ln n
k0 (ln k0 − 1) = c ln n · (1 − (ln ln ln n − ln c + 1)/ln ln n)  ≥ 2 ln n
```
for, say, $c = 3$ and all sufficiently large $n$, because the bracket tends to 1. (Changing between $\ln$ and $\lg$ only changes the constant.)

**All slots.** $\Pr[\text{longest chain} \ge k_0] \le n \cdot n^{-2} = 1/n$.

**Expectation.** The longest chain $M$ is at most $n$, so $E[M] \le k_0 \cdot 1 + n \cdot \tfrac1n = k_0 + 1 = O(\lg n / \lg\lg n)$.

A matching lower bound (the longest chain is $\Omega(\lg n/\lg\lg n)$ w.h.p.) holds too, so the bound is tight. Concretely, the smallest $k$ with $1/k! \le 1/n^2$ is 10 for $n = 2^{10}$, 13 for $n = 2^{16}$ and 15 for $n = 2^{20}$ — the guaranteed bound grows extremely slowly, and real maxima are smaller still (see below).

## Derivation 2: longest probe sequence with open addressing
Assume uniform hashing (each probe sequence is a uniformly random permutation of the slots) and $n \le m/2$.

**One insertion.** It needs more than $k$ probes iff its first $k$ probes all hit occupied slots. When the table holds $n' < n$ keys, the $j$-th probe (given the previous $j-1$ were occupied) hits an occupied slot with probability $\frac{n'-j+1}{m-j+1} \le \frac{n'}{m} \le \alpha$. Hence
$$\Pr[\text{more than } k \text{ probes}] \le \alpha^k \le 2^{-k}.$$

**All insertions.** With $k = 2\lg n$: $\Pr[\text{one given insertion needs} > 2 \lg n] \le 2^{-2\lg n} = 1/n^2$; by the union bound over $n$ insertions, $\Pr[\text{longest} > 2\lg n] \le 1/n$.

**Expectation.** Let $X$ be the longest probe count. $E[X] = \sum_{k \ge 0} \Pr[X > k] \le 2\lg n + \sum_{k \ge 2\lg n} n\,2^{-k} = 2\lg n + 2n \cdot 2^{-2\lg n} = 2\lg n + 2/n$, so $E[X] = O(\lg n)$.

## Worked example (simulation)
**Chaining, $n$ keys into $n$ slots** (20 trials each, repository simulation):

| $n$ | $\lg n / \lg\lg n$ | average longest chain | $k_0$ from $1/k! \le 1/n^2$ |
|---|---|---|---|
| $2^{10} = 1024$ | 3.01 | 5.6 | 10 |
| $2^{14}$ | 3.68 | 7.0 | 12 |
| $2^{16}$ | 4.00 | 7.85 | 13 |

The observed maxima sit between the scale $\lg n/\lg\lg n$ and the proven bound, and grow very slowly: multiplying $n$ by 64 adds about 2 to the longest chain. The *average* chain is still exactly $\alpha = 1$.

**Open addressing, $\alpha = 1/2$**, empirical $\Pr[\text{probes} > k]$ for an unsuccessful search (4 000 trials, $m = 1024$):
```text
k:          1      2      3      4      5      6
observed: 0.501  0.253  0.121  0.061  0.031  0.015
α^k:      0.500  0.250  0.125  0.063  0.031  0.016
```
The tail is geometric, as derived. With $n = 1000$ insertions the bound says no insertion needs more than $2\lg 1000 \approx 20$ probes, except with probability $\le 1/1000$.

## Complexity
Expected `O(1)` per operation; longest chain `Θ(lg n / lg lg n)` w.h.p.; longest probe sequence `O(lg n)` w.h.p.

These are statements about one random table; with a [universal family](#/hash_functions) the same reasoning applies only partially — pairwise independence bounds expectations but not these tails, which need more independence (e.g. $\Theta(\lg n/\lg\lg n)$-wise independent hash functions).

## When to use it
Sizing hash tables for latency-critical systems (tail latency), justifying the load factor `α ≤ 0.75`, and as examples of the first-moment/union-bound technique ([balls and bins](#/probabilistic_analysis)). See [chaining](#/chained_hash_table) and [open addressing](#/open_addressing).

## In this implementation
Monte-Carlo experiments with the deterministic RNG: the longest-chain average stays between `lg n / lg lg n` and `3.5×` it for `n = 2⁸ … 2¹⁵`, and the probe tail matches `αᵏ` within 2 percentage points.

The probe-tail experiment fills a fraction $\alpha$ of the slots at random and then probes uniformly random slots (with replacement) until it finds an empty one, so $\Pr[> k] = \alpha^k$ exactly in expectation.

## Exam traps
- **The union bound adds probabilities; it does not multiply them.** $n$ events of probability $1/n^2$ give at most $1/n$.
- **$1/k!$ is a bound for "$\ge k$", obtained by counting $k$-subsets** — not the exact probability of exactly $k$ keys.
- **$O(\lg n/\lg\lg n)$ is about the maximum chain**, while the *expected* chain length is still $\alpha$.
- **The open-addressing tail needs $\alpha$ bounded away from 1**; for $\alpha \to 1$ the expected probes $1/(1-\alpha)$ blow up.
- **To get an expectation from a tail bound, you need an upper bound on the variable** (here $M \le n$, or a convergent tail sum).

## Practice problems
1. For $n = 1000$ keys in $n$ slots, bound the probability that a fixed slot gets at least 8 keys.

   **Solution.** $\le 1/8! = 1/40320 \approx 2.5 \times 10^{-5}$. A union bound over the 1000 slots gives $\Pr[\text{some slot} \ge 8] \le 0.025$.

2. With $\alpha = 1/4$, bound the probability that an insertion needs more than 5 probes, and the probability that one of $n = 1000$ insertions needs more than 10.

   **Solution.** $(1/4)^5 = 1/1024 \approx 9.8\times10^{-4}$. For 10 probes: $(1/4)^{10} \approx 9.5\times 10^{-7}$ per insertion; union bound $\le 1000 \times 9.5\times10^{-7} \approx 9.5 \times 10^{-4}$.

3. Using $\Pr[M \ge k_0] \le 1/n$ and $M \le n$, show $E[M] \le k_0 + 1$. Why is the trivial bound $M \le n$ good enough?

   **Solution.** $E[M] = E[M \mid M < k_0]\Pr[M < k_0] + E[M \mid M \ge k_0]\Pr[M \ge k_0] \le k_0 \cdot 1 + n \cdot (1/n)$. The bad event is so rare ($1/n$) that even the worst value $n$ contributes only 1.

4. Why does the open-addressing derivation require $n \le m/2$ and not just $n < m$?

   **Solution.** It needs $\alpha^k$ to be at most $n^{-2}$ for $k = O(\lg n)$, i.e. $\alpha$ bounded by a constant below 1. With $\alpha = 1 - 1/n$ (say) the per-insertion tail $\alpha^k$ is tiny only for $k = \Omega(n \lg n)$, so no logarithmic bound follows. Any constant $\alpha < 1$ would do, with $k = (2/\lg(1/\alpha))\lg n$; $1/2$ is a convenient choice.

5. In the chaining derivation, why do we need the stronger per-slot bound $1/n^2$ rather than $1/n$?

   **Solution.** The union bound multiplies by the number of slots $n$; a per-slot bound of $1/n$ would only give $\Pr[\text{some slot} \ge k_0] \le 1$, which is useless. $1/n^2$ leaves $1/n$ after the union bound.
