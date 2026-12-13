# Parallel Matrix-Vector Product (P-MAT-VEC)

## What it is
Section 27.1 introduces the **fork-join** model with `spawn`, `sync` and `parallel for`. Its second example multiplies an `n × n` matrix by a vector: the `n` entries of `y = Ax` are independent, so the loop over rows can be a **`parallel for`**. It is the standard first example of analysing a program by its **work** `T₁`, **span** `T∞` and **parallelism** `T₁/T∞` (compare [P-FIB](#/p_fib)).

**Problem.** Given an $n \times n$ matrix $A = (a_{ij})$ and a vector $x$ of length $n$, compute $y = Ax$, i.e. $y_i = \sum_{j=1}^{n} a_{ij} x_j$ for $i = 1, \dots, n$.

## How it works
A `parallel for` over `n` iterations is compiled into a binary tree of spawns of depth `lg n`, so its span is `Θ(lg n)` plus the span of one iteration. For P-MAT-VEC:
* **work** `T₁ = Θ(n²)` — the same as the serial algorithm;
* **span**: `Θ(lg n)` to launch the rows, plus `Θ(n)` for a serial dot product → `Θ(n)`; parallelism `Θ(n)`. If each row sum is itself a parallel reduction tree, the span drops to `Θ(lg n)`, parallelism `Θ(n²/lg n)`.

**Determinacy races.** Making *both* loops parallel with every iteration doing `y[i] += a[i][j]·x[j]` is **wrong**: two strands may read the same old value of `y[i]`, and one update is lost. Each parallel strand must write only to locations no concurrently running strand touches.

```mermaid
flowchart TB
  S["parallel for i = 1..n"] --> R1["row 1: y₁ = Σ a₁ⱼ xⱼ"]
  S --> R2["row 2"]
  S --> R3["…"]
  S --> Rn["row n"]
```

**Pseudocode** (own formulation):

```text
P-MAT-VEC(A, x, n)
  let y[1..n] be a new array
  parallel for i = 1 to n
      y[i] = 0
  parallel for i = 1 to n          // rows are independent
      for j = 1 to n               // serial dot product: only strand i touches y[i]
          y[i] = y[i] + A[i][j] * x[j]
  return y

LOOP(lo, hi)                       // how "parallel for i = lo to hi: BODY(i)" is executed
  if lo == hi: BODY(lo)
  else mid = floor((lo + hi) / 2)
       spawn LOOP(lo, mid)
       LOOP(mid + 1, hi)
       sync
```

**Cost of a parallel loop.** The recursion tree of `LOOP` is a balanced binary tree with $n$ leaves, so it has $n - 1$ internal nodes (work $\Theta(n)$ for loop control) and depth $\lceil \lg n \rceil$. Therefore
$$T_1(\text{loop}) = \Theta(n) + \sum_i T_1(\text{iter}_i), \qquad T_\infty(\text{loop}) = \Theta(\lg n) + \max_i T_\infty(\text{iter}_i).$$
For P-MAT-VEC each iteration costs $\Theta(n)$ in both work and span, so $T_1 = \Theta(n) + n\cdot\Theta(n) = \Theta(n^2)$ and $T_\infty = \Theta(\lg n) + \Theta(n) = \Theta(n)$. The initialisation loop adds $\Theta(n)$ work and $\Theta(\lg n)$ span, which changes nothing.

**Reduction tree for one row.** Replace the serial $j$ loop by a divide-and-conquer sum:

```text
ROW-SUM(i, lo, hi)                 // returns sum of A[i][j]*x[j] for lo <= j <= hi
  if lo == hi: return A[i][lo] * x[lo]
  mid = floor((lo + hi) / 2)
  s1 = spawn ROW-SUM(i, lo, mid)
  s2 = ROW-SUM(i, mid + 1, hi)
  sync
  return s1 + s2
```
Its work is $\Theta(n)$ and its span $\Theta(\lg n)$; with `y[i] = ROW-SUM(i, 1, n)` inside the parallel row loop, the total span is $\Theta(\lg n) + \Theta(\lg n) = \Theta(\lg n)$ and the work stays $\Theta(n^2)$. Each partial sum lives in its own local variable, so there is no race.

## Determinacy races in detail
A **determinacy race** occurs when two logically parallel instructions access the same memory location and at least one writes. `y[i] = y[i] + v` is really three steps: read `y[i]` into a register, add `v`, write back. If strands $s_1$ and $s_2$ both read $y_i = 0$ before either writes, the final value is whichever write comes last — one contribution vanishes.

```text
time   strand s1            strand s2            y[i]
 1     r1 = y[i]   (0)                            0
 2                          r2 = y[i]   (0)       0
 3     r1 = r1 + 3                                0
 4                          r2 = r2 + 5           0
 5     y[i] = r1                                  3
 6                          y[i] = r2             5     (correct answer: 8)
```
Races are dangerous because most interleavings give the right answer, so testing rarely finds them. The cure is structural: make logically parallel strands write disjoint locations, and combine partial results only after a `sync`.

## Worked example
$A = \begin{pmatrix}1&2&3\\4&5&6\\7&8&10\end{pmatrix}$, $x = (1,1,1)$. Three row strands run in parallel:
$y_1 = 1+2+3 = 6$, $y_2 = 4+5+6 = 15$, $y_3 = 7+8+10 = 25$, so $y = (6, 15, 25)$.
With serial dot products the critical path is: the loop-control spawns down to one row ($\lceil \lg 3 \rceil = 2$ levels) plus that row's 3 multiply-adds. With the tree reduction, a row needs one level of multiplications plus $\lceil \lg 3\rceil = 2$ levels of additions.

**Numbers from the implementation's span model** (`work_span_serial_rows` returns $(n^2,\ n + \lceil \lg n \rceil)$, `work_span_parallel_rows` returns $(n^2,\ 2\lceil \lg n \rceil + 1)$):

| $n$ | work | span, serial rows | parallelism | span, tree rows | parallelism |
|---|---|---|---|---|---|
| 8 | 64 | 11 | 5.8 | 7 | 9.1 |
| 64 | 4096 | 70 | 58.5 | 13 | 315.1 |
| 1024 | 1 048 576 | 1034 | 1014.1 | 21 | 49 932.2 |

For $n = 1024$ the serial-row version can use about a thousand processors profitably; the tree version, about fifty thousand.

## Complexity
`T₁ = Θ(n²)`, `T∞ = Θ(n)` (or `Θ(lg n)` with reductions), by the work law `T_P ≥ T₁/P` and span law `T_P ≥ T∞`, speedup is limited by the parallelism.

Space: $\Theta(n)$ for $y$ beyond the input; the tree reduction needs $O(\lg n)$ stack per active strand.

## When to use it
Basic building block of dense linear algebra and neural-network inference; the same row-partitioning pattern drives GPU kernels and [parallel matrix multiplication](#/p_matrix_multiply).

In practice the serial-row version is usually preferred: for $n$ much larger than the core count its parallelism $\Theta(n)$ already gives ample slackness, and contiguous row scans use caches well. Scheduling bounds are in [greedy scheduling](#/brent_scheduling).

## In this implementation
Rows are divided among `std::thread::scope` workers (`chunks_mut` makes writes disjoint, so no race is possible). Tests check the result against the serial product for 1–100 workers, and the span formulas; the racy accumulator shows a lost update (4 instead of 10).

`racy_accumulate` replays the worst interleaving: every strand reads the old value 0 before any writes, so with contributions 1, 2, 3, 4 only the last write (4) survives.

## Exam traps
* The span of a `parallel for` is **not** $\Theta(1)$: the spawn tree adds $\Theta(\lg n)$.
* A loop whose iterations write the **same** location is not parallel-safe, even if the operation (addition) is associative and commutative; atomic updates would remove the lost update but serialize those writes.
* Parallelism $\Theta(n)$ versus $\Theta(n^2/\lg n)$: know which variant gives which.
* Work counts loop-control overhead $\Theta(n)$ per parallel loop; it is dominated here but not always.

## Practice problems
1. Give work and span of a doubly nested `parallel for i`, `parallel for j` loop whose body is a $\Theta(1)$ write to $B[i][j]$ (matrix copy).
   **Solution.** Work $\Theta(n^2)$ (including $\Theta(n)$ control per inner loop, $n$ inner loops, plus $\Theta(n)$ outer). Span $\Theta(\lg n) + \Theta(\lg n) + \Theta(1) = \Theta(\lg n)$. Parallelism $\Theta(n^2/\lg n)$. No race: each $(i,j)$ writes its own cell.

2. A `parallel for i = 1 to n` loop has an iteration costing $\Theta(i)$ (serial). Find work, span and parallelism.
   **Solution.** Work $\Theta(n) + \sum_{i=1}^n \Theta(i) = \Theta(n^2)$. Span $\Theta(\lg n) + \max_i \Theta(i) = \Theta(n)$. Parallelism $\Theta(n)$.

3. Two strands each execute `x = x + 1` on a shared `x` initially 0, logically in parallel. List all possible final values.
   **Solution.** 2 if one strand's write precedes the other's read; 1 if both read 0 before either writes. So $\{1, 2\}$.

4. Compute $y = A^{\mathsf T} x$ by `parallel for j` over columns, each doing `for i: z[i] += A[j][i] * x[j]`. Is it correct? Fix it.
   **Solution.** Incorrect: every column strand updates every `z[i]`, a determinacy race. Fix: loop in parallel over the **output** index $i$ and compute `z[i] = Σ_j A[j][i] x[j]` serially (or by a reduction tree) inside, so each strand owns one output.

5. With serial dot products and $n = 4096$, about how many processors can still get near-linear speedup?
   **Solution.** Parallelism $\approx n^2/(n + \lg n) = 16\,777\,216 / 4108 \approx 4084$. For slackness 10, use at most about 400 processors.
