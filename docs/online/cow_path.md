# The Cow-Path Problem (Online Search)

## What it is
An online searcher stands at origin `0` along an infinite 1D corridor looking for a target (a gate in the fence) located at an unknown signed integer distance $d \ne 0$. Without knowing either the direction or $|d|$ in advance, how does an online algorithm minimize its **competitive ratio** against an omniscient offline walk of length $|d|$?

**Model.** The searcher moves at unit speed and recognises the target only when standing on it. Cost = total distance walked. OPT walks straight there: cost $|d|$. We assume $|d| \ge 1$ (some minimum distance is necessary: if the target could be arbitrarily close on the side you did not try first, the ratio $(2 + |d|)/|d|$ would be unbounded). An algorithm is $c$-competitive if it always walks at most $c\,|d|$ (plus a constant).

## How it works
* **Doubling spiral search (`cow_path_search`)**: Sweep out alternating directions `+1, -2, +4, -8, ..., (-1)^k 2^k` from the origin until encountering $d$.
* **Why $r = 2$ yields 9-competitiveness**: If the target sits just past $+2^k$ at $d = 2^k + 1$, the cow just returned from $-2^{k+1}$ and walks back to $+d$. Summing the outbound/return legs gives $2(1 + 2 + 4 + \dots + 2^{k+1}) + |d| = 2(2^{k+2} - 1) + |d| < 8|d| + |d| = 9|d|$.
* **Arbitrary geometric factor (`cow_path_search_factor`)**: Sweeping $r^0, r^1, r^2, \dots$ yields worst-case competitive ratio $1 + \frac{2r^2}{r - 1}$, whose global minimum over $r > 1$ occurs uniquely at $r = 2$ (ratio $9$) — which is optimal among all deterministic online algorithms (compare [online caching](#/online_caching) and the [elevator problem](#/elevator)).

```mermaid
flowchart LR
  O["Origin 0"] -->|"+1"| R1["+1"]
  R1 -->|"-3"| L2["-2"]
  L2 -->|"+6"| R4["+4"]
  R4 -->|"-12"| L8["-8 ... until target hit"]
```

### Pseudocode
```text
COW-PATH(r)                         // r > 1
  pos = 0; walked = 0; reach = 1; dir = +1
  loop:
      endpoint = dir · reach
      walk from pos toward endpoint
      if the target is met on the way: return walked + distance to it
      walked = walked + |endpoint − pos|; pos = endpoint
      dir = −dir; reach = r · reach
```
Each sweep goes from the previous turning point *through the origin* to the next one, so sweep $i$ (to $\pm r^i$) costs $r^{i-1} + r^i$ — equivalently, every completed turning point $r^i$ costs a round trip $2r^i$ from the origin.

## Correctness and the ratio, derived
The search always terminates: the turning points on each side grow without bound, so eventually one passes $d$.

**Worst case.** The targets on one side are explored by every other sweep. A target just beyond turning point $r^j$ (on the side of sweep $j$) is missed by sweep $j$, not covered by sweep $j+1$ (other side), and found during sweep $j+2$. The cost is all round trips through sweep $j+1$ plus the final walk:
$$\text{walked} = 2\sum_{i=0}^{j+1} r^i + |d| = 2\,\frac{r^{j+2} - 1}{r - 1} + |d|, \qquad |d| > r^j.$$
Dividing by $|d| > r^j$:
$$\frac{\text{walked}}{|d|} < 1 + \frac{2 r^{j+2}}{(r-1) r^j} = 1 + \frac{2r^2}{r - 1},$$
and the bound is approached as $j \to \infty$ with $|d| \downarrow r^j$, so it is the exact competitive ratio. Targets in other positions (closer to the next turning point) do better.

**Best factor.** $f(r) = 2r^2/(r-1)$ has $f'(r) = \dfrac{4r(r-1) - 2r^2}{(r-1)^2} = \dfrac{2r(r - 2)}{(r-1)^2}$, negative on $(1, 2)$ and positive beyond, so the minimum is $f(2) = 8$: ratio **9**. No deterministic strategy does better (a classical lower bound of Baeza-Yates, Culberson and Rawlins; companion material).

**Why geometric growth?** Growing the turning points linearly ($1, 2, 3, \ldots$ alternating) costs about $2(1 + 2 + \cdots + |d|) = \Theta(d^2)$ before reaching $d$: the ratio grows with $|d|$, so it is not competitive at all. Doubling makes each new sweep as long as everything before it — the same break-even balance as in the [elevator problem](#/elevator).

## Worked example
$r = 2$, target $d = 17 = 2^4 + 1$ (just beyond the turning point $+16$):

| sweep | to | leg length | total walked |
|---|---|---|---|
| 0 | +1 | 1 | 1 |
| 1 | −2 | 3 | 4 |
| 2 | +4 | 6 | 10 |
| 3 | −8 | 12 | 22 |
| 4 | +16 | 24 | 46 |
| 5 | −32 | 48 | 94 |
| 6 | toward +64, stop at 17 | 49 | **143** |

Formula: $2(1 + 2 + \cdots + 32) + 17 = 2 \cdot 63 + 17 = 143$; ratio $143/17 \approx 8.41 < 9$. For $d = 1025 = 2^{10} + 1$: $2(2^{12} - 1) + 1025 = 9215$, ratio $8.990$. Target $d = -5$: sweeps $+1, -2, +4$ (total 10), then from $+4$ to $-5$ (9 more): **19**, ratio 3.8. Scanning every $d$ with $1 \le |d| \le 200\,000$, the largest ratio is $8.99992\ldots$: always below 9, approaching it.

## Complexity
* **Total distance walked**: At most $9|d|$ steps for doubling ($r=2$); $O(\lg |d|)$ direction reversals.
* **Computation per step**: $O(1)$ arithmetic.

More precisely, the number of turns is at most $\lceil \log_r |d| \rceil + 1$, and the simulation does $O(1)$ work per sweep, so the code runs in $O(\log |d|)$ time and $O(1)$ space.

## When to use it
In online search, robot exploration of unbounded corridors/trees, and iterative deepening thresholds where parameter scales are unknown ahead of time.
The same doubling trick appears in **iterative deepening** search, in growing a [dynamic table](#/dynamic_table), in exponential ("galloping") search for an unknown bound, and in guessing an unknown parameter $T$ by trying $1, 2, 4, \ldots$ with only a constant-factor loss. Searching $m$ rays from a common origin generalises the problem; the optimal deterministic ratio there is $1 + 2m^m/(m-1)^{m-1}$ (9 for $m = 2$).

## In this implementation
`cow_path_search`, `cow_path_search_factor`, and `theoretical_ratio` verify the strict $\le 9|d|$ invariant exhaustively across all integers $d \in [-10\,000, 10\,000] \setminus \{0\}$ and validate $1 + 2r^2/(r-1)$ across general ratios $r > 1$. Both search functions return `(distance walked, number of turns)`; the first sweep always goes in the $+$ direction to distance 1.

## Exam traps
* The ratio 9 is approached but never reached; for the integer version every $d$ gives strictly less than $9|d|$.
* The worst target is just *past* a turning point, found two sweeps later — not exactly at a turning point (then it is found immediately).
* The derivation needs a minimum target distance; without $|d| \ge 1$ no strategy is competitive.
* Minimising $1 + 2r^2/(r-1)$: the optimum is $r = 2$, giving 9; $r = e$ gives about 9.60 and $r = 1.5$ gives 10.

## Practice problems
1. Compute the competitive ratio for $r = 3$ and $r = 4$.
   **Solution.** $1 + 2 \cdot 9/2 = 10$ and $1 + 2 \cdot 16/3 = 11.67$. (Numerically, the worst observed ratio for $r = 3$ over $1 \le d < 10^5$ is $9.9998$.)
2. With $r = 2$, how far does the cow walk to find $d = 9$, $d = -9$ and $d = -33$?
   **Solution.** $d = 9$ lies between $+4$ and $+16$: found on sweep 4 after round trips $2(1 + 2 + 4 + 8) = 30$, total **39**. $d = -9$ lies beyond $-8$: found on sweep 5 (to $-32$) after $2(1 + \cdots + 16) = 62$, total **71** (ratio 7.9). $d = -33$ lies beyond $-32$: found on sweep 7 after $2(1 + \cdots + 64) = 254$, total **287** (ratio 8.7).
3. A strategy goes right to 1, left to 1, right to 2, left to 2, right to 3, … (turning points $\pm j$). Show it is not competitive.
   **Solution.** To find $d = -n$ it completes the round trips to $1, 1, 2, 2, \ldots, n-1, n-1$ and $n$ on the right: roughly $2 \cdot 2(1 + \cdots + (n-1)) + 2n + n = 2n^2 + n$. The ratio is about $2n + 1$, unbounded.
4. Show that the doubling strategy makes $O(\lg |d|)$ turns and explain why that matters for a robot whose turns are expensive.
   **Solution.** The target is found by the first sweep whose turning point exceeds $|d|$ on the right side, i.e. by sweep $\lceil \lg |d| \rceil + 1$ at the latest, so turns $\le \lg |d| + 2$. If each turn costs a constant $c$, the extra cost $O(c \lg |d|)$ is $o(|d|)$ and does not change the ratio.
