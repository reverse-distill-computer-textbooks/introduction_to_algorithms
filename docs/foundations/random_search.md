# Searching an Unsorted Array (Randomized)

## What it is
Problem 5-2 compares three ways to find a value `x` in an unsorted array of `n` elements, showing how randomisation changes the analysis even when it cannot beat the deterministic worst case.

**Setting.** $A[1..n]$ is unsorted and may contain $x$ zero, one or $k \ge 1$ times. The cost measure is the number of **probes** (array positions examined). Without order there is nothing to exploit, so every method needs $n$ probes in the worst case; the question is the *expected* number and what the expectation is taken over: the algorithm's coin flips (randomized algorithm) or a distribution on inputs (average-case analysis).

## How it works
* **RANDOM-SEARCH** picks indices uniformly *with replacement* until `x` is found, stopping once every index has been probed. With exactly one match the number of probes is geometric with success probability `1/n`: expected **n**. With `k` matches: expected **n/k**. If `x` is absent it is the coupon-collector problem: expected **n H_n ≈ n ln n** probes.
* **Random permutation order** (without replacement) finds a single match after `(n+1)/2` probes on average; with `k` matches `(n+1)/(k+1)`; an absent `x` costs exactly `n`.
* **Deterministic scan**: worst case `n`, average `(n+1)/2` *only if* the input position of `x` is uniformly random — randomisation gives that guarantee for every input.

```mermaid
flowchart LR
  A["array (n)"] --> R["random probe i"] --> Q{"a[i] = x ?"}
  Q -- no --> R
  Q -- yes --> F(["found"])
```

```text
SEARCH-WITH-REPLACEMENT(A, x)          // stops when x is found or every index was seen
  seen = empty set
  while |seen| < n
      i = RANDOM(1, n)
      if A[i] == x: return i
      add i to seen
  return NIL

SEARCH-RANDOM-ORDER(A, x)
  shuffle the index list 1..n          // see RANDOMIZE-IN-PLACE
  probe positions in that order; return the first i with A[i] == x, else NIL
```

## Correctness and the tools behind the expectations
All three searchers are correct for the same reason: they return a position only after checking $A[i] = x$, and they return NIL only after **every** position has been examined. The with-replacement version must therefore track which indices it has seen; stopping after $n$ probes would miss $x$ with probability about $1/e$.

