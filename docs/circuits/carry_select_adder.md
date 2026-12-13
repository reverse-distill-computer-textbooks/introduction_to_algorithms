# Carry-Select Adder

## What it is
The [ripple-carry adder](#/ripple_carry_adder) needs time linear in the word length because each stage waits for the carry of the previous one; the [carry-lookahead adder](#/carry_lookahead_adder) computes carries with a parallel-prefix network. The **carry-select adder** is a third classical trade of hardware for time: it **speculates**.

(Companion material: the carry-select adder is standard in computer-architecture courses; it is included here because it sits neatly between the ripple and lookahead designs.)

**Problem.** Add two $n$-bit numbers $a, b$ (carry-in 0), producing $n$ sum bits and a carry-out, with smaller worst-case delay than ripple-carry while keeping simple ripple blocks.

## How it works
Split the `n` bits into blocks of `k` bits. For every block except the lowest, build **two** ripple-carry adders — one assuming carry-in `0`, one assuming carry-in `1` — and run them at the same time as all other blocks. When the real carry arrives from the block below, it merely drives a row of **2:1 multiplexers** choosing the right sum bits and the block's carry-out, which in turn is the select signal for the next block.

With block size `k` the delay is about `2k` (first block's ripple) plus one multiplexer delay per block: `2k + n/k`, minimised at `k ≈ √(n/2)`, giving **`O(√n)`** — between the ripple (`Θ(n)`) and lookahead (`Θ(lg n)`) adders. Using blocks of increasing size, or a tree of selects, reaches `O(lg n)` too. The price is about twice the hardware.

```mermaid
flowchart LR
  B0["block 0: ripple (cin = 0)"] -->|carry| M1{{"mux"}}
  B1a["block 1: cin = 0"] --> M1
  B1b["block 1: cin = 1"] --> M1
  M1 -->|carry| M2{{"mux"}}
  B2a["block 2: cin = 0"] --> M2
  B2b["block 2: cin = 1"] --> M2
```

A **2:1 multiplexer** outputs $\text{mux}(c, u_0, u_1) = (\bar c \wedge u_0) \vee (c \wedge u_1)$: input $u_1$ if the select $c$ is 1, else $u_0$. Why speculation is correct: a block's outputs are a function of its own bits and of a single unknown bit, its carry-in; computing the function for both possible values and choosing afterwards gives exactly the same result as waiting.

```text
CARRY-SELECT-ADD(a, b, n, k)
    (s[0..k-1], c) = RIPPLE(a[0..k-1], b[0..k-1], 0)          // block 0
    for each later block B = [lo..hi] in parallel:
        (s0_B, c0_B) = RIPPLE(a[lo..hi], b[lo..hi], 0)
        (s1_B, c1_B) = RIPPLE(a[lo..hi], b[lo..hi], 1)
    for each later block B in increasing order:                // only muxes here
        s[lo..hi] = c ? s1_B : s0_B
        c         = c ? c1_B : c0_B
    return (s, c)
```

## Worked example
$n = 8$, $k = 4$: $a = 183 = 1011\,0111_2$, $b = 109 = 0110\,1101_2$.
* Block 0 (low nibbles): $0111 + 1101 = 1\,0100$, so $s_{3..0} = 0100$ and carry 1 (ready at delay $2\cdot 4 = 8$).
* Block 1 (high nibbles $1011 + 0110$), computed at the same time both ways: carry-in 0 gives $1\,0001$; carry-in 1 gives $1\,0010$.
* The real carry is 1, so the muxes pick $s_{7..4} = 0010$ and carry-out 1 at delay $8 + 1 = 9$.

Result $1\,0010\,0100_2 = 292 = 183 + 109$. ✓ A ripple adder would need 16 delay units in the same model.

## Delay and hardware analysis
Model (the one used by the code): a ripple stage costs 2 delay units, a multiplexer 1. All blocks start at time 0. Block 0 delivers its carry at $2k$; each later block's two candidate results are ready at $2k$ too, so from then on the carry only passes through one mux per block:
$$T(k) = 2k + \left(\lceil n/k \rceil - 1\right).$$
Treating $k$ as continuous, $\frac{d}{dk}(2k + n/k) = 2 - n/k^2 = 0$ gives $k^* = \sqrt{n/2}$ and $T \approx 2\sqrt{2n} - 1 = \Theta(\sqrt n)$. For $n = 32$: $k = 4$ gives $8 + 7 = 15$ (the demo's value). For $n = 64$: $k = 5$ and $k = 6$ both give 22, $k = 4$ and $k = 8$ give 23, plain ripple 128 (the demo prints the ripple figure as $2n$).

Hardware: block 0 has $k$ full adders and each other block $2k$, so about $2n - k$ full adders; plus one sum mux per bit outside block 0 ($n - k$) and one carry mux per later block. Roughly twice a ripple adder: $\Theta(n)$ size.

**Variable block sizes.** Uniform blocks waste time: late blocks finish their ripple long before their select arrives. If block sizes grow so that each block's ripple finishes just as its select arrives (sizes 1, 1, 1, 2, 2, 3, 3, 4, 4, … in this model), $n = 64$ needs only 17 delay units; in general the delay becomes about $2\sqrt n$ instead of $2\sqrt{2n}$ — the same $\Theta(\sqrt n)$ with a better constant.

**Recursive selection: the conditional-sum adder.** Apply the idea recursively: each half computes *both* versions of its result, and the low half's carry selects the high half's version. Delay $D(n) = D(n/2) + O(1) = \Theta(\lg n)$, size $S(n) = 2S(n/2) + \Theta(n) = \Theta(n \lg n)$ — the same profile as the Kogge–Stone [lookahead adder](#/carry_lookahead_adder).

## Complexity
Delay `Θ(√n)` with equal blocks; area `≈ 2n` full adders plus `n` multiplexers.

## When to use it
Mid-range ALUs where lookahead logic is too bulky, FPGA arithmetic (dedicated carry chains resemble ripple), and as the textbook example of **speculative execution** — also the idea behind branch prediction and Brent–Kung style prefix adders.

## In this implementation
Bit vectors are LSB first and the gate-delay model is simple (2 per ripple stage, 1 per multiplexer). Tests compare with native integer addition for 300 random operand pairs and six block sizes, including carry-out, and check that `k = 8` beats the plain ripple adder on a 64-bit worst case.

Unlike the other circuit pages, this one simulates at the bit level (`carry_select_add(a, b, k)` returns sum bits, carry-out and the delay) rather than building a gate `Circuit`. The delay is accumulated as `max(delay, 2·blocklength) + 1` per block after the first, which equals $T(k)$ above; a shorter last block is handled naturally. In the tests the operand width is random between 1 and 39 bits and the block sizes are 1, 2, 3, 5, 8 and 64.

## Exam traps
* The optimum is $k \approx \sqrt{n/2}$, not $\sqrt n$: the ripple term has weight 2 per bit while the mux chain costs 1 per block.
* Block 0 needs only **one** ripple adder: its carry-in is known.
* The select chain still ripples (one mux per block), which is why equal blocks give $\Theta(\sqrt n)$, not $\Theta(\lg n)$.
* Doubling the adders does not double the delay savings: the speed comes from overlapping ripple times, not from the extra hardware itself.

## Practice problems
**1.** For $n = 48$ in this delay model, find the best uniform block size and the delay.

**Solution.** $T(k) = 2k + \lceil 48/k \rceil - 1$: $k=4$: $8 + 11 = 19$; $k=5$: $10 + 9 = 19$; $k=6$: $12 + 7 = 19$; $k=3$: $6 + 15 = 21$; $k=8$: $16 + 5 = 21$. Best delay 19 for $k \in \{4,5,6\}$, matching $k^* = \sqrt{24} \approx 4.9$; ripple-carry would take 96.

**2.** Count full adders and multiplexers for $n = 32$, $k = 4$.

**Solution.** Block 0: 4 full adders. Seven later blocks with two 4-bit adders each: $7 \cdot 8 = 56$. Total 60 full adders ($= 2n - k$). Multiplexers: $32 - 4 = 28$ sum muxes and 7 carry muxes, 35 in all.

**3.** With $n = 8$, $k = 4$, add $a = 0101\,1110_2$ and $b = 0010\,0011_2$ step by step.

**Solution.** Low nibbles $1110 + 0011 = 1\,0001$: $s_{3..0} = 0001$, carry 1. High nibbles $0101 + 0010$: with carry-in 0, $0111$ (carry 0); with carry-in 1, $1000$ (carry 0). Select the carry-in-1 version: $s_{7..4} = 1000$, carry-out 0. Result $1000\,0001_2 = 129$; check $94 + 35 = 129$. ✓

**4.** Why does recursive carry selection give $\Theta(\lg n)$ delay but $\Theta(n \lg n)$ size?

**Solution.** Each recursion level adds one layer of multiplexers on the critical path and halves the problem, so $D(n) = D(n/2) + 1$. But every level must produce both versions of each half and select between them, which costs $\Theta(n)$ muxes per level across the whole word, so $S(n) = 2S(n/2) + \Theta(n) = \Theta(n \lg n)$.
