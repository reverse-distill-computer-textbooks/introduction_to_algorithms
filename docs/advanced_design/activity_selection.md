# Activity Selection

## What it is
Given `n` activities `aᵢ = [sᵢ, fᵢ)` that all need the same resource (a lecture hall), select a **maximum-size set of mutually compatible** (non-overlapping) activities. It is the introductory example of a **greedy algorithm**: make the locally best choice and never reconsider.

**Precise statement.** Input: start times $s_1,\dots,s_n$ and finish times $f_1,\dots,f_n$ with $s_i < f_i$. Activities $a_i$ and $a_j$ are *compatible* when their half-open intervals do not overlap, i.e. $f_i \le s_j$ or $f_j \le s_i$ (one may start at the very moment the other ends). Output: a subset $A$ of pairwise compatible activities with $|A|$ as large as possible. Only the *number* of activities counts; every activity is worth the same.

## How it works
**Greedy choice:** among activities sorted by finish time, the one that finishes first can always be included in some optimal solution. Proof (exchange argument): take an optimal set, replace its first activity by the one finishing earliest — the schedule stays feasible and has the same size. After committing to that activity, what remains is the same problem restricted to activities starting after it finishes (optimal substructure).

```mermaid
flowchart LR
  A["sort by finish"] --> B["take first"] --> C["drop activities that overlap it"] --> D["repeat on the rest"]
```

* `RECURSIVE-ACTIVITY-SELECTOR` and `GREEDY-ACTIVITY-SELECTOR` do this in Θ(n) after sorting.
* The DP formulation `c[i,j] = max_k c[i,k] + c[k,j] + 1` needs Θ(n³) — a good contrast showing what greedy saves.
* Exercise 16.1-4 asks for the fewest lecture halls so every activity is scheduled: the answer equals the maximum number of simultaneously active activities.

### Pseudocode
```text
GREEDY-SELECT(s, f, n)
  sort activities so that f[1] ≤ f[2] ≤ … ≤ f[n]     // Θ(n lg n)
  A = {1}
  last = f[1]                // finish time of the most recently chosen activity
  for m = 2 to n
      if s[m] ≥ last         // compatible with everything chosen so far
          A = A ∪ {m}
          last = f[m]
  return A
```
Only the finish time of the last chosen activity needs to be remembered: chosen activities are taken in finish order, so the last one ends latest, and "compatible with the last" means "compatible with all".

The recursive form performs the same scan: `SELECT(k)` skips forward from activity `k+1` to the first `m` with `s[m] ≥ f[k]`, outputs `m` and recurses on `SELECT(m)`; a sentinel `a₀` with `f₀ = −∞` makes the top call `SELECT(0)`. Every index is examined once in total, so it is also Θ(n) after sorting.

### Where the DP comes from
Let $S_{ij}$ be the activities that start after $a_i$ finishes and finish before $a_j$ starts. If an optimal solution for $S_{ij}$ contains $a_k$, it splits into optimal solutions for $S_{ik}$ and $S_{kj}$ (cut-and-paste: a better solution of a part would improve the whole). Hence $c[i,j] = \max_{a_k \in S_{ij}} (c[i,k] + c[k,j] + 1)$, with $c[i,j]=0$ when $S_{ij}=\emptyset$: Θ(n²) subproblems × Θ(n) choices. The greedy theorem says we never need to try all $k$: the earliest-finishing activity is always a safe $k$, and then $S_{ik}$ is empty, so only **one** subproblem remains.

## Correctness
**Theorem (greedy choice).** Let $S_k$ be a non-empty set of activities and $a_m$ the one in $S_k$ with the earliest finish time. Then $a_m$ belongs to some maximum-size compatible subset of $S_k$.

*Proof.* Let $A$ be any optimal subset and $a_j$ its activity with the earliest finish. If $a_j = a_m$ we are done. Otherwise set $A' = (A \setminus \{a_j\}) \cup \{a_m\}$. Every other activity of $A$ starts at or after $f_j \ge f_m$, so it is compatible with $a_m$; thus $A'$ is feasible and $|A'| = |A|$, so $A'$ is optimal and contains $a_m$. ∎

**Induction.** After choosing $a_m$, the remaining problem is "activities that start at or after $f_m$". An optimal solution that contains $a_m$ is $\{a_m\}$ plus an optimal solution of that subproblem (otherwise swap in a bigger one). By induction on the number of activities, greedy is optimal on the subproblem, hence on the whole.

**Equivalent "greedy stays ahead" view.** If greedy picks $g_1, \dots, g_k$ and an optimal schedule is $o_1, \dots, o_r$ (both in time order), then $f(g_i) \le f(o_i)$ for every $i \le k$: $o_i$ starts after $f(o_{i-1}) \ge f(g_{i-1})$, so it was available to greedy, which picked something finishing no later. If $r > k$, $o_{k+1}$ would start after $f(o_k) \ge f(g_k)$ and greedy would have taken something more — contradiction, so $r = k$.

