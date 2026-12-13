# Disjoint-Set Applications: Off-line Minimum, Depth, Tarjan's LCA

## What it is
Three problems at the end of the disjoint-set chapter show how union-find ([forests with rank and path compression](#/disjoint_set)) solves problems that look unrelated to equivalence classes. All run in nearly linear time `O(m α(n))`.

The common pattern is **off-line processing**: the whole input (operation sequence, forest updates or query list) is known before anything is answered, so we may process it in whatever order makes the sets only *grow*. Union-find is ideal for monotone growth: sets are merged, never split.

**Learning outcomes.** After this page you should be able to
* run OFF-LINE-MINIMUM, the depth forest and Tarjan's LCA by hand on a small input;
* state the invariant that makes each one correct;
* explain why each costs $O((n+m)\,\alpha(n))$ with union by rank and path compression.

## How it works
**Off-line minimum (Problem 21-1).** A sequence of `INSERT(i)` (each of `1…n` once) and `EXTRACT-MIN` operations is given in advance; output which key each extraction returns. Group the keys into sets `K_j` = keys inserted before the `j`-th extraction. Process `i = 1, 2, …, n`: find the set `K_j` holding `i`; if `j` is a real extraction, `i` is that extraction's answer — then merge `K_j` into the next surviving set `K_l` (`l > j`), since `i` is gone.

**Depth determination (Problem 21-2).** Maintain a forest with `FIND-DEPTH(v)` and `GRAFT(r, v)`. Store with every node an *offset* `d`, so that `depth(x)` is the sum of offsets on the path to the union-find root; grafting a whole tree shifts all its depths by `depth(v) + 1`, which is **one** offset update on the tree's representative, and path compression preserves partial sums (a *weighted union-find*).

**Tarjan's off-line LCA (Problem 21-3).** Do a [depth-first walk](#/depth_first_search) of the tree. When a vertex `u` finishes, `UNION` it into its parent's set and record the parent as the set's *ancestor*. For a query `(u, v)`, when the walk reaches `u` and `v` is already finished, `LCA(u,v)` = the `ancestor` stored for `v`'s set.

```mermaid
flowchart LR
  A["DFS visits u"] --> B["query (u,v), v finished?"]
  B -- yes --> C["LCA = ancestor[FIND(v)]"]
  A --> D["finish child c: UNION(u, c); ancestor[FIND(u)] = u"]
```

### Pseudocode

```text
OFFLINE-MIN(ops, n)                 // ops contains m EXTRACTs
  j = 1
  for each op in ops:
      if op = INSERT(i): put i in group K_j
      else j = j + 1                // groups K_1 .. K_{m+1}; K_{m+1} = trailing
  for i = 1 to n:
      j = label of FIND(i)
      if j ≤ m:
          answer[j] = i
          l = next live group after j
          UNION(K_j, K_l) and label the result l

GRAFT(r, v)                         // r: root of one tree, v: node of another
  s = FIND-DEPTH(v) + 1             // every node of r's tree moves down by s
  a = FIND(r);  b = FIND(v)
  if rank[a] ≤ rank[b]:  p[a] = b;  d[a] = d[a] + s − d[b]
  else:                  d[a] = d[a] + s;  p[b] = a;  d[b] = d[b] − d[a]

FIND-DEPTH(v): sum of d on the union-find path v → root (compressing it;
               each bypassed node's d absorbs the offsets it skips)

LCA(u)                              // call on the tree root; all nodes white
  MAKE-SET(u); ancestor[FIND(u)] = u
  for each child c of u:
      LCA(c); UNION(u, c); ancestor[FIND(u)] = u
  colour u black
  for each query (u, v) with v black: report ancestor[FIND(v)]
```

## Correctness
**Off-line minimum.** Invariant before iteration `i`: the live groups are the unanswered extractions plus the trailing group, and every key `≥ i` sits in the group of the first *unanswered* extraction after its insertion (or the trailing group). Key `i` is the smallest key not yet assigned, so the extraction `j` of its group returns it: every earlier extraction already took a smaller key, and extraction `j` can see `i`. Once `j` is answered it is dead, so its remaining keys become visible to the next live extraction `l` — exactly the merge. Keys in the trailing group are never extracted.

**Depth.** Invariant: for every node `x`, `depth(x)` = sum of `d` along the union-find path from `x` to its root, root included. GRAFT adds `s` to that sum for every node of `r`'s tree and leaves the other tree unchanged (check both branches by adding the new offsets along each path). Path compression replaces `d[x]` by the sum of the offsets it bypasses, so sums are preserved.

**Tarjan's LCA.** Invariant while the DFS is at `u`: for every vertex `a` on the root-to-`u` path, one set holds `a` together with the subtrees of `a`'s already finished children, and its `ancestor` is `a`. When `u` turns black and `v` is already black, `v` lies in the set of the deepest path vertex `a` whose subtree contains `v`; `u` is also below `a` but not inside the finished child subtree that holds `v`, so `a` is the lowest common ancestor. Each query is answered when its second endpoint turns black.

## Worked example
**Off-line minimum** with `n = 6` and `I3 I5 E I1 I6 E E I2 I4 E` (`m = 4`). Groups: `K₁={3,5}`, `K₂={1,6}`, `K₃={}`, `K₄={2,4}`, `K₅={}` (trailing).

| i | group of i | answer | merge |
|---|---|---|---|
| 1 | K₂ | extraction 2 → 1 | K₂ into K₃ = {6} |
| 2 | K₄ | extraction 4 → 2 | K₄ into K₅ = {4} |
| 3 | K₁ | extraction 1 → 3 | K₁ into K₃ = {5, 6} |
| 4 | K₅ | trailing: never extracted | — |
| 5 | K₃ | extraction 3 → 5 | K₃ into K₅ = {4, 6} |
| 6 | K₅ | never extracted | — |

Output `[3, 1, 5, 2]`. Check with a heap: insert 3, 5 → min 3; insert 1, 6 → min 1, then 5; insert 2, 4 → min 2. ✓

**Tarjan's LCA** on the tree `1 → {2, 3}`, `2 → {4, 5}`, `5 → {6}`, `3 → {7}` with queries `(4,6), (6,7), (5,2)`:
1. Visit 1, 2, 4. 4 turns black; partner 6 is white, skip. Back at 2: union {2,4}, ancestor 2.
2. Visit 5, 6. 6 turns black: partner 4 is black → `ancestor[FIND(4)] = 2`, so **LCA(4,6) = 2**. Partner 7 is white. Back at 5: union {5,6}, ancestor 5.
3. 5 turns black; partner 2 is white. Back at 2: union {2,4,5,6}, ancestor 2. 2 turns black; partner 5 is black → **LCA(5,2) = 2**.
4. Back at 1: union, ancestor 1. Visit 3, 7. 7 turns black: partner 6 is black → `ancestor[FIND(6)] = 1`, **LCA(6,7) = 1**. ✓

**Depth forest** on nodes 0…4: `GRAFT(1,0)`, `GRAFT(3,2)`, then `GRAFT(2,1)` (shift `depth(1)+1 = 2`). With equal ranks each link hangs the first root below the second, giving offsets `d = [0,1,2,1,0]` and union-find path `3 → 2 → 0`, so `depth(3) = 1 + 2 + 0 = 3`. All depths are `[0,1,2,3,0]`, matching the real tree `0 – 1 – 2 – 3`.

## Complexity
`O((n + m) α(n))` for each problem.

Each problem does `O(n)` MAKE-SETs and `O(n + m)` FIND/UNION calls (OFF-LINE-MIN: `n` FINDs, at most `m` unions since each kills one extraction group; LCA: `n − 1` unions and one FIND per answered query; depth: one FIND per operation), so union by rank with path compression gives $O((n+m)\,\alpha(n))$. Space $O(n + m)$.

## When to use it
Batch processing of queries known up front: LCA for tree statistics, event simulations with priority queues replaced by sorted processing, dynamic tree depths in union-find based graph algorithms.

Tree distances follow from LCA: `dist(u,v) = D(u) + D(v) − 2·D(LCA(u,v))` with root distances `D`. For on-line queries use binary lifting or an Euler tour with range-minimum queries.

## In this implementation
Union-find is implemented inline (path compression). Each application is cross-checked with a naive simulation on hundreds of random instances — heap simulation for off-line minimum, parent-pointer arrays for depths, and ancestor-list intersection for LCA.

OFF-LINE-MIN links group `j` straight into group `j + 1` and lets path compression skip dead groups (no ranks); the depth forest uses union by rank plus path compression with offsets; the LCA walk uses an explicit stack instead of recursion.

## Exam traps
* OFF-LINE-MIN loops over **keys** `1…n`, not over operations, and merges into the next *live* group.
* Keys inserted after the last EXTRACT form a trailing group whose keys are never output.
* In the depth forest, forgetting to subtract `d[b]` (or `d[a]`) when linking double-counts offsets; forgetting to accumulate offsets during compression loses them.
* In Tarjan's LCA the answer is `ancestor[FIND(v)]`, not `FIND(v)`: the representative picked by union by rank need not be the ancestor.

## Practice problems
1. Run OFF-LINE-MIN on `n = 5`, `I2 I4 E I1 E I3 E I5`.
   **Solution.** Groups `K₁={2,4}`, `K₂={1}`, `K₃={3}`, `K₄={5}` (trailing). i=1 in K₂ → extraction 2 returns 1; merge into K₃={3}. i=2 in K₁ → extraction 1 returns 2; merge into K₃={3,4}. i=3 in K₃ → extraction 3 returns 3; merge into K₄={4,5}. Keys 4 and 5 are never extracted. Answer `[2, 1, 3]`, matching a direct heap simulation.
2. In the LCA example tree, give every edge weight 1 except `2–5`, which weighs 4. Use LCA to find `dist(6, 7)`.
   **Solution.** Root distances `D(2)=1, D(5)=5, D(6)=6, D(3)=1, D(7)=2`. LCA(6,7) = 1, so `dist = 6 + 2 − 2·0 = 8`. Check along the path 6–5–2–1–3–7: 1+4+1+1+1 = 8 ✓.
3. Why can the LCA algorithm not answer `(u, v)` when `u` is first visited and `v` is still white?
   **Solution.** Until `v` finishes, it is not yet merged into the set of a vertex on the current DFS path, so `ancestor[FIND(v)]` does not yet name the deepest path vertex above `v`. The answer is correct only once both endpoints are black, which is why each query is listed at both endpoints.
4. A student "compresses" the depth forest by setting `p[x] = root` without changing `d[x]`. Give a 3-node example where FIND-DEPTH then fails.
   **Solution.** Chain `x → y → root` with `d[x]=1, d[y]=1, d[root]=0`, so `depth(x)=2`. After the faulty compression the path is `x → root` with sum `1 + 0 = 1`. Correct compression sets `d[x] = 1 + 1 = 2`.
