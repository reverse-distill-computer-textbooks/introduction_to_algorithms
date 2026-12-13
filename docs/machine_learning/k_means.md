# k-Means Clustering (Lloyd's Algorithm)

## What it is
**Clustering** groups unlabeled data so that similar items land together — unsupervised learning. The 4th edition's new machine-learning chapter starts with the `k`-means problem: given `n` points in `ℝᵈ` and an integer `k`, choose `k` centers minimising the sum of squared distances from each point to its nearest center. The problem is NP-hard; **Lloyd's algorithm** is the standard heuristic.

**Precise statement.** Input: points $p_1, \dots, p_n \in \mathbb{R}^d$ and an integer $1 \le k \le n$. Output: a partition of the points into clusters $S_1, \dots, S_k$ and centers $\mu_1, \dots, \mu_k$ that minimise
$$\operatorname{cost} = \sum_{j=1}^{k}\ \sum_{p \in S_j}\lVert p - \mu_j\rVert^2 .$$
Equivalently, choose only the centers and charge each point the squared distance to its nearest center. The two views agree because, for fixed centers, the best partition sends each point to its nearest center.

## How it works
Alternate two steps starting from initial centers:
1. **Assignment**: attach each point to the nearest center.
2. **Update**: move each center to the **centroid** (mean) of the points assigned to it.

Both steps never increase the cost `Σ ‖p − μ_{c(p)}‖²`: the assignment step picks the closest center per point, and the mean is the unique minimiser of the sum of squared distances within a cluster (Theorem 33.1). Since the cost is bounded below and there are finitely many assignments, the algorithm **converges to a local optimum** — possibly not the global one, so run it several times or seed with *k-means++* (probabilistic choice proportional to squared distance, an `O(lg k)`-approximation in expectation).

```mermaid
flowchart LR
  I["initial centers"] --> A["assign each point to nearest center"] --> U["recompute centers as cluster means"] --> C{"assignment changed?"}
  C -- yes --> A
  C -- no --> D(["converged"])
```

### Pseudocode
```text
LLOYD(P[1..n], k, maxIter)
  μ[1..k] = INITIAL-CENTERS(P, k)            // e.g. k-means++ below
  c[1..n] = undefined
  repeat up to maxIter times
      changed = false
      for i = 1 to n                          // assignment step
          j = argmin_j ‖P[i] − μ[j]‖²  (keep the current c[i] on ties)
          if j ≠ c[i]: c[i] = j; changed = true
      for j = 1 to k                          // update step
          if cluster j nonempty: μ[j] = mean of { P[i] : c[i] = j }
      if not changed: break
  return μ, c

K-MEANS++-SEED(P, k)
  μ[1] = a uniformly random point
  for j = 2 to k
      D(p) = min_{l<j} ‖p − μ[l]‖²  for every p
      μ[j] = a point chosen with probability D(p) / Σ_q D(q)
```

## Correctness
**Centroid lemma.** For a finite set $S$ with mean $\mu = \frac1{|S|}\sum_{p\in S}p$ and any point $z$:
$$\sum_{p\in S}\lVert p - z\rVert^2 = \sum_{p\in S}\lVert p-\mu\rVert^2 + |S|\,\lVert \mu - z\rVert^2 .$$
*Proof.* Write $p - z = (p-\mu) + (\mu - z)$ and expand the square. The cross term is $2(\mu - z)^T\sum_{p}(p - \mu) = 0$, because deviations from the mean sum to zero. So the mean is the **unique** best center for a cluster, and moving the center a distance $\delta$ away costs exactly $|S|\delta^2$.

**Monotonicity.** The assignment step cannot increase the cost: each point moves only to a center at least as close. The update step cannot increase it either, by the lemma. So the cost sequence is non-increasing.

**Termination.** With the tie-breaking rule "keep the current center", any change of assignment strictly lowers the cost. A partition can therefore never repeat. There are at most $k^n$ partitions, so the loop terminates.

At termination the solution is a **fixed point**, or local optimum: each center is the mean of its cluster and each point is with its nearest center. It need not be the global optimum (see Example 2).

**Hardness and quality.** Finding the optimal $k$-means clustering is NP-hard in general, even for $k = 2$ in high dimension or for points in the plane with $k$ part of the input. *k-means++* seeding alone gives an expected cost within $O(\lg k)$ of optimal, and Lloyd's iterations only improve it. In one dimension the optimal clusters are contiguous intervals of the sorted points, so dynamic programming solves 1-D $k$-means exactly (companion material).

## Worked examples
**Example 1: a 1-D trace to the global optimum.** Points $1, 2, 4, 5, 11, 12$, $k = 2$, initial centers $1$ and $2$.

```text
iter  centers          clusters                  cost after assign  cost after update
0     1, 2             {1} {2,4,5,11,12}         194                78.8   (means 1, 6.8)
1     1, 6.8           {1,2} {4,5,11,12}         56.76              50.5   (means 1.5, 8)
2     1.5, 8           {1,2,4} {5,11,12}         40.75              33.33  (means 7/3, 28/3)
3     7/3, 28/3        {1,2,4,5} {11,12}         21.67              10.5   (means 3, 11.5)
4     3, 11.5          unchanged -> stop         10.5
```
Two details from the trace:
- In iteration 1, point 4 joins the right cluster because $|4 - 6.8| = 2.8 < |4 - 1| = 3$.
- In iteration 3, point 5 moves left because $|5 - 7/3| = 8/3 < |5 - 28/3| = 13/3$.

The cost falls monotonically, $194 \to 78.8 \to \dots \to 10.5$. In 1-D the optimum splits the sorted list in one place. The five possible splits cost 78.8, 50.5, 33.33, **10.5** and 61.2, so this run found the global optimum.

