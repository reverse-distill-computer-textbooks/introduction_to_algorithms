# PRAM Algorithms

## Introduction
Long before multi-core `spawn`/`sync` replaced it in CLRS 3e, the **1st edition (1990, Ch. 30)** taught **PRAM (Parallel Random-Access Machine)** algorithms—an idealized model where $p$ processors execute in synchronous lockstep sharing one giant memory. Studying PRAM teaches you fundamental building blocks still used inside GPU shaders and distributed frameworks today: **pointer jumping**, **parallel prefix scans**, **Euler tours on trees**, and **symmetry breaking**.

**Learning outcomes.** After this page you should be able to:
- define the PRAM, its EREW / CREW / CRCW variants and the CRCW write-conflict rules, and say which variant an algorithm needs;
- measure an algorithm by time, processors and work, and decide whether it is work-efficient;
- apply pointer jumping, parallel prefix and the Euler-tour technique, with correctness invariants and $O(\lg n)$ time bounds;
- explain how concurrency changes what is possible (finding roots, maximum, broadcasting) and how stronger models are simulated by weaker ones;
- use Brent's theorem to trade processors for time, and explain how symmetry breaking (deterministic coin tossing, random mate) yields work-optimal list algorithms.

## What Problem Is It Solving?
When $n$ elements sit in a linked list or tree, a sequential CPU walks one pointer at a time in $\Theta(n)$ steps. PRAM asks: if we assign **one processor per node**, how fast can we compute global answers across chains, forests, and trees?
- Find distance to the end of a linked list ([List Ranking](#/list_ranking)) or roots of a forest ([Pointer Jumping](#/pointer_jumping)) in $O(\lg n)$ time.
- Compute running sums/prefixes on lists and arrays ([Parallel Prefix](#/parallel_prefix), [Work-Efficient List Prefix](#/symmetry_breaking)).
- Compute tree properties like vertex depth or subtree sizes without recursion ([Euler-Tour Technique](#/euler_tour_technique)).
- Break ties symmetrically without global coordination ([CRCW Maximum](#/crcw_maximum), [Deterministic 6-Coloring / Symmetry Breaking](#/symmetry_breaking)).

```mermaid
flowchart TD
  M{"Memory Access Model"} --> EREW["EREW (Exclusive Read / Write)\nMost realistic, no concurrent access"]
  M --> CREW["CREW (Concurrent Read, Exclusive Write)\nBroadcast allowed"]
  M --> CRCW["CRCW (Concurrent Read & Write)\nConstant-time tricks (e.g. O(1) max)"]
```

## The PRAM model
* **Machine.** Processors $P_0, \dots, P_{p-1}$, each a RAM with private registers, share one global memory. All processors execute the same program (each knows its own index) in **synchronous steps**. In one step every active processor reads a memory cell, computes, and writes a cell; all reads of a step happen before all writes of that step.
* **Input and output** are in global memory; the algorithm starts with all processors at the first instruction.
* **Costs.** *Time* $t(n)$ = number of synchronous steps; *processors* $p(n)$; *work* (cost) $w(n) = p(n)\cdot t(n)$. Some texts count *operations* actually performed instead of $p \cdot t$; the two coincide when processors are rarely idle.
* **Memory-access variants.**

| variant | concurrent reads | concurrent writes |
|---|---|---|
| EREW | no | no |
| CREW | yes | no |
| CRCW | yes | yes, with a rule: *common* (all writers write the same value), *arbitrary* (some writer wins), *priority* (lowest-index writer wins), *combining* (an associative function of the values is stored) |

An algorithm is "EREW" if it never performs two accesses to one cell in the same step. Each variant can run every algorithm of the variants above it in this table, so EREW ⊆ CREW ⊆ CRCW in power, and among CRCW rules common ⊆ arbitrary ⊆ priority.

**How a PRAM step looks in pseudocode.** "for each $i$, in parallel: $x[i] \leftarrow x[i] + x[i-1]$" means every processor reads both operands from the **old** state, then all write. A serial simulation must copy the old values first — every implementation in this section does so.

## Relative power: what concurrency buys
| problem | EREW | CREW | common CRCW |
|---|---|---|---|
| broadcast one value to $n$ processors | $\Theta(\lg n)$ (doubling copies) | $O(1)$ | $O(1)$ |
| roots of a forest of height $h$ | $\Omega(\lg n)$ | $O(\lg h)$ ([pointer jumping](#/pointer_jumping)) | $O(\lg h)$ |
| maximum / OR of $n$ values | $\Theta(\lg n)$ | $\Theta(\lg n)$ | $O(1)$ with $n^2$ processors ([CRCW maximum](#/crcw_maximum)) |
| list ranking, prefix | $O(\lg n)$ | $O(\lg n)$ | $O(\lg n)$ (slightly faster bounds exist) |

**Separating EREW from CREW.** In an EREW step a value stored in $k$ cells can be copied into at most $k$ more cells (each cell is read by at most one processor), so the number of cells holding a given value at most doubles. If $n$ nodes must all learn the identity of a common root, $\Omega(\lg n)$ steps are needed — even when the tree has height 1, where CREW needs a single step.

**Separating CREW from CRCW.** With concurrent writes the maximum takes $O(1)$ steps; on CREW (and EREW) it needs $\Omega(\lg n)$ — a known lower bound (companion material for the CREW case).

**Simulating CRCW on EREW.** One step of a $p$-processor CRCW PRAM (even the priority rule) can be simulated on a $p$-processor EREW PRAM in $O(\lg p)$ time:
1. every processor writes a request (address, processor index) into its own cell;
2. the requests are **sorted** by address, then index, in $O(\lg p)$ EREW time (a parallel merge sort with $p$ processors achieves this);
3. the first request of each address group is the "winner"; it performs the write (priority rule) or the read;
4. values read are copied back to all processors in the group by a segmented doubling broadcast, $O(\lg p)$, and returned to the requesting processors.
So the gap between the strongest and weakest PRAM is at most a logarithmic factor in time with the same number of processors; FAST-MAX simulated this way runs in $O(\lg n)$ on an EREW PRAM, consistent with the lower bound.

## Work, work-efficiency and Brent's theorem
* An algorithm is **work-efficient** (work-optimal) if its work is $O(T^*(n))$, where $T^*$ is the best serial running time. Pointer-jumping list ranking ($\Theta(n\lg n)$ work) and FAST-MAX ($\Theta(n^2)$) are not; the up-down prefix ($\Theta(n)$) and randomized list prefix ($O(n)$ expected) are.
* **Brent's theorem** (scheduling with fewer processors). In the PRAM setting it is usually stated for combinational circuits: a circuit of bounded fan-in with $s$ gates and depth $d$ can be evaluated by a $p$-processor CREW PRAM in $O(s/p + d)$ time (concurrent reads handle large fan-out). More generally, an algorithm that performs $W$ operations in $T$ parallel steps runs on $p$ processors in $O(W/p + T)$ time, **provided** the processors can be assigned to the operations of each step cheaply. Proof idea: step $i$ has $W_i$ operations and takes $\lceil W_i/p \rceil \le W_i/p + 1$ time; summing gives $W/p + T$.
* **Consequence.** A work-efficient algorithm with time $T$ runs with only $p = W/T$ processors in time $O(T)$: with $W = \Theta(n)$ and $T = \Theta(\lg n)$, $p = n/\lg n$ suffices, and then $p \cdot t = O(n)$ — optimal. A non-work-efficient algorithm cannot be rescued this way: pointer jumping with $n/\lg n$ processors takes $\Theta(\lg^2 n)$ time.

The same theorem underlies the fork-join greedy bound $T_P \le T_1/P + T_\infty$ of the [parallel algorithms overview](#/topic/parallel) and [greedy scheduling](#/brent_scheduling): PRAM "work" and "time" correspond to $T_1$ and $T_\infty$.

## The core techniques and how they connect
```mermaid
flowchart TB
  PJ["Pointer jumping\nnext ← next[next]"] --> LR["List ranking\nO(lg n), Θ(n lg n) work"]
  PJ --> FR["Roots of a forest\nO(lg h), needs CREW"]
  LR --> LP["List prefix / array prefix\nany associative ⊗"]
  LP --> ET["Euler tour on trees\ndepth, preorder, subtree size"]
  SB["Symmetry breaking\ncoin tossing / random mate"] --> WE["Work-efficient list prefix\nO(lg n) time, O(n) work"]
  WE --> ET
  CW["Concurrent writes"] --> MX["O(1) maximum, O(lg lg n) with n procs"]
```
1. **Pointer jumping** doubles the distance each pointer covers: $\lceil \lg n \rceil$ rounds turn any list into "everyone points at the end". Carrying values along gives [list ranking](#/list_ranking) and list prefix.
2. **Parallel prefix** over any associative operator ([parallel prefix](#/parallel_prefix)): doubling for speed, up-down sweeps for work efficiency. It powers carry-lookahead addition ([carry-lookahead adder](#/carry_lookahead_adder)), radix sort, compaction and linear recurrences.
3. **Euler tour** ([Euler-tour technique](#/euler_tour_technique)) flattens a tree into a list of $2(n-1)$ arcs with an $O(1)$-time successor rule, so tree questions become list-prefix questions.
4. **Symmetry breaking** ([symmetry breaking](#/symmetry_breaking)) picks non-adjacent objects to splice out, either deterministically in $O(\lg^* n)$ rounds (deterministic coin tossing) or with random coins, which makes list ranking work-optimal.

## Algorithms & Trade-Offs

| Algorithm | PRAM Model | Parallel Time | Total Work ($p \cdot T$) | Key Trade-Off |
|---|---|---|---|---|
| [List Ranking](#/list_ranking) & [Pointer Jumping](#/pointer_jumping) | EREW (lists); CREW (roots of a forest) | $O(\lg n)$ ($O(\lg h)$ for forests) | $\Theta(n \lg n)$ | Each step jumps `next = next[next]`, halving distance exponentially in $\lg n$ rounds; **not work-optimal** because $\Theta(n \lg n)$ exceeds the $\Theta(n)$ sequential cost by a $\lg n$ factor. In a forest, siblings read the same parent cell, so concurrent reads are needed. |
| [Parallel Prefix](#/parallel_prefix) (on list vs. array) | EREW | $O(\lg n)$ | $\Theta(n \lg n)$ (pointer jumping) | Easy $O(\lg n)$ time even on unordered linked lists without contiguous indices. |
| [Randomized List Prefix](#/symmetry_breaking) | EREW | $O(\lg n)$ exp. | $\Theta(n)$ **work-optimal!** | Randomly marks an independent set to splice out nodes until only $O(n/\lg n)$ nodes remain, then runs pointer jumping—eliminates the $\lg n$ work penalty! |
| [CRCW Maximum](#/crcw_maximum) ($O(n^2)$ procs vs. doubly-log tree) | Common CRCW | **$O(1)$** vs. $O(\lg \lg n)$ | $\Theta(n^2)$ vs. $\Theta(n \lg \lg n)$ | Using $n^2$ processors compares all pairs in constant $O(1)$ parallel time! Dropping processors to $n$ pays a tiny $O(\lg \lg n)$ slowdown via a doubly logarithmic tree ($\sqrt n$ groups of $\sqrt n$, solved recursively, then one all-pairs step). |
| [Euler-Tour Technique](#/euler_tour_technique) | EREW | $O(\lg n)$ | $O(n \lg n)$ | Converts any rooted/unrooted tree into a single flat Euler cycle of directed edges so tree depth, parent pointers, and postorder numbering reduce to parallel prefix sums. |
| [6-Coloring & Symmetry Breaking](#/symmetry_breaking) | EREW | $O(\lg^* n)$ rounds | $O(n \lg^* n)$ | Deterministic coin-tossing looks at the lowest differing bit between each node's color and its neighbor's color—shrinks an $n$-coloring to 6 colors in $O(\lg^* n)$ steps (and $\lg^* n \le 5$ for any realistic $n$)! |

## Quick Rules of Thumb for CS Students
- **EREW vs. CRCW trade-off:** Stronger models like Common CRCW make impossible-looking bounds possible ($O(1)$ max!), but simulate them on weaker hardware and every concurrent conflict adds an $O(\lg p)$ routing slowdown.
- **Always check Work = $p \times T$:** An $O(\lg n)$-time algorithm that uses $n^2$ processors is *not* faster overall than an $O(n)$ sequential program unless you genuinely have $p \gg n$ spare processors.
- **Why $\lg^* n$ is practically constant:** Iterated logarithm $\lg^* n$ is $\le 5$ for every $n \le 2^{65536}$, which is why deterministic symmetry breaking runs in near-constant parallel rounds.
- **Read old, write new:** every synchronous step reads the state from before the step; write your invariants in terms of "after round $k$".

## Polylogarithmic time and the class NC (companion material)
The PRAM gives a precise meaning to "efficiently parallelizable". **NC** is the class of problems solvable on a PRAM in polylogarithmic time, $O(\lg^k n)$, with a polynomial number of processors (equivalently, by uniform circuits of polynomial size and polylogarithmic depth). Everything on this page is in NC: list ranking, prefix, tree depths, maximum, sorting. The variant barely matters here, since the CRCW-to-EREW simulation costs only an $O(\lg p)$ factor.

NC ⊆ P, and it is widely believed that NC ≠ P. Problems that are **P-complete** under suitable reductions — for example evaluating a Boolean circuit given gate by gate (the circuit value problem) or computing the lexicographically first maximal independent set of a graph — are therefore believed to have no polylogarithmic-time parallel algorithm. Contrast this with the MIS of a *list*, which deterministic coin tossing finds in $O(\lg^* n)$ time: what the problem asks for (any MIS versus the lexicographically first one) makes the difference.

Two cautions for exam answers: NC says nothing about work efficiency (an NC algorithm may use $n^3$ processors), and P-completeness is evidence, not proof, of inherent sequentiality.

## Worked example: depths in a tree, end to end
Tree with root 0 and children $0:\{1,2,3\}$, $1:\{4,5\}$, $3:\{6\}$, $5:\{7\}$ ($n = 8$).
1. **Arcs and successors** (EREW, $O(1)$ time, $2(n-1) = 14$ processors). Each arc $(u \to v)$ looks up the neighbour after $u$ in $v$'s list. The tour starting at $0{\downarrow}1$ is
   $0{\downarrow}1,\ 1{\downarrow}4,\ 4{\uparrow}1,\ 1{\downarrow}5,\ 5{\downarrow}7,\ 7{\uparrow}5,\ 5{\uparrow}1,\ 1{\uparrow}0,\ 0{\downarrow}2,\ 2{\uparrow}0,\ 0{\downarrow}3,\ 3{\downarrow}6,\ 6{\uparrow}3,\ 3{\uparrow}0$.
2. **Weights** $+1$ down, $-1$ up, and **list prefix** by pointer jumping: $\lceil \lg 14 \rceil = 4$ rounds. Prefixes: $1,2,1,2,3,2,1,0,1,0,1,2,1,0$.
3. **Read off** depth$(v)$ at the arc entering $v$: depths $[0,1,1,1,2,2,2,3]$ for vertices $0..7$.
Cost: $O(\lg n)$ time with $O(n)$ processors, $\Theta(n\lg n)$ work with pointer jumping; replacing step 2 by the randomized work-efficient list prefix brings the work to $O(n)$ with $n/\lg n$ processors. (The repository's Euler-tour demo reproduces these depths and the 4 rounds.)

## Common mistakes / exam traps
1. Forgetting that siblings share a parent: root finding by pointer jumping needs **CREW**, while list ranking is EREW.
2. Confusing time with work: $O(\lg n)$ time with $n$ processors is $\Theta(n\lg n)$ work, which is worse than the serial $\Theta(n)$.
3. Updating in place during a synchronous step (serial-simulation bug): reads must see the old values.
4. Applying Brent's theorem to an algorithm that is not work-efficient and expecting optimal work.
5. Using $\le$ instead of $<$ in FAST-MAX, which eliminates every copy of the maximum.
6. Saying deterministic coin tossing takes $O(1)$ rounds: it is $O(\lg^* n)$ (tiny, but not constant).
7. Assuming a concurrent-write algorithm works on "arbitrary" CRCW only if all writers agree — it is the *common* rule that requires agreement; arbitrary and priority accept differing values.
8. Ranking from the head versus the tail: know which convention a question uses.

## Cheat sheet
| technique | model | time | processors | work |
|---|---|---|---|---|
| list ranking (pointer jumping) | EREW | $\lceil \lg n \rceil$ rounds | $n$ | $\Theta(n\lg n)$ |
| roots of a forest | CREW | $\lceil \lg h \rceil$ rounds | $n$ | $\Theta(n\lg h)$ |
| prefix by doubling | EREW | $\lceil \lg n \rceil$ | $n$ | $n\lg n - n + 1$ operations ($n = 2^m$) |
| prefix by up-down sweeps | EREW | $2\lg n$ | $n/\lg n$ (blocked) | $\Theta(n)$ |
| Euler tour + prefix | EREW | $O(\lg n)$ | $2(n-1)$ | $\Theta(n\lg n)$, or $O(n)$ work-efficiently |
| FAST-MAX | common CRCW | 2–3 steps | $n^2$ | $\Theta(n^2)$ |
| doubly log max | common CRCW | $O(\lg\lg n)$ | $n$ | $O(n\lg\lg n)$ |
| 6-coloring of a list | EREW | $O(\lg^* n)$ | $n$ | $O(n\lg^* n)$ |
| 6 → 3 colors, 3 colors → MIS | EREW | 3 + 3 rounds | $n$ | $O(n)$ |
| randomized list prefix | EREW | $O(\lg n)$ expected | $n/\lg n$ | $O(n)$ expected |
| CRCW → EREW simulation | — | $O(\lg p)$ slowdown | same $p$ | — |

Key formulas: work $= p \cdot t$; Brent: $t_p = O(W/p + T)$; coin tossing: $c' = 2k + \text{bit}_k(c)$, bits $b \mapsto 1 + \lceil \lg b \rceil$; random mate removes each interior object with probability $1/4$; $\lg^* 65536 = 4$, $\lg^* 2^{65536} = 5$.

## Practice problems
1. **Broadcast.** On an EREW PRAM, copy the value in cell $B[0]$ into $B[0..n-1]$. Give an algorithm and its time; prove that it is optimal.
   **Solution.** Doubling: in round $k$ (from 0), processors $i$ with $2^k \le i < 2^{k+1}$ (and $i < n$) set $B[i] \leftarrow B[i - 2^k]$; each source cell is read by one processor. After $\lceil \lg n \rceil$ rounds all cells hold the value. Optimal: on EREW the number of cells holding the value at most doubles per step, so $\lceil \lg n \rceil$ steps are necessary. On CREW one step suffices.

2. **Which model?** For each step say the weakest PRAM variant it needs: (a) every processor $i$ reads $A[0]$; (b) processor $i$ sets $B[A[i]] \leftarrow 1$ for an arbitrary integer array $A$; (c) processor $i$ sets $C[i] \leftarrow C[i] + C[i-1]$.
   **Solution.** (a) CREW (concurrent reads). (b) Common CRCW: several $i$ may have the same $A[i]$, but they all write 1. (c) EREW only if the reads of $C[i-1]$ and $C[i]$ are scheduled so no cell is read twice in one step; formally processors $i$ and $i+1$ both read $C[i]$, so either split the step into two sub-steps (odd/even) or call it CREW.

3. **Work check.** Pointer-jumping list ranking on $n = 2^{20}$ objects with one processor per object: number of rounds, work, and the ratio to the serial cost.
   **Solution.** 20 rounds, work $\approx 20 \cdot 2^{20} \approx 2.1 \times 10^7$ processor-steps versus about $2^{20} \approx 10^6$ serial steps: a factor of 20 more work.

4. **Brent.** An algorithm performs $W = n\lg n$ operations in $T = \lg n$ steps. Bound its time on $p = n/\lg^2 n$ processors and decide whether it is work-optimal for a problem whose serial time is $\Theta(n)$.
   **Solution.** $t = O(W/p + T) = O(\lg^3 n + \lg n) = O(\lg^3 n)$. Work $p \cdot t = O(n\lg n)$, a $\lg n$ factor above serial: not work-optimal, however few processors are used.

5. **Sum with $p$ processors.** Show how to add $n$ numbers on an EREW PRAM in $O(n/p + \lg p)$ time, and give the largest $p$ for which the work stays $O(n)$.
   **Solution.** Each processor sums a block of $\lceil n/p \rceil$ numbers serially, then a binary tree combines the $p$ partial sums in $\lceil \lg p \rceil$ rounds. Work $p \cdot (n/p + \lg p) = n + p\lg p$, which is $O(n)$ iff $p\lg p = O(n)$, i.e. $p = O(n/\lg n)$.

6. **Simulation cost.** Simulate FAST-MAX on an EREW PRAM with the sorting-based simulation. What time and work result, and how does that compare with the binary-tree maximum?
   **Solution.** FAST-MAX has $O(1)$ steps with $p = n^2$ processors; each simulated step costs $O(\lg p) = O(\lg n)$, so $O(\lg n)$ time with $n^2$ processors, work $\Theta(n^2\lg n)$. The EREW tree achieves the same time with $n/2$ processors and $\Theta(n)$ work, so the simulation is far worse — strong-model algorithms need not translate into good weak-model ones.

7. **Euler-tour budget.** For a tree with 1000 vertices, how many arcs does the tour have, how many pointer-jumping rounds does the prefix need, and what is the work compared with a serial DFS?
   **Solution.** $2 \cdot 999 = 1998$ arcs; $\lceil \lg 1998 \rceil = 11$ rounds; about $1998 \cdot 11 \approx 22\,000$ arc-updates versus about $2000$ serial steps — 11 times the work, in exchange for 11 rounds instead of about 2000 steps.

8. **Coin tossing by hand.** A list has colors $5 \to 12 \to 7 \to 0$ (tail 0). Apply one round of deterministic coin tossing.
   **Solution.** $5 = 0101$ vs $12 = 1100$: differ first at bit 0, bit 0 of 5 is 1, so $c' = 1$. $12$ vs $7 = 0111$: differ first at bit 0, bit 0 of 12 is 0, so $c' = 0$. $7$ vs tail $0$: lowest 1-bit of 7 is bit 0, bit is 1, so $c' = 1$. New list $1 \to 0 \to 1 \to 0$: proper, and already within $\{0..5\}$.

9. **Iterated logarithm.** Compute $\lg^* n$ for $n = 10^6$ and for $n = 2^{100}$.
   **Solution.** $10^6 \to \lg 10^6 \approx 19.9 \to 4.32 \to 2.11 \to 1.08 \to 0.11$: five applications to reach $\le 1$, so $\lg^* 10^6 = 5$. $2^{100} \to 100 \to 6.64 \to 2.73 \to 1.45 \to 0.54$: also 5.

10. **Random mate.** In one round of random-mate contraction on a list of 1002 objects, what is the expected number of objects spliced out? After how many rounds is the expected number of interior objects below $1000/\lg 1000 \approx 100$?
    **Solution.** The 1000 interior objects are each removed with probability $1/4$: 250 expected. Interior survivors after $k$ rounds: $1000\,(3/4)^k < 100 \iff (3/4)^k < 0.1 \iff k > \ln 10 / \ln(4/3) \approx 8.0$, so $k = 9$ rounds ($1000 \cdot 0.75^8 \approx 100.1$, $1000 \cdot 0.75^9 \approx 75.1$).
