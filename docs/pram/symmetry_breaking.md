# PRAM Work-Efficient Prefix & Symmetry Breaking

## What it is
Two classic 1st-edition EREW PRAM symmetry-breaking and list-contraction algorithms: deterministic **coin tossing** 6-coloring in $O(\lg^* n)$ parallel rounds (and $O(1)$-round reduction to 3-coloring / maximal independent set), and **randomized list prefix** achieving $O(n)$ total work in $O(\lg n)$ expected time.

**Why "symmetry breaking".** Contracting a list in parallel means removing many objects at once but never two neighbours. Every object runs the same program on the same local picture, so something must make neighbours act differently: random coins, or distinct labels turned into a small coloring.

**Definitions.** A *proper coloring* of a list gives adjacent objects different colors. An *independent set* contains no two adjacent objects; it is *maximal* (an MIS) if no object can be added. The *iterated logarithm* $\lg^* n$ is the number of times $\lg$ must be applied to $n$ to reach a value $\le 1$: $\lg^* 2 = 1$, $\lg^* 4 = 2$, $\lg^* 16 = 3$, $\lg^* 65536 = 4$, $\lg^* 2^{65536} = 5$.

## How it works
* **`SIX-COLOR`**: Fix the tail node at color `0` and initialize every other node $u$ to $u + 1$. Each synchronous round replaces $c[u]$ with $2k + \text{bit}_k(c[u])$, where $k$ is the lowest bit position where $c[u]$ and $c[\text{next}[u]]$ differ. Because color bit-widths shrink logarithmically each round, all colors fall into $\{0,\dots,5\}$ within $O(\lg^* n)$ steps while preserving $c[u] \ne c[\text{next}[u]]$.
* **`three_color_from_six`**: Because nodes of any single color form an independent set on paths, eliminating colors `5`, `4`, and `3` in three parallel passes recolors every target node to a color in $\{0,1,2\}$ disjoint from its two neighbors.
* **`randomized_list_prefix`**: Flip coins at active nodes, pair heads with tails to splice out about a quarter of active nodes per round until only $O(n / \lg n)$ remain, run [list ranking](#/list_ranking) on the compressed chain, and splice values back in reverse order.

```mermaid
flowchart LR
  C["Initial colors 0..n"] -->|"O(lg* n) rounds"| C6["6-coloring {0..5}"]
  C6 -->|"3 O(1) passes"| C3["3-coloring {0..2}"]
  C3 -->|"3 greedy passes"| MIS["Maximal Independent Set"]
```

## Deterministic coin tossing: why it works
```text
SIX-COLOR(L)                                  // EREW, one processor per object
  for each object u, in parallel: c[u] = distinct initial label (tail: 0)
  while some c[u] >= 6
      for each non-tail object u, in parallel
          k = index of the lowest bit where c[u] and c[next[u]] differ
          c'[u] = 2k + (bit k of c[u])
      c = c'                                  // synchronous update
```
**Properness is preserved.** Let $v = next[u]$ and $w = next[v]$, with $c'[u] = 2k + c[u]_k$ and $c'[v] = 2k' + c[v]_{k'}$. If $c'[u] = c'[v]$, the parities agree and so do the halves: $k = k'$ and $c[u]_k = c[v]_k$. But $k$ was chosen as a bit where $c[u]$ and $c[v]$ **differ** — contradiction. If $v$ is the tail (color 0, never changed), $k$ is the lowest 1-bit of $c[u]$, so $c'[u] = 2k + 1$ is odd and differs from 0.

**Colors shrink fast.** If all colors are $< 2^b$, then $k \le b - 1$ and $c' \le 2(b-1) + 1 = 2b - 1$, so the new colors fit in $\lceil \lg(2b) \rceil = 1 + \lceil \lg b \rceil$ bits. Starting from $b = \lceil \lg(n+1) \rceil$ bits, the bit count follows $b \mapsto 1 + \lceil \lg b \rceil$, which reaches 3 after $O(\lg^* n)$ rounds; with $b = 3$ (colors $< 8$) one more round gives $c' \le 5$. Each round is $O(1)$ time, EREW (object $u$ reads only $c[next[u]]$).

