# Hungarian Algorithm (Assignment Problem)

## What it is
Given `n` workers, `n` jobs and a cost `c_ij` for giving job `j` to worker `i`, the **assignment problem** asks for the one-to-one assignment of minimum total cost — a minimum-cost perfect matching in a complete bipartite graph. Kuhn's **Hungarian algorithm** (1955, after König and Egerváry) solves it in `O(n³)`; the 4th edition gives it as Section 25.2 (in max-weight form).

**LP view.** Primal: minimise $\sum_{i,j} c_{ij} x_{ij}$ subject to $\sum_j x_{ij} = 1$ for each worker, $\sum_i x_{ij} = 1$ for each job, $x \ge 0$. Dual: maximise $\sum_i u_i + \sum_j v_j$ subject to $u_i + v_j \le c_{ij}$ for all $i,j$ (potentials may be negative because the primal constraints are equalities).
* **Weak duality:** for any permutation $\sigma$ and feasible $(u,v)$, $\sum_i c_{i\sigma(i)} \ge \sum_i (u_i + v_{\sigma(i)}) = \sum u + \sum v$.
* **Optimality certificate:** if every assigned pair is **tight** ($u_i + v_{\sigma(i)} = c_{i\sigma(i)}$), equality holds, so $\sigma$ is optimal and $(u,v)$ is dual-optimal.

The max-weight form (weights $w_{ij}$, labels with $l(i) + l(j) \ge w_{ij}$, start with $l(i) = \max_j w_{ij}$, $l(j) = 0$) is the same algorithm with signs flipped: `max_weight_assignment` negates the weights.

## How it works
Maintain **vertex potentials** `u_i` (workers) and `v_j` (jobs) satisfying `u_i + v_j ≤ c_ij` for all pairs (a feasible dual solution of the LP). An edge is *tight* when equality holds. If the tight edges contain a perfect matching it is optimal (complementary slackness).

For each worker in turn, search for an **augmenting path** in the tight-edge graph by Dijkstra-like exploration; if the search gets stuck, adjust potentials by the smallest slack `δ` (`u += δ` on reached workers, `v −= δ` on reached jobs) to create a new tight edge, and continue. Each worker needs at most `n` adjustments of `O(n)` each.

```mermaid
flowchart LR
  A["feasible potentials u,v"] --> B["tight edges"]
  B --> C{"augmenting path to a free job?"}
  C -- yes --> D["augment matching"]
  C -- no --> E["δ = min slack; update u,v"] --> B
```

### Pseudocode
```text
HUNGARIAN(c[1..n][1..n]):
  u = v = 0;  M = ∅                                // feasibility is needed only for workers already added
  for each worker r:                               // add workers one at a time
      S = {r};  T = ∅                              // tree workers / tree jobs (alternating tree rooted at r)
      slack[j] = c[r][j] − u[r] − v[j];  from[j] = r   for all jobs j
      loop:
          j* = job ∉ T with minimum slack
          δ = slack[j*]
          for i in S: u[i] += δ;   for j in T: v[j] −= δ;   for j ∉ T: slack[j] −= δ
          T = T ∪ {j*}                             // edge (from[j*], j*) is now tight
          if j* is free: augment M along the tree path r … from[j*] → j*;  break
          i' = mate(j*);  S = S ∪ {i'}             // grow the tree through the matched edge
          for j ∉ T: if c[i'][j] − u[i'] − v[j] < slack[j]: slack[j] = that; from[j] = i'
  return M
```

### Why it is correct
* **Feasibility is preserved.** For a tree worker $i \in S$ and tree job $j \in T$: $u_i + \delta + v_j - \delta$ — unchanged, so tight tree edges stay tight. For $i \in S$, $j \notin T$: the sum rises by $\delta$, but $\delta$ was the minimum slack over such pairs, so it stays $\le c_{ij}$ (and $j^*$ becomes tight). For $i \notin S$, $j \in T$: the sum falls by $\delta$ — still feasible. Pairs outside both sets are untouched.
* **Matched edges stay tight.** A matched edge has both ends in the tree or both outside, so its sum does not change.
* **Progress.** Each δ-step adds one job to $T$; after at most $n$ steps a free job is reached (there are more jobs than matched workers), and augmenting along the alternating tree path, whose edges are all tight, increases $|M|$ by one.
* **Dual objective rises.** $|S| = |T| + 1$ at each step, so $\sum u + \sum v$ increases by $\delta(|S| - |T|) = \delta \ge 0$.
* **Termination.** After $n$ augmentations $M$ is perfect and consists of tight edges, so by the certificate it is optimal.

## Worked example
Costs (workers × jobs): `[[4,1,3],[2,0,5],[3,2,2]]`. The equivalent pencil-and-paper version (reduce, cover zeros, adjust) shows the potentials at work:

```text
row minima 1,0,2         column minima 1,0,0      cover zeros: column 1 + row 2 (2 lines < 3)
  3 0 2                    2 0 2                    smallest uncovered entry δ = 1
  2 0 5        →           1 0 5          →         subtract δ from uncovered entries,
  1 0 0                    0 0 0                    add δ to the doubly covered (2,1)
                                                      1 0 1
                                                      0 0 4      zeros at (0,1),(1,0),(2,2)
                                                      0 1 0      form a perfect matching
```
Assignment: worker 0 → job 1, worker 1 → job 0, worker 2 → job 2, cost $1 + 2 + 2 = 5$. Check all 6 permutations: costs 6, 11, 5, 9, 7, 6, so 5 is the minimum. ✓

