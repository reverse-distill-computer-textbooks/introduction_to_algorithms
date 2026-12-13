# Greedy Scheduling and Brent's Theorem

## What it is
A multithreaded computation is a DAG of unit-time **strands**. A **scheduler** maps strands to `P` processors. Two lower bounds apply to any scheduler (the **work law** `T_P ≥ T₁/P` and the **span law** `T_P ≥ T∞`), and Theorem 27.1 shows that a simple **greedy scheduler** nearly meets them: `T_P ≤ T₁/P + T∞` (Brent's theorem, 1974). Hence every greedy schedule is within a factor 2 of optimal, and achieves *linear speedup* when the parallelism `T₁/T∞` greatly exceeds `P`.

**Definitions used throughout.**

| Term | Meaning |
|---|---|
| work $T_1$ | number of vertices (unit strands) of the DAG = running time on one processor |
| span $T_\infty$ | number of vertices on a longest path (the *critical path*) = running time with unlimited processors |
| $T_P$ | running time of a particular schedule on $P$ processors |
| ready strand | a strand all of whose predecessors have finished |
| speedup | $T_1/T_P$; *linear* if $\Theta(P)$, *perfect linear* if exactly $P$ |
| parallelism | $T_1/T_\infty$, the largest speedup any number of processors can give |
| slackness | $(T_1/T_\infty)/P$, how much more parallelism there is than processors |

The two laws hold for *every* schedule: in one step $P$ processors do at most $P$ units of work, so $P\,T_P \ge T_1$; and the strands of a critical path must run one after another, so $T_P \ge T_\infty$. Consequently speedup can never exceed $P$ (no superlinear speedup in this model) and never exceeds the parallelism.

## How it works
At each time step the greedy scheduler executes as many ready strands (all predecessors finished) as there are processors:
* **complete step** — at least `P` strands are ready, so `P` run;
* **incomplete step** — fewer than `P` are ready, so all of them run.

There are at most `T₁/P` complete steps (each does `P` units of work). Every incomplete step shrinks the remaining span by one (all the strands on a longest remaining path are ready and get executed), so there are at most `T∞` of them. Adding the two bounds gives the theorem. [P-FIB](#/p_fib) and [P-MAT-VEC](#/p_mat_vec) are analysed with these quantities.

```mermaid
flowchart LR
  R["ready strands"] --> C{"≥ P ready?"}
  C -- "yes: complete step (P strands)" --> N["new ready strands"]
  C -- "no: incomplete step (all run)" --> N
  N --> R
```

Pseudocode of an (offline) greedy scheduler:

```text
GREEDY-SCHEDULE(G, P)
  for each strand v: indeg[v] = number of predecessors of v
  READY = { v : indeg[v] = 0 };  t = 0
  while some strand is unfinished
      t = t + 1
      B = any min(P, |READY|) strands removed from READY   // which ones is arbitrary
      run all strands of B during step t
      for each u in B, for each successor v of u
          indeg[v] = indeg[v] - 1
          if indeg[v] = 0: add v to READY
  return t                                                 // this is T_P
```

## Correctness: proof of the greedy bound
Let $G$ have work $T_1$ and span $T_\infty$, and fix any greedy schedule on $P$ processors.

1. **Complete steps.** Each complete step executes exactly $P$ strands, and only $T_1$ strands exist, so there are at most $\lfloor T_1/P \rfloor$ complete steps.
2. **Incomplete steps.** Let $G'$ be the sub-DAG of strands not yet executed when an incomplete step begins. Every source of $G'$ is ready, and the first vertex of *every* longest path of $G'$ is a source (otherwise the path could be extended backwards). An incomplete step runs all ready strands, hence all those first vertices, so the span of what remains drops by exactly 1. The span starts at $T_\infty$ and never increases, so there are at most $T_\infty$ incomplete steps.
3. Every step is complete or incomplete, so $T_P \le T_1/P + T_\infty$. $\blacksquare$

**Sharper (Brent's original) form.** Each incomplete step still executes at least one strand. With $k_c$ complete and $k_i \le T_\infty$ incomplete steps, $P k_c + k_i \le T_1$, so
$$T_P = k_c + k_i \le \frac{T_1 - k_i}{P} + k_i \le \frac{T_1 - T_\infty}{P} + T_\infty .$$

**Corollary 1 (factor 2).** The optimum satisfies $T_P^* \ge \max(T_1/P, T_\infty)$, so a greedy schedule has $T_P \le T_1/P + T_\infty \le 2\max(T_1/P,T_\infty) \le 2T_P^*$.

**Corollary 2 (near-perfect linear speedup).** Let the slackness be $s = (T_1/T_\infty)/P$. Then $T_\infty = T_1/(sP)$ and
$$T_P \le \frac{T_1}{P}\Big(1 + \frac{1}{s}\Big),$$
so the speedup is at least $P \cdot s/(s+1)$. A slackness of 10 already guarantees at least $10/11 \approx 91\%$ of perfect speedup.

## Worked example
An 8-strand fork-join DAG: strand $a$ forks four children $b,c,d,e$; $b,c$ join into $f$; $d,e$ join into $g$; $f,g$ join into $h$.

```text
          a
       / | | \
      b  c d  e
       \ /  \ /
        f    g
         \  /
          h          T1 = 8,  T∞ = 4 (for example a → b → f → h)
```

Greedy trace with $P = 2$ (ready strands taken in the order they became ready):

| step | ready before step | runs | kind |
|---|---|---|---|
| 1 | a | a | incomplete |
| 2 | b c d e | b c | complete |
| 3 | d e | d e | complete |
| 4 | f g | f g | complete |
| 5 | h | h | incomplete |

$T_2 = 5$. Check: lower bound $\max(8/2, 4) = 4$; upper bound $8/2 + 4 = 8$; sharper bound $(8-4)/2 + 4 = 6$; indeed $4 \le 5 \le 6$. With $P = 3$ the greedy schedule also takes 5 steps (a | b c d | e f | g | h), and $P = 4$ takes $4 = T_\infty$. (All three values were reproduced with the repository's `analyse`.)

**A schedule that meets the sharper bound exactly.** Let $G$ be a chain of 4 strands plus 8 independent strands, $P = 4$: $T_1 = 12$, $T_\infty = 4$. A greedy scheduler that unluckily runs the 8 independent strands first uses 2 complete steps, then 4 incomplete steps for the chain: $T_4 = 6 = (12-4)/4 + 4$. Starting the chain at once gives the optimum $4$. So greedy can be a factor $1.5$ off here; the factor 2 of Corollary 1 is the general worst case.

## Complexity
Simulation `O(n + e)` per run; the bound itself: `max(T₁/P, T∞) ≤ T_P ≤ T₁/P + T∞`.

Space for the simulation: $O(n + e)$ for in-degree counters, successor lists and the ready queue.

## When to use it
Reasoning about speedup of fork-join programs (Cilk, TBB, Rayon): predicts scalability from two numbers and explains why work-stealing schedulers perform well.

Real runtimes cannot see the whole DAG in advance; *randomized work stealing* (companion material) achieves expected time $T_1/P + O(T_\infty)$ online, so the same two-number analysis predicts real performance. The practical rule: design algorithms whose parallelism is far above the number of cores (slackness of about 10 or more) and let the scheduler do the rest.

## In this implementation
`analyse` returns work, span and the greedy makespan. Tests verify, on 300 random DAGs for `P ∈ {1,2,3,5,100}`, the work and span laws, Theorem 27.1 in integer form, the factor-2 corollary, and that a dependency chain never speeds up.

`analyse` takes `deps[v]` (the predecessors of `v`, all with smaller indices, so index order is a topological order), computes the span by a longest-path DP over that order, and simulates greedy steps with a FIFO ready queue, so ties are broken by the order in which strands became ready.

## Exam traps
* The upper bound is $T_1/P + T_\infty$ (a **sum**); the **max** is the lower bound.
* "Greedy" means *never leave a processor idle while a strand is ready*. It says nothing about **which** ready strands run, and the theorem holds for every choice.
* Incomplete steps are bounded by the span, **not** by the number of processors.
* Linear speedup needs $P = O(T_1/T_\infty)$; processors beyond the parallelism cannot help.
* Work and span count strands of the DAG, so wasted work (as in [P-FIB](#/p_fib)) inflates $T_1/P$ however large the parallelism looks.

## Practice problems
1. A computation has $T_1 = 2000$ and $T_\infty = 20$. Bound $T_{50}$ for a greedy scheduler from below and above.
   **Solution.** Lower: $\max(2000/50, 20) = 40$. Upper: $2000/50 + 20 = 60$; the sharper form gives $(2000-20)/50 + 20 = 59.6$, so $T_{50} \le 59$ whole steps. The speedup lies between $2000/59 \approx 33.9$ and $2000/40 = 50$.

2. Prove that no scheduler achieves a speedup above the parallelism.
   **Solution.** Speedup $= T_1/T_P \le T_1/T_\infty$, because the span law gives $T_P \ge T_\infty$.

3. A program has parallelism 400. How many processors can you use while guaranteeing at least 80% of perfect linear speedup with a greedy scheduler?
   **Solution.** Speedup $\ge P\,s/(s+1)$ with $s = 400/P$. We need $s/(s+1) \ge 0.8 \iff s \ge 4 \iff P \le 100$.

4. Two greedy schedulers break ties between ready strands differently. Can their makespans differ? Can either exceed $T_1/P + T_\infty$?
   **Solution.** They can differ: in the chain-plus-independent example, 4 versus 6 steps. Neither can exceed the bound, because the proof never used which ready strands were chosen.

5. Show that for $P = 1$ every greedy schedule takes exactly $T_1$ steps, and that the sharper bound is tight there.
   **Solution.** A DAG always has a ready strand until it is finished, and one processor runs exactly one strand per step, so $T_1$ steps. The sharper bound gives $(T_1 - T_\infty)/1 + T_\infty = T_1$.
