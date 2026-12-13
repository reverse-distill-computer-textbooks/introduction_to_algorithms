# Comparison Networks & the 0-1 Principle

## What it is
The first and second editions devoted a chapter to **sorting networks** — circuits built from **comparators**, each taking two wires and putting the minimum on the upper wire and the maximum on the lower. Unlike a comparison *algorithm*, the sequence of comparisons is fixed in advance and independent of the data, so comparators on disjoint wires can run in parallel (a natural fit for hardware). The 3rd edition removed the chapter.

**Definitions.**
- A **comparator** on wires $i < j$ takes inputs $x$ (wire $i$) and $y$ (wire $j$) and outputs $x' = \min(x, y)$ on wire $i$ and $y' = \max(x, y)$ on wire $j$, in constant time.
- A **comparison network** on $n$ wires is an acyclic arrangement of comparators; here simply a fixed list of pairs $(i, j)$ applied in order. Each wire carries one value at a time; values enter on the left, leave on the right.
- A **sorting network** is a comparison network whose output is sorted (wire 0 smallest) for *every* input.
- **Depth:** an input wire has depth 0; a comparator whose inputs have depths $d_x, d_y$ produces outputs of depth $\max(d_x, d_y) + 1$; the network's depth is the largest output depth. With unlimited parallel hardware, depth is the running time.

## How it works
* **Size** = number of comparators; **depth** = number of parallel steps (longest path).
* **Zero-one principle:** a comparison network that sorts all `2ⁿ` sequences of 0s and 1s sorts every input. This reduces correctness proofs (and brute-force verification) from infinitely many inputs to `2ⁿ`.

```mermaid
flowchart LR
  w0["wire 0"] --> c1(("cmp 0-1")) --> c2(("cmp 1-2")) --> o0["wire 0"]
  w1["wire 1"] --> c1
  w2["wire 2"] --> c2
  c1 --> c3(("cmp 0-1"))
  c2 --> c3 --> o1["wire 1"]
```