**Dual certificate.** Row reductions give $u = (1,0,2)$, column reductions $v = (1,0,0)$; the δ-step adds 1 to the uncovered rows 0, 1 and subtracts 1 from the covered column 1: $u = (2,1,2)$, $v = (1,-1,0)$. Then $u_i + v_j$ is `[[3,1,2],[2,0,1],[3,1,2]]` $\le$ `c` entrywise, tight at the three assigned cells, and $\sum u + \sum v = 5 - 0 = 5$, equal to the assignment cost. ✓ The maximum-weight assignment of the same matrix is $4 + 5 + 2 = 11$ (worker → job `[0, 2, 1]`).

## Complexity
`O(n³)`; the potentials also prove optimality (LP duality; compare [simplex](#/simplex)).

Derivation: $n$ phases (one per worker); a phase performs at most $n$ δ-steps, each scanning $O(n)$ slack entries and updating one tree row in $O(n)$; so $O(n^2)$ per phase and $O(n^3)$ total. Without the `slack`/`minv` array, recomputing the minimum slack from scratch costs $O(n^2)$ per step and $O(n^4)$ overall. Space $O(n^2)$ for the matrix plus $O(n)$ arrays.

## When to use it
Task assignment, multi-object tracking in vision (matching detections to tracks), optimal transport on small problems, pairing in logistics. With sparse or unit weights [Hopcroft–Karp](#/hopcroft_karp) is faster.

Rectangular problems ($m$ workers, $n > m$ jobs) are padded with zero-cost dummy workers; forbidden pairs get a large cost. The assignment problem is also a special case of [min-cost flow](#/min_cost_flow); the potentials are exactly the vertex labels of [fractional matching & vertex labels](#/fractional_bipartite_matching).

## In this implementation
The compact potentials-based formulation with a `way` array to flip the alternating path. Tests compare it with permutation enumeration for random matrices (including negative costs), and a wrapper gives maximum-weight assignment.

Details: arrays are 1-based with a sentinel job 0 that temporarily holds the new worker (`p[0] = i`); `p[j]` is the worker assigned to job `j`, `minv[j]` the current slack, `used[j]` marks tree jobs, and `way[j]` the previous job on the alternating path, followed backwards to augment. Starting potentials are 0 and the method works for negative costs too, because the first δ-step of each phase immediately makes the cheapest edge of the new worker tight. `hungarian(cost)` returns `(total, assignment)` with `assignment[i]` = job of worker `i`.

## Exam traps
* Feasibility is $u_i + v_j \le c_{ij}$ for **all** pairs, not just matched ones; optimality also needs tightness on the matched pairs.
* In the pencil method, the number of lines must be the *minimum* number covering all zeros; stop when it equals $n$.
* The δ update adds to tree **workers** and subtracts from tree **jobs** (min-cost form); getting the signs wrong breaks tight tree edges.
* For maximum weight, negate (or subtract from a large constant); do not simply run the min version on $w$.
* $O(n^3)$ needs the incremental slack array; the naive version is $O(n^4)$.

## Practice problems
1. Solve the assignment problem for `[[7,3,5],[2,8,4],[6,5,1]]`.
   **Solution.** Row minima 3, 2, 1 give `[[4,0,2],[0,6,2],[5,4,0]]`; every column already has a 0, so column minima are 0. The zeros (0,1), (1,0), (2,2) are independent: assignment 0→1, 1→0, 2→2 with cost $3 + 2 + 1 = 6$. The potentials $u = (3,2,1)$, $v = 0$ are feasible with sum 6, certifying optimality.

2. Prove that adding a constant $k$ to every entry of row $i$ does not change the optimal assignment.
   **Solution.** Every permutation uses exactly one entry of row $i$, so every assignment's cost rises by exactly $k$; the ordering of assignments, hence the optimum, is unchanged. This justifies row and column reduction.

3. During a phase, $S = \{1, 3\}$, $T = \{2\}$, and the slacks to jobs outside $T$ are 4 (job 1) and 2 (job 3). What happens to $u$, $v$ and the slacks?
   **Solution.** $\delta = 2$. $u_1, u_3$ increase by 2, $v_2$ decreases by 2; slacks to jobs outside $T$ drop by 2: job 1 → 2, job 3 → 0, so job 3 joins $T$. If job 3 is free the phase augments; otherwise its mate joins $S$.

4. A 3×3 instance has optimal cost 10. Someone claims potentials $u = (4, 3, 4)$, $v = (0, -1, 1)$ prove it. What must you check?
   **Solution.** Feasibility: $u_i + v_j \le c_{ij}$ for all nine pairs. Value: $\sum u + \sum v = 11 + 0 = 11 > 10$, which contradicts weak duality (every feasible dual value is $\le$ the optimum). So these potentials cannot be feasible for that instance; some pair must violate $u_i + v_j \le c_{ij}$.
