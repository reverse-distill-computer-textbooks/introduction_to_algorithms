# Computational Models & the RAM Model (Lesson 0)

## What it is
Before analyzing [Insertion Sort](#/insertion_sort) or proving any Big-$O$ bound, **CLRS Chapter 2 (§2.2, *Analyzing algorithms*)** defines the abstract computer executing our pseudocode: the **Random-Access Machine (RAM)** model. Because Big-$O$ runtime depends on which operations cost $O(1)$ and what the hardware charges for memory, stating the machine model first is **Lesson 0** of algorithm analysis.

## What Computer Does CLRS Assume?
The standard sequential RAM model is closer to an idealized von Neumann machine than to an actual x86 or ARM microarchitecture:

| Architectural Property | CLRS RAM Assumption |
|---|---|
| **Processor** | One processor executing instructions **sequentially** (no concurrency) |
| **Memory** | Flat, random-access array of words |
| **Memory latency** | Every load/store costs **$O(1)$** (uniform access time) |
| **Arithmetic & logic** | Add, subtract, multiply, divide, remainder, shifts, and bitwise ops cost **$O(1)$** |
| **Word size** | Wide enough to address input elements, typically $w = \Theta(\lg n)$ bits |
| **Instructions** | Data movement (`load`, `store`, copy), arithmetic, comparisons, branches, calls/returns |
| **Cache hierarchy** | **Ignored** (L1/L2/L3 caches, TLB, DRAM row buffers absent) |
| **Instruction pipeline** | **Ignored** (no branch mispredictions or out-of-order hazards) |
| **Multicore execution** | **Ignored** in sequential analysis (revisited in parallel/PRAM chapters) |
| **SIMD / GPU** | **Ignored** (no vector lanes, warps, or divergence) |

This simplification lets us study algorithmic scaling independently of any specific CPU generation.

**Gray areas the model settles by convention.** Floor, ceiling and integer division are $O(1)$. Computing $2^k$ is $O(1)$ when $k \le w$ (it is a shift), but general exponentiation $x^y$ is not a primitive. Words hold $c \lg n$ bits for a constant $c \ge 1$: at least $\lg n$ so an index into the input fits in one word, and only a constant factor more so that one "constant-time" operation cannot secretly process a huge amount of data (see practice problem 3).

## How it works
Costing pseudocode on the RAM: running time is the number of primitive steps executed, written as a function $T(n)$ of the **input size** $n$. The input size depends on the problem: number of items for sorting, number of bits for arithmetic on big integers, $|V| + |E|$ for graphs. The recipe:
1. Give line $k$ of the pseudocode a constant cost $c_k$ (one line may be several primitive instructions, but a fixed number of them; a call to a subroutine is *not* constant).
2. Count how many times $t_k$ each line runs on an input of size $n$; a loop header runs once more than its body.
3. $T(n) = \sum_k c_k t_k$; then keep only the **order of growth** (the leading term, without its constant).

**Insertion sort with unit costs** (every $c_k = 1$, as in this repository's profiler). Let $t_j$ be the number of times the `while` test runs when inserting $A[j]$, $j = 2..n$:
```text
for j = 2 to n                       n          (one extra test to exit)
    key = A[j]                       n − 1
    i = j − 1                        n − 1
    while i > 0 and A[i] > key       Σ t_j
        A[i+1] = A[i]                Σ (t_j − 1)
        i = i − 1                    Σ (t_j − 1)
    A[i+1] = key                     n − 1
T(n) = n + 3(n − 1) + Σ t_j + 2 Σ (t_j − 1)
```
Each shift removes exactly one inversion, so $\sum (t_j - 1) = I$, the number of inversions, and $\sum t_j = (n - 1) + I$. Hence
$$T(n) = 5n - 4 + 3I.$$
- *Best case* (sorted, $I = 0$): $T(n) = 5n - 4$, linear.
- *Worst case* (reverse sorted, $I = n(n-1)/2$): $T(n) = \tfrac32 n^2 + \tfrac72 n - 4$, quadratic.
- *Average case* (random order, $E[I] = n(n-1)/4$ by indicator variables): still $\Theta(n^2)$.

**Worked example.** $A = [3, 1, 2, 5, 4]$ has inversions $(3,1), (3,2), (5,4)$, so $I = 3$ and $T = 5 \cdot 5 - 4 + 3 \cdot 3 = 30$. Line by line: $t = (2, 2, 1, 2)$ for $j = 2..5$, so $5 + 12 + 7 + 2 \cdot 3 = 30$. The profiler `insertion_sort_ram_profile([3,1,2,5,4])` reports exactly 30 steps; for $n = 32$ it reports 156 (sorted) and 1644 (reversed), matching $5n - 4$ and $\tfrac32 n^2 + \tfrac72 n - 4$.

## Why These Assumptions Matter: Array vs. Linked List
Consider traversing $n$ elements stored either sequentially in an array or scattered across nodes in a linked list:

```mermaid
flowchart LR
  subgraph RAM["CLRS RAM Model: Both O(n)"]
    A1["Array scan: n steps"]
    L1["Linked list walk: n steps"]
  end
  subgraph HW["Real Hardware Reality"]
    A2["Contiguous cache lines + hardware prefetching\n≈ n/B cache misses"]
    L2["Pointer chasing across cold cache lines\n≈ n cache misses (dependent stalls)"]
  end
  RAM --> HW
```

In the RAM model, both take $\Theta(n)$ time. On real silicon, contiguous array traversal streams sequential cache lines ($B$ elements per line) and hides latency with hardware prefetchers, while pointer chasing stalls on almost every node because the next address isn't known until the current DRAM load returns.

For bridging algorithms to real systems hardware, it helps to track **three distinct layers of cost**:
1. **Algorithmic complexity:** asymptotic growth like $O(n)$, $\Theta(n \lg n)$, or $O(V + E)$.
2. **Machine cost:** concrete instruction counts, memory loads/stores, and bit operations (like CLRS §2.2 line-by-line profiling of [Insertion Sort](#/insertion_sort) or [Bit Complexity](#/modular_exponentiation)).
3. **Hardware cost:** cache misses, memory bandwidth, thread parallelism, critical-path latency, energy, and silicon area.

## Other Computational Models in CS & CLRS
When sequential unit-cost RAM hides the true bottleneck, computer scientists switch to a richer model:

| Model | What It Adds or Changes | Covered in This Repo |
|---|---|---|
| **RAM / Word-RAM** | $O(1)$ memory access and $w$-bit integer operations | [Insertion Sort](#/insertion_sort), [Radix Sort](#/radix_sort), [van Emde Boas](#/van_emde_boas_tree) |
| **Bit Complexity** | Measures single-bit operations when integers grow past machine words | [Modular Exponentiation](#/modular_exponentiation), [RSA](#/rsa), [Karatsuba](#/karatsuba) |
| **External-Memory / I/O Model** | Counts block transfers ($B$ items/page) between fast RAM and disk | [B-Trees](#/b_tree) |
| **Cache-Aware / Cache-Oblivious** | Optimizes block transfers across L1/L2/L3 without hardcoding $B, M$ | [Matrix Multiplication](#/matrix_multiply), [Strassen](#/strassen) |
| **PRAM (1st ed.)** | Synchronous shared-memory processors executing in lockstep | [PRAM Overview](#/topic/pram): [Parallel Prefix](#/parallel_prefix), [CRCW Maximum](#/crcw_maximum) |
| **Work–Span / Fork–Join (3e–4e)** | Total work $T_1$ vs. critical-path span $T_\infty$ + scheduler bounds | [Parallel Overview](#/topic/parallel): [Brent's Theorem](#/brent_scheduling), [Parallel Merge Sort](#/p_merge_sort) |
| **GPU / SIMT** | Wide lockstep lanes, warp divergence penalties, coalesced memory | Related to [P-Scan / Stencil](#/p_scan_stencil_lu) |
| **Circuit Model** | Combinational logic gates, circuit depth (latency), and area | [Circuits Overview](#/topic/circuits): [Carry-Lookahead Adder](#/carry_lookahead_adder), [Multipliers](#/multiplier_circuits) |

## Complexity
What "complexity" means in this model:
- **Worst-case running time** $T(n) = \max$ steps over all inputs of size $n$: the usual guarantee, and an upper bound for every input.
- **Average-case running time**: expected steps under a stated input distribution (often "all orders equally likely"); see [the hiring problem](#/hire_assistant).
- **Best case**: shows only how fast an algorithm *can* be.
- **Space**: the number of memory words used beyond the input (each word holds $\Theta(\lg n)$ bits).
- Constant factors and lower-order terms are dropped because they depend on the machine and the exact line costs; the order of growth (studied with asymptotic notation in the [Foundations overview](#/topic/foundations)) does not.

## Complexity & Limitations
Is the RAM model universal? It simulates Turing machines within a polynomial overhead, so **P** vs. **NP** robustness stays intact — **but** choosing a different cost model fundamentally changes which algorithm wins (e.g., B-trees beat balanced binary search trees on disk; radix/van Emde Boas beat comparison bounds when word operations are leveraged; work-span exposes parallelism hidden on a single core).

## When to use it
Use the unit-cost RAM for every ordinary sequential analysis in CLRS: sorting, searching, data structures, graph algorithms. Switch models when its hidden assumptions are the bottleneck: numbers much longer than $\lg n$ bits (bit complexity, e.g. [modular exponentiation](#/modular_exponentiation)), data on disk ([B-trees](#/b_tree)), several processors ([work and span](#/brent_scheduling)), or hardware design ([circuits](#/topic/circuits)).

## In this implementation
* **`insertion_sort_ram_profile`**: executes CLRS §2.2 line-by-line statement counting on [Insertion Sort](#/insertion_sort) and verifies exact match against the textbook's closed-form formulas ($5n - 4$ best case vs. quadratic worst case).
* **`compare_traversal_costs` / `simulate_direct_mapped_cache`**: contrasts $O(n)$ sequential array scan against $O(n)$ shuffled pointer-chasing under a direct-mapped cache simulator.
* **`repeated_squaring_bit_cost`**: demonstrates why unit-cost Word-RAM breaks when repeated squaring inflates integer bit-widths exponentially.

## Exam traps
- A line that calls a subroutine or loops over a slice (`sort(A)`, `max(A[1..j])`, `x in list`) is **not** constant time.
- A `for` loop header runs $n$ times for a body that runs $n - 1$ times; counting it as $n - 1$ changes constants, not the order of growth.
- Unit cost per arithmetic operation holds only while values fit in $O(\lg n)$-bit words; repeated squaring or factorials quickly break that.
- "Best case $\Theta(n)$" does not make an algorithm linear; state which case a bound refers to.
- The RAM charges array scans and pointer chasing equally; real cache behaviour can differ by a large constant factor.

## Practice problems
**1.** Count unit-cost steps for: `s = 0; for i = 1 to n: s = s + A[i]; return s`.

**Solution.** `s = 0`: 1; loop header: $n + 1$ tests; body: $n$; `return`: 1. $T(n) = 2n + 3 = \Theta(n)$ on every input, so best, average and worst cases coincide.

**2.** Using $T(n) = 5n - 4 + 3I$, give the unit-cost step counts of insertion sort on $[1,2,3,4,5]$, on $[5,4,3,2,1]$ and on $[2,1,4,3,5]$.

**Solution.** $I = 0$: $T = 21$. $I = 10$: $T = 21 + 30 = 51$ ($= \tfrac32 \cdot 25 + \tfrac72 \cdot 5 - 4$). $I = 2$ (pairs $(2,1)$ and $(4,3)$): $T = 27$.

**3.** Why must the word size be $O(\lg n)$ rather than unlimited? Give an example of what goes wrong.

**Solution.** With unbounded words one register could hold the entire input: pack $n$ fields of $b$ bits (plus a spare bit each) into one word, and a single "constant-time" addition adds $n$ pairs at once. Such tricks make problems look faster than any real machine allows. Capping words at $c \lg n$ bits keeps each primitive step a bounded amount of work while still letting a word hold an array index.

**4.** Computing $x^{2^k}$ by $k$ repeated squarings costs $k$ word operations in the unit-cost model. Starting from a 2-bit number and charging $b^2$ bit operations to square a $b$-bit number (whose square has $2b$ bits), what is the bit cost for $k = 10$?

**Solution.** The sizes are $2, 4, 8, \dots, 2^{10}$ bits before each squaring, so the cost is $\sum_{t=1}^{10} (2^t)^2 = \sum_{t=1}^{10} 4^t = \frac{4(4^{10} - 1)}{3} = 1\,398\,100$ bit operations, versus 10 "unit" multiplications. This is what `repeated_squaring_bit_cost(10)` returns; the unit-cost model is only honest while numbers fit in a word.
