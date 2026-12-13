# Iterative FFT (Bit-Reversal Butterflies)

## What it is
The [recursive FFT](#/fft_recursive) allocates new arrays at each level. Unrolling the recursion shows the data flow is a regular network of **butterfly operations**, so the transform can be done **in place** with three nested loops. Section 30.3 (1st–3rd editions; removed from the 4th) presents the iterative form because it maps directly onto hardware: a fixed pipeline of `lg n` stages — the same observation that motivates FPGA FFT cores.

Problem statement: the same as the recursive FFT. Given $a = (a_0, \dots, a_{n-1})$ with $n = 2^m$, compute $y_k = \sum_j a_j \omega_n^{kj}$ for $k = 0, \dots, n-1$, where $\omega_n = e^{2\pi i/n}$ — but bottom-up, in one array, without recursion.

**Bit reversal.** For $0 \le k < n$ write $k$ with exactly $m = \lg n$ bits, $k = (b_{m-1} \dots b_1 b_0)_2$. Then $\mathrm{rev}_m(k) = (b_0 b_1 \dots b_{m-1})_2$. For $n = 8$: $\mathrm{rev}(1) = \mathrm{rev}(001) = 100 = 4$, $\mathrm{rev}(3) = \mathrm{rev}(011) = 110 = 6$, and the whole permutation is $(0, 4, 2, 6, 1, 5, 3, 7)$. It is an involution: $\mathrm{rev}(\mathrm{rev}(k)) = k$.

## How it works
1. **BIT-REVERSE-COPY**: the leaf order of the recursion tree is the *bit-reversal permutation* (`rev(k)` reverses the `lg n` bits of `k`), so copy `a[k]` to `A[rev(k)]`.
2. For pass `s = 1 … lg n`, combine adjacent FFTs of size `m/2` (with `m = 2ˢ`) into FFTs of size `m`: for each block start `k` and offset `j < m/2` apply the butterfly
   `t = ωₘʲ · A[k+j+m/2];  u = A[k+j];  A[k+j] = u + t;  A[k+j+m/2] = u − t`.

```mermaid
flowchart LR
  subgraph "n = 8, after bit reversal"
    a0["a0"] & a4["a4"] & a2["a2"] & a6["a6"] & a1["a1"] & a5["a5"] & a3["a3"] & a7["a7"]
  end
  a0 & a4 --> s1["pass 1 (size 2)"]
  a2 & a6 --> s1
  a1 & a5 --> s1
  a3 & a7 --> s1
  s1 --> s2["pass 2 (size 4)"] --> s3["pass 3 (size 8) → y"]
```

**Why the leaves are in bit-reversed order.** The recursive FFT first separates indices by their lowest bit $b_0$ (evens go left, odds go right), then, inside each half, by $b_1$, and so on. So the path from the root to the leaf holding $a_k$ reads $b_0, b_1, \dots, b_{m-1}$ (0 = left, 1 = right), and the leaf's left-to-right position is the number $(b_0 b_1 \dots b_{m-1})_2 = \mathrm{rev}(k)$. Placing $a_k$ at position $\mathrm{rev}(k)$ therefore lays out the leaves exactly as the recursion would, and each pass then performs one level of combining, from the bottom up.

### Pseudocode

```text
ITERATIVE-FFT(a)                           // n = len(a) is a power of 2
  n = len(a);  m = lg n
  for k = 0 to n-1: A[rev_m(k)] = a[k]     // BIT-REVERSE-COPY
  for s = 1 to m:                          // pass s builds DFTs of size 2^s
      len = 2^s
      w_len = exp(2*pi*i / len)
      for k = 0 to n-1 step len:           // each block
          w = 1
          for j = 0 to len/2 - 1:          // each butterfly in the block
              t = w * A[k + j + len/2]
              u = A[k + j]
              A[k + j]         = u + t
              A[k + j + len/2] = u - t
              w = w * w_len
  return A
```

For the inverse, use `exp(-2*pi*i / len)` and divide the result by $n$.

## Worked example
Same input as on the [recursive page](#/fft_recursive): $a = (3, 1, 0, 2)$, $n = 4$, so the answer must be $(6, 3-i, 0, 3+i)$.

```text
rev_2: 0->0, 1->2, 2->1, 3->3      A = (a0, a2, a1, a3) = (3, 0, 1, 2)

pass s=1 (len 2, w_2 = -1; only w = 1 is used)
  block k=0: t = 1*A[1] = 0   A[0] = 3+0 = 3    A[1] = 3-0 = 3
  block k=2: t = 1*A[3] = 2   A[2] = 1+2 = 3    A[3] = 1-2 = -1
  A = (3, 3, 3, -1)            // = DFT2(a0,a2) followed by DFT2(a1,a3)

pass s=2 (len 4, w_4 = i)
  j=0, w=1: t = 1*A[2] = 3     u = 3   A[0] = 6      A[2] = 0
  j=1, w=i: t = i*A[3] = -i    u = 3   A[1] = 3 - i  A[3] = 3 + i
  A = (6, 3-i, 0, 3+i)  ✓
```

Every pass touches each element once, the two halves of every butterfly are read before either is written, and no extra array is needed.

## Correctness
**Loop invariant.** At the start of pass $s$ (block length $len = 2^s$), every block $A[k .. k + len/2 - 1]$ (with $k$ a multiple of $len/2$) holds the DFT of size $len/2$ of the subsequence
$$\big(a_r,\; a_{r + n/(len/2)},\; a_{r + 2n/(len/2)},\; \dots\big), \qquad r = \mathrm{rev}_m(k),$$
i.e. the coefficients whose indices are congruent to $r$ modulo $2n/len$.

- **Initialization** ($s = 1$, blocks of length 1): $A[k] = a_{\mathrm{rev}(k)}$, and the DFT of one number is itself.
- **Maintenance.** A block of length $len$ starting at $k$ consists of two half-blocks starting at $k$ and $k + len/2$. Since $k$ is a multiple of $len$, $\mathrm{rev}(k + len/2) = \mathrm{rev}(k) + n/len$, so the right half-block holds the DFT of the "odd" subsequence of the indices $\equiv \mathrm{rev}(k) \pmod{n/len}$ and the left half holds the "even" one. The butterflies with $w = \omega_{len}^j$ are exactly the combine step of the recursive FFT, so afterwards the block holds the size-$len$ DFT, which is the invariant for pass $s+1$.
- **Termination.** After pass $m$ the single block of length $n$ holds the DFT of the subsequence with $r = \mathrm{rev}(0) = 0$ and stride 1, i.e. of all of $a$.

(The invariant was checked by script for $n = 16$ on random input.)

## Complexity
Θ(n lg n) time with `(n/2)·lg n` butterflies; Θ(1) auxiliary space beyond the permutation.

- **Butterfly count.** Each pass does $n/len$ blocks of $len/2$ butterflies, i.e. $n/2$ butterflies; there are $\lg n$ passes. For $n = 8$: $3 \cdot 4 = 12$ butterflies.
- **Bit reversal.** Computing each $\mathrm{rev}(k)$ bit by bit costs $\Theta(\lg n)$, so $\Theta(n \lg n)$ in total, which does not change the bound. A reversed binary counter (see [bit-reversal counter](#/bit_reversal_counter)) or the in-place swap loop used by many libraries produces the permutation in $\Theta(n)$ amortized time.
- **Space.** Besides the output array, $\Theta(1)$ extra words. If the input may be overwritten, the permutation can itself be done in place by swapping $A[k]$ and $A[\mathrm{rev}(k)]$ whenever $k < \mathrm{rev}(k)$.
- **Parallel view.** All $n/2$ butterflies of a pass are independent, so as a circuit the FFT has depth $\Theta(\lg n)$ and $\Theta(n \lg n)$ butterfly elements; with $p$ processors a pass takes $\Theta(n/p)$ time.

## When to use it
The standard formulation in numerical libraries, DSP chips and RTL: each stage is a bank of independent butterflies (parallel), the twiddle factors `ωₘʲ` can be stored in a ROM, and the bit-reversal can be absorbed into addressing.

Choose it over the recursive version whenever speed or memory matters; the [NTT](#/number_theoretic_transform) uses exactly the same loop structure with modular arithmetic.

**Variants (companion material).** The loop above is *decimation in time* (permute the input, natural-order output). Running the butterflies in the opposite order with the twiddle applied after the subtraction (*decimation in frequency*) takes natural-order input and produces bit-reversed output; convolution codes often pair a DIF forward transform with a DIT inverse so that no permutation is ever performed.

## In this implementation
`rev` reverses bits with `usize::reverse_bits`; the output matches the recursive implementation for all sizes up to 512 and inverts correctly.

The Python mirror computes `rev` with a shift loop over the low `lg n` bits, builds the permuted copy, and runs the three nested loops above with the twiddle updated by repeated multiplication; `invert=True` flips the sign of the angle and scales by $1/n$. The demo prints the $n = 8$ permutation `[0, 4, 2, 6, 1, 5, 3, 7]` and checks agreement with a recursive FFT.

## Exam traps
- Applying $\mathrm{rev}$ with the wrong number of bits: $\mathrm{rev}$ depends on $\lg n$. For $n = 16$, $\mathrm{rev}(1) = 8$, not 1 or 4.
- Writing $A[k+j]$ before reading it for the second output; keep $u$ and $t$ in temporaries.
- Using $\omega_n$ in every pass: pass $s$ needs $\omega_{2^s}$.
- Saying the bit-reversal step makes the algorithm $\Theta(n \lg n)$ "only because of" the permutation: the butterflies alone already cost $\Theta(n \lg n)$.

## Practice problems
1. Write the bit-reversal permutation for $n = 16$ and give $\mathrm{rev}(3)$ and $\mathrm{rev}(10)$.
   **Solution.** $(0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15)$. $\mathrm{rev}(0011) = 1100 = 12$; $\mathrm{rev}(1010) = 0101 = 5$.
2. Run the iterative FFT on $a = (1, 2, 3, 4)$ and confirm $A(i) = -2 - 2i$.
   **Solution.** Permuted: $(1, 3, 2, 4)$. Pass 1: $(1+3, 1-3, 2+4, 2-4) = (4, -2, 6, -2)$. Pass 2: $j = 0$: $t = 6$, outputs $10$ and $-2$; $j = 1$: $t = i \cdot (-2) = -2i$, outputs $-2 - 2i$ and $-2 + 2i$. Result $(10, -2-2i, -2, -2+2i)$, so $A(i) = -2-2i$ ✓.
3. After pass 2 of an $n = 8$ transform, which coefficients does the block $A[4..7]$ depend on, and what does it hold?
   **Solution.** $\mathrm{rev}_3(4) = 1$ and the stride is $8/4 = 2$, so it holds $\mathrm{DFT}_4(a_1, a_3, a_5, a_7)$, the DFT of the odd-indexed coefficients.
4. Explain why the in-place permutation loop "swap $A[k]$ and $A[\mathrm{rev}(k)]$ if $k < \mathrm{rev}(k)$" is correct.
   **Solution.** $\mathrm{rev}$ is an involution, so the permutation is a product of disjoint transpositions $(k, \mathrm{rev}(k))$ and fixed points. The condition $k < \mathrm{rev}(k)$ performs each transposition exactly once and leaves fixed points alone.
