# Radix Sort

## What it is
Radix sort is the algorithm behind old punched-card sorting machines. It sorts `n` numbers of `d` digits (each digit has up to `k` values) in Θ(d(n + k)) time by sorting on one digit at a time.

It is not a comparison sort: it looks at the digits of the keys, so the Ω(n lg n) [comparison lower bound](#/decision_tree_lower_bound) does not apply. When `d` is a constant and `k = O(n)` it runs in linear time.

## How it works
Sort by the **least significant digit first**, using a **stable** sort ([counting sort](#/counting_sort)) for each pass. Stability guarantees that earlier passes act as tie-breakers for later ones.

```mermaid
flowchart LR
  A["329 457 657 839 436 720 355"] -->|"digit 1 (ones)"| B["720 355 436 457 657 329 839"]
  B -->|"digit 2 (tens)"| C["720 329 436 839 355 457 657"]
  C -->|"digit 3 (hundreds)"| D["329 355 436 457 657 720 839"]
```
For `b`-bit keys split into `r`-bit digits the cost is `Θ((b/r)(n + 2ʳ))`; the best choice is `r ≈ lg n`, giving Θ(bn / lg n) — linear for keys of `O(lg n)` bits, or Θ(n) for keys in `0…n^c`.

```text
RADIX-SORT(A, d)                 // digit 1 is the lowest-order digit
1  for t = 1 to d
2      use a stable sort to sort A on digit t
```

With counting sort as the stable sort, each pass costs Θ(n + k): one pass to count the occurrences of each digit value, a prefix sum over the `k` counters, and one pass to place the keys. A stable sort keeps keys with equal digits in their current order; counting sort achieves this by placing keys from the back of the input into the back of each digit's slot range (or, equivalently, from the front into the front, as the implementation here does).

## Worked example
Sort `503 087 512 061 908 170 897 275` (three decimal digits, `k = 10`).

```text
input            503 087 512 061 908 170 897 275
pass 1 (ones)    170 061 512 503 275 087 897 908
pass 2 (tens)    503 908 512 061 170 275 087 897
pass 3 (hundreds) 061 087 170 275 503 512 897 908
```

Look at pass 2: `503` and `908` both have tens digit 0, and they stay in the order pass 1 left them (`503` before `908` because 3 < 8). Pass 3 then sees `503` and `512` with the same hundreds digit and keeps them in the order fixed by pass 2. Each pass costs `n + k = 8 + 10 = 18` basic steps, so 54 in all.

**Why stability matters.** Suppose pass 3 were unstable and output `512` before `503` (both have hundreds digit 5). The result would be wrong even though every pass "sorted by its digit". Stability is the only thing that carries information from earlier passes forward.

**Why least significant first.** Sorting by the most significant digit first and then by lower digits with a plain stable sort ruins the high-order order already established. MSD-first only works if each bucket is then sorted separately (recursively), which needs extra bookkeeping; see [variable-length sorting](#/variable_length_sort).

## Correctness
**Claim.** After pass `t`, the keys are sorted by the number formed by their low-order `t` digits.

* *Base* (`t = 1`): pass 1 sorts by digit 1.
* *Step:* consider two keys `a`, `b` after pass `t`. If their digit `t` differs, pass `t` put them in the order of that digit, which decides the order of their low `t` digits. If digit `t` is equal, the stable pass `t` left them in the order they had after pass `t − 1`, which by induction is the order of their low `t − 1` digits, and that decides the order of the low `t` digits.

After pass `d` the keys are sorted by all `d` digits, i.e. sorted.

## Complexity
Θ(d(n + k)) time, Θ(n + k) extra space.

**Choosing the digit size.** Take `n` keys of `b` bits and cut each into digits of `r` bits, so `d = ⌈b/r⌉` and `k = 2ʳ`. The time is $\Theta\big(\frac{b}{r}(n + 2^r)\big)$.

* If $b < \lfloor \lg n \rfloor$, take `r = b`: one pass, $\Theta(n + 2^b) = \Theta(n)$.
* If $b \ge \lfloor \lg n \rfloor$, take $r = \lfloor \lg n \rfloor$: then $2^r \le n$ and the time is $\Theta(\frac{b}{\lg n}\cdot n)$. A larger `r` makes $2^r$ grow faster than `r`, so $\frac{b}{r}2^r$ dominates; a smaller `r` raises $\frac{b}{r}$ while `n` still dominates. Either way the time does not improve.

Consequence: `n` integers in the range `0 … n^c − 1` (so `b = c lg n` bits) sort in Θ(cn) = Θ(n) time with `c` passes in base `n`.

**Space.** Counting sort is not in place: each pass needs an output array of `n` and `k` counters. Radix sort is therefore Θ(n + k) extra space, unlike in-place quicksort.

## When to use it
Fixed-width integer keys, IP addresses, dates, fixed-length strings, suffix-array construction. Not suited to variable-length keys without padding.

In practice, comparison sorts often win for moderate `n` because each radix pass streams through memory and touches the `k` counters randomly, which is cache-unfriendly when `k` is large; radix sort shines for large `n` with short fixed-width keys.

## In this implementation
`radix_sort(a, base)` supports any base ≥ 2 (tests use 2, 10, 16, 256 and 1000); `radix_sort_strings` pads with zero bytes and reuses the stable counting sort.

In the Python version the number of passes is not fixed in advance: it keeps doing passes while the largest key still has a nonzero digit at the current position. Each pass is a counting sort with `base + 1` counters, filled front to front.

## Exam traps
* The per-digit sort **must be stable**; quicksort or heapsort per digit gives wrong answers.
* The order is **least significant digit first**.
* Θ(d(n + k)) is linear only when `d` is constant and `k = O(n)`. Radix-sorting `n` numbers up to $2^n$ in base 2 takes Θ(n²).
* "Radix sort beats the Ω(n lg n) bound" is true only because it is not a comparison sort and because it assumes keys with a bounded number of digits.
* For `b`-bit keys the best digit width is about `lg n`, not "as large as possible" and not 1 bit.

## Practice problems
**1.** Radix-sort the hexadecimal keys `3A 1F 3B 0C 1A` (two hex digits). Show both passes.

**Solution.** Pass 1 (low digit, stable): `3A 1A 3B 0C 1F` (A, A, B, C, F; `3A` stays ahead of `1A`). Pass 2 (high digit): `0C 1A 1F 3A 3B` (digit 0, then the 1s in pass-1 order `1A 1F`, then the 3s in order `3A 3B`). Check in decimal: 12, 26, 31, 58, 59.

**2.** Show how to sort `n` integers in the range `0` to `n³ − 1` in O(n) time.

**Solution.** Write each key in base `n`: three digits, each in `0 … n − 1`, since `n³ − 1 = (n−1)n² + (n−1)n + (n−1)`. Radix sort with counting sort per digit costs `3·Θ(n + n) = Θ(n)`.

**3.** You must sort `n = 2²⁰` keys of `b = 64` bits. Compare digit widths `r = 8`, `r = 16` and `r = 20`, counting `(b/r)(n + 2ʳ)` steps.

**Solution.** `r = 8`: 8 passes × (1 048 576 + 256) ≈ 8.39 million. `r = 16`: 4 passes × (1 048 576 + 65 536) ≈ 4.46 million. `r = 20`: ⌈64/20⌉ = 4 passes × (1 048 576 + 1 048 576) ≈ 8.39 million. The best of the three is `r = 16`, near `lg n = 20` but below it because ⌈64/r⌉ only drops at `r = 16`, 22, 32, …

**4.** Give a two-element example showing that radix sort fails if each pass uses an unstable sort.

**Solution.** Keys `15` and `12` in base 10. Pass 1 on the ones digit gives `12 15`; in pass 2 both have tens digit 1, and an unstable sort may output `15 12`, which is wrong. Stability forces `12 15`.

**5.** Is radix sort with counting sort in place? Is it stable?

**Solution.** It is not in place: counting sort writes into a separate output array of size `n` and uses `k` counters, Θ(n + k) extra space. It is stable, because every pass is stable, so keys that are equal in all digits keep their input order.