The expected probe counts listed above rest on two standard facts, which are worth knowing in general:
- **Geometric distribution.** If each probe independently succeeds with probability $p$, the number of probes $T$ up to the first success satisfies $\Pr\{T > t\} = (1-p)^t$, so $E[T] = \sum_{t \ge 0} \Pr\{T > t\} = \sum_{t \ge 0}(1-p)^t = 1/p$. Also $\operatorname{Var}[T] = (1-p)/p^2$.
- **Coupon collector.** Seeing all $n$ indices when drawing with replacement takes $n H_n$ draws on average ([balls and bins](#/probabilistic_analysis)).

Without replacement, the probes form a uniformly random ordering of the positions (a [random permutation](#/random_permutation)), so a single copy of $x$ is equally likely to be met at each of the $n$ probes.

## Worked example
$n = 4$, one copy of $x$, probing **without** replacement: the copy is first in the random order with probability $1/4$, second with $1/4$, and so on, so $E = (1 + 2 + 3 + 4)/4 = 2.5 = (n+1)/2$.

**With** replacement, the same array: each probe hits with $p = 1/4$, so $\Pr\{\text{first hit at probe } t\} = (3/4)^{t-1}(1/4)$:
```text
t      :  1       2        3        4        5       ...
P(T=t) :  0.25    0.1875   0.1406   0.1055   0.0791  ...
E[T] = 1/p = 4,   Var[T] = (3/4)/(1/16) = 12,   P(T > 4) = (3/4)^4 ≈ 0.316
```
Sampling with replacement wastes probes on positions it has already rejected: the expected cost rises from 2.5 to 4, and with probability about 0.32 it is still searching after $n$ probes, which never happens without replacement.

## Complexity
Expected probes: `n` (with replacement, `k=1`), `(n+1)/2` (permutation), `n·H_n` / `n` when absent.

| Method | worst case | $x$ once | $x$ absent | expectation over |
|---|---|---|---|---|
| with replacement | unbounded | $n$ | $nH_n$ | algorithm's coins |
| random order | $n$ | $(n+1)/2$ | $n$ | algorithm's coins |
| deterministic scan | $n$ | $(n+1)/2$ | $n$ | random input only |

Shuffling the index list costs $\Theta(n)$ time and space, so the random-order search is $\Theta(n)$ in the worst case; its advantage is that no input is bad for it on average.

## When to use it
A clean exercise in indicator variables, geometric and coupon-collector distributions; the practical lesson is that sampling *without* replacement is strictly better, and that randomised order protects against adversarial arrangements (compare [random permutations](#/random_permutation) and [probabilistic analysis](#/probabilistic_analysis)).

When repeated searches are expected, preprocess instead: sort once and use [binary search](#/binary_search) ($\Theta(\lg n)$ probes), or build a [hash table](#/chained_hash_table) ($O(1)$ expected). The plain [linear search](#/linear_search) is the deterministic baseline.

## In this implementation
All three searchers report probe counts; tests check the means (`50`, `25.5`, `n·H_n`) by Monte-Carlo simulation.

In `python/algorithms/foundations/random_search.py`, `random_probe` keeps a `seen` array and a counter of unseen indices, exactly like the pseudocode; `permutation_probe` shuffles the index list with the deterministic `Rng`; `deterministic_scan` scans left to right. Each returns `(found, probes)`. The demo uses $n = 100$ with $k = 1, 4, 10$ copies placed at the front of the array (which does not matter to the randomized searchers) and 4000 trials each.

## Exam traps
- With replacement, the search must remember which indices it has seen; otherwise it cannot know when to stop for an absent $x$.
- "Expected $n/2$" for the deterministic scan is an **average-case** statement that assumes a random position; on an adversarial input it is $n$. The randomized search earns $(n+1)/2$ on every input.
- With replacement, the cost of an absent $x$ is $nH_n \approx n \ln n$, not $n$.
- $E[T] = 1/p$ counts the successful probe too; the number of failures before success is $1/p - 1$.

## Practice problems
**1.** An array of 50 elements contains $x$ once. Give the expected probes for the three methods, saying for the scan what is assumed.

**Solution.** With replacement: geometric with $p = 1/50$, expectation 50. Random order: $(50 + 1)/2 = 25.5$. Deterministic scan: 25.5 only if the position of $x$ is uniformly random over the inputs; on a worst-case input (with $x$ last) it is 50.

**2.** For $n = 100$ and one copy of $x$, what is the probability that searching with replacement needs more than 100 probes? More than 200?

**Solution.** $\Pr\{T > t\} = (1 - 1/100)^t$: $0.99^{100} \approx 0.366$ (close to $1/e$) and $0.99^{200} \approx 0.134$ (close to $e^{-2}$). The random-order search never needs more than 100.

**3.** What is the standard deviation of the number of probes with replacement in problem 2, and what does it say about predictability?

**Solution.** $\operatorname{Var}[T] = (1-p)/p^2 = 0.99 \times 10\,000 = 9900$, standard deviation about $99.5$, about as large as the mean 100. The cost is very spread out. Without replacement the cost is uniform on $1..100$, with standard deviation about $28.9$.

**4.** An adversary chooses where to put a single copy of $x$, knowing your algorithm but not your coin flips. Compare the deterministic scan with the random-order search.

**Solution.** Against the scan, the adversary puts $x$ last: $n$ probes. Against the random-order search, wherever $x$ is placed it appears at a uniformly random position of the probe order, so the expected cost is $(n+1)/2$ for every placement. Randomization does not lower the worst case over coin flips (it can still take $n$ probes), but it removes bad inputs.

**5.** With $n = 100$ and $x$ absent, how many more probes does the with-replacement search make than the random-order search?

**Solution.** With replacement: $100 H_{100} \approx 518.7$ probes on average; random order: exactly 100. About 5.2 times as many, almost all spent re-probing indices already seen while waiting for the last few unseen ones.
