# d-ary Heap

## What it is
Problem 6-2 generalises the binary heap to a tree in which every internal node has `d` children. The array layout is the same idea: the children of index `i` are `d·i+1, …, d·i+d` and the parent is `⌊(i−1)/d⌋` (0-based).

**Definition.** A $d$-ary max-heap ($d \ge 2$) is a nearly complete $d$-ary tree (every level full except possibly the last, filled from the left) stored level by level in an array, with $A[\text{parent}(i)] \ge A[i]$ for all $i > 0$. With $d = 2$ it is the ordinary [binary heap](#/heapsort).

**Why the index formulas hold.** In level order, before the first child of node $i$ come the root plus the $d$ children of each of the nodes $0, \dots, i-1$: that is $1 + d\,i$ positions, so the first child of $i$ is at index $d i + 1$ and the last at $d i + d$. Inverting, node $j > 0$ has parent $\lfloor (j-1)/d \rfloor$. (1-based version: children $d(i-1)+2, \dots, d i + 1$, parent $\lfloor (i-2)/d \rfloor + 1$; for $d = 2$ these reduce to $2i, 2i+1$ and $\lfloor i/2 \rfloor$.)

## How it works
Larger `d` makes the tree **shallower** — height `Θ(log_d n)` — but each sift-down must examine `d` children.

```mermaid
flowchart TB
  r["root"] --> c1["child 1"]
  r --> c2["child 2"]
  r --> c3["child 3"]
  c1 --> g1["…"]
  c1 --> g2["…"]
  c1 --> g3["…"]
```

```text
D-HEAPIFY(A, i)                           // sift down
  largest = i
  for c = d*i+1 to min(d*i+d, size-1):    // up to d children
      if A[c] > A[largest]: largest = c
  if largest != i: swap A[i], A[largest] ; D-HEAPIFY(A, largest)

D-EXTRACT-MAX(A)
  max = A[0] ; A[0] = A[size-1] ; size = size-1 ; D-HEAPIFY(A, 0) ; return max

D-INCREASE-KEY(A, i, key)                 // requires key >= A[i]
  A[i] = key
  while i > 0 and A[(i-1) div d] < A[i]:  // sift up: one comparison per level
      swap A[i], A[(i-1) div d] ; i = (i-1) div d

D-INSERT(A, key)
  size = size+1 ; A[size-1] = -infinity ; D-INCREASE-KEY(A, size-1, key)
```

**Height.** A $d$-ary heap of height $h$ holds more than $1 + d + \dots + d^{h-1} = (d^h - 1)/(d-1)$ nodes and at most $(d^{h+1}-1)/(d-1)$. Solving $\frac{d^h-1}{d-1} < n \le \frac{d^{h+1}-1}{d-1}$ for $h$ gives
$$h = \left\lceil \log_d\big(n(d-1)+1\big) \right\rceil - 1 = \Theta(\log_d n) = \Theta\!\left(\frac{\lg n}{\lg d}\right).$$
E.g. $n = 10^6$: height 19 for $d=2$, 13 for $d=3$, 10 for $d=4$, 7 for $d=8$.

## Worked example
3-ary max-heap (children of 0: 1,2,3; of 1: 4,5,6; of 2: 7,8,9). Insert 4, 9, 2, 7, 11, 5, 8, 10:

```text
insert 4  -> [4]
insert 9  -> idx1, parent 0 (4) smaller: swap      -> [9,4]
insert 2  -> idx2, parent 9: stay                  -> [9,4,2]
insert 7  -> idx3, parent 9: stay                  -> [9,4,2,7]
insert 11 -> idx4, parent 1 (4): swap; parent 0 (9): swap
                                                    -> [11,9,2,7,4]
insert 5  -> idx5, parent 1 (9): stay              -> [11,9,2,7,4,5]
insert 8  -> idx6, parent 1 (9): stay              -> [11,9,2,7,4,5,8]
insert 10 -> idx7, parent 2 (2): swap; parent 0 (11): stay
                                                    -> [11,9,10,7,4,5,8,2]
EXTRACT-MAX: return 11; move 2 to root -> [2,9,10,7,4,5,8]
   children of 0 are 9,10,7 (3 comparisons) -> swap with 10
   index 2 has no children (7 > size-1)            -> [10,9,2,7,4,5,8]
INCREASE-KEY(6, 12): 12 > parent 1 (9): swap; 12 > parent 0 (10): swap
                                                    -> [12,10,2,7,4,5,9]
```
All states were reproduced with the repo's `DaryHeap`.

## Correctness
Identical to the binary case: sift-up maintains "heap except possibly $A[i] > A[\text{parent}(i)]$", sift-down needs "all $d$ child subtrees are heaps" and picks the **largest** of up to $d+1$ values, so the new parent dominates every child subtree. See [heapsort](#/heapsort) and [priority queue](#/heap_priority_queue) for the full invariants.

## Complexity
| Operation | Time |
|---|---|
| INSERT, INCREASE-KEY | Θ(log_d n) |
| EXTRACT-MAX | Θ(d · log_d n) |

Choosing `d ≈ m/n` (edges/vertices) makes [Dijkstra](#/dijkstra)/[Prim](#/mst_prim) run in `O(m log_{m/n} n)`, matching Fibonacci heaps asymptotically for dense graphs.

- Sift-up does one comparison per level: $\Theta(\log_d n)$ worst case.
- Sift-down does about $d$ comparisons per level (find the largest of $d$ children, compare with the node): $\Theta(d \log_d n) = \Theta\!\left(\frac{d}{\lg d}\lg n\right)$. As a function of $d$, $d/\ln d$ is minimised at $d = e$; among integers $d = 3$ is best (2 and 4 tie), so pure extract-heavy workloads gain little from large $d$.
- Building bottom-up is still Θ(n) for fixed $d$.
- **Dijkstra trade-off:** $V$ EXTRACT-MINs and up to $E$ DECREASE-KEYs cost $O\big((V d + E)\log_d V\big)$. With $d = \max(2, \lceil E/V \rceil)$ the $Vd$ term is $O(E)$, giving $O(E \log_{E/V} V)$. If $E = V^{1+\varepsilon}$ this is $O(E/\varepsilon) = O(E)$ — the same as a Fibonacci heap's $O(E + V\lg V)$ on such graphs.
- Space: Θ(n), O(1) extra.

## When to use it
When decrease-key/insert dominates extract-min (graph algorithms on dense graphs), or when a wider fan-out improves cache behaviour (4-ary heaps are common in practice).

## In this implementation
`DaryHeap` supports `insert`, `extract_max`, `increase_key` and reports its `height`, which the tests compare with the closed form `⌈log_d(n(d−1)+1)⌉ − 1`. The Python mirror's `height` counts levels by accumulating capacities $1 + d + d^2 + \dots$ until they reach $n$ (no floating point), `extract_max` returns `None` when empty, and `increase_key` asserts that the new key is not smaller.

## Exam traps
- Parent is $\lfloor (i-1)/d \rfloor$ in 0-based indexing; mixing the 0-based child formula with a 1-based parent formula is the classic bug.
- EXTRACT-MAX is **not** Θ(log_d n): each level costs Θ(d), so a huge $d$ makes extraction slower (at $d = n$ it is Θ(n)).
- INSERT gets *faster* with larger $d$; that is the point of the Dijkstra choice $d \approx E/V$.
- $\log_d n = \lg n / \lg d$: for constant $d$ all heights are Θ(lg n); the difference is a constant factor.

## Practice problems
1. In a 0-based 4-ary heap, give the parent and children of index 10.

   **Solution.** Parent $\lfloor 9/4 \rfloor = 2$; children $4\cdot 10 + 1, \dots, 4\cdot10+4 = 41, 42, 43, 44$. Check: 41's parent is $\lfloor 40/4\rfloor = 10$.

2. What is the height of a 5-ary heap with 1000 nodes?

   **Solution.** $\lceil \log_5(1000 \cdot 4 + 1)\rceil - 1 = \lceil \log_5 4001 \rceil - 1 = \lceil 5.15 \rceil - 1 = 5$. Check by capacities: height 4 holds at most $(5^5-1)/4 = 781 < 1000$ nodes, height 5 at most $3906 \ge 1000$.

3. A graph has $V = 10^4$ vertices and $E = 10^6$ edges. Compare the Dijkstra heap cost with $d = 2$ and $d = E/V = 100$ (count "heap steps" as (#operations) × (levels) × (comparisons per level)).

   **Solution.** $d=2$: $\lg 10^4 \approx 13.3$ levels; about $(2V + E) \cdot 13.3 \approx 1.02\times10^6 \cdot 13.3 \approx 1.36\times 10^7$. $d=100$: $\log_{100} 10^4 = 2$ levels; $(100 V + E)\cdot 2 = (10^6 + 10^6)\cdot 2 = 4 \times 10^6$. About 3.4× fewer steps.

4. Show that $d$-ary heapsort uses $\Theta(n \cdot \frac{d}{\lg d} \lg n)$ comparisons in the worst case and find the best integer $d$.

   **Solution.** The build is Θ(n) for fixed $d$; each of the $n-1$ extractions sifts down up to $\log_d n$ levels at about $d$ comparisons per level, giving $n \cdot d \log_d n = n \frac{d}{\lg d}\lg n$. $d/\lg d$: $d=2 \to 2$, $d=3 \to 1.89$, $d=4 \to 2$, $d=5 \to 2.15$; so $d = 3$ minimises the constant.
