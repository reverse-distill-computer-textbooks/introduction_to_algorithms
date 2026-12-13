# Inventory Planning

## What it is
The Rinky Dink Company makes machines whose monthly demand `d_i` is known `n` months ahead; `D = Σ d_i`. A full-time staff can build up to `m` machines per month; building more requires part-time labour at `c` dollars per extra machine. Unsold machines at the end of a month cost `h(j)` for `j` machines in stock (`h` non-decreasing). Problem 15-11 asks for a production plan of minimum cost, in time polynomial in `n` and `D`.

**Precise model.** Start with 0 machines in stock. In month $i$ produce $x_i \ge 0$ machines; demand $d_i$ must be met from stock plus production, so the end-of-month stock $s_i = s_{i-1} + x_i - d_i$ must satisfy $s_i \ge 0$ (no backorders), with $s_0 = 0$. Month $i$ costs $c \cdot \max(0, x_i - m) + h(s_i)$; full-time labour is a fixed cost and is ignored. Minimise $\sum_{i=1}^n \big(c \max(0, x_i - m) + h(s_i)\big)$. Since nothing is ever needed beyond total demand, $0 \le s_i \le D$ is enough.

## How it works
**Optimal substructure:** the best plan for the first `i` months that ends with `j` machines in stock is built from the best plan for `i−1` months ending with `j′` machines, plus this month's production `x = j + d_i − j′ ≥ 0`.

`F[i, j] = min_{j′} ( F[i−1, j′] + c·max(0, x − m) + h(j) )` with `x = j + d_i − j′`.

The state space has `n(D+1)` entries and each takes `O(D)` to evaluate: `O(n D²)` time. The answer is `min_j F[n, j]` (stock after the last month is never useful, so `j = 0` is optimal), and back-pointers give the plan.

```mermaid
flowchart LR
  A["month 1: stock 0..D"] --> B["month 2: stock 0..D"] --> C["…"] --> Z["month n"]
  note["edge cost: overtime c·max(0, x−m) + holding h(stock)"] -.-> B
```

Base case: $F[0, 0] = 0$ and $F[0, j] = \infty$ for $j > 0$ (we start with an empty warehouse).

### Pseudocode
```text
PLAN-PRODUCTION(d[1..n], m, c, h)
  D = d[1] + ... + d[n]
  F[0,0] = 0;  F[0,j] = ∞ for j = 1..D
  for i = 1 to n
      for j = 0 to D                        // stock at the end of month i
          F[i,j] = ∞
          for j' = 0 to D                   // stock at the end of month i-1
              x = j + d[i] - j'             // production this month
              if x >= 0 and F[i-1,j'] < ∞
                  cost = F[i-1,j'] + c·max(0, x - m) + h(j)
                  if cost < F[i,j]: F[i,j] = cost;  from[i,j] = j'
  j = argmin_j F[n,j]                       // 0 when h(0) is the smallest holding cost
  for i = n downto 1: x[i] = j + d[i] - from[i,j];  j = from[i,j]
  return F[n, final j], x[1..n]
```

## Correctness
**Optimal substructure.** Take an optimal plan for months $1..i$ that ends with stock $j$. Its first $i-1$ months end with some stock $j'$ and form a valid plan for months $1..i-1$; this month's production is forced: $x_i = j + d_i - j'$. If the first $i-1$ months did not cost the minimum $F[i-1, j']$, replacing them by a cheaper plan ending with the same stock $j'$ leaves month $i$ unchanged (its cost depends only on $j'$, $j$ and $d_i$) and lowers the total. Hence the recurrence. The state must include the stock level because month $i$'s cost depends on it — a plan that is cheapest for months $1..i-1$ overall may end with the "wrong" stock.

**Why final stock 0.** With non-negative, non-decreasing $h$, take a plan ending with stock $j > 0$ and remove $j$ machines from the most recently produced ones. The removed machines were never sold, so every stock level stays $\ge 0$ and none increases; production in each month only decreases, so overtime never rises, and holding never rises because $h$ is non-decreasing. So $\min_j F[n,j] = F[n,0]$ whenever $h(0) = 0$ is the minimum.

**Invariant.** After iteration $i$, $F[i, j]$ is the minimum cost of months $1..i$ ending with stock $j$, for all $j$; it uses only row $i-1$, which is correct by induction.

## Running time
$n(D+1)$ states, $D+1$ predecessors each: $\Theta(nD^2)$ time, $\Theta(nD)$ space (needed for the back-pointers; two rows suffice for the cost alone). This is polynomial in $n$ and $D$ but **pseudo-polynomial** in the input size, since $D$ is a number. A simple refinement restricts $j$ to the remaining demand $d_{i+1} + \dots + d_n$, because stock beyond that is never sold.