**From 6 to 3 colors.** For $t = 5, 4, 3$ in turn: every object of color $t$ (an independent set, so they do not interfere) recolors itself with the smallest color in $\{0,1,2\}$ not used by its predecessor or successor. Two neighbours block at most two colors, so one is free. Three $O(1)$ rounds.
**MIS from 3 colors.** For $t = 0, 1, 2$ in turn: every object of color $t$ joins the set if neither neighbour has joined. Objects of one color are never adjacent, so no conflicts arise; at the end every object is in the set or has a neighbour in it, so the set is maximal. Three $O(1)$ rounds. In total, an MIS of a list in $O(\lg^* n)$ time — essentially constant, deterministically.

## Randomized work-efficient list prefix
```text
RANDOMIZED-LIST-PREFIX(L, x)                  // values x, operator ⊗ (here +)
  while more than n / lg n objects are active
      every active object flips a fair coin
      for each active u with coin H whose successor v has coin T and is not the tail:
          x[u] = x[u] ⊗ x[v];  next[u] = next[v];  record (v, u);  deactivate v
  compute prefixes of the short active list (pointer jumping)
  undo the splices in reverse order of rounds:
      for each recorded (v, u):  y[v] = y[u];  y[u] = y[u] ⊗ inverse(x[v])
```
* **Independence.** A spliced $v$ has coin T and its predecessor $u$ has H, so $u$ is not spliced in the same round, and $v$'s successor cannot be spliced either (its predecessor $v$ has T). Splices never touch each other: EREW, $O(1)$ time per round.
* **Progress.** An interior object is removed with probability $\Pr[\text{pred is H}] \cdot \Pr[\text{it is T}] = 1/4$, so in expectation $3/4$ of the active objects survive each round. Reaching $n/\lg n$ takes about $\log_{4/3}\lg n = O(\lg\lg n)$ rounds, and the total number of object-rounds is $\sum_k (3/4)^k n = O(n)$ in expectation.
* **Cost.** With $p = n/\lg n$ processors and suitable load balancing (each processor serving about $\lg n$ objects), the contraction takes $O(\lg n)$ expected time; pointer jumping on the remaining $n/\lg n$ objects takes $O(\lg n)$ time and $O(n)$ work; reinsertion mirrors contraction. Total: **$O(\lg n)$ expected time and $O(n)$ work**, matching the serial $\Theta(n)$ — unlike plain pointer jumping ($\Theta(n\lg n)$ work).
* **Reinsertion.** After the splice, $y[u]$ is the prefix through $v$, which is exactly $v$'s answer; $u$'s own answer removes $x[v]$ again. For $+$ that is a subtraction; for an operator without inverses, record $u$'s prefix-relevant value before the splice and recombine instead.

## Worked example
**Coloring** a 12-object list whose initial labels, in list order, are $6, 12, 3, 9, 1, 10, 4, 8, 11, 2, 7, 0$ (tail last, label 0):

| round | colors in list order |
|---|---|
| 0 | 6 12 3 9 1 10 4 8 11 2 7 0 |
| 1 | 3 0 3 7 1 3 5 0 1 0 1 0 |
| 2 | 1 0 4 3 2 3 1 0 1 0 1 0 |
| to 3 colors | 1 0 1 0 2 0 1 0 1 0 1 0 |
| MIS (color 0 first) | positions 2, 4, 6, 8, 10, 12 |

