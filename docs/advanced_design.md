# Advanced Design & Analysis

## Introduction
Once you know basic sorting and trees, Part IV of CLRS teaches the three most important **algorithm design paradigms** in computer science: **Dynamic Programming (DP)**, **Greedy Algorithms**, and **Amortized Analysis**. These aren't single algorithms—they are reusable ways to think when brute force takes $O(2^n)$ or $O(n!)$ time, or when one occasional expensive step hides inside a sequence of fast operations.

### Learning outcomes
After working through this part you should be able to:
- recognise **optimal substructure** and **overlapping subproblems**, define subproblems, write a recurrence, and turn it into a memoized or bottom-up algorithm that also reconstructs an optimal solution;
- derive the running time of a DP from the number of subproblems and the work per subproblem, and explain why some DPs are only **pseudo-polynomial**;
- prove a greedy algorithm correct with an **exchange argument** (greedy-choice property + optimal substructure), recognise a **matroid**, and produce a counterexample when greedy fails;
- analyse a sequence of operations with the **aggregate**, **accounting** and **potential** methods, and design a potential function for a new data structure.

## What Problem Is It Solving?
- **Overlapping subproblems & optimal substructure (Dynamic Programming):** Solve exponential search problems in polynomial time by caching/tabulating subproblem answers instead of recomputing them ([Rod Cutting](#/rod_cutting), [Matrix-Chain Multiplication](#/matrix_chain), [Longest Common Subsequence](#/lcs), [Edit Distance](#/edit_distance), [0-1 Knapsack](#/knapsack_01), [Optimal BST](#/optimal_bst), [Seam Carving](#/seam_carving)).
- **Locally optimal irrevocable choices (Greedy Algorithms):** Skip the DP table completely when picking the locally best choice at each step never paints you into a corner ([Activity Selection](#/activity_selection), [Fractional Knapsack](#/fractional_knapsack), [Huffman Codes](#/huffman), [Matroids](#/matroid_greedy)).
- **Average cost per operation over a worst-case sequence (Amortized Analysis):** Prove that even though an operation like resizing a dynamic array (`Vec::push`) occasionally costs $\Theta(n)$, a sequence of $n$ pushes still takes $\Theta(n)$ total—$O(1)$ amortized per push ([Binary Counter](#/binary_counter), [Multipop Stack](#/multipop_stack), [Dynamic Tables](#/dynamic_table), [Scapegoat Trees](#/scapegoat_tree)).

```mermaid
flowchart TD
  S{"Does a greedy choice always stay\npart of a global optimum?"} -->|Yes: greedy-choice property| G["Greedy Algorithm\nOften O(n lg n) time, O(1) extra state"]
  S -->|No: need to try options & reuse| D["Dynamic Programming\nCache/tabulate overlapping subproblems"]
  S -->|Sequence has rare spikes| A["Amortized Analysis\nAggregate · Accounting · Potential Φ"]
```

## Algorithms & Trade-Offs

| Paradigm / Pair | Complexity | Space | Core Trade-Off |
|---|---|---|---|
| **Top-Down Memoization** vs. **Bottom-Up Tabulation** ([Rod Cutting](#/rod_cutting), [LCS](#/lcs)) | Same asymptotic $O(\text{states} \times \text{transition})$ | Table size (sometimes reducible to 1 row) | Memoization only computes reachable states and reads cleanly like recursion; bottom-up avoids recursion-stack overhead and easily optimizes memory (e.g., keeping only 2 rows in [Edit Distance](#/edit_distance)). |
| [Fractional Knapsack](#/fractional_knapsack) (Greedy) vs. [0-1 Knapsack](#/knapsack_01) (DP) | $O(n \lg n)$ vs. $O(nW)$ | $O(1)$ vs. $O(W)$ | Allowing fractions lets you greedily take highest value/weight items; forcing whole items (`0` or `1`) breaks greedy and forces DP (which is pseudopolynomial in capacity $W$, NP-hard in general). |
| [Coin Changing](#/coin_change) (Greedy vs. DP) | $O(k)$ greedy vs. $O(kA)$ DP | $O(1)$ vs. $O(A)$ | Greedy works for US coin denominations `{1, 5, 10, 25}`, **but** silently gives suboptimal answers for arbitrary coin sets like `{1, 3, 4}` summing to `6` (`4+1+1` vs `3+3`). |
| [Longest Increasing Subsequence](#/longest_increasing_subsequence) DP vs. Patience/Binary Search | $O(n^2)$ vs. $O(n \lg n)$ | $O(n)$ | Textbook 2D/1D DP checks every predecessor in $O(n^2)$; maintaining minimum tail values with binary search cuts it to $O(n \lg n)$. |
| [Dynamic Table](#/dynamic_table) Doubling vs. Fixed-Increment Growth | $O(1)$ amortized vs. $\Theta(n)$ amortized | $\le 2\times$ waste | Adding $+100$ slots per resize causes $\Theta(n^2)$ total copies over $n$ pushes! Doubling capacity on full (and halving at $1/4$ load, not $1/2$!) guarantees $O(1)$ amortized cost without thrashing. |
| [Binary Reflected Gray Code](#/gray_code) vs. [Binary Counter](#/binary_counter) | $O(1)$ amortized flips/step | $O(n)$ bits | Standard counting flips up to $n$ bits at once (amortized 2 flips); Gray code changes **exactly 1 bit** on every single transition. |

## Quick Rules of Thumb for CS Students
- **Greedy vs. DP exam test:** Always try to construct a small 3-item counterexample where Greedy fails (like coins `{1, 3, 4}` for target `6` or [0-1 Knapsack](#/knapsack_01)). If you find one, you need DP!
- **Why halve at $1/4$ instead of $1/2$ in [Dynamic Table](#/dynamic_table):** If you shrink right at $50\%$ full, alternating `push`/`pop` at the boundary triggers an $O(n)$ copy on *every* operation—hysteresis between $1/4$ and $1$ keeps the potential function balanced.
- **Amortized $\neq$ Average-case:** Probabilistic analysis averages over random inputs/coin flips; **amortized analysis** has zero probability—it guarantees the total cost of *any* worst-case sequence of operations.

## Dynamic programming in depth

### The four steps
1. **Characterise the structure of an optimal solution** — what is the *last* (or first) decision, and what problem remains after it?
2. **Define the value recursively** — a recurrence over subproblems, with base cases.
3. **Compute the values**, bottom-up in an order where every subproblem's dependencies come first, or top-down with memoization.
4. **Construct an optimal solution** from stored choices (a "split" or "pick" table), walking back from the final state.

Steps 1–3 give the optimal *value*; step 4 is what an exam usually also asks for ("and print the optimal parenthesisation / the cuts / the alignment").

### Optimal substructure and the cut-and-paste argument
A problem has **optimal substructure** if an optimal solution contains optimal solutions to its subproblems. The standard proof is *cut-and-paste*: suppose the part of the optimal solution that solves subproblem $P'$ were not optimal for $P'$; cut it out and paste in a better solution of $P'$; the whole solution improves (or stays feasible and gets cheaper), contradicting optimality. For this to work the subproblems must be **independent**: the solution of one must not restrict the resources available to another.

### Overlapping subproblems
DP pays off when a naive recursion solves the same subproblems again and again. Plain recursive rod cutting on length $n$ makes $2^n$ calls in total ($T(0) = 1$, $T(n) = 1 + \sum_{j<n} T(j)$) even though only $n+1$ distinct subproblems exist. Divide-and-conquer algorithms such as [merge sort](#/merge_sort) generate *new* subproblems at every call, so caching would not help them.

**Memoization (top-down).** Keep the natural recursion, store each answer in a table the first time it is computed, and return the stored answer afterwards. It evaluates only subproblems that are actually reachable.

**Bottom-up tabulation.** Order the subproblems by "size" (prefix length, interval length, capacity, …) and fill the table in that order. Same asymptotic time, smaller constants, no recursion depth, and it makes row-by-row space reduction easy.

### Running time from the subproblem graph
Draw a vertex per subproblem and an edge from each subproblem to the subproblems it uses. The graph is a DAG (otherwise the recurrence would be circular), the bottom-up order is a reverse topological order, and

$$\text{time} = \Theta\Big(\sum_{\text{subproblems}} (1 + \text{number of choices})\Big) \approx \#\text{subproblems} \times \#\text{choices per subproblem}.$$

| problem | subproblems | choices each | time |
|---|---|---|---|
| [rod cutting](#/rod_cutting) | $n$ prefixes | $O(n)$ first cuts | Θ(n²) |
| [LCS](#/lcs), [edit distance](#/edit_distance) | $mn$ prefix pairs | $O(1)$ | Θ(mn) |
| [matrix chain](#/matrix_chain), [optimal BST](#/optimal_bst), [breaking a string](#/breaking_a_string) | Θ(n²) intervals | $O(n)$ split points | Θ(n³) |
| [0-1 knapsack](#/knapsack_01), [coin changing](#/coin_change) | $n \times W$ (item, capacity) | $O(1)$ / $O(k)$ | Θ(nW) / Θ(kA) |
| [bitonic TSP](#/bitonic_tsp) | Θ(n²) endpoint pairs | $O(1)$, except $n$ of them with $O(n)$ | Θ(n²) |
| [company party](#/dp_problems) | $2n$ (vertex, in/out) | one per child | Θ(n) |

**Pseudo-polynomial.** When the table is indexed by a *number* in the input (capacity $W$, amount $A$, deadline $D$), the running time is polynomial in that value but exponential in its bit length $\lg W$. That is why 0-1 knapsack has an $O(nW)$ algorithm and is still NP-hard.

### When optimal substructure fails
The **longest simple path** problem (unweighted, in a general graph) does not have optimal substructure: the longest simple path $q \leadsto t$ through $r$ need not consist of longest simple paths $q \leadsto r$ and $r \leadsto t$, because those two pieces may share vertices — the subproblems are not independent. The shortest-path version is fine because shortest paths never need to repeat vertices. In a DAG every path is simple, so [longest paths in a DAG](#/longest_simple_path_dag) are easy again.

### Catalogue of subproblem shapes
| shape | state | examples in this part |
|---|---|---|
| prefix / suffix | $i$ = first $i$ elements | [rod cutting](#/rod_cutting), [LIS](#/longest_increasing_subsequence), [printing neatly](#/printing_neatly), [coin changing](#/coin_change) |
| two prefixes | $(i, j)$ | [LCS](#/lcs), [edit distance](#/edit_distance) |
| interval | $[i, j]$, choose a split $k$ | [matrix chain](#/matrix_chain), [optimal BST](#/optimal_bst), [polygon triangulation](#/polygon_triangulation), [palindromic subsequence](#/longest_palindromic_subsequence), [breaking a string](#/breaking_a_string) |
| layered / stage | (stage, state) | [assembly line](#/assembly_line_scheduling), [seam carving](#/seam_carving), [checkerboard](#/checkerboard_deadline_dp), [Viterbi](#/dp_problems), [investment strategy](#/investment_strategy), [inventory planning](#/inventory_planning) |
| item × capacity | $(i, w)$ | [0-1 knapsack](#/knapsack_01), [free agents](#/free_agents), [deadline scheduling](#/checkerboard_deadline_dp) |
| tree | (vertex, flag) | [company party](#/dp_problems) |
| geometric order | sorted points, two path ends | [bitonic TSP](#/bitonic_tsp) |

### Worked example: matrix-chain order
Matrices $A_1$ (3×5), $A_2$ (5×2), $A_3$ (2×4), $A_4$ (4×6), i.e. $p = (3, 5, 2, 4, 6)$. With $m[i,j] = \min_{i \le k < j} (m[i,k] + m[k+1,j] + p_{i-1} p_k p_j)$ and $m[i,i] = 0$:

```text
length 2: m[1,2] = 3·5·2 = 30   m[2,3] = 5·2·4 = 40   m[3,4] = 2·4·6 = 48
length 3: m[1,3] = min(k=1: 0 + 40 + 3·5·4 = 100,  k=2: 30 + 0 + 3·2·4 = 54)  = 54  (k=2)
          m[2,4] = min(k=2: 0 + 48 + 5·2·6 = 108,  k=3: 40 + 0 + 5·4·6 = 160) = 108 (k=2)
length 4: m[1,4] = min(k=1: 0 + 108 + 3·5·6 = 198,
                       k=2: 30 + 48 + 3·2·6 = 114,
                       k=3: 54 + 0 + 3·4·6 = 126)                             = 114 (k=2)
optimal order: (A1 A2)(A3 A4), 114 scalar multiplications
```
Check: $(A_1A_2)$ costs 30 and gives 3×2; $(A_3A_4)$ costs 48 and gives 2×6; the final product costs $3\cdot2\cdot6 = 36$; $30 + 48 + 36 = 114$.

## Greedy algorithms in depth

### What must be proved
A greedy algorithm makes one choice, commits to it, and solves the single remaining subproblem. Two properties make that correct:
1. **Greedy-choice property** — some optimal solution contains the greedy choice. Proof template (*exchange argument*): take an arbitrary optimal solution; if it does not contain the greedy choice, swap something in it for the greedy choice and show the result is still feasible and no worse.
2. **Optimal substructure** — after the greedy choice, an optimal solution of the remaining subproblem combined with the choice is optimal for the whole (cut-and-paste again).

Then induction on the problem size proves the algorithm optimal. An alternative template, *greedy stays ahead*, shows by induction that after each step the greedy partial solution is at least as good as the corresponding part of any optimal solution (used for [activity selection](#/activity_selection)).

### Proof patterns in this part
| problem | greedy choice | why it is safe |
|---|---|---|
| [activity selection](#/activity_selection) | earliest finish time | replace the optimum's first activity by it |
| [fractional knapsack](#/fractional_knapsack) | highest value per weight | move weight from a lower-ratio item to it |
| [Huffman codes](#/huffman) | merge the two least frequent | swap them into the deepest sibling pair |
| [minimum average completion time](#/min_avg_completion_time) | shortest job first | swapping an adjacent inverted pair does not increase the sum |
| [undirected acyclic subgraph / MST](#/acyclic_subgraphs) | heaviest (lightest) safe edge | graphic matroid |

### Matroids
A **matroid** $M = (S, \mathcal I)$ is a finite set $S$ with a non-empty family $\mathcal I$ of *independent* subsets such that (i) **hereditary**: $B \in \mathcal I$, $A \subseteq B \Rightarrow A \in \mathcal I$; (ii) **exchange**: $A, B \in \mathcal I$, $|A| < |B| \Rightarrow \exists x \in B \setminus A$ with $A \cup \{x\} \in \mathcal I$. Consequences: all maximal independent sets have the same size, and for any weight function $w \ge 0$ the generic greedy algorithm

```text
GREEDY(M, w)
  A = ∅
  for each x in S in order of decreasing w(x)
      if A ∪ {x} ∈ I:  A = A ∪ {x}
  return A
```
returns a maximum-weight independent set, in $O(n \lg n + n f(n))$ time where $f(n)$ is the cost of an independence test. Examples: the **graphic matroid** (acyclic edge sets — forests, giving Kruskal's MST), the **linear matroid** (linearly independent columns), and **unit-time task scheduling** with deadlines, where a set of tasks is independent if it can be scheduled with no task late, i.e. for every $t$ at most $t$ of its tasks have deadline $\le t$ ([matroid greedy](#/matroid_greedy)). Non-examples: acyclic edge sets of a *directed* graph and matchings in a graph (problem 7) — and indeed greedy can fail on them.

### Worked example: unit tasks with deadlines and penalties
Six unit-time tasks (deadline, penalty for being late): a (2, 40), b (1, 30), c (2, 25), d (3, 20), e (3, 15), f (1, 10). Minimising the total penalty of late tasks = maximising the penalty of the on-time (independent) set. Greedy by decreasing penalty:

```text
a (2,40): {a} – at most 1 task with deadline ≤ 1, ≤ 2 with deadline ≤ 2    accept
b (1,30): {a,b} – deadline ≤1: 1 task ✓, ≤2: 2 tasks ✓                  accept
c (2,25): {a,b,c} – 3 tasks with deadline ≤ 2                              reject
d (3,20): {a,b,d} – ≤1: 1, ≤2: 2, ≤3: 3 ✓                                  accept
e (3,15): {a,b,d,e} – 4 tasks with deadline ≤ 3                            reject
f (1,10): {a,b,d,f} – 2 tasks with deadline ≤ 1                            reject
schedule: b in slot 1, a in slot 2, d in slot 3, then c, e, f late
total penalty 25 + 15 + 10 = 50
```
Exhaustive search over all 64 subsets confirms 50 is the minimum.

### Greedy versus DP
Both need optimal substructure. DP considers **every** choice at each step and keeps the best, so it works when no single choice is known to be safe; greedy commits to **one** choice, so it needs the greedy-choice property in addition. When a greedy rule is proposed, either prove it with an exchange argument or find a small counterexample ([coin changing](#/coin_change) with {1, 3, 4}; [0-1 knapsack](#/knapsack_01) by ratio; [weighted activities](#/activity_selection)).

## Amortized analysis in depth

### The three methods
All three bound the total actual cost $\sum_{i=1}^n c_i$ of **any** sequence of $n$ operations; the amortized cost $\hat c_i$ is a bookkeeping device with $\sum \hat c_i \ge \sum c_i$.
- **Aggregate.** Bound the worst-case total $T(n)$ directly; every operation is assigned $T(n)/n$. Example: $n$ stack operations including MULTIPOP pop at most as many items as were pushed, so $T(n) \le 2n$.
- **Accounting.** Give each operation type a charge $\hat c$; surplus is stored as credit on specific objects and must never become negative. State the **credit invariant** (e.g. "every item on the stack holds 1 credit", "every 1-bit holds 1 credit").
- **Potential.** Choose $\Phi(D) \ge \Phi(D_0)$ for every reachable state; $\hat c_i = c_i + \Phi(D_i) - \Phi(D_{i-1})$; the sum telescopes to $\sum c_i + \Phi(D_n) - \Phi(D_0) \ge \sum c_i$. Design rule: the potential must **drop** by about the actual cost during an expensive operation and rise only by $O(1)$ during cheap ones.

| structure | potential | amortized cost |
|---|---|---|
| [multipop stack](#/multipop_stack) | number of items on the stack | 2 for push, 0 for pop / multipop |
| [binary counter](#/binary_counter) | number of 1-bits | ≤ 2 per increment |
| [dynamic table](#/dynamic_table) | $2\,num - size$ (α ≥ ½), $size/2 - num$ (α < ½) | ≤ 3 per insert or delete |
| [dynamic binary search](#/dynamic_binary_search) | (aggregate) each key merged ≤ lg n times | $O(\lg n)$ per insert |
| [bit-reversed counter](#/bit_reversal_counter), [Gray code walk](#/gray_code) | as the binary counter | $O(1)$ per step |

### Worked example: a queue from two stacks
Keep stacks IN and OUT. ENQUEUE pushes onto IN (cost 1). DEQUEUE pops OUT; if OUT is empty it first moves all $k$ items of IN to OUT (cost $2k$: one pop and one push each). A single DEQUEUE can cost Θ(n). With $\Phi = 2\,|IN|$ ($\Phi_0 = 0$, never negative):

```text
ENQUEUE:                     c = 1,        ΔΦ = +2   → ĉ = 3
DEQUEUE, OUT non-empty:      c = 1,        ΔΦ = 0    → ĉ = 1
DEQUEUE with transfer of k:  c = 2k + 1,   ΔΦ = −2k  → ĉ = 1
```
So $n$ operations cost at most $3n$. Accounting view: each enqueued item pays 3 — one for its push and two stored for its later move.

## How the pages of this part fit together
- **DP classics** (main text): [rod cutting](#/rod_cutting), [matrix chain](#/matrix_chain), [LCS](#/lcs), [optimal BST](#/optimal_bst), [assembly line](#/assembly_line_scheduling) (2nd edition), [0-1 knapsack](#/knapsack_01), [LIS](#/longest_increasing_subsequence).
- **DP problems:** [bitonic TSP](#/bitonic_tsp), [printing neatly](#/printing_neatly), [edit distance](#/edit_distance), [company party & Viterbi](#/dp_problems), [seam carving](#/seam_carving), [breaking a string](#/breaking_a_string), [investment strategy](#/investment_strategy), [inventory planning](#/inventory_planning), [free agents](#/free_agents), [checkerboard & deadline scheduling](#/checkerboard_deadline_dp), [palindromic subsequence](#/longest_palindromic_subsequence), [longest simple path in a DAG](#/longest_simple_path_dag), [polygon triangulation](#/polygon_triangulation).
- **Greedy:** [activity selection](#/activity_selection), [fractional knapsack](#/fractional_knapsack), [Huffman](#/huffman), [matroids](#/matroid_greedy), [coin changing](#/coin_change), [average completion time](#/min_avg_completion_time), [acyclic subgraphs](#/acyclic_subgraphs).
- **Amortized:** [multipop stack](#/multipop_stack), [binary counter](#/binary_counter), [dynamic table](#/dynamic_table), [bit-reversed counter](#/bit_reversal_counter), [dynamic binary search](#/dynamic_binary_search), [Gray code](#/gray_code), [scapegoat tree](#/scapegoat_tree). Later parts reuse these tools for [Fibonacci heaps](#/fibonacci_heap) and [disjoint-set forests](#/disjoint_set).

## Common mistakes / exam traps
- Writing a recurrence without saying **what the subproblem means** ("$c[i,j]$ = the minimum cost of …"). Markers grade the definition first.
- Forgetting base cases or filling the table in an order where a needed entry is not yet computed (interval DPs go by increasing length, not by $i$).
- Claiming a DP is polynomial when it is indexed by a numeric value (knapsack capacity, coin amount, deadline).
- Reporting only the optimal value when the question asks for the solution; store the argmin/argmax.
- Assuming optimal substructure without checking independence of subproblems (longest simple path).
- Proposing a greedy rule without proof, or "proving" it on one example. A single counterexample disproves a greedy rule; a proof needs an exchange argument for an *arbitrary* optimal solution.
- Confusing "some optimal solution contains the greedy choice" with "every optimal solution does".
- Treating amortized cost as an average over random inputs, or as a bound on a single operation.
- Using a potential that can go below its initial value, or that rises during expensive operations.
- Accounting method: charging too little (credit goes negative after a few operations) or not stating where the credit is stored.

## Cheat sheet

| topic | key formula / fact | cost |
|---|---|---|
| rod cutting | $r_n = \max_{1\le i \le n}(p_i + r_{n-i})$, $r_0 = 0$ | Θ(n²) |
| matrix chain | $m[i,j] = \min_{i\le k<j} m[i,k] + m[k+1,j] + p_{i-1}p_kp_j$ | Θ(n³) time, Θ(n²) space |
| LCS | $c[i,j] = c[i-1,j-1]+1$ if $x_i = y_j$, else $\max(c[i-1,j], c[i,j-1])$ | Θ(mn) |
| edit distance | min of copy/replace (diag), delete (up), insert (left) | Θ(mn) |
| optimal BST | $e[i,j] = \min_r e[i,r-1] + e[r+1,j] + w(i,j)$ | Θ(n³) (Knuth: Θ(n²)) |
| 0-1 knapsack | $K[i,w] = \max(K[i-1,w], K[i-1,w-w_i] + v_i)$ | Θ(nW), pseudo-polynomial |
| LIS | DP Θ(n²); patience with binary search Θ(n lg n) | |
| activity selection | earliest finish first | Θ(n lg n) (Θ(n) if sorted) |
| fractional knapsack | highest $v_i/w_i$ first; ≤ 1 fractional item | Θ(n lg n) (Θ(n) by selection) |
| Huffman | merge two smallest; $B(T) = \sum f(c) d_T(c) = \sum$ merge costs | $O(n \lg n)$ |
| matroid greedy | decreasing weight, keep if independent | $O(n \lg n + n f(n))$ |
| amortized: potential | $\hat c_i = c_i + \Phi_i - \Phi_{i-1}$, need $\Phi_n \ge \Phi_0$ | |
| binary counter | $n$ increments cost $2n - s(n) < 2n$ | $O(1)$ amortized |
| dynamic table | double when full, halve below ¼; $\hat c \le 3$ | $O(1)$ amortized |
| growth factor $c$ | amortized insert $\le 1 + c/(c-1)$ | $c=2$: 3; $c=3$: 2.5 |

## Practice problems
1. **Rod cutting.** Prices for lengths 1–6 are 2, 5, 7, 8, 10, 13. Find the best revenue for a rod of length 6 and an optimal set of cuts.
   **Solution.** $r_1 = 2$, $r_2 = \max(5, 2+2) = 5$, $r_3 = \max(7, 2+5, 5+2) = 7$, $r_4 = \max(8, 2+7, 5+5, 7+2) = 10$, $r_5 = \max(10, 2+10, 5+7, 7+5, 8+2) = 12$, $r_6 = \max(13, 2+12, 5+10, 7+7, 8+5, 10+2) = 15$. Revenue 15 with three pieces of length 2 ($3 \times 5$).
2. **LCS.** Find the length of a longest common subsequence of `GRAPHS` and `GARDENS`.
   **Solution.** The table gives 3, e.g. `GRS` or `GAS`. No common subsequence of length 4 exists: `P` and `H` do not occur in `GARDENS`, so a common subsequence uses only `G, R, A, S` from `GRAPHS`, and in `GARDENS` the `A` comes before `R` while in `GRAPHS` `R` comes before `A`, so at most one of them can be used.
3. **0-1 knapsack.** Capacity 9; items (weight, value): (3, 4), (4, 5), (2, 3), (5, 8). Find the optimum, and the answer greedy-by-ratio would give.
   **Solution.** The DP row after all items is $K[0..9] = 0, 0, 3, 4, 5, 8, 8, 11, 12, 13$, so the optimum is 13 (items of weight 4 and 5). Ratios: 1.33, 1.25, 1.5, 1.6; greedy takes (5,8), (2,3) — weight 7 — and then nothing else fits: 11.
4. **Counting subproblems.** How many distinct subproblems does matrix-chain multiplication of $n$ matrices have, and why is plain recursion exponential?
   **Solution.** One per interval $1 \le i \le j \le n$: $n(n+1)/2 = Θ(n^2)$. Plain recursion tries every split and recurses on both sides without remembering results; its running time satisfies $T(n) \ge \sum_{k=1}^{n-1}(T(k) + T(n-k))$, which is at least $2^{n-1}$.
5. **Greedy proof.** $n$ jobs with lengths $p_i$ run one after another on one machine; minimise the sum of completion times. Prove that shortest-job-first is optimal.
   **Solution.** In any order containing adjacent jobs $a$ before $b$ with $p_a > p_b$, swapping them leaves all other completion times unchanged; before the swap the pair contributes $(t + p_a) + (t + p_a + p_b)$, after it $(t + p_b) + (t + p_b + p_a)$, which is smaller by $p_a - p_b > 0$. So an optimal order has no such inversion, i.e. it is sorted by length.
6. **Matroid scheduling.** Unit tasks (deadline, penalty): p (1, 50), q (1, 40), r (2, 30), s (2, 20). Which tasks are late in an optimal schedule?
   **Solution.** Greedy by penalty: p accepted; q rejected (two tasks with deadline ≤ 1); r accepted ({p, r}: ≤ 1 one task, ≤ 2 two tasks); s rejected (three tasks with deadline ≤ 2). Run p in slot 1, r in slot 2; q and s are late, penalty 60.
7. **Not a matroid.** Show that the matchings of the path a–b–c–d (edges ab, bc, cd) do not form a matroid.
   **Solution.** Matchings are hereditary, but $\{bc\}$ is a maximal matching of size 1 while $\{ab, cd\}$ has size 2. In a matroid all maximal independent sets have the same size (equivalently, exchange fails: neither $ab$ nor $cd$ can be added to $\{bc\}$).
8. **Two-stack queue.** Starting empty, perform ENQUEUE ×4, DEQUEUE, ENQUEUE, DEQUEUE ×4. Count the actual cost and compare it with the amortized bound.
   **Solution.** Enqueues: 4. First dequeue moves 4 items (8) and pops (1): 9. Enqueue: 1. Next three dequeues pop from OUT: 3. The last dequeue finds OUT empty, moves the 1 item (2) and pops (1): 3. Total $4 + 9 + 1 + 3 + 3 = 20$; the bound is $3 \cdot 5 + 1 \cdot 5 = 20$ (3 per enqueue, 1 per dequeue) — tight here, since every item was moved.
9. **Tripling table.** A table triples its capacity when full (starting from 1 slot). Show that $n$ inserts cost less than $2.5n$.
   **Solution.** Copies happen when the table holds $1, 3, 9, \dots, 3^j \le n-1$ items, at most $1 + 3 + \dots + 3^j < \tfrac32 3^j \le \tfrac32 n$ copies in total, plus $n$ unit inserts: $< 2.5n$. With the potential $\Phi = \tfrac32 (num - size/3)$ each insert has amortized cost exactly $1 + \tfrac32 = 2.5$ (the growth-factor formula $1 + c/(c-1)$ with $c = 3$).