## Worked example
My own instance, listed in finish order:

| | A | B | C | D | E | F | G | H | I |
|---|---|---|---|---|---|---|---|---|---|
| s | 1 | 2 | 4 | 1 | 5 | 8 | 9 | 11 | 13 |
| f | 3 | 5 | 7 | 8 | 9 | 10 | 11 | 14 | 16 |

```text
take A        last = 3
B: s=2 < 3    skip
C: s=4 ≥ 3    take, last = 7
D: s=1 < 7    skip
E: s=5 < 7    skip
F: s=8 ≥ 7    take, last = 10
G: s=9 < 10   skip
H: s=11 ≥ 10  take, last = 14
I: s=13 < 14  skip
result {A, C, F, H}, size 4
```
Check: the Θ(n³) DP also returns 4. The maximum overlap is 3 (just after time 4, B, C and D are all running), so three halls would be needed to run all nine.

## Complexity
Θ(n lg n) (sorting) + Θ(n); DP version Θ(n³).

Space Θ(n) for the sorted order and the output (Θ(1) extra if the input is already sorted and the answer is streamed). If finish times are small integers, counting sort makes the whole algorithm Θ(n + range). Any correct algorithm must read every activity, so Θ(n) is optimal once the input is sorted.

## When to use it
Meeting-room scheduling, job scheduling on one machine, bandwidth reservation. Fails for the *weighted* variant (maximise total value), where DP is required.

**Weighted variant (companion material).** With values $v_i$, sort by finish time and let $p(j)$ be the number of activities that finish by $s_j$ (binary search). Then $M[j] = \max(M[j-1],\; v_j + M[p(j)])$, $M[0]=0$: Θ(n lg n) overall. Example: $(s,f,v) = (0,3,4), (1,5,6), (4,6,5), (3,8,9), (6,9,3)$ gives $M = 4, 6, 9, 13, 13$; the optimum 13 takes $[0,3)$ and $[3,8)$, while the unweighted greedy takes $[0,3), [4,6), [6,9)$, worth only 12.

## In this implementation
Greedy, recursive, DP and lecture-hall versions; randomised tests ensure greedy and DP return the same size and that the greedy set is conflict-free.

`greedy_activity_selector` sorts indices by `(finish, start)` and returns the chosen indices; `recursive_activity_selector` expects activities already sorted by finish; `dp_activity_selection` returns only the size; `min_lecture_halls` sweeps start/end events, processing an end before a start at the same time (half-open intervals).

## Exam traps
* Sort by **finish** time. Claiming another natural rule (earliest start, shortest duration, fewest conflicts) is optimal without proof loses marks — those rules are not safe. The exchange proof uses a property only the earliest finish has: everything else in the optimum starts after it.
* Compatibility of half-open intervals uses `≥`: `[1,3)` and `[3,5)` are compatible. Using `>` silently changes the answer.
* The greedy algorithm maximises the **count**. For values/weights it is wrong; use the DP above.
* "Some optimal solution contains the earliest-finishing activity" is not "every optimal solution does".
* The fewest-halls problem (cover all intervals) and the max-subset problem (one hall) are different questions with different algorithms.

## Practice problems
1. Run the greedy algorithm on `[0,2), [1,4), [3,5), [4,6), [5,8), [6,7), [7,9), [8,10)`.
   **Solution.** In finish order: [0,2) take (last 2); [1,4) skip; [3,5) take (last 5); [4,6) skip; [6,7) take (last 7); [5,8) skip; [7,9) take (last 9); [8,10) skip. Answer: 4 activities. The maximum overlap is 2, so two halls suffice for all eight.
2. Does every maximum-size compatible set contain the activity that finishes first?
   **Solution.** No. For `[0,2), [1,3), [3,4)` the sets `{[0,2),[3,4)}` and `{[1,3),[3,4)}` are both optimal (size 2), and the second omits `[0,2)`. The theorem only promises that *some* optimum contains it.
3. Activities arrive already sorted by finish time. What is the running time, and why can no algorithm be asymptotically faster?
   **Solution.** Θ(n): one pass with Θ(1) work per activity. Any correct algorithm must look at every activity (an unread activity might be compatible with all others and change the answer), so Ω(n).
4. Solve the weighted instance `(s,f,v) = (0,4,3), (2,6,5), (5,7,4), (6,9,6)`.
   **Solution.** Already sorted by finish. $p = 0, 0, 1, 2$ (activities finishing by 0, 2, 5, 6). $M_1 = 3$, $M_2 = \max(3, 5+0) = 5$, $M_3 = \max(5, 4+M_1) = 7$, $M_4 = \max(7, 6+M_2) = 11$. Optimum 11 = `[2,6)` + `[6,9)`.
5. Why does the greedy loop need only the finish time of the last chosen activity, not the whole chosen set?
   **Solution.** Activities are added in non-decreasing finish order, so the last one has the largest finish time. A candidate starting at or after that time starts after every chosen activity ends, so it is compatible with all of them.
