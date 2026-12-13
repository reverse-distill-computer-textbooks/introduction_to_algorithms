# Arithmetic Circuits

## Introduction
Before writing code in Rust or C, someone had to build the hardware gates that add and multiply two binary numbers inside the CPU's ALU. Covered in the **1st edition of CLRS (Ch. 29)**, this topic bridges computer architecture and algorithm design: instead of counting CPU instructions over time, you build a static DAG of logic gates (`AND`, `OR`, `NOT`) and optimize **size** (number of gates / chip area) versus **depth** (longest path from inputs to outputs = clock delay).

## Learning outcomes
After this chapter you should be able to:
* define combinational and clocked circuits, size, depth, fan-in and fan-out, and compute the size and depth of a given circuit;
* prove the $\lceil \lg k \rceil$ depth lower bound for an output that depends on $k$ inputs, and apply it to adders and multipliers;
* derive the carry recurrence, explain generate/propagate/kill and why carry combination is associative, and turn that into an $O(\lg n)$-depth adder;
* compare ripple-carry, carry-select, carry-lookahead and bit-serial adders by size, depth and wall-clock time, including the optimal carry-select block size;
* explain carry-save addition, CSA trees and why a Wallace tree multiplies in $\Theta(\lg n)$ depth with $\Theta(n^2)$ gates;
* reason about clock period, latency, folding (serial hardware) and pipelining.

