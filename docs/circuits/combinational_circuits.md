# Combinational Circuits

## What it is
The first edition of CLRS had a chapter on **arithmetic circuits**: it treats hardware as an algorithmic object whose cost measures are **size** (number of gates — chip area) and **depth** (longest input-to-output gate path — propagation delay). The 2nd edition dropped the chapter, but the ideas remain central to digital design.

A **combinational circuit** is an acyclic network of logic gates (AND, OR, NOT, XOR…) whose outputs depend only on the current inputs — no memory, no clock. Contrast with [clocked circuits](#/clocked_circuits).

**Definitions you should be able to state.**
* A **combinational element** computes a fixed Boolean function of its inputs (values in $\{0,1\}$). The usual **gates** are NOT ($\neg a$), AND ($a \wedge b$), OR ($a \vee b$) and XOR ($a \oplus b$, true iff exactly one input is 1).
* **Fan-in** = number of inputs of a gate; **fan-out** = number of gate inputs a wire drives.
* A **circuit** is a directed acyclic graph: circuit inputs and constants are sources, gates are internal vertices, some wires are designated outputs.
* **Size** = number of gates (inputs and constants are free).
* **Depth** is defined recursively: $\text{depth}(w)=0$ for an input or constant wire, and for a gate $g$ with input wires $u, v$: $\text{depth}(g) = 1 + \max(\text{depth}(u), \text{depth}(v))$. The depth of the circuit is the maximum depth over its outputs. If every gate has unit delay, the depth is exactly the time after which all outputs are stable.

## How it works
Model the circuit as a DAG: each gate has at most two inputs (bounded fan-in) and its output may feed any number of gates (unbounded fan-out in the book's model). Building blocks:

* **Half adder**: `sum = a ⊕ b`, `carry = a ∧ b` — 2 gates, depth 1.
* **Full adder**: `sum = a ⊕ b ⊕ c`, `carry = ab ∨ (a ⊕ b)c` — 5 gates, sum depth 2, carry depth 3.

```mermaid
flowchart LR
  a((a)) & b((b)) --> X1["XOR"]
  a & b --> A1["AND"]
  X1 & cin((cin)) --> X2["XOR"] --> sum((sum))
  X1 & cin --> A2["AND"]
  A1 & A2 --> O["OR"] --> cout((cout))
```

**Where the full-adder formulas come from.** A full adder adds three bits $a, b, c$ whose total $a+b+c \in \{0,1,2,3\}$ is written in binary as $2\cdot\text{cout} + \text{sum}$. So $\text{sum}$ is the **parity** of the three bits ($a \oplus b \oplus c$) and $\text{cout}$ is the **majority** (1 iff at least two inputs are 1): $\text{maj}(a,b,c) = ab \vee ac \vee bc$. The cheaper form $ab \vee (a \oplus b)c$ is equal: if $a=b$ then $a\oplus b = 0$ and both sides equal $ab$ (the pair decides the majority); if $a \ne b$ then $ab = 0$, $a \oplus b = 1$, and the majority is the tie-breaker $c$. The XOR $a \oplus b$ is computed once and shared by the sum and the carry, which is why the full adder needs only 5 gates.

**Evaluating a circuit.** Process gates in a topological order (every gate after the gates feeding it) and compute each output from already-known inputs: $O(\text{size})$ sequential work. Depths are computed by the same pass with the recursive definition above — a longest-path computation in a DAG.

**Every Boolean function has a circuit.** Write $f(x_1,\dots,x_n)$ in disjunctive normal form: one AND-term (minterm) for each input row where $f=1$, ORed together. With $m$ true rows this costs at most $n$ NOTs, $m(n-1)$ ANDs and $m-1$ ORs, and depth $1 + \lceil \lg n \rceil + \lceil \lg m \rceil$ if the ANDs and ORs are arranged as balanced trees. The arithmetic circuits in this chapter are about doing much better than this generic construction.

## Worked example: majority and parity
*Majority of three bits, direct form* $(ab \vee ac) \vee bc$: three AND gates at depth 1, the first OR at depth 2, the second OR at depth 3. Size 5, depth 3. Check row $a=1, b=0, c=1$: $ab=0, ac=1, bc=0$, the ORs give 1 — correct, two of the inputs are 1.

*Parity of eight bits* $x_0 \oplus \dots \oplus x_7$ with 2-input XORs:

| arrangement | size | depth |
|---|---|---|
| chain $((x_0 \oplus x_1) \oplus x_2) \oplus \dots$ | 7 | 7 |
| balanced tree (pairs, then pairs of pairs) | 7 | 3 |

Both use $n-1 = 7$ gates (each gate reduces the number of pending values by one), but the tree has depth $\lceil \lg 8 \rceil = 3$. The same reshaping, applied to carries instead of XORs, is the whole story of the [carry-lookahead adder](#/carry_lookahead_adder).

## Lower bounds for fan-in-2 circuits
**Depth.** A wire at depth $d$ can depend on at most $2^d$ circuit inputs. *Proof by induction on $d$:* an input wire ($d=0$) depends on 1 input; a gate at depth $d$ has two input wires of depth at most $d-1$, each depending on at most $2^{d-1}$ inputs, so the gate depends on at most $2^d$. Hence an output that depends on $k$ inputs has depth $\ge \lceil \lg k \rceil$.

**Size.** An output that depends on $k$ inputs needs at least $k-1$ gates: the inputs it depends on must all be joined into one connected piece, and each 2-input gate merges at most two pieces into one.

Consequence: the carry-out of an $n$-bit adder depends on all $2n$ input bits, so **every** adder built from fan-in-2 gates has depth at least $\lceil \lg 2n \rceil = 1 + \lceil \lg n \rceil$; the carry-lookahead adder is optimal up to a constant factor.

## Complexity
Per full adder: size 5, depth 3. Depth is the quantity to minimise: it limits the clock rate. Cascading `n` full adders gives depth `Θ(n)` ([ripple carry](#/ripple_carry_adder)); smarter designs reach `Θ(lg n)` ([carry-lookahead](#/carry_lookahead_adder)).

Simulating a circuit in software costs $\Theta(\text{size})$ time; with one processor per gate it takes $\Theta(\text{depth})$ parallel steps, so depth plays the role of **span** in [parallel algorithms](#/topic/parallel).

## When to use it
RTL/gate-level design, timing analysis (critical path = depth), logic synthesis. Software simulation of hardware like this implementation is how functional models are verified.

## In this implementation
`Circuit` records gates in topological order and tracks the depth of each wire; `eval` simulates it. `full_adder` exposes size/depth, tested exhaustively on its 8 input rows.

Wire `i` is the output of the `i`-th created element. Because a gate can only refer to wires that already exist, creation order is automatically a topological order, so the depth of a new gate is computed on the spot as one plus the larger depth of its operands. Inputs and constants have depth 0 and are not counted by `size()`. The gate set is NOT, AND, OR and XOR, each with fan-in at most 2; fan-out is unlimited. The other circuit pages use the same model.

## Exam traps
* Depth counts **gates** on the longest path, not wires; inputs have depth 0.
* Depth is a maximum over paths, not a sum over gates: two gates side by side add 1 each to the size but nothing to the depth.
* Whether XOR is a primitive gate changes the constants: from AND/OR/NOT, $a \oplus b = (a \vee b) \wedge \neg(a \wedge b)$ costs 4 gates and depth 3. State your gate set.
* "Combinational" means no cycles and no state. A circuit with a feedback loop needs a clock and registers to be well defined.
* Rearranging a chain into a tree keeps the size and only works for an **associative** operation.

## Practice problems
**1.** Build a 4-bit equality tester ($e = 1$ iff $a = b$) from 2-input gates and NOT. Give its size and depth.

**Solution.** $e = \neg\big((a_0 \oplus b_0) \vee (a_1 \oplus b_1) \vee (a_2 \oplus b_2) \vee (a_3 \oplus b_3)\big)$. Four XORs at depth 1, a balanced tree of three ORs (depths 2 and 3), one NOT at depth 4. Size $4+3+1 = 8$, depth 4.

**2.** Prove that computing the AND of $n$ bits with 2-input gates needs depth $\ge \lceil \lg n \rceil$ and that a balanced tree achieves it.

**Solution.** The output depends on all $n$ inputs (with all other inputs 1, flipping any one input flips the output), so the depth lower bound above gives $\lceil \lg n \rceil$. A balanced tree reduces the number of pending values from $k$ to $\lceil k/2 \rceil$ per level, so after $\lceil \lg n \rceil$ levels one value remains; it uses $n-1$ gates, which also matches the size lower bound.

**3.** In the full adder of this page, inputs $a, b$ arrive at time 0 but $c_{\text{in}}$ arrives at time $t \ge 1$. When are sum and carry stable?

**Solution.** $a \oplus b$ and $ab$ are ready at time 1. The sum XOR needs $c_{\text{in}}$: ready at $\max(1,t)+1 = t+1$. The AND $(a\oplus b)c_{\text{in}}$ is ready at $t+1$, and the OR at $\max(1, t+1)+1 = t+2$. So the carry-out is ready **2** units after the carry-in — the "2 per stage" behind the [ripple-carry adder](#/ripple_carry_adder)'s depth $2n+1$.
