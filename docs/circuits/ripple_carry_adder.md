# Ripple-Carry Adder

## What it is
To add two `n`-bit binary numbers `a` and `b` chain `n` [full adders](#/combinational_circuits): stage `i` adds bits `aᵢ`, `bᵢ` and the carry `cᵢ` from the previous stage, producing sum bit `sᵢ` and carry `cᵢ₊₁`. This is the schoolbook algorithm cast in hardware.

**Problem statement.** Input: $a = \sum_{i=0}^{n-1} a_i 2^i$ and $b = \sum_{i=0}^{n-1} b_i 2^i$ (bit $0$ is the least significant), and a carry-in $c_0 \in \{0,1\}$ (normally 0). Output: the $n+1$ bits $s_0,\dots,s_{n-1}, s_n$ of $a + b + c_0 = \sum_{i=0}^{n} s_i 2^i$, where $s_n = c_n$ is the **carry-out**.

## How it works
```mermaid
flowchart LR
  c0((c0 = 0)) --> FA0["FA₀<br/>a₀ b₀"] -- c1 --> FA1["FA₁<br/>a₁ b₁"] -- c2 --> FA2["FA₂<br/>a₂ b₂"] -- c3 --> FA3["FA₃<br/>a₃ b₃"] --> c4((c4 = carry out))
  FA0 --> s0((s0))
  FA1 --> s1((s1))
  FA2 --> s2((s2))
  FA3 --> s3((s3))
```
Correctness follows by induction on `i` using the invariant `Σ_{j<i} 2ʲ(aⱼ + bⱼ) = Σ_{j<i} 2ʲ sⱼ + 2ⁱ cᵢ`.

The **critical path** is the carry chain: `c_{i+1}` is available only after `c_i`, so depth grows by 2 per stage (AND then OR in each full adder).

```text
RIPPLE-ADD(a, b, n, c0)          // bit arrays, index 0 = least significant
    c = c0
    for i = 0 to n - 1
        s[i] = a[i] XOR b[i] XOR c          // parity
        c    = MAJORITY(a[i], b[i], c)       // = a[i]b[i] OR (a[i] XOR b[i]) c
    s[n] = c                                 // carry-out
    return s
```

## Worked example
Add $a = 13 = 1101_2$ and $b = 7 = 0111_2$ with $n = 4$, $c_0 = 0$ (columns listed from bit 0 upward):

| $i$ | $a_i$ | $b_i$ | $c_i$ | $a_i+b_i+c_i$ | $s_i$ | $c_{i+1}$ |
|---|---|---|---|---|---|---|
| 0 | 1 | 1 | 0 | 2 | 0 | 1 |
| 1 | 0 | 1 | 1 | 2 | 0 | 1 |
| 2 | 1 | 1 | 1 | 3 | 1 | 1 |
| 3 | 1 | 0 | 1 | 2 | 0 | 1 |

Result $c_4 s_3 s_2 s_1 s_0 = 10100_2 = 20 = 13 + 7$. Check the invariant after $i = 2$ stages: $\sum_{j<2}2^j(a_j+b_j) = 2 + 2\cdot 1 = 4$ and $\sum_{j<2}2^j s_j + 2^2 c_2 = 0 + 4 = 4$. ✓

## Correctness
Let $P(i)$ be the invariant $\sum_{j<i} 2^j(a_j+b_j) + c_0 = \sum_{j<i} 2^j s_j + 2^i c_i$ (with the carry-in included).
* **Initialization** ($i=0$): both sides equal $c_0$.
* **Maintenance**: the full adder at stage $i$ guarantees $a_i + b_i + c_i = s_i + 2c_{i+1}$. Multiply by $2^i$ and add to $P(i)$: the term $2^i c_i$ cancels and we get $P(i+1)$.
* **Termination** ($i=n$): $a + b + c_0 = \sum_{j<n} 2^j s_j + 2^n c_n$, i.e. the outputs are the binary representation of the sum.

## Depth derivation
In the [full adder](#/combinational_circuits), $a_i \oplus b_i$ and $a_i b_i$ are ready at depth 1 whatever the carry; then the carry-out needs one AND and one OR after the carry-in. So with $d_i = \text{depth}(c_i)$:
* $d_0 = 0$ (constant), $d_1 = \max(1, 1+1)+1 = 3$;
* $d_{i+1} = d_i + 2$ for $i \ge 1$, hence $d_i = 2i + 1$;
* sum bits: $s_0$ has depth 2 and $s_i = (a_i \oplus b_i) \oplus c_i$ has depth $d_i + 1 = 2i + 2$ for $i \ge 1$.

The deepest output is the carry-out, depth $d_n = 2n+1$ (for $n = 4$ the output depths are 2, 4, 6, 8 and 9). Every gate belongs to exactly one full adder, so the size is $5n$.

## Complexity
Size `5n` gates; depth `2n + 1`: both `Θ(n)`.

Lower bound context: any fan-in-2 adder needs depth $\ge 1 + \lceil \lg n \rceil$ (the carry-out depends on all $2n$ inputs), so ripple-carry is exponentially slower than optimal — that gap motivates the [carry-select](#/carry_select_adder) and [carry-lookahead](#/carry_lookahead_adder) adders. The *actual* settling time depends on the data: the worst case is a carry generated at bit 0 that propagates through every stage, e.g. $(2^n - 1) + 1$. For uniformly random operands the longest propagation chain is only about $\lg n$ bits long (a classical result, given here as companion material), which is why asynchronous "carry-completion" adders were once attractive.

## When to use it
Small word sizes, area-constrained designs, FPGAs (which have dedicated fast carry chains), and as the final stage inside larger multipliers when the operand is short. For speed use a [carry-lookahead adder](#/carry_lookahead_adder).

**Variants and edge cases.**
* **Subtraction** in two's complement: $a - b = a + \bar b + 1$, so feed $\bar b$ (one NOT, or one XOR with a mode bit, per position) and set $c_0 = 1$. One circuit then adds or subtracts.
* **Overflow**: for unsigned numbers the result does not fit in $n$ bits iff $c_n = 1$; for two's-complement signed numbers overflow happens iff $c_n \oplus c_{n-1} = 1$.
* A **bit-serial** version reuses a single full adder for $n$ clock cycles ([clocked circuits](#/clocked_circuits)).

## In this implementation
`build_ripple` appends the adder to any `Circuit` so other designs ([array multiplier](#/multiplier_circuits)) can reuse it; tests assert exact gate count (`5n`), depth (`2n+1`), and correctness on random operands.

`build_ripple(c, a, b, cin)` takes lists of wire indices (least significant first) and returns the $n$ sum wires plus the carry-out wire; `ripple_carry_adder(n)` wraps it with inputs $a_0..a_{n-1}, b_0..b_{n-1}$ and a constant-0 carry-in, and `add(n, x, y)` evaluates it (the demo prints $12+7 = 19$ and $15+15 = 30$).

## Exam traps
* The carry-out has depth $2n+1$, one more than the top sum bit ($2n$); quote the maximum.
* Size $\Theta(n)$ is already optimal; the weakness is only the depth.
* Do not confuse "worst-case depth" (a property of the circuit) with "how long this particular input takes to settle" (data dependent).
* Unsigned overflow is the carry-out; signed overflow is $c_n \oplus c_{n-1}$, not $c_n$.

## Practice problems
**1.** Give the size and depth of a 16-bit ripple-carry adder in this gate model, and the depth of sum bit $s_{9}$.

**Solution.** Size $5 \cdot 16 = 80$; depth $2\cdot 16 + 1 = 33$; $s_9$ has depth $2\cdot 9 + 2 = 20$.

**2.** Design an 8-bit adder/subtractor with control input $m$ ($m=0$: $a+b$, $m=1$: $a-b$). What does it cost beyond the adder?

**Solution.** Feed $b_i \oplus m$ into stage $i$ and use $c_0 = m$. When $m = 1$ every $b_i$ is inverted and 1 is added, giving $a + \bar b + 1 = a - b \pmod{2^8}$. Extra cost: 8 XOR gates (size $40 + 8 = 48$). The inverted $b$ bits arrive at depth 1 instead of 0, so $a_i \oplus b_i'$ is ready at depth 2, $c_1$ at depth 4, and the carry-out at $4 + 2\cdot 7 = 18$ instead of 17. Check: $200 - 55 = 145$; $5 - 9 \equiv 252 \pmod{256}$.

**3.** Compute $a+b+z$ for three $n$-bit numbers with two ripple-carry adders in series (the sum bits of the first feed the second; keep $n$ bits and the second carry-out). Why is the depth only $2n+3$ and not about $4n$?

**Solution.** The second adder does not wait for the whole first sum: bit $s_i$ of the first adder is ready at depth $2i+2$, just in time for stage $i$ of the second adder, whose carry chain also advances 2 levels per stage. Its stage-0 carry is ready at depth 5 and each further carry 2 levels later, so its carry-out has depth $5 + 2(n-1) = 2n+3$ (checked by building the circuit for $n = 4, 8, 16$: 11, 19, 35). The two chains run "diagonally" in parallel — a pipeline effect. A [carry-save adder](#/carry_save_adder) does even better.

**4.** Which 4-bit inputs make the carry ripple through all four stages, and what is the result?

**Solution.** Bit 0 must generate a carry ($a_0 = b_0 = 1$) and bits 1–3 must propagate it ($a_i \ne b_i$), e.g. $a = 1111_2$, $b = 0001_2$: every $c_i = 1$ and the result is $10000_2 = 16$. Any pair with this generate/propagate pattern works, e.g. $0101_2 + 1011_2 = 16$.
