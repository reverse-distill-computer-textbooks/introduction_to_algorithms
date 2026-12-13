# Waiting for an Elevator (Competitive Analysis)

## What it is
Most algorithms in this book are **offline**: the whole input is known beforehand. An **online algorithm** must make irrevocable decisions as the input arrives, without knowing the future. Chapter 27 of the 4th edition introduces **competitive analysis**: an online algorithm is *`c`-competitive* if for every input its cost is at most `c` times the cost of an optimal offline algorithm (plus a constant). The warm-up is a small, familiar dilemma.

**Definitions.** For a minimisation problem, online algorithm $A$ is **$c$-competitive** if there is a constant $\alpha$ with $\mathrm{cost}_A(I) \le c \cdot \mathrm{OPT}(I) + \alpha$ for every input $I$; **strictly** $c$-competitive if $\alpha = 0$. The **competitive ratio** of $A$ is the infimum of such $c$. It is a worst case over inputs, so it is natural to imagine an **adversary** who knows $A$ and picks the input that hurts it most.

## How it works
You arrive at the lobby and could climb the stairs (extra cost `k`, e.g. the time to walk up) or wait for the elevator, which arrives after an unknown time `a`. An offline algorithm that knows `a` pays `min(a, k)`. The online strategy **"wait up to time `θ`; if the elevator hasn't come, take the stairs"** costs `a` when `a ≤ θ` and `θ + k` otherwise.

* With `θ = k` the worst case is `a` slightly above `k`: the online cost is `2k` versus OPT `k`, a ratio of **2**; for `a ≤ k` the ratio is 1.
* With `θ < k` or `θ > k` the worst ratio is larger (`(θ+k)/θ` or `(θ+k)/k`).
* No deterministic strategy beats 2 (an adversary releases the elevator right after you commit).