**Example 2: a bad local optimum.** Points $(0,0), (4,0), (0,1), (4,1)$ (the corners of a wide rectangle), $k = 2$, initial centers $(2,0)$ and $(2,1)$.
- The bottom points go to $(2,0)$: for $(0,0)$ the squared distances are $4$ versus $5$.
- The top points go to $(2,1)$.
- The means are again $(2,0)$ and $(2,1)$, so Lloyd stops immediately with cost $4\cdot 4 = 16$.

The optimum pairs left with left and right with right (centers $(0, 0.5)$ and $(4, 0.5)$) and costs $4\cdot0.25 = 1$, which is 16 times better. Random restarts or k-means++ escape this trap: By symmetry, whichever corner k-means++ picks first, it picks the second center from the opposite side with probability $\tfrac{33}{34}$ (see Practice problem 5).

## Complexity
`O(n·k·d)` per iteration; the number of iterations can be superpolynomial in contrived cases but is small in practice.

Each assignment step computes $nk$ distances of dimension $d$, and each update step costs $\Theta(nd)$. k-means++ seeding costs $O(nkd)$. Known worst cases need $2^{\Omega(\sqrt n)}$ iterations, but under small random perturbations (smoothed analysis) the count is polynomial. Space is $\Theta(nd)$ for the data plus $\Theta(kd + n)$.

## When to use it
Customer segmentation, image colour quantisation, vector quantisation in codecs, initialising mixture models, and preprocessing for nearest-neighbour search.

k-means assumes roughly spherical clusters of similar size, and it is sensitive to outliers because distances are squared. It also needs $k$ in advance. The optimal cost always decreases as $k$ grows (it is 0 at $k = n$), so $k$ cannot be chosen by minimising the cost alone. Look for an "elbow" in the cost curve or use a penalised criterion. Scale the features first, because Euclidean distance mixes their units.

## In this implementation
k-means++ seeding with the deterministic RNG; the cost history is returned so tests can assert monotone decrease; three well-separated blobs are recovered exactly in 10 independent runs.

Details from the Python mirror:
- `lloyd(points, k, rng, max_iter)` returns `(centers, assignment, history)`.
- `history` records the cost after each assignment step, plus a final value after the last update.
- A center whose cluster becomes empty is left where it is.
- `init_centers` falls back to a uniform pick if all remaining squared distances are 0.

## Exam traps
- Lloyd's algorithm finds a **local** optimum. Never claim it solves the NP-hard problem exactly.
- The update uses the **mean**. For the sum of *unsquared* distances the best single center is the geometric median, and the problem is called k-median.
- The termination argument needs a fixed tie-breaking rule. Without it, a point could oscillate between equidistant centers.
- The per-iteration cost $\Theta(nkd)$ is not the total running time. The number of iterations is not polynomially bounded in the worst case.
- k-means++ is a randomised *seeding* with an expected $O(\lg k)$ guarantee. It is not a different clustering objective.

## Practice problems
1. Verify the centroid lemma for $S = \{(0,0), (2,0), (1,3)\}$ and $z = (0,0)$.
   **Solution.** The mean is $\mu = (1,1)$. The squared distances to $\mu$ are $2, 2, 4$, summing to $8$. To $z$ they are $0, 4, 10$, summing to $14$. The lemma predicts $8 + 3\lVert\mu - z\rVert^2 = 8 + 3\cdot2 = 14$. ✓
2. Run Lloyd on the points $(0,0), (1,0), (0,1), (5,5), (6,5), (5,6)$ with initial centers $(0,0)$ and $(1,0)$. Give each iteration's clusters and costs.
   **Solution.**
   - Iteration 0: the first cluster is $\{(0,0), (0,1)\}$ and everything else joins $(1,0)$. Cost: $0 + 0 + 1 + 41 + 50 + 52 = 144$. The new centers are $(0, 0.5)$ and $(4.25, 4)$, which lowers the cost to $37.25$.
   - Iteration 1: $(1,0)$ moves left, since its squared distances are $1.25$ versus $26.5625$. The clusters are now the two natural triangles, with cost $11.9375$. The new centers are $(\tfrac13,\tfrac13)$ and $(\tfrac{16}3,\tfrac{16}3)$, giving cost $\tfrac83 \approx 2.667$.
   - Iteration 2: nothing changes, so the algorithm stops.
3. Show that Lloyd's algorithm terminates after at most $k^n$ assignment steps.
   **Solution.** Each point has $k$ choices, so there are at most $k^n$ assignments. Whenever the assignment changes, the cost strictly decreases (with ties kept), so no assignment can repeat. Every iteration except the last changes the assignment.
4. Let $\mathrm{OPT}_k$ be the optimal $k$-means cost. Prove $\mathrm{OPT}_{k+1} \le \mathrm{OPT}_k$, and give $\mathrm{OPT}_n$.
   **Solution.** Take an optimal $k$-solution and add a $(k+1)$-st center at any data point. No point's nearest distance increases, so $\mathrm{OPT}_{k+1} \le \mathrm{OPT}_k$. With $n$ centers, one on each point, the cost is $\mathrm{OPT}_n = 0$. This is why $k$ cannot be picked by minimising the cost.
5. In Example 2, suppose k-means++ picks $(0,0)$ as its first center. What is the probability that the second center lands on the right side, and why does that matter?
   **Solution.** The squared distances to $(0,0)$ are $0, 16, 1, 17$ for $(0,0), (4,0), (0,1), (4,1)$, totalling $34$. A right-side point is picked with probability $(16+17)/34 = 33/34$. With one center on each side, Lloyd converges to the optimal left/right split (cost 1) instead of the top/bottom trap (cost 16).