First entry of round 1: $6 = 0110_2$, successor $12 = 1100_2$; they first differ at bit $k = 1$, and bit 1 of 6 is 1, so $c' = 2\cdot1 + 1 = 3$. Second entry: $12$ versus $3 = 0011_2$ differ at bit 0, bit 0 of 12 is 0, so $c' = 0$. Two rounds reach $\{0..5\}$; every row stays proper. (Reproduced with the repository's `six_color_list`, `three_color_from_six` and `mis_from_three_coloring`.)

**Contraction** of $a \to b \to c \to d \to e \to f$ with values $3,1,4,1,5,9$ and coins H T H T T H: $a$ (H) splices $b$ (T): $x[a] = 4$; $c$ (H) splices $d$ (T): $x[c] = 5$; $e$ has T, nothing; $f$ is the tail. Active list $a(4) \to c(5) \to e(5) \to f(9)$ with prefixes $4, 9, 14, 23$. Undo: $y[b] = y[a] = 4$, $y[a] = 4 - 1 = 3$; $y[d] = y[c] = 9$, $y[c] = 9 - 1 = 8$. Result $3,4,8,9,14,23$ — the prefix sums of $3,1,4,1,5,9$.

## Complexity
* Deterministic 6-coloring and 3-coloring: $O(\lg^* n)$ rounds on a list/forest of $n$ nodes.
* Randomized list prefix: $O(n)$ expected total work and $O(\lg n)$ expected parallel time on EREW PRAM.

MIS from a 3-coloring: 3 additional rounds. Work of the coloring: $O(n\lg^* n)$ with $n$ processors. Space $\Theta(n)$ (plus the splice log, $O(n)$ in total).

## When to use it
Whenever an EREW PRAM algorithm needs to break symmetry on anonymous linked lists without worst-case $\Omega(\lg n)$ coloring overhead or $\Theta(n \lg n)$ pointer-jumping work wastage.

Deterministic coin tossing (Cole–Vishkin) is also the basis of deterministic work-optimal list ranking and of distributed algorithms that 3-color rings in $O(\lg^* n)$ rounds; an MIS of a list is exactly a set of non-adjacent objects to splice out. Related pages: [list ranking](#/list_ranking), [parallel prefix](#/parallel_prefix), [PRAM overview](#/topic/pram).

## In this implementation
`six_color_list`, `three_color_from_six`, `mis_from_three_coloring`, and `randomized_list_prefix` simulate synchronous parallel steps deterministically via `crate::common::Rng` and verify proper colorings and exact prefix sums against sequential walks.

Details checked in the Python mirror: tails get color 0 and every other object $u$ starts at $u + 1$; the randomized prefix contracts until at most $\max(n/\lfloor\lg n\rfloor, 2)$ objects remain, walks that short list serially (standing in for pointer jumping) and undoes the splices with subtraction, so it is written for $+$.

## Exam traps
* The new color is $2k + \text{bit}_k(c[u])$ — the position **and** the bit of $u$'s own color; using only $k$ can make neighbours equal.
* The bound is $O(\lg^* n)$ rounds, not $O(\lg n)$ or $O(1)$; but $\lg^* n \le 5$ for all practical $n$.
* Each 6-to-3 recoloring pass must handle one color class at a time; recoloring two classes together can create equal neighbours.
* In random-mate contraction, splicing out *both* of two adjacent objects corrupts the list; the H-then-T rule prevents it.
* Work efficiency comes from stopping contraction at $n/\lg n$ objects, where pointer jumping costs only $O(n)$.

## Practice problems
1. Two adjacent objects have colors $c[u] = 13 = 1101_2$ and $c[v] = 9 = 1001_2$, and $v$'s successor has color $6 = 0110_2$. Compute the new colors of $u$ and $v$.
   **Solution.** $u$ vs $v$: $1101 \oplus 1001 = 0100$, $k = 2$, bit 2 of 13 is 1: $c'[u] = 5$. $v$ vs successor: $1001 \oplus 0110 = 1111$, $k = 0$, bit 0 of 9 is 1: $c'[v] = 1$. Different, as guaranteed.

2. Starting with 64-bit labels, how many bits remain after successive rounds?
   **Solution.** $b \mapsto 1 + \lceil \lg b \rceil$: $64 \to 7 \to 4 \to 3$, then one more round brings all colors below 6. So 4 rounds reach $\{0, \dots, 5\}$.

3. Recolor the 6-colored list $2, 5, 3, 1, 4, 0$ to 3 colors (process colors 5, 4, 3 in turn).
   **Solution.** Color 5 (position 2, neighbours 2 and 3): smallest free is 0, list $2,0,3,1,4,0$. Color 4 (position 5, neighbours 1 and 0): free is 2, list $2,0,3,1,2,0$. Color 3 (position 3, neighbours 0 and 1): free is 2, list $2,0,2,1,2,0$. Proper, colors in $\{0,1,2\}$.

4. Show that in random-mate contraction the expected number of active objects after $k$ rounds is at most $(3/4)^k n + 2$.
   **Solution.** The head and the tail may never be removed; every other active object is removed with probability exactly $1/4$ in each round, independently of the past given the current list. By linearity, the expected number of interior survivors is multiplied by $3/4$ per round, giving $(3/4)^k (n-2) + 2 \le (3/4)^k n + 2$.
