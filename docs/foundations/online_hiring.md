# Online Hiring (Secretary Problem)

## What it is
Section 5.4.4 considers a hiring decision that must be made **immediately** after each interview: you want to hire the single best of `n` candidates presented in random order and cannot go back. The strategy `ON-LINE-MAXIMUM(k, n)` is the classic **secretary problem** solution.

**Model.** The $n$ candidates have distinct scores, and they arrive in a uniformly random order (each of the $n!$ orders equally likely). After interviewing candidate $i$ you know only how candidates $1..i$ compare with each other, and you must hire $i$ now or reject them forever. You hire exactly once. The goal is to **maximise the probability of hiring the best candidate**. This differs from the [hiring problem](#/hire_assistant), which hires repeatedly and asks for the expected *number* of hires.

## How it works
1. Interview and **reject** the first `k` candidates; remember the best score `bestscore` seen.
2. Hire the first later candidate whose score exceeds `bestscore`.

```mermaid
flowchart LR
  A["first k candidates<br/>(observe only)"] --> B["remember best score"]
  B --> C["next candidates:<br/>hire first one who beats it"]
```
The best candidate is hired when the best of all `n` appears after position `k` and the best of the first `i−1` lies in the first `k`. This gives probability `(k/n) Σ_{i=k+1}^{n} 1/(i−1) ≈ (k/n) ln(n/k)`, maximised at `k = n/e` with value **1/e ≈ 0.368**.

```text
ON-LINE-MAXIMUM(k, n)
  bestscore = -∞
  for i = 1 to k                        // learning phase: never hire
      bestscore = max(bestscore, score(i))
  for i = k+1 to n                      // decision phase
      if score(i) > bestscore: return i // first candidate better than all before
  return n                              // nobody qualified: forced to take the last
```

## Correctness (the success probability)
Let $S$ be the event that the best candidate is hired, and $S_i$ the event that it happens at position $i$. These are disjoint, so $\Pr\{S\} = \sum_i \Pr\{S_i\}$.

- For $i \le k$: nobody is hired in the learning phase, so $\Pr\{S_i\} = 0$.
- For $i > k$: $S_i$ happens exactly when (a) the best candidate is at position $i$, **and** (b) no candidate at positions $k+1..i-1$ beats $bestscore$, i.e. the best of the first $i-1$ candidates sits in the first $k$ positions.

$\Pr\{a\} = 1/n$. Given (a), the first $i-1$ positions hold a uniformly random arrangement of the other candidates, so the maximum of them is equally likely to be at any of those $i-1$ positions: $\Pr\{b \mid a\} = k/(i-1)$. (Event (b) depends only on the relative order of positions $1..i-1$, which is independent of what sits at position $i$.) Hence
$$\Pr\{S\} = \sum_{i=k+1}^{n} \frac{1}{n} \cdot \frac{k}{i-1} = \frac{k}{n} \sum_{t=k}^{n-1} \frac{1}{t} = \frac{k}{n}\left(H_{n-1} - H_{k-1}\right) \quad (k \ge 1).$$

**Bounding the sum by integrals.** Since $1/t$ is decreasing, $\int_k^n \frac{dx}{x} \le \sum_{t=k}^{n-1} \frac{1}{t} \le \int_{k-1}^{n-1} \frac{dx}{x}$, so
$$\frac{k}{n} \ln \frac{n}{k} \;\le\; \Pr\{S\} \;\le\; \frac{k}{n} \ln \frac{n-1}{k-1}.$$

**Choosing $k$.** Maximise the lower bound $g(k) = \frac{k}{n}(\ln n - \ln k)$ over real $k$: $g'(k) = \frac{1}{n}(\ln n - \ln k - 1) = 0$ gives $\ln k = \ln n - 1$, i.e. $k = n/e$, and $g(n/e) = \frac{1}{e} \cdot 1 = 1/e$. So with $k \approx n/e$ the success probability is at least about $1/e \approx 0.368$, **for every $n$**, even though a blind guess succeeds with probability only $1/n$. (It is also known that no strategy does asymptotically better, but that optimality proof is beyond this section.)

## Worked examples
**$n = 4$, $k = 1$, by enumeration and by formula.** Formula: $\frac{1}{4}(H_3 - H_0) = \frac{1}{4}\left(1 + \frac12 + \frac13\right) = \frac{1}{4} \cdot \frac{11}{6} = \frac{11}{24} \approx 0.458$. Enumeration: the best (rank 4) is at position 1 in 6 of the 24 orders, always lost. At position 2 (6 orders) it is always hired, since it beats candidate 1. At position 3 (6 orders) it is hired iff candidate 1 beats candidate 2, which happens in 3 of them. At position 4 (6 orders) it is hired iff candidate 1 is the best of positions 1..3, in 2 of them. Total $6 + 3 + 2 = 11$ of 24. ✓

**$n = 10$, exact probabilities for every $k$** (using $\Pr\{S\} = 1/n$ for $k = 0$, which hires the first candidate):
```text
k  :  0      1      2      3      4      5      6      7      8      9
P  : 0.100  0.283  0.366  0.399  0.398  0.373  0.327  0.265  0.189  0.100
```
The best is $k = 3$ with $\Pr\{S\} = 3349/8400 \approx 0.3987$; $n/e \approx 3.68$. For $n = 100$ the best is $k = 37$ (exact $0.3710$, while the approximation $(k/n)\ln(n/k)$ gives $0.3679$). The curve is flat near the optimum, so rounding $n/e$ either way costs little.

## Complexity
Θ(n) time, O(1) space. Success probability tends to `1/e`.

## When to use it
Any optimal-stopping decision with irrevocable choices: hiring, apartment hunting, selling an asset, choosing a parking spot. It prefigures the competitive analysis of [online algorithms](#/elevator).

It is also a clean example of **probabilistic analysis over a random input order**: the same "is element $i$ the maximum of the first $i$?" events, each with probability $1/i$, drive the [hiring problem](#/hire_assistant) and the analysis of [random permutations](#/random_permutation). If the order is chosen by an adversary, every deterministic strategy can be forced to fail, which is why the random-order assumption (or randomising the order yourself) is essential.

## In this implementation
`online_maximum` returns the hired index; `success_rate` runs a Monte-Carlo experiment (the demo sweeps `k` and shows the peak near `n/e`).

In `python/algorithms/foundations/online_hiring.py`, indices are 0-based, `bestscore` starts at 0 (scores are positive), and if no later candidate beats the first $k$ the function returns `n − 1`, the last candidate, as in the pseudocode. `success_rate` shuffles $1..n$ with the deterministic `Rng` and counts how often the returned candidate has score $n$; the demo uses $n = 100$, 20 000 trials and $k \in \{0, 5, 20, 37, 60, 90\}$.

## Exam traps
- The optimal cutoff is $k \approx n/e \approx 0.37n$, not $n/2$, and the success probability tends to $1/e$, not $1/2$ or $0$.
- The rule compares later candidates with the best of the **first $k$ only**; that best is never hired.
- The factor $k/(i-1)$ is the probability that the best of the first $i-1$ lies among the first $k$, not among the first $i-1$.
- The analysis needs a uniformly random arrival order; it says nothing about adversarial orders.
- Success probability is not the expected rank of the hire; other objectives give other cutoffs.

## Practice problems
**1.** For $n = 5$, compute $\Pr\{S\}$ for $k = 2$ exactly.

**Solution.** $\frac{2}{5}\left(\frac12 + \frac13 + \frac14\right) = \frac{2}{5} \cdot \frac{13}{12} = \frac{13}{30} \approx 0.433$, the best value for $n = 5$ ($k = 1$ gives $5/12$, $k = 3$ gives $7/20$).

**2.** Show that $k = n - 1$ succeeds with probability $1/n$, the same as hiring a random candidate.

**Solution.** The formula gives $\frac{n-1}{n} \cdot \frac{1}{n-1} = \frac{1}{n}$. Directly: only position $n$ can be hired, and the best is there with probability $1/n$; in that case it beats everyone before it, so it is hired.

**3.** With cutoff $k$, what is the probability that the decision phase finds nobody and the strategy is forced to take the last candidate?

**Solution.** Nobody beats $bestscore$ exactly when the overall best is among the first $k$, which has probability $k/n$. For $k = n/e$ that is about $0.37$, so the forced last pick is common, and it is the best candidate only if the best is last, which cannot happen in this case.

**4.** Using the integral bounds, show that for $n = 100$, $k = 37$ the success probability lies between 0.367 and 0.375.

**Solution.** Lower: $0.37 \ln(100/37) = 0.37 \times 0.9943 \approx 0.3679$. Upper: $0.37 \ln(99/36) = 0.37 \times 1.0116 \approx 0.3743$. The exact value $0.3710$ lies in between.

**5.** Explain why $\Pr\{b \mid a\} = k/(i-1)$ does not depend on where the overall best candidate is, as long as it is at position $i$.

**Solution.** Conditioned on the best being at position $i$, the remaining $n - 1$ candidates are in uniformly random order over the other positions. The best among positions $1..i-1$ is therefore equally likely to be at each of those $i - 1$ positions, and $k$ of them are in the learning phase. Nothing about positions after $i$ matters, because the decision at $i$ is made before seeing them.
