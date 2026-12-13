# Chip Testing

## What it is
Professor Diogenes has `n` supposedly identical VLSI chips, some good and some bad. Two chips can test each other: a good chip always reports the other chip's status truthfully; a **bad chip may say anything**. Problem 4-5 asks how to find a good chip when more than half the chips are good — a classic divide-and-conquer/majority argument.

**Precise setting.** A *report* is one chip's verdict ("good"/"bad") on another chip. A *pairwise test* of chips $x, y$ produces two reports: $x$ on $y$ and $y$ on $x$. Bad chips may answer adversarially (they may even coordinate). Assumption throughout: the number of good chips $g$ satisfies $g > n/2$. Goal: identify one good chip with $\Theta(n)$ tests, after which all chips can be classified.

## How it works
A **pairwise test** gives one of: both say "good" → *both good or both bad*; any other outcome → *at least one is bad*.
1. Pair up the chips and test each pair. **Discard** every pair that does not report "both good"; from each remaining pair keep **one** chip.
2. The kept chips still have a **strict majority of good ones** (Lemma: discarded pairs contain at least as many bad chips as good ones; kept pairs are both-good or both-bad).
3. Recurse on the survivors (about half as many). `T(n) ≤ T(⌈n/2⌉) + ⌊n/2⌋ = O(n)`.
4. **Odd `n`:** set one chip aside and test it against all others — a good chip is endorsed by at least `(n−1)/2` others, a bad one by fewer — so either the leftover is good, or it can be dropped while the majority remains strict.
Once one good chip is known, `n−1` further tests classify all the others.

```mermaid
flowchart LR
  A["n chips"] --> B["pair up, test pairs"] --> C["keep one chip of each 'both good' pair"] --> D["≈ n/2 chips, majority still good"] --> E["recurse … 1 chip = good"]
```

### Why a pairwise test means what it says
| actual pair | possible outcomes |
|---|---|
| good, good | both report "good" — always |
| good, bad | the good chip reports "bad" — so never "both good" |
| bad, bad | anything, including "both good" |

So "both good" ⇒ the two chips are of the **same** kind; any other outcome ⇒ at least one is bad.

### Pseudocode (as in `find_good_chip`)
```text
FIND-GOOD-CHIP(C)                    # C: list of chips, more than half good
  loop
      if |C| ≤ 2: return C[0]       # |C| = 1, or 2 chips that must both be good
      if |C| is odd
          x = remove last chip of C; m = |C| + 1
          e = number of chips c in C that report "x is good"
          if e ≥ (m - 1)/2: return x
          # otherwise x is bad; dropping it keeps a strict good majority
      C' = empty
      for each consecutive pair (C[2t], C[2t+1])
          if both report "good" about each other: append C[2t] to C'
      C = C'

IDENTIFY-ALL(C, g)                   # g known good: one report per other chip
  for each chip c ≠ g: status(c) = report of g about c
```

## Correctness
**Odd step.** With $m$ chips ($m$ odd) and $g \ge (m+1)/2$ good ones, set $x$ aside and count endorsements among the other $m-1$.
* If $x$ is good, all $g - 1 \ge (m-1)/2$ other good chips endorse it, so $e \ge (m-1)/2$.
* If $x$ is bad, all $g$ good chips reject it, so $e \le (m-1) - g \le (m-3)/2 < (m-1)/2$.

So the threshold test is exact. If $x$ is rejected it is bad, and the remaining $m - 1$ chips contain all $g > (m-1)/2$ good ones.

**Pairing lemma.** Let the current (even) number of chips be $m$ with $g > m/2$. Classify the pairs: $u$ good–good pairs (always kept, contributing a good chip), $v$ bad–bad pairs (possibly kept, contributing a bad chip), $w$ mixed pairs (always discarded). Then $g = 2u + w$ and the number of bad chips is $2v + w$, so $g > m/2$ means $2u + w > 2v + w$, i.e. $u > v$. The survivors contain $u$ good chips and at most $v$ bad ones: still a strict good majority, and non-empty since $u \ge 1$.

**Termination and result.** Each round leaves at most half as many chips, so the loop ends. When $|C| \le 2$ with a strict good majority, every chip is good ($1$ of $1$, or $2$ of $2$). ∎

## Worked example
Seven chips $c_0..c_6$; good $= \{c_0, c_1, c_3, c_5\}$ (4 of 7), bad $= \{c_2, c_4, c_6\}$, and suppose bad chips always answer "good".

1. $m = 7$ is odd: set aside $c_6$. Of the other six, the good chips $c_0, c_1, c_3, c_5$ say "bad", the bad chips $c_2, c_4$ say "good": $e = 2 < (7-1)/2 = 3$, so $c_6$ is dropped (correctly — it is bad). 6 reports.
2. Pairs $(c_0, c_1)$: both good → keep $c_0$. $(c_2, c_3)$: $c_3$ reports "bad" → discard. $(c_4, c_5)$: $c_5$ reports "bad" → discard. 6 reports.
3. One chip left, $c_0$: it is good. Total **12 reports**, matching the implementation's counter.

