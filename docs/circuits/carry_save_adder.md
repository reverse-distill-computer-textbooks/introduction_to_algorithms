# Carry-Save Adder

## What it is
Adding **three** numbers with ordinary adders needs two carry-propagating additions. A **carry-save adder** (CSA, also called a 3:2 compressor) reduces three `n`-bit numbers `x, y, z` to **two** numbers `s` and `t` with `x + y + z = s + t` in **constant depth**, because no carry is propagated — the carries are *saved* as a separate vector.

**Precise statement.** Input: $x, y, z$, each $n$ bits. Output: $s$ ($n$ bits) and $t$ ($n+1$ bits, with $t_0 = 0$) such that $x + y + z = s + t$ exactly (no overflow is lost). The pair $(s, t)$ is called the **carry-save representation** of the sum: a redundant number system in which each column holds a digit in $\{0,1,2\}$.

## How it works
Use one full adder per bit position *in parallel*:

* `sᵢ = xᵢ ⊕ yᵢ ⊕ zᵢ` (sum, stays in column `i`)
* `tᵢ₊₁ = majority(xᵢ, yᵢ, zᵢ)` (carry, moves to column `i+1`)

Since each full adder reduces three bits of weight `2ⁱ` to one bit of weight `2ⁱ` and one of weight `2ⁱ⁺¹` (the same total value), the identity `x + y + z = s + t` follows.

```mermaid
flowchart LR
  subgraph "column i"
    xi((xᵢ)) & yi((yᵢ)) & zi((zᵢ)) --> FAi["FA"]
  end
  FAi --> si((sᵢ))
  FAi -- "weight 2ⁱ⁺¹" --> ti1((tᵢ₊₁))
```

```text
CARRY-SAVE-ADD(x, y, z, n)
    t[0] = 0
    for i = 0 to n - 1 in parallel          // no dependence between columns
        s[i]   = x[i] XOR y[i] XOR z[i]
        t[i+1] = MAJORITY(x[i], y[i], z[i])
    return (s, t)
```

**Proof of the identity.** For every column the full adder satisfies $x_i + y_i + z_i = s_i + 2t_{i+1}$. Multiply by $2^i$ and sum over $i = 0..n-1$:
$x + y + z = \sum_i 2^i s_i + \sum_i 2^{i+1} t_{i+1} = s + t$ (using $t_0 = 0$). No column reads anything from another column, which is why the depth does not grow with $n$.