This is exactly the **ski-rental problem** (rent for `k` days, or buy) and the same pattern as the [secretary / online hiring](#/online_hiring) problem.

```mermaid
flowchart LR
  t0["arrive"] --> W["wait …"] --> Q{"elevator came?"}
  Q -- "yes (a ≤ k)" --> R(["ride: cost a  (optimal)"])
  Q -- "no, time k reached" --> S(["take stairs: cost 2k  vs OPT k"])
```

### The strategy and its ratio, derived
Model (as in the code): waiting costs 1 per unit of time, riding the elevator costs nothing extra once it arrives, the stairs cost $k$. The only thing an online algorithm observes is "the elevator has not come yet", so every deterministic algorithm is a threshold rule $\text{WAIT}(\theta)$ for some $\theta \in [0, \infty]$:
```text
WAIT(θ):  t = 0
  while elevator not here:
      if t = θ: take the stairs; stop      // total cost θ + k
      wait one more instant; t = t + dt
  ride the elevator                         // total cost a
```
Ratio as a function of $a$, with $\mathrm{OPT}(a) = \min(a, k)$:
* $a \le \theta$: online $= a$, ratio $a / \min(a,k) \le \max(1, \theta/k)$ (equals 1 if $\theta \le k$).
* $a > \theta$: online $= \theta + k$, ratio $(\theta + k)/\min(a, k)$, largest when $a$ is just above $\theta$, i.e. $(\theta + k)/\min(\theta, k)$.

So $R(\theta) = (\theta + k)/\min(\theta, k)$, which is $1 + k/\theta$ for $\theta \le k$ (decreasing) and $1 + \theta/k$ for $\theta \ge k$ (increasing). The minimum is at $\theta = k$: $R(k) = 2$. **Break-even principle:** stop paying the recurring cost exactly when what you have paid equals the one-time cost.

**Lower bound.** Given any deterministic algorithm, i.e. any $\theta$, the adversary makes the elevator arrive just after $\theta$. The algorithm pays $\theta + k$, OPT pays $\min(\theta, k)$, and $(\theta + k)/\min(\theta, k) \ge 2$ (if $\theta \le k$, numerator $\ge 2\theta$; if $\theta \ge k$, numerator $\ge 2k$). So 2 is the best deterministic ratio, and $\theta = k$ achieves it. ($\theta = \infty$, "always wait", and $\theta = 0$, "always walk", both have unbounded ratio.)

**Discrete ski rental.** Renting costs 1 per day, buying costs $B$ (integer); you learn each morning whether you ski today. "Rent $B-1$ days, buy on day $B$" costs $d$ if you ski $d < B$ days and $2B - 1$ otherwise, against $\mathrm{OPT} = \min(d, B)$: ratio $2 - 1/B$, optimal among deterministic strategies.

**Randomisation helps** against an *oblivious* adversary (who fixes $a$ without seeing your coin flips): drawing the threshold from a suitable distribution gives expected ratio $e/(e-1) \approx 1.582$, and that is optimal for randomised algorithms (companion material, a classical result of Karlin et al.). Practice problem 3 shows the effect on the smallest case.

## Worked example
Stairs cost $k = 10$ minutes.

| arrival $a$ | OPT | WAIT(10) | ratio | WAIT(5) | ratio |
|---|---|---|---|---|---|
| 3 | 3 | 3 | 1 | 3 | 1 |
| 5 | 5 | 5 | 1 | 5 | 1 |
| 5.01 | 5.01 | 5.01 | 1 | 15 | **2.99** |
| 10 | 10 | 10 | 1 | 15 | 1.5 |
| 10.01 | 10 | 20 | **2.00** | 15 | 1.5 |
| 100 | 10 | 20 | 2 | 15 | 1.5 |

WAIT(5) has worst ratio $(5 + 10)/5 = 3$, approached as $a \downarrow 5$; WAIT(10) never exceeds 2. With $k = 1$ the module's grid search reports exactly these shapes: ratio 11 at $\theta = 0.1$, 3 at $\theta = 0.5$, 2 at $\theta = 1$, 3 at $\theta = 2$, 11 at $\theta = 10$ — symmetric because $R(\theta) = 1 + k/\theta$ below $k$ and $1 + \theta/k$ above.

## Complexity
Constant time per decision; competitive ratio 2.

## When to use it
Rent-or-buy decisions, deciding when to power down an idle disk or radio (break-even strategies), TCP-timeout design, and as the entry point to analysing [online caching](#/online_caching).

## In this implementation
The competitive ratio is measured numerically over a fine grid of arrival times, confirming ratio 2 at `θ = k` and strictly worse ratios at other thresholds. `online_cost(a, θ, k)` and `offline_cost(a, k)` implement the two cost formulas; `worst_ratio` scans $a \in [0, 20k]$ in steps of $k/200$ and also includes the limit value $(\theta + k)/\min(\theta, k)$, which the grid can only approach.

## Exam traps
* The competitive ratio compares with the **offline optimum on the same input**, not with the average case or with another online algorithm.
* The worst case for WAIT($\theta$) is the elevator arriving *just after* you give up, not "never arriving" (then OPT also pays $k$, ratio $1 + \theta/k$).
* $c$-competitive allows an additive constant; say "strictly" when you mean none.
* The randomised bound $e/(e-1)$ holds only against an oblivious adversary; an adaptive adversary that sees your choice reduces you to the deterministic bound 2.

## Practice problems
1. Stairs take $k = 6$. Compute the worst-case ratio of WAIT(4) and WAIT(9), and the arrival times that cause them.
   **Solution.** WAIT(4): $\theta < k$, worst ratio $(4 + 6)/4 = 2.5$ as $a \downarrow 4$. WAIT(9): $\theta > k$, worst ratio $(9 + 6)/6 = 2.5$ as $a \downarrow 9$ (OPT walks: 6). Both lose to WAIT(6), ratio 2.
2. In discrete ski rental with $B = 10$, compute the ratio of "rent 9 days, buy on day 10" and of "rent 4 days, buy on day 5".
   **Solution.** First: skiing $d \ge 10$ days costs $9 + 10 = 19$ against 10 → ratio 1.9 $= 2 - 1/B$; for $d < 10$ the ratio is 1. Second: skiing exactly 5 days costs $4 + 10 = 14$ against $\mathrm{OPT} = 5$ → 2.8, the worst case.
3. Ski rental with $B = 2$. Show that the best deterministic ratio is $3/2$, and find a randomised strategy with expected ratio $4/3$.
   **Solution.** Deterministic: buy on day 1 (ratio 2 if you ski once), or rent day 1 and buy on day 2 (cost 3 vs 2 if you ski $\ge 2$ days → 1.5). Never buying is unbounded. Randomised: buy on day 1 with probability $p$, otherwise rent on day 1 and buy on day 2. Skiing 1 day: $E = 2p + (1 - p) = 1 + p$ vs OPT 1. Skiing $\ge 2$ days: $E = 2p + 3(1 - p) = 3 - p$ vs OPT 2. Equalise $1 + p = (3 - p)/2$: $p = 1/3$, expected ratio $4/3 < 3/2$.
4. Why is "always take the stairs" not competitive even though it never pays more than $k$?
   **Solution.** If the elevator arrives at $a = \varepsilon$, OPT pays $\varepsilon$ and the stairs cost $k$; the strict ratio $k/\varepsilon$ is unbounded as $\varepsilon \to 0$. (An additive constant $\alpha \ge k$ would hide this, which is why a one-shot decision like this is judged by the strict ratio, or with $k$ treated as part of the input.)
