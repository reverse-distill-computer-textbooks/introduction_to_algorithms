# Parallel Fibonacci & Work-Span Analysis

## What it is
The 3rd edition added a chapter on **multithreaded algorithms** (renamed *Parallel Algorithms* in the 4th), using a simple **dynamic multithreading** model: the programmer states *logical* parallelism with `spawn`, `sync` and `parallel for`; a runtime scheduler maps it to processors. `P-FIB` is the introductory example.

**The keywords, precisely.**
* `spawn f(...)` — the child call *may* run in parallel with the code after it in the parent (the *continuation*). It does not force parallelism.
* `sync` — the procedure waits until **all children it has spawned** have finished. Every procedure performs an implicit `sync` before it returns, so a call never finishes while its spawned children are still running.
* `parallel for` — the loop's iterations may run concurrently (see [P-MAT-VEC](#/p_mat_vec)).
* **Serial projection (serialization):** delete `spawn`, `sync` and `parallel` and you obtain an ordinary serial program computing the same result. A race-free multithreaded program always produces the result of its serialization.

## How it works
```
P-FIB(n):                                   parent
  if n ≤ 1: return n                          │
  x = spawn P-FIB(n-1)   ← may run in parallel│ ╲
  y = P-FIB(n-2)                              │  child
  sync                   ← wait for children  │ ╱
  return x + y
```
The execution is a **computation DAG** of strands. Two measures describe it:
* **Work** `T₁` — total time on one processor (number of vertices).
* **Span** `T∞` — time on unlimited processors (longest path, the *critical path*).

Laws: `T_P ≥ T₁/P` (work law) and `T_P ≥ T∞` (span law). The **parallelism** `T₁/T∞` is the maximum possible speedup. For P-FIB: `T₁(n) = Θ(φⁿ)`, `T∞(n) = Θ(n)`, so parallelism is `Θ(φⁿ/n)` — enormous. A greedy scheduler achieves `T_P ≤ T₁/P + T∞`.

```mermaid
flowchart TB
  F5["fib(5)"] --> F4["fib(4) (spawned)"]
  F5 --> F3["fib(3)"]
  F4 --> F3b["fib(3)"]
  F4 --> F2["fib(2)"]
  F4 -.sync.-> S["+"]
  F3 -.sync.-> S
```

**The computation DAG.** A *strand* is a maximal run of instructions with no `spawn`, `sync` or `return`. Edges record dependencies:
* *continuation* edge — strand $u$ to the next strand $u'$ of the same procedure instance;
* *spawn* edge — the spawning strand to the first strand of the child;
* *call* edge — an ordinary call (the parent waits, no parallelism);
* *return* edge — the child's last strand to the strand after the matching `sync` (or after the call).

Two strands are **logically in parallel** if neither reaches the other by a path, and **in series** otherwise.

**Composition rules** (the only tools you need for recurrences):

| combination of A and B | work | span |
|---|---|---|
| in series (B after A) | $T_1(A) + T_1(B)$ | $T_\infty(A) + T_\infty(B)$ |
| in parallel (spawned) | $T_1(A) + T_1(B)$ | $\max(T_\infty(A), T_\infty(B))$ |

Work always adds; span adds in series and takes the maximum in parallel.

## Analysis of P-FIB
Apply the rules. The spawned call $P\text{-}FIB(n-1)$ runs in parallel with the call $P\text{-}FIB(n-2)$, followed by constant work:
$$T_1(n) = T_1(n-1) + T_1(n-2) + \Theta(1), \qquad T_\infty(n) = \max(T_\infty(n-1), T_\infty(n-2)) + \Theta(1).$$

* **Work.** This is the recurrence of serial recursive Fibonacci, so $T_1(n) = \Theta(F_n) = \Theta(\phi^n)$ with $\phi = (1+\sqrt5)/2 \approx 1.618$. Exact version in the "one unit per call" model used by the code: with $W(0) = W(1) = 1$ and $W(n) = W(n-1) + W(n-2) + 1$, add 1 to both sides: $W(n)+1 = (W(n-1)+1) + (W(n-2)+1)$. So $W+1$ obeys the Fibonacci recurrence with $W(0)+1 = 2 = 2F_1$ and $W(1)+1 = 2 = 2F_2$, hence $W(n) = 2F_{n+1} - 1$ by induction.
* **Span.** $T_\infty(n-1) \ge T_\infty(n-2)$, so $T_\infty(n) = T_\infty(n-1) + \Theta(1) = \Theta(n)$. Exactly, with $S(0) = S(1) = 1$: $S(n) = S(n-1) + 1 = n$ for $n \ge 1$.
* **Parallelism.** $T_1/T_\infty = \Theta(\phi^n / n)$, which grows without bound: P-FIB has plenty of parallelism, even though its *work* is hopeless.

## Worked example
Exact work and span in the unit-per-call model ($F_{n+1}$ is the $(n+1)$-st Fibonacci number):

| $n$ | $F_{n+1}$ | work $2F_{n+1}-1$ | span $n$ | parallelism |
|---|---|---|---|---|
| 4 | 5 | 9 | 4 | 2.25 |
| 10 | 89 | 177 | 10 | 17.7 |
| 20 | 10 946 | 21 891 | 20 | 1094.55 |
| 30 | 1 346 269 | 2 692 537 | 30 | 89 751.2 |
| 40 | 165 580 141 | 331 160 281 | 40 | 8 279 007.0 |

