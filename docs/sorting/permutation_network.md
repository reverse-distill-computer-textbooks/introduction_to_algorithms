# Transposition & Permutation Networks

## What it is
Two parallel oblivious routing/sorting networks from the 1st and 2nd editions' sorting networks chapters (extending [comparison network](#/comparison_network) and [odd-even merge sort](#/odd_even_merge_sort)):
1. **Odd-Even Transposition Sort**: A fixed $\Theta(n)$-depth sorting network alternating even-indexed `(2k, 2k+1)` and odd-indexed `(2k+1, 2k+2)` compare-exchange stages.
2. **Beneš / Waksman Permutation Network**: A rearrangeable 2-switch routing network of depth $2\lg n - 1$ and $\Theta(n \lg n)$ binary switches capable of realizing **every** permutation $\pi \in S_n$ ($n = 2^k$).

A *sorting network* is built from comparators and must sort every input. A *permutation network* is built from **switches**: each 2-input switch is set in advance to pass its inputs straight through or to cross them, and the network must be able to realize every permutation of its `n` inputs for **some** setting of the switches. Choosing the settings for a given permutation is the *routing* problem.

## How it works
* **Odd-even transposition (`odd_even_transposition_sort`)**: Each phase runs disjoint neighbor compare-exchanges in parallel. By the zero-one principle, in worst-case `(0,...,0,1)` or `(1,0,...,0)` a `1` shifts one position per layer, requiring at most $n$ layers to reach sorted order.
* **Beneš routing (`BenesNetwork::from_permutation`)**: For $n = 2m$, pair inputs $(2p, 2p+1)$ into $m$ input switches and outputs $(2q, 2q+1)$ into $m$ output switches, recursively sandwiching two $m$-wire subnetworks (`UPPER` and `LOWER`). Constraints form a degree-2 graph with input edges $(2p, 2p+1)$ and output edges $(i, \pi^{-1}(\pi(i) \oplus 1))$; every cycle is even, so a linear-time **bipartite 2-coloring** assigns each wire to `UPPER` or `LOWER` without contention on any switch.

```mermaid
flowchart LR
  In["Input 2-switches (m pairs)"] -->|"color 0"| Up["Upper Benes (n/2)"]
  In -->|"color 1"| Lo["Lower Benes (n/2)"]
  Up --> Out["Output 2-switches (m pairs)"]
  Lo --> Out
```

### Odd-even transposition sort

```text
TRANSPOSITION-SORT(x[0..n-1])        // n rounds of comparators, 0-based wires
1  for t = 1 to n
2      if t is odd:  comparators (0,1), (2,3), (4,5), ...      // in parallel
3      else:         comparators (1,2), (3,4), (5,6), ...      // in parallel
```

**Why `n` rounds suffice (sketch, 0-1 inputs).** Comparators never let two 1s pass each other, so number the 1s from the right: the `k`-th 1 from the right must end on wire `n − k`. One can show by induction on `k` that from round `k + 1` on, the `k`-th 1 moves one wire to the right in every round until it reaches wire `n − k`: it can only be blocked by the `(k−1)`-th 1, which by then is moving away every round. It has at most `n − k` wires to cover in rounds `k + 1 … n`, so after round `n` every 1 is in place, and by the 0-1 principle the network sorts every input.

**`n` rounds are also necessary** for `n ≥ 3`: the reverse-sorted input `n, n−1, …, 1` needs all `n` rounds (the worked example shows `n = 4`).

### Beneš network and its routing
A Beneš network on `n = 2^k` wires is: a column of `n/2` input switches, two Beneš networks on `n/2` wires (upper and lower), and a column of `n/2` output switches. Input switch `p` sends one of its wires `2p, 2p+1` to the upper subnetwork and the other to the lower one; output switch `q` receives one wire from each subnetwork and delivers them to outputs `2q, 2q+1`. A 2-wire Beneš network is a single switch.

**Routing a permutation π (input `i` must reach output `π(i)`).** Give each input a colour, `UPPER` or `LOWER`, subject to:
1. the two inputs of an input switch get different colours (one wire each way);
2. the two inputs whose destinations share an output switch, $\pi(i)$ and $\pi(i) \oplus 1$, get different colours (the output switch takes one wire from each subnetwork).

Draw a graph on the `n` inputs with an edge for each constraint. Every input has exactly one edge of each type, so the graph is a union of cycles that alternate between the two types, and every cycle has even length. Even cycles are 2-colourable: walk each cycle, alternating colours (the "looping algorithm"). The colours then define a permutation of size `n/2` for each subnetwork, routed recursively, and they fix every input and output switch.

## Worked example
**Transposition sort on `4 3 2 1`** (4 wires):

```text
round 1 (0,1),(2,3):  3 4 1 2
round 2 (1,2):        3 1 4 2
round 3 (0,1),(2,3):  1 3 2 4
round 4 (1,2):        1 2 3 4      all n = 4 rounds were needed
```

**Routing π = [2, 0, 3, 1] on a 4-wire Beneš network** (input 0 → output 2, 1 → 0, 2 → 3, 3 → 1):

