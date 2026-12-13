# Nesting Boxes

## What it is
A `d`-dimensional box with dimensions `(x₁, …, x_d)` **nests** inside a box `(y₁, …, y_d)` if some permutation `π` of the dimensions satisfies `x_{π(1)} < y₁, …, x_{π(d)} < y_d`. Problem 24-2 (a graph-algorithms problem) asks you to (a) show the nesting relation is transitive, (b) give an efficient test, and (c) find the longest sequence of boxes `B₁ ⊂ B₂ ⊂ … ⊂ B_k`.

Informally: box $A$ fits strictly inside box $B$ if you may rotate $A$ (only by axis-aligned rotations, i.e. permuting its side lengths) so that every side is strictly shorter than the matching side of $B$. Write $A \sqsubset B$.

## How it works
* **Test in `O(d lg d)`:** sort both boxes' dimensions; `A` nests in `B` iff `aᵢ < bᵢ` for all `i` in sorted order (matching smallest to smallest is optimal by an exchange argument — exactly the reasoning behind greedy matching).
* **Transitivity** follows from the sorted-order test (strict inequality chains).
* **Longest chain:** build the **nesting DAG** (edge `A → B` if `A` nests in `B`; acyclic because dimension sums strictly increase) and find the longest path with the [DAG longest-path DP](#/longest_simple_path_dag): `O(n² d + n d lg d)`. The chain is a longest increasing subsequence in the partial order — compare [LIS](#/longest_increasing_subsequence).

```mermaid
flowchart LR
  A["(1,3,5)"] --> B["(2,4,6)"] --> C["(3,5,7)"] --> D["(7,8,9)"]
```

### Pseudocode
```text
NESTS(a, b)                       // a, b already sorted ascending
  for i = 1 to d
      if a[i] ≥ b[i]: return FALSE
  return TRUE

LONGEST-CHAIN(B[1..n])
  sort each B[i] ascending                          // O(n d lg d)
  order = indices sorted by s(i) = ΣB[i]            // a topological order of the DAG
  for each j in order (left to right)
      len[j] = 1;  pred[j] = NIL
      for each i before j in order
          if NESTS(B[i], B[j]) and len[i] + 1 > len[j]
              len[j] = len[i] + 1;  pred[j] = i
  end = argmax len;  follow pred[] from end and reverse
```
`len[j]` is the length of the longest chain whose **outermost** box is $j$.

## Correctness
**Sorted test.** Let $a_1 \le \dots \le a_d$ and $b_1 \le \dots \le b_d$ be the sorted dimensions.
* *If* $a_i < b_i$ for all $i$, the permutation that pairs them in sorted order witnesses nesting.
* *Only if:* suppose some permutation $\pi$ works but $a_k \ge b_k$ for some $k$. The $d - k + 1$ largest sides $a_k, \dots, a_d$ are all $\ge b_k$, so each must be paired with a side of $B$ strictly greater than $b_k$; but $B$ has at most $d - k$ sides greater than $b_k$ (only $b_{k+1}, \dots, b_d$ can be). Pigeonhole contradiction.

**Transitivity.** If $a_i < b_i$ and $b_i < c_i$ for every $i$ (sorted), then $a_i < c_i$ for every $i$.

**Acyclicity and topological order.** $A \sqsubset B$ implies $\sum a_i < \sum b_i$. So every DAG edge goes from a smaller sum to a strictly larger one; sorting by sum is a topological order and no cycle can exist (boxes with equal sums never nest either way).

**DP.** In topological order, every possible predecessor $i$ of $j$ is processed before $j$, so $len[j] = 1 + \max\{len[i] : B_i \sqsubset B_j\}$ (or 1) is computed from final values — the standard longest-path recurrence on a DAG. Any chain is a path in the DAG and vice versa (transitivity even lets you skip boxes), so the longest path is the longest chain.

## Worked example
Seven boxes; sorted dimensions and sums:

| box | dims | sorted | sum |
|---|---|---|---|
| P | (5,2,3) | (2,3,5) | 10 |
| U | (1,1,9) | (1,1,9) | 11 |
| Q | (4,6,3) | (3,4,6) | 13 |
| R | (7,4,5) | (4,5,7) | 16 |
| S | (2,9,8) | (2,8,9) | 19 |
| T | (6,8,5) | (5,6,8) | 19 |
| W | (9,10,7) | (7,9,10) | 26 |

DAG edges (sorted test): P→Q, P→R, P→T, P→W, Q→R, Q→T, Q→W, R→T, R→W, S→W, T→W, U→W. (U does not fit in Q because $9 \ge 6$; S does not fit in T because $8 \ge 6$.)

DP in sum order: `len[P]=1, len[U]=1, len[Q]=2 (pred P), len[R]=3 (Q), len[S]=1, len[T]=4 (R), len[W]=5 (T)`.

Longest chain: **P ⊂ Q ⊂ R ⊂ T ⊂ W**, length 5. Check one link by hand: R = (7,4,5) inside T = (6,8,5)? Sorted (4,5,7) vs (5,6,8): $4<5, 5<6, 7<8$ ✓ — rotate R so its 7-side lies along T's 8-side.

## Complexity
`O(n²·d + n·d lg d)` time for the chain, `O(n·d)` space.

**Derivation.** Sorting each box: $n \cdot O(d \lg d)$. Sorting by sum: $O(n \lg n)$. The double loop makes $\binom{n}{2}$ tests of $O(d)$ each: $O(n^2 d)$. Space: the sorted boxes $O(nd)$ plus $O(n)$ for `len`/`pred` — the DAG need not be stored, since edges are tested on the fly.

## When to use it
Stacking/packing problems (Russian-doll envelopes in 2-D), pairwise-dominance orders (Pareto dominance chains), and as a standard example of reducing a combinatorial question to a longest path in a DAG.

**Variants (companion material).**
* *No rotation allowed:* skip the per-box sort; the test is coordinate-wise. Acyclicity and the DP are unchanged.
* *2-D in $O(n \lg n)$:* sort boxes by first side ascending, ties by second side **descending**, then take a strictly increasing LIS of the second sides with patience sorting. The descending tie order stops two boxes with the same first side from both being chosen.
* *Non-strict fit ($\le$):* equal boxes would nest in each other and create cycles; merge duplicates or use strict order.

## Exam traps
* Comparing the boxes only in their given orientation: (5,1) does not fit in (2,6) as given ($5 \ge 2$), but rotated to (1,5) it does ($1 < 2$, $5 < 6$). Always sort *both* boxes.
* Claiming the nesting graph is acyclic "because nesting is a partial order" without proof — acyclicity needs strictness; the sum argument gives it in one line.
* Running longest path on a general graph (NP-hard); here it is easy *only* because the graph is a DAG.
* Forgetting the $O(nd \lg d)$ preprocessing in the running time, or counting $O(n^2 d \lg d)$ by re-sorting inside every test.

## Practice problems
1. Does (3,3) nest in (2,4)? Does (2,3,9) nest in (3,9,4)?
   **Solution.** (3,3) vs (2,4): $3 \ge 2$, no. (2,3,9) vs sorted (3,4,9): $2<3$, $3<4$, but $9 \ge 9$, no — equality fails strictness.
2. Show that the longest chain can be found by running a *shortest*-path algorithm.
   **Solution.** Give every DAG edge weight $-1$ and add a super-source with weight-0 edges to all boxes. A shortest path from the super-source has weight $-k$ exactly when the longest chain has $k$ boxes. Since the graph is a DAG there are no negative cycles, and [DAG shortest paths](#/dag_shortest_paths) solves it in $O(V + E) = O(n^2)$ after the $O(n^2 d)$ edge construction.
3. Find the longest chain of the 2-D boxes (5,4), (6,4), (6,7), (2,3), (1,1), (7,8) with the $O(n \lg n)$ method.
   **Solution.** Sort each: (4,5), (4,6), (6,7), (2,3), (1,1), (7,8). Order by first ascending, second descending: (1,1), (2,3), (4,6), (4,5), (6,7), (7,8). LIS of second sides 1, 3, 6, 5, 7, 8 with patience piles: [1] → [1,3] → [1,3,6] → [1,3,5] → [1,3,5,7] → [1,3,5,7,8]. Length 5, e.g. (1,1) ⊂ (2,3) ⊂ (5,4) ⊂ (6,7) ⊂ (7,8). The $O(n^2 d)$ DP gives the same length.
4. Count the number of *different* longest chains in the worked example.
   **Solution.** Add `cnt[j]` = number of longest chains ending at $j$: `cnt[j]` = sum of `cnt[i]` over predecessors with `len[i] = len[j] − 1` (1 if none). P:1, U:1, Q:1, R:1, S:1, T:1 (only R has len 3), W: predecessors with len 4 are only T, so cnt 1. Exactly one longest chain.
5. Prove that in any set of $n$ boxes either some chain has at least $\lceil\sqrt n\,\rceil$ boxes or some set of $\lceil\sqrt n\,\rceil$ boxes is pairwise non-nesting.
   **Solution.** Put each box $j$ at level $len[j]$. Boxes on the same level are pairwise non-nesting: if $B_i \sqsubset B_j$ then $len[j] \ge len[i] + 1$. If the longest chain has $k < \sqrt n$ boxes, there are $k$ levels holding $n$ boxes, so some level holds at least $n/k > \sqrt n$ boxes (this is Mirsky's theorem in disguise).

## In this implementation
`nests` is validated against trying **all** dimension permutations on 500 random pairs; the chain length is compared with exhaustive search over all subsets of up to 8 boxes.

`longest_nesting_chain` sorts each box once, orders boxes by dimension sum (the topological order used above) and returns the indices of one longest chain, innermost first.
