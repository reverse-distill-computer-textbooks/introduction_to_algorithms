# Bit-Reversed Binary Counter

## What it is
The **iterative FFT** ([FFT, iterative](#/fft_iterative)) starts by permuting its input into **bit-reversed** order: element `k` goes to position `rev(k)`, the number whose binary representation is `k`'s read backwards. Problem 17-1 asks for a counter that steps through the bit-reversal permutation directly, in `O(1)` amortised time per step, so that the permutation of `n = 2^k` elements costs `Θ(n)`.

**Definition.** For a $k$-bit number $x = \sum_{i=0}^{k-1} x_i 2^i$, $\mathrm{rev}_k(x) = \sum_{i=0}^{k-1} x_{k-1-i}\, 2^i$. Example with $k = 4$: $x = 3 = 0011_2$, $\mathrm{rev}_4(3) = 1100_2 = 12$. Note that $\mathrm{rev}_k$ depends on $k$ ($\mathrm{rev}_3(3) = 110_2 = 6$) and is an **involution**: $\mathrm{rev}_k(\mathrm{rev}_k(x)) = x$. The *bit-reversal permutation* of an array $a[0..n-1]$, $n = 2^k$, moves $a[x]$ to position $\mathrm{rev}_k(x)$.

## How it works
Store the counter as an array `A[0..k)` with `A[i]` of weight `2^i`. The ordinary `INCREMENT` ([binary counter](#/binary_counter)) scans from the *least* significant bit upwards, clearing 1s and setting the first 0. **BIT-REVERSED-INCREMENT** is its mirror image: it scans from the **most significant** position downward — clear the run of leading 1s, set the first 0:

```
BIT-REVERSED-INCREMENT(A):
  i = k−1
  while i ≥ 0 and A[i] = 1: A[i] = 0; i = i − 1
  if i ≥ 0: A[i] = 1
```
Starting at 0 the successive values are `0, 2^{k−1}, 2^{k−2}, 2^{k−2}+2^{k−1}, …` — exactly `rev_k(0), rev_k(1), rev_k(2), …` (for `k = 3`: `0, 4, 2, 6, 1, 5, 3, 7`). The [amortised analysis](#/binary_counter) of the ordinary counter carries over unchanged (the potential is the number of 1-bits): total cost over `n` increments is `O(n)`.

```mermaid
flowchart LR
  a["000"] --> b["100"] --> c["010"] --> d["110"] --> e["001"] --> f["101"] --> g["011"] --> h["111"]
```

### Using it to permute
```text
BIT-REVERSE-PERMUTE(a, k)            // n = 2^k, output array B
  A[0..k-1] = 0                       // reversed counter, holds rev_k(x)
  for x = 0 to n-1
      B[value(A)] = a[x]              // value(A) = rev_k(x)
      BIT-REVERSED-INCREMENT(A)
  return B
```
`value(A)` must not be recomputed from scratch each time (that costs $k$); in practice keep the integer $r = \mathrm{rev}_k(x)$ alongside $A$ and update it by the same flips (clearing bit $i$ subtracts $2^i$, setting it adds $2^i$). An in-place version swaps $a[x]$ and $a[\mathrm{rev}_k(x)]$ whenever $x < \mathrm{rev}_k(x)$; because rev is an involution, each pair is swapped exactly once.

## Correctness
**Invariant.** After $x$ increments, $A$ holds $\mathrm{rev}_k(x)$, i.e. $A[k-1-i] = x_i$ for every $i$.

*Initialization:* $x = 0$ and $A$ is all zeros.

*Maintenance:* adding 1 to $x$ clears the trailing 1-bits $x_0, x_1, \dots, x_{t-1}$ and sets $x_t$ (the lowest 0). Under the mirror map, bit $x_i$ lives in $A[k-1-i]$, so this is: clear $A[k-1], A[k-2], \dots, A[k-t]$ (the run of 1s at the top of $A$) and set $A[k-1-t]$ — exactly what the loop does. If all $k$ bits were 1 the loop clears everything, matching the wrap $x = 2^k - 1 \to 0$.

*Termination:* after $x$ steps the counter has produced $\mathrm{rev}_k(0), \dots, \mathrm{rev}_k(x)$ in order.

**Cost.** Each reversed increment flips exactly the same number of bits as the ordinary increment from $x$ to $x+1$ (it is the same operation viewed in a mirror). So the potential argument ($\Phi$ = number of 1s, amortized cost ≤ 2) and the aggregate count carry over word for word: $n - 1$ increments from zero cost exactly $2(n-1) - s(n-1)$ flips, which for $n = 2^k$ is $2(n-1) - k < 2n$.

## Worked example
$k = 3$; strings are written most-significant bit first, so the reversed counter scans from the **left**:

| step | before | after | flips | value after = rev₃(x) |
|---|---|---|---|---|
| 1 | 000 | 100 | 1 | 4 = rev(1) |
| 2 | 100 | 010 | 2 | 2 = rev(2) |
| 3 | 010 | 110 | 1 | 6 = rev(3) |
| 4 | 110 | 001 | 3 | 1 = rev(4) |
| 5 | 001 | 101 | 1 | 5 = rev(5) |
| 6 | 101 | 011 | 2 | 3 = rev(6) |
| 7 | 011 | 111 | 1 | 7 = rev(7) |

Total 11 flips $= 2\cdot 7 - 3$, the same as an ordinary counter going from 0 to 7 ($7 + 3 + 1 = 11$). Applying the permutation to $a = [a_0, \dots, a_7]$ gives $B = [a_0, a_4, a_2, a_6, a_1, a_5, a_3, a_7]$ — the leaf order of the FFT recursion tree (evens before odds, recursively).

## Complexity
`O(1)` amortised per increment, `Θ(n)` for the whole permutation (versus `Θ(n lg n)` if `rev(k)` is recomputed bit by bit for each `k`).

Worst case for a single increment is $k$ flips (e.g. $110 \to 001$ needs 3 when $k=3$). Space: $k$ bits plus the output array.

## When to use it
Preparing in-place FFTs and number-theoretic transforms, and any divide-and-conquer iteration that visits leaves in bit-reversed order.

A common alternative on word-RAM machines (companion material) fills a table with the recurrence $\mathrm{rev}_k(x) = \lfloor \mathrm{rev}_k(\lfloor x/2 \rfloor)/2 \rfloor + (x \bmod 2)\,2^{k-1}$, also Θ(n) word operations; see [NTT](#/number_theoretic_transform) and [recursive FFT](#/fft_recursive) for where the order comes from.

## In this implementation
`bit_reversal_permutation(k)` is verified against the `rev` function of the FFT module for `k = 1…10`, and the flip count is checked to stay below `2n`.

(The Rust test imports `rev` from `fft_iterative`; the Python mirror checks against its own local `_rev`.) `BitReversedCounter.increment` counts every flip in `flips`, and `value()` rebuilds the integer from the bits for output.

## Exam traps
* $\mathrm{rev}_k$ depends on $k$: reversing 3 bits and 4 bits give different answers. Always pad to exactly $k$ bits.
* The reversed counter scans from the most significant bit; when bit strings are written MSB-first that is the *left* end — don't scan from the right out of habit.
* "Θ(n) for the permutation" counts bit flips; recomputing rev from scratch for each index is Θ(k) each, Θ(n lg n) total.
* The amortized bound is for increments starting at zero; a single increment can still cost $k$.

## Practice problems
1. List the bit-reversal permutation for $k = 4$.
   **Solution.** $0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15$ (e.g. $x = 6 = 0110_2 \mapsto 0110_2$ reversed $= 0110_2 = 6$; $x = 1 \mapsto 1000_2 = 8$).
2. Exactly how many bit flips does generating the full $k=4$ permutation (15 increments) take?
   **Solution.** $2\cdot 15 - s(15) = 30 - 4 = 26$, less than $2n = 32$.
3. For the in-place version with $k = 4$, which pairs are swapped and how many fixed points are there?
   **Solution.** Swap when $x < \mathrm{rev}(x)$: (1,8), (2,4), (3,12), (5,10), (7,14), (11,13) — 6 swaps. The other 4 indices (0, 6, 9, 15) are palindromes in 4 bits and stay put: $6 \cdot 2 + 4 = 16$.
4. Why does computing $\mathrm{rev}_k(x)$ independently for every $x$ cost Θ(n lg n), and why is that worse than the counter?
   **Solution.** Each reversal examines all $k = \lg n$ bits, so $n$ reversals cost $n \lg n$. The counter reuses the previous value and changes only the bits that actually differ, which is 2 per step on average.
5. Show that $\mathrm{rev}_k(x+1)$ differs from $\mathrm{rev}_k(x)$ in exactly $t+1$ bits, where $t$ is the number of trailing 1s of $x$ (for $x < 2^k - 1$).
   **Solution.** $x$ and $x+1$ differ exactly in bits $0..t$ (the $t$ trailing 1s become 0 and bit $t$ becomes 1). Reversal only relabels positions, so the reversed values differ in the same number of positions, $t+1$.
