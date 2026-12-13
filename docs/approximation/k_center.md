# k-Center Clustering

## What it is
Given `n` points in a metric space and an integer `k`, choose `k` **centers** so that the largest distance from any point to its nearest center — the **radius** — is as small as possible. It is the "build `k` fire stations to minimise the worst response distance" problem. The decision version is NP-complete (it contains vertex cover/dominating set), yet a very simple greedy algorithm is a **2-approximation**, and by a reduction from dominating set no algorithm can guarantee a factor below 2 unless P = NP — a rare case where the approximation ratio is tight and fully classified (compare [the metric TSP](#/approx_tsp) and [vertex cover](#/approx_vertex_cover)).

*Companion material:* k-center is not one of the book's numbered sections; it is included because it is the cleanest example of a tight approximation ratio and it connects the chapter to clustering ([k-means](#/k_means), 4th edition).

**Precise problem.** A metric $d$ on a point set satisfies $d(x,x)=0$, symmetry, and the triangle inequality $d(x,z)\le d(x,y)+d(y,z)$. For a set of centers $C$, $d(x,C)=\min_{c\in C}d(x,c)$ and the radius is $r(C)=\max_xd(x,C)$. Minimise $r(C)$ over $|C|\le k$. (In the *discrete* version centers must be input points; in the *continuous* version they may be anywhere in the space. The 2-approximation holds against both.)

## How it works
**Farthest-first traversal (Gonzalez, 1985).** Pick any point as the first center. Repeat `k−1` times: add the point whose distance to its nearest chosen center is largest.

**Why 2?** Let `r` be the radius of the greedy solution, attained by some point `q`. The `k` centers together with `q` are `k + 1` points that are pairwise at distance `≥ r` (each was chosen as the farthest, so it is at least `r` from all earlier centers). By pigeonhole two of them share the same *optimal* center, and by the triangle inequality `r ≤ 2·OPT`.

```mermaid
flowchart LR
  A["any first center"] --> B["farthest point from the centers so far"] --> C["add as center"] --> B
  C --> D["after k centers: radius ≤ 2·OPT"]
```

```text
FARTHEST-FIRST(points P, k):
  c1 = any point;  C = {c1}
  for each x in P: dist[x] = d(x, c1)
  for i = 2 to k:
      ci = argmax_x dist[x]                 // farthest from current centers
      C = C ∪ {ci}
      for each x in P: dist[x] = min(dist[x], d(x, ci))
  return C                                  // radius = max_x dist[x]
```

## Correctness in detail
**Pairwise separation.** The values $\mathrm{dist}[x]$ only decrease over time. When $c_i$ is chosen, $\mathrm{dist}[c_i]$ is the current maximum, which is at least the *final* maximum $r$; so $d(c_i,c_j)\ge r$ for every earlier $c_j$. The point $q$ that attains the final radius has $d(q,c_j)\ge r$ for all $j$ by definition. So $\{c_1,\dots,c_k,q\}$ are $k+1$ points with all pairwise distances $\ge r$.

**Pigeonhole and triangle inequality.** Let $O=\{o_1,\dots,o_k\}$ be optimal centers with radius $r^*$. Each of the $k+1$ points has some $o_\ell$ within $r^*$; two of them, $a$ and $b$, use the same $o_\ell$. Then
$$r\le d(a,b)\le d(a,o_\ell)+d(o_\ell,b)\le2r^*.$$
Nothing required $o_\ell$ to be an input point, so the bound holds against the continuous optimum as well.

**No ratio below 2 (unless P = NP).** Given a graph $G$ and $k$, define $d(u,v)=1$ for edges and $2$ for non-edges (a metric: any violation of the triangle inequality would need $2>1+1$). Centers of radius 1 exist iff $G$ has a dominating set of size $k$; otherwise the optimal radius is 2. An algorithm with ratio $2-\varepsilon$ would return radius $<2$, hence 1, exactly on yes-instances, deciding DOMINATING-SET.

## Worked example
Seven points on a line (so $d(x,y)=|x-y|$): $0,1,3,10,11,20,24$; $k=3$; first center $0$.

| step | new center | $\mathrm{dist}$ of $0,1,3,10,11,20,24$ | max |
|---|---|---|---|
| start | 0 | 0, 1, 3, 10, 11, 20, 24 | 24 at 24 |
| 2 | 24 | 0, 1, 3, 10, 11, 4, 0 | 11 at 11 |
| 3 | 11 | 0, 1, 3, 1, 0, 4, 0 | **4** at 20 |

Greedy radius $r=4$. The continuous optimum puts centers at $1.5$, $10.5$, $22$ with radius $2$: no smaller radius works, because $20$ and $24$ are 4 apart (radius $<2$ separates them) and then $\{0,1,3\}$, $\{10,11\}$, $\{20\}$, $\{24\}$ would need four centers. So the ratio is exactly $4/2=2$ — the bound is tight even on a line. Restricted to input points (the repository's exhaustive check), the best radius is also 4 (e.g. centers $0,10,20$), so greedy is optimal for the discrete version here. The separated points are $0,24,11,20$: pairwise distances all $\ge4$, as the proof says.

## Complexity
`O(n·k)` time, `O(n)` space (maintain each point's distance to its nearest center).

Each of the $k$ rounds scans all $n$ points once to find the maximum and once to update distances, with $O(1)$ distance evaluations per point.

## When to use it
Facility location, data summarisation (choosing representatives), seeding for [k-means](#/k_means) (k-means++ uses a randomised version of the same idea), and bounding schemes in clustering libraries.

**Alternative 2-approximation (Hochbaum–Shmoys).** Guess the optimal radius $R$ among the $O(n^2)$ pairwise distances; for a guess, repeatedly take an uncovered point as a center and mark everything within $2R$ as covered. If at most $k$ centers are used the radius is $\le2R$; if more are needed, the chosen centers are pairwise $>2R$ apart, so no $k$ balls of radius $R$ can cover them and $R<r^*$. The smallest successful guess is $\le r^*$.

## In this implementation
Integer 2-D points with squared distances (so the 2-approximation reads `radius² ≤ 4·OPT²`). Tests compare with exhaustive optimal centers drawn from the input points on 200 random instances, and check that three well-separated clusters are found.

`farthest_first(points, k)` always starts from point 0 and breaks ties toward the lowest index; `radius2` evaluates a center set; `optimal_centers` enumerates all $\binom nk$ center sets among the input points.

## Exam traps
* The proof needs the **triangle inequality**; without it no constant ratio is possible.
* The $k+1$ separated points are the $k$ centers **plus** the point attaining the radius — forgetting $q$ leaves only $k$ points and no pigeonhole.
* k-center minimises the **maximum** distance; k-median (sum of distances) and k-means (sum of squares) are different problems with different algorithms.
* Squared Euclidean distance is not a metric (it violates the triangle inequality); the repository squares only to compare in integers, and the bound becomes $r^2\le4\,\mathrm{OPT}^2$.

## Practice problems
1. Run farthest-first with $k=2$ on the points above (first center 0). Compare with the optimum.
   **Solution.** Centers $0$, then $24$. Distances: $0,1,3,10,11,4,0$, so the radius is $11$ (point 11). Continuous optimum: split $\{0,1,3,10,11\}$ (center $5.5$, radius $5.5$) and $\{20,24\}$ (radius 2): $5.5$; splitting elsewhere, e.g. $\{0,1,3\}$ and $\{10,\dots,24\}$, gives radius 7. Ratio $11/5.5=2$.
2. Prove that the greedy radius never increases when $k$ grows.
   **Solution.** The traversal for $k+1$ centers begins with exactly the same $k$ centers as for $k$ and then adds one more. Adding a center can only lower each $\mathrm{dist}[x]$, so the radius cannot increase.
3. Show that the dominating-set reduction above indeed produces a metric and explain why ratio $2-\varepsilon$ would collapse P and NP.
   **Solution.** All distances are 1 or 2, so $d(x,z)\le2\le d(x,y)+d(y,z)$ for distinct points; symmetry and $d(x,x)=0$ hold by definition. Radius 1 is achievable with $k$ centers iff every vertex is a center or adjacent to one, i.e. a dominating set of size $k$; otherwise every solution has radius 2. A $(2-\varepsilon)$-approximation outputs radius $\le(2-\varepsilon)\cdot1<2$ on yes-instances and must output 2 on no-instances, so it decides an NP-complete problem in polynomial time.
4. Three points form a triangle with $d(a,b)=d(b,c)=1$, $d(a,c)=1.5$; $k=1$. What does farthest-first return from $a$, and what is optimal?
   **Solution.** With one center the algorithm just keeps $a$: radius $\max(1,1.5)=1.5$. The discrete optimum is center $b$ with radius 1. Ratio $1.5\le2$.
5. Why is the first center allowed to be arbitrary?
   **Solution.** The proof only uses that every *later* center is the farthest point at its time and that $q$ attains the final radius; $c_1$ is separated from later centers by those same choices. So any starting point keeps the factor 2.
