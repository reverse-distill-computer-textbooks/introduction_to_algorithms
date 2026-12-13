# Planning an Investment Strategy

## What it is
You have `$10 000` to invest over ten years among `n` investments whose **return rates `r_{ij}` are known in advance** for every year `j`. Each year you decide where your money sits. Leaving it in the same investment costs a fee `f₁`; moving it costs the larger fee `f₂ > f₁`. Problem 15-10 walks through the DP design: (a) show an optimal strategy keeps *all* money in a single investment each year, (b) show optimal substructure, (c) give the algorithm, (d) show that a cap of `$15 000` per investment destroys optimal substructure.

**Model used on this page (and in the code).** Years $j = 1..y$, investments $i = 1..n$, return factor $r_{ji} > 0$ (e.g. 1.05 for +5%). If the money $M$ sits in investment $i$ during year $j$, the money at the end of the year is $(M - \text{fee}) \cdot r_{ji}$, where the fee is $f_1$ if the money was in the same investment the year before and $f_2$ otherwise. The initial deposit is treated as a move (fee $f_2$). Goal: maximise the money after year $y$.

## How it works
Because money in one investment earns a linear return, a convex combination of strategies is never better than the best pure one — hence (a). With all money in investment `i` during year `j`, let `best[j][i]` be the maximum final money after year `j`:

`best[j][i] = max( (best[j−1][i] − f₁)·r_{ji},  max_{k≠i} (best[j−1][k] − f₂)·r_{ji} )`.

Linearity also gives optimal substructure: more money earlier is never worse later (the recurrence is monotone). Computing `max_{k≠i}` naively costs `O(n)`; keeping the **two best** previous values makes it `O(1)`, so the whole plan costs `O(n·y)`. With a per-investment cap the amount invested affects *which* options are feasible, so the best amount in year `j−1` is no longer simply the largest — optimal substructure fails.

```mermaid
flowchart LR
  y0["start $"] --> a1["year 1: invest i"] --> a2["year 2: stay (f1) or switch (f2)"] --> a3["…"] --> z["final money"]
```
(This module models the initial deposit as a "switch" into the first investment.)

Base case: $\text{best}[1][i] = (M_0 - f_2)\, r_{1i}$ for start money $M_0$. Answer: $\max_i \text{best}[y][i]$.

### Pseudocode
```text
BEST-STRATEGY(M0, r[1..y][1..n], f1, f2)
  for i = 1 to n: best[1][i] = (M0 - f2) · r[1][i]
  for j = 2 to y
      (b1, k1), (b2, k2) = largest and second-largest best[j-1][k], with their k
      for i = 1 to n
          stay   = (best[j-1][i] - f1) · r[j][i]
          (b, k) = (b1, k1) if k1 != i else (b2, k2)      // best "other" investment
          switch = (b - f2) · r[j][i]
          if stay >= switch: best[j][i] = stay;   from[j][i] = i
          else:              best[j][i] = switch; from[j][i] = k
  i = argmax_i best[y][i]
  for j = y downto 1: plan[j] = i;  i = from[j][i]
  return best[y][plan[y]], plan
```

## Correctness
**Monotonicity is the key fact.** For a fixed sequence of choices, the final money is a composition of maps $M \mapsto (M - f)\,r$ with $r > 0$, each strictly increasing in $M$. So if two partial strategies end year $j - 1$ in the same investment, the one with more money is at least as good for every continuation.

**Optimal substructure.** Take an optimal strategy and let it hold investment $i$ in year $j$ and investment $k$ in year $j-1$. Its first $j-1$ years must give the maximum money among strategies ending year $j-1$ in $k$, i.e. $\text{best}[j-1][k]$; otherwise replacing them with a better prefix that also ends in $k$ keeps the same fee for year $j$ and, by monotonicity, yields at least as much money at the end. Hence $\text{best}[j][i]$ is the larger of staying ($k = i$, fee $f_1$) and the best switch ($k \ne i$, fee $f_2$).

**Two-best trick.** $\max_{k \ne i} \text{best}[j-1][k]$ equals the overall maximum unless the maximum is attained only at $k = i$, in which case it is the second-largest value. Keeping the top two (value, index) pairs answers every $i$ in $O(1)$.

**Why all money in one place (sketch).** Splitting money between investments yields, in each year, a weighted average of the returns of the parts (minus fees, which splitting can only multiply). An average is at most the best part, so concentrating everything in the best single plan is never worse.

## Running time
$y \cdot n$ states. Naive switching maximum: $O(n)$ per state, $O(n^2 y)$ total. With the two best: $O(n)$ per year to find them plus $O(1)$ per state, $O(ny)$ total. Space $O(ny)$ for the back-pointers (two rows of values suffice for the final amount).