Check $n = 4$ by listing the calls: fib(4) calls fib(3), fib(2); fib(3) calls fib(2), fib(1); each fib(2) calls fib(1), fib(0). That is $1 + 1 + 2 + 5 = 9$ calls: one fib(4), one fib(3), two fib(2), and three fib(1) plus two fib(0) leaves. The longest chain is fib(4) → fib(3) → fib(2) → fib(1): 4 calls, the span.

**Predicting running time.** For $n = 30$ on $P = 8$ processors, a greedy scheduler gives
$$\frac{2\,692\,537}{8} \le T_8 \le \frac{2\,692\,537}{8} + 30, \quad\text{i.e. } 336\,567.1 \le T_8 \le 336\,597.1,$$
essentially perfect linear speedup (slackness about $89\,751/8 \approx 11\,219$). Yet an iterative loop computes $F_{30}$ in 30 additions, so a fast parallel run of a wasteful algorithm is still slow.

## Complexity
Work Θ(φⁿ), span Θ(n). (Computing Fibonacci this way is *terrible* work-wise — an O(lg n) algorithm exists — it is only used to illustrate the model.)

Space: each strand chain keeps one frame per recursion level, so a serial execution uses $\Theta(n)$ stack; a parallel execution uses at most $\Theta(n)$ per processor under work-stealing schedulers (companion fact).

## When to use it
Thinking about any fork–join program (Cilk, Rayon, Java `ForkJoinPool`, OpenMP tasks): estimate work and span to predict scalability. See also [parallel merge sort](#/p_merge_sort) and [parallel matrix multiplication](#/p_matrix_multiply).

In real code, **coarsen** the recursion: below a grain size, call the serial version. This removes most spawn overhead while keeping the parallelism far above the number of cores. Scheduling theory is in [greedy scheduling](#/brent_scheduling); the overview is in the [parallel topic page](#/topic/parallel).

## In this implementation
`spawn`/`sync` are `std::thread::scope` + `join`; below a cutoff the recursion runs serially. `work(n)` and `span(n)` evaluate the recurrences exactly (work = `2F(n+1) − 1`, span = `n`).

The Python mirror spawns a `threading.Thread` for the first call and joins it, the same structure; under CPython's global interpreter lock this shows the fork-join shape rather than a real speedup. Tests check `p_fib(n) = fib(n)` for $n < 28$ and $n = 32$, `span(n) = n` and `work(n) = 2F(n+1) − 1`.

## Exam traps
* `spawn` grants permission to run in parallel; it does **not** create a guaranteed thread. A schedule on one processor is legal.
* Spawning **both** calls changes nothing asymptotically; spawning only the second (and calling the first) is also fine. What matters is that the two calls are logically parallel before the `sync`.
* Forgetting the `sync`: `return x + y` would read `x` before the child wrote it (a race). The implicit sync at return happens *after* the return expression in the pseudocode, too late.
* Huge parallelism does not make an algorithm good: compare work with the best **serial** algorithm (work efficiency).
* Span recurrences use **max** for parallel parts, never a sum.

## Practice problems
1. Give exact work and span of P-FIB(6) in the unit-per-call model.
   **Solution.** $F_7 = 13$, so work $= 2 \cdot 13 - 1 = 25$; span $= 6$. Parallelism $25/6 \approx 4.17$.

2. A variant P-FIB3 computes $x$ = spawn P-FIB3$(n-1)$, $y$ = spawn P-FIB3$(n-2)$, $z$ = P-FIB3$(n-3)$, sync, and returns a combination of $x, y, z$ (with three base cases). Give its work and span recurrences and their solutions.
   **Solution.** $T_1(n) = T_1(n-1) + T_1(n-2) + T_1(n-3) + \Theta(1) = \Theta(\tau^n)$ where $\tau \approx 1.839$ is the real root of $x^3 = x^2 + x + 1$. $T_\infty(n) = \max(\cdot) + \Theta(1) = T_\infty(n-1) + \Theta(1) = \Theta(n)$.

3. Suppose the code is changed to `x = P-FIB(n-1)` (no spawn) followed by `y = spawn P-FIB(n-2)` and `sync`. What are the work and span?
   **Solution.** The call to $n-1$ must finish before the spawn starts, so the two calls are in series: $T_\infty(n) = T_\infty(n-1) + T_\infty(n-2) + \Theta(1) = \Theta(\phi^n)$, the same as the work. Parallelism collapses to $\Theta(1)$: only work spawned *before* the remaining work happens in parallel.

4. With $T_1 = 2F_{n+1} - 1$ and $T_\infty = n$, for which $n$ does P-FIB have parallelism at least 1000?
   **Solution.** $n = 19$: $F_{20} = 6765$, work $13\,529$, parallelism $13\,529/19 \approx 712$. $n = 20$: $21\,891/20 = 1094.55 \ge 1000$. So $n \ge 20$.

5. Show $T_1(n) = \Omega(\phi^n)$ for the recurrence $T_1(n) = T_1(n-1) + T_1(n-2) + 1$ with $T_1(0) = T_1(1) = 1$.
   **Solution.** By induction $T_1(n) \ge F_{n+1}$: true for $n = 0, 1$ ($1 \ge 1$), and $T_1(n) \ge F_n + F_{n-1} + 1 > F_{n+1}$. Since $F_{n+1} \ge \phi^{n-1}$ for $n \ge 0$, $T_1(n) = \Omega(\phi^n)$.