Two simple sorting networks are included: **insertion sort** (size n(n−1)/2, depth 2n−3) and **odd-even transposition** (depth n). Both have poor depth compared with [bitonic](#/bitonic_sorter) and [odd-even merge](#/odd_even_merge_sort) networks, which achieve O(lg² n).

```text
APPLY(network, a)                 // sequential simulation
  for (i, j) in network:          // i < j
      if a[i] > a[j]: swap a[i], a[j]

DEPTH(network, n)
  t[0..n-1] = 0
  for (i, j) in network:
      d = max(t[i], t[j]) + 1 ; t[i] = d ; t[j] = d
  return max(t)
```

## Worked example
A 4-wire sorting network with 5 comparators: $(0,1), (2,3)$ in parallel, then $(0,2), (1,3)$ in parallel, then $(1,2)$. Depth 3.

```text
input           [9, 4, 7, 1]
(0,1) (2,3)  -> [4, 9, 1, 7]     sort each pair
(0,2) (1,3)  -> [1, 7, 4, 9]     wire 0 now holds the minimum, wire 3 the maximum
(1,2)        -> [1, 4, 7, 9]     fix the middle
```
Why it always sorts (0-1 argument): after step 2 the overall minimum is on wire 0 and maximum on wire 3 (each was the smaller/larger of a pair, then of the two pair-minima/maxima); step 3 orders the remaining two. The repo's exhaustive `is_sorting_network` confirms it on all 16 binary inputs.

**A network that fails.** On 4 wires take $(0,1), (2,3), (1,2), (0,1), (2,3)$ (depth 3). Running all 16 binary inputs finds exactly one failure: $1100 \to 0101$. So it is not a sorting network — and the 0-1 principle tells us we only had to look at binary inputs to find out.

## Correctness of the 0-1 principle
**Lemma (monotone functions commute with networks).** If a network maps $a = \langle a_1,\dots,a_n\rangle$ to $b$, then for every monotonically increasing $f$ it maps $f(a) = \langle f(a_1),\dots,f(a_n)\rangle$ to $f(b)$.
*Proof.* For one comparator, $\min(f(x), f(y)) = f(\min(x,y))$ and $\max(f(x), f(y)) = f(\max(x,y))$ because $f$ preserves order. By induction over the comparators in order (or over depth), every wire carries $f(\text{its old value})$.

**Theorem.** If a network sorts all $2^n$ binary inputs, it sorts every input.
*Proof (contrapositive).* Suppose it fails on $a$: the output $b$ has positions $i < j$ with $b_i > b_j$. Define $f(x) = 0$ if $x < b_i$ and $f(x) = 1$ if $x \ge b_i$ — monotone. By the lemma the network maps the binary input $f(a)$ to $f(b)$, which has $f(b_i) = 1$ before $f(b_j) = 0$: unsorted. So some binary input fails.

The same principle applies to merging networks (check only sorted binary halves) and to columnsort's proof ([columnsort](#/columnsort)).

## Complexity
Verification by the 0-1 principle: O(2ⁿ · size). The network itself runs in `depth` parallel steps.

| Network | Size | Depth |
|---|---|---|
| insertion (`insertion_network`) | $n(n-1)/2$ | $2n - 3$ |
| odd-even transposition | $n(n-1)/2$ | $n$ (for $n \ge 3$) |
| [bitonic sorter](#/bitonic_sorter) | $\frac n4 \lg n(\lg n+1)$ | $\frac12 \lg n(\lg n + 1)$ |
| [odd-even merge sort](#/odd_even_merge_sort) | $\Theta(n\lg^2 n)$ | $\frac12 \lg n(\lg n + 1)$ |
| AKS (theoretical) | $O(n \lg n)$ | $O(\lg n)$ |

Lower bounds: a sorting network is a (non-adaptive) comparison sort, so its size is $\Omega(n \lg n)$ by the [decision-tree bound](#/decision_tree_lower_bound); its depth is $\Omega(\lg n)$ because each comparator at most doubles the number of inputs an output can depend on, and the minimum output depends on all $n$ inputs. Measured values for $n = 2..8$ (insertion sizes 1, 3, 6, 10, 15, 21, 28 and depths 1, 3, 5, 7, 9, 11, 13) agree with the table.

**Why depth $2n-3$ for insertion:** the comparators of "insert element $i$" run down from wire $i-1$ to wire 0; the insertion of element $i+1$ can start one step after element $i$'s insertion has moved past the top wires, so the insertions overlap like a pipeline. The last comparator of the last insertion (element $n-1$, $n-1$ comparators) starts at time $n-2$, giving $(n-2) + (n-1) = 2n-3$.

## When to use it
Hardware sorters (FPGA/ASIC), GPU kernels and SIMD register sorting, where data-independent control flow avoids branches. Ties in nicely with RTL design: each comparator is a magnitude comparator plus two muxes.

## In this implementation
`Network` stores comparators `(i, j)` with the minimum on `i`; `is_sorting_network` implements the 0-1 principle exhaustively (≤ 22 wires). In the Python mirror `depth()` uses the per-wire time array of the pseudocode above, `insertion_network(n)` adds, for each $i$, comparators $(i-1,i), (i-2,i-1), \dots, (0,1)$, and `odd_even_transposition(n)` adds $n$ rounds that alternate between even and odd adjacent pairs.

## Exam traps
- Depth is **not** size: comparators on disjoint wires in the same step count once.
- The 0-1 principle is about *networks* (fixed comparators). It does not hold for arbitrary adaptive algorithms.
- Checking only the $n!$ permutations is also complete but much larger than $2^n$ for $n \ge 4$; checking only a few random inputs proves nothing.
- In the proof, the threshold function must be **monotone increasing**; using $f(x) = [x = b_i]$ breaks the lemma.
- Comparator direction matters: the convention here puts the minimum on the lower-numbered wire.

## Practice problems
1. Compute the depth and size of the 5-comparator network $(0,1),(2,3),(0,2),(1,3),(1,2)$ using the depth rule, and argue it is optimal in depth for 4 wires.

   **Solution.** $(0,1),(2,3)$: depth 1 on all wires. $(0,2),(1,3)$: depth 2. $(1,2)$: depth 3. Size 5. The general bound only gives depth ≥ $\lg 4 = 2$. To rule out depth 2, note that two layers of disjoint comparators let the minimum and the maximum each depend on all four inputs only if layer 2 compares the two layer-1 winners and the two layer-1 losers — and then nothing compares the middle two wires (e.g. $0110$ fails for the pairing above). A brute-force check over all two-layer networks confirms none sorts, so depth 3 is optimal.

2. Does $(0,1),(1,2)$ sort 3 wires? Does $(0,1),(1,2),(0,1)$?

   **Solution.** The first fails on $110$: $(0,1)$ leaves $110$, $(1,2)$ gives $101$. Adding $(0,1)$ fixes it: the first two comparators bubble the maximum to wire 2, and the last orders wires 0, 1. All 8 binary inputs check out, so the second is a sorting network (depth 3).

3. How many binary inputs does the 0-1 principle require you to test for $n = 10$, compared with permutations?

   **Solution.** $2^{10} = 1024$ (of which 11 are already sorted and can be skipped), versus $10! = 3\,628\,800$ permutations.

4. A network on 4 wires is $(0,1),(2,3),(1,2),(0,1),(2,3)$. Find a binary input it fails on, and a non-binary input it fails on.

   **Solution.** $1100$: $(0,1)$ and $(2,3)$ change nothing, $(1,2)$ gives $1010$, then $(0,1)$ → $0110$, $(2,3)$ → $0101$. Not sorted. Applying the idea in the proof, a failing integer input with the same pattern is $[3, 4, 1, 2]$: $(1,2)$ → $[3,1,4,2]$, $(0,1)$ → $[1,3,4,2]$, $(2,3)$ → $[1,3,2,4]$.

5. Prove $\max(f(x), f(y)) = f(\max(x, y))$ for monotone increasing $f$.

   **Solution.** If $x \le y$ then $f(x) \le f(y)$, so the left side is $f(y)$ and the right side is $f(\max(x,y)) = f(y)$. The case $x > y$ is symmetric.
