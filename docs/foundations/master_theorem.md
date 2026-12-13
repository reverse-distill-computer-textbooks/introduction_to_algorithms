# Master Theorem

## What it is
A cookbook for divide-and-conquer recurrences `T(n) = a·T(n/b) + f(n)` with `a ≥ 1`, `b > 1`. You compare the **driving function** `f(n)` with the **watershed function** `n^(log_b a)`, which is the cost of the leaves of the recursion tree.

**Where the recurrence comes from.** An algorithm that splits a problem of size $n$ into $a$ subproblems of size $n/b$, solves them recursively, and spends $f(n)$ on dividing and combining has running time $T(n) = aT(n/b) + f(n)$ (with $T(n) = \Theta(1)$ for small $n$). Here $a$ and $b$ are constants and $f$ is asymptotically positive. Floors and ceilings ($T(\lfloor n/b \rfloor)$, $T(\lceil n/b \rceil)$) do not change the answer, so we ignore them.

## How it works
```mermaid
flowchart TB
  S["compare f(n) with n^(log_b a)"] --> C1["f smaller (polynomially)<br/>→ leaves dominate<br/>T = Θ(n^(log_b a))"]
  S --> C2["f ≈ n^(log_b a)·lg^p n<br/>→ every level costs the same<br/>T = Θ(n^(log_b a)·lg^(p+1) n)"]
  S --> C3["f larger (polynomially)<br/>+ regularity → root dominates<br/>T = Θ(f(n))"]
```
| Case | Condition | Result |
|---|---|---|
| 1 | `f(n) = O(n^(log_b a − ε))` | `Θ(n^(log_b a))` |
| 2 | `f(n) = Θ(n^(log_b a) lg^k n)`, `k ≥ 0` | `Θ(n^(log_b a) lg^(k+1) n)` |
| 3 | `f(n) = Ω(n^(log_b a + ε))` and `a·f(n/b) ≤ c·f(n)` | `Θ(f(n))` |

In cases 1 and 3, $\varepsilon > 0$ is a constant; in case 3 the **regularity condition** must hold for some constant $c < 1$ and all sufficiently large $n$. For a polynomial-type $f(n) = n^d$ with $d > \log_b a$ regularity is automatic: $a(n/b)^d = (a/b^d)\,n^d$ and $a/b^d < 1$.