A run where a bad–bad pair survives: eight chips with good $= \{c_0, c_1, c_4, c_6, c_7\}$, bad chips always saying "good". Pairs keep $c_0$ (good–good), $c_2$ (bad–bad, fooled), drop $(c_4, c_5)$, keep $c_6$: survivors $\{c_0, c_2, c_6\}$ — 2 good, 1 bad, as the lemma promises. Odd step on $c_6$: $c_0$ and $c_2$ both endorse it, $e = 2 \ge 1$, return $c_6$ (good). 10 reports.

## Complexity
Θ(n) pairwise tests — the same recurrence as [selection in linear time](#/select_linear_time) — but the constant is worth getting right, because a bound of $3n$ does **not** hold in the worst case. The implementation's counter counts *reports* (each pairwise test is 2 reports, each endorsement query 1). A round on $m$ chips costs at most $m$ reports for the pairs plus, if $m$ is odd, $m - 1$ reports for the set-aside chip, and leaves at most $\lfloor m/2 \rfloor$ chips. So
$$R(n) \le 2n + 2\cdot\frac n2 + 2\cdot\frac n4 + \dots < 4n$$
reports, i.e. fewer than $2n$ pairwise-test equivalents. The bound is essentially tight: for $n = 2^k - 1$, inputs where every round is odd, the set-aside chip is bad, and pairs are never mixed, use 44 reports at $n = 15$, 228 at $n = 63$ and 4052 at $n = 1023$ (ratio → 4, checked by simulating the implementation). Identifying all chips afterwards takes $n - 1$ more reports. Space: $O(n)$ for the candidate list.

## When to use it
A model for fault diagnosis with unreliable testers (Byzantine-style majority arguments), voting and consensus protocols.

The pairing trick — cancel pairs that disagree, keep one representative of pairs that agree, and preserve a strict majority — is the same idea as linear-time majority voting (the Boyer–Moore majority vote). The halving recurrence $T(n) = T(n/2) + \Theta(n) = \Theta(n)$ is case 3 of the [master theorem](#/master_theorem).

## Exam traps
* "Both good" does **not** mean both chips are good — two bad chips can lie together. That is why the lemma needs the counting argument $u > v$.
* Keep exactly **one** chip of an agreeing pair: keeping both preserves the majority but makes no progress.
* The strict-majority assumption is essential at every level; with odd $m$ you must deal with the leftover chip before pairing, otherwise the majority can be lost.
* Count your unit: reports (one chip's verdict) versus pairwise tests (two verdicts). Bounds differ by a factor of 2.

## Practice problems
1. Ten chips, good $= \{c_1, c_2, c_5, c_6, c_7, c_9\}$, bad chips always say "good". Run one pairing round on the pairs $(c_0,c_1), (c_2,c_3), \dots, (c_8,c_9)$ and check the lemma.
   **Solution.** $(c_0,c_1)$ mixed → discard; $(c_2,c_3)$ mixed → discard; $(c_4,c_5)$ mixed → discard; $(c_6,c_7)$ good–good → keep $c_6$; $(c_8,c_9)$ mixed → discard. Survivors $\{c_6\}$: $u = 1 > v = 0$, one good chip. Done after 10 reports.
2. Once a good chip $g$ is known, why do $n - 1$ reports suffice to classify every chip, and why can't fewer always do?
   **Solution.** $g$'s report on each other chip is truthful, giving $n-1$ correct classifications. Only reports by chips already known to be good carry information (a bad chip's report can be anything), and each such report classifies one chip, so classifying the other $n-1$ chips needs $n-1$ trusted reports in the worst case.
3. In the odd step with $m = 9$ chips and 5 good, what are the possible endorsement counts for a set-aside good chip and for a set-aside bad chip?
   **Solution.** Good $x$: the other 4 good chips endorse it; the 4 bad ones may or may not, so $e \in \{4, \dots, 8\}$. Bad $x$: the 5 good chips reject it; the other 3 bad chips may endorse, so $e \in \{0, \dots, 3\}$. Threshold $(9-1)/2 = 4$ separates them.

## In this implementation
Bad chips are simulated with three adversarial policies (random, always "good", always "bad"); tests run 400 random populations and assert correctness and the linear test bound.

Detail verified by reading the code: the `tests` counter is incremented per report (`ask`), so a pairwise test (`pair_test`) adds 2. The unit tests assert at most $3n$ reports on random populations with $n \le 60$; as shown above, specially constructed inputs (e.g. $n = 31$, 104 reports) exceed $3n$, though never $4n$.
