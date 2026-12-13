# Comparison-Sort Lower Bound

## What it is
[Merge sort](#/merge_sort) and [heapsort](#/heapsort) sort in `O(n lg n)` comparisons. Section 8.1 proves this is **optimal** for any algorithm that sorts by comparing elements: every such algorithm needs `Ω(n lg n)` comparisons in the worst case (and on average).

**The model.** A **comparison sort** gains information about the input only by comparing pairs of elements ($a_i < a_j$, $a_i \le a_j$, …). It may do any amount of other bookkeeping, but it may not look at the bits of a key, use a key as an array index, or do arithmetic on keys. Insertion sort, merge sort, heapsort and quicksort are comparison sorts; counting, radix and bucket sort are not. Without loss of generality assume the $n$ inputs are distinct, so every comparison has two outcomes and all comparisons can be taken to be $a_i \le a_j$.

## How it works
Model any comparison sort as a **decision tree**: each internal node is a comparison `aᵢ : aⱼ`, each leaf a permutation of the input that the algorithm outputs. The tree must have **at least `n!` leaves** — one per possible ordering — because otherwise two different inputs would reach the same leaf and be given the same (incorrect for one of them) output. A binary tree of height `h` has at most `2^h` leaves, so

`2^h ≥ n!  ⇒  h ≥ lg(n!) = Θ(n lg n)` (Stirling: `lg n! = n lg n − n lg e + O(lg n)`).

The *average* depth of a leaf is also `≥ lg n!` (a balanced tree minimises it). The bound explains why [counting](#/counting_sort), [radix](#/radix_sort) and [bucket sort](#/bucket_sort) can be faster: they do not compare elements.

```mermaid
flowchart TB
  r["a1 : a2"] -->|"≤"| a["a2 : a3"]
  r -->|">"| b["a1 : a3"]
  a --> l1["⟨1,2,3⟩"]
  a --> l2["…"]
  b --> l3["…"]
  b --> l4["⟨2,1,3⟩ …  (n! leaves in total)"]
```

**Key facts in the proof.**
1. For a fixed algorithm and a fixed $n$, the sequence of comparisons it makes depends only on the outcomes of earlier comparisons, so its behaviour on all inputs of size $n$ is a binary tree. An execution on a particular input is a root-to-leaf path; the number of comparisons made is the path length.
2. **Reachability:** a correct algorithm must, for each of the $n!$ orderings of distinct keys, end at a leaf that outputs that ordering's sorting permutation. Distinct orderings need distinct permutations, so there are at least $n!$ reachable leaves.
3. **Counting:** a binary tree of height $h$ has at most $2^h$ leaves (induction: each level at most doubles).
4. Therefore the worst case $h$ satisfies $h \ge \lg(n!)$.

**Why $\lg(n!) = \Omega(n \lg n)$ without Stirling:** the largest $n/2$ factors of $n!$ are each at least $n/2$, so $n! \ge (n/2)^{n/2}$ and
$$\lg(n!) \ge \frac n2 \lg \frac n2 = \frac n2 \lg n - \frac n2 = \Omega(n \lg n).$$
Upper bound: $n! \le n^n$ gives $\lg(n!) \le n\lg n$. Stirling's formula $n! = \sqrt{2\pi n}\,(n/e)^n(1 + \Theta(1/n))$ gives the precise $\lg(n!) = n\lg n - n\lg e + \tfrac12\lg(2\pi n) + o(1)$; for $n = 1000$ that is 8529.40, matching the exact value.

## Worked example
Insertion sort on three distinct elements $a_1, a_2, a_3$ has this complete decision tree:

```text
                         a1 : a2
              <= /                  \ >
           a2 : a3                  a1 : a3
       <= /      \ >            <= /      \ >
   <1,2,3>      a1 : a3      <2,1,3>     a2 : a3
            <= /      \ >            <= /      \ >
          <1,3,2>   <3,1,2>        <2,3,1>   <3,2,1>
```
Leaf $\langle 3,1,2\rangle$ means "output $a_3, a_1, a_2$". There are exactly $3! = 6$ reachable leaves, height 3 $= \lceil \lg 6 \rceil$ (optimal), and average depth $(2+3+3+2+3+3)/6 = 16/6 \approx 2.67$, above $\lg 6 \approx 2.585$. These match the repo's measurement for $n = 3$ (worst 3, average 2.67).

For $n = 4$: $\lceil \lg 24 \rceil = 5$, but insertion sort needs 6 comparisons in the worst case and heapsort 7, while merge sort achieves 5 (repo measurements over all 24 permutations).

## Correctness of the average-case bound
Let $D(T)$ be the sum of leaf depths (external path length) of a binary tree $T$ with $L$ leaves. Claim: $D(T) \ge L \lg L$. We may assume every internal node has two children (removing a one-child node only decreases depths). If the root's subtrees have $i$ and $L - i$ leaves then, by induction,
$$D(T) \ge i\lg i + (L-i)\lg(L-i) + L \ge 2\cdot\frac L2 \lg\frac L2 + L = L\lg L,$$
because $x \lg x$ is convex, so the sum is minimised at $i = L/2$. With $L \ge n!$ leaves and every input ordering equally likely, the average number of comparisons is $D(T)/n! \ge \lg(n!)$. The same argument applied to the tree of a *randomized* algorithm (fix the random bits, then average) shows that randomized comparison sorts also need $\Omega(n \lg n)$ expected comparisons.

## Complexity
Worst case `⌈lg n!⌉` comparisons: 0, 1, 3, 5, 7, 10, 13, 16 for `n = 1…8`.

Continuing: 19, 22, 26, 29 for $n = 9 \dots 12$. These are **lower bounds**; whether an algorithm meets them exactly is a different question (merge insertion, the Ford–Johnson algorithm, comes very close for small $n$). Asymptotically, merge sort's worst case $n\lceil\lg n\rceil - 2^{\lceil \lg n\rceil} + 1$ is within $O(n)$ of $\lg n!$.

## When to use it
It tells you when to stop optimising a comparison sort, and it is the template for other lower bounds (merging, selection, searching).
- **Searching** a sorted array with $\le$-comparisons has $n+1$ possible answers (insertion positions), so it needs $\lceil \lg(n+1) \rceil$ comparisons: binary search is optimal.
- **Merging** two sorted lists of length $n$ has $\binom{2n}{n}$ outcomes, giving about $2n - \tfrac12\lg n$ comparisons ([merging lower bound](#/merging_lower_bound) adds an adversary argument for exactly $2n-1$).
- **Priority queues:** if INSERT and EXTRACT-MIN were both $o(\lg n)$ you could sort in $o(n\lg n)$ — impossible, see [priority queue](#/heap_priority_queue).
- The counting argument (#outcomes ≤ $2^h$) is information-theoretic: each binary comparison yields at most one bit, and you need $\lg(\#\text{outcomes})$ bits.

## In this implementation
A `Counted` key increments a counter on every comparison, so the library's own insertion, merge, heap and quick sorts are measured over **all** `n!` permutations (n ≤ 7) and checked against `⌈lg n!⌉`; merge sort hits the bound exactly for `n = 4`. The Python demo prints, for $n = 2..7$, `lower_bound(n)` and the worst/average counts: e.g. for $n = 7$ the bound is 13 and the measured worst cases are 21 (insertion), 14 (merge), 22 (heapsort) and 21 (quicksort).

## Exam traps
- The bound counts **comparisons in the worst case** (or on average); it says nothing about algorithms that inspect key digits — so counting sort does not "violate" it.
- The tree needs at least $n!$ **reachable** leaves; unreachable leaves can exist and do not help.
- $\lg(n!)$ is $\Theta(n \lg n)$, not $\Theta(n)$ and not $\Theta(\lg n)$ — a common slip is to write $\lg(n!) \approx \lg n$.
- The argument assumes distinct keys. With many equal keys a comparison sort can be faster (e.g. sorting $n$ keys with only 2 distinct values takes $O(n)$ comparisons), because there are fewer distinct outcomes.
- "Ω(n lg n) on average" is a stronger statement than "in the worst case" and needs the external-path-length argument, not just the height bound.

## Practice problems
1. Can any comparison sort sort every 4-element input with at most 4 comparisons?

   **Solution.** No. Four comparisons distinguish at most $2^4 = 16$ leaves, but there are $4! = 24$ orderings. At least $\lceil \lg 24\rceil = 5$ comparisons are needed (and 5 suffice, e.g. merge sort).

2. Compute the lower bound for sorting 6 elements and check it against $\frac n2 \lg \frac n2$.

   **Solution.** $6! = 720$ and $2^9 = 512 < 720 \le 1024 = 2^{10}$, so $\lceil\lg 720\rceil = 10$. The elementary bound gives $3 \lg 3 \approx 4.75$ — valid but weak; it is meant for asymptotics, not exact counts.

3. Prove that determining where $x$ belongs in a sorted array of $n$ distinct keys (using only $\le$ comparisons between $x$ and array elements) needs at least $\lceil \lg(n+1)\rceil$ comparisons in the worst case.

   **Solution.** There are $n+1$ possible answers (before the first element, between consecutive elements, after the last), all achievable by some $x$. A decision tree solving the problem needs a leaf for each answer, so its height $h$ satisfies $2^h \ge n+1$. Binary search meets the bound.

4. Insertion sort's decision tree for $n = 3$ has height 3. What are the minimum and average depths of its leaves, and which inputs reach the shallowest leaves?

   **Solution.** Leaves $\langle1,2,3\rangle$ and $\langle2,1,3\rangle$ are at depth 2; the other four at depth 3 (see the tree). Average $16/6 \approx 2.67$. The depth-2 leaves are reached when $a_3$ is the largest, so inserting it costs one comparison.

5. Explain why a randomized algorithm (like randomized quicksort) cannot beat the bound in expectation.

   **Solution.** Fix the random bits $r$; the algorithm becomes a deterministic comparison sort with decision tree $T_r$, whose average depth over uniformly random inputs is ≥ $\lg(n!)$. Averaging over $r$ as well, the expected number of comparisons on a random input is ≥ $\lg(n!)$, so for some input the expectation over $r$ alone is also ≥ $\lg(n!)$.
