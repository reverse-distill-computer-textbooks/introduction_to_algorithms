# Random Permutations & Sampling

## What it is
Randomised algorithms often need a **uniformly random permutation** of the input (to defeat adversarial inputs, as in [randomized quicksort](#/randomized_quicksort)). Section 5.3 presents two ways to build one and analyses their correctness.

**Definitions.** A permutation of $A[1..n]$ is *uniform random* if each of the $n!$ orderings is produced with probability exactly $1/n!$. A $k$-permutation is an ordered sequence of $k$ distinct elements chosen from the $n$; there are $n!/(n-k)!$ of them. The primitive is `RANDOM(a, b)`, which returns an integer in $[a, b]$ uniformly and independently of earlier calls, in $O(1)$ time.

**Why randomise the input yourself?** A probabilistic analysis that *assumes* random input order (as for the [hiring problem](#/hire_assistant)) says nothing when an adversary picks the order. Shuffling first makes the algorithm **randomized**: the expected running time then holds for *every* input, with the expectation over the algorithm's own coin flips.

## How it works
* **PERMUTE-BY-SORTING** — assign each element a random priority from `1…n³` and sort by priority. With priorities drawn from `n³` values, the probability of any tie is below `1/n`, so the result is uniform (conditioned on no ties). Θ(n lg n).
* **RANDOMIZE-IN-PLACE** — for `i = 1…n` swap `A[i]` with `A[RANDOM(i, n)]`. Proven uniform via a loop invariant over `(n−i+1)`-permutations. Θ(n).
* **RANDOM-SAMPLE(m, n)** (Exercise 5.3-7) — recursively pick an `m`-subset.
* **RANDOM(a, b) from coin flips** (Exercise 5.1-2) — draw ⌈lg(b−a+1)⌉ bits and reject values that are too large.

```mermaid
flowchart LR
  A["a₁ a₂ a₃ a₄"] -->|"i=1: swap with random j∈[1,4]"| B["…"]
  B -->|"i=2: j∈[2,4]"| C["…"]
  C -->|"i=3: j∈[3,4]"| D["uniform permutation"]
```

A classic bug (an end-of-section exercise) is `PERMUTE-WITH-ALL`, which swaps with `RANDOM(1,n)`: it produces `nⁿ` equally likely outcomes, which cannot be uniform over `n!` permutations for `n > 2`.

### Pseudocode
```text
PERMUTE-BY-SORTING(A[1..n])
  for i = 1 to n: P[i] = RANDOM(1, n³)        // random priorities
  sort A, using P as the sort keys            // Θ(n lg n) comparison sort
  return A

RANDOMIZE-IN-PLACE(A[1..n])
  for i = 1 to n
      swap A[i] with A[RANDOM(i, n)]          // j = i allowed: element may stay
```
`RANDOMIZE-IN-PLACE` is the Fisher–Yates (Knuth) shuffle. Running $i$ from $n$ down to 2 and swapping $A[i]$ with $A[\text{RANDOM}(1, i)]$ is the same algorithm mirrored and equally correct.

## Correctness
**Sorting by distinct priorities is uniform.** The priorities are independent and identically distributed, so they are exchangeable: conditioned on the *set* of $n$ distinct values drawn, each of the $n!$ ways of assigning those values to the elements is equally likely. Each assignment gives a different sorted order, so every permutation has probability $1/n!$. Ties are what can spoil this, which is why the range $n^3$ is large; the bound on ties is stated above, not proved here.

**RANDOMIZE-IN-PLACE**, loop invariant: *just before iteration $i$, for each possible $(i-1)$-permutation of the $n$ elements, the prefix $A[1..i-1]$ holds that $(i-1)$-permutation with probability $(n-i+1)!/n!$.*
- *Initialization* ($i = 1$): the prefix is empty, and the only 0-permutation (the empty sequence) occurs with probability $n!/n! = 1$.
- *Maintenance:* fix an $i$-permutation $\langle x_1, \dots, x_i \rangle$. It appears in $A[1..i]$ after iteration $i$ iff $A[1..i-1] = \langle x_1, \dots, x_{i-1} \rangle$ before the iteration (probability $(n-i+1)!/n!$ by the invariant) **and** the call `RANDOM(i, n)` picks the position holding $x_i$ among the $n - i + 1$ remaining positions (probability $1/(n-i+1)$, independent of the past). The product is $(n-i)!/n!$, which is the invariant for $i + 1$.
- *Termination* ($i = n + 1$): each $n$-permutation, i.e. each ordering of the whole array, has probability $0!/n! = 1/n!$.

A counting view of the same fact: the calls make $n \cdot (n-1) \cdots 1 = n!$ equally likely choice sequences, and different sequences give different final arrays, so the map from choice sequences to permutations is a bijection.

## Worked example
Shuffle $A = [a, b, c, d]$ with `RANDOM` returning $3, 2, 4, 4$ (1-based) in iterations $i = 1..4$:
```text
i = 1, j = 3: swap A[1], A[3]   → [c, b, a, d]
i = 2, j = 2: no change         → [c, b, a, d]
i = 3, j = 4: swap A[3], A[4]   → [c, b, d, a]
i = 4, j = 4: no change         → [c, b, d, a]
```
The choice sequence had probability $\frac14 \cdot \frac13 \cdot \frac12 \cdot 1 = \frac{1}{24} = \frac{1}{4!}$, and no other sequence yields $[c, b, d, a]$. Checking all $24$ sequences for $n = 4$ (and the mirrored back-to-front version) confirms that each permutation is produced exactly once.

## Complexity
`randomize_in_place` Θ(n) time, O(1) space; `permute_by_sorting` Θ(n lg n).

Both use $n$ calls to `RANDOM`. `PERMUTE-BY-SORTING` also needs $\Theta(n)$ extra space for the priorities and is dominated by the sort; `RANDOMIZE-IN-PLACE` needs only $O(1)$ extra words.

## When to use it
Shuffling decks and training data, randomised quicksort and selection, Monte-Carlo simulation, and any time input-order assumptions must be removed.

Prefer `RANDOMIZE-IN-PLACE` in practice. `PERMUTE-BY-SORTING` is useful when the data are already being sorted (attach random keys) or in parallel settings where independent priorities are convenient. The same "pick the next element uniformly from what is left" idea gives [random search without replacement](#/random_search) and the random-order assumption behind [online hiring](#/online_hiring).

## In this implementation
All three procedures use the deterministic `crate::common::Rng`. Tests check that outputs are permutations and that a 3-element shuffle hits all 6 outcomes with near-equal frequency.

In `python/algorithms/foundations/random_permutation.py`: `permute_by_sorting` draws priorities in $[1, n^3]$ and breaks any tie by original index (a stable sort of (priority, index) pairs), `randomize_in_place` is the 0-based loop `j = rng.range(i, n−1)`, `random_sample(m, n)` returns an $m$-subset of $\{1..n\}$, and `random_ab` counts the coin flips its rejection loop uses. The demo shuffles 1..8 both ways and tallies 6000 shuffles of $[1,2,3]$.

## Exam traps
- Swapping with `RANDOM(1, n)` instead of `RANDOM(i, n)` is biased: $n^n$ equally likely runs cannot split evenly over $n!$ outcomes when $n!$ does not divide $n^n$.
- "Every element is equally likely to land in every position" is **necessary but not sufficient** for uniformity (problem 3).
- `PERMUTE-BY-SORTING` is uniform only when the priorities are distinct; the large range $n^3$ makes ties unlikely, not impossible.
- The invariant is about $(i-1)$-permutations of all $n$ elements, with probability $(n-i+1)!/n!$, not $1/(i-1)!$.

## Practice problems
**1.** In `RANDOMIZE-IN-PLACE` on $n$ elements, what is the probability that the element originally in $A[n]$ ends up in $A[1]$?

**Solution.** Position 1 is fixed after iteration 1, which picks each of the $n$ positions with probability $1/n$; it holds the original $A[n]$ iff $j = n$. Probability $1/n$, as uniformity requires.

**2.** You draw 10 priorities uniformly from $1..1000$ ($= n^3$ for $n = 10$). What is the probability that all are distinct?

**Solution.** $\prod_{i=0}^{9}(1 - i/1000) \approx 0.956$. So about 4.4% of runs contain a tie, under the $1/n = 10\%$ bound. A tie must be broken somehow (this repository breaks it by index), which slightly biases the result; drawing priorities from a much larger range makes ties negligible.

**3.** A procedure for $n = 3$ outputs one of $\langle 1,3,2 \rangle$, $\langle 2,1,3 \rangle$, $\langle 3,2,1 \rangle$, each with probability $1/3$. Show that every element lands in every position with probability $1/3$, yet the output is not a uniform random permutation.

**Solution.** Position 1 holds 1, 2, 3 in the three outcomes; position 2 holds 3, 1, 2; position 3 holds 2, 3, 1. Each element appears once per position, so each probability is $1/3$. But only 3 of the $3! = 6$ permutations are possible (the identity, for instance, has probability $0 \ne 1/6$), so the distribution is not uniform.

**4.** A program shuffles a 52-card deck with Fisher–Yates driven by a pseudorandom generator seeded with 64 bits. Can it produce every ordering?

**Solution.** $52! \approx 8.07 \times 10^{67}$, and $\lg(52!) \approx 225.6$. A deterministic generator with a 64-bit seed has at most $2^{64} \approx 1.8 \times 10^{19}$ possible runs, so it reaches only a tiny fraction of the orderings. The algorithm is correct; the source of randomness is too small. At least 226 bits of state are needed.

**5.** *Reservoir sampling (companion material).* Items arrive one at a time; you keep one. When item $t$ arrives, replace the kept item by it with probability $1/t$. Show that after $n$ items each is kept with probability $1/n$.

**Solution.** Item $j$ is taken when it arrives with probability $1/j$, and it survives arrival $t > j$ with probability $1 - 1/t = (t-1)/t$. These choices are independent, so the probability is $\frac{1}{j} \prod_{t=j+1}^{n} \frac{t-1}{t} = \frac{1}{j} \cdot \frac{j}{n} = \frac{1}{n}$ (the product telescopes). Like `RANDOMIZE-IN-PLACE`, it uses one random choice per item and $O(1)$ extra space.
