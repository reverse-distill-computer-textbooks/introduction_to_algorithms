# Horner's Rule

## What it is
Problem 2-3 introduces **Horner's rule** for evaluating

`P(x) = a₀ + a₁x + a₂x² + … + aₙxⁿ`

by parenthesising it as `a₀ + x(a₁ + x(a₂ + … + x(aₙ₋₁ + x·aₙ)…))`. Each coefficient costs exactly one multiplication and one addition, so evaluation takes Θ(n) arithmetic operations — optimal in the general model.

**Problem statement.** Input: coefficients $a_0, \dots, a_n$ of a degree-$n$ polynomial and a point $x$. Output: $P(x) = \sum_{k=0}^{n} a_k x^k$. Cost is measured in arithmetic operations (each $O(1)$ in the [RAM model](#/ram_model) as long as numbers fit in a word).

## How it works
```mermaid
flowchart LR
  y0["y = 0"] --> y1["y = aₙ + x·0"] --> y2["y = aₙ₋₁ + x·y"] --> y3["…"] --> y4["y = a₀ + x·y"]
```
The problem asks you to prove the loop invariant: at the start of the iteration with index `i`, `y = Σₖ aₖ₊ᵢ₊₁ · xᵏ`.

The naive approach (`naive_eval`) recomputes each power and uses Θ(n²) multiplications; a running-power loop (`running_power_eval`) is Θ(n) but needs twice as many multiplications as Horner.

### Pseudocode
```text
HORNER(a[0..n], x)
  y = 0
  for i = n downto 0
      y = a[i] + x * y
  return y

NAIVE-EVAL(a[0..n], x)               RUNNING-POWER-EVAL(a[0..n], x)
  y = 0                                y = 0; p = 1          # p = x^i
  for i = 0 to n                       for i = 0 to n
      p = 1                                y = y + a[i] * p
      repeat i times: p = p * x            p = p * x
      y = y + a[i] * p                 return y
  return y
```

## Worked example
Evaluate $P(x) = 2x^4 - 3x^3 + 0x^2 + 5x - 7$ at $x = 3$; coefficients from the top: $a_4 = 2, a_3 = -3, a_2 = 0, a_1 = 5, a_0 = -7$.

| step | coefficient | $y \leftarrow a_i + 3y$ |
|---|---|---|
| start | — | 0 |
| $i = 4$ | 2 | $2 + 3\cdot 0 = 2$ |
| $i = 3$ | −3 | $-3 + 3\cdot 2 = 3$ |
| $i = 2$ | 0 | $0 + 3\cdot 3 = 9$ |
| $i = 1$ | 5 | $5 + 3\cdot 9 = 32$ |
| $i = 0$ | −7 | $-7 + 3\cdot 32 = 89$ |

Check directly: $2\cdot 81 - 3\cdot 27 + 5\cdot 3 - 7 = 162 - 81 + 15 - 7 = 89$. ✓

**Bonus — synthetic division.** The intermediate values $2, 3, 9, 32$ are the coefficients of the quotient of $P(x)$ by $(x - 3)$, and the last value is the remainder:
$$2x^4 - 3x^3 + 5x - 7 = (x - 3)(2x^3 + 3x^2 + 9x + 32) + 89.$$
Running Horner again on the quotient at $x = 3$ gives $2\cdot 27 + 3\cdot 9 + 9\cdot 3 + 32 = 140 = P'(3)$ (indeed $P'(x) = 8x^3 - 9x^2 + 5$ gives $216 - 81 + 5 = 140$), because $P'(x_0)$ equals the quotient evaluated at $x_0$.

**Base conversion is Horner's rule.** The hexadecimal string `2C7` means $2\cdot 16^2 + 12\cdot 16 + 7$; Horner gives $2 \to 2\cdot 16 + 12 = 44 \to 44\cdot 16 + 7 = 711$.

## Correctness
The book phrases the invariant with the loop index $i$; here is an equivalent form that is convenient to prove.

**Invariant.** After the iterations for $i = n, n-1, \dots, m$ have run,
$$y = \sum_{k=m}^{n} a_k\, x^{k-m} \qquad (\text{"the top coefficients, read as a polynomial"}).$$

* **Initialization.** Before any iteration the sum is empty and $y = 0$. (After the first iteration, $y = a_n = a_n x^0$.)
* **Maintenance.** If $y = \sum_{k=m}^{n} a_k x^{k-m}$, the next iteration ($i = m-1$) computes
  $a_{m-1} + x\sum_{k=m}^{n} a_k x^{k-m} = a_{m-1} x^0 + \sum_{k=m}^{n} a_k x^{k-(m-1)} = \sum_{k=m-1}^{n} a_k x^{k-(m-1)}$.
* **Termination.** After the iteration for $i = 0$: $y = \sum_{k=0}^{n} a_k x^k = P(x)$. ∎

## Complexity
n multiplications, n additions; O(1) extra space.

| method | multiplications (as implemented, degree $n$) | additions | time |
|---|---|---|---|
| `naive_eval` | $\sum_{i=0}^{n}(i+1) = (n+1)(n+2)/2$ | $n+1$ | $\Theta(n^2)$ |
| `running_power_eval` | $2(n+1)$ | $n+1$ | $\Theta(n)$ |
| `horner` | $n+1$ (starting from $y = 0$; $n$ if you start from $y = a_n$) | $n+1$ | $\Theta(n)$ |

For $n = 4$: 15, 10 and 5 multiplications respectively.

**Optimality** (companion fact): a classical result of Ostrowski and Pan shows that, for a general polynomial whose coefficients are not preprocessed, no algorithm uses fewer than $n$ multiplications and $n$ additions, so Horner's rule is optimal. To evaluate at **many** points, other methods win: $n$ points cost $\Theta(n^2)$ by Horner but $O(n \lg^2 n)$ by [fast multipoint evaluation](#/multipoint_eval_derivatives), and special points (roots of unity) cost $\Theta(n \lg n)$ in total by the [FFT](#/fft_recursive).

**Bit complexity caveat:** with exact integers the intermediate $y$ grows to about $n \lg |x|$ bits, so operations are no longer $O(1)$ (see [RAM model](#/ram_model)). Working modulo $q$ keeps every value below $q$.

## When to use it
Evaluating polynomials and hash functions (polynomial rolling hashes in [Rabin–Karp](#/rabin_karp)), base conversion, and as the sequential baseline for [FFT-based evaluation](#/fft_recursive).

Example of the hash use: the decimal string `2718` modulo 11 is computed as $2 \to (2\cdot 10 + 7) \bmod 11 = 5 \to (5\cdot 10 + 1) \bmod 11 = 7 \to (7\cdot 10 + 8) \bmod 11 = 1$; indeed $2718 = 11\cdot 247 + 1$.

## Exam traps
* Horner processes coefficients from the **highest** degree down. Running the same update from $a_0$ upward evaluates the reversed polynomial $\sum a_k x^{n-k}$.
* The naive method is $\Theta(n^2)$ only if each power is recomputed; keeping a running power is already $\Theta(n)$ — Horner's advantage over it is a factor of 2 in multiplications, not an asymptotic one.
* When asked to prove the invariant, show all three parts and state explicitly that termination gives $y = P(x)$.
* Degree $n$ means $n+1$ coefficients — count operations accordingly.

## Practice problems
1. Evaluate $P(x) = x^3 - 4x^2 + 6$ at $x = -2$ with Horner's rule.
   **Solution.** Coefficients $1, -4, 0, 6$: $y = 1$; $-4 + (-2)(1) = -6$; $0 + (-2)(-6) = 12$; $6 + (-2)(12) = -18$. Check: $-8 - 16 + 6 = -18$.
2. Convert the binary string `1011011` to decimal with Horner's rule.
   **Solution.** $y$: $1 \to 2 \to 5 \to 11 \to 22 \to 45 \to 91$ (each step $y \leftarrow 2y + \text{bit}$). Check: $64 + 16 + 8 + 2 + 1 = 91$.
3. Divide $P(x) = x^3 - 4x^2 + 6$ by $(x - 1)$ using the Horner intermediate values, and give $P(1)$ and $P'(1)$.
   **Solution.** Horner at $x = 1$: $1, -3, -3, 3$. Quotient $x^2 - 3x - 3$, remainder $3 = P(1)$. Quotient at 1: $1 - 3 - 3 = -5 = P'(1)$; check $P'(x) = 3x^2 - 8x$ gives $3 - 8 = -5$.
4. Exactly how many multiplications does `naive_eval` use for degree $n = 10$, and how many does `horner` use?
   **Solution.** $(11)(12)/2 = 66$ versus $11$.
5. Show how Horner's rule updates a rolling hash: if $h = \big(\sum_{k=0}^{m-1} d_k\, 10^{m-1-k}\big) \bmod q$ is the value of a window $d_0 d_1 \dots d_{m-1}$, give the hash of the next window $d_1 \dots d_m$ in $O(1)$ operations.
   **Solution.** Remove the leading digit's contribution, shift, and append: $h' = \big(10\,(h - d_0\cdot 10^{m-1}) + d_m\big) \bmod q$, with $10^{m-1} \bmod q$ precomputed once by repeated multiplication. Each update is a constant number of modular operations; this is the step used by [Rabin–Karp](#/rabin_karp).

## In this implementation
Integer coefficients with wrapping not applied — keep values small. Three evaluators are cross-checked in the tests.