## Worked example
$x = 37 = 100101_2$, $y = 21 = 010101_2$, $z = 50 = 110010_2$ (the demo's numbers). Columns from bit 0:

| column $i$ | $x_i\,y_i\,z_i$ | $s_i$ | $t_{i+1}$ |
|---|---|---|---|
| 0 | 1 1 0 | 0 | 1 |
| 1 | 0 0 1 | 1 | 0 |
| 2 | 1 1 0 | 0 | 1 |
| 3 | 0 0 0 | 0 | 0 |
| 4 | 0 1 1 | 0 | 1 |
| 5 | 1 0 1 | 0 | 1 |

$s = 000010_2 = 2$, $t = t_6\dots t_0 = 1101010_2 = 106$, and $s + t = 108 = 37 + 21 + 50$. ✓ One ordinary addition $2 + 106$ (by a [ripple](#/ripple_carry_adder) or [lookahead](#/carry_lookahead_adder) adder) finishes the job.

## Adding many numbers: CSA trees
To add $k$ numbers, keep replacing three of them by two. Each CSA removes exactly one number, so **$k-2$ CSAs** bring $k$ numbers down to 2, and one carry-propagate adder finishes.
* Chained one after another (an "array"): $k-2$ CSA levels, depth $\Theta(k)$.
* As a **tree** (all disjoint triples at once): one level maps $k$ rows to $2\lfloor k/3\rfloor + (k \bmod 3)$, roughly $2k/3$. The number of levels $L(k)$ is the smallest $j$ with $d_j \ge k$ in the sequence $d_0 = 2$, $d_{j+1} = \lfloor 3d_j/2 \rfloor$: $2, 3, 4, 6, 9, 13, 19, 28, 42, 63, 94, \dots$ So $L(3)=1$, $L(4)=2$, $L(9)=4$, $L(16)=6$, $L(32)=8$, $L(64)=10$, and in general $L(k) = \Theta(\log_{3/2} k) = \Theta(\lg k)$.

Total depth for summing $k$ numbers of $n$ bits: $3L(k)$ for the tree plus $O(\lg(n + \lg k))$ for the final lookahead adder (the sum has $n + \lceil \lg k \rceil$ bits). This is exactly the [Wallace-tree multiplier](#/multiplier_circuits) with $k = n$ partial products.

## Complexity
Size `5n`, depth 3 — independent of `n`. One final carry-propagating adder is still needed to turn `(s, t)` into a single number.

Why the final adder cannot be avoided: the top bit of the true sum depends on all $3n$ input bits, so producing a single binary number needs depth $\ge \lceil \lg 3n \rceil$ ([lower bound](#/combinational_circuits)). The CSA dodges this by producing a *redundant* answer.

## When to use it
Summing many numbers (multiplier partial products — see the [Wallace tree](#/multiplier_circuits)), multi-operand adders, DSP accumulators (MAC units), and checksum/CRC hardware.

**Accumulating a stream.** A multiply-accumulate unit can keep its running total in carry-save form $(S, T)$: each clock cycle one CSA folds the new operand in ($S + T + \text{new} \to S' + T'$) with constant cycle time, and only at the very end is $S + T$ resolved by a fast adder. Compare the [clocked circuits](#/clocked_circuits) page for cycle-time reasoning.

## In this implementation
`build_csa` appends the compressor to a `Circuit`; tests check `s + t = x + y + z` for random inputs and assert constant depth 3.

`build_csa(c, x, y, z)` returns `s` as $n$ wires and `t` as $n+1$ wires whose first entry is a constant-0 wire, matching the precise statement above. Each column is the 5-gate full adder, so the sum outputs have depth 2 and the carry outputs depth 3. `add3(n, x, y, z)` evaluates the circuit; the demo reproduces the example above and prints size $5n$ (20, 80, 320 gates for $n = 4, 16, 64$) with depth 3 throughout.

## Exam traps
* The carry vector is **shifted**: $t_{i+1}$ comes from column $i$. Forgetting the shift (adding $\sum 2^i \text{maj}_i$) gives a wrong total.
* $t$ needs $n+1$ bits; dropping $t_n$ loses $2^n$ whenever the top column has two or more 1s.
* A CSA does **not** output the sum; it outputs two numbers with the right total. Constant depth is possible only because of that.
* $k$ numbers need $k-2$ CSAs regardless of arrangement; the arrangement changes depth, not count.
* Levels of a CSA tree grow like $\log_{3/2} k$, not $\log_2 k$.

## Practice problems
**1.** Carry-save add $x = 1011_2$, $y = 0110_2$, $z = 1101_2$. Give $s$, $t$ and check.

**Solution.** Columns 0..3: $(1,0,1)$, $(1,1,0)$, $(0,1,1)$, $(1,0,1)$ — every column has exactly two 1s, so every $s_i = 0$ and every $t_{i+1} = 1$. $s = 0$, $t = 11110_2 = 30$. Check: $11 + 6 + 13 = 30$. ✓

**2.** How many CSAs and how many CSA levels are needed to reduce 12 numbers to 2 with a tree? What would a chain need?

**Solution.** CSAs: $12 - 2 = 10$ either way. Tree levels: $12 \to 8 \to 6 \to 4 \to 3 \to 2$, i.e. 5 levels (consistent with $d_4 = 9 < 12 \le 13 = d_5$). A chain needs 10 levels, depth 30 instead of 15 in this gate model.

**3.** A 4:2 compressor reduces four numbers to two. Build it from CSAs and give its depth in this model.

**Solution.** CSA$(w, x, y) \to (s_1, t_1)$, then CSA$(s_1, t_1, z) \to (s, t)$: two CSAs, $w + x + y + z = s_1 + t_1 + z = s + t$. The first CSA's outputs are ready by depth 3 (its carries), so the second CSA finishes by depth $3 + 3 = 6$; building the circuit confirms depth 6.

**4.** Explain why $s + t$ can be resolved with one $(n+1)$-bit addition and give the total depth of a 3-operand adder for $n = 32$ using this repo's CSA and Kogge–Stone adder (assume the lookahead adds 33-bit numbers with depth $2\lceil \lg 33 \rceil + 1$).

**Solution.** $s < 2^n$ and $t < 2^{n+1}$, so one $(n+1)$-bit adder (carry-out gives the extra bit) computes $s + t$. Depth $\le 3 + (2\cdot 6 + 1) = 16$, versus $2n + 3 = 67$ for two chained ripple adders ([ripple-carry adder](#/ripple_carry_adder), problem 3). Building the circuit gives depth 15, slightly below the bound, because for 33 bits (not a power of 2) this Kogge–Stone network has depth 12, one less than the bound $2\lceil \lg 33\rceil + 1$.
