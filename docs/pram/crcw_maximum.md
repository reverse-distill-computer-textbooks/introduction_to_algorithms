# Constant-Time Maximum on a CRCW PRAM

## What it is
PRAM variants differ in how they handle simultaneous memory access: **EREW** (exclusive read, exclusive write) is the most restrictive; **CRCW** (concurrent read, concurrent write) lets many processors touch one cell, with a rule for write conflicts (e.g. *common*: all writers must write the same value). The first-edition chapter shows how much extra power concurrency buys: the maximum of `n` numbers in **`O(1)` time**.

**Write-conflict rules for CRCW** (strongest assumptions last):

| rule | what happens when several processors write one cell in the same step |
|---|---|
| common | allowed only if all write the same value; that value is stored |
| arbitrary | one of the written values is stored, chosen arbitrarily |
| priority | the value of the lowest-numbered processor is stored |
| combining | an associative function (sum, max, …) of the values is stored |

An algorithm correct under *common* is correct under all the others, so the result below is the most robust form.

## How it works
Use `n²` processors, one per pair `(i, j)`, and a flag array `m[i]` (initially TRUE, meaning "`A[i]` might be the maximum"):
1. **Step 1.** Processor `(i, j)` sets `m[i] ← FALSE` if `A[i] < A[j]`. Many processors may write FALSE into the same `m[i]` — allowed on a CRCW PRAM because they all write the same value.
2. **Step 2.** Each processor `i` with `m[i] = TRUE` writes `A[i]` into the output cell. Ties write identical values, so the common-CRCW rule holds.

On an **EREW** PRAM the best possible is `Ω(lg n)` rounds — a binary tree of pairwise maxima.

```mermaid
flowchart LR
  subgraph "EREW: lg n rounds"
    a((7)) & b((3)) --> m1((7))
    c((9)) & d((1)) --> m2((9))
    m1 & m2 --> r1((9))
  end
  subgraph "CRCW: 2 steps"
    all["n² comparisons at once"] --> out((9))
  end
```

```text
FAST-MAX(A[1..n])                         // common CRCW, n^2 processors
  for i = 1 to n, in parallel: m[i] = TRUE                   // step 0 (n processors)
  for all pairs (i, j), in parallel                          // step 1
      if A[i] < A[j]: m[i] = FALSE        // concurrent reads of A[i], A[j]; concurrent equal writes
  for i = 1 to n, in parallel                                // step 2
      if m[i]: max = A[i]                 // all writers write the same (maximum) value
  return max
```

## Correctness
After step 1, $m[i]$ is TRUE **iff** no $j$ has $A[j] > A[i]$, i.e. iff $A[i]$ equals the maximum $M$. There is at least one such $i$, so step 2 writes something, and every writer writes the value $M$; the common rule is respected and the output is $M$. Concurrent reads are needed too: $A[i]$ is read by the $n$ processors $(i, \cdot)$ and by the $n$ processors $(\cdot, i)$.

## The EREW (and CREW) side
* **Upper bound.** Pair up the values and keep the larger of each pair; repeat. Each round halves the number of candidates: $\lceil \lg n \rceil$ rounds with $\lceil n/2 \rceil$ processors, $n - 1$ comparisons in total (work-optimal).
* **Lower bound.** On an EREW PRAM, the maximum depends on all $n$ inputs, yet in one step the set of input cells that can have influenced a given cell roughly doubles per step (a processor combines its own state with one cell it reads), so $\Omega(\lg n)$ steps are needed. Making this rigorous takes care, because a processor's decision *not* to write also carries information; the bound holds nonetheless. The same $\Omega(\lg n)$ bound is known to hold even with concurrent reads (CREW), a deeper result (companion material). So **concurrent writes** are what break the logarithmic barrier.

## Fewer processors: the doubly logarithmic algorithm (companion material)
$n^2$ processors is wasteful. With $n$ processors on a common CRCW PRAM, split the input into $\sqrt n$ groups of $\sqrt n$, find each group's maximum recursively (all groups in parallel, $\sqrt n$ processors each), then find the maximum of the $\sqrt n$ group maxima with FAST-MAX using $(\sqrt n)^2 = n$ processors in $O(1)$ time:
$$T(n) = T(\sqrt n) + O(1) = O(\lg\lg n),$$
because taking square roots $k$ times turns $n = 2^{2^k}$ into 2. Work $O(n\lg\lg n)$ — nearly optimal.