```text
constraints  input switches: {0,1}, {2,3}
             output switches: outputs {0,1} come from inputs {1,3}; outputs {2,3} from inputs {0,2}
colouring    0 = UPPER -> 1 = LOWER (switch mate) ; 0's output mate is input 2 -> LOWER
             2's switch mate 3 -> UPPER ; check: 1 and 3 differ (output switch 0) -- consistent
input sw.    switch 0: wire 0 up, wire 1 down  -> straight
             switch 1: wire 3 up, wire 2 down  -> cross
upper half   carries input 0 (to output switch 1) and input 3 (to output switch 0) -> its 2-switch crosses
lower half   carries input 1 (to output switch 0) and input 2 (to output switch 1) -> straight
output sw.   switch 0 gets input 3 from upper (needs output 1) -> cross
             switch 1 gets input 0 from upper (needs output 2) -> straight
result       labels A B C D on inputs 0..3 come out as B D A C   (A at output 2, B at 0, C at 3, D at 1)
```

The network has 6 switches: 2⁶ = 64 settings for 4! = 24 permutations.

## Complexity
* **Odd-even transposition**: Depth $\Theta(n)$ and size $\Theta(n^2)$ comparators; $O(n^2)$ sequential simulation.
* **Beneš network**: Depth $2\lg n - 1$, switches $n \lg n - n/2$, and $O(n \lg n)$ construction + routing time via linear-time DFS 2-coloring at each recursion level.

**Exact counts.** Transposition sort: depth `n`, size $\frac{n(n-1)}{2}$ (`n` rounds averaging `(n−1)/2` comparators). Beneš: depth $D(n) = D(n/2) + 2$ with $D(2) = 1$, so $2\lg n - 1$; switches $B(n) = 2B(n/2) + n$ with $B(2) = 1$, so $n\lg n - n/2$.

**Lower bound for permutation networks.** A network of `s` switches has $2^s$ settings, and it must realize all `n!` permutations, so $s \ge \lg n! = \Omega(n\lg n)$. Its depth is Ω(lg n) too, since each switch column lets an input reach at most twice as many positions. Beneš is therefore optimal up to constant factors in both. (Companion fact: Waksman's refinement fixes one switch per subnetwork and uses $n\lg n - n + 1$ switches.)

| Network | Element | Depth | Size | n = 8 |
|---|---|---|---|---|
| odd-even transposition | comparator | n | n(n−1)/2 | depth 8, 28 comparators |
| odd-even merge sort | comparator | lg n(lg n+1)/2 | Θ(n lg² n) | depth 6, 19 comparators |
| Beneš | switch | 2 lg n − 1 | n lg n − n/2 | depth 5, 20 switches |

## When to use it
Odd-even transposition is simple to lay out on 1D linear systolic arrays; Beneš networks provide optimal $O(\lg n)$ latency nonblocking switch fabrics for multistage interconnection networks and oblivious permutation routing.

Strictly, a Beneš network is *rearrangeably* nonblocking: it can realize any permutation, but adding a new connection may require re-setting switches for existing ones.

## In this implementation
`odd_even_transposition_sort` and `BenesNetwork` (`from_permutation`, `route`, `stage_count`) test arbitrary input lengths up to 30 for transposition sorting and random permutations for all $n = 2^k$ ($k = 1..6$) confirming exact `2k - 1` depth and lossless routing.

The Python `odd_even_transposition_sort` returns the number of layers run and stops early once a layer after the first makes no swap (the previous layer already ordered the other parity's pairs). `from_permutation` 2-colours the constraint graph with an explicit stack.

## Exam traps
* A permutation network is not a sorting network: its switches are **set in advance** for a known permutation; comparators decide by themselves from the data.
* Odd-even transposition sort has depth **n**, not `n − 1` and not `lg n`; it is simple but asymptotically worse than Batcher's networks.
* The Beneš recursion adds **2** to the depth per level (an input column and an output column), giving `2 lg n − 1`, not `lg n`.
* Routing needs the colouring to be consistent; it always is because the constraint cycles are **even** (they alternate input-type and output-type edges).

## Practice problems
**1.** How many comparators does odd-even transposition sort use on `n = 6` wires, and what is its depth?

**Solution.** Odd rounds have 3 comparators `(0,1),(2,3),(4,5)`, even rounds 2 `(1,2),(3,4)`. Six rounds: `3·3 + 3·2 = 15 = 6·5/2`. Depth 6.

**2.** Give the depth and number of switches of a Beneš network on 16 wires, and the counting lower bound on switches.

**Solution.** Depth `2·4 − 1 = 7`; switches `16·4 − 8 = 56`. Lower bound $\lceil \lg 16! \rceil = \lceil 44.25 \rceil = 45$ switches.

**3.** In a 4-wire Beneš network, route the permutation π = [1, 0, 3, 2] (swap inside each pair). Which switches cross?

**Solution.** Input 0 and 1 share input switch 0, and their destinations 1 and 0 share output switch 0; similarly inputs 2, 3 and output switch 1. Colour 0 and 2 `UPPER`, 1 and 3 `LOWER`: input switches straight. The upper half carries input 0 (to output switch 0) and input 2 (to output switch 1): straight. Same for the lower half. Output switch 0 gets input 0 from upper but needs it on output 1: cross; likewise output switch 1 crosses.

**4.** Show that 3 rounds of odd-even transposition do not sort every input on 4 wires.

**Solution.** The worked example: after 3 rounds `4 3 2 1` becomes `1 3 2 4`, still unsorted. A 0-1 witness: `1 1 0 0`. Round 1 compares (0,1) and (2,3), both already in order; round 2 swaps (1,2), giving `1 0 1 0`; round 3 swaps (0,1) and (2,3), giving `0 1 0 1`, still unsorted. Round 4 swaps (1,2) and finishes.
