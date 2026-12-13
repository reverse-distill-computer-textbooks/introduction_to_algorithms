# APSP by Matrix Multiplication

## What it is
All-pairs shortest paths can be phrased as **matrix multiplication over the (min, +) semiring**. Let `L^(m)` hold the minimum weights of paths with at most `m` edges. Section 25.1 derives two algorithms, a precursor to [Floyd–Warshall](#/floyd_warshall).

**Problem.** Input: $n$ vertices and the weight matrix $W=(w_{ij})$ with $w_{ii}=0$, $w_{ij}=$ the edge weight if $(i,j)\in E$, and $\infty$ otherwise. Negative weights are allowed; assume no negative-weight cycle. Output: the matrix $D=(\delta(i,j))$ of shortest-path weights (and optionally a predecessor matrix).

## How it works
`L^(m)_ij = min_k ( L^(m−1)_ik + w_kj )` — "ordinary" matrix product with `+` replaced by `min` and `×` by `+`. `L^(1) = W` (the weight matrix with 0 on the diagonal).

* **SLOW-ALL-PAIRS-SHORTEST-PATHS** computes `L^(1), L^(2), …, L^(n−1)`: `n − 2` products, **Θ(n⁴)**.
* **FASTER-ALL-PAIRS-SHORTEST-PATHS** uses **repeated squaring** — `L^(2m) = L^(m) ⊗ L^(m)` — to reach `L^(≥ n−1)` in `⌈lg(n−1)⌉` products: **Θ(n³ lg n)**. This is valid because min-plus multiplication is associative and shortest paths never use more than `n−1` edges (no negative cycles).

```mermaid
flowchart LR
  W["L¹ = W"] --> L2["L² = W ⊗ W"] --> L4["L⁴ = L² ⊗ L²"] --> L8["L⁸ = L⁴ ⊗ L⁴"]
```
No Strassen-like speed-up carries over directly, because `min` has no inverse (no subtraction); the best known algorithms are only slightly subcubic (shaving a factor that grows more slowly than any power of $n$), and no $O(n^{3-\varepsilon})$ algorithm is known.

### Why the recurrence is right
A shortest path from $i$ to $j$ with at most $m$ edges is either the same as one with at most $m-1$ edges, or it is a path $i\leadsto k$ with at most $m-1$ edges followed by the edge $(k,j)$. Since $w_{jj}=0$, the choice $k=j$ covers the first case, so
$$\ell^{(m)}_{ij}=\min_{1\le k\le n}\left(\ell^{(m-1)}_{ik}+w_{kj}\right),\qquad \ell^{(0)}_{ij}=\begin{cases}0&i=j\\ \infty&i\ne j\end{cases}$$
and $\ell^{(1)}=W$. With no negative cycle every shortest path can be taken simple, so it has at most $n-1$ edges and $L^{(n-1)}=L^{(n)}=L^{(n+1)}=\dots=D$. That is why overshooting with repeated squaring (reaching $L^{(2^k)}$ with $2^k\ge n-1$) is harmless.

The product $\otimes$ is associative because $\min$ is associative and commutative, $+$ distributes over $\min$ ($a+\min(b,c)=\min(a+b,a+c)$), and $\infty$/$0$ play the roles of 0/1. Hence $L^{(m)}=W^{m}$ in this semiring and $W^{2m}=W^m\otimes W^m$.

```text
EXTEND-SHORTEST-PATHS(L, W)            // one (min,+) product, Θ(n³)
    L' = new n×n matrix filled with ∞
    for i = 1 to n:  for j = 1 to n:  for k = 1 to n:
        L'[i][j] = min(L'[i][j], L[i][k] + W[k][j])
    return L'

SLOW-APSP(W)                            // Θ(n⁴)
    L = W
    for m = 2 to n − 1:  L = EXTEND-SHORTEST-PATHS(L, W)
    return L

FASTER-APSP(W)                          // Θ(n³ lg n)
    L = W;  m = 1
    while m < n − 1:
        L = EXTEND-SHORTEST-PATHS(L, L);  m = 2m
    return L
```

## Worked example
Four vertices, edges $1\to2$ (3), $1\to3$ (8), $2\to4$ (1), $3\to2$ (−4), $4\to1$ (2), $4\to3$ (7). Rows are sources, columns destinations.

```text
L(1) = W            L(2) = W⊗W          L(3) = L(2)⊗W  (= L(4) = L(2)⊗L(2))
 0   3   8   ∞       0   3   8   4       0   3   8   4
 ∞   0   ∞   1       3   0   8   1       3   0   8   1
 ∞  -4   0   ∞       ∞  -4   0  -3      -1  -4   0  -3
 2   ∞   7   0       2   3   7   0       2   3   7   0
```
Sample entries: $\ell^{(2)}_{14}=\min_k(\ell^{(1)}_{1k}+w_{k4})=\min(0+\infty,\ 3+1,\ 8+\infty,\ \infty+0)=4$ (path $1\to2\to4$). $\ell^{(3)}_{31}=-1$ needs three edges, $3\to2\to4\to1$ $=-4+1+2$; it is still $\infty$ in $L^{(2)}$. The slow algorithm stops at $L^{(3)}$ ($n-1=3$). The fast one squares twice ($m=1\to2\to4$) and gets the same matrix because $L^{(4)}=L^{(3)}$. The diagonal stays 0: no negative cycle (the cycle $3\to2\to4\to3$ weighs $-4+1+7=4$).

## Complexity
Θ(V⁴) (slow) and Θ(V³ lg V) (fast), versus Θ(V³) for Floyd–Warshall.

Each product has three nested loops over $n$: $\Theta(n^3)$. Slow: $n-2$ products ⇒ $\Theta(n^4)$. Fast: $\lceil\lg(n-1)\rceil$ products ⇒ $\Theta(n^3\lg n)$. Space $\Theta(n^2)$ (two matrices).

## When to use it
Primarily instructive: it shows the link between linear algebra and graph algorithms, which is exploited by GraphBLAS libraries (e.g. computing paths of exactly `k` edges, boolean reachability, tropical-semiring DP).

The same scheme over other semirings: (OR, AND) on adjacency bits gives transitive closure; (max, min) gives widest paths; see [closed-semiring paths](#/semiring_paths). Compared with [Floyd–Warshall](#/floyd_warshall), whose DP index is "intermediate vertices allowed" rather than "number of edges", and [Johnson](#/johnson) for sparse graphs.

## In this implementation
`extend_shortest_paths` is the (min,+) product; both algorithms are verified against Floyd–Warshall on random graphs.

## Exam traps
* **Diagonal of $W$ must be 0**, otherwise $L^{(m)}$ means "exactly $m$ edges" rather than "at most $m$", and overshooting is no longer harmless.
* **Count the products:** slow does $n-2$ (from $L^{(1)}$ to $L^{(n-1)}$), fast does $\lceil\lg(n-1)\rceil$.
* **Negative cycles:** the method silently gives wrong answers unless you check. A negative diagonal entry in $L^{(m)}$ for some $m\ge n$ (e.g. one extra squaring) reveals a negative cycle.
* **Not faster than Floyd–Warshall** — even the "faster" version is a $\lg n$ factor slower.

## Practice problems
1. For $n=100$, how many matrix products do SLOW and FASTER perform?
   **Solution.** Slow: $n-2=98$. Fast: $\lceil\lg 99\rceil=7$ (reaching $L^{(128)}$).
2. In the example, compute $\ell^{(2)}_{21}$ and $\ell^{(2)}_{23}$ from the recurrence.
   **Solution.** $\ell^{(2)}_{21}=\min(\infty+0,\ 0+\infty,\ \infty+\infty,\ 1+2)=3$ ($2\to4\to1$). $\ell^{(2)}_{23}=\min(\infty+8,\ 0+\infty,\ \infty+0,\ 1+7)=8$ ($2\to4\to3$).
3. How can the method detect a negative-weight cycle?
   **Solution.** Compute $L^{(m)}$ for some $m\ge n$ (one more squaring than needed). If there is no negative cycle, $L^{(m)}=D$ has a zero diagonal. If a negative cycle passes through $i$, going round it once gives a closed walk of at most $n$ edges with negative weight, so $\ell^{(m)}_{ii}<0$.
4. Modify the method to compute, for every pair, the minimum weight of a walk with **exactly** $k$ edges.
   **Solution.** Use $W'$ equal to $W$ but with $\infty$ on the diagonal (no free "stay" step) and compute $W'^{\,k}$ by repeated squaring in $\Theta(n^3\lg k)$; associativity still holds.
5. Why does repeated squaring not work for Floyd–Warshall's DP?
   **Solution.** Floyd–Warshall's stages $D^{(k)}$ ("intermediate vertices in $\{1..k\}$") are not powers of one matrix: stage $k$ uses vertex $k$ specifically, so there is no operation that jumps from stage $k$ to stage $2k$. Its $n$ stages of $\Theta(n^2)$ work each are already only $\Theta(n^3)$.
