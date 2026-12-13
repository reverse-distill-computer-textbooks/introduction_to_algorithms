# Transitive Closure of a Dynamic Graph

## What it is
The **transitive closure** of a directed graph records for every ordered pair `(i, j)` whether `j` is reachable from `i`. Problem 25-1 asks to maintain it while edges are **inserted one at a time**, answering reachability queries in `O(1)`. Recomputing with [Floyd–Warshall/Warshall](#/floyd_warshall) after each insertion would cost `Θ(V³)` per edge.

**Definitions.** For $G=(V,E)$ the transitive closure is $G^*=(V,E^*)$ with $E^*=\{(i,j):$ there is a path from $i$ to $j$ in $G\}$; we include $(i,i)$ for every $i$ (the empty path). It is stored as a boolean matrix $T$ with $T[i][j]=1$ iff $(i,j)\in E^*$. The interface: INSERT-EDGE$(u,v)$ and REACHABLE$(i,j)$.

## How it works
Keep the boolean matrix `T` (with `T[i][i] = true`). When edge `(u, v)` is inserted, a vertex `i` can now reach every vertex `j` that `v` reaches, provided `i` already reaches `u`:

```
for each i:   if T[i][u] and not T[i][v]:
                 for each j:   if T[v][j]: T[i][j] = true
```
* **(a)** One insertion therefore costs `O(V²)`.
* **(b) Amortised bound.** The inner loop runs only when `(i, v)` flips from false to true, which can happen at most once for each of the `V²` pairs; each such event costs `O(V)`. So **any sequence of insertions costs `O(V³)` in total** plus `O(V)` for the outer loop per insertion — even if there are `Θ(V²)` insertions, the average per-insertion cost is `O(V)`.

```mermaid
flowchart LR
  I["insert (u,v)"] --> Q{"i reaches u but not v?"} -- yes --> U["copy row v into row i"]
  Q -- no --> S["skip"]
```

### Why the update is exactly right
*Every new pair is found.* After adding $(u,v)$, a pair $(i,j)$ becomes reachable only via a path that uses the new edge, i.e. $i\leadsto u\to v\leadsto j$ in the new graph. Take such a path using the new edge as few times as possible; then it uses it once, so $i\leadsto u$ and $v\leadsto j$ are old paths: $T[i][u]=T[v][j]=1$ already, and the update sets $T[i][j]$ (row $v$ is OR-ed into row $i$).

*Nothing wrong is added.* $T[i][j]$ is set only when $T[i][u]$ and $T[v][j]$ hold, which together with the edge give a path.

*Skipping rows with $T[i][v]=1$ is safe.* If $i$ already reached $v$, it already reached everything $v$ reaches (closure is transitive), so row $i$ already contains row $v$.

*Row $v$ itself does not change during the update* (only rows $i$ with $T[i][v]=0$ are written, and $T[v][v]=1$), so copying from it while modifying other rows is safe.

### The amortised (aggregate) analysis, step by step
For a sequence of $k$ insertions:
1. The outer loop costs $\Theta(V)$ per insertion: $\Theta(kV)$ in total.
2. The inner loop for row $i$ runs only if $T[i][v]=0$, and afterwards $T[i][v]=1$ (because $T[v][v]=1$ is copied). Entries never change from 1 back to 0, so each of the $V^2$ entries can trigger the inner loop at most once over the whole sequence.
3. Each inner loop costs $\Theta(V)$. Total: $O(V^2\cdot V)=O(V^3)$.

Grand total $O(V^3+kV)$. Since a simple graph has $k\le V^2$ edges, this is $O(V^3)$, i.e. $O(V)$ amortised per insertion when $k=\Theta(V^2)$.

## Worked example
Four vertices 0–3; rows of $T$ written as bit strings (column 0 first). Initially $T=I$: rows `1000 0100 0010 0001`.

| insert | rows $i$ with $T[i][u]=1$, $T[i][v]=0$ | rows after | new 1-entries | work (outer + inner) |
|---|---|---|---|---|
| $(0,1)$ | 0 | `1100 0100 0010 0001` | 1 | 4 + 4 = 8 |
| $(2,3)$ | 2 | `1100 0100 0011 0001` | 1 | 4 + 4 = 8 |
| $(1,2)$ | 0, 1 | `1111 0111 0011 0001` | 4 | 4 + 8 = 12 |
| $(3,0)$ | 1, 2, 3 | `1111 1111 1111 1111` | 6 | 4 + 12 = 16 |

For $(1,2)$: rows 0 and 1 reach 1 but not 2, so each gets row 2 (`0011`) OR-ed in. For $(3,0)$: everyone reaches 3, and rows 1, 2, 3 did not yet reach 0, so each receives row 0 (`1111`). The graph is now one cycle $0\to1\to2\to3\to0$ and $T$ is all ones. The 12 off-diagonal entries that became 1 bound the number of inner loops, here 7.

## Complexity
`O(V²)` worst case per insertion; `O(V³)` total for any sequence; queries `O(1)`; space `O(V²)`.

## When to use it
Incremental reachability (build-dependency graphs, access-control inheritance, type hierarchies) when edges only get added. Deleting edges is much harder (fully dynamic reachability).

Static alternatives: one [BFS](#/breadth_first_search)/[DFS](#/depth_first_search) per vertex gives the closure in $O(V(V+E))$; Warshall's boolean [Floyd–Warshall](#/floyd_warshall) in $\Theta(V^3)$; boolean [matrix products](#/apsp_matrix_mult).

## In this implementation
`IncrementalClosure` counts its steps; tests compare the matrix with a from-scratch Warshall closure after **every** insertion and check the total-work bound over `4V²` insertions.

## Exam traps
* **Amortised ≠ worst case.** A single insertion can cost $\Theta(V^2)$; only the *total* is $O(V^3)$.
* **The potential argument relies on monotonicity** — entries only go from 0 to 1. With deletions an entry can flip back, and the bound collapses.
* **Remember $T[i][i]=1$**; without it the copied row $v$ would not mark $(i,v)$, and the charging argument fails.
* **Test $T[i][u]$, not "$(i,u)$ is an edge".** Indirect predecessors of $u$ must also be updated.

## Practice problems
1. Give an insertion that costs $\Theta(V^2)$ by itself.
   **Solution.** Let $V=2k$. Build two disjoint structures: vertices $a_1..a_k$ all with edges to $u=a_k$ (so $k$ vertices reach $u$), and $v=b_1$ with edges to $b_2..b_k$. Inserting $(u,v)$ makes $k$ rows each copy row $v$, $k\cdot V=\Theta(V^2)$ work, and creates $k^2$ new pairs.
2. Give a potential function showing that the amortised cost of an insertion is $O(V)$.
   **Solution.** Let $\Phi=V\cdot(\text{number of 0-entries of }T)$, initially $V(V^2-V)$, always $\ge0$. An insertion with $r$ inner loops costs $V+rV$ and creates at least $r$ new 1-entries (each $(i,v)$), so $\Delta\Phi\le-rV$. Amortised cost $\le V+rV-rV=V$. Total actual cost $\le kV+\Phi_0=O(kV+V^3)$.
3. Why can't the same idea support deletions in $O(V^3)$ total?
   **Solution.** After deleting $(u,v)$ we must decide, for each pair that was reachable through it, whether another path survives — a full re-check. And because entries can go from 1 back to 0 and then to 1 again, a pair can be charged many times, so there is no bound on the number of expensive events.
4. A sequence inserts all $V(V-1)$ possible edges. What are the total and the average cost per insertion?
   **Solution.** Total $O(V^3)$ for the inner loops plus $V\cdot V(V-1)=O(V^3)$ for the outer loops, so $O(V^3)$ overall and $O(V)$ average per insertion.
