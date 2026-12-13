# Birthday Paradox, Balls & Bins, Streaks

## What it is
Section 5.4 applies probabilistic analysis to three problems that recur throughout hashing, load balancing and data-structure analysis.

**Toolkit used throughout.**
- *Indicator random variable:* $I\{A\} = 1$ if event $A$ occurs, else $0$; then $E[I\{A\}] = \Pr\{A\}$.
- *Linearity of expectation:* $E[\sum X_i] = \sum E[X_i]$, **even when the $X_i$ are dependent**. This is what makes counting pairs easy.
- *Geometric distribution:* if each independent trial succeeds with probability $p$, the expected number of trials up to and including the first success is $1/p$.
- *Exponential bound:* $1 + x \le e^x$ for all real $x$.
- *Union bound:* $\Pr\{A_1 \cup \dots \cup A_m\} \le \sum \Pr\{A_i\}$.

## How it works
**Birthday paradox.** With `k` people and `n = 365` days, `P(no shared birthday) = Π_{i<k} (1 − i/n)`. It drops below ½ at only **k = 23**. The indicator-variable argument gives expected colliding pairs `C(k,2)/n`, so `k ≈ √(2n)` suffices for a collision.

**Balls and bins / coupon collector.** Toss balls into `n` bins until each bin is non-empty. Waiting for the `i`-th new bin takes `n/(n−i+1)` tosses on average, so the expected total is `n·H_n ≈ n ln n`.

**Streaks.** The longest run of heads in `n` fair flips is `Θ(lg n)` in expectation.

```mermaid
flowchart TB
  P["probabilistic analysis"] --> B["birthday: collisions after ~√n draws"]
  P --> C["coupon collector: n ln n draws to fill all bins"]
  P --> S["streaks: longest run ≈ lg n"]
  B --> U["hash table collisions"]
  C --> U
```

## Birthday paradox in detail
Assume each of $k$ people has a birthday chosen uniformly and independently from $n$ days.

**Exact analysis.** Let $B_k$ be the event that the first $k$ birthdays are distinct. Person $i+1$ must avoid the $i$ days already used, so
$$\Pr\{B_k\} = \prod_{i=1}^{k-1}\left(1 - \frac{i}{n}\right) \le \prod_{i=1}^{k-1} e^{-i/n} = e^{-k(k-1)/(2n)}.$$
This is $\le 1/2$ once $k(k-1)/(2n) \ge \ln 2$, i.e. $k \ge \left(1 + \sqrt{1 + 8n \ln 2}\right)/2$, which is $22.99994\ldots$, so $k = 23$ for $n = 365$. The exact values:
```text
k                 : 10      22      23      40      57
P(shared birthday): 0.1169  0.4757  0.5073  0.8912  0.9901
```

