# Binary Reflected Gray Code

## What it is
An **$n$-bit binary reflected Gray code** orders all $2^n$ binary words so that consecutive codewords (as well as the last and first) differ in **exact Hamming distance 1**. Unlike a standard [binary counter](#/binary_counter), where increments can flip $\Theta(n)$ bits at powers of two, each transition in a Gray code flips only a single bit.

**Definitions.** The *Hamming distance* of two words is the number of positions in which they differ. An $n$-bit *Gray code* is a sequence $g_0, g_1, \dots, g_{2^n-1}$ containing every $n$-bit word exactly once such that $g_i$ and $g_{i+1}$ differ in one bit; it is *cyclic* if $g_{2^n-1}$ and $g_0$ also differ in one bit. Geometrically, a cyclic Gray code is a Hamiltonian cycle on the $n$-dimensional hypercube. The *binary reflected* code is the particular one built below.

## How it works
* **Recursive reflection (`gray_recursive`)**: Start with `[0]` for $n=0$. For $n \ge 1$, list the $(n-1)$-bit Gray code prefixed with `0`, followed by its **reverse** prefixed with `1`. Only the middle seam toggles the MSB while every other step inherits the single-bit flip of $n-1$.
* **Closed-form encoding & decoding (`gray_encode`, `gray_decode`)**: Word $i$ maps directly to $G(i) = i \oplus \lfloor i / 2 \rfloor$. Decoding recovers $i$ via prefix XOR across right-shifted bit slices.
* **Single-bit transition schedule (`gray_transition_positions`)**: Transition $i \to i+1$ flips bit index $\operatorname{tz}(i+1)$ (the lowest `0` bit of $i$, or trailing zeros of $i+1$). Computing the index by scanning from LSB takes $\operatorname{tz}(i+1)+1$ probes, summing across $0 \le i < 2^n - 1$ to at most $2 \cdot 2^n$ operations — i.e., $O(1)$ amortized work per step.

```mermaid
flowchart LR
  G2["n-1 Gray code"] --> P0["Prefix 0 + G_{n-1}"]
  G2 --> P1["Prefix 1 + rev(G_{n-1})"]
  P0 --> Full["Concatenate: cyclic 1-bit Gray code"]
  P1 --> Full
```

### Pseudocode
```text
REFLECTED-GRAY(n)                          // list of 2^n words
  if n == 0: return [0]
  L = REFLECTED-GRAY(n-1)
  return L  ++  [2^(n-1) + w for w in REVERSE(L)]

GRAY-ENCODE(i):  return i XOR (i >> 1)

GRAY-DECODE(g)                             // i_k = g_k XOR g_{k+1} XOR … (prefix from the top)
  i = g;  s = 1
  while s < word length:  i = i XOR (i >> s);  s = 2s
  return i

GRAY-WALK(n)                               // visit all words, one bit flip per step
  w = 0;  visit w
  for i = 0 to 2^n - 2
      t = number of trailing zeros of (i+1)
      w = w XOR 2^t;  visit w              // w = G(i+1)
```

## Correctness
**The reflection gives a cyclic Gray code (induction on $n$).** For $n = 1$ the list is 0, 1. Assume $L = R_{n-1}$ is a cyclic Gray code. Inside the first half (prefix 0) consecutive words differ in one bit because $L$ does; inside the second half (prefix 1, reversed) likewise, because reversing a list keeps neighbours as neighbours. At the seam, the last word of the first half is $0\,\ell_{last}$ and the first word of the second half is $1\,\ell_{last}$: only the top bit differs. Wrapping around, the last word $1\,\ell_0$ and the first word $0\,\ell_0$ also differ only in the top bit. Every $n$-bit word appears exactly once (once with each prefix).

**Closed form $G(i) = i \oplus (i \gg 1)$.** By induction: for $i < 2^{n-1}$ the top bit of $i$ is 0 and $R_n[i] = R_{n-1}[i]$. For $i \ge 2^{n-1}$, $R_n[i] = 2^{n-1} + R_{n-1}[j]$ with $j = 2^n - 1 - i$, which is $i$ with all $n$ bits complemented. Complementing both $i$ and $i \gg 1$ in their low $n-1$ bits leaves their XOR unchanged, so the low $n-1$ bits of $G(j)$ and $G(i)$ agree; the top bit of $G(i)$ is $1 \oplus 0 = 1$, matching the added $2^{n-1}$.

**Which bit flips.** Let $t = \operatorname{tz}(i+1)$. Then $i \oplus (i+1) = 2^{t+1} - 1$ (the low $t+1$ bits), and $(i \gg 1) \oplus ((i+1) \gg 1) = 2^t - 1$. Hence $G(i) \oplus G(i+1) = (2^{t+1} - 1) \oplus (2^t - 1) = 2^t$: exactly bit $t$ flips.

**Decoding.** From $g_k = i_k \oplus i_{k+1}$ we get $i_k = g_k \oplus g_{k+1} \oplus \dots \oplus g_{n-1}$ (XOR of all bits from position $k$ up). The doubling shifts compute all these prefix XORs in $O(\lg w)$ word operations for $w$-bit words.

**Amortized cost of the walk.** Finding $t$ by scanning from bit 0 costs $t + 1$ probes. Over all steps $x = i+1 = 1..2^n-1$ the total is $\sum_x (\operatorname{tz}(x) + 1) = (2^n - 1) + (2^n - 1 - n) = 2^{n+1} - 2 - n < 2 \cdot 2^n$: half of the numbers have $\operatorname{tz} = 0$, a quarter have 1, and so on — the same aggregate count as the [binary counter](#/binary_counter).

## Worked example
$n = 3$, built by reflection from the 2-bit code 00, 01, 11, 10:

| i | binary i | i >> 1 | G(i) = i ⊕ (i>>1) | bit flipped to reach it |
|---|---|---|---|---|
| 0 | 000 | 000 | 000 | – |
| 1 | 001 | 000 | 001 | 0 |
| 2 | 010 | 001 | 011 | 1 |
| 3 | 011 | 001 | 010 | 0 |
| 4 | 100 | 010 | 110 | 2 |
| 5 | 101 | 010 | 111 | 0 |
| 6 | 110 | 011 | 101 | 1 |
| 7 | 111 | 011 | 100 | 0 |

The flip column is the "ruler sequence" 0, 1, 0, 2, 0, 1, 0 = $\operatorname{tz}(1), \dots, \operatorname{tz}(7)$; probes $1+2+1+3+1+2+1 = 11 = 2^4 - 2 - 3$. The last word 100 and the first 000 differ in one bit, so the code is cyclic.

Encode/decode check: $G(13) = 1101 \oplus 0110 = 1011 = 11$; decoding 1011 gives $i_3 = 1$, $i_2 = 1 \oplus 0 = 1$, $i_1 = 1 \oplus 1 = 0$, $i_0 = 0 \oplus 1 = 1$, i.e. $1101 = 13$.

## Complexity
* **Closed-form encode/decode**: $O(1)$ word-level bit operations ($O(\lg w)$ shifts for $w$-bit words).
* **Full $2^n$ traversal**: $\Theta(2^n)$ total bit probes and single-bit updates — $O(1)$ amortized per codeword.

The recursive construction produces $2^n$ words of $n$ bits, Θ(2ⁿ) words of output (Θ(n 2ⁿ) bits). The worst single step of the walk probes $n$ bits (the middle seam).

## When to use it
For rotary encoders, Karnaugh map minimization, error-resilient state counters, and amortized subset/gray-order combinatorial generation where each adjacent subset adds or removes a single element.

Subset enumeration: reading bit $k$ as "element $k$ is in the set", the walk lists all $2^n$ subsets, each obtained from the previous one by adding or removing a single element — useful when a subset's value can be updated in $O(1)$ instead of recomputed (e.g. brute-force [subset sum](#/subset_sum_np)).

## In this implementation
`gray_recursive`, `gray_encode`, `gray_decode`, and `gray_transition_positions` verify equivalence across $n = 0..10$, cyclic Hamming distance $1$, and the exact $\le 2 \cdot 2^n$ amortized inspection bound up to $n = 12$.

`gray_transition_positions(n)` returns the list of flipped bit indices and the total probe count (computing the index with `x & -x`, but charging `tz + 1` probes as a scan would); `gray_decode` loops over doubling shifts up to at least 64 bits.

## Exam traps
* $G(i) = i \oplus (i \gg 1)$, not $i \oplus (i \ll 1)$, and the inverse is **not** the same formula: decoding needs the prefix XOR.
* The second half is the **reversed** list with a 1 prefixed; prefixing without reversing breaks the one-bit property at the seam (e.g. 01 → 10).
* "One bit per step" is a worst-case statement about the codewords; the $O(1)$ *amortized* statement is about the work to find which bit to flip.
* The bit flipped at step $i \to i+1$ is the number of trailing zeros of $i+1$ (equivalently trailing ones of $i$), not of $i$.

## Practice problems
1. Write the 4-bit reflected Gray code and check the wrap-around.
   **Solution.** 0000, 0001, 0011, 0010, 0110, 0111, 0101, 0100, 1100, 1101, 1111, 1110, 1010, 1011, 1001, 1000. Last (1000) and first (0000) differ only in the top bit.
2. Compute $G(100)$.
   **Solution.** $100 = 1100100_2$, $100 \gg 1 = 0110010_2$, XOR $= 1010110_2 = 86$.
3. At which position does the word 1100 appear in the 4-bit code?
   **Solution.** Decode: $i_3 = 1$, $i_2 = 1 \oplus 1 = 0$, $i_1 = 0 \oplus 0 = 0$, $i_0 = 0$, so $i = 1000_2 = 8$; indeed the 9th entry (index 8) above is 1100.
4. How many bit probes does GRAY-WALK make for $n = 4$, and which bit flips at step $11 \to 12$?
   **Solution.** $2^5 - 2 - 4 = 26$ probes. $12 = 1100_2$ has two trailing zeros, so bit 2 flips: $G(11) = 1110$, $G(12) = 1010$.
5. Explain why any cyclic $n$-bit Gray code alternates between words with an even and an odd number of 1s, and deduce how many words of each kind it visits.
   **Solution.** Each step flips one bit, so the parity of the number of 1s alternates along the cycle. A cycle of even length $2^n$ that alternates parities visits exactly $2^{n-1}$ words of each parity — consistent with the fact that exactly half of all $n$-bit words have even weight.
