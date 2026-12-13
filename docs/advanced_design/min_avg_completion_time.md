# Minimizing Average Completion Time

## What it is
A single machine must run `n` tasks; task `aᵢ` needs processing time `pᵢ`. If task `i` finishes at time `cᵢ`, the **average completion time** is `(1/n) Σ cᵢ`. Problem 16-2 shows that a simple greedy rule is optimal, then extends it with **release times** and **preemption**.

**Precise model.** The machine runs one task at a time, starting at time 0. *Non-preemptive*: once started, a task runs to completion. *Preemptive*: a task may be interrupted and resumed later, finishing when its total run time reaches $p_i$. With release times $r_i$, task $i$ may not run before $r_i$. Minimising the average $\frac1n\sum c_i$ is the same as minimising the sum $\sum c_i$ (scheduling notation: $1\,\|\,\sum C_j$ and $1\,|\,r_j, \text{pmtn}\,|\,\sum C_j$).

## How it works
* **(a) SPT — shortest processing time first.** Schedule tasks in increasing order of `pᵢ`. *Exchange argument:* if a longer task precedes a shorter adjacent one, swapping them decreases the sum — task `j` placed first contributes its `pⱼ` to the completion time of every later task, so the smaller `pⱼ` should come earlier. Sorting dominates: `O(n lg n)`.
* **(c) SRPT — shortest remaining processing time first.** With release times `rᵢ` and *preemption* allowed, at every moment run the available task with the least remaining time; a new arrival may interrupt the current task. A heap keyed by remaining time implements it in `O(n lg n)`; it minimises the average completion time (the greedy-choice proof is again an exchange argument). Without preemption the problem with release times is NP-hard, so SRPT also lower-bounds every non-preemptive schedule.

```mermaid
flowchart LR
  A["arrivals"] --> H["heap by remaining time"] --> R["run the shortest until it finishes or a task arrives"] --> H
```

### Pseudocode
```text
SPT(p[1..n])
  order = indices sorted by p ascending
  t = 0;  total = 0
  for i in order: t = t + p[i];  total = total + t
  return order, total / n

SRPT(r[1..n], p[1..n])
  sort tasks by release time;  H = empty min-heap keyed by remaining time;  t = 0
  while tasks remain
      if H is empty: t = max(t, next release time)
      push every task with r <= t into H (key = p)
      (rem, j) = EXTRACT-MIN(H)
      run j until it finishes or the next release time, whichever is first
      advance t by the time run
      if j finished: c[j] = t  else INSERT(H, (rem - run, j))
  return c
```
Decisions are needed only at releases and completions, so there are at most $2n$ "events".

## Correctness
**SPT by a formula.** If tasks run in order $\sigma(1), \dots, \sigma(n)$ with no idle time, then $c_{\sigma(k)} = p_{\sigma(1)} + \dots + p_{\sigma(k)}$ and
$$\sum_{k=1}^n c_{\sigma(k)} = \sum_{k=1}^n (n - k + 1)\, p_{\sigma(k)}.$$
The coefficients $n, n-1, \dots, 1$ decrease, so the sum is minimised by pairing the largest coefficient with the smallest $p$ (rearrangement inequality) — exactly SPT.

**SPT by exchange.** Let a schedule run $a$ immediately before $b$ with $p_a > p_b$. Swapping them leaves every other completion time unchanged; before the swap the pair contributes $(T + p_a) + (T + p_a + p_b)$, after it $(T + p_b) + (T + p_a + p_b)$, where $T$ is their start time. The sum drops by $p_a - p_b > 0$. So an optimal schedule has no such inversion, i.e. it is sorted. Idle time never helps when all tasks are available at 0.

**SRPT exchange sketch** (companion-level detail). Suppose an optimal preemptive schedule, at some time $t$, runs task $j$ while an available task $k$ has strictly smaller remaining time. Look at all time units after $t$ in which $j$ or $k$ runs, and give the first $\text{rem}_k$ of them to $k$ and the rest to $j$. All other tasks are unaffected; $k$ now finishes no later than the earlier of the two old completion times, and $j$ finishes at the later of them. The sum of the two completion times does not increase. Repeating removes every deviation, so SRPT is optimal.

**Why non-preemptive with releases is harder.** Without preemption, a long task started early can block a short one that arrives a moment later, and deciding whether to wait idle becomes a combinatorial choice; that problem is NP-hard (stated, not proved here). Since every non-preemptive schedule is also a preemptive one, the SRPT value is a lower bound for it.

## Running time
SPT: sort $O(n \lg n)$ and one pass $O(n)$. SRPT: each task is inserted once on release; a preemption happens only at a release, so there are at most $n$ re-insertions and at most $2n$ extractions — $O(n)$ heap operations of $O(\lg n)$ each, plus the initial sort: $O(n \lg n)$. Space $O(n)$.

