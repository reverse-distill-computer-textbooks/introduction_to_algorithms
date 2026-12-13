# Parallel Algorithms

## Introduction
Modern CPUs don't get dramatically faster on a single core anymore—instead, they give you 8, 16, or 128 cores. Introduced in CLRS 3rd edition (Ch. 27) and updated in the 4th edition (Ch. 26), **Task-Parallel (Multithreaded) Algorithms** use `spawn` and `sync` keywords to express parallelism cleanly without manually micromanaging thread pools, locks, or race conditions. You analyze algorithms with two numbers instead of one: **Work** ($T_1$, total CPU steps) and **Span** ($T_\infty$, critical-path length if you had infinite cores).

**Learning outcomes.** After this page you should be able to:
- explain the fork-join model (`spawn`, `sync`, `parallel for`), its serialization and its computation DAG;
- compute work, span and parallelism of a multithreaded procedure by writing and solving recurrences;
- state and prove the work law, the span law and the greedy-scheduler bound $T_P \le T_1/P + T_\infty$, and use them to predict speedup;
- recognise determinacy races and restructure code to avoid them;
- reproduce the standard examples (Fibonacci, matrix-vector and matrix products, merge sort with parallel merge, quicksort, scan) with their work/span bounds and explain why each design choice matters.

## What Problem Is It Solving?
- **Measuring parallel speedup cleanly:** How fast can a divide-and-conquer algorithm run on $P$ processors? [Brent's Theorem & Greedy Scheduling](#/brent_scheduling) proves $T_P \le T_1/P + T_\infty$, defining **parallelism** as $T_1 / T_\infty$.
- **Fixing serial bottlenecks in familiar algorithms:** Converting sequential loops or two-way merges into shallow trees so $P$ cores actually stay busy ([Parallel Fibonacci](#/p_fib), [Parallel Mat-Vec](#/p_mat_vec), [Parallel Matrix Multiply](#/p_matrix_multiply), [Parallel Merge Sort](#/p_merge_sort), [Parallel Randomized Quicksort](#/p_quicksort), [Parallel Scan, Stencil & LU](#/p_scan_stencil_lu)).

```mermaid
flowchart LR
  D["Compute DAG"] --> W["Work T₁\nTotal operations (serial cost)"]
  D --> S["Span T∞\nLongest dependency chain"]
  W --> B["Greedy Schedule Bound\nmax(T₁/P, T∞) ≤ T_P ≤ T₁/P + T∞"]
  S --> B
```

## The dynamic multithreading model
The programmer expresses **logical parallelism**; a runtime **scheduler** decides what actually runs where. Three keywords extend ordinary serial pseudocode:

| keyword | meaning |
|---|---|
| `spawn f(...)` | the child call may run in parallel with the rest of the parent (its *continuation*) |
| `sync` | wait until all children spawned so far by this procedure instance have returned; every procedure also performs an implicit `sync` before returning |
| `parallel for` | iterations may run concurrently; implemented as a balanced binary tree of spawns |

* **Serialization.** Deleting the three keywords leaves a serial program. If the multithreaded program has no races, every execution computes exactly what its serialization computes. This is why the model is easy to reason about: correctness is serial correctness plus race freedom.
* **Ideal parallel computer.** $P$ identical processors share a sequentially consistent memory; scheduling overhead is ignored. Constant-factor costs of spawning are absorbed into the analysis or removed by coarsening.
* **Computation DAG.** Vertices are *strands* (maximal instruction sequences with no `spawn`, `sync` or `return`); edges are *continuation*, *spawn*, *call* and *return* edges. Strands $u, v$ are *in series* if a path connects them, otherwise *logically in parallel*.

```text
P-SUM(A, lo, hi)                        // a typical fork-join procedure (own example)
  if hi - lo == 1: return A[lo]
  mid = floor((lo + hi) / 2)
  s1 = spawn P-SUM(A, lo, mid)          // child: may run in parallel ...
  s2 = P-SUM(A, mid, hi)                // ... with this continuation
  sync                                  // both halves are done after this line
  return s1 + s2                        // work Θ(n), span Θ(lg n)
```

## Performance measures and the laws
* **Work** $T_1$: number of vertices (total time on one processor).
* **Span** $T_\infty$: vertices on a longest path (time with unlimited processors).
* $T_P$: time on $P$ processors under a given scheduler.
* **Speedup** $T_1/T_P$; **linear** if $\Theta(P)$, **perfect linear** if $= P$.
* **Parallelism** $T_1/T_\infty$; **slackness** $(T_1/T_\infty)/P$.

| law | statement | reason |
|---|---|---|
| work law | $T_P \ge T_1/P$ | $P$ processors finish at most $P$ strands per step |
| span law | $T_P \ge T_\infty$ | strands on a path run one after another |
| greedy bound | $T_P \le T_1/P + T_\infty$ | complete steps $\le T_1/P$, incomplete steps $\le T_\infty$ |
| Brent's sharper form | $T_P \le (T_1 - T_\infty)/P + T_\infty$ | each incomplete step still executes a strand |

**Consequences.**
1. Speedup $\le \min(P, T_1/T_\infty)$: no superlinear speedup, and never more than the parallelism.
2. A greedy schedule is within a factor 2 of optimal: $T_P \le 2\max(T_1/P, T_\infty)$.
3. If the slackness is $s$, then $T_P \le (T_1/P)(1 + 1/s)$: near-perfect linear speedup when $s \gg 1$. Rule of thumb: aim for parallelism at least ten times the number of processors.

**Amdahl's law (companion material).** If a fraction $f$ of the work is inherently serial, that part lies on one path, so $T_\infty \ge f T_1$ and the parallelism is at most $1/f$. On $P$ processors the classical form is speedup $\le 1/(f + (1-f)/P)$. Work/span analysis refines Amdahl: it finds the serial bottleneck inside an algorithm (a serial merge, a serial partition) rather than assuming a fixed fraction.

## Analysing a multithreaded algorithm
**Composition.** For sub-computations $A$ and $B$:

| combination | work | span |
|---|---|---|
| $A$ then $B$ (series) | $T_1(A) + T_1(B)$ | $T_\infty(A) + T_\infty(B)$ |
| $A \parallel B$ (spawned) | $T_1(A) + T_1(B)$ | $\max(T_\infty(A), T_\infty(B))$ |
| `parallel for` with $n$ iterations | $\Theta(n) + \sum_i T_1(\text{iter}_i)$ | $\Theta(\lg n) + \max_i T_\infty(\text{iter}_i)$ |

**Recipe.**
1. Write the work recurrence exactly as for the serial algorithm (work ignores `spawn`).
2. Write the span recurrence: parallel calls contribute their maximum, serial parts add.
3. Solve both (master theorem, recursion tree, substitution — see [master theorem](#/master_theorem) and [Akra–Bazzi](#/akra_bazzi)).
4. Parallelism $= T_1/T_\infty$; compare $T_1$ with the best serial algorithm (*work efficiency*).

**Span recurrences you must recognise.**

| span recurrence | solution | where it appears |
|---|---|---|
| $S(n) = S(n/2) + \Theta(1)$ | $\Theta(\lg n)$ | parallel sum, loop control |
| $S(n) = S(n/2) + \Theta(\lg n)$ | $\Theta(\lg^2 n)$ | recursive matrix multiply with temporary |
| $S(n) = S(3n/4) + \Theta(\lg n)$ | $\Theta(\lg^2 n)$ | P-MERGE |
| $S(n) = S(n/2) + \Theta(\lg^2 n)$ | $\Theta(\lg^3 n)$ | P-MERGE-SORT |
| $S(n) = S(n/2) + \Theta(n)$ | $\Theta(n)$ | merge sort with serial merge |
| $S(n) = 2S(n/2) + \Theta(1)$ | $\Theta(n)$ | two waves in series (in-place matrix multiply) |
| $S(n) = 3S(n/2) + \Theta(1)$ | $\Theta(n^{\lg 3})$ | quadrant stencil |
| $S(n) = S(n-1) + \Theta(1)$ | $\Theta(n)$ | P-FIB |

## Determinacy races
A **determinacy race** occurs when two logically parallel instructions access the same memory location and at least one of them writes. The outcome then depends on the interleaving.

```text
RACY-COUNT(A, n)                        // own example: count positive entries
  c = 0
  parallel for i = 1 to n
      if A[i] > 0: c = c + 1            // read c, add, write c: updates can be lost
  return c
```
Two strands can both read $c = 5$ and both write 6, losing one increment. Most interleavings are harmless, so tests rarely reveal the bug. Fixes:
* give each strand its own output cell and combine after a `sync` (a reduction tree: work $\Theta(n)$, span $\Theta(\lg n)$);
* compute positions with a scan when strands must write a shared array ([parallel scan](#/p_scan_stencil_lu));
* locks or atomic instructions remove lost updates but serialize the contended location, and with non-associative or order-dependent updates the result may still vary between runs.

A safe pattern: **logically parallel strands write disjoint locations and read only data that no parallel strand writes**. In Rust this is enforced by the borrow checker (`split_at_mut`, `chunks_mut`), which is how this repository's implementations avoid races.

## How the algorithms relate
```mermaid
flowchart TB
  F["P-FIB: spawn/sync, DAG, work & span"] --> G["Greedy scheduling: T_P ≤ T₁/P + T∞"]
  F --> L["Parallel loops: P-MAT-VEC (span Θ(lg n) + iteration)"]
  L --> MM["Matrix multiply: loops vs recursion (Θ(n) vs Θ(lg² n))"]
  F --> MS["Merge sort: serial merge is the bottleneck"]
  MS --> PM["P-MERGE: median + binary search, span Θ(lg² n)"]
  F --> QS["Quicksort: serial partition is the bottleneck"]
  QS --> SC["Scan-based partition (P-SCAN, Θ(lg n) span)"]
  SC --> ST["Stencil DP and block LU: dependency structure limits span"]
```
The recurring lesson: spawning the recursive calls is easy; the **combine or split step** (merge, partition, addition of partial results) decides the span. The PRAM chapter of the 1st edition studies the same questions in a synchronous model — see the [PRAM overview](#/topic/pram), especially [parallel prefix](#/parallel_prefix).

## Algorithms & Trade-Offs

| Algorithm | Work $T_1$ | Span $T_\infty$ | Parallelism ($T_1 / T_\infty$) | Key Trade-Off |
|---|---|---|---|---|
| [Parallel Fibonacci](#/p_fib) | $\Theta(\phi^n)$ | $\Theta(n)$ | Exponential | Great for teaching DAGs, **terrible** algorithm in practice because recursive Fibonacci wastes exponential work. Fast span cannot rescue wasted work! |
| [P-MAT-VEC](#/p_mat_vec) (2 parallel loops) vs. naive race | $\Theta(n^2)$ | $\Theta(\lg n)$ | $\Theta(n^2 / \lg n)$ | Parallelizing the inner sum with a tree/race-free reduction preserves $\Theta(n^2)$ work while dropping span from $\Theta(n)$ to $\Theta(\lg n)$; writing directly to one shared accumulator causes a **determinacy race**. |
| [Parallel Matrix Multiply](#/p_matrix_multiply) (`P-MATRIX-MULTIPLY` vs. `-ADD`) | $\Theta(n^3)$ | $\Theta(\lg^2 n)$ vs. $\Theta(n)$ | $\Theta(n^3 / \lg^2 n)$ vs. $\Theta(n^2)$ | Spawning all 8 half-size products at once needs a temporary matrix and a parallel addition (span $\Theta(\lg^2 n)$, up to $\Theta(n^3)$ live temporary space); accumulating in place forces two waves of four products, which needs no extra space but has span $\Theta(n)$, like the loop version. |
| [Parallel Merge Sort](#/p_merge_sort) (serial merge vs. `P-MERGE`) | $\Theta(n \lg n)$ | $\Theta(n)$ vs. $\Theta(\lg^3 n)$ | $\Theta(\lg n)$ vs. $\Theta(n / \lg^2 n)$ | If you sort both halves in parallel *but* use ordinary sequential `MERGE`, the final merge takes $\Theta(n)$ span, killing multi-core speedup beyond $\lg n$ cores! Binary-searching inside `P-MERGE` fixes the bottleneck. |
| [Parallel Scan](#/p_scan_stencil_lu) (Two-Pass Up-Down) | $\Theta(n)$ | $\Theta(\lg n)$ | $\Theta(n / \lg n)$ | Avoids the $\Theta(n \lg n)$ work bloat of naive pointer-jumping scans by doing a binary-tree reduction upward then prefix sweep downward. |
| [Parallel Quicksort](#/p_quicksort) (serial vs. scan partition) | $\Theta(n\lg n)$ expected | $\Theta(n)$ vs. $O(\lg^2 n)$ w.h.p. | $\Theta(\lg n)$ vs. $\Theta(n/\lg n)$ | The serial partition is on the critical path; a scan-based partition fixes it at the cost of $\Theta(n)$ extra space. |
| [Stencil / Block LU](#/p_scan_stencil_lu) | $\Theta(n^2)$ / $\Theta(n^3)$ | $\Theta(n^{\lg 3})$ / $O(n\lg n)$ to $O(n\lg^2 n)$ | $\Theta(n^{0.415})$ / about $n^2/\lg n$ | Data dependencies (DP neighbours, the serial chain of pivots) bound the span, not the number of spawns. |

## Quick Rules of Thumb for CS Students
- **Don't lose work-efficiency:** A good parallel algorithm keeps $T_1$ asymptotically close to the best *serial* algorithm while shrinking $T_\infty$ to polylogarithmic ($O(\lg^k n)$).
- **Watch the combine step!** Parallel divide-and-conquer only scales if the *merge/combine* step (like `P-MERGE`) is also parallelized; otherwise Amdahl's Law caps your speedup at the serial combine step.
- **Avoid determinacy races:** Two parallel branches must never read/write the same memory location concurrently unless synchronized, or output changes non-deterministically depending on thread timing.
- **Coarsen:** stop spawning below a grain size and run the serial code; this removes overhead without hurting the asymptotic parallelism much.

## Worked example: a complete analysis
Analyse P-SUM above on $n$ elements, then predict its time for $n = 2^{20}$ on $P = 64$.
1. Work: $T_1(n) = 2T_1(n/2) + \Theta(1) = \Theta(n)$ (exactly $n$ leaves and $n - 1$ additions).
2. Span: the two calls are parallel, so $T_\infty(n) = T_\infty(n/2) + \Theta(1) = \Theta(\lg n)$ (exactly $\lg n$ addition levels plus a leaf).
3. Parallelism: $\Theta(n/\lg n)$; for $n = 2^{20}$, counting one unit per call (work $2n - 1 = 2\,097\,151$, span $\lg n + 1 = 21$), it is about $99\,864$.
4. Greedy bound for $P = 64$: $T_{64} \le 2\,097\,151/64 + 21 \approx 32\,768 + 21 = 32\,789$, versus the lower bound $32\,768$: speedup above $63.9$. With slackness about $1560$, the span term is negligible.

## Worked example: why the merge must be parallel
Sort $n = 2^{20}$ keys on $P = 256$ cores, counting one unit per comparison and ignoring constants.
* **Serial merge, parallel recursion.** $T_1 \approx n\lg n = 2^{20}\cdot 20 \approx 2.1\times10^7$; $T_\infty \approx 2n \approx 2.1\times10^6$ (merges of size $n, n/2, \dots$ on the critical path). Parallelism $\approx 10$. Even with 256 cores, $T_P \ge T_\infty \approx 2.1\times10^6$, so speedup $\le 10$.
* **P-MERGE.** $T_\infty \approx \lg^3 n = 8000$; parallelism $\approx 2.1\times10^7/8000 \approx 2600$, slackness $\approx 10$ on 256 cores, so a greedy scheduler gives $T_{256} \le 2.1\times10^7/256 + 8000 \approx 90\,000$, a speedup of roughly 230.

The work is the same in both versions; only the span of the combine step changed.

## Scheduling in practice (companion material)
Real runtimes (Cilk, Intel TBB, Java fork/join, Rayon) use **randomized work stealing**: each worker keeps a deque of spawned tasks, works at the bottom of its own deque, and when idle steals from the top of a random victim's deque. Its expected running time is $T_1/P + O(T_\infty)$, matching the greedy bound up to the constant on the span term, and its space is at most $P$ times the serial stack space. Steals are rare when parallelism is high, so the overhead is proportional to $P\,T_\infty$ rather than to $T_1$ — another reason to design for small span and large slackness, then **coarsen** the leaves of the recursion so that each task does enough work to amortize the spawn.

## Common mistakes / exam traps
1. Adding spans of spawned (parallel) calls instead of taking the maximum — or taking the maximum for calls made in series.
2. Forgetting the $\Theta(\lg n)$ span of `parallel for` loop control.
3. Writing $T_P \le \max(T_1/P, T_\infty)$; the max is the **lower** bound, the sum is the upper bound for greedy schedules.
4. Claiming speedup $> P$ or $>$ parallelism.
5. Judging an algorithm by parallelism alone: P-FIB has enormous parallelism and hopeless work.
6. Believing that a spawned recursion is automatically highly parallel: merge sort with a serial merge and quicksort with a serial partition both have only $\Theta(\lg n)$ parallelism.
7. "Fixing" a race by noting that addition is commutative; the lost update comes from read-modify-write interleaving, not from the order of additions.
8. Confusing determinacy races with deadlock: fork-join programs without locks cannot deadlock, but they can race.
9. Solving $S(n) = S(n/2) + \lg n$ as $\Theta(\lg n)$ (it is $\Theta(\lg^2 n)$).

## Cheat sheet

| quantity / algorithm | formula |
|---|---|
| work law, span law | $T_P \ge T_1/P$, $T_P \ge T_\infty$ |
| greedy | $T_P \le T_1/P + T_\infty$ (sharper $(T_1-T_\infty)/P + T_\infty$), $\le 2\,T_P^*$ |
| speedup, parallelism, slackness | $T_1/T_P$, $T_1/T_\infty$, $T_1/(P\,T_\infty)$ |
| parallel loop of $n$ iterations | work $\Theta(n) + \sum$, span $\Theta(\lg n) + \max$ |
| P-FIB | $\Theta(\phi^n)$, $\Theta(n)$ |
| P-MAT-VEC | $\Theta(n^2)$, $\Theta(n)$ (tree rows: $\Theta(\lg n)$) |
| matrix multiply loops / recursive with $T$ / two waves | $\Theta(n^3)$; span $\Theta(n)$ / $\Theta(\lg^2 n)$ / $\Theta(n)$ |
| parallel Strassen | $\Theta(n^{\lg 7})$, $\Theta(\lg^2 n)$ |
| P-MERGE | $\Theta(n)$, $\Theta(\lg^2 n)$; subproblem $\le 3n/4$ |
| P-MERGE-SORT | $\Theta(n\lg n)$, $\Theta(\lg^3 n)$, parallelism $\Theta(n/\lg^2 n)$ |
| P-QUICKSORT | $\Theta(n\lg n)$ exp.; span $\Theta(n)$ (serial partition), $O(\lg^2 n)$ (scan partition) |
| P-SCAN (two-pass) | $\Theta(n)$, $\Theta(\lg n)$ |
| quadrant stencil | $\Theta(n^2)$, $\Theta(n^{\lg 3})$ |
| block LU | $\Theta(n^3)$, $O(n\lg n)$ to $O(n\lg^2 n)$ |

## Practice problems
1. **Work and span from code.** Procedure Q$(n)$: if $n \le 1$ return; spawn Q$(n/2)$; Q$(n/2)$; sync; then a `parallel for` of $n$ iterations, each $\Theta(1)$. Find work, span and parallelism.
   **Solution.** Work $W(n) = 2W(n/2) + \Theta(n) = \Theta(n\lg n)$. Span $S(n) = S(n/2) + \Theta(\lg n) = \Theta(\lg^2 n)$ (the loop adds $\Theta(\lg n)$ for its spawn tree). Parallelism $\Theta(n/\lg n)$.

2. **Greedy bounds.** $T_1 = 10^6$, $T_\infty = 10^3$. Give the range of $T_P$ for $P = 100$ and $P = 2000$.
   **Solution.** $P = 100$: $\max(10^4, 10^3) = 10^4 \le T_{100} \le 10^4 + 10^3 = 1.1\times10^4$. $P = 2000$: $\max(500, 1000) = 1000 \le T_{2000} \le 500 + 1000 = 1500$. The parallelism is 1000, so 2000 processors cannot even double the speed of 1000.

3. **Spot the race.** In P-SUM, a student writes `spawn P-SUM-INTO(total, lo, mid)`, `P-SUM-INTO(total, mid, hi)`, where each leaf does `total = total + A[i]`. What goes wrong and how do you fix it?
   **Solution.** All leaves read and write the shared `total` logically in parallel: a determinacy race that can lose additions. Return partial sums and add them after `sync`, as P-SUM does.

4. **Amdahl.** A program spends 4% of its serial time in an inherently serial phase. Bound its parallelism and its speedup on 50 processors.
   **Solution.** $T_\infty \ge 0.04\,T_1$, so parallelism $\le 25$. Amdahl: speedup $\le 1/(0.04 + 0.96/50) = 1/0.0592 \approx 16.9$.

5. **Serial merge.** Show that merge sort with parallel recursive calls and a serial $\Theta(n)$ merge has parallelism $\Theta(\lg n)$.
   **Solution.** $T_1 = \Theta(n\lg n)$. $T_\infty(n) = T_\infty(n/2) + \Theta(n) = \Theta(n)$ (geometric series $n + n/2 + \dots \le 2n$). Ratio $\Theta(\lg n)$.

6. **Prefix-count without races.** Given an array and a predicate, write the elements satisfying it, in order, to a new array in $\Theta(n)$ work and $\Theta(\lg n)$ span.
   **Solution.** Flags $f_i \in \{0,1\}$ by a `parallel for`; exclusive scan of $f$ gives each kept element its output index; a second `parallel for` writes element $i$ to position $\text{scan}_i$ if $f_i = 1$. Each step has $\Theta(n)$ work and $\Theta(\lg n)$ span; the destinations are distinct, so there is no race.

7. **Two algorithms, one machine.** Algorithm A has $T_1 = n\lg n$, $T_\infty = n$; algorithm B has $T_1 = n\lg^2 n$, $T_\infty = \lg^2 n$. For $n = 2^{20}$, which is faster on $P = 32$? From what $P$ on is B guaranteed to beat A?
   **Solution.** A: $T_1 = 20\,971\,520$, $T_\infty = 1\,048\,576$, so $1\,048\,576 \le T_{32} \le 655\,360 + 1\,048\,576 = 1\,703\,936$. B: $T_1 = 419\,430\,400$, $T_\infty = 400$, so $T_{32} \ge 13\,107\,200$. A is faster. A can never beat $1\,048\,576$ (span law), while B finishes within $419\,430\,400/P + 400$; that is below $1\,048\,576$ once $P \ge 401$.

8. **Loop nesting.** Find work and span of: `parallel for i = 1 to n: parallel for j = 1 to i: B[i][j] = A[j][i]`.
   **Solution.** Work $\Theta(n) + \sum_{i}(\Theta(i) + \Theta(i)) = \Theta(n^2)$. Span $\Theta(\lg n) + \max_i \Theta(\lg i) + \Theta(1) = \Theta(\lg n)$. No race: each $(i, j)$ writes a different cell.

9. **Matrix-multiply recurrences.** Derive the span of the in-place two-wave recursive matrix multiply and explain why it is no better than the loop version.
   **Solution.** Each wave's four products run in parallel (span $M_\infty(n/2)$), the waves are in series: $M_\infty(n) = 2M_\infty(n/2) + \Theta(1) = \Theta(n)$. The loop version also has span $\Theta(n)$ (from the serial $k$ loop), so both have parallelism $\Theta(n^2)$; only the temporary-matrix version reaches $\Theta(n^3/\lg^2 n)$.

10. **Proof question.** Prove that every greedy schedule has at most $T_\infty$ incomplete steps.
    **Solution.** At the start of an incomplete step, let $G'$ be the unexecuted sub-DAG. The first vertex of each longest path in $G'$ has no unexecuted predecessor, so it is ready, and an incomplete step executes every ready strand. Hence the span of the remaining DAG decreases by 1 in each incomplete step; it starts at $T_\infty$ and never increases, so at most $T_\infty$ such steps occur.
