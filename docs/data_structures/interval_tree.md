# Interval Trees

## What it is
An **interval tree** stores closed intervals `[low, high]` and quickly answers "does any stored interval overlap the query interval `i`?" It is the second augmentation example of Chapter 14 (after [order-statistic trees](#/order_statistic_tree)).

**Interval trichotomy.** For closed intervals $i = [i.\text{low}, i.\text{high}]$ and $i'$, exactly one holds: (a) they **overlap** ($i.\text{low} \le i'.\text{high}$ and $i'.\text{low} \le i.\text{high}$); (b) $i$ is entirely to the left ($i.\text{high} < i'.\text{low}$); (c) $i$ is entirely to the right ($i'.\text{high} < i.\text{low}$). The tree supports INTERVAL-INSERT, INTERVAL-DELETE and INTERVAL-SEARCH (return *some* overlapping interval or NIL).

**Learning outcomes.**
- Apply the augmentation recipe: red-black tree keyed by low endpoint plus a `max` field.
- Maintain `max` through insertion, deletion and rotations in $O(\lg n)$.
- Run INTERVAL-SEARCH by hand and prove it never misses an overlap.
- Extend the idea to listing all overlaps and to exact-match search.

## How it works
Use a [red-black tree](#/red_black_tree) keyed by the **low** endpoint, and let each node store `x.max`, the largest high endpoint in its subtree: `x.max = max(x.high, x.left.max, x.right.max)`.

`INTERVAL-SEARCH(T, i)`:
```
x = root
while x ≠ nil and i does not overlap x.int:
    if x.left ≠ nil and x.left.max ≥ i.low: x = x.left
    else: x = x.right
```
**Why it is correct:** if the search goes left, either the left subtree contains an overlapping interval, or none does — and then the right subtree contains none either (see the proof below). If it goes right, `x.left.max < i.low`, so nothing on the left can overlap.

```mermaid
flowchart TB
  r["[16,21] max 30"] --> a["[8,9] max 23"]
  r --> b["[25,30] max 30"]
  a --> a1["[5,8] max 10"]
  a --> a2["[15,23] max 23"]
  query["query [22,25] → root [16,21] overlaps? no → left.max = 23 ≥ 22 → go left → [8,9] no → left.max = 10 < 22 → go right → [15,23] overlaps ✓"]
```
(An excerpt of a larger tree; nodes below `[5,8]` are not drawn.)

### Maintaining `max`
`x.max` depends only on `x.high` and the children's `max`, so it can be kept up to date in $O(\lg n)$ per update:
- **Insert:** while descending, set `x.max = max(x.max, new.high)` on every node passed; the new leaf gets `max = high`.
- **Delete:** recompute `max` bottom-up along the path from the spliced-out position to the root.
- **Rotation:** after LEFT-ROTATE($x$) with $y = x.\text{right}$, node $y$ now heads exactly the subtree $x$ used to head, so `y.max = old x.max`; then recompute `x.max` from its new children. Two $O(1)$ updates per rotation; red-black fix-up does at most 3 rotations.

### Correctness proof of INTERVAL-SEARCH
*Invariant:* if the tree contains an interval overlapping $i$, then the subtree rooted at $x$ contains one. It holds initially ($x$ = root). Consider one iteration where $x.\text{int}$ does not overlap $i$:
- **Go right** (left is nil or $x.\text{left.max} < i.\text{low}$): every interval $i'$ in the left subtree has $i'.\text{high} \le x.\text{left.max} < i.\text{low}$, so none overlaps; any overlap must be in the right subtree.
- **Go left** ($x.\text{left.max} \ge i.\text{low}$): suppose the left subtree has no overlap. Let $i'$ be the interval in it with $i'.\text{high} = x.\text{left.max} \ge i.\text{low}$. Since $i'$ does not overlap $i$, by trichotomy $i.\text{high} < i'.\text{low}$. Every interval $i''$ in the right subtree has $i''.\text{low} \ge x.\text{low} \ge i'.\text{low} > i.\text{high}$ (BST order on low endpoints), so none overlaps $i$ either. Thus if an overlap exists anywhere below $x$, one exists in the left subtree.

The loop ends either at an overlapping interval or at NIL; by the invariant, NIL means no overlap exists.

## Worked example
Intervals inserted in the order [10,14], [3,7], [17,25], [1,2], [6,12], [15,16], [20,22], [24,30], [5,9] give this red-black tree (R/B = colour; built and checked with the repository code):
```text
[10,14] max 30 B
├── [3,7] max 12 R
│   ├── [1,2] max 2 B
│   └── [6,12] max 12 B
│       └── (left) [5,9] max 9 R
└── [17,25] max 30 R
    ├── [15,16] max 16 B
    └── [20,22] max 30 B
        └── (right) [24,30] max 30 R
```
Checks of `max`: `[6,12]` has max(12, 9) = 12; `[3,7]` has max(7, 2, 12) = 12; the root has max(14, 12, 30) = 30.

| query | path | result |
|---|---|---|
| [8,8] | [10,14] no; left.max 12 ≥ 8 → [3,7] no; left.max 2 < 8 → [6,12] | **[6,12]** |
| [26,27] | [10,14] no; 12 < 26 → [17,25] no; 16 < 26 → [20,22] no; no left → [24,30] | **[24,30]** |
| [0,0] | [10,14] no; 12 ≥ 0 → [3,7] no; 2 ≥ 0 → [1,2] no; children nil | **NIL** |
| [31,40] | right, right, right down to [24,30], all fail | **NIL** |

The [0,0] query shows the "go left" argument at work: once we go left from [10,14] and find nothing, the right subtree cannot help because all its lows exceed 10 > 0. Note that [8,8] overlaps *two* intervals, [5,9] and [6,12]; INTERVAL-SEARCH returns just one.

**Listing all overlaps.** Recurse into the left child if `left.max ≥ i.low`, report $x$ if it overlaps, and recurse into the right child if `x.low ≤ i.high`. For [8,8] this reports [5,9] and [6,12].

## Complexity
Insert, delete, single search: O(lg n). Listing all `k` overlapping intervals: O(min(n, k lg n)).

- INTERVAL-SEARCH follows one root-to-leaf path: $O(h) = O(\lg n)$.
- The recursive "report all" visits a node only if its subtree may contain an answer; a simple bound is $O(k \lg n)$ for $k$ answers (each answer costs at most one path), and never more than $O(n)$. (Repeatedly searching and deleting found intervals achieves the same bound.)
- Space: $\Theta(n)$, one extra field per node.

## When to use it
Calendar conflict detection, genomics (overlapping features), computational geometry (windowing queries), and scheduling.

Related: the [point of maximum overlap](#/augmentation_problems) uses a different augmentation (prefix sums) on endpoints; [segment intersection](#/segment_intersection) sweeps also keep ordered sets; for static sets of intervals a sorted array of endpoints often suffices.

## In this implementation
`IntervalTree` wraps the augmented `RedBlackTree` (key = low, aux = high). The tests compare against a brute-force scan after each random insert/delete and re-validate the red-black and `max` invariants.

Deletion takes the exact interval `(lo, hi)` to remove; the Python mirror's `search_all` is the recursive listing described above.

## Exam traps
- **Key = low endpoint**, but `max` is over high endpoints of the *subtree*, not just the children's own intervals.
- **Going left needs `x.left.max ≥ i.low`**, not `≥ i.high`; comparing with the wrong endpoint breaks correctness.
- **"Go left" can lead to NIL even if the right subtree looked promising** — the proof shows this is still correct.
- **Closed vs. half-open intervals** change `≤` into `<` in the overlap test.
- **INTERVAL-SEARCH finds one overlap**, not the first by low endpoint or all of them.
- **Rotations must update two nodes' `max`**, in the right order (lower node first).

## Practice problems
1. In the worked-example tree, run INTERVAL-SEARCH for [13,16] and give the path.

   **Solution.** [10,14] overlaps [13,16] (10 ≤ 16 and 13 ≤ 14) — found at the root immediately.

2. Insert [11,35] into the worked-example tree (ignore rebalancing). Which `max` fields change?

   **Solution.** Low 11 > 10 → right to [17,25]; 11 < 17 → left to [15,16]; 11 < 15 → becomes the left child of [15,16]. Update on the way: root max = max(30, 35) = 35, [17,25] max = 35, [15,16] max = 35, new node max = 35.

3. Modify INTERVAL-SEARCH to return an interval *exactly equal* to $i$ in $O(\lg n)$.

   **Solution.** Search by low endpoint as in a BST; at nodes whose low equals $i.\text{low}$, check the high endpoint. To handle duplicate lows in $O(\lg n)$, order nodes by (low, high) lexicographically — then the exact interval is found by an ordinary BST search on the pair.

4. Show that after LEFT-ROTATE($x$) setting `y.max = x.max` (old value) is correct.

   **Solution.** Before the rotation $x$'s subtree contains $x$, $y$ and subtrees $\alpha, \beta, \gamma$; after it $y$'s subtree contains exactly the same intervals. The maximum high endpoint over the same set is unchanged, so `y.max` equals the old `x.max`; only `x.max` (now over $x, \alpha, \beta$) must be recomputed.

5. Explain why INTERVAL-SEARCH cannot simply go right whenever $i.\text{low} > x.\text{low}$, like a normal BST search.

   **Solution.** An interval in the left subtree can start before $x$ but extend far right and overlap $i$ (e.g. [1,100] to the left of [10,14] and query [50,60]). Low endpoints alone do not tell whether the left side contains an overlap; the `max` field does.
