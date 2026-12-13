# Hiring Problem & Indicator Variables

## What it is
The hiring problem is CLRS's vehicle for **probabilistic analysis**. You interview `n` candidates one at a time and hire any candidate better than the current best. Interviewing is cheap, hiring is expensive — what is the total hiring cost?

**Model.** Candidates $1..n$ arrive in some order; any two can be compared, and all qualities are distinct. Interviewing costs $c_i$ per candidate, hiring costs $c_h$ (with $c_h \gg c_i$). If $m$ people are hired, the cost is $\Theta(n c_i + m c_h)$; the interview part is fixed, so the question is the number of hires $m$.

## How it works
```mermaid
flowchart LR
  C["next candidate"] --> Q{"better than best so far?"}
  Q -- yes --> H["hire (cost c_h)"] --> C
  Q -- no --> C
```
Let `Xᵢ` be the indicator that candidate `i` is hired. Candidate `i` is the best of the first `i` with probability `1/i` if the order is uniformly random, so

`E[X] = Σ 1/i = H_n = ln n + O(1)`.

So the expected hiring cost is `O(c_h ln n)` rather than `O(c_h n)`. The worst case (candidates arriving in increasing quality) still hires everyone — randomising the input order, see [random permutation](#/random_permutation), turns the worst case into an expectation.

### Pseudocode
```text
HIRE-ASSISTANT(candidates in arrival order 1..n)
  best = 0                          # a dummy candidate worse than everyone
  for i = 1 to n
      interview candidate i         # cost c_i
      if candidate i is better than best
          best = i
          hire candidate i          # cost c_h

RANDOMIZED-HIRE-ASSISTANT(candidates)
  randomly permute the candidates   # uniform over all n! orders
  HIRE-ASSISTANT(permuted list)
```
Invariant (trivial but worth stating): after iteration $i$, `best` is the best of the first $i$ candidates. So candidate $i$ is hired **iff it is the best among the first $i$** — a *record* (left-to-right maximum) of the sequence.

## The analysis tool: indicator random variables
For an event $A$, the **indicator** $I\{A\}$ is 1 if $A$ occurs and 0 otherwise.

**Lemma.** $E[I\{A\}] = \Pr\{A\}$. *Proof:* $E[I\{A\}] = 1\cdot\Pr\{A\} + 0\cdot\Pr\{\bar A\} = \Pr\{A\}$.

**Linearity of expectation.** $E[\sum_i X_i] = \sum_i E[X_i]$ for *any* random variables — no independence needed. This is why the method works: a complicated count is written as a sum of indicators whose probabilities are easy.

**Expected hires.** Let $X_i = I\{\text{candidate } i \text{ is hired}\}$ and $X = \sum_{i=1}^n X_i$. In a uniformly random order, each of the first $i$ candidates is equally likely to be the best of those $i$, so $\Pr\{X_i = 1\} = 1/i$. Therefore
$$E[X] = \sum_{i=1}^{n} \frac1i = H_n.$$

**Bounding $H_n$** (compare the sum with $\int dx/x$, since $1/x$ is decreasing):
$$\ln(n+1) = \int_1^{n+1}\frac{dx}{x} \le H_n \le 1 + \int_1^{n}\frac{dx}{x} = 1 + \ln n .$$
So $E[X] = \ln n + O(1)$ and the expected hiring cost is $O(c_h \ln n)$; the total is $\Theta(n c_i + c_h \ln n)$ in expectation.

## Worked example
**One concrete order.** Candidate qualities in arrival order $[3, 1, 5, 4, 6, 2]$ (6 is best). Records: 3 (first), 5, 6 — **3 hires**. With $c_i = 1$, $c_h = 20$ the cost is $6\cdot 1 + 3\cdot 20 = 66$. The adversarial order $[1,2,3,4,5,6]$ hires 6 times (cost 126); the order $[6, \dots]$ hires once (cost 26).

**Expectation for $n = 4$.** $E[X] = 1 + \tfrac12 + \tfrac13 + \tfrac14 = \tfrac{25}{12} \approx 2.083$. Brute-force check: summing the hires over all $4! = 24$ arrival orders gives 50, and $50/24 = 25/12$. ✓

**Scale.** $H_{10} \approx 2.929$, $H_{100} \approx 5.187$: with 100 random candidates you expect about 5 hires, versus 100 in the worst case.

## Complexity
Time Θ(n) interview cost; expected hires Θ(ln n).

| quantity | worst case | best case | expected (random order) |
|---|---|---|---|
| hires $m$ | $n$ | 1 | $H_n = \ln n + O(1)$ |
| cost | $\Theta(n c_h)$ | $\Theta(n c_i + c_h)$ | $\Theta(n c_i + c_h \ln n)$ |

Space $O(1)$ (plus the permutation if randomizing; see [random permutation](#/random_permutation) for generating a uniform one in $\Theta(n)$).

**Probabilistic analysis vs. randomized algorithm** — a distinction exams like to test:
* *Probabilistic analysis* of HIRE-ASSISTANT **assumes** the input arrives in uniformly random order; if the assumption fails (an adversary orders the candidates), the bound means nothing.
* RANDOMIZED-HIRE-ASSISTANT **enforces** the randomness itself. Now there is no bad input, only unlucky coin flips: for *every* input the expected number of hires is $H_n$. We speak of *expected running time* of a randomized algorithm versus *average-case running time* under an input distribution.

## When to use it
This is a technique more than a procedure: **linearity of expectation with indicator random variables** is used to analyse quicksort, hashing and skip-lists. The same "records in a random sequence" structure appears in the [online hiring problem](#/online_hiring).

Other places the same pattern appears: expected inversions ($n(n-1)/4$, see [inversions](#/inversions)), comparisons of [randomized quicksort](#/randomized_quicksort), chain lengths in [hashing](#/chained_hash_table), the general toolbox in [probabilistic analysis](#/probabilistic_analysis), and the number of times the minimum is updated when scanning an array (also $H_n$).

## Exam traps
* $\Pr\{X_i = 1\} = 1/i$, **not** $1/n$: the event is "best among the first $i$", not "best overall".
* Linearity of expectation needs no independence — don't waste time proving independence when only $E[X]$ is asked. (The record indicators happen to be independent, which matters only for variances.)
* $H_n$ is $\Theta(\lg n)$ as well as $\Theta(\ln n)$ — logarithms of different bases differ by a constant factor — but the exact constant is $\ln$: $H_n \approx \ln n + 0.5772$.
* Don't write "expected worst case". Say: worst case $n$ hires; expected $H_n$ hires for random order or for the randomized algorithm on any input.
* The interview cost $n c_i$ is paid regardless; only the hiring cost is reduced.

## Practice problems
1. With $n = 50$, $c_i = 1$ and $c_h = 20$, what is the expected total cost of RANDOMIZED-HIRE-ASSISTANT?
   **Solution.** $50\cdot 1 + 20 H_{50} \approx 50 + 20 \cdot 4.4992 = 139.98$.
2. In a random order of $n$ candidates, what is the expected number of hires among candidates $n/2+1, \dots, n$ ($n$ even)? What does it approach?
   **Solution.** $\sum_{i=n/2+1}^{n} 1/i = H_n - H_{n/2} \to \ln n - \ln(n/2) = \ln 2 \approx 0.693$. For $n = 1000$ it is about $0.6926$.
3. Given that the hire indicators $X_1, \dots, X_n$ are mutually independent, compute $\operatorname{Var}[X]$ and evaluate it for $n = 4$.
   **Solution.** $\operatorname{Var}[X_i] = p_i(1 - p_i)$ with $p_i = 1/i$, and variances add under independence: $\operatorname{Var}[X] = \sum_{i=1}^n \left(\frac1i - \frac1{i^2}\right) = H_n - \sum 1/i^2$. For $n = 4$: $\frac{25}{12} - \frac{205}{144} = \frac{95}{144} \approx 0.660$ (confirmed by enumerating all 24 orders).
4. A scan finds the maximum of an array by updating `max` whenever a larger element appears. The array is a uniformly random permutation of $n$ distinct numbers. What is the expected number of updates, counting the initial assignment from the first element?
   **Solution.** This is the hiring process with "update" for "hire": element $i$ causes an update iff it is the largest of the first $i$, probability $1/i$. Expected updates $H_n$.
5. Explain why no *deterministic* hiring order can guarantee fewer than $n$ hires in the worst case, while the randomized algorithm guarantees $H_n$ expected hires on every input.
   **Solution.** A deterministic procedure interviews in an order fixed by the input; the adversary arranges the input so that this order sees candidates in increasing quality, forcing $n$ hires. The randomized algorithm draws a uniform permutation after the input is fixed, so for any input the interview order is uniformly random and the indicator analysis gives $E[X] = H_n$; the adversary cannot influence the coin flips.

## In this implementation
`hire_assistant` counts hires; `average_hires` Monte-Carlo-estimates the expectation and the tests check it against `H_n`.
