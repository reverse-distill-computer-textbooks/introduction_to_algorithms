# Clocked Circuits: Bit-Serial Arithmetic

## What it is
A **combinational** circuit has no memory; a **clocked (sequential)** circuit adds **registers** (flip-flops) that latch values on each clock tick, so the same hardware can be reused over many cycles. Section 29.4 of the first edition analyses such circuits by **cycle time** (longest combinational path between registers) and **total latency** (cycles × cycle time) — the trade-off between area and time.

**Definitions.**
* A **register** stores one bit (or a word). At each clock tick it replaces its stored value by the value on its input wire; between ticks its output is constant.
* A **clocked circuit** is combinational logic plus registers, wired so that **every cycle in the wiring passes through at least one register**. Cutting the registers out leaves an acyclic (combinational) circuit, so each cycle's behaviour is well defined.
* **Clock period** (cycle time) $\tau$ must be at least the depth of the longest register-to-register (or input-to-register) combinational path. **Latency** of a computation = number of cycles × $\tau$. **Throughput** = results per unit time (which pipelining improves).

## How it works
* **Bit-serial adder**: instead of `n` [full adders](#/combinational_circuits), use *one* full adder and a one-bit register holding the carry. Feed the operands one bit per cycle, least-significant bit first; after `n` cycles (plus one to flush the carry) the sum has been streamed out. Area `O(1)`, time `Θ(n)` cycles.
* **Shift-and-add multiplier**: a register accumulates `a·2ⁱ` whenever bit `i` of `b` is 1; shift registers present the next bit each cycle: `n` cycles with a single `2n`-bit adder.
* Putting more hardware in each cycle (pipelining, or the book's *linear-array* and *systolic* multipliers) trades area for fewer cycles.

```mermaid
flowchart LR
  a[/"a bit (LSB first)"/] --> FA["full adder"]
  b[/"b bit"/] --> FA
  FA -- sum --> out[/"sum bit"/]
  FA -- "carry-out" --> R["carry register"]
  R -- "carry-in (next cycle)" --> FA
  clk(("clock")) -.-> R
```

```text
BIT-SERIAL-ADD(a, b, n)          // one full adder, one carry register C
    C = 0
    for t = 0 to n - 1            // one clock cycle each
        s[t] = a[t] XOR b[t] XOR C
        C    = MAJORITY(a[t], b[t], C)   // latched at the clock tick
    s[n] = C                      // extra flush cycle (feed 0, 0)
    return s
```

**Correctness (loop invariant).** At the start of cycle $t$, the register holds $c_t$ and the bits already emitted satisfy $\sum_{j<t} 2^j(a_j + b_j) = \sum_{j<t} 2^j s_j + 2^t c_t$ — exactly the [ripple-carry](#/ripple_carry_adder) invariant. Initialization: $c_0 = 0$, both sides 0. Maintenance: the full adder gives $a_t + b_t + c_t = s_t + 2c_{t+1}$. Termination after $n$ cycles plus the flush: all $n+1$ sum bits are out.

**Unrolling in time.** Draw $n$ copies of the full adder, one per cycle, and replace each register by a wire from copy $t$ to copy $t+1$: you get the ripple-carry adder. A clocked circuit **folds** a combinational circuit in time; the folded version uses $1/n$ of the hardware and needs $n$ cycles.

## Worked example: 179 + 94 serially
$179 = 1011\,0011_2$, $94 = 0101\,1110_2$, fed from bit 0:

| cycle | $a_t$ | $b_t$ | carry in | out $s_t$ | carry latched |
|---|---|---|---|---|---|
| 1 | 1 | 0 | 0 | 1 | 0 |
| 2 | 1 | 1 | 0 | 0 | 1 |
| 3 | 0 | 1 | 1 | 0 | 1 |
| 4 | 0 | 1 | 1 | 0 | 1 |
| 5 | 1 | 1 | 1 | 1 | 1 |
| 6 | 1 | 0 | 1 | 0 | 1 |
| 7 | 0 | 1 | 1 | 0 | 1 |
| 8 | 1 | 0 | 1 | 0 | 1 |
| 9 (flush) | 0 | 0 | 1 | 1 | 0 |

Output bits from last to first: $1\,0001\,0001_2 = 273 = 179 + 94$ after 9 cycles — the demo prints `(273, 9)`.

## Worked example: shift-and-add 13 × 11
Multiplier $b = 11 = 1011_2$ is examined one bit per cycle; the multiplicand is shifted left each cycle.

| cycle | bit of $b$ | multiplicand | accumulator after |
|---|---|---|---|
| 1 | 1 | 13 | 13 |
| 2 | 1 | 26 | 39 |
| 3 | 0 | 52 | 39 |
| 4 | 1 | 104 | 143 |

$13 \times 11 = 143$ in $n = 4$ cycles.

## Complexity
Serial adder: `n + 1` cycles, 1 full adder + 1 flip-flop. Shift-and-add multiplier: `n` cycles with one wide adder. Fully serial multiplier: `Θ(n²)` cycles with `O(1)` adders.

**Wall-clock time.** In the 5-gate full adder the path from the $a, b$ inputs to the latched carry has depth 3, so $\tau = 3$ gate delays and an $n$-bit serial addition takes $3(n+1)$ gate delays — slower than the combinational ripple adder ($2n+1$) by a constant factor, with $1/n$ of the gates. For the shift-and-add multiplier the cycle time is the depth of the wide adder used inside one cycle: $\Theta(n)$ with ripple-carry (total $\Theta(n^2)$ time), $\Theta(\lg n)$ with [carry-lookahead](#/carry_lookahead_adder) (total $\Theta(n \lg n)$). Keeping the accumulator in [carry-save](#/carry_save_adder) form makes each cycle constant depth, so $n$ cycles plus one final fast addition give $\Theta(n)$ total time with $\Theta(n)$ hardware (companion material; this is the idea behind linear-array multipliers).

Area–time products and pipelining are compared across all designs in the [chapter overview](#/topic/circuits).

## When to use it
Area-constrained or low-power designs (small FPGAs, DSP filters using distributed arithmetic), communication hardware that receives data serially, and as a teaching bridge from algorithms to RTL (the same recurrences become `always_ff` blocks).

## In this implementation
The adder's register is modelled explicitly (`tick` computes the combinational result then updates the stored carry); cycle counts are exposed so the demo can compare designs.

`serial_add(a, b, n)` runs $n$ ticks plus one flush tick and returns `(sum, cycles)` with cycles $= n+1$. `shift_add_multiply(a, b, n)` models the accumulator, shifting multiplicand and multiplier registers with Python integer arithmetic standing in for the wide adder, and reports $n$ cycles. `serial_multiply(a, b, n)` performs one complete $2n$-bit bit-serial addition for every 1-bit of $b$, so its cycle count is $\text{popcount}(b)\cdot(2n+1)$: 27 for $13 \times 11$ with $n = 4$ (three 1-bits, 9 cycles each) and $n(2n+1)$ in the worst case (36, 136, 528 for $n = 4, 8, 16$).

## Exam traps
* The clock period is set by the **longest** combinational path between registers, not by the average or by the carry path alone.
* "$O(1)$ adders" does not mean $O(1)$ area: a serial multiplier still needs $\Theta(n)$ bits of register storage for operands and the accumulator.
* Bit-serial arithmetic must be fed **least significant bit first** — carries move upward.
* Forgetting the flush cycle loses the carry-out bit: $n$ inputs give $n+1$ output bits.
* Pipelining improves throughput, not latency.

## Practice problems
**1.** A 32-bit bit-serial adder is built from this page's 5-gate full adder with unit gate delay. Give the clock period, the number of cycles and the total time, and compare with a 32-bit ripple-carry adder.

**Solution.** Period: depth of the $a,b \to$ carry path = 3. Cycles: $32 + 1 = 33$. Time $3 \cdot 33 = 99$ gate delays. Ripple-carry: depth $2\cdot 32 + 1 = 65$ with 160 gates; the serial adder uses 5 gates and one flip-flop and is about 1.5 times slower.

**2.** Show that three cycles of the bit-serial adder compute the same values as a 3-bit ripple-carry adder.

**Solution.** Cycle $t$ applies the full adder to $(a_t, b_t, C)$ where $C$ is the carry latched at the end of cycle $t-1$ (initially 0). In the ripple adder, stage $t$ applies the same full adder to $(a_t, b_t, c_t)$ where $c_t$ is stage $t-1$'s carry-out (initially $c_0 = 0$). By induction on $t$ the register value equals $c_t$, so the sum bits agree; the register merely carries $c_t$ across a clock tick instead of a wire.

**3.** How many cycles does this repo's `serial_multiply` take for $a = 9$, $b = 10$ with $n = 4$, and what does it return?

**Solution.** $b = 1010_2$ has two 1-bits, each causing one $2n$-bit serial addition of $2n + 1 = 9$ cycles: 18 cycles. Product $9 \times 10 = 90$ (accumulator $0 + 18 = 18$ for bit 1, then $18 + 72 = 90$ for bit 3).

**4.** A shift-and-add multiplier for $n$-bit operands uses a $2n$-bit ripple-carry adder inside each cycle. Give its cycle time and total time, then redo it with a carry-save accumulator.

**Solution.** The ripple adder's depth is $2(2n) + 1 = 4n + 1$, so $\tau = \Theta(n)$ and $n$ cycles cost $\Theta(n^2)$ gate delays. With a carry-save accumulator each cycle is one CSA of depth 3, so $n$ cycles cost $3n$, and a final $2n$-bit lookahead addition adds $O(\lg n)$: total $\Theta(n)$.