## Worked example
$A = [7,3,9,1,9,4,2,8]$ ($n = 8$, so 64 processors).
Step 1: $m[i]$ stays TRUE only if no element exceeds $A[i]$. Elements 7, 3, 1, 4, 2, 8 each see a 9, so their flags become FALSE (for instance $m[1]$, for $A[1] = 7$, is cleared by the processors $(1,3)$ and $(1,5)$ that compare with the two 9s, and by $(1,8)$ for 8). The two 9s (positions 3 and 5) keep TRUE because $9 < 9$ is false.
Step 2: processors 3 and 5 both write 9 to the output — a legal common-CRCW write. Result 9 in 2 steps after initialisation.
EREW tree on the same input: $[7,3,9,1,9,4,2,8] \to [7,9,9,8] \to [9,9] \to [9]$: 3 rounds, 7 comparisons.

| $n$ | CRCW steps / processors | EREW rounds / processors |
|---|---|---|
| 8 | 2 / 64 | 3 / 4 |
| 64 | 2 / 4 096 | 6 / 32 |
| 1024 | 2 / 1 048 576 | 10 / 512 |

## Complexity
CRCW: `O(1)` time, `n²` processors (work `Θ(n²)`); EREW: `Θ(lg n)` time, `n/2` processors (work `Θ(n)`).

Doubly logarithmic CRCW algorithm: $O(\lg\lg n)$ time, $n$ processors, $O(n\lg\lg n)$ work. Space $\Theta(n)$ flags in all cases.

## When to use it
A lesson in model sensitivity: algorithm bounds depend on the machine model. Real shared-memory hardware serialises concurrent writes (atomics), so the CRCW result is theoretical, but similar "all-pairs" tricks power GPU kernels for small `n`.

Simulating one step of a $p$-processor CRCW PRAM on a $p$-processor EREW PRAM costs $O(\lg p)$ time (by sorting the access requests), so FAST-MAX simulated on EREW takes $O(\lg n)$ — consistent with the EREW lower bound. See the [PRAM overview](#/topic/pram) and the EREW-friendly [parallel prefix](#/parallel_prefix), which computes all prefix maxima.

## In this implementation
Both algorithms are simulated step by step; the demo prints processor and round counts for growing `n`.

`crcw_maximum` returns `(maximum, n², 2)` (it does not count the initialisation of the flags as a step) and `None` for an empty input; `erew_maximum` pairs neighbours and returns the number of rounds, which tests check equals $\lceil \lg n \rceil$ for $n = 1..39$.

## Exam traps
* FAST-MAX needs **both** concurrent reads and concurrent writes; the common rule suffices because all conflicting writers write equal values.
* Ties: use the strict comparison $A[i] < A[j]$; with $\le$, all copies of the maximum would be eliminated.
* $O(1)$ time is not efficient: work $\Theta(n^2)$ versus $\Theta(n)$ serially.
* The EREW lower bound is about *time*, regardless of how many processors are available.

## Practice problems
1. Modify FAST-MAX to return the **index** of a maximum on a common CRCW PRAM.
   **Solution.** Ties break the common rule if several indices are written. Make the comparison strict lexicographic: processor $(i,j)$ clears $m[i]$ if $A[i] < A[j]$ or ($A[i] = A[j]$ and $j < i$). Exactly one $i$ (the smallest index of a maximum) survives, so step 2 has a single writer.

2. Compute OR of $n$ bits in $O(1)$ time on a common CRCW PRAM with $n$ processors.
   **Solution.** Set $out = 0$; every processor $i$ with $b_i = 1$ writes 1 to $out$. All writers write the same value. (The EREW/CREW lower bound $\Omega(\lg n)$ applies to OR as well.)

3. How many steps does the doubly logarithmic algorithm need for $n = 2^{16}$, counting one step per recursion level?
   **Solution.** $2^{16} \to 2^8 \to 2^4 \to 2^2 \to 2$: four levels, $\lg\lg n = 4$.

4. Show that the EREW tree uses exactly $n - 1$ comparisons for any $n \ge 1$.
   **Solution.** Every comparison eliminates exactly one candidate, and $n - 1$ candidates must be eliminated to leave one.
