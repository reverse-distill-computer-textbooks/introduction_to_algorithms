# Currency Arbitrage

## What it is
Let `R[i][j]` be the number of units of currency `j` you receive for one unit of currency `i`. An **arbitrage opportunity** is a sequence of currencies `c₁, c₂, …, c_k, c₁` with `R[c₁][c₂] · R[c₂][c₃] ⋯ R[c_k][c₁] > 1` — a risk-free profit. Problem 24-3 asks for an efficient algorithm to detect and print one.

**Model.** A complete directed graph with one vertex per currency and an edge $(i,j)$ for each quoted rate $R[i][j]>0$. Converting one unit along a cycle multiplies it by the product of the rates on the cycle. The task is: decide whether some cycle has product $>1$, and if so output one.

## How it works
Products are awkward; logarithms turn them into sums. Give the edge `(i, j)` the weight `w(i,j) = −ln R[i][j]`. Then

`R[c₁][c₂] ⋯ R[c_k][c₁] > 1  ⇔  Σ w < 0`,

so an arbitrage cycle is exactly a **negative-weight cycle** in the currency graph. Run [Bellman–Ford](#/bellman_ford) from a virtual source (all distances start at 0) for `n` rounds; if the `n`-th round still relaxes an edge, the last relaxed vertex is reachable from a negative cycle: step back `n` times along the predecessors to land *on* the cycle and read it off (as in [Exercise 24.1-6](#/bellman_ford)). Time `O(n³)` for a complete table (`O(VE)`).

```mermaid
flowchart LR
  USD -- "×0.78" --> GBP -- "×1.15" --> EUR -- "×1.12" --> USD
  note["product 1.005 > 1 ⇒ sum of −ln < 0 ⇒ negative cycle"] -.-> USD
```
Consistent rates `R[i][j] = pⱼ/pᵢ` (derived from one price vector) telescope to product 1 around every cycle, so they never admit arbitrage.

### Why the transformation is exact
$\ln$ is strictly increasing and turns products into sums, so
$$\prod_{t=1}^{k} R[c_t][c_{t+1}]>1 \iff \sum_{t=1}^{k}\ln R[c_t][c_{t+1}]>0 \iff \sum_{t=1}^{k}\bigl(-\ln R[c_t][c_{t+1}]\bigr)<0 .$$
Weights may be negative (rates above 1), which is why Dijkstra cannot be used.

```text
FIND-ARBITRAGE(R, n)
    for each i, j:  w[i][j] = −ln R[i][j]
    d[i] = 0 and π[i] = NIL for every i            // = virtual source, after its first round
    repeat n times:
        last = NIL
        for each ordered pair (i, j), i ≠ j:
            if d[i] + w[i][j] < d[j] − ε:
                d[j] = d[i] + w[i][j];  π[j] = i;  last = j
        if last == NIL:  return "no arbitrage"     // converged early
    x = last
    repeat n times:  x = π[x]                      // now x lies on a cycle
    cycle = x, π[x], π[π[x]], … until x repeats   // walk back, then reverse
    return reversed cycle
```
**Why walking back $n$ steps lands on the cycle.** The standard negative-cycle extraction argument shows that a vertex still relaxed in round $n$ has a predecessor chain that runs into a cycle of the predecessor graph, and that every cycle of the predecessor graph has negative weight. The chain cannot visit $n+1$ distinct vertices, so after $n$ steps back it is certainly on that cycle; walking $\pi$ from there until the vertex repeats lists the cycle (in reverse).

## Worked example
Three currencies $A,B,C$ with rates (row = from, column = to):

| | A | B | C |
|---|---|---|---|
| A | 1 | 2 | 1.1 |
| B | 0.49 | 1 | 0.6 |
| C | 0.9 | 1.6 | 1 |

Weights $w=-\ln R$ (rounded): $A\to B$ $-0.6931$, $A\to C$ $-0.0953$, $B\to A$ $0.7133$, $B\to C$ $0.5108$, $C\to A$ $0.1054$, $C\to B$ $-0.4700$.

| cycle | product of rates | sum of weights |
|---|---|---|
| $A\to B\to A$ | $2\times0.49=0.98$ | $+0.0202$ |
| $B\to C\to B$ | $0.6\times1.6=0.96$ | $+0.0408$ |
| $A\to C\to A$ | $1.1\times0.9=0.99$ | $+0.0101$ |
| $A\to B\to C\to A$ | $2\times0.6\times0.9=1.08$ | $-0.0770$ |
| $A\to C\to B\to A$ | $1.1\times1.6\times0.49\approx0.862$ | $+0.1480$ |

Exactly one cycle has negative total weight, $-0.0770=-\ln1.08$: converting 100 A → 200 B → 120 C → 108 A gains 8 %. Bellman–Ford reports this cycle (the implementation prints it as $B\to C\to A$, the same cycle with another starting point).

## Complexity
`O(V·E) = O(n³)` for an `n`-currency table.

$n$ rounds over $n(n-1)$ pairs: $\Theta(n^3)$ time; computing the logarithms is $\Theta(n^2)$; tracing the cycle $O(n)$. Space $\Theta(n^2)$ for the weights (or compute them on the fly).

## When to use it
Detecting inconsistencies in exchange-rate or price tables (FX, crypto triangular arbitrage), checking calibration of unit-conversion tables, and as the textbook application of negative-cycle detection and [difference constraints](#/difference_constraints).

Related: the [minimum mean-weight cycle](#/minimum_mean_cycle) finds the cycle with the best *average* gain per trade.

## In this implementation
Floating-point with a `1e-12` tolerance. Tests build consistent tables (no arbitrage allowed), plant a 20 % mispricing (a profitable cycle must be found, with product > 1), and compare detection with exhaustive cycle enumeration on 200 random tables.

## Exam traps
* **Sign of the logarithm:** use $-\ln R$ so that *profitable* means *negative*; $+\ln R$ turns it into a positive-cycle (longest-path) problem that Bellman–Ford does not solve.
* **Detect, don't maximise.** Finding *a* profitable cycle is polynomial; finding the *most* profitable simple cycle is NP-hard (it generalises longest simple cycle).
* **Floating point:** compare with a tolerance $\varepsilon$, or rounding noise creates phantom cycles on consistent tables.
* **Any base of logarithm works**; only the sign and monotonicity matter.

## Practice problems
1. Every trade costs a proportional fee $f$ (you receive $(1-f)R[i][j]$). How do the weights change? Is the cycle above still profitable for $f=1\%$ and for $f=3\%$?
   **Solution.** $w'(i,j)=-\ln R[i][j]-\ln(1-f)$, i.e. add the constant $-\ln(1-f)>0$ per edge. The 3-trade cycle gives $1.08\times0.99^3\approx1.048>1$ (still profitable) and $1.08\times0.97^3\approx0.986<1$ (not). It breaks even at $f=1-1.08^{-1/3}\approx2.53\%$.
2. Prove that rates of the form $R[i][j]=p_j/p_i$ admit no arbitrage, using the weights.
   **Solution.** $w(i,j)=-\ln p_j+\ln p_i=h(i)-h(j)$ with $h=\ln p$. Around any cycle the terms telescope to 0, so no cycle is negative (this is Johnson-style reweighting of the zero graph).
3. With $n=50$ currencies, roughly how many relaxation tests does the algorithm make in the worst case?
   **Solution.** $n$ rounds × $n(n-1)$ pairs $=50\times2450=122\,500$.
4. Why is it enough to start with $d[i]=0$ for all $i$ instead of adding a virtual source?
   **Solution.** Relaxing the $n$ edges out of a virtual source $s$ (weight 0) first gives exactly $d[i]=0$ for every currency. Bellman–Ford is correct for any order of relaxations, so we may start from that state and drop $s$. Every currency is reachable from $s$, so every negative cycle is detectable.