The theorem itself states Case 2 for `k ≥ 0` (the 1st–3rd editions state only `k = 0`, i.e. `f(n) = Θ(n^(log_b a))`); the extension to all real `k` — one extra log factor for every `k > −1`, `lg lg n` for `k = −1`, and plain `n^(log_b a)` for `k < −1` — is a standard companion result, which this implementation follows. Recurrences that do not fit (gaps between cases, unequal subproblem sizes) need the [Akra–Bazzi method](#/akra_bazzi) or a substitution proof.

### The recipe
```text
1. Read off a, b, f(n).        Check: a ≥ 1, b > 1 constants, one subproblem size.
2. Compute w = log_b a.        Watershed function n^w.
3. Compare f(n) with n^w:
     f = O(n^(w-ε))                 → case 1: T = Θ(n^w)
     f = Θ(n^w · lg^k n), k ≥ 0     → case 2: T = Θ(n^w · lg^(k+1) n)
     f = Ω(n^(w+ε)) and regular     → case 3: T = Θ(f(n))
4. If none applies (e.g. f = n^w / lg n): extended case 2, recursion tree, or substitution.
```

## Why it works (recursion-tree proof sketch)
Take $n$ an exact power of $b$. Level $j$ of the recursion tree has $a^j$ nodes, each costing $f(n/b^j)$; the tree has depth $\log_b n$ and $a^{\log_b n} = n^{\log_b a}$ leaves. So
$$T(n) = \Theta\!\left(n^{\log_b a}\right) + \sum_{j=0}^{\log_b n - 1} a^j f(n/b^j).$$
The three cases describe how the level sums $a^j f(n/b^j)$ behave going down the tree.

* **Case 1 (levels grow geometrically toward the leaves).** If $f(m) \le C m^{\log_b a - \varepsilon}$, then $a^j f(n/b^j) \le C n^{\log_b a - \varepsilon} (b^{\varepsilon})^j$, because $a^j / (b^j)^{\log_b a} = 1$. A geometric series with ratio $b^\varepsilon > 1$ is dominated by its last term: the sum is $O(n^{\log_b a - \varepsilon}\cdot n^{\varepsilon}) = O(n^{\log_b a})$. The leaves win: $T = \Theta(n^{\log_b a})$.
* **Case 2 (all levels about equal).** If $f(m) = \Theta(m^{\log_b a}\lg^k m)$, level $j$ costs $\Theta(n^{\log_b a} \lg^k(n/b^j))$. With $L = \log_b n$ the levels contribute $n^{\log_b a}\sum_{j=0}^{L-1} \Theta((L-j)^k) = n^{\log_b a}\cdot\Theta(L^{k+1})$ for $k > -1$. So $T = \Theta(n^{\log_b a}\lg^{k+1} n)$: "the per-level cost times the number of levels". For $k = -1$ the sum is harmonic, $\Theta(\lg L) = \Theta(\lg\lg n)$; for $k < -1$ it converges and the leaves dominate.
* **Case 3 (levels shrink geometrically).** Regularity iterated gives $a^j f(n/b^j) \le c^j f(n)$, so the sum is at most $f(n)/(1-c) = O(f(n))$; the root alone already costs $f(n)$, so $T = \Theta(f(n))$. The polynomial gap $\varepsilon$ guarantees the leaves ($n^{\log_b a}$) are negligible.

## Worked examples
**Example 1: $T(n) = 5T(n/2) + n^2$.** $a = 5$, $b = 2$, $\log_2 5 \approx 2.32$. $f = n^2 = O(n^{2.32 - 0.3})$: case 1, $T(n) = \Theta(n^{\lg 5}) \approx \Theta(n^{2.32})$. Numeric check with the repo's evaluator: $T(2^{20})/(2^{20})^{\lg 5} \approx 4.95$, a constant.

**Example 2: $T(n) = 4T(n/2) + n^2 \lg n$.** $\log_2 4 = 2$; $f = n^2 \lg^1 n$: case 2 with $k = 1$, so $T(n) = \Theta(n^2 \lg^2 n)$. Check: computing $T(2^e)/(4^e e^2)$ exactly gives 0.560, 0.535, 0.528 for $e = 10, 16, 20$ — converging to a constant ($1/2$).

**Example 3: $T(n) = 2T(n/4) + n^{0.6}$.** $\log_4 2 = 0.5$; $f = n^{0.6} = \Omega(n^{0.5 + 0.1})$. Regularity: $2(n/4)^{0.6} = 2\cdot 4^{-0.6} n^{0.6} \approx 0.871\, n^{0.6}$, so $c = 0.871 < 1$. Case 3: $T(n) = \Theta(n^{0.6})$.

**Example 4: $T(n) = 2T(n/2) + n/\lg n$.** $\log_2 2 = 1$ and $f = n\lg^{-1} n$. It is smaller than $n$ but not *polynomially* smaller (no $\varepsilon$ works since $n^\varepsilon$ beats any power of $\lg n$), so case 1 fails, and case 2 with $k \ge 0$ fails. The recursion tree gives level $j$ cost $n/(\lg n - j)$, i.e. $n(1 + \tfrac12 + \dots + \tfrac1{\lg n}) = n H_{\lg n} = \Theta(n \lg\lg n)$ — the extended case 2 with $k = -1$. Numerically $T(2^e)/(2^e \lg e)$ is 1.18, 1.06, 0.99 for $e = 10, 20, 40$, slowly approaching a constant.

## Complexity
Evaluating the theorem is O(1); the code also provides a numeric evaluator to sanity-check a result.

## When to use it
Analysing merge sort (`2T(n/2)+n → n lg n`), binary search (`T(n/2)+1 → lg n`), Strassen (`7T(n/2)+n² → n^2.81`), the recursive matrix multiply, and most textbook divide-and-conquer algorithms.

| algorithm | recurrence | $\log_b a$ | case | solution |
|---|---|---|---|---|
| [binary search](#/binary_search) | $T(n/2) + \Theta(1)$ | 0 | 2 ($k=0$) | $\Theta(\lg n)$ |
| [merge sort](#/merge_sort), [inversions](#/inversions) | $2T(n/2) + \Theta(n)$ | 1 | 2 | $\Theta(n\lg n)$ |
| [recursive matrix multiply](#/matrix_multiply) | $8T(n/2) + \Theta(n^2)$ | 3 | 1 | $\Theta(n^3)$ |
| [Strassen](#/strassen) | $7T(n/2) + \Theta(n^2)$ | $\lg 7 \approx 2.81$ | 1 | $\Theta(n^{\lg 7})$ |
| [Karatsuba](#/karatsuba) | $3T(n/2) + \Theta(n)$ | $\lg 3 \approx 1.585$ | 1 | $\Theta(n^{\lg 3})$ |
| [max subarray](#/max_subarray) (D&C) | $2T(n/2) + \Theta(n)$ | 1 | 2 | $\Theta(n\lg n)$ |
| halving with linear work | $T(n/2) + \Theta(n)$ | 0 | 3 | $\Theta(n)$ |

**When it does not apply:** $a$ not a constant ($T(n) = nT(n/2) + 1$), $a < 1$, subproblems of different sizes ($T(n/3) + T(2n/3) + n$ → [Akra–Bazzi](#/akra_bazzi)), subtractive recurrences ($T(n) = T(n-1) + n$ → sum directly: $\Theta(n^2)$), and $f$ in a gap between the cases or failing regularity.

## Exam traps
* Compare $f(n)$ with $n^{\log_b a}$, not with $n$ or with $a$. Compute $\log_b a$ carefully: $\log_4 2 = 1/2$, $\log_9 27 = 3/2$, $\log_2 8 = 3$.
* "Polynomially" larger/smaller means by a factor $n^{\varepsilon}$; a $\lg n$ factor is **not** enough for case 1 or 3. $n\lg n$ versus $n$: case 2 with $k = 1$, not case 3.
* Case 3 needs the regularity check — state it, even when it is immediate.
* Case 2 adds **one** log factor to $f$: $f = n^2\lg n$ with watershed $n^2$ gives $n^2\lg^2 n$, not $n^2 \lg n$.
* The answer in case 3 is $\Theta(f(n))$, not $\Theta(n^{\log_b a + \varepsilon})$.
* The base of the logarithm in $\lg^k n$ does not matter; the base $b$ in $\log_b a$ does.

## Practice problems
1. Solve $T(n) = 27T(n/3) + n^2$.
   **Solution.** $\log_3 27 = 3$; $f = n^2 = O(n^{3 - 1})$: case 1, $T(n) = \Theta(n^3)$.
2. Solve $T(n) = 25T(n/5) + n^2$ and $T(n) = 3T(n/9) + \sqrt n$.
   **Solution.** First: $\log_5 25 = 2$, $f = \Theta(n^2)$: case 2 ($k = 0$), $\Theta(n^2 \lg n)$. Second: $\log_9 3 = 1/2$, $f = \Theta(n^{1/2})$: case 2, $\Theta(\sqrt n \lg n)$.
3. Solve $T(n) = 6T(n/3) + n^2$, checking regularity.
   **Solution.** $\log_3 6 \approx 1.63 < 2$, so $f = \Omega(n^{1.63 + 0.3})$. Regularity: $6(n/3)^2 = \tfrac{6}{9}n^2 = \tfrac23 n^2$, $c = 2/3 < 1$. Case 3: $\Theta(n^2)$.
4. An algorithm splits its input into 8 parts of size $n/2$ and combines in $\Theta(n^3)$ time. A colleague claims case 3. Correct the claim and solve.
   **Solution.** $\log_2 8 = 3$, and $f = \Theta(n^3)$ equals the watershed — case 2, not case 3. $T(n) = \Theta(n^3 \lg n)$.
5. Explain why the (unextended) master theorem does not solve $T(n) = 2T(n/2) + n\lg^2 n$ under the 3rd-edition statement, but does under the 4th-edition case 2. What is the answer?
   **Solution.** In the 1st–3rd edition statement case 2 requires $f = \Theta(n^{\log_b a}) = \Theta(n)$ exactly; $n\lg^2 n$ is larger than $n$ but not polynomially larger, so no case applies. The 4th-edition case 2 allows $f = \Theta(n\lg^k n)$ with $k = 2 \ge 0$, giving $\Theta(n\lg^3 n)$.

## In this implementation
`solve(a, b, k, p)` models `f(n) = n^k lg^p n` and returns the case with a printable bound; `evaluate` computes the recurrence exactly for comparison.

Details verified by reading the Python mirror: `solve` uses the extended case 2 (`p > −1`: one extra log; `p = −1`: `lg lg n`; `p < −1`: watershed only), and when `k > log_b a` it reports case 3 only for `p ≥ 0` and otherwise returns `Gap` — a conservative choice, since e.g. `n²/lg n` with `a = b = 2` is in fact covered by case 3 (it is polynomially larger than `n` and regular). `evaluate(a, b, k, n)` computes $T(n) = aT(\lceil n/b \rceil) + n^k$ with $T(1) = 1$.
