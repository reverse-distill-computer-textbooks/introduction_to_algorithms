# Sorting & Order Statistics

## Introduction
Sorting puts a collection into order, and order statistics asks for the $k$-th smallest item (like the minimum, maximum, or median). Almost every non-trivial CS system—databases, search engines, graphics pipelines, OS schedulers—depends on sorting or selecting quickly. In Part II of CLRS, you learn why general comparison sorting hits a speed wall at $\Omega(n \lg n)$, when you can break that wall, and how to find the median in linear time *without* sorting the whole array.

## Learning outcomes
After working through this Part you should be able to:
- prove the $\Omega(n \lg n)$ decision-tree lower bound for comparison sorting, and explain exactly which assumption counting, radix and bucket sort break;
- implement and analyse heaps (MAX-HEAPIFY, the $\Theta(n)$ BUILD-MAX-HEAP, heapsort, priority-queue operations) with loop invariants;
- analyse quicksort in the worst, best, balanced and expected cases, including the indicator-variable derivation of $\approx 2n\ln n$ expected comparisons;
- choose and analyse a linear-time sort (counting, radix, bucket) given the key structure, including stability requirements and digit-size choice;
- select the $i$-th smallest element in expected and in worst-case linear time, and solve the recurrences involved;
- reason about oblivious sorting (comparison networks, the 0-1 principle, bitonic sorting, columnsort) and their depth/size.