## Worked example
**SPT (my own).** $p = 6, 2, 8, 3, 1$ for tasks $a_1..a_5$. SPT order $a_5, a_2, a_4, a_1, a_3$ with times $1, 2, 3, 6, 8$; completion times $1, 3, 6, 12, 20$, sum 42, average **8.4**. By the formula: $5\cdot1 + 4\cdot2 + 3\cdot3 + 2\cdot6 + 1\cdot8 = 5+8+9+12+8 = 42$. ✓ The input order would give $6, 8, 16, 19, 20$, average 13.8.

**SRPT (my own).** Releases $r = 0, 1, 2, 8$ and processing times $p = 7, 3, 1, 2$ for $J_1..J_4$.

| interval | running | reason | remaining after |
|---|---|---|---|
| 0–1 | $J_1$ | only task | $J_1$: 6 |
| 1–2 | $J_2$ | 3 < 6, preempts | $J_2$: 2 |
| 2–3 | $J_3$ | 1 < 2 < 6 | $J_3$ done at 3 |
| 3–5 | $J_2$ | 2 < 6 | $J_2$ done at 5 |
| 5–8 | $J_1$ | alone | $J_1$: 3 |
| 8–10 | $J_4$ | 2 < 3, preempts | $J_4$ done at 10 |
| 10–13 | $J_1$ | alone | $J_1$ done at 13 |

Sum $13 + 5 + 3 + 10 = 31$, average **7.75**. The best non-preemptive schedule found by exhaustive search averages 8.75 (sum 35), consistent with SRPT being a lower bound.

## Complexity
`O(n lg n)` for both.

## When to use it
Job scheduling in operating systems (SJF/SRTF policies minimise mean response time), request scheduling in servers (SRPT is optimal for mean latency), and the basis of the scheduling matroid ideas of [matroid greedy](#/matroid_greedy).

**Weighted variant (companion material).** With weights $w_i$, minimising $\sum w_i c_i$ without release times is solved by Smith's rule: sort by $p_i / w_i$ ascending; the same adjacent-swap argument compares $p_a w_b$ with $p_b w_a$.

## In this implementation
`spt_order`, `average_completion`, `srpt` and an exhaustive non-preemptive optimum. Tests check SPT against all permutations, and that SRPT never exceeds the best non-preemptive schedule with release times (and equals SPT when all release times are 0).

`srpt(r, p)` returns the list of completion times; it keeps a heap of `(remaining, task)` pairs and runs the chosen task until it finishes or the next release, as in the pseudocode.

## Exam traps
- SPT minimises the **sum/average** of completion times, not the maximum (makespan is $\sum p_i$ for every order without idle time).
- The exchange argument needs *adjacent* tasks; swapping non-adjacent tasks also changes the middle tasks' completion times.
- With release times and no preemption, "run the shortest available task" is **not** optimal (it may be better to wait for a short task about to arrive).
- In SRPT, compare *remaining* times, not original processing times.
- Ties may be broken arbitrarily; they do not change the sum.

## Practice problems
1. Tasks with $p = 4, 1, 3$. Compute the SPT average and the worst-order average.
   **Solution.** SPT 1, 3, 4: completions 1, 4, 8, sum 13, average $13/3 \approx 4.33$. Worst (longest first) 4, 3, 1: completions 4, 7, 8, sum 19, average $19/3 \approx 6.33$.
2. Using the formula $\sum (n-k+1) p_{\sigma(k)}$, find how much the sum increases if two adjacent tasks with $p = 2$ and $p = 7$ are placed in the wrong order.
   **Solution.** Swapping adjacent tasks changes only those two coefficients; the difference is $p_{\text{long}} - p_{\text{short}} = 7 - 2 = 5$.
3. Run SRPT on $r = 0, 2, 3$, $p = 5, 1, 4$.
   **Solution.** 0–2 $J_1$ (rem 3). At 2 $J_2$ (1) preempts; done at 3. At 3 remaining: $J_1$ 3, $J_3$ 4; run $J_1$ to 6, then $J_3$ to 10. Completions 6, 3, 10; sum 19, average $19/3 \approx 6.33$. (The best non-preemptive schedule here has sum 21: $J_1$ 0–5, $J_2$ 5–6, $J_3$ 6–10.)
4. Show that with release times and no preemption, starting the shortest available task greedily can be suboptimal.
   **Solution.** $J_1$: $r = 0$, $p = 10$; $J_2$: $r = 1$, $p = 1$. Greedy starts $J_1$ at 0 (only task available): completions 10 and 11, sum 21. Waiting until 1, running $J_2$ 1–2, then $J_1$ 2–12: sum $2 + 12 = 14$.
5. What is the SRPT schedule's sum when all $r_i = 0$, and why?
   **Solution.** It never preempts (no arrivals after time 0), and it always picks the smallest remaining — so it is exactly SPT, with sum $\sum (n-k+1) p_{(k)}$ for the sorted $p_{(k)}$.