**Indicator analysis.** For each pair $i < j$ let $X_{ij} = I\{i \text{ and } j \text{ share a birthday}\}$. $\Pr\{X_{ij} = 1\} = 1/n$ (fix $i$'s day; $j$ matches with probability $1/n$). With $X = \sum_{i<j} X_{ij}$,
$$E[X] = \binom{k}{2}\frac{1}{n} = \frac{k(k-1)}{2n}.$$
$E[X] \ge 1$ once $k(k-1) \ge 2n$, i.e. $k = 28$ for $n = 365$. The two thresholds (23 and 28) answer **different questions** (probability at least ½ versus expected count at least 1), but both are $\Theta(\sqrt{n})$.

## Balls and bins in detail
Toss balls independently and uniformly into $b$ bins.
- After $n$ tosses, the number of balls in a fixed bin is binomial with mean $n/b$.
- The number of tosses until a fixed bin receives a ball is geometric with $p = 1/b$, mean $b$.
- **Coupon collector:** split the process into stages; stage $i$ ($i = 1..b$) runs while exactly $i - 1$ bins are occupied. A toss ends stage $i$ with probability $(b - i + 1)/b$, so stage $i$ lasts $b/(b-i+1)$ tosses on average, and
$$E[\text{tosses to fill every bin}] = \sum_{i=1}^{b} \frac{b}{b-i+1} = b \sum_{t=1}^{b} \frac{1}{t} = b H_b = b(\ln b + O(1)).$$
For $b = 100$: $100 H_{100} \approx 518.7$ (versus $100 \ln 100 \approx 460.5$; the gap is the $O(1)$ term, about $0.577b$). The last few empty bins dominate: occupying the first half of the bins takes only $100(H_{100} - H_{50}) \approx 68.8$ tosses.

## Streaks in detail
Flip a fair coin $n$ times; let $L$ be the length of the longest run of consecutive heads.

**Upper bound, $E[L] = O(\lg n)$.** A run of length at least $r$ starting at position $i$ needs $r$ specific heads: probability $2^{-r}$. With $r = 2\lceil \lg n \rceil$ this is at most $1/n^2$, and by the union bound over at most $n$ starting positions, $\Pr\{L \ge 2\lceil \lg n\rceil\} \le 1/n$. Since $L \le n$ always,
$$E[L] \le 2\lceil \lg n \rceil \cdot 1 + n \cdot \frac{1}{n} = O(\lg n).$$

**Lower bound, $E[L] = \Omega(\lg n)$.** Cut the flips into $\lfloor n/s \rfloor$ disjoint blocks of length $s = \lfloor (\lg n)/2 \rfloor$. A block is all heads with probability $2^{-s} \ge 1/\sqrt{n}$, independently of other blocks. So
$$\Pr\{\text{no block is all heads}\} \le \left(1 - \tfrac{1}{\sqrt n}\right)^{\lfloor n/s \rfloor} \le e^{-\lfloor n/s \rfloor/\sqrt{n}},$$
which tends to 0 because $n/(s\sqrt{n}) = \sqrt{n}/s \to \infty$. Hence $L \ge s$ with probability close to 1, and $E[L] \ge s(1 - o(1)) = \Omega(\lg n)$.

**Where the threshold is.** The expected number of runs of length $\ge r$ that *start* at a given position is about $n 2^{-r}$; this crosses 1 at $r \approx \lg n$. Computed exactly, $E[L] \approx 9.30$ for $n = 1000$ (versus $\lg 1000 \approx 9.97$).

**Worked example ($n = 1024$).** Upper side: $\Pr\{L \ge 20\} \le 1024 \cdot 2^{-20} \approx 0.00098$ (the exact value is about $0.00048$). Lower side: $s = 5$, 204 blocks, $\Pr\{\text{no all-heads block}\} \le (31/32)^{204} \approx 0.0015$, so $L \ge 5$ with probability above $0.998$.

## Complexity
Closed-form formulas run in O(k); simulations are included to verify them.

Summary of the results: birthday collision after $\Theta(\sqrt n)$ draws; all $b$ bins filled after $b H_b = \Theta(b \lg b)$ tosses; longest run $\Theta(\lg n)$ in $n$ flips.

## When to use it
Sizing hash tables ([chained hashing](#/chained_hash_table)), estimating how many random IDs can be generated before a collision, load balancing, cache analysis.

The birthday bound is why a hash table with $m$ slots sees its first collision after about $\sqrt{m}$ keys, and why a $b$-bit hash or random ID is only safe up to about $2^{b/2}$ items. The coupon collector bound appears whenever a randomised process must "cover" every option, as in [random search](#/random_search) for an absent key. Indicator variables are the same tool used for the [hiring problem](#/hire_assistant) and for [randomized quicksort](#/randomized_quicksort).

## In this implementation
Exact birthday probability, smallest even-odds group, Monte-Carlo balls-and-bins and streak experiments, all with a deterministic RNG so the run log is reproducible.

In `python/algorithms/foundations/probabilistic_analysis.py`: `birthday_collision_probability(k, n)` multiplies the exact product, `smallest_group_for_even_odds(365)` returns 23, `expected_colliding_pairs` is $k(k-1)/(2n)$, `balls_until_all_bins_nonempty` simulates the coupon collector (the demo compares 2000 runs with $100 H_{100}$), and `longest_streak` is averaged over 500 runs of 1000 flips.

## Exam traps
- "23 people" is for **any** two sharing a birthday. Matching one particular day needs far more people.
- $E[X] \ge 1$ does not mean $\Pr\{X \ge 1\} \ge 1/2$; the indicator method gives the expected count, the product gives the probability.
- Linearity of expectation needs no independence, but the product formula for $\Pr\{B_k\}$ uses the independence of the birthdays.
- Coupon collector is $b H_b \approx b \ln b$, not $b$ and not $b^2$.
- In the streak upper bound, the union bound is over **starting positions**; forgetting the factor $n$ loses the result.

## Practice problems
**1.** A system assigns random 32-bit IDs. Roughly how many IDs give a 50% chance of a repeat?

**Solution.** $n = 2^{32}$. The bound gives $k \approx \sqrt{2n \ln 2} = 1.1774\sqrt{n} \approx 77\,163$. A direct computation of the exact product finds the threshold at $k = 77\,164$. So only about 77 000 IDs, despite 4.3 billion possibilities.

**2.** 1000 IDs are drawn uniformly from $10^6$ values. Compute the expected number of colliding pairs and estimate the probability of at least one collision.

**Solution.** $E[X] = \binom{1000}{2}/10^6 = 499\,500/10^6 = 0.4995$. Using $\Pr\{\text{no collision}\} \approx e^{-k(k-1)/(2n)} = e^{-0.4995}$, $\Pr\{\text{collision}\} \approx 1 - 0.607 = 0.393$; the exact product gives $0.3933$.

**3.** How many rolls of a fair die are needed on average to see all six faces?

**Solution.** Coupon collector with $b = 6$: $6 H_6 = 6\left(1 + \tfrac12 + \tfrac13 + \tfrac14 + \tfrac15 + \tfrac16\right) = 6 \cdot 2.45 = 14.7$.

**4.** 100 keys are hashed uniformly into 1000 slots. Give the expected number of colliding pairs and an upper bound on the probability that there is no collision at all.

**Solution.** $E[X] = \binom{100}{2}/1000 = 4950/1000 = 4.95$. $\Pr\{\text{no collision}\} = \prod_{i=1}^{99}(1 - i/1000) \le e^{-4.95} \approx 0.0071$ (the exact product is $0.0060$). Collisions are essentially certain even at load factor 0.1, which is why tables resolve collisions rather than avoid them.

**5.** In $n = 1000$ fair flips, what is the expected number of positions at which a run of at least 10 heads starts, counting a start at position $i$ only if position $i - 1$ is tails or $i = 1$? Compare with the simple estimate $(n - r + 1)2^{-r}$.

**Solution.** The simple estimate counts every window of 10 heads: $(1000 - 10 + 1)/2^{10} = 991/1024 \approx 0.968$. Requiring a tail just before the window multiplies all but the first window's probability by $1/2$: $2^{-10} + 990 \cdot 2^{-11} \approx 0.00098 + 0.4834 \approx 0.484$. So a run of 10 or more heads begins about $0.48$ times on average: the threshold $r \approx \lg n \approx 10$ is right where such runs become rare.