## What Problem Is It Solving?
- **Comparison-based sorting:** Reorder $n$ arbitrary items using only `<` comparisons ([Heapsort](#/heapsort), [Quicksort](#/quicksort), [Randomized Quicksort](#/randomized_quicksort), [Quicksort Variants](#/quicksort_variants)).
- **Linear-time sorting:** Exploit extra structure (small integers, fixed-length strings, uniform floats) to beat the $\Omega(n \lg n)$ comparison bound ([Counting Sort](#/counting_sort), [Radix Sort](#/radix_sort), [Bucket Sort](#/bucket_sort), [In-Place Linear Sort](#/in_place_linear_sort)).
- **Parallel/hardware sorting circuits:** Sort with fixed comparator wires whose schedule does not depend on data ([Comparison Networks](#/comparison_network), [Bitonic Sorter](#/bitonic_sorter), [Odd-Even Merge Sort](#/odd_even_merge_sort), [Permutation Networks](#/permutation_network)).
- **Order statistics:** Find the min/max ([Simultaneous Min & Max](#/min_max)) or exact $i$-th order statistic ([Randomized Select](#/randomized_select), [Worst-Case Linear Select](#/select_linear_time), [Weighted Median](#/weighted_median)) faster than sorting.

```mermaid
flowchart TD
  Q{"Can you exploit key structure\n(small ints / digits / uniform)? "} -->|No: comparisons only| C["Ω(n lg n) lower bound\n(Decision Tree)"]
  Q -->|Yes| L["O(n) / O(n+k) non-comparison\nCounting · Radix · Bucket"]
  C --> QS["Quicksort: fastest average,\nO(lg n) stack, O(n²) worst"]
  C --> HS["Heapsort: O(n lg n) worst,\nO(1) space, poorer cache"]
  C --> MS["Merge Sort: O(n lg n) worst,\nstable, O(n) space"]
```

## Algorithms & Trade-Offs

| Algorithm | Time (Avg / Worst) | Extra Space | Stable? | Key Trade-Off |
|---|---|---|---|---|
| [Quicksort](#/quicksort) / [Randomized Quicksort](#/randomized_quicksort) | $\Theta(n \lg n)$ exp. / $\Theta(n^2)$ worst | $O(\lg n)$ stack | No | Fastest in practice due to sequential cache scans and tiny inner loop. Randomizing pivots ([Randomized Quicksort](#/randomized_quicksort)) or 3-way partitioning ([Quicksort Variants](#/quicksort_variants)) avoids sorted-input blowups. |
| [Heapsort](#/heapsort) | $\Theta(n \lg n)$ / $\Theta(n \lg n)$ | $O(1)$ | No | Gives strict $O(n \lg n)$ worst case and zero heap allocation, **but** jumps around memory (`2i+1`), making it slower than Quicksort on modern caches. |
| [Counting Sort](#/counting_sort) | $\Theta(n + k)$ | $\Theta(n + k)$ | Yes | Linear time when keys live in $0..k$ with $k = O(n)$, **but** blows up memory if $k \gg n$. See [In-Place Linear Sort](#/in_place_linear_sort) for the 3-way trade-off between $O(n)$ time, stability, and $O(1)$ space. |
| [Radix Sort](#/radix_sort) | $\Theta(d(n + b))$ | $\Theta(n + b)$ | Yes | Beats comparison sorts on fixed-width keys (`u64`, fixed strings) by doing $d$ stable passes of base $b$. |
| [Bucket Sort](#/bucket_sort) | $\Theta(n)$ expected / $\Theta(n^2)$ worst | $\Theta(n)$ | Yes | Linear when inputs are uniformly distributed; degrades if all keys collide into one bucket. |
| [Randomized Select](#/randomized_select) vs. [Linear Select](#/select_linear_time) | $\Theta(n)$ exp. vs. $\Theta(n)$ worst | $O(1)$–$O(\lg n)$ | — | Both find the $k$-th smallest element without sorting. Median-of-medians ([Linear Select](#/select_linear_time)) guarantees $O(n)$ worst case, **but** its constant factor is high enough that Quickselect ([Randomized Select](#/randomized_select)) wins in almost all real code. |

## Quick Rules of Thumb for CS Students
- **Why $\Omega(n \lg n)$ is a law of nature for comparisons:** [Decision-Tree Lower Bound](#/decision_tree_lower_bound) shows any comparison sort needs $\lg(n!) = \Theta(n \lg n)$ comparisons in the worst case—so when you see an $O(n)$ sort, *always* ask what non-comparison assumption made it possible!
- **Need top-$k$ or streaming max?** Don't sort; use a [Priority Queue](#/heap_priority_queue) (`BUILD-MAX-HEAP` takes $\Theta(n)$, not $\Theta(n \lg n)$!) or [Simultaneous Min & Max](#/min_max) ($3\lfloor n/2\rfloor$ comparisons instead of $2n$).
- **Need stability *and* speed?** Remember [In-Place Linear Sort](#/in_place_linear_sort): you normally cannot get linear time, stability, *and* $O(1)$ extra space simultaneously without specialized tricks.

## The unifying theory

### 1. The comparison model and its lower bound
A **comparison sort** learns about its input only through comparisons $a_i \le a_j$. Fix $n$; the algorithm's possible executions form a binary **decision tree** whose leaves are output permutations. With distinct keys all $n!$ orderings must reach different leaves, and a binary tree of height $h$ has at most $2^h$ leaves, so
$$h \ge \lg(n!) \ge \lg\big((n/2)^{n/2}\big) = \tfrac n2 \lg n - \tfrac n2 = \Omega(n\lg n).$$
The average leaf depth is also $\ge \lg(n!)$ (external path length of a binary tree with $L$ leaves is $\ge L\lg L$), so the bound holds on average and for randomized algorithms. Consequences: [heapsort](#/heapsort) and [merge sort](#/merge_sort) are asymptotically optimal; [randomized quicksort](#/randomized_quicksort) is optimal in expectation; and any priority queue with $o(\lg n)$ INSERT *and* EXTRACT-MIN is impossible. The same counting technique gives $\lceil\lg(n+1)\rceil$ for searching, $\lg\binom{2n}{n}$ for [merging](#/merging_lower_bound), $\Omega(n\lg n)$ for [matching water jugs](#/water_jugs) and $\Theta(n \lg(n/k))$ for [k-sorting](#/k_sorting). Details: [decision-tree lower bound](#/decision_tree_lower_bound).

### 2. Heaps
A binary max-heap is an array viewed as a nearly complete binary tree with $A[\text{parent}(i)] \ge A[i]$ (0-based: parent $\lfloor (i-1)/2\rfloor$, children $2i+1, 2i+2$; height $\lfloor\lg n\rfloor$; leaves $\lfloor n/2\rfloor..n-1$).
- **MAX-HEAPIFY** (sift down, needs both child subtrees to be heaps): $O(h)$.
- **BUILD-MAX-HEAP** (MAX-HEAPIFY from $\lfloor n/2\rfloor - 1$ down to 0): $\sum_h \lceil n/2^{h+1}\rceil O(h) = O(n\sum h/2^h) = O(n)$.
- **HEAPSORT:** build, then $n-1$ times swap the root to the end and sift down: $\Theta(n\lg n)$, in place, unstable.
- **Priority queue:** MAXIMUM $\Theta(1)$; INSERT, EXTRACT-MAX, INCREASE-KEY, DELETE $O(\lg n)$ ([priority queue](#/heap_priority_queue)). Building by repeated insertion is $\Theta(n\lg n)$ in the worst case ([comparison](#/heap_build_by_insertion)); $d$-ary heaps trade cheaper inserts for costlier extracts ([d-ary heap](#/d_ary_heap)); a [Young tableau](#/young_tableau) is a 2-D analogue.

### 3. Quicksort and partitioning
PARTITION rearranges $A[p..r]$ around a pivot $x$ in $\Theta(n)$ time. Lomuto (used by [quicksort](#/quicksort)) places $x$ at its final index $q$ and recurses on $A[p..q-1]$, $A[q+1..r]$; Hoare ([Hoare partition](#/hoare_quicksort)) returns a split point $j$ and recurses on $A[p..j]$, $A[j+1..r]$.

| Split | Recurrence | Solution |
|---|---|---|
| always $0 : n-1$ (sorted input, fixed pivot) | $T(n) = T(n-1) + \Theta(n)$ | $\Theta(n^2)$ |
| always even | $T(n) = 2T(n/2) + \Theta(n)$ | $\Theta(n\lg n)$ |
| always $1 : 9$ | $T(n) = T(n/10) + T(9n/10) + \Theta(n)$ | $\Theta(n\lg n)$ (depth $\log_{10/9} n$) |
| random pivot | expected | $\Theta(n\lg n)$ |

**Expected comparisons of randomized quicksort.** Let $z_1 < \dots < z_n$ be the sorted keys and $X_{ij} = 1$ if $z_i$ and $z_j$ are ever compared. They are compared iff the first pivot chosen from $\{z_i, \dots, z_j\}$ is $z_i$ or $z_j$ (otherwise a pivot between them separates them forever). Each of the $j - i + 1$ elements is equally likely to be first, so $\Pr[X_{ij} = 1] = \frac{2}{j-i+1}$ and
$$E[X] = \sum_{i<j}\frac{2}{j-i+1} = 2(n+1)H_n - 4n \approx 2n\ln n \approx 1.39\,n\lg n.$$
Exact values: $8/3 \approx 2.67$ for $n=3$, $29/6 \approx 4.83$ for $n=4$, $37/5 = 7.4$ for $n=5$ — exactly the average comparison counts the repo measures for its quicksort over all permutations ([decision-tree lower bound](#/decision_tree_lower_bound) demo). Duplicates are handled by three-way partitioning ([quicksort variants](#/quicksort_variants)); the same partition-and-recurse-on-one-side idea gives selection, and partitioning around an interval gives [fuzzy sorting](#/fuzzy_sort).

### 4. Linear-time sorting: breaking the bound with key structure
- **[Counting sort](#/counting_sort)** (keys in $0..k$): count, prefix-sum, place right-to-left; $\Theta(n+k)$, **stable**.
- **[Radix sort](#/radix_sort)** ($d$ digits, each in $0..b-1$): sort by the least significant digit first with a **stable** sort, then the next, …; $\Theta(d(n+b))$. Correctness by induction on the number of digits processed: after pass $t$ the keys are sorted by their last $t$ digits, because ties in digit $t$ keep the order from pass $t-1$ — which is why stability is essential. For $n$ keys of $b$ bits split into $r$-bit digits the cost is $\Theta\big(\tfrac br (n + 2^r)\big)$, minimised near $r = \lg n$ (when $b > \lg n$), giving $\Theta(bn/\lg n)$. Variable-length keys: [variable-length sort](#/variable_length_sort).
- **[Bucket sort](#/bucket_sort)** (uniform reals in $[0,1)$): $n$ buckets plus insertion sort; $E[\sum n_i^2] = n(2 - 1/n)$ gives expected $\Theta(n)$, worst case $\Theta(n^2)$.
- **Space/stability trade-offs:** you cannot easily have linear time, stability and $O(1)$ extra space all at once ([in-place linear sort](#/in_place_linear_sort)).

### 5. Order statistics
The $i$-th order statistic is the $i$-th smallest element; the (lower) median is $i = \lfloor (n+1)/2 \rfloor$.
- **Minimum:** $n-1$ comparisons, necessary and sufficient (every non-minimum must lose once). **Min and max together:** process elements in pairs — compare the pair, then the smaller with the current min and the larger with the current max: at most $3\lfloor n/2\rfloor$ comparisons ([min & max](#/min_max)); **second smallest:** $n + \lceil\lg n\rceil - 2$ via a [tournament](#/tournament_selection).
- **[Randomized select](#/randomized_select):** partition around a random pivot and recurse into the one side that contains rank $i$. Call a pivot *good* if its rank lies in the middle half; this happens with probability ≥ 1/2, and then the side we recurse into has at most $3n/4$ elements. Split the run into phases, a phase ending at the first good pivot: a phase lasts an expected ≤ 2 partitions, each costing $O(\text{current size})$, and after phase $t$ the size is at most $(3/4)^t n$. So $E[T(n)] \le \sum_{t\ge0} 2c(3/4)^t n = 8cn = O(n)$. Worst case $\Theta(n^2)$.
- **[Worst-case linear SELECT](#/select_linear_time)** (median of medians): groups of 5, recursively find the median $x$ of the $\lceil n/5\rceil$ group medians, partition around $x$. At least $3\left(\lceil \tfrac12\lceil n/5\rceil\rceil - 2\right) \ge \tfrac{3n}{10} - 6$ elements are on each side of $x$, so
$$T(n) \le T(\lceil n/5\rceil) + T(7n/10 + 6) + O(n) = O(n),$$
by substitution, because $\tfrac15 + \tfrac7{10} = \tfrac9{10} < 1$ (the recursion shrinks geometrically).
- Applications: [the i largest numbers](#/largest_i_numbers), [weighted median](#/weighted_median), [median of two sorted arrays](#/median_two_sorted) in $O(\lg n)$.

### 6. Oblivious sorting: comparison networks
A [comparison network](#/comparison_network) fixes its comparators in advance; its **depth** is the parallel time. The **0-1 principle** (a network that sorts all $2^n$ binary inputs sorts everything) follows from the fact that comparators commute with monotone functions. [Bitonic sorter](#/bitonic_sorter) and [odd-even merge sort](#/odd_even_merge_sort) have depth $\frac12\lg n(\lg n+1)$; [permutation networks](#/permutation_network) realise every permutation; [columnsort](#/columnsort) sorts an $r\times s$ matrix with four rounds of column sorts when $r \ge 2(s-1)^2$.

## How the algorithms relate
```mermaid
flowchart LR
  P["PARTITION"] --> QS["quicksort / Hoare / 3-way"]
  P --> RS["randomized select"]
  P --> LS["median-of-medians SELECT"]
  P --> FZ["fuzzy sort"]
  H["binary heap"] --> HS["heapsort"]
  H --> PQ["priority queue"]
  PQ --> TOP["top-i, k-way merge, k-sorting"]
  CS["counting sort (stable)"] --> RX["radix sort"]
  LB["decision-tree bound"] -.-> HS
  LB -.-> QS
  ZO["0-1 principle"] --> BN["bitonic / odd-even / columnsort"]
```
- PARTITION is the shared engine of quicksort and selection: quicksort recurses on both sides ($\Theta(n\lg n)$), select on one side ($\Theta(n)$).
- The heap powers heapsort, priority queues, top-$i$ selection, $k$-way merging and finishing a $k$-sorted array.
- Stability of counting sort is what makes LSD radix sort correct.
- The lower bound explains why quicksort, merge sort and heapsort cannot be beaten by a comparison sort, and why the linear sorts need extra assumptions.
- Networks and columnsort are oblivious, so the 0-1 principle proves them correct.

## Worked examples

**Example 1 — LSD radix sort.** Sort `512, 307, 145, 913, 240, 318, 705` (3 decimal digits, stable counting sort per digit).
```text
by units digit : 240 512 913 145 705 307 318
by tens digit  : 705 307 512 913 318 240 145
by hundreds    : 145 240 307 318 512 705 913
```
Check the stability steps: in pass 2, 705 and 307 share tens digit 0 and keep their pass-1 order (705 first, since its units digit 5 < 7); in pass 3, 307 and 318 share hundreds digit 3 and stay in pass-2 order (07 < 18). Cost: 3 passes × Θ(7 + 10).

**Example 2 — expected comparisons of randomized quicksort, $n = 4$.** Pairs at distance 1 (3 pairs) are always compared: $3 \times 1$. Pairs at distance 2 (2 pairs) are compared with probability $2/3$: $4/3$. The pair $z_1, z_4$ is compared with probability $2/4$: $1/2$. Total $3 + 4/3 + 1/2 = 29/6 \approx 4.83$, and the formula $2(n+1)H_n - 4n = 10\cdot\frac{25}{12} - 16 = \frac{29}{6}$ agrees. The worst case is $\binom42 = 6$ comparisons and the lower bound is $\lceil\lg 24\rceil = 5$ (average ≥ $\lg 24 \approx 4.58$).

**Example 3 — BUILD-MAX-HEAP** on `[3, 9, 2, 1, 4, 5]`: $i=2$: 2 swaps with child 5 → `[3,9,5,1,4,2]`; $i=1$: 9 ≥ children 1, 4; $i=0$: 3 swaps with 9, then with 4 → `[9,4,5,1,3,2]`. Three swaps; the bound is the sum of heights $2 + 1 + 1 = 4$.

## Common mistakes / exam traps
- Claiming an $O(n)$ **comparison** sort, or saying counting sort "beats the lower bound" without saying it does not compare.
- BUILD-MAX-HEAP is $\Theta(n)$; heapsort is $\Theta(n\lg n)$. The $n/2 \times O(\lg n)$ argument is not tight.
- Quicksort's $\Theta(n^2)$ worst case occurs on **sorted** input with a fixed first/last pivot, and on all-equal input with Lomuto partitioning.
- "Expected $\Theta(n\lg n)$" for randomized quicksort holds for **every** input (randomness in the algorithm); bucket sort's expected $\Theta(n)$ needs **random input**.
- Radix sort must process the **least** significant digit first and must use a **stable** digit sort.
- Counting sort is linear only when $k = O(n)$; radix sort is linear only when $d$ is constant and $b = O(n)$.
- In SELECT, the $i$-th largest is the $(n-i+1)$-th smallest.
- Median of medians with groups of 5 gives $7n/10 + 6$, not $n/2$; the guaranteed fraction comes from half the groups contributing 3 elements each.
- Stable vs. in place: merge sort and counting sort are stable but not in place; heapsort and quicksort are in place (quicksort up to its stack) but not stable; insertion sort is both but quadratic.
- Sorting-network depth is not size; the 0-1 principle applies to networks, not to adaptive algorithms.

## Cheat sheet

| Algorithm | Worst | Average / expected | Best | Extra space | Stable | In place |
|---|---|---|---|---|---|---|
| [insertion sort](#/insertion_sort) | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n)$ | $O(1)$ | yes | yes |
| [merge sort](#/merge_sort) | $\Theta(n\lg n)$ | $\Theta(n\lg n)$ | $\Theta(n\lg n)$ | $\Theta(n)$ | yes | no |
| [heapsort](#/heapsort) | $\Theta(n\lg n)$ | $\Theta(n\lg n)$ | $\Theta(n\lg n)$ (distinct) | $O(1)$ | no | yes |
| [quicksort](#/quicksort) | $\Theta(n^2)$ | $\Theta(n\lg n)$ | $\Theta(n\lg n)$ | $O(\lg n)$–$O(n)$ stack | no | yes |
| [counting sort](#/counting_sort) | $\Theta(n+k)$ | $\Theta(n+k)$ | $\Theta(n+k)$ | $\Theta(n+k)$ | yes | no |
| [radix sort](#/radix_sort) | $\Theta(d(n+b))$ | same | same | $\Theta(n+b)$ | yes | no |
| [bucket sort](#/bucket_sort) | $\Theta(n^2)$ | $\Theta(n)$ (uniform input) | $\Theta(n)$ | $\Theta(n)$ | yes | no |
| [randomized select](#/randomized_select) | $\Theta(n^2)$ | $\Theta(n)$ | $\Theta(n)$ | $O(1)$ + stack | — | yes |
| [SELECT](#/select_linear_time) | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $O(\lg n)$ stack | — | yes |

Key formulas:
- $\lg(n!) = n\lg n - n\lg e + \tfrac12\lg(2\pi n) + o(1) = \Theta(n\lg n)$; $\lceil\lg n!\rceil = 0,1,3,5,7,10,13,16$ for $n = 1..8$.
- Heap: parent $\lfloor (i-1)/2\rfloor$, children $2i+1, 2i+2$ (0-based); height $\lfloor \lg n\rfloor$; ≤ $\lceil n/2^{h+1}\rceil$ nodes of height $h$; $\sum_{h\ge0} h/2^h = 2$.
- Randomized quicksort: $\Pr[z_i, z_j \text{ compared}] = 2/(j-i+1)$; $E[\text{comparisons}] = 2(n+1)H_n - 4n \approx 1.39\,n\lg n$.
- Radix: $\Theta\big(\tfrac br(n + 2^r)\big)$, best $r \approx \min(b, \lg n)$.
- Bucket: $E[n_i^2] = 2 - 1/n$.
- SELECT: $T(n) \le T(\lceil n/5\rceil) + T(7n/10+6) + O(n)$; at least $3n/10 - 6$ elements on each side of the pivot.
- Min & max: $3\lfloor n/2\rfloor$ comparisons; minimum alone $n-1$; second smallest $n + \lceil\lg n\rceil - 2$.
- Bitonic/odd-even merge sorting networks: depth $\tfrac12\lg n(\lg n+1)$.

## Practice problems

1. **Choosing a sort.** For each situation name a suitable algorithm and justify it: (a) $10^7$ 32-bit integers, speed matters, memory is plentiful; (b) an embedded controller sorting 2000 readings with a hard deadline and no spare memory; (c) records that must stay in their original order among equal keys, $n = 10^5$, keys arbitrary strings; (d) $10^6$ doubles drawn uniformly from $[0, 1)$.

   **Solution.** (a) [Radix sort](#/radix_sort) with 8- or 16-bit digits: 4 or 2 stable counting-sort passes, $\Theta(n)$. (b) [Heapsort](#/heapsort): $\Theta(n\lg n)$ worst case, $O(1)$ extra space (quicksort risks $\Theta(n^2)$). (c) A stable comparison sort: [merge sort](#/merge_sort), $\Theta(n\lg n)$ with $\Theta(n)$ space. (d) [Bucket sort](#/bucket_sort): expected $\Theta(n)$ under the uniform assumption.

2. **Exact quicksort expectation.** Compute the expected number of comparisons of randomized quicksort on 5 distinct keys, and compare with the worst case and the lower bound.

   **Solution.** Distance 1: 4 pairs × 1 = 4; distance 2: 3 pairs × 2/3 = 2; distance 3: 2 pairs × 2/4 = 1; distance 4: 1 pair × 2/5 = 0.4. Total $7.4 = 37/5$ (also $2\cdot 6\cdot H_5 - 20 = 12 \cdot \frac{137}{60} - 20 = \frac{37}{5}$). Worst case $\binom52 = 10$; lower bound $\lceil \lg 120\rceil = 7$ worst case and $\lg 120 \approx 6.91$ on average.

3. **Heap operations.** Starting from `[3, 9, 2, 1, 4, 5]`, build a max-heap, then perform EXTRACT-MAX and INSERT 7. Give each array.

   **Solution.** Build (Example 3): `[9, 4, 5, 1, 3, 2]`. EXTRACT-MAX returns 9; 2 moves to the root and sinks below 5: `[5, 4, 2, 1, 3]`. INSERT 7 at index 5 (parent 2 holds 2): swap → index 2 (parent 0 holds 5): swap → `[7, 4, 5, 1, 3, 2]`.

4. **Radix digit size.** You sort $n = 2^{20}$ keys of $b = 64$ bits. Compare $r = 8$, $r = 16$ and $r = 20$ using the cost $\frac{b}{r}(n + 2^r)$.

   **Solution.** $r = 8$: $8 (2^{20} + 256) \approx 8.4\times10^6$. $r = 16$: $4 (2^{20} + 65536) \approx 4.46\times10^6$. $r = 20$: $\lceil 64/20\rceil = 4$ passes of $(2^{20} + 2^{20})$: $\approx 8.4\times10^6$. $r = 16$ is best here — near $\lg n$, but rounding the number of passes matters.

5. **Lower bound arithmetic.** Merge sort's worst case on $n$ keys is $n\lceil\lg n\rceil - 2^{\lceil\lg n\rceil} + 1$ comparisons. Compare with $\lceil \lg n!\rceil$ for $n = 10$.

   **Solution.** Merge sort: $10 \cdot 4 - 16 + 1 = 25$. Lower bound: $10! = 3\,628\,800$ lies between $2^{21} = 2\,097\,152$ and $2^{22} = 4\,194\,304$, so $\lceil\lg 10!\rceil = 22$. Merge sort is 3 comparisons above the bound.

6. **Min and max.** How many comparisons does the pairwise method use for $n = 11$ and for $n = 12$?

   **Solution.** $n = 11$ (odd): set min = max = first element, then 5 pairs × 3 = 15 = $3\lfloor 11/2\rfloor$. $n = 12$ (even): compare the first two (1 comparison) to initialise min and max, then 5 pairs × 3 = 15, total 16 = $3n/2 - 2$, within the bound $3\lfloor n/2\rfloor = 18$.

7. **SELECT recurrence.** Prove by substitution that $T(n) \le T(n/5) + T(7n/10) + an$ implies $T(n) \le 10an$ (ignore floors and the $+6$).

   **Solution.** Assume $T(m) \le 10am$ for $m < n$. Then $T(n) \le 10a\frac n5 + 10a\frac{7n}{10} + an = 2an + 7an + an = 10an$. The induction closes because the fractions sum to $9/10 < 1$; with groups of 3 they would sum to $1/3 + 2/3 = 1$ and the argument fails.

8. **Stable sorting by two keys.** You have student records with (surname, first name). Explain how to sort by surname, breaking ties by first name, using any stable sort twice, and why the order of the two passes matters.

   **Solution.** First sort by first name, then stable-sort by surname. The second pass orders surnames; among equal surnames it keeps the first-name order from pass 1 — the same principle as LSD radix sort (least significant key first). Doing the passes in the other order would end up sorted by first name only.

9. **Top items.** From $n = 10^6$ unsorted scores you need the 50 best in order. Give the costs of sorting, heap-extract and select-then-sort, and recommend one.

   **Solution.** Sorting: $\Theta(n\lg n) \approx 2\times10^7$ comparisons. Heap: $\Theta(n) + 50\cdot O(\lg n) \approx 2\times10^6 + 2000$. Select-then-sort: $\Theta(n)$ (larger constant for median of medians, or expected linear with randomized select) $+ 50 \lg 50 \approx 300$. Heap or quickselect; both are linear here, and the heap (or a streaming min-heap of size 50) is simplest. See [the i largest numbers](#/largest_i_numbers).

10. **Networks.** What are the depth and size of the bitonic sorting network on 32 wires, and how many binary inputs would an exhaustive 0-1 check need?

    **Solution.** $\lg 32 = 5$: depth $5\cdot6/2 = 15$, size $\frac{32}{4}\cdot5\cdot6 = 240$. The 0-1 check needs $2^{32} \approx 4.3\times10^9$ inputs — feasible by machine, but the inductive half-cleaner proof is what one writes in an exam.