## Worked example
Three months (my own): demand $d = 1, 3, 1$; capacity $m = 2$; overtime $c = 4$ per machine; holding $h(j) = j$ (\$1 per machine per month); $D = 5$.

```text
 F[i,j]   j=0  1  2  3  4  5
 i=0        0  ∞  ∞  ∞  ∞  ∞
 i=1        0  1  6 11 16 21
 i=2        1  6 11 16 21 26
 i=3        1  2  7 12 17 22
```
Row 1 from $F[0,0]$: $F[1,1]$ produces 2 (no overtime) and holds 1: cost 1; $F[1,2]$ produces 3 (1 overtime, \$4) and holds 2: cost 6.
$F[2,0]$: from $j' = 0$ produce 3: $0 + 4 + 0 = 4$; from $j' = 1$ produce 2: $1 + 0 + 0 = 1$; from $j' = 2$ produce 1: $6 + 0 = 6$. Minimum **1**.
$F[3,0]$: from $j' = 0$ produce 1: $1 + 0 = 1$; from $j'=1$ produce 0: $6$. Minimum **1**.

Plan: produce 2, 2, 1 (stock 1, 0, 0), total cost \$1 — building one machine early is cheaper than one overtime machine in month 2. Producing exactly the demand (1, 3, 1) costs \$4. ✓

## Complexity
`O(n·D²)` time, `O(n·D)` space; with convex costs a faster greedy/flow solution exists.

## When to use it
Production planning, supply-chain lot sizing (the Wagner–Whitin problem), battery/storage scheduling, and capacity planning with carry-over costs.

The DP is a shortest path through a layered DAG (layer $i$ = month, vertex = stock level), like [assembly-line scheduling](#/assembly_line_scheduling) with many stations per line; compare [min-cost flow](#/min_cost_flow) for the convex-cost formulation.

## In this implementation
`plan` returns cost and monthly production; `evaluate` replays any plan. Tests compare with an exhaustive recursion on random small instances and check that free storage levels the production at regular capacity (no overtime).

`plan(demand, capacity, overtime, hold)` requires a holding table `hold[0..D]` with `hold[0] = 0`, fills `F` exactly as in the pseudocode with stock levels $0..D$, and `evaluate` returns `None` for a plan that ever leaves negative stock.

## Exam traps
- The state needs the stock level; "months so far" alone loses the information that determines next month's cost.
- Production is determined by consecutive stock levels: $x = j + d_i - j'$, and it must be non-negative.
- Overtime is charged on $x - m$ only when positive; producing less than $m$ earns nothing back.
- $O(nD^2)$ is pseudo-polynomial; doubling all demands doubles $D$ and quadruples the $D^2$ factor.
- Ending with surplus stock is never better (with $h \ge 0$ non-decreasing), so the answer is $F[n,0]$.

## Practice problems
1. Demand 2, 4, 1; capacity 3; overtime \$5 per machine; holding $h(j) = 3j$. Find the optimal plan.
   **Solution.** Month 2 needs 4 > 3. Option A: produce exactly the demand, 1 overtime machine: \$5. Option B: produce 3 in month 1, hold 1 (\$3), then 3 in month 2 and 1 in month 3: \$3. Holding two or more machines only adds cost. Optimum **\$3**, plan 3, 3, 1.
2. In problem 1, how high must the holding cost per machine be before overtime becomes the better choice?
   **Solution.** Building early costs $h(1)$; overtime costs $c = 5$. Overtime wins when $h(1) > 5$ (they tie at 5).
3. How many states $(i, j)$ and transitions does the DP use for $n = 12$ months and $D = 240$?
   **Solution.** $12 \times 241 = 2892$ states (plus row 0), each with 241 predecessors: about $12 \times 241^2 \approx 6.97 \times 10^5$ transitions.
4. Explain why restricting $j$ in month $i$ to at most $d_{i+1} + \dots + d_n$ does not lose optimality.
   **Solution.** Machines in stock after month $i$ can only be sold to later demand. Any stock above the remaining demand is never sold, so producing fewer of them earlier never increases overtime and strictly reduces or keeps the holding cost (as $h$ is non-decreasing).
5. If there were no capacity limit cost ($c = 0$) but holding is positive for $j > 0$, what is the optimal plan?
   **Solution.** Produce exactly $d_i$ each month: stock is always 0, so holding cost is $h(0) = 0$ and there is no overtime charge. Total cost 0.
