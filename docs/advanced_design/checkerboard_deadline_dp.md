# Checkerboard Optimization & Profit-Deadline Scheduling

## What it is
Two classic dynamic programming exercises that share pseudo-polynomial or table-driven optimal substructure, juxtaposed with NP-completeness when durations grow exponentially:
1. **Moving on a Checkerboard (Problem 15-6)**: Find a bottom-to-top path moving up-left, straight up, or up-right on an $m \times n$ grid that maximizes collected square rewards.
2. **Maximum-Profit Scheduling with Deadlines and Durations (Problem 15-7 / 34-4)**: Given jobs $(t_i, d_i, p_i)$ with integer durations, deadlines, and profits, choose a subset schedulable by its deadlines maximizing total profit in $O(nD)$ time (strongly contrasting with unit-duration [matroid greedy](#/matroid_greedy), which runs in $O(n \lg n)$).

(The problem numbers 15-6 and 15-7 refer to the 2nd edition.)

**Checkerboard, precisely.** Rows $0..m-1$, columns $0..n-1$, reward $q[r][c]$ (may be negative). A path picks one square in every row, starting anywhere in row 0; from $(r, c)$ it moves to $(r+1, c')$ with $|c' - c| \le 1$ and $0 \le c' < n$. Maximise the sum of rewards of the visited squares. (If rewards are attached to *moves* $(r,c) \to (r+1,c')$ instead of squares, add the move's reward inside the max below; nothing else changes.)

**Scheduling, precisely.** One machine, jobs $i = 1..n$ with integer duration $t_i \ge 1$, deadline $d_i$ and profit $p_i \ge 0$. A job earns $p_i$ only if it runs without interruption and finishes by $d_i$; jobs that miss are simply not scheduled. Choose a set $S$ and an order so that every job of $S$ meets its deadline, maximising $\sum_{i\in S} p_i$.

## How it works
* **Checkerboard (`checkerboard_max_profit`)**: Row $r$ transitions depend only on adjacent columns $\{c-1, c, c+1\}$ in row $r-1$, propagating $\mathrm{dp}[r][c] = \mathrm{profit}[r][c] + \max_{|c'-c|\le 1} \mathrm{dp}[r-1][c']$ upward and backtracking the winning column path.
* **Profit-deadline scheduling (`max_profit_scheduling`)**: By an exchange argument, any feasible subset remains feasible when sorted by earliest deadline first (EDD). Processing jobs in ascending $d_i$ updates $\mathrm{dp}[i+1][t] = \max(\mathrm{dp}[i][t], \mathrm{dp}[i][t - t_i] + p_i)$ for $t_i \le t \le d_i$.

```mermaid
flowchart LR
  Jobs["Sort jobs by deadline d_i"] --> DP["For each job: update dp[t] for t_i <= t <= d_i"]
  DP --> Opt["Take max_{t <= D} dp[n][t] & backtrack"]
```

### Pseudocode
```text
CHECKERBOARD(q, m, n)
  for c = 0 to n-1:  dp[0][c] = q[0][c]
  for r = 1 to m-1
      for c = 0 to n-1
          best = max of dp[r-1][c'] over c' in {c-1, c, c+1} ∩ [0, n-1]
          dp[r][c] = q[r][c] + best;   from[r][c] = the c' achieving best
  c* = argmax_c dp[m-1][c]
  follow from[][] back from (m-1, c*) to row 0
  return dp[m-1][c*]

PROFIT-DEADLINE(jobs)                     // jobs (t_i, d_i, p_i)
  sort jobs by deadline: d_1 ≤ d_2 ≤ … ≤ d_n;   D = d_n
  P[0] = 0;  P[t] = −∞ for t = 1..D       // P[t]: best profit, chosen jobs fill [0, t) exactly
  for i = 1 to n
      for t = d_i downto t_i              // downward: each job used at most once
          if P[t - t_i] + p_i > P[t]
              P[t] = P[t - t_i] + p_i;  took[i][t] = true
  return max_t P[t]   (backtrack with took[][] to list the jobs)
```

## Correctness
**Checkerboard.** Any best path ending at $(r,c)$ consists of a best path ending at its predecessor $(r-1,c')$ plus the square $(r,c)$ — otherwise swap in a better prefix (cut-and-paste). The predecessor must be one of the three squares below, so the max over those three is exact. Row 0 has no predecessor. The answer is the best entry of the last row. This is a longest-path computation in a layered DAG with $mn$ vertices and $\le 3mn$ edges, the same pattern as [seam carving](#/seam_carving).

**Scheduling: two facts.**
1. *No idle time and EDD order are without loss of generality.* If a feasible schedule has two adjacent jobs $a$ before $b$ with $d_a > d_b$, swap them: $b$ now finishes earlier, and $a$ finishes when $b$ used to, which was $\le d_b < d_a$. Repeating sorts the set by deadline; removing idle gaps only makes jobs finish earlier. So a set $S$ is feasible **iff** running it in deadline order back to back meets every deadline.
2. *State = (prefix of jobs, total busy time).* In deadline order, if the chosen jobs among the first $i$ occupy exactly $[0, t)$ and job $i$ is chosen, it runs last, in $[t - t_i, t)$, and is on time iff $t \le d_i$; earlier jobs have smaller deadlines and were already checked when their own $t$ was set. That gives $P_i[t] = \max(P_{i-1}[t],\ P_{i-1}[t - t_i] + p_i)$ for $t_i \le t \le d_i$, and $P_i[t] = P_{i-1}[t]$ otherwise.

The downward loop over $t$ makes the in-place 1-D array behave like the 2-D table ($P[t - t_i]$ is still the value from row $i-1$).

**Why it is only pseudo-polynomial.** With all deadlines equal to $D$ the problem *is* the [0-1 knapsack](#/knapsack_01) problem (durations = weights, $D$ = capacity), so the decision version is NP-complete and $O(nD)$ is exponential in the bit length of $D$. With unit durations the feasible subsets form a matroid and greedy by profit works (see [matroid greedy](#/matroid_greedy)).

## Worked examples
**Checkerboard** (my own 4×4 board, row 0 is the starting row):

```text
q:  row0  2 7 1 3        dp: row0   2  7  1  3
    row1  5 1 8 2            row1  12  8 15  5     e.g. dp[1][2] = 8 + max(7,1,3) = 15
    row2  4 6 1 9            row2  16 21 16 24     dp[2][3] = 9 + max(15,5) = 24
    row3  3 2 7 1            row3  24 23 31 25     dp[3][2] = 7 + max(21,16,24) = 31
best = 31 at column 2; back: row2 col 3 → row1 col 2 → row0 col 1
path columns 1, 2, 3, 2: 7 + 8 + 9 + 7 = 31
```

**Scheduling.** Jobs $(t, d, p)$: A(2,3,6), B(1,2,4), C(3,6,9), D(2,5,5), E(1,6,2). Deadline order: B, A, D, E, C (ties by duration). $D = 6$; entries show $P[0..6]$, "–" = unreachable.

```text
start          0  –  –  –  –  –  –
B (1,2,4)      0  4  –  –  –  –  –
A (2,3,6)      0  4  6 10  –  –  –      P[3] = P[1] + 6
D (2,5,5)      0  4  6 10 11 15  –      P[5] = P[3] + 5, P[4] = P[2] + 5
E (1,6,2)      0  4  6 10 12 15 17      P[4] = P[3] + 2, P[6] = P[5] + 2
C (3,6,9)      0  4  6 10 13 15 19      P[6] = P[3] + 9, P[4] = P[1] + 9
answer 19 = B in [0,1), A in [1,3), C in [3,6)   (deadlines 2, 3, 6 all met)
```
Exhaustive search over all $2^5$ subsets also gives 19.

## Complexity
* **Checkerboard DP**: $\Theta(mn)$ time and space (or $\Theta(n)$ space if only value is needed).
* **Profit-deadline scheduling**: $O(nD)$ time and space where $D = \max_i d_i$ — pseudo-polynomial (weakly NP-complete when durations are encoded in binary).

Add $O(n \lg n)$ for sorting the jobs. The value alone needs only the 1-D array $P[0..D]$; reconstructing the schedule needs the $n \times (D+1)$ `took` table.

## When to use it
Use checkerboard DP for bounded-slope path planning (related to [seam carving](#/seam_carving)), and $O(nD)$ scheduling when job durations and deadlines are small integers compared to exponential subset search.

## In this implementation
`checkerboard_max_profit` and `max_profit_scheduling` reconstruct explicit optimal schedules/paths and validate exact agreement against exhaustive DFS and $2^n$ subset enumeration on randomized instances.

`checkerboard_max_profit(profit)` moves from row 0 to row $m-1$ (the same as bottom-to-top, numbered the other way) and returns `(best, column per row)`; it raises an error on a non-rectangular grid. `max_profit_scheduling(jobs)` takes `(duration, deadline, profit)` triples, sorts by `(deadline, duration, index)`, keeps the full 2-D table, and returns `(profit, chosen job indices in execution order)`.

## Exam traps
* The checkerboard path must stay inside the board: at the edge columns only two predecessors exist.
* Start anywhere in the first row and end anywhere in the last: the answer is a max over the last row, not a single cell.
* For scheduling, the jobs **must** be processed in deadline order; with any other order the "job $i$ runs last" argument fails.
* Iterate $t$ downward in the 1-D version, or a job can be counted twice (that would be unbounded knapsack).
* "$O(nD)$" is polynomial in the *value* $D$, not in the input size; don't call it a polynomial-time algorithm for an NP-complete problem.

## Practice problems
1. Solve the checkerboard `[[1,9,1],[9,1,1],[1,1,9]]` (row 0 first).
   **Solution.** Row 0: (1, 9, 1). Row 1: $9 + \max(1,9) = 18$, $1 + 9 = 10$, $1 + \max(9,1) = 10$. Row 2: $1 + \max(18,10) = 19$, $1 + \max(18,10,10) = 19$, $9 + \max(10,10) = 19$. Best 19, e.g. columns 1, 0, 0 ($9+9+1$) or 1, 1, 2 ($9+1+9$) or 1, 2, 2 ($9+1+9$).
2. Jobs $(t,d,p)$: (2,2,3), (2,4,5), (3,4,6). Find the maximum profit.
   **Solution.** Deadline order: (2,2,3), then (2,4,5), (3,4,6). After job 1: $P[2] = 3$. After job 2: $P[4] = P[2] + 5 = 8$, $P[2] = \max(3, P[0] + 5) = 5$. After job 3: $P[3] = P[0] + 6 = 6$, $P[4] = \max(8, P[1] + 6) = 8$ ($P[1]$ unreachable). Best 8: run (2,2,3) then (2,4,5). The jobs (3,4,6) and (2,4,5) together need 5 > 4 time units.
3. Show by example that sorting jobs by profit (greedy) fails when durations differ.
   **Solution.** Jobs (3,3,10), (1,1,6), (2,3,6). Greedy takes (3,3,10) first; nothing else fits by its deadline: profit 10. Taking (1,1,6) in [0,1) and (2,3,6) in [1,3) earns 12.
4. Why is the 1-D table updated for $t$ from $d_i$ down to $t_i$ and not upward?
   **Solution.** $P[t]$ must be computed from $P[t-t_i]$ of the *previous* row. Going downward, $P[t-t_i]$ ($< t$) has not been overwritten yet in this round; going upward it may already include job $i$, letting the job be scheduled twice.
5. With $n$ jobs whose deadlines are at most $n^2$, what is the running time?
   **Solution.** $O(nD) = O(n \cdot n^2) = O(n^3)$, plus $O(n \lg n)$ sorting — polynomial because the numbers are polynomially bounded.