## What Problem Is It Solving?
- **Building basic logic & timing models:** Wire combinational gates without cycles and analyze circuit depth vs. gate count ([Combinational Circuits](#/combinational_circuits)).
- **Fast binary addition ($A + B$):** The naive textbook carry bit ripples from bit $0$ up to bit $n-1$ in $\Theta(n)$ gate delay. Can we compute all carries in parallel in $O(\lg n)$ delay? ([Ripple-Carry Adder](#/ripple_carry_adder), [Carry-Select Adder](#/carry_select_adder), [Carry-Lookahead Adder](#/carry_lookahead_adder), [Bit-Serial Clocked Adder](#/clocked_circuits)).
- **Fast binary multiplication ($A \times B$):** Multiply two $n$-bit numbers by adding $n$ shifted partial products in $O(\lg n)$ delay using carry-save trees ([Carry-Save Adder](#/carry_save_adder), [Array & Wallace-Tree Multipliers](#/multiplier_circuits)).

```mermaid
flowchart LR
  ADD["n-bit Adder Design"] --> SER["Bit-Serial (Clocked)\n1 full adder, n cycles"]
  ADD --> RCA["Ripple-Carry\nΘ(n) gates, Θ(n) depth"]
  ADD --> CSA["Carry-Select\nΘ(n) gates, Θ(√n) depth"]
  ADD --> CLA["Carry-Lookahead\nΘ(n) gates, Θ(lg n) depth"]
```

## Algorithms & Trade-Offs

| Circuit | Gate Size (Area) | Circuit Depth (Delay) | Key Idea & Trade-Off |
|---|---|---|---|
| [Bit-Serial Clocked Adder](#/clocked_circuits) | $\Theta(1)$ gates + 1 flip-flop | $\Theta(n)$ clock cycles | Reuses a single full adder across $n$ clock ticks—minimal silicon area, slowest wall-clock latency. |
| [Ripple-Carry Adder](#/ripple_carry_adder) | $\Theta(n)$ | $\Theta(n)$ | Chains $n$ full adders; tiny size and clean wiring, **but** bit $n-1$ waits linearly for bit $0$'s carry to ripple through. |
| [Carry-Select Adder](#/carry_select_adder) | $\Theta(n)$ (slightly larger) | $\Theta(\sqrt{n})$ | Splits bits into $\sqrt{n}$ blocks that speculatively compute *both* carry-in=`0` and carry-in=`1` sums in parallel, then muxes the true carry—halves/square-roots delay with modest extra gates. |
| [Carry-Lookahead Adder](#/carry_lookahead_adder) | $\Theta(n)$ | **$\Theta(\lg n)$** | Views carry propagation as an associative prefix composition of `(generate, propagate)` pairs! Achieves logarithmic delay while keeping linear gate count. |
| [Carry-Save Adder](#/carry_save_adder) | $\Theta(n)$ | **$O(1)$** (3 inputs → 2 outputs) | Stops carry propagation completely inside intermediate sums by keeping `(sum_bits, carry_bits)` separate until one final addition! |
| [Array Multiplier](#/multiplier_circuits) vs. [Wallace-Tree Multiplier](#/multiplier_circuits) | Both $\Theta(n^2)$ gates | $\Theta(n)$ vs. **$\Theta(\lg n)$** | An array multiplier lines partial products up neatly in a regular 2D grid (easy chip layout, $\Theta(n)$ delay); a Wallace tree stacks $3$-to-$2$ carry-save adders into a tree to multiply in $\Theta(\lg n)$ delay at the cost of irregular wiring. |

(The $\Theta(n)$ size for carry-lookahead refers to a tree-shaped prefix network; the Kogge–Stone network built in this repository has size $\Theta(n \lg n)$ and slightly smaller depth. The carry-select adder is companion material from computer architecture.)

## Quick Rules of Thumb for CS Students
- **Circuit depth = parallel span:** Notice the deep connection to [Parallel Algorithms](#/topic/parallel): [Carry-Lookahead](#/carry_lookahead_adder) is literally [Parallel Prefix Scan](#/parallel_prefix) implemented in silicon!
- **Defer carries until the very end:** Whenever you add 3 or more numbers (like $n$ partial products in multiplication), use [Carry-Save](#/carry_save_adder) layers in $O(1)$ delay each and pay for **one** carry-lookahead addition at the bottom.
- **Regularity vs. speed in hardware:** Asymptotically shallower circuits (Wallace trees, lookahead trees) need longer/messier wires on a physical 2D silicon die than ripple or array layouts.

## The model: size, depth and what they measure
A **combinational circuit** is a DAG whose sources are input bits and constants and whose internal vertices are gates (NOT, AND, OR, XOR) with **fan-in** at most 2; a wire may have any **fan-out**. With unit delay per gate:
* $\text{depth}(\text{input}) = 0$, $\text{depth}(g) = 1 + \max$ of the depths of $g$'s inputs; circuit depth $=$ maximum over outputs $=$ time until all outputs are stable;
* size $=$ number of gates $\approx$ chip area.

Depth is the hardware analogue of **span** in [fork–join parallelism](#/topic/parallel) and of parallel time on a [PRAM](#/topic/pram); size is the analogue of **work**. Two other chapters use the same two measures: [comparison networks](#/comparison_network) (sorting networks, where the "gates" are comparators) and the [bitonic sorter](#/bitonic_sorter).

The basic cell is the **full adder** ($a+b+c = 2\,\text{cout} + \text{sum}$, sum $=$ parity, cout $=$ majority), 5 gates, sum depth 2, carry depth 3, and only **2** levels from carry-in to carry-out ([combinational circuits](#/combinational_circuits)).

**Lower bounds you can always quote.** With fan-in 2, a wire at depth $d$ depends on at most $2^d$ inputs (induction on $d$), so an output depending on $k$ inputs has depth $\ge \lceil \lg k \rceil$ and needs $\ge k-1$ gates. Hence:
* any $n$-bit adder: depth $\ge \lceil \lg 2n \rceil$ (the carry-out depends on all $2n$ bits), size $\ge 2n-1$;
* any $n$-bit multiplier: depth $\ge \lceil \lg 2n \rceil$ (product bit $n-1$ depends on all inputs);
* any comparator $[a < b]$ or equality test: depth $\ge \lceil \lg 2n \rceil$.

So $\Theta(\lg n)$ depth is the best possible for all of them, and the lookahead adder and Wallace multiplier are asymptotically depth-optimal.

## Addition: one recurrence, four evaluation strategies
Everything about adders follows from the **carry recurrence**
$$c_{i+1} = g_i \vee (p_i \wedge c_i), \qquad g_i = a_i \wedge b_i,\; p_i = a_i \oplus b_i,\qquad s_i = p_i \oplus c_i.$$
Once the carries are known, all sum bits cost one XOR level. The four designs differ only in how they evaluate the recurrence:

| strategy | idea | depth | size |
|---|---|---|---|
| sequential ([ripple](#/ripple_carry_adder)) | evaluate $c_1, c_2, \dots$ in order | $2n+1$ | $5n$ |
| folded in time ([bit-serial](#/clocked_circuits)) | one full adder, carry in a register | $n+1$ cycles of 3 delays | 5 gates + 1 register |
| speculative ([carry-select](#/carry_select_adder)) | compute each block for both carry-ins, then select | $\approx 2\sqrt{2n}$ | $\approx 2\times$ ripple |
| prefix ([carry-lookahead](#/carry_lookahead_adder)) | the recurrence is a composition of associative maps | $\Theta(\lg n)$ | $\Theta(n)$ (tree) or $\Theta(n \lg n)$ (Kogge–Stone) |

**Why a prefix computation.** Each position applies the map $f_i(c) = g_i \vee p_i c$ to the incoming carry; $c_{i+1} = f_i(f_{i-1}(\cdots f_0(c_0)))$. Maps of this form are closed under composition: $f \circ f'$ with pairs $(G,P)$ and $(G',P')$ is $(G \vee PG',\,PP')$ — a constant-size description. Function composition is associative, so the $n$ compositions can be bracketed as a balanced tree. Interpreted as letters, the pair is k (kill, $(0,0)$), p (propagate, $(0,1)$) or g (generate, $(1,0)$), and "high ∘ low" equals high unless high is p. The general lesson (also used by [parallel prefix](#/parallel_prefix) on a PRAM and by [scan](#/p_scan_stencil_lu) in fork–join code): **a first-order recurrence parallelises whenever its step functions compose into objects of constant size.**

**Prefix networks.** Given $x_0, \dots, x_{n-1}$ and an associative $\circ$, compute all $y_i = x_i \circ \dots \circ x_0$.
* Kogge–Stone: at level $j$, every position $i \ge 2^j$ combines with position $i-2^j$; $\lceil \lg n \rceil$ levels, $\sum_j (n - 2^j) = \Theta(n \lg n)$ operators.
* Tree (Brent–Kung style): an up-sweep builds the products of aligned blocks of size 2, 4, 8, … ($n-1$ operators), a down-sweep fills in the remaining prefixes ($n - 1 - \lg n$ operators); about $2\lg n$ levels and fewer than $2n$ operators.

Each operator costs an AND+OR on the $G$ path (2 gate delays) and an AND for $P$.

## Worked example: one 16-bit addition, four designs
Take $n = 16$ and compare the designs in this repository's models (unit gate delay; the carry-select code counts 2 per ripple stage and 1 per multiplexer, in which plain ripple costs $2n = 32$):

| design | hardware | worst-case delay | how it is computed |
|---|---|---|---|
| ripple-carry | 80 gates | 33 | $5n$ gates, depth $2n+1$ |
| carry-select, $k \in \{2,3,4\}$ | about $2n - k$ full adders + muxes | 11 | $2k + \lceil 16/k \rceil - 1$, e.g. $k=4$: $8 + 3$ |
| Kogge–Stone lookahead | 194 gates | 9 | $3n\lg n + 2$, depth $2\lg n + 1$ |
| bit-serial | 5 gates + 1 register | $17 \times 3 = 51$ | $n+1$ cycles, period 3 |

Reading the table: the lookahead adder is about 3.7 times faster than ripple-carry for 2.4 times the gates; the serial adder is 16 times smaller than ripple-carry but about 1.5 times slower. With operands $a = 2^{16} - 1$ and $b = 1$ (generate at bit 0, propagate everywhere) every design actually needs its worst-case time; for random operands a ripple adder usually settles much sooner, but a synchronous circuit must be clocked for the worst case.

## Many operands and multiplication
A **carry-save adder** (3:2 compressor) is $n$ independent full adders: $x + y + z = s + t$ with $s_i$ the parity of column $i$ and $t_{i+1}$ its majority. Depth is constant because no column talks to another; it escapes the $\lg n$ lower bound only because its output is a *redundant* pair, not one binary number.

Summing $k$ numbers: every CSA removes one number, so $k-2$ CSAs always suffice. Arranged as a tree, one level maps $k$ rows to $2\lfloor k/3 \rfloor + (k \bmod 3)$; the number of levels is the least $j$ with $d_j \ge k$ where $d_0 = 2$, $d_{j+1} = \lfloor 3d_j/2 \rfloor$:

| $d_j$ | 2 | 3 | 4 | 6 | 9 | 13 | 19 | 28 | 42 | 63 | 94 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| $j$ (levels) | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |

**Multiplication** is summing the $n$ partial products $b_i a 2^i$, whose $n^2$ bits $a_jb_i$ (one AND each, depth 1) sit in columns $i+j$. The array multiplier adds them one row at a time ($\Theta(n)$ depth because successive carry chains overlap diagonally); the Wallace tree reduces them with $\Theta(\log_{3/2} n)$ CSA levels and one final lookahead adder ($\Theta(\lg n)$ depth). Both use $\Theta(n^2)$ gates.

## Clocked circuits
A clocked circuit is combinational logic plus registers, with every cycle of wiring broken by a register. Its **clock period** is the depth of the longest register-to-register path; its **latency** is cycles × period. Two transformations connect the two worlds:
* **Folding**: reuse one piece of hardware over many cycles. The bit-serial adder is the ripple adder folded $n$ times: area $\Theta(1)$, time $\Theta(n)$.
* **Unrolling / pipelining**: the reverse; putting registers between the stages of a combinational circuit keeps the latency but lets a new input enter every cycle (throughput one result per cycle, period independent of $n$).

A single figure of merit for comparing designs is the **area–time product** (companion material): serial adder $\Theta(n)$, ripple $\Theta(n^2)$, tree lookahead $\Theta(n \lg n)$.

## How the pieces fit together
* Full adder → ripple adder (chain) → bit-serial adder (fold the chain).
* Ripple adder → carry-select (speculate on block carry-ins) → conditional-sum (recurse) → $\Theta(\lg n)$.
* Carry recurrence → associative $(G,P)$ operator → prefix network → carry-lookahead adder.
* Full adder used column-wise → carry-save adder → CSA tree → Wallace multiplier, whose last step is a lookahead adder.
* Size/depth ↔ work/span: the same reasoning appears in [Strassen](#/strassen)-style recursion, [Karatsuba](#/karatsuba) multiplication (asymptotically fewer than $n^2$ bit operations) and sorting networks.

## Common mistakes and exam traps
* **Depth counts gates on the longest path**, with inputs at depth 0; it is a maximum, not a sum.
* **State the gate set**: with XOR as a primitive the full adder is 5 gates; without it the counts change.
* **Lookahead is not automatically $\Theta(n \lg n)$ in size** — that is Kogge–Stone; tree prefix networks are linear.
* **The $(G,P)$ operator is associative but not commutative**: $(G,P)\circ(G',P') = (G \vee PG', PP')$ with the *high* block first.
* **Carry-select optimum is $k \approx \sqrt{n/2}$**, giving $\approx 2\sqrt{2n}$ delay; equal blocks cannot beat $\Theta(\sqrt n)$ because the select chain still ripples.
* **Carry-save outputs two numbers**; the final carry-propagate addition is still needed and still costs $\Theta(\lg n)$ depth.
* **CSA trees shrink by 3/2 per level**, so levels are $\log_{3/2}$, not $\log_2$; $k$ operands need $k-2$ CSAs whatever the arrangement.
* **Wallace trees save depth, not gates**: both multipliers are $\Theta(n^2)$ in size.
* **Clocked circuits**: the period is the longest path between registers; "$O(1)$ adders" can still need $\Theta(n)$ bits of registers; pipelining improves throughput, not latency.
* **Signed overflow** is $c_n \oplus c_{n-1}$; unsigned overflow is $c_n$.

## Cheat sheet
| object | formula / size | depth (this repo's gate model) |
|---|---|---|
| half adder | 2 gates | 1 |
| full adder | 5 gates, $s = a\oplus b\oplus c$, cout $= ab \vee (a\oplus b)c$ | sum 2, carry 3, carry-in→carry-out 2 |
| ripple-carry, $n$ bits | $5n$ | $c_i$: $2i+1$; $s_i$: $2i+2$; total $2n+1$ |
| Kogge–Stone lookahead | $3n - 1 + 3(nL - 2^L + 1)$, $L = \lceil \lg n \rceil$; $3n\lg n + 2$ for $n = 2^L$ | $\le 2\lceil \lg n \rceil + 1$ (equal for $n = 2^L$) |
| tree (Brent–Kung) prefix | $2n - 2 - \lg n$ operators | $2\lg n - 1$ operator levels |
| carry-select, block $k$ | $\approx 2n - k$ full adders $+ (n-k)$ muxes | $2k + \lceil n/k \rceil - 1$; best $k \approx \sqrt{n/2}$ |
| carry-save adder | $5n$, $x+y+z = s+t$, $t_{i+1} = \text{maj}_i$ | 3 |
| CSA tree on $k$ rows | $k-2$ CSAs | $3 \cdot \min\{j : d_j \ge k\}$ |
| array multiplier | $6n^2$ | $6n - 2$ |
| Wallace/Dadda multiplier | $\Theta(n^2)$ | $\Theta(\lg n)$ (12, 21, 29, 36 for $n = 4..32$) |
| bit-serial adder | 1 FA + 1 register | $n+1$ cycles × period 3 |
| shift-and-add multiplier | one $2n$-bit adder + registers | $n$ cycles × adder depth |
| fan-in-2 lower bound | output on $k$ inputs: $\ge k-1$ gates | $\ge \lceil \lg k \rceil$ |

## Practice problems
**1.** Compare an 8-bit ripple-carry adder with this repo's 8-bit Kogge–Stone adder: size and depth of each.

**Solution.** Ripple: size $5 \cdot 8 = 40$, depth $2\cdot 8 + 1 = 17$. Kogge–Stone: $L = 3$, size $3\cdot 8\cdot 3 + 2 = 74$, depth $2\cdot 3 + 1 = 7$. The lookahead adder is about 2.4 times faster for about 1.9 times the gates.

**2.** Using carry statuses, find all carries of $182 + 75$ in 8 bits and the result.

**Solution.** By position 0..7: $182 = 1011\,0110_2$ gives $a = 0,1,1,0,1,1,0,1$; $75 = 0100\,1011_2$ gives $b = 1,1,0,1,0,0,1,0$. Statuses: p, g, p, p, p, p, p, p. With carry-in 0: $c_1$ = status of [0:0] after a kill carry-in $= k$, so $c_1 = 0$; [1:0] $= g$ so $c_2 = 1$; every higher position propagates, so $c_3 = \dots = c_8 = 1$. Sums $s_i = p_i \oplus c_i$: $s_0 = 1$, $s_1 = 0 \oplus 0 = 0$, $s_2..s_7 = 1 \oplus 1 = 0$, carry-out 1. Result $1\,0000\,0001_2 = 257 = 182 + 75$. ✓

**3.** Design an $O(\lg n)$-depth circuit that outputs $[a \ge b]$ for unsigned $n$-bit $a, b$.

**Solution.** $a - b = a + \bar b + 1$; for unsigned numbers $a \ge b$ iff this addition produces carry-out $c_n = 1$. Compute $g_i = a_i \bar b_i$, $p_i = a_i \oplus \bar b_i$ (depth 2 with the NOTs), treat the carry-in 1 as an extra lowest position with status g, and run a prefix network to get only the top group generate. Depth $O(\lg n)$, size $O(n)$ with a tree (only one prefix is needed, so a single reduction tree suffices). Check: $a = 5, b = 3$: $5 + 12 + 1 = 18 \ge 16$, carry-out 1 ✓; $a = 3, b = 5$: $3 + 10 + 1 = 14 < 16$, carry-out 0 ✓ ($n = 4$).

**4.** Find the best uniform block size for a 128-bit carry-select adder in the model "2 per ripple stage, 1 per mux" and compare with ripple-carry.

**Solution.** $T(k) = 2k + \lceil 128/k \rceil - 1$. $k^* = \sqrt{64} = 8$: $T = 16 + 16 - 1 = 31$; $k = 7$: $14 + 19 - 1 = 32$; $k = 9$: $18 + 15 - 1 = 32$. Best 31 at $k = 8$, versus 256 for ripple-carry in the same model ($2 \cdot 128$).

**5.** Ten 16-bit numbers are summed by a CSA tree followed by a Kogge–Stone adder. How many CSAs, how many levels, how wide is the final adder, and what is an upper bound on the depth?

**Solution.** CSAs: $10 - 2 = 8$. Levels: $9 < 10 \le 13 = d_5$, so 5 (rows $10 \to 7 \to 5 \to 4 \to 3 \to 2$). The sum is below $10 \cdot 2^{16} < 2^{20}$, so 20 bits suffice. Depth $\le 3\cdot 5 + (2\lceil \lg 20 \rceil + 1) = 15 + 11 = 26$.

**6.** Explain the measured depth 29 of this repo's 16-bit Wallace multiplier.

**Solution.** Estimate the three stages: the AND gates (depth 1); Dadda levels for height 16, where $13 < 16 \le 19 = d_6$ gives 6 levels of full adders, at most 3 deep each (18); the final 32-bit Kogge–Stone adder, depth $2\cdot 5 + 1 = 11$. That gives $1 + 18 + 11 = 30$, a slight overestimate: a full adder's sum output is only 2 deep and not every level lies on the critical path, so the measured depth is 29. The estimate has the right shape, $3\log_{3/2} n + 2\lg n + O(1) = \Theta(\lg n)$, while the array multiplier for $n = 16$ has depth $6\cdot 16 - 2 = 94$.

**7.** For $n = 64$, compare area × time of a bit-serial adder (5 gates + 1 register, period 3) and a ripple-carry adder.

**Solution.** Serial: area about 6 units, time $3 \cdot 65 = 195$: product $\approx 1170$. Ripple: area $5\cdot 64 = 320$, time $2\cdot 64 + 1 = 129$: product $41280$, about 35 times larger. The serial design is slower by a factor of about 1.5 but uses about 53 times less hardware.

**8.** Draw (in words) an 8-input tree prefix network for the $(G,P)$ operator, and count operators and levels.

**Solution.** Write $[i{:}j]$ for the combination of positions $i$ down to $j$. Up-sweep: level 1 computes [1:0], [3:2], [5:4], [7:6] (4 ops); level 2 computes [3:0] = [3:2]∘[1:0] and [7:4] (2 ops); level 3 computes [7:0] = [7:4]∘[3:0] (1 op). Down-sweep: level 4 computes [5:0] = [5:4]∘[3:0] (1 op); level 5 computes [2:0] = [2]∘[1:0], [4:0] = [4]∘[3:0], [6:0] = [6]∘[5:0] (3 ops). All prefixes [0], [1:0], …, [7:0] are now available: 11 operators $= 2n - 2 - \lg n$, in 5 levels $= 2\lg n - 1$. Kogge–Stone for $n = 8$ uses $7 + 6 + 4 = 17$ operators in 3 levels.

**9.** Prove that no circuit of fan-in-2 gates can add two $n$-bit numbers in depth less than $\lceil \lg 2n \rceil$, and say which design meets the bound up to a constant.

**Solution.** The carry-out $c_n$ depends on every input bit: take $a_i = 1$, $b_i = 0$ (status p) at all positions except $j$; then $c_n = a_j \wedge b_j$, which changes when either $a_j$ or $b_j$ flips (set the other to 1). A wire of depth $d$ depends on at most $2^d$ inputs, so $2^d \ge 2n$ and $d \ge \lceil \lg 2n \rceil$. Carry-lookahead adders have depth $\Theta(\lg n)$ (at most $2\lceil \lg n\rceil + 1$ here), so they meet the bound up to a factor of about 2.
