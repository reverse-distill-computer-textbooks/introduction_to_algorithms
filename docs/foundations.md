# Foundations

## Introduction
Before tackling specialized graph algorithms, trees, or cryptography, *Introduction to Algorithms* (Part I) teaches the **core toolkit every computer scientist uses to design and analyze algorithms**. Big-$O$ complexity does not exist in a vacuum — it depends directly on the **abstract computer architecture** assumed when counting steps. That is why CLRS explicitly defines the **Random-Access Machine (RAM) model** in Chapter 2 (§2.2, *Analyzing algorithms*) before proving bounds on any sort or search.

Treat **computational models and cost assumptions as Lesson 0**, right before [Insertion Sort](#/insertion_sort).

## Learning Outcomes
After working through this Part you should be able to:
- state the RAM cost model and count the cost of pseudocode line by line, distinguishing best, worst and average case;
- prove an iterative algorithm correct with a loop invariant (initialization, maintenance, termination);
- use $\Theta$, $O$, $\Omega$, $o$, $\omega$ precisely, prove a bound from the definitions, and rank common functions by growth;
- write the recurrence of a divide-and-conquer algorithm and solve it by substitution, recursion tree, the master theorem or Akra–Bazzi;
- analyse expected costs with indicator random variables and linearity of expectation, and explain the difference between probabilistic analysis and a randomized algorithm.

## Lesson 0: What Computer Does CLRS Assume?
The standard sequential **RAM model** is an idealized von Neumann-style machine designed so we can study algorithmic scaling independently of any specific x86 or ARM microarchitecture ([Computational Models & the RAM Model](#/ram_model)):

| Architectural Property | CLRS RAM Assumption |
|---|---|
| **Processor** | One processor executing instructions **sequentially** |
| **Memory** | Flat random-access array of words |
| **Memory latency** | Every access costs **$O(1)$** |
| **Arithmetic** | Basic operations on machine words cost **$O(1)$** |
| **Word size** | Large enough to address input elements, typically $O(\lg n)$ bits |
| **Instructions** | Basic arithmetic, comparisons, branches, `load`, `store` |
| **Cache hierarchy** | **Ignored** |
| **Instruction pipeline** | **Ignored** |
| **Multicore execution** | **Ignored** in sequential chapters |
| **SIMD / GPU** | **Ignored** in the basic model |

### Why Assumptions Matter: Array vs. Linked List
Traversing $n$ elements in a contiguous array versus a linked list both cost **$O(n)$** in the RAM model. On real hardware, the contiguous array can be an order of magnitude faster thanks to **spatial cache locality**, **hardware prefetching**, and the absence of serialized **pointer chasing**. Same Big-$O$, very different wall-clock speed!

To connect CLRS math with real systems, distinguish three layers of cost for every major algorithm:
1. **Algorithmic complexity:** asymptotic bounds such as $O(n)$, $\Theta(n \lg n)$, or $O(V + E)$.
2. **Machine cost:** instruction counts, memory reads/writes, and bit-level operations.
3. **Hardware cost:** cache misses, memory bandwidth, multicore parallelism, latency, energy, and silicon area.

## What Problem Is It Solving?
Across Foundations, there are five core pillars:

0. **Choosing a machine model & counting primitive costs (Lesson 0)** — Specify what operations cost $O(1)$ and when hardware realities diverge from sequential RAM ([RAM Model & Cache/Bit Cost Comparison](#/ram_model)).
1. **Ordering and searching small/basic arrays** — Given $n$ numbers, sort them or find a target value ([Insertion Sort](#/insertion_sort), [Selection Sort](#/selection_sort), [Bubble Sort](#/bubble_sort), [Merge Sort](#/merge_sort), [Linear Search](#/linear_search), [Binary Search](#/binary_search)).
2. **Breaking big problems into smaller ones (Divide-and-Conquer)** — Solve problems faster by splitting inputs into subproblems, solving recursively, and combining results ([Strassen's Algorithm](#/strassen), [Maximum Subarray](#/max_subarray), [Counting Inversions](#/inversions), [Monge Arrays](#/monge_arrays), [Chip Testing](#/chip_testing)).
3. **Solving recurrence relations** — Turning recursive pseudocode like $T(n) = 2T(n/2) + \Theta(n)$ into a closed-form Big-$\Theta$ bound ([Master Theorem](#/master_theorem), [Akra–Bazzi Method](#/akra_bazzi)).
4. **Analyzing randomized & online decisions** — Predicting expected running time or optimal stopping rules when inputs arrive in random order ([Hiring Problem](#/hire_assistant), [Random Permutations](#/random_permutation), [Online Hiring](#/online_hiring), [Probabilistic Counting](#/probabilistic_counting)).

```mermaid
flowchart LR
  M["Lesson 0: RAM Model\n(O(1) memory & word ops)"] --> P["Foundations Toolkit"]
  P --> S["Basic Sorting & Search\n(Insertion vs Merge, Binary Search)"]
  P --> DC["Divide & Conquer\n(Split -> Recurse -> Combine)"]
  P --> REC["Recurrences\n(Master Theorem & Akra-Bazzi)"]
  P --> PROB["Probabilistic Analysis\n(Expectation & Randomization)"]
```

## Other Computational Models in CS & CLRS
When cache misses, giant integers, disks, or parallel cores dominate runtime, CLRS and systems theory refine the machine model:

| Model | What It Adds or Changes | Where in This Repo |
|---|---|---|
| **RAM / Word-RAM** | $O(1)$ access & $w$-bit integer word operations | [RAM Model](#/ram_model), [Radix Sort](#/radix_sort), [van Emde Boas](#/van_emde_boas_tree) |
| **Bit complexity** | Costs individual bit operations when numbers outgrow words | [RAM Model](#/ram_model), [Modular Exponentiation](#/modular_exponentiation), [RSA](#/rsa) |
| **External-memory / I/O** | Counts $B$-sized block transfers between RAM and storage | [B-Trees](#/b_tree) |
| **Cache-aware / cache-oblivious** | Models L1/L2/L3 cache line transfers | [Matrix Multiply](#/matrix_multiply), [Strassen](#/strassen) |
| **PRAM (1st ed.)** | Many synchronous processors sharing memory | [PRAM Overview](#/topic/pram): [Parallel Prefix](#/parallel_prefix), [CRCW Max](#/crcw_maximum) |
| **Work–span (3e–4e)** | Total work $T_1$ and critical-path span $T_\infty$ | [Parallel Overview](#/topic/parallel): [Brent's Theorem](#/brent_scheduling), [P-Merge Sort](#/p_merge_sort) |
| **GPU / SIMT** | Vector lanes, warp divergence, memory coalescing | Related to [P-Scan & Stencil](#/p_scan_stencil_lu) |
| **Circuit model** | Logic gates, circuit depth (delay), and hardware area | [Circuits Overview](#/topic/circuits): [Carry-Lookahead Adder](#/carry_lookahead_adder), [Multipliers](#/multiplier_circuits) |

## Algorithms & Trade-Offs

| Technique / Algorithm | Typical Runtime | Extra Space | Core Trade-Off |
|---|---|---|---|
| [RAM Model & Traversal Profiler](#/ram_model) (Lesson 0) | Exact step counts; $O(n)$ array vs. list | $O(1)$ / Cache-line $B$ | Establishes baseline CLRS §2.2 cost rules while showing how cache misses and growing bit-widths cause identical Big-$O$ bounds to diverge on real CPUs. |
| [Insertion Sort](#/insertion_sort) / [Selection Sort](#/selection_sort) / [Bubble Sort](#/bubble_sort) | $\Theta(n^2)$ worst case; Insertion is $\Theta(n)$ if nearly sorted | $O(1)$ in-place | Tiny constant factors and super simple; beats asymptotically faster sorts for small $n$ (say $n \le 32$), which is why [Insertion/Merge Hybrid](#/insertion_merge_hybrids) switches at a cutoff. |
| [Merge Sort](#/merge_sort) | $\Theta(n \lg n)$ always | $\Theta(n)$ auxiliary array | Rock-solid worst-case scaling and stable, at the cost of extra memory allocation. Also adapts cleanly to [Counting Inversions](#/inversions). |
| [Linear Search](#/linear_search) vs. [Binary Search](#/binary_search) | $\Theta(n)$ vs. $\Theta(\lg n)$ | $O(1)$ | Binary search is exponentially faster, **but** requires sorted random-access data; linear search works on any unsorted sequence. |
| [Naive Matrix Multiply](#/matrix_multiply) vs. [Strassen's Algorithm](#/strassen) | $\Theta(n^3)$ vs. $\Theta(n^{\lg 7}) \approx \Theta(n^{2.81})$ | Strassen needs extra submatrix buffers | Strassen reduces asymptotic multiplications from 8 to 7 per level, **but** has higher constant factors and worse numerical stability/cache overhead for small matrices. |
| [Master Theorem](#/master_theorem) vs. [Akra–Bazzi](#/akra_bazzi) | — | — | Master Theorem gives instant formulas for equal-sized splits $aT(n/b) + f(n)$; Akra–Bazzi (4th ed.) handles messy **unequal** splits like $T(n/3) + T(2n/3) + n$. |
| [Hiring Problem](#/hire_assistant) / [Online Hiring](#/online_hiring) | $\Theta(n)$ steps | $O(1)$ | Randomizing order keeps expected hires at $\Theta(\ln n)$. Without knowing future candidates ([Online Hiring](#/online_hiring)), sampling the first $n/e$ candidates gives a $1/e \approx 36.8\%$ chance of picking the best overall. |

## Quick Rules of Thumb for CS Students
- **State the machine model before quoting Big-$O$:** $O(n)$ in the RAM model assumes $O(\lg n)$-bit words and uniform $O(1)$ memory — both assumptions break on giant integers ([RSA](#/rsa)) or pointer-heavy structures on cold caches.
- **Asymptotics aren't everything at small $n$:** Even standard library sorts (like Timsort or Introsort) drop into [Insertion Sort](#/insertion_sort) on small subarrays because $c_1 n^2$ beats $c_2 n \lg n$ when $n$ is tiny.
- **Equal vs. unequal recursion:** Reach for the [Master Theorem](#/master_theorem) first on exams; use [Akra–Bazzi](#/akra_bazzi) whenever the split sizes are uneven.
- **Worst-case vs. average-case:** Notice how [Random Permutations](#/random_permutation) turns an adversary's worst-case input into an expected-case guarantee without relying on assumptions about real-world data.

## Analysing Algorithms: Correctness and Cost
**Loop invariants.** To prove an iterative algorithm correct, state a property of the loop variables that holds before every test of the loop condition, and prove three things:
1. **Initialization** — it holds before the first iteration;
2. **Maintenance** — if it holds before an iteration, it holds before the next one;
3. **Termination** — when the loop stops, the invariant plus the exit condition give the result you want.

This is induction with a stopping point. Worked instances: [insertion sort](#/insertion_sort) (sorted prefix), [linear search](#/linear_search) (target absent from the scanned prefix), [binary search](#/binary_search) (target, if present, inside the live range), [bubble sort](#/bubble_sort) (two nested invariants), [Horner's rule](#/horner) (partial polynomial), and the random-permutation invariant below.

**Counting cost.** Charge each pseudocode line a constant $c_\ell$ times the number of times it runs, then add up. The result depends on the input, so we report:
* the **worst case** $T(n) = \max$ over inputs of size $n$ — a guarantee, and often the typical case anyway;
* the **best case** — mostly useful to show a bound is *not* better;
* the **average case** — the expectation under a stated input distribution (usually all permutations equally likely).

Only the **order of growth** matters: keep the leading term, drop its constant. Insertion sort's worst case $an^2 + bn + c$ becomes $\Theta(n^2)$; merge sort's $\Theta(n \lg n)$ wins for all large enough $n$ whatever the constants.

## Asymptotic Notation
For functions $f, g$ that are eventually non-negative:

| notation | definition (there exist constants $c > 0$, $n_0$ such that for all $n \ge n_0$ …) | analogy |
|---|---|---|
| $f(n) = O(g(n))$ | $0 \le f(n) \le c\,g(n)$ | $\le$ |
| $f(n) = \Omega(g(n))$ | $0 \le c\,g(n) \le f(n)$ | $\ge$ |
| $f(n) = \Theta(g(n))$ | $c_1 g(n) \le f(n) \le c_2 g(n)$ for some $c_1, c_2 > 0$ | $=$ |
| $f(n) = o(g(n))$ | for **every** $c > 0$ some $n_0$ gives $0 \le f(n) < c\,g(n)$ | $<$ |
| $f(n) = \omega(g(n))$ | for **every** $c > 0$ some $n_0$ gives $0 \le c\,g(n) < f(n)$ | $>$ |

* **Theorem:** $f = \Theta(g)$ iff $f = O(g)$ and $f = \Omega(g)$.
* **Limit test** (when the limit exists): $\lim f/g = 0 \Rightarrow f = o(g)$; $= \infty \Rightarrow f = \omega(g)$; $= L \in (0,\infty) \Rightarrow f = \Theta(g)$.
* **Properties:** all five are transitive; $\Theta, O, \Omega$ are reflexive; $f = \Theta(g) \iff g = \Theta(f)$; $f = O(g) \iff g = \Omega(f)$ and $f = o(g) \iff g = \omega(f)$ (transpose symmetry).
* **No trichotomy:** two functions need not be comparable — $n$ and $n^{1+\sin n}$ are neither $O$ nor $\Omega$ of each other.
* **Notation in formulas:** "$= O(g)$" means membership in a set; on the right of an equation an asymptotic term stands for an anonymous function: $2n^2 + 3n + 1 = 2n^2 + \Theta(n)$.
* **Example proof:** $3n^2 - 10n = \Theta(n^2)$: the upper bound holds with $c_2 = 3$ for all $n \ge 0$; for the lower bound, $3n^2 - 10n \ge n^2$ iff $n \ge 5$, so $c_1 = 1$, $n_0 = 5$.

**Standard functions and facts.**
* Logarithms: $\lg = \log_2$, $\ln = \log_e$; $\log_b a = \frac{\log_c a}{\log_c b}$, so the base only changes a constant factor; $a^{\log_b c} = c^{\log_b a}$ (e.g. $4^{\lg n} = n^2$, $2^{\lg n} = n$).
* Polylogs lose to polynomials, polynomials lose to exponentials: $\lg^b n = o(n^a)$ and $n^b = o(a^n)$ for all constants $a > 1$ (for the exponential) or $a > 0$ (for the polynomial), $b > 0$.
* Factorials: Stirling's approximation $n! = \sqrt{2\pi n}\,(n/e)^n\,(1 + \Theta(1/n))$; hence $\lg(n!) = \Theta(n \lg n)$, $n! = o(n^n)$, $n! = \omega(2^n)$.
* Iterated logarithm $\lg^* n$ (how many times $\lg$ must be applied to reach $\le 1$) grows absurdly slowly: $\lg^* 2^{65536} = 5$.
* Fibonacci numbers $F_i = (\phi^i - \hat\phi^i)/\sqrt5$ with $\phi = (1+\sqrt5)/2 \approx 1.618$, so $F_i = \Theta(\phi^i)$.
* Sums: $\sum_{k=1}^n k = \frac{n(n+1)}2$; $\sum_{k=1}^n k^2 = \frac{n(n+1)(2n+1)}6$; $\sum_{k=0}^n x^k = \frac{x^{n+1}-1}{x-1}$ ($x \ne 1$), which is $\Theta(1)$ if $x < 1$ and $\Theta(x^n)$ if $x > 1$; $H_n = \sum_{k=1}^n \frac1k = \ln n + O(1)$; $\sum_{k=1}^n \lg k = \lg(n!) = \Theta(n\lg n)$.

**Growth ladder:** $1 \ll \lg^* n \ll \lg\lg n \ll \lg n \ll \lg^2 n \ll \sqrt n \ll n \ll n\lg n \ll n^2 \ll n^3 \ll n^{\lg n} \ll 2^n \ll n! \ll n^n$.

## Divide and Conquer
**Pattern.** *Divide* the problem into subproblems that are smaller instances of the same problem; *conquer* them recursively (directly when small enough); *combine* their solutions. If there are $a$ subproblems of size $n/b$ and dividing plus combining costs $f(n)$, then $T(n) = aT(n/b) + f(n)$.

| algorithm | split | combine | recurrence | result |
|---|---|---|---|---|
| [merge sort](#/merge_sort) | 2 halves | merge, $\Theta(n)$ | $2T(n/2) + \Theta(n)$ | $\Theta(n\lg n)$ |
| [counting inversions](#/inversions) | 2 halves | merge + count | $2T(n/2) + \Theta(n)$ | $\Theta(n\lg n)$ |
| [maximum subarray](#/max_subarray) | 2 halves | best crossing subarray, $\Theta(n)$ | $2T(n/2) + \Theta(n)$ | $\Theta(n\lg n)$ (a linear scan does $\Theta(n)$) |
| [recursive matrix multiply](#/matrix_multiply) | 8 products of half size | quadrant sums | $8T(n/2) + \Theta(n^2)$ | $\Theta(n^3)$ |
| [Strassen](#/strassen) | 7 products of half size | $\Theta(n^2)$ additions | $7T(n/2) + \Theta(n^2)$ | $\Theta(n^{\lg 7}) = O(n^{2.81})$ |
| [binary search](#/binary_search) | 1 half | none | $T(n/2) + \Theta(1)$ | $\Theta(\lg n)$ |
| [chip testing](#/chip_testing) | pair and discard | none | $T(n/2) + \Theta(n)$ | $\Theta(n)$ |

Lessons: the gain comes from the **number and size of subproblems**, not from the recursion itself (8 half-size products are no better than the triple loop); and small subproblems are best handed to a simple algorithm ([insertion/merge hybrid](#/insertion_merge_hybrids)).

## Solving Recurrences
Recurrences are stated with $T(n) = \Theta(1)$ for $n$ below a constant and usually without floors and ceilings, which do not change $\Theta$-bounds for the recurrences in this Part.

### Substitution method
Guess the form of the answer, then prove it by induction, finding the constants along the way.

*Example:* $T(n) = 8T(n/2) + n^2$. Guess $T(n) \le cn^3$: then $8c(n/2)^3 + n^2 = cn^3 + n^2$, which is **not** $\le cn^3$ — the induction fails even though the guess is right. Strengthen the hypothesis by subtracting a lower-order term: assume $T(n) \le cn^3 - dn^2$. Then
$$T(n) \le 8\left(c\tfrac{n^3}{8} - d\tfrac{n^2}{4}\right) + n^2 = cn^3 - 2dn^2 + n^2 \le cn^3 - dn^2 \quad\text{whenever } d \ge 1.$$
Choose $c$ large enough for the base case. (With $T(1) = 1$ the exact solution is $2n^3 - n^2$.)

*Pitfalls:* the constant must not grow during the induction — "$T(n) \le cn + n = O(n)$" proves nothing, because the claim was $T(n) \le cn$ with the *same* $c$. *Changing variables* helps with roots: for $T(n) = 4T(\sqrt n) + \lg^2 n$, put $m = \lg n$ and $S(m) = T(2^m)$, so $S(m) = 4S(m/2) + m^2 = \Theta(m^2\lg m)$, i.e. $T(n) = \Theta(\lg^2 n \,\lg\lg n)$.

### Recursion-tree method
Draw the tree of subproblems, total the cost of each level, and sum the levels; use the result as a guess or, done carefully, as a proof.

*Example:* $T(n) = 2T(n/3) + n$. Level $j$ has $2^j$ nodes of size $n/3^j$, costing $(2/3)^j n$ in total — a decreasing geometric series, so $T(n) \le n\sum_j (2/3)^j = 3n$ and $T(n) = \Theta(n)$ (the root's $n$ is a lower bound). If instead the level sums were equal, the answer would be (level cost) $\times$ (number of levels); if they grew, the leaves would dominate. This is the intuition behind the master theorem.

### Master theorem and Akra–Bazzi
For $T(n) = aT(n/b) + f(n)$ compare $f(n)$ with the watershed $n^{\log_b a}$ — leaves dominate, balanced, or root dominates ([Master Theorem](#/master_theorem)). For several subproblem sizes, $T(n) = \sum a_i T(b_i n) + g(n)$, find $p$ with $\sum a_i b_i^p = 1$ and compute $n^p(1 + \int_1^n g(u)/u^{p+1}\,du)$ ([Akra–Bazzi](#/akra_bazzi)).

### Other shapes (sum directly)
* $T(n) = T(n-1) + \Theta(n) \Rightarrow \Theta(n^2)$ (arithmetic series); $T(n) = T(n-1) + \Theta(1) \Rightarrow \Theta(n)$.
* $T(n) = 2T(n-1) + 1$, $T(0) = 0$ $\Rightarrow 2^n - 1$.
* $T(n) = T(n-1) + T(n-2) + \Theta(1) \Rightarrow \Theta(\phi^n)$.

## Probabilistic Analysis and Randomized Algorithms
**Indicator random variables.** $I\{A\} = 1$ if event $A$ occurs, else 0; $E[I\{A\}] = \Pr\{A\}$. Write a count as a sum of indicators and use **linearity of expectation**, which needs no independence. In the [hiring problem](#/hire_assistant) candidate $i$ is hired with probability $1/i$, so the expected number of hires is $H_n = \ln n + O(1)$. The same method gives $n(n-1)/4$ expected [inversions](#/inversions) and the expected comparisons of [randomized quicksort](#/randomized_quicksort).

**Probabilistic analysis vs. randomized algorithm.** Probabilistic analysis *assumes* a distribution over inputs and gives an *average-case* cost. A randomized algorithm makes its own random choices, so its *expected* cost holds for **every** input — no input is bad, only some coin flips are unlucky. See [probabilistic analysis](#/probabilistic_analysis).

**Uniform random permutations** ([Random Permutations](#/random_permutation)):
```text
RANDOMIZE-IN-PLACE(A[1..n])            # Fisher–Yates shuffle, Θ(n)
  for i = 1 to n
      swap A[i] with A[RANDOM(i, n)]
```
Invariant: just before iteration $i$, each of the $n!/(n-i+1)!$ possible ordered selections of $i-1$ elements appears in $A[1..i-1]$ with probability $(n-i+1)!/n!$. At termination ($i = n+1$) every permutation has probability $1/n!$. The alternative, sorting by random priorities from a large range, is $\Theta(n\lg n)$ and uniform provided the priorities are distinct. Picking `RANDOM(1, n)` instead of `RANDOM(i, n)` looks harmless but is **biased** (practice problem 10).

**Classic balls-in-bins results.**
* *Birthday paradox:* with $k$ people and $n$ equally likely birthdays, the expected number of pairs sharing a birthday is $\binom{k}{2}/n = k(k-1)/(2n)$, which reaches 1 at about $k \approx \sqrt{2n}$; for $n = 365$, 23 people give a match with probability $0.507$.
* *Coupon collector:* tossing balls uniformly into $b$ bins, the expected number of tosses until every bin is non-empty is $b H_b \approx b\ln b$.
* *Streaks:* the longest run of heads in $n$ fair flips is $\Theta(\lg n)$ in expectation.
* *Online hiring / secretary:* reject the first $k$ candidates, then hire the first one better than all of them. Success probability $\frac kn\sum_{i=k+1}^{n}\frac1{i-1} \approx \frac kn\ln\frac nk$, maximised at $k = n/e$ with value $1/e$ ([Online Hiring](#/online_hiring)).

## Common Mistakes & Exam Traps
- **$O$ is not $\Theta$.** "Insertion sort is $O(n^2)$" is true but says nothing about the best case; "merge sort is $O(n^3)$" is also true. When asked for a tight bound, give $\Theta$.
- **Best case ≠ lower bound.** "Insertion sort is $\Omega(n)$" (true for every input) differs from "its worst case is $\Omega(n^2)$".
- **Same constant in induction.** Substitution proofs fail if $c$ changes from the hypothesis to the conclusion.
- **Polynomial vs. logarithmic gaps.** Master-theorem cases 1 and 3 need an $n^\varepsilon$ gap; $n\lg n$ vs. $n$ is case 2 (extended), not case 3.
- **Exponents in logs and powers.** $\lg(n^2) = 2\lg n = \Theta(\lg n)$, but $2^{2n} = 4^n \ne O(2^n)$ and $\lg^2 n = (\lg n)^2 \ne \lg\lg n$.
- **Expectation vs. probability.** Linearity of expectation needs no independence; variances and "with high probability" statements usually do.
- **Average case needs a distribution.** State it ("all $n!$ orders equally likely"); for randomized algorithms say "expected, for every input".
- **Unequal splits.** $T(n/3) + T(2n/3) + n$ is not a master-theorem recurrence; use Akra–Bazzi or a recursion tree ($\Theta(n\lg n)$).
- **Hidden constants matter in practice.** Strassen and merge sort win only for large $n$; libraries switch to simple methods below a cutoff.

## Cheat Sheet
| algorithm | best | worst | average / expected | space | notes |
|---|---|---|---|---|---|
| [insertion sort](#/insertion_sort) | $\Theta(n)$ | $\Theta(n^2)$ | $\Theta(n^2)$, $n(n-1)/4$ shifts | $O(1)$ | stable, online, $\Theta(n + I)$ |
| [selection sort](#/selection_sort) | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $O(1)$ | $\le n-1$ swaps |
| [bubble sort](#/bubble_sort) | $\Theta(n^2)$ ($\Theta(n)$ early exit) | $\Theta(n^2)$ | $\Theta(n^2)$ | $O(1)$ | swaps $= I$ |
| [merge sort](#/merge_sort) | $\Theta(n\lg n)$ | $\Theta(n\lg n)$ | $\Theta(n\lg n)$ | $\Theta(n)$ | stable |
| [binary insertion sort](#/insertion_merge_hybrids) | $\Theta(n\lg n)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $O(1)$ | $\Theta(n\lg n)$ comparisons |
| [linear search](#/linear_search) | $\Theta(1)$ | $\Theta(n)$ | $(n+1)/2$ probes if present | $O(1)$ | optimal on unsorted data |
| [binary search](#/binary_search) | $\Theta(1)$ | $\lfloor\lg n\rfloor + 1$ probes | $\Theta(\lg n)$ | $O(1)$ | needs sorted, random access |
| [Horner](#/horner) | $\Theta(n)$ | $\Theta(n)$ | — | $O(1)$ | $n$ mults, $n$ adds |
| [matrix multiply](#/matrix_multiply) | $\Theta(n^3)$ | $\Theta(n^3)$ | — | $\Theta(n^2)$ | $pqr$ for rectangular |
| [Strassen](#/strassen) | $\Theta(n^{\lg 7})$ | $\Theta(n^{\lg 7})$ | — | $\Theta(n^2)$ | 7 products, 18 add/sub |
| [hiring](#/hire_assistant) | 1 hire | $n$ hires | $H_n$ hires | $O(1)$ | indicator variables |

**Key formulas.** Master theorem with $w = \log_b a$: $f = O(n^{w-\varepsilon}) \Rightarrow \Theta(n^w)$; $f = \Theta(n^w\lg^k n),\,k \ge 0 \Rightarrow \Theta(n^w\lg^{k+1} n)$; $f = \Omega(n^{w+\varepsilon})$ and $af(n/b) \le cf(n),\,c < 1 \Rightarrow \Theta(f)$. Akra–Bazzi: $\sum a_i b_i^p = 1$, $T = \Theta(n^p(1 + \int_1^n g(u)u^{-p-1}du))$. $\lg(n!) = \Theta(n\lg n)$; $H_n = \ln n + O(1)$; $\binom n2 = n(n-1)/2$; $E[\text{inversions}] = n(n-1)/4$; birthday threshold $\approx\sqrt{2n}$; coupon collector $bH_b$; secretary $k = n/e$, success $1/e$.

## Practice Problems
1. Rank by order of growth, grouping $\Theta$-equivalent functions: $n\lg n$, $\lg(n!)$, $n^{1.5}$, $2^{\lg n}$, $(\lg n)^{\lg n}$, $\sqrt n\lg^2 n$, $n(n-1)$, $4^{\lg n}$.
   **Solution.** Rewrite: $2^{\lg n} = n$; $4^{\lg n} = n^2$; $n(n-1) = \Theta(n^2)$; $\lg(n!) = \Theta(n\lg n)$; $(\lg n)^{\lg n} = n^{\lg\lg n}$, which beats every polynomial. Order: $\sqrt n\lg^2 n \ll 2^{\lg n} \ll \{n\lg n, \lg(n!)\} \ll n^{1.5} \ll \{n(n-1), 4^{\lg n}\} \ll (\lg n)^{\lg n}$. ($\sqrt n\lg^2 n = o(n)$ because $\lg^2 n = o(\sqrt n)$.)
2. True or false, with proof: (a) $2^{n+1} = O(2^n)$; (b) $2^{2n} = O(2^n)$; (c) $\max(f(n), g(n)) = \Theta(f(n) + g(n))$ for non-negative $f, g$.
   **Solution.** (a) True: $2^{n+1} = 2\cdot 2^n$, take $c = 2$. (b) False: $2^{2n}/2^n = 2^n \to \infty$, so no constant $c$ works. (c) True: $\frac12(f + g) \le \max(f,g) \le f + g$, so $c_1 = 1/2$, $c_2 = 1$.
3. Prove $\lg(n!) = \Theta(n\lg n)$ without Stirling's formula.
   **Solution.** Upper: $n! \le n^n$, so $\lg(n!) \le n\lg n$. Lower: at least $n/2$ of the factors $1, \dots, n$ are $\ge n/2$, so $n! \ge (n/2)^{n/2}$ and $\lg(n!) \ge \frac n2\lg\frac n2 = \frac n2\lg n - \frac n2 \ge \frac n4\lg n$ for $n \ge 4$.
4. Use the substitution method to show $T(n) = 3T(n/3) + n$ is $O(n\lg n)$.
   **Solution.** Assume $T(m) \le cm\lg m$ for $m < n$. Then $T(n) \le 3c\frac n3\lg\frac n3 + n = cn\lg n - cn\lg 3 + n \le cn\lg n$ whenever $c\lg 3 \ge 1$, i.e. $c \ge 1/\lg 3 \approx 0.63$; pick $c$ larger still so that the base cases hold (e.g. $n = 3$ … $8$, avoiding $n = 1$ where $n\lg n = 0$).
5. Solve $T(n) = 2T(n/4) + T(n/2) + n$ with a recursion tree.
   **Solution.** A node of size $m$ has children of sizes $m/4, m/4, m/2$, which add up to $m$; so every *complete* level costs exactly $n$. The shallowest leaf is at depth $\log_4 n$ and the deepest at $\log_2 n$. Hence $n\log_4 n \le T(n) \le n\log_2 n + O(n)$, and $T(n) = \Theta(n\lg n)$ (Akra–Bazzi agrees: $2/4 + 1/2 = 1$ gives $p = 1 = k$).
6. Solve with the master theorem, or explain why it does not apply: (a) $3T(n/2) + n^2$; (b) $8T(n/4) + n^{1.5}$; (c) $10T(n/3) + n^2$; (d) $T(n-1) + \lg n$.
   **Solution.** (a) $\log_2 3 \approx 1.585 < 2$; regularity $3(n/2)^2 = \frac34 n^2$: case 3, $\Theta(n^2)$. (b) $\log_4 8 = 1.5$: case 2, $\Theta(n^{1.5}\lg n)$. (c) $\log_3 10 \approx 2.096 > 2$: case 1, $\Theta(n^{\log_3 10})$. (d) Not of the form $aT(n/b)$; summing, $T(n) = \sum_{k \le n}\lg k + O(1) = \lg(n!) + O(1) = \Theta(n\lg n)$.
7. A permutation of $n \ge 3$ distinct numbers is chosen uniformly. What is the expected number of interior positions $2 \le i \le n-1$ that hold a value larger than both neighbours?
   **Solution.** Let $X_i$ indicate that $A[i] > A[i-1]$ and $A[i] > A[i+1]$. Among the three values at positions $i-1, i, i+1$, each is equally likely to be the largest, so $\Pr\{X_i = 1\} = 1/3$. By linearity, $E[\sum X_i] = (n-2)/3$.
8. Among 28 people (365 equally likely birthdays, ignore leap years), what is the expected number of pairs sharing a birthday? What is the probability that 23 people include a shared birthday?
   **Solution.** Expected pairs $\binom{28}{2}/365 = 378/365 \approx 1.036$. For 23 people, $\Pr\{\text{all distinct}\} = \prod_{i=0}^{22}(1 - i/365) \approx 0.4927$, so a shared birthday has probability $\approx 0.507$.
9. Using indicator variables, find the expected number of tosses into $b$ bins until every bin has a ball, and evaluate it for $b = 10$.
   **Solution.** Split the process into stages: stage $i$ starts when $i-1$ bins are full and ends at the next toss into an empty bin, which happens with probability $(b-i+1)/b$ per toss. A stage is a geometric trial with mean $b/(b-i+1)$. Summing, $\sum_{i=1}^b \frac{b}{b-i+1} = b\sum_{j=1}^b\frac1j = bH_b$. For $b = 10$: $10H_{10} \approx 29.29$ tosses.
10. A "shuffle" swaps $A[i]$ with $A[\text{RANDOM}(1, n)]$ for $i = 1..n$. Show it is not uniform for $n = 3$.
    **Solution.** It makes 3 independent choices from 3 values: $3^3 = 27$ equally likely runs. Each of the $3! = 6$ permutations would need probability $1/6$, i.e. $27/6 = 4.5$ runs — impossible. Enumerating the runs, three permutations occur 4 times and three occur 5 times. Fisher–Yates draws from $i..n$, giving $3\cdot2\cdot1 = 6$ equally likely runs, one per permutation.
