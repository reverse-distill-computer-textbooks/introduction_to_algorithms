# Probabilistic Counting

## What it is
A `b`-bit counter normally counts only to `2ᵇ − 1`. Problem 5-1 shows how to count much further with a **randomised** counter that stores a small index `i` representing the value `nᵢ` — the idea of Robert Morris (1978), used for approximate event counting in network routers, databases and sketching.

**Setting.** Fix an increasing sequence $0 = n_0 < n_1 < n_2 < \dots$ of representable values. The register stores only an index $i$; the counter "means" $n_i$. Each `INCREMENT` call should, on average, raise the represented value by exactly 1. The question is the trade-off between register size (how far $i$ must go to represent $n$) and accuracy (the variance of $n_i$ after $n$ calls).

## How it works
The counter holds `i` (initially 0). `INCREMENT` advances `i` to `i+1` with probability `1/(nᵢ₊₁ − nᵢ)` and otherwise does nothing. The estimate is `nᵢ`.

**Unbiased:** the expected increase of the estimate per call is `(nᵢ₊₁ − nᵢ)·1/(nᵢ₊₁ − nᵢ) = 1`, so `E[nᵢ] = n` after `n` increments (indicator variables and linearity of expectation).

**Variance** depends on the spacing: with `nᵢ = 100i` the variance after `n` increments is `99n` (standard deviation ≈ `10√n`). With `nᵢ = 2ⁱ − 1` (Morris's choice) the register needs only `lg lg n` bits but the variance is about `n²/2`.

```mermaid
flowchart LR
  I["increment"] --> C{"coin: probability 1/(n_{i+1}−n_i)"}
  C -- heads --> U["i ← i+1"]
  C -- tails --> S["unchanged"]
```

```text
PROB-INCREMENT()                  // register i, value sequence n_0 < n_1 < ...
  gap = n[i+1] − n[i]
  with probability 1/gap: i = i + 1
ESTIMATE()
  return n[i]
```
For Morris's sequence $n_i = 2^i - 1$ the gap is $2^i$, so the coin is "$i$ fair coin flips all heads", which needs only random bits and no division.

## Analysis of the Morris counter
Let $X_n$ be the register after $n$ increments ($X_0 = 0$) and $Y_n = 2^{X_n}$. The estimate is $Y_n - 1$.

**Mean.** Given $X_n = i$, the register rises with probability $2^{-i}$:
$$E[Y_{n+1} \mid X_n = i] = 2^{-i} \cdot 2^{i+1} + (1 - 2^{-i}) \cdot 2^{i} = 2^i + 1.$$
Taking expectations, $E[Y_{n+1}] = E[Y_n] + 1$, so $E[Y_n] = n + 1$ and $E[\text{estimate}] = n$.

**Variance.** Similarly
$$E[Y_{n+1}^2 \mid X_n = i] = 2^{-i} \cdot 4^{i+1} + (1 - 2^{-i}) \cdot 4^{i} = 4^i + 3 \cdot 2^i,$$
so $E[Y_{n+1}^2] = E[Y_n^2] + 3(n+1)$, giving $E[Y_n^2] = 1 + \frac{3n(n+1)}{2}$. Therefore
$$\operatorname{Var}[\text{estimate}] = E[Y_n^2] - (n+1)^2 = \frac{n(n-1)}{2}.$$
The standard deviation is about $n/\sqrt{2}$: a **relative** error of about 71% that does not shrink as $n$ grows.

**Register size.** $E[2^{X_n}] = n + 1$ and, by Jensen's inequality, $E[X_n] \le \lg(n+1)$, so the register holds about $\lg n$, which fits in about $\lg \lg n$ bits.

**Tuning accuracy.** Two standard fixes (companion material):
- *Smaller base.* Use $n_i = (a^i - 1)/(a - 1)$ with $1 < a < 2$ (advance with probability $a^{-i}$). The same calculation gives an unbiased estimate with variance $\frac{(a-1)\,n(n-1)}{2}$, i.e. relative standard deviation about $\sqrt{(a-1)/2}$, while the register grows to about $\log_a(n(a-1))$.
- *Averaging.* The mean of $t$ independent counters is still unbiased and has $1/t$ of the variance.

## Worked examples
**Exact distribution after 3 increments (Morris).** Increment 1 always fires ($X = 1$). Increment 2 fires with probability ½: $X = 2$ or stays 1. Increment 3 fires with probability $\tfrac14$ from $X = 2$ and $\tfrac12$ from $X = 1$:
```text
P(X=1) = 1/2 · 1/2           = 1/4    estimate 1
P(X=2) = 1/2 · 1/2 + 1/2 · 3/4 = 5/8    estimate 3
P(X=3) = 1/2 · 1/4           = 1/8    estimate 7
mean     = 1/4 + 15/8 + 7/8                 = 3       (= n)
E[est²]  = 1/4 + 9·5/8 + 49/8 = 2/8 + 45/8 + 49/8 = 12
variance = 12 − 9                           = 3       (= n(n−1)/2 = 3·2/2)
```

**Memory for a billion events.** Exact counting to $10^9$ needs 30 bits. A Morris counter reaches $X \approx \lg 10^9 \approx 29.9$, a 5-bit register, with relative error about 71%. With $a = 1.1$ the register reaches about 193 (8 bits) with relative standard deviation $\sqrt{0.05} \approx 22\%$; with $a = 1.02$ about 849 (10 bits) and about 10%.

## Complexity
`O(1)` time and `O(lg n)` or `O(lg lg n)` bits per counter.

Each increment also consumes randomness: a Morris increment from register $i$ needs up to $i \approx \lg n$ random bits (or one random number compared with $2^{-i}$).

## When to use it
Counting very many events in limited memory (packet counters, frequency sketches, HyperLogLog's cousin ideas), where a relative error of tens of percent is acceptable.

The analysis is a good exercise in conditional expectation: write the expected next value given the current state, then take expectations to get a recurrence. The same "expected change per step" idea underlies the [hiring problem](#/hire_assistant) and the potential-function method of [amortized analysis](#/dynamic_table).

## In this implementation
`Counter::linear()` and `Counter::morris()`; tests confirm unbiasedness and the `99n` variance by simulation with fixed seeds, and that the Morris register stays under 25 after 10⁵ increments. Related analysis: [hiring problem](#/hire_assistant).

In `python/algorithms/foundations/probabilistic_counting.py`, `Counter(values)` takes the sequence as a function `i ↦ n_i`; `increment` draws a 64-bit random number and advances when it is divisible by the gap, which for power-of-two gaps is exactly probability $1/\text{gap}$ (for other gaps it is high by less than $2^{-64}$, assuming uniform 64-bit outputs). `simulate` returns the sample mean and variance over many runs; the demo uses $n = 1000$ increments and 4000 runs per scheme, then runs one Morris counter for $10^6$ increments.

## Exam traps
- The answer is $n_i$, not $i$. Reporting the register is off by an exponential.
- The advance probability depends on the **current** gap $n_{i+1} - n_i$, so it changes as the counter grows.
- Unbiased does not mean accurate: the Morris estimate has standard deviation about $0.71n$.
- $E[2^X] = n + 1$ does not mean $E[X] = \lg(n+1)$; expectation does not commute with nonlinear functions.
- The variance recurrence needs $E[Y^2]$, not just $E[Y]^2$.

## Practice problems
**1.** Give the exact distribution of the Morris estimate after 2 increments and check the mean and variance formulas.

**Solution.** The first increment always fires; the second fires with probability ½. Estimate 1 or 3, each with probability ½. Mean $2 = n$. $E[\text{est}^2] = (1 + 9)/2 = 5$, variance $5 - 4 = 1 = 2 \cdot 1/2$. ✓

**2.** Which base $a$ gives a relative standard deviation of about 10% for large $n$, and how many register bits are then needed for $n = 10^9$?

**Solution.** $\sqrt{(a-1)/2} = 0.1$ gives $a - 1 = 0.02$, $a = 1.02$. The register reaches about $\log_{1.02}(10^9 \cdot 0.02) = \ln(2 \times 10^7)/\ln 1.02 \approx 16.81/0.0198 \approx 849$, so 10 bits, versus 30 for an exact counter.

**3.** Ten independent Morris counters each see the same $n$ events, and you report the average of their estimates. What are the mean and the standard deviation for $n = 10\,000$?

**Solution.** Each estimate has mean $n$ and variance $n(n-1)/2 \approx 5 \times 10^7$. Averaging 10 independent copies keeps the mean $10\,000$ and divides the variance by 10: about $5 \times 10^6$, standard deviation about $2236$, i.e. 22% instead of 71%.

**4.** Show that with any sequence the estimate after exactly one increment equals $n_1$ with probability $1/n_1$ and $0$ otherwise, and check that its mean is 1.

**Solution.** From $i = 0$ the gap is $n_1 - n_0 = n_1$, so the register advances with probability $1/n_1$, giving estimate $n_1$; otherwise the estimate stays $n_0 = 0$. Mean $n_1 \cdot (1/n_1) = 1$. For Morris, $n_1 = 1$ and the first increment is deterministic.

**5.** Derive $E[Y_n^2] = 1 + 3n(n+1)/2$ from the one-step identity $E[Y_{n+1}^2] = E[Y_n^2] + 3E[Y_n]$.

**Solution.** The conditional formula $4^i + 3 \cdot 2^i$ gives $E[Y_{n+1}^2] = E[Y_n^2] + 3E[Y_n] = E[Y_n^2] + 3(n+1)$. Starting from $E[Y_0^2] = 1$ and summing, $E[Y_n^2] = 1 + 3\sum_{t=0}^{n-1}(t+1) = 1 + 3 \cdot \frac{n(n+1)}{2}$.
