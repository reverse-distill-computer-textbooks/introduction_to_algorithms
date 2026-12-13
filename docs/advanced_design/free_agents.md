# Signing Free-Agent Players

## What it is
A baseball manager has `X` dollars to spend on `N` positions; for each position several free agents are available, each with a requested **salary** and a **VORP** (value over replacement player). Exactly one player must be signed for every position. Problem 15-12 asks for an algorithm that maximises the total VORP without exceeding the budget.

**Precise statement.** Groups $G_1, \dots, G_N$ (positions); each candidate $p \in G_i$ has an integer salary $s(p) \ge 0$ and a value $v(p)$. Choose exactly one $p_i \in G_i$ for every $i$ with $\sum_i s(p_i) \le X$, maximising $\sum_i v(p_i)$; report "infeasible" if even the cheapest choices exceed $X$. Brute force examines $\prod_i |G_i|$ rosters — $P^N$ with $P$ candidates per position.

## How it works
This is a **multiple-choice knapsack**: from each *group* (position) pick exactly one item. Let `V[i, x]` be the best total VORP using positions `1…i` with total salary at most `x`:

`V[i, x] = max over players p at position i with salary(p) ≤ x of ( V[i−1, x − salary(p)] + vorp(p) )`.

`V[0, x] = 0`; positions with no affordable candidate make a state infeasible. Back-pointers reconstruct who is signed. Like [0-1 knapsack](#/knapsack_01) the cost is pseudo-polynomial in the budget.

```mermaid
flowchart LR
  S["V[0][·] = 0"] --> P1["position 1: one candidate"] --> P2["position 2: one candidate"] --> Pn["position N"] --> R["V[N][X]"]
```

Infeasible states are represented by $-\infty$: $V[i,x] = -\infty$ when no candidate of position $i$ fits with a feasible state of row $i-1$. The answer is $V[N, X]$; if it is $-\infty$, no roster fits the budget.

### Pseudocode
```text
SIGN-PLAYERS(G[1..N], X)
  for x = 0 to X:  V[0,x] = 0
  for i = 1 to N
      for x = 0 to X
          V[i,x] = −∞
          for each candidate p in G[i]
              if s(p) ≤ x and V[i-1, x - s(p)] + v(p) > V[i,x]
                  V[i,x] = V[i-1, x - s(p)] + v(p);  pick[i,x] = p
  if V[N,X] = −∞: return INFEASIBLE
  x = X
  for i = N downto 1                     // reconstruction
      p = pick[i,x];  sign p;  x = x - s(p)
  return V[N,X] and the signed players
```

## Correctness
**Optimal substructure.** Take an optimal roster for positions $1..i$ within budget $x$ and let $p$ be its player at position $i$. The other $i-1$ players form a roster for positions $1..i-1$ within budget $x - s(p)$, and it must be an optimal one: otherwise swapping in a better one would keep the total salary within $x$ and raise the value (cut-and-paste). Trying every candidate $p$ of position $i$ therefore finds $V[i,x]$. Because row $i$ uses only row $i-1$, filling the rows in order is valid.

**Why "at most $x$".** Defining $V[i,x]$ with total salary *at most* $x$ (not exactly $x$) makes $V[i, \cdot]$ non-decreasing in $x$ and means the answer is simply $V[N,X]$ — no final scan over budgets.

**Hardness.** 0-1 knapsack is the special case where every group has two options, "take item $j$" (salary $w_j$, value $v_j$) and "skip it" (salary 0, value 0). So the problem is NP-hard and no polynomial-time algorithm in $\lg X$ is expected; the DP is pseudo-polynomial. The same trick handles a variant in which a position may be left to the current player: add a candidate with salary 0 and VORP 0 to that group.

## Worked example
Budget $X = 7$; my own roster:

| position | candidates (salary, VORP) |
|---|---|
| 1 | a (3, 5), b (1, 2) |
| 2 | c (4, 7), d (2, 3) |
| 3 | e (2, 4), f (1, 1) |

Rows $V[i, 0..7]$ ("–" = infeasible):

```text
V[1] = –  2  2  5  5  5  5  5        (b from x=1, a from x=3)
V[2] = –  –  –  5  5  9  9 12        e.g. V[2,5] = max(V[1,1]+7 (c), V[1,3]+3 (d)) = max(9, 8) = 9
                                     V[2,7] = max(V[1,3]+7, V[1,5]+3) = max(12, 8) = 12
V[3] = –  –  –  –  6  9 10 13        V[3,7] = max(V[2,5]+4 (e), V[2,6]+1 (f)) = max(13, 10) = 13
reconstruct from x = 7: position 3 → e (x = 5); position 2 → c (x = 1); position 1 → b
roster b, c, e: salary 1 + 4 + 2 = 7, VORP 2 + 7 + 4 = 13
```
Brute force over the $2 \cdot 2 \cdot 2 = 8$ rosters confirms 13. With budget 3 the answer is infeasible: the cheapest roster (b, d, f) costs 4.

## Complexity
`O(N·X·P)` for `P` candidates per position; `O(N·X)` space (or `O(X)` for the value alone).

More precisely the time is $O(X \sum_i |G_i|)$, i.e. budget × total number of candidates. For the value alone keep two rows (previous and current). A single row also works if $x$ runs downward and, for each $x$, the maximum over all candidates is computed from the old values before $V[x]$ is overwritten (the old $V[x]$ itself must *not* be kept as an option, since a player must be signed).

## When to use it
Team/portfolio selection under a budget when each slot needs exactly one choice (configurations with one component per category, menu planning, ad slot allocation).

## In this implementation
Tests compare with enumeration of all combinations on 200 random rosters and check that the reported assignment respects the budget and sums to the claimed VORP; an unaffordable roster returns `None`.

`sign_players(positions, budget)` takes a list of candidate lists of `Player(salary, vorp)` and returns `(total VORP, chosen candidate index per position)`, using a large negative sentinel for $-\infty$ and keeping the full `pick` table for reconstruction.

## Exam traps
* "Exactly one per position" is not 0-1 knapsack: a 0-1 DP over all players could sign two shortstops or none. The recurrence must take the max over the candidates *of one group* from the previous row.
* Initialise infeasible states to $-\infty$, not 0; otherwise a position could silently be left empty.
* The running time depends on the numeric budget $X$: polynomial only if $X$ is polynomially bounded in the input size.
* Reconstruction must move from $(i, x)$ to $(i-1, x - s(p_i))$, subtracting the salary of the player just read off; it needs the stored `pick` table (or a recomputation of which candidate achieved the max).

## Practice problems
1. Same roster as the worked example, budget 5. Find the best roster.
   **Solution.** $V[3,5] = \max(V[2,3] + 4, V[2,4] + 1) = \max(9, 6) = 9$ with e; then $x = 3$: $V[2,3] = V[1,1] + 3$ with d; then $x = 1$: b. Roster b, d, e: salary 5, VORP $2 + 3 + 4 = 9$.
2. What is the smallest budget for which the worked-example roster is feasible, and what is the answer there?
   **Solution.** The cheapest candidates are b (1), d (2), f (1): budget 4. $V[3,4] = V[2,3] + 1 = 6$ (b, d, f).
3. Show how any 0-1 knapsack instance with $n$ items and capacity $W$ becomes a free-agent instance, and state the running time the DP then has.
   **Solution.** One position per item with two candidates: (salary $w_j$, VORP $v_j$) and (salary 0, VORP 0); budget $W$. Rosters correspond to subsets of items, salaries to weights. The DP takes $O(W \cdot 2n) = O(nW)$ — the usual knapsack bound.
4. A league has $N = 9$ positions, 10 candidates each, salaries in units of \$100 000 and a budget of \$20 million. How many table cells and candidate checks does the DP perform?
   **Solution.** $X = 200$ units, so $9 \times 201 = 1809$ cells (plus row 0), each checking 10 candidates: about 18 000 checks — versus $10^9$ rosters by brute force.
5. A student computes the value with one array, for each position looping $x$ upward and doing `V[x] = max(V[x], V[x - s(p)] + v(p))` for every candidate $p$. Name two bugs.
   **Solution.** (1) Keeping the old `V[x]` in the max allows signing *nobody* at this position. (2) Looping $x$ upward reads `V[x - s(p)]` values already updated for this position, so two players of the same position can be signed. Fix: compute each new entry from the previous row only (two rows, or a downward loop that takes the max over candidates of old values and overwrites `V[x]` without keeping its old value).