## Worked example
Two investments, three years (my own): start \$1000, $f_1 = 10$, $f_2 = 50$, return factors

| year | investment 1 | investment 2 |
|---|---|---|
| 1 | 1.10 | 1.20 |
| 2 | 1.30 | 1.00 |
| 3 | 1.00 | 1.25 |

- Year 1: $\text{best}[1][1] = 950 \times 1.10 = 1045$; $\text{best}[1][2] = 950 \times 1.20 = 1140$.
- Year 2, inv. 1: stay $(1045 - 10) \times 1.3 = 1345.50$; switch from 2: $(1140 - 50) \times 1.3 = 1417$ → **1417** (from 2). Inv. 2: stay $(1140 - 10) \times 1.0 = 1130$; switch from 1: $(1045 - 50) \times 1.0 = 995$ → **1130**.
- Year 3, inv. 1: stay $1407 \times 1.0 = 1407$; switch from 2: $1080 \times 1.0 = 1080$ → 1407. Inv. 2: stay $1120 \times 1.25 = 1400$; switch from 1: $1367 \times 1.25 = 1708.75$ → **1708.75**.

Optimal plan: investment 2, then 1, then 2, ending with \$1708.75. Check against all $2^3 = 8$ plans: the next best is 1→1→2 with \$1619.38; staying in investment 2 throughout gives \$1400.00. ✓

## Complexity
`O(n·y)` time with the two-best trick (`O(n²y)` naive), `O(n·y)` space for the strategy.

## When to use it
Planning with known (or forecast) rates, tax-lot and asset-allocation toy models, and as an example of a DP where **linearity** justifies optimal substructure while a nonlinear restriction breaks it.

It is the same layered-DAG pattern as [assembly-line scheduling](#/assembly_line_scheduling) (stay on a line or pay to transfer), but with multiplicative returns.

## In this implementation
`best_strategy` returns the final money and the plan; `simulate` replays any plan. Tests compare with exhaustive search over all `nʸ` plans on 100 random instances.

`best_strategy(start, rates, f1, f2)` indexes `rates[year][investment]`, subtracts the fee before applying the return, keeps the top two previous values per year, and prefers staying on ties, as in the pseudocode.

## Exam traps
- The state must include *which* investment holds the money — the fee for next year depends on it.
- Monotonicity (more money is never worse) is what licenses keeping only the maximum per state; any rule that makes the *amount* affect feasibility or rates (caps, tiered rates) breaks it.
- When computing $\max_{k \ne i}$ from the top two values, compare **indices**, not values: two investments may tie for the maximum.
- Fee then return, or return then fee? Different conventions change the numbers but not the structure; state which one you use.
- The naive algorithm is $O(n^2 y)$, not $O(ny)$.

## Practice problems
1. In the worked example, raise $f_2$ to 300. What is the optimal plan now?
   **Solution.** Year 1 (initial move costs 300): $700 \times 1.1 = 770$, $700 \times 1.2 = 840$. Year 2: inv. 1 stay $760 \times 1.3 = 988$, switch $(840 - 300) \times 1.3 = 702$ → 988; inv. 2 stay $830$, switch $470$ → 830. Year 3: inv. 1 stay $978$, switch $530$ → 978; inv. 2 stay $820 \times 1.25 = 1025$, switch $(988 - 300) \times 1.25 = 860$ → **1025**. Plan: investment 2 all three years.
2. Show that with $f_1 = f_2$ the problem reduces to choosing the best investment independently each year.
   **Solution.** The fee no longer depends on the previous choice, so $\text{best}[j][i] = (\max_k \text{best}[j-1][k] - f)\, r_{ji}$, and the best final money comes from taking $\max_i r_{ji}$ in every year.
3. Given previous-year values 500, 800, 800, 300 (investments 1..4), what "best other" value does the two-best trick use for each $i$?
   **Solution.** Top two: (800, inv. 2) and (800, inv. 3). For $i = 2$ use inv. 3's 800; for $i = 3$ use inv. 2's 800 (the first maximum is excluded only for its own index); for $i = 1, 4$ use 800.
4. How many plans does exhaustive search examine for $n = 5$ investments over $y = 10$ years, and how many state evaluations does the DP make?
   **Solution.** $5^{10} = 9\,765\,625$ plans versus $5 \times 10 = 50$ states, each $O(1)$ with the two-best trick.
5. Suppose instead of a fixed fee, switching costs 2% of the money moved. Does optimal substructure still hold?
   **Solution.** Yes. The year's map becomes $M \mapsto 0.98\,M\,r$, still strictly increasing in $M$, so keeping the maximum per (year, investment) state remains valid.
