# Carry-Lookahead Adder

## What it is
The [ripple-carry adder](#/ripple_carry_adder) is slow because each carry waits for the previous one. A **carry-lookahead adder** computes all carries *directly* from the inputs, in `O(lg n)` depth. Section 29.2 of the first edition derives it using the key insight that **carry propagation is an associative operation**, hence a [parallel-prefix](#/parallel_prefix) problem.

**Problem.** Same as ripple-carry: given $a_{n-1..0}$, $b_{n-1..0}$ and carry-in $c_0$, output the sum bits $s_i = a_i \oplus b_i \oplus c_i$ and the carry-out $c_n$. Once all carries $c_1,\dots,c_n$ are known, every sum bit costs one more XOR, so the whole problem is **computing the carries fast**.

## How it works
Each bit position is in one of three states, given by two signals:
* **generate** `gᵢ = aᵢ ∧ bᵢ` — creates a carry regardless of the input carry;
* **propagate** `pᵢ = aᵢ ⊕ bᵢ` — passes the incoming carry through;
* otherwise (`aᵢ = bᵢ = 0`) it **kills** the carry.

Combine two adjacent blocks (high ⊗ low): `(G, P) ∘ (G′, P′) = (G ∨ (P ∧ G′),  P ∧ P′)`. The operator is associative, so a prefix network over `(gᵢ, pᵢ)` yields the group generate `G_{i:0} = cᵢ₊₁` for **all** `i` in `⌈lg n⌉` levels. The sum bits are then `sᵢ = pᵢ ⊕ cᵢ`.

```mermaid
flowchart TB
  subgraph level0["inputs"]
    g0["(g0,p0)"] & g1["(g1,p1)"] & g2["(g2,p2)"] & g3["(g3,p3)"]
  end
  g0 & g1 --> L1a["(G1:0)"]
  g1 & g2 --> L1b["(G2:1)"]
  g2 & g3 --> L1c["(G3:2)"]
  L1a & L1c --> L2["(G3:0) → c4"]
```

**Carry statuses as a tiny algebra.** Write each position's status as a letter: **k** (kill, $=(0,0)$), **p** (propagate, $=(0,1)$), **g** (generate, $=(1,0)$). The carry leaving a block of positions depends only on the carry entering it and on the block's combined status, and combining "high block after low block" follows one rule: *the high block wins unless it is p, in which case the low block decides.*

| high ∘ low | low = k | low = p | low = g |
|---|---|---|---|
| high = k | k | k | k |
| high = p | k | p | g |
| high = g | g | g | g |

Treat the carry-in as an extra lowest position with status g if $c_0 = 1$ and k if $c_0 = 0$. Then the status of positions $i, i-1, \dots, 0$ together with the carry-in is g or k (never p), and $c_{i+1} = 1$ exactly when it is g. In the $(G,P)$ encoding this is the formula above; with $c_0 = 0$ the carry-in contributes nothing, so $c_{i+1} = G_{i:0}$.

**Why the operator is associative** (needed to regroup the chain into a tree). For three blocks $x=(G_x,P_x)$ high, $y$ middle, $z$ low:
* $(x \circ y) \circ z = \big(G_x \vee P_xG_y \vee P_xP_yG_z,\; P_xP_yP_z\big)$;
* $x \circ (y \circ z) = \big(G_x \vee P_x(G_y \vee P_yG_z),\; P_xP_yP_z\big)$, the same after distributing.

In words: a carry leaves the three blocks iff some block generates one and every block above it propagates. The operator is **not commutative** ($g \circ k = g$ but $k \circ g = k$), so the prefix network must keep the operands in order.

**Unrolled formulas** ($c_0$ included) show why the direct approach fails for large $n$:
$c_1 = g_0 \vee p_0c_0$, $\;c_2 = g_1 \vee p_1g_0 \vee p_1p_0c_0$, $\;c_3 = g_2 \vee p_2g_1 \vee p_2p_1g_0 \vee p_2p_1p_0c_0$.
The formula for $c_n$ has $n+1$ terms with up to $n+1$ factors — fine for 4 bits, impossible with fan-in 2 at constant depth. The prefix network computes exactly these expressions while sharing subexpressions.

**Kogge–Stone prefix network** (the network built here; your own pseudocode):

```text
CLA-CARRIES(g[0..n-1], p[0..n-1])       // carry-in 0
    (G[i], P[i]) = (g[i], p[i]) for all i
    step = 1
    while step < n
        for i = step to n-1 in parallel  // read values of the previous level
            G[i] = G[i] OR (P[i] AND G[i-step])
            P[i] = P[i] AND P[i-step]
        step = 2 * step
    // now G[i] = carry into bit i+1
    s[0] = p[0];  s[i] = p[i] XOR G[i-1] for 1 <= i < n;  s[n] = G[n-1]
```

**Invariant:** after the level with `step` $= 2^j$, $(G[i],P[i])$ is the combined status of positions $\max(0, i-2^{j+1}+1)$ through $i$. *Initialization:* before any level each pair covers one position. *Maintenance:* a level combines the window ending at $i$ with the adjacent window of the same length ending at $i - 2^j$, doubling the window (clipped at 0). *Termination:* when $2^{j+1} \ge n$ every window reaches position 0, so $G[i] = G_{i:0} = c_{i+1}$.

## Worked example
4-bit $a = 11 = 1011_2$, $b = 6 = 0110_2$. By position $0,1,2,3$: $a = 1,1,0,1$, $b = 0,1,1,0$, so $g = 0,1,0,0$ and $p = 1,0,1,1$ (statuses p, g, p, p).

| level | position 0 | position 1 | position 2 | position 3 |
|---|---|---|---|---|
| inputs $(g,p)$ | (0,1) | (1,0) | (0,1) | (0,1) |
| step 1 | (0,1) = [0:0] | (1,0) = [1:0] | $(0 \vee 1\cdot1,\,0)$ = (1,0) = [2:1] | $(0 \vee 1\cdot 0,\,1)$ = (0,1) = [3:2] |
| step 2 | (0,1) | (1,0) | [2:1]∘[0:0] = (1,0) = [2:0] | [3:2]∘[1:0] = $(0 \vee 1\cdot1,\,0)$ = (1,0) = [3:0] |

Carries $c_1..c_4 = G$ of positions 0..3 $= 0, 1, 1, 1$. Sums: $s_0 = p_0 = 1$, $s_1 = p_1 \oplus c_1 = 0$, $s_2 = 1 \oplus 1 = 0$, $s_3 = 1 \oplus 1 = 0$, $s_4 = c_4 = 1$: result $10001_2 = 17 = 11 + 6$. ✓ (Read in letters: bit 1 generates, bits 2 and 3 propagate it to the top.)

## Complexity
Depth `O(lg n)` (here at most `2⌈lg n⌉ + 1`, with equality when `n` is a power of 2) at the price of size `Θ(n lg n)` for this Kogge–Stone network (other prefix networks trade depth for fewer gates, e.g. Brent–Kung `2 lg n − 1` levels with `O(n)` gates).

**Derivation for this network.** $g_i, p_i$: depth 1, $2n$ gates. Each of the $L = \lceil \lg n \rceil$ levels adds an AND then an OR on the $G$ path (2 gate delays) and costs 3 gates for each of the $n - 2^j$ updated positions; the final XORs add $n-1$ gates, and in the measured circuits they never make a sum bit deeper than the carry-out. Total size $3n - 1 + 3\sum_{j=0}^{L-1}(n - 2^j) = 3n - 1 + 3(nL - 2^L + 1)$, which is $3n\lg n + 2$ for $n$ a power of 2 (26, 74, 194, 1154 for $n = 4, 8, 16, 64$). Measured depths: 5, 7, 9, 13 for the same $n$, versus ripple-carry's 9, 17, 33, 129.

**Linear-size alternative.** A tree-shaped prefix circuit (an *up-sweep* that combines pairs, pairs of pairs, … like a tournament, then a *down-sweep* that hands each subtree the status of everything to its right) uses fewer than $2n$ operator nodes and about $2\lg n$ operator levels, so a lookahead adder can have size $\Theta(n)$ and depth $\Theta(\lg n)$ simultaneously — the figure quoted in the [chapter overview](#/topic/circuits). This matches the lower bound: any fan-in-2 adder has depth $\ge 1 + \lceil \lg n \rceil$.

## When to use it
Every high-performance ALU: modern CPUs use lookahead trees, often hybrid (4-bit CLA blocks with a second-level lookahead). It is a canonical example of replacing a sequential dependency by a parallel prefix.

The same idea appears in software as the parallel scan ([parallel prefix](#/parallel_prefix), [scan in the fork-join model](#/p_scan_stencil_lu)) and it is the final adder after a [Wallace tree](#/multiplier_circuits).

## In this implementation
`build_cla` constructs the Kogge–Stone network on `Circuit` wires; tests verify correctness for random 1–16-bit operands and compare depth against the ripple design (logarithmic vs linear).

The carry-in is fixed at 0, so the prefix runs over the $n$ positions only and `G[i-1]` is used directly as $c_i$. The propagate signal is the XOR $a_i \oplus b_i$, which is reused for the sum bits. The demo adds $100 + 155 = 255$ with 8 bits and tabulates ripple vs lookahead depth and lookahead size for $n = 4 \dots 128$. The same builder is copied into [`multiplier_circuits`](#/multiplier_circuits) for the Wallace tree's final addition.

## Exam traps
* $G$ uses $P$ of the **high** block: $(G,P)\circ(G',P') = (G \vee PG',\,PP')$, not $G' \vee P'G$. Swapping the order gives wrong carries.
* Propagate may be $a \vee b$ for the carry logic (when both are 1 the generate already fires) but the **sum** needs $a \oplus b$.
* "Lookahead" does not mean size $\Theta(n \lg n)$: that is one network (Kogge–Stone); tree networks give $\Theta(n)$ size.
* Depth $\Theta(\lg n)$ needs bounded fan-in arguments; with unbounded fan-in the unrolled two-level formula has constant depth but $\Theta(n^2)$ wires and gates of fan-in $n+1$.

## Practice problems
**1.** Write $c_4$ in terms of $g_i, p_i$ and $c_0$ and count its terms.

**Solution.** $c_4 = g_3 \vee p_3g_2 \vee p_3p_2g_1 \vee p_3p_2p_1g_0 \vee p_3p_2p_1p_0c_0$: five terms. In general $c_n$ has $n+1$ terms, one for each place where a carry can be born (positions $0..n-1$, or the carry-in) followed by propagation up to the top.

**2.** For a 64-bit Kogge–Stone adder in this model, give the number of prefix levels, the depth and the size.

**Solution.** $L = \lg 64 = 6$ levels; depth $2\cdot 6 + 1 = 13$; size $3\cdot 64\cdot 6 + 2 = 1154$ (from $3n - 1 + 3(nL - 2^L + 1) = 191 + 3\cdot 321 = 1154$).

**3.** Show by example that the combine operator is not commutative, and explain why associativity is still enough for a prefix network.

**Solution.** With $g = (1,0)$ and $k = (0,0)$: $g \circ k = (1 \vee 0\cdot 0,\; 0\cdot 0) = (1,0) = g$, but $k \circ g = (0 \vee 0\cdot 1,\; 0\cdot 0) = (0,0) = k$. A prefix network only re-parenthesises the fixed sequence $x_{n-1} \circ \dots \circ x_0$; it never reorders operands, so associativity alone guarantees every grouping gives the same value.

**4.** Using statuses, find $c_1..c_4$ for $a = 0101_2$, $b = 0011_2$ (carry-in 0) without adding.

**Solution.** Positions 0..3: $(a_i,b_i) = (1,1),(0,1),(1,0),(0,0)$, statuses g, p, p, k. Prefixes: [0:0] = g ⇒ $c_1 = 1$; [1:0] = p∘g = g ⇒ $c_2 = 1$; [2:0] = p∘g = g ⇒ $c_3 = 1$; [3:0] = k∘(…) = k ⇒ $c_4 = 0$. Check: $5 + 3 = 8 = 1000_2$; the carries into bits 1, 2, 3 are 1 and no carry leaves bit 3. ✓
