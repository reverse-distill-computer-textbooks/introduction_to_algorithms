# Scheduling on Parallel Machines (List Scheduling, LPT)

## What it is
`n` jobs with processing times `p₁,…,pₙ` must run on `m` identical machines, each job entirely on one machine. The **makespan** — the finishing time of the busiest machine — should be as small as possible. The problem (`P||C_max`) is NP-hard even for `m = 2` (it contains [PARTITION](#/subset_sum_np)). Problem 35-5 asks for approximation algorithms and their analysis.

**Precise problem.** An assignment maps each job $j$ to a machine; the **load** of machine $i$ is $L_i=\sum_{j\to i}p_j$ and the makespan is $C_{\max}=\max_iL_i$. Minimise $C_{\max}$. Two lower bounds on the optimum $C^*$ are used everywhere:
$$C^*\ \ge\ \frac1m\sum_{j=1}^np_j\qquad\text{(average load)},\qquad\qquad C^*\ \ge\ \max_jp_j\qquad\text{(some machine runs the longest job)}.$$
For $m=2$, deciding whether $C^*=\tfrac12\sum p_j$ is exactly PARTITION, hence NP-hardness.

## How it works
* **List scheduling (Graham, 1966).** Process the jobs in the given order, always giving the next job to the machine with the **least current load**. Let `j` be a job finishing last, with start time `s`. Every machine was busy until time `s`, hence `s ≤ (Σp − p_j)/m`, and
  `makespan = s + p_j ≤ Σp/m + (1 − 1/m) p_j ≤ OPT + (1 − 1/m) OPT = (2 − 1/m)·OPT`,
  using the two lower bounds `OPT ≥ Σp/m` and `OPT ≥ max p`. The bound is tight (the demo's `m(m−1)` unit jobs followed by one job of size `m`).
* **LPT — longest processing time first.** Sort in decreasing order first. The worst job is then smaller than `OPT/2` unless there are only `m` jobs, which improves the ratio to **`4/3 − 1/(3m)`**.
* A **PTAS** exists (Hochbaum–Shmoys).

```mermaid
flowchart LR
  J["jobs (sorted for LPT)"] --> M["least loaded machine"] --> A["assign, load += p"] --> J
```

```text
LIST-SCHEDULE(p[1..n], m):
  L[1..m] = 0
  for j = 1 to n:
      i = argmin_k L[k]            // least-loaded machine (a min-heap gives O(lg m))
      assign job j to machine i;  L[i] = L[i] + p[j]
  return max_k L[k]

LPT(p, m):  sort p in nonincreasing order;  return LIST-SCHEDULE(p, m)
```

**Why "every machine was busy until $s$".** When job $j$ was assigned, it went to the least-loaded machine, whose load was exactly $s$; all other machines had load $\ge s$ at that moment. So the jobs other than $j$ have total length at least $m\cdot s$, i.e. $\sum_kp_k-p_j\ge ms$. That is the only property of the schedule the proof uses, so it holds for any job order — which is why list scheduling is also a $(2-1/m)$-competitive **online** algorithm.

**LPT, the easy 3/2 bound.** Let $j$ be the job finishing last in the LPT schedule. If $j\le m$ it started at time 0, so the makespan is $p_j\le C^*$. Otherwise jobs are sorted, so $p_j\le p_{m+1}$; among the $m+1$ longest jobs two must share a machine in any schedule, so $C^*\ge2p_{m+1}\ge2p_j$. Then $C_{\max}\le\sum p/m+p_j\le C^*+C^*/2$.

**LPT, the 4/3 bound (sketch).** Delete the jobs after $j$; this changes neither $j$'s start nor the makespan and can only lower the optimum. If $p_j\le C^*/3$, the list-scheduling inequality gives $C_{\max}\le\sum p/m+(1-\tfrac1m)p_j\le C^*+(1-\tfrac1m)\tfrac{C^*}3=(\tfrac43-\tfrac1{3m})C^*$. If $p_j>C^*/3$, every remaining job exceeds a third of the optimum, so an optimal schedule has at most two jobs per machine, and for such instances LPT (which pairs long jobs with short ones) is optimal.

## Worked example
Jobs in order $3,5,2,7,4,6,1$ on $m=3$ machines; $\sum p=28$, so $C^*\ge\lceil28/3\rceil=10$ (loads are integers) and $C^*\ge7$.

**List scheduling** (loads of $M_1,M_2,M_3$ after each job):

| job | to | loads |
|---|---|---|
| 3 | $M_1$ | 3, 0, 0 |
| 5 | $M_2$ | 3, 5, 0 |
| 2 | $M_3$ | 3, 5, 2 |
| 7 | $M_3$ | 3, 5, 9 |
| 4 | $M_1$ | 7, 5, 9 |
| 6 | $M_2$ | 7, 11, 9 |
| 1 | $M_1$ | 8, 11, 9 |

Makespan 11, set by the job of length 6 that started at $s=5$. Check the proof's inequality: $s=5\le(28-6)/3\approx7.33$ and $11\le28/3+\tfrac23\cdot6=13.33\le(2-\tfrac13)\cdot10$.

**LPT** on $7,6,5,4,3,2,1$: $7\to M_1$, $6\to M_2$, $5\to M_3$, $4\to M_3$ (9), $3\to M_2$ (9), $2\to M_1$ (9), $1\to M_1$ (10). Makespan $10=C^*$ by the lower bound — optimal. (Both makespans and the optimum agree with the repository's `list_schedule`, `lpt` and `optimal_makespan`.)

## Complexity
`O(n lg m)` with a heap of machine loads (`O(nm)` here); LPT adds `O(n lg n)`.

Space $O(n+m)$ for the assignment and loads.

## When to use it
Load balancing in clusters and thread pools, assembly lines, batch job queues — also the textbook example of an *online* algorithm (list scheduling needs no look-ahead) with a competitive ratio of `2 − 1/m`.

## In this implementation
Tests check both Graham bounds in exact integer form against a pruned exhaustive optimum on 300 random instances, validate assignments, and verify that the bad instance achieves exactly `2m − 1` versus the optimum `m` for `m = 2…5`.

`list_schedule(jobs, m)` scans the machines linearly for the minimum load (ties to the lowest index) and returns the makespan and each job's machine; `lpt` sorts and calls it; `optimal_makespan` branches largest-job-first, skipping machines with equal current loads (symmetry) and pruning at the best makespan found.

## Exam traps
* Use the **last-finishing** job in the proof, not the last job in the list — and its start time, not its finishing time, in the average-load bound.
* The inequality is $s\le(\sum p-p_j)/m$; using $s\le\sum p/m$ gives only ratio 2 instead of $2-1/m$.
* LPT's guarantee needs the jobs **sorted**; list scheduling on an arbitrary order can be $2-1/m$ off.
* Tight instances: list scheduling — $m(m-1)$ unit jobs then one job of length $m$ ($2m-1$ vs. $m$); LPT for $m=2$ — $3,3,2,2,2$ (7 vs. 6, i.e. $\tfrac43-\tfrac16$).
* NP-hard for fixed $m=2$, but only weakly: a pseudo-polynomial DP over loads exists for fixed $m$; for $m$ part of the input the problem is strongly NP-hard.

## Practice problems
1. Compute list scheduling and the optimum for 12 unit jobs followed by a job of length 4 on $m=4$ machines.
   **Solution.** The unit jobs fill each machine to 3; the long job then starts at 3 and ends at 7. Optimum: the long job alone on one machine, the 12 unit jobs on the other three (4 each): makespan 4 (and $\ge\max p=4$). Ratio $7/4=2-\tfrac14$, matching the bound exactly.
2. Run LPT on $5,5,4,4,3,3,3$ with $m=3$ and compare with the optimum.
   **Solution.** $5\to M_1$, $5\to M_2$, $4\to M_3$, $4\to M_3$ (8), $3\to M_1$ (8), $3\to M_2$ (8), $3\to M_1$ (11). Makespan 11. Optimum 9: $\{5,4\},\{5,4\},\{3,3,3\}$, and $\sum p/3=9$. Ratio $11/9=\tfrac43-\tfrac19$ — the LPT bound is attained.
3. Prove the list-scheduling bound $C_{\max}\le(2-\tfrac1m)C^*$ from the two lower bounds.
   **Solution.** Let job $j$ finish last and start at $s$. All machines had load $\ge s$ when $j$ was assigned, so $ms\le\sum p-p_j$. Then $C_{\max}=s+p_j\le\frac{\sum p}m+(1-\frac1m)p_j\le C^*+(1-\frac1m)C^*$, using $\sum p/m\le C^*$ and $p_j\le C^*$.
4. Jobs $2,4,6,1,5,3$ on $m=2$: compute list scheduling, LPT and a lower bound on the optimum.
   **Solution.** List: $2\to M_1$, $4\to M_2$, $6\to M_1$ (8), $1\to M_2$ (5), $5\to M_2$ (10), $3\to M_1$ (11): makespan 11. LPT on $6,5,4,3,2,1$: $6\to M_1$, $5\to M_2$, $4\to M_2$ (9), $3\to M_1$ (9), $2\to M_1$ (11), $1\to M_2$ (10): makespan 11. Lower bound $\lceil21/2\rceil=11$, so both are optimal.
5. Why is list scheduling an online algorithm, and what is its competitive ratio?
   **Solution.** Each job is placed when it arrives using only the current loads; the analysis never uses future jobs. The bound $C_{\max}\le(2-\tfrac1m)C^*$ holds for every arrival order, so the competitive ratio is at most $2-1/m$, and the tight instance shows it is exactly that.
