# Dijkstra with a Bucket Queue (Dial's Algorithm)

## What it is
[Dijkstra's algorithm](#/dijkstra) needs a min-priority queue. If all edge weights are **integers in `0…W`**, the queue can be replaced by an array of **buckets** indexed by distance (Dial, 1969). Exercises 24.3-7 and 24.3-8 ask for exactly this speed-up (and the `O(V lg lg V)`-type refinement with a [van Emde Boas tree](#/van_emde_boas_tree)).

**Problem.** Single-source shortest paths in a directed graph with integer weights $w(u,v)\in\{0,1,\dots,W\}$. Output $d[v]=\delta(s,v)$. Because every simple path has at most $V-1$ edges, every finite distance lies in $\{0,1,\dots,W(V-1)\}$ — a small range of integer keys, which is what makes an array of buckets possible.

## How it works
Every finite distance is an integer at most `W(V−1)`. Keep buckets `B[0], B[1], …` where `B[k]` holds the vertices whose current estimate is `k`. Scan `k = 0, 1, 2, …`: any vertex found in `B[k]` has the smallest remaining estimate, so it is *finalised*; relaxing an edge `(u, v)` appends `v` to the bucket of its new estimate. Estimates inserted while scanning bucket `k` land in buckets `≥ k`, so a single forward scan suffices (for weight-0 edges the same bucket is revisited — handled by the inner `pop` loop). Stale entries (a vertex whose estimate later dropped) are skipped.

* **EXTRACT-MIN** is amortised `O(1)` — moving a pointer along the buckets.
* There are `E` insertions and the pointer moves at most `W·V` buckets in total.

```mermaid
flowchart LR
  B0["bucket 0: s"] --> B1["bucket 1"] --> B2["bucket 2: …"] --> Bk["bucket k"]
  B0 -- "relax w=2" --> B2
```

```text
DIAL(G, w, s, W)
    for each v:  d[v] = ∞;  done[v] = false
    d[s] = 0;  B[0] = [s]                  // B[k]: list of vertices, may hold stale copies
    for k = 0 to W·(|V| − 1):
        while B[k] is not empty:
            u = POP(B[k])
            if done[u] or d[u] ≠ k:  continue          // stale entry
            done[u] = true                              // d[u] = δ(s,u)
            for each (u, v) in E:
                if d[u] + w(u,v) < d[v]:
                    d[v] = d[u] + w(u,v);  append v to B[d[v]]
    return d
```
Lazy insertion (append a fresh copy, skip stale ones) avoids having to delete a vertex from its old bucket; with doubly linked buckets and a per-vertex pointer, DECREASE-KEY can instead *move* the vertex in $O(1)$.

## Correctness
This is Dijkstra's algorithm with a different priority queue, so the Dijkstra proof applies once we check that the vertex finalised is always one with the minimum current estimate among unfinished vertices:
* **Monotonicity.** When bucket $k$ is being scanned, every unfinished vertex has $d\ge k$: all buckets below $k$ are empty, and a relaxation from $u$ with $d[u]=k$ creates $d[v]=k+w\ge k$ (weights are non-negative). So nothing is ever inserted *behind* the scan pointer, and a vertex popped from $B[k]$ with $d[u]=k$ has the minimum estimate.
* **Weight-0 edges** insert into the current bucket, which the inner `while` loop keeps draining.
* **Stale entries** have $d[u]<k$ (the vertex was moved to an earlier bucket and already finalised there), so skipping them loses nothing.

## Worked example
$W=3$. Edges: $s\to a$ 2, $s\to b$ 1, $b\to a$ 0, $b\to c$ 3, $a\to c$ 1, $a\to d$ 3, $c\to d$ 2.

| bucket $k$ | pop | action | non-empty buckets afterwards |
|---|---|---|---|
| 0 | $s$ | finalise $s=0$; $b=1$, $a=2$ | $B_1=\{b\}$, $B_2=\{a\}$ |
| 1 | $b$ | finalise $b=1$; $a=1+0=1$ (into $B_1$), $c=4$ | $B_1=\{a\}$, $B_2=\{a\}$, $B_4=\{c\}$ |
| 1 | $a$ | finalise $a=1$; $c=2$, $d=4$ | $B_2=\{a,c\}$, $B_4=\{c,d\}$ |
| 2 | $a$ | stale ($d[a]=1$): skip | |
| 2 | $c$ | finalise $c=2$; $c\to d$ gives 4, no improvement | $B_4=\{c,d\}$ |
| 3 | — | empty | |
| 4 | $c$ | stale: skip | |
| 4 | $d$ | finalise $d=4$ | none |

Result $(s,a,b,c,d)=(0,1,1,2,4)$. Note the zero-weight edge $b\to a$ put $a$ back into the bucket currently being scanned.

## Complexity
`O(E + W·V)`: linear in the graph size when `W` is constant. (A *circular* array of `W + 1` buckets reduces space to `O(W + V)`.)

**Derivation.** Each edge is relaxed at most once (when its tail is finalised), creating at most $E$ bucket entries; each entry is popped once: $O(V+E)$. The scan pointer passes at most $W(V-1)+1$ buckets: $O(WV)$. Total $O(V+E+WV)=O(E+WV)$.
**Circular buckets.** While scanning bucket $k$, every live estimate lies in $[k,k+W]$ (a new estimate is $d[u]+w\le k+W$). So $W+1$ buckets indexed modulo $W+1$ never collide.

## When to use it
Road networks with small integer travel times, grid pathfinding, and as the inner routine of [Gabow's scaling algorithm](#/gabow_scaling), where all keys are small.

For large $W$, a binary heap ($O(E\lg V)$) or a vEB tree / radix heap ($O(E\lg\lg W)$-type or $O(E+V\lg W)$ bounds) is better. For weights in $\{0,1\}$ this collapses to 0-1 BFS with a deque ([BFS](#/breadth_first_search)).

## In this implementation
Buckets grow on demand; zero-weight edges are supported. Tests compare with the binary-heap Dijkstra on 200 random graphs including unreachable vertices.

## Exam traps
* **The $WV$ term counts empty buckets scanned** — Dial is *not* linear when $W$ is large.
* **Weights must be non-negative integers.** Negative weights break monotonicity just as in Dijkstra.
* **Skip stale entries** or a vertex is finalised twice (with a wrong, larger key the second time).
* **Circular array size is $W+1$, not $W$.**

## Practice problems
1. $V=1000$, $W=5$. At most how many buckets does the scan pass through?
   **Solution.** Distances are at most $W(V-1)=4995$, so buckets $0..4995$: at most 4996.
2. $V=10^4$, $E=10^5$, $W=10^6$. Compare Dial with a binary-heap Dijkstra.
   **Solution.** Dial: $E+WV\approx10^{10}$ bucket steps. Heap: $(V+E)\lg V\approx1.1\times10^5\times13.3\approx1.5\times10^6$. The heap wins by four orders of magnitude.
3. In the example, which buckets would a circular array of size $W+1=4$ use for the entries $c=4$ and $d=4$?
   **Solution.** $4\bmod 4=0$: bucket 0, which had been emptied when $s$ was finalised; when the scan reaches $k=4$ it reads slot 0 again. No collision occurs because live keys lie in $[k,k+3]$.
4. Why can a vertex appear in several buckets at once, and why is that harmless?
   **Solution.** With lazy insertion, each improvement of $d[v]$ appends a fresh copy without deleting the old one. Old copies sit in *later* buckets (larger keys) and are detected as stale ($d[v]\ne k$ or already finalised) when popped; there are at most $E$ copies overall.
