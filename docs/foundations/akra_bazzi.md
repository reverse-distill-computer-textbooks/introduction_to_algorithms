# Akra–Bazzi Recurrence Method

## What it is
The [master theorem](#/master_theorem) only handles subproblems of equal size. The **Akra–Bazzi method**, added in the 4th edition (Section 4.7), solves general divide-and-conquer recurrences

`T(n) = g(n) + Σᵢ aᵢ · T(bᵢ n)`  with `aᵢ > 0`, `0 < bᵢ < 1`.

**Precise form.** $T(n) = \sum_{i=1}^{k} a_i\,T(b_i n) + g(n)$ for $n$ above some constant, with $T(n) = \Theta(1)$ below it, where $k \ge 1$ is a constant, each $a_i > 0$ and $0 < b_i < 1$ are constants, and $g(n) \ge 0$ satisfies a mild **polynomial-growth condition**: changing $n$ by a constant factor changes $g$ by at most a constant factor. Polynomials, $n^k\lg^q n$ and similar functions qualify; $2^n$ does not. Replacing $b_i n$ by $\lfloor b_i n \rfloor$ or $\lceil b_i n \rceil$ does not change the answer.

## How it works
1. Find the unique real `p` with `Σᵢ aᵢ · bᵢ^p = 1`.
2. Then `T(n) = Θ( n^p · (1 + ∫₁ⁿ g(u)/u^(p+1) du) )`.

For `g(n) = n^k`: if `k < p` the result is `Θ(n^p)`, if `k = p` it is `Θ(n^p lg n)`, and if `k > p` it is `Θ(n^k)`.

```mermaid
flowchart LR
  R["T(n)=T(n/3)+T(2n/3)+n"] --> P["solve (1/3)^p + (2/3)^p = 1 → p = 1"]
  P --> I["k = 1 = p → integral ≈ ln n"]
  I --> T["T(n) = Θ(n lg n)"]
```

### Why $p$ exists and is unique
$\varphi(p) = \sum_i a_i b_i^p$ is continuous and **strictly decreasing** (each $b_i < 1$), tends to $+\infty$ as $p \to -\infty$ and to 0 as $p \to +\infty$. So $\varphi(p) = 1$ has exactly one real root. Useful shortcut: $\varphi(1) = \sum a_i b_i$ is the total size of the subproblems as a fraction of $n$. If $\sum a_i b_i = 1$ then $p = 1$; if it is $< 1$ then $p < 1$; if $> 1$ then $p > 1$.

### Evaluating the integral for $g(n) = n^k\lg^q n$
$$\int_1^n \frac{u^k \lg^q u}{u^{p+1}}\,du = \int_1^n u^{k-p-1}\lg^q u\,du =
\begin{cases}
\Theta(1) & k < p \\
\Theta(\lg^{q+1} n) & k = p,\ q > -1 \\
\Theta(\lg\lg n) & k = p,\ q = -1 \\
\Theta(n^{k-p}\lg^q n) & k > p
\end{cases}$$
so $T(n)$ is $\Theta(n^p)$, $\Theta(n^p \lg^{q+1} n)$, $\Theta(n^p \lg\lg n)$, or $\Theta(n^k \lg^q n) = \Theta(g(n))$ respectively — the same three-regime picture as the master theorem: leaves dominate, balanced, or root dominates.

### Intuition
$n^p$ is the solution of the "homogeneous" recurrence $T(n) = \sum a_i T(b_i n)$: substituting $T = n^p$ gives $\sum a_i b_i^p n^p = n^p$, which is exactly the defining equation. $p$ plays the role of $\log_b a$; indeed with one term ($k = 1$) the equation $a b^p = 1$ with $b_1 = 1/b$ gives $p = \log_b a$, and Akra–Bazzi reproduces the master theorem.

```text
AKRA-BAZZI(terms (a_i, b_i), g):
  p   = root of Σ a_i * b_i^p = 1           # bisection: φ is decreasing
  I(n)= ∫_1^n g(u) / u^(p+1) du            # asymptotically
  return Θ(n^p * (1 + I(n)))
```

## Worked examples
**Example 1: $T(n) = T(n/2) + T(n/4) + n$.** Let $y = (1/2)^p$, so $(1/4)^p = y^2$ and the equation is $y + y^2 = 1$, giving $y = (\sqrt5 - 1)/2 \approx 0.618$ and $p = \lg(1/0.618) \approx 0.694$. Here $g = n$ has $k = 1 > p$, so $T(n) = \Theta(n)$. (Shortcut: subproblem sizes total $3n/4 < n$.) Numerically, the implementation's `evaluate` gives $T(2^e)/2^e = 3.69, 3.89, 3.96$ for $e = 10, 15, 20$ — tending to the constant $1/(1 - 3/4) = 4$.

**Example 2: $T(n) = 2T(n/4) + 3T(n/6) + n\lg n$.** $\varphi(1) = 2\cdot\tfrac14 + 3\cdot\tfrac16 = 1$, so $p = 1$. Then
$\int_1^n \frac{u\lg u}{u^2}\,du = \int_1^n \frac{\lg u}{u}\,du = \frac{\ln^2 n}{2\ln 2} = \Theta(\lg^2 n)$,
so $T(n) = \Theta(n\lg^2 n)$. Computing the recurrence with floors, $T(2^e)/(2^e e^2)$ is 0.273, 0.246, 0.236, 0.231 for $e = 10, 20, 30, 40$, settling toward a constant.

**Example 3: $T(n) = T(n/2) + 2T(n/4) + n^2$.** With $y = (1/2)^p$: $y + 2y^2 = 1$, so $y = 1/2$ and $p = 1$. Now $k = 2 > p$: $T(n) = \Theta(n^2)$. Check: the level sums shrink by the factor $(1/2)^2 + 2(1/4)^2 = 3/8$, so $T(n) \approx n^2/(1 - 3/8) = 1.6\,n^2$; the computed values agree to 7 digits at $n = 2^{20}$.

**Example 4: $T(n) = 2T(n/2) + 4T(n/4) + n$.** $2y + 4y^2 = 1$ gives $y = (\sqrt5 - 1)/4 \approx 0.309$ and $p \approx 1.694$. Since $k = 1 < p$, the leaves dominate: $T(n) = \Theta(n^{1.694})$.

## Complexity
Finding `p` is a one-dimensional root finding of a monotone function; the implementation bisects.

Each bisection step halves the bracket, so $t$ steps give $p$ to within $100/2^t$ on the starting bracket $[-50, 50]$; 200 steps reach the limit of floating-point precision. Applying the formula afterwards is $O(1)$ for $g = n^k \lg^q n$.

## When to use it
Recurrences from unbalanced partitioning (quicksort with a fixed split ratio, [select](#/select_linear_time) with groups of 5: `T(n) = T(n/5) + T(7n/10) + O(n)` ⇒ `Θ(n)`), or any recursion with different branch sizes.

For the selection recurrence, $\tfrac15 + \tfrac7{10} = \tfrac9{10} < 1$ so $p < 1$ (numerically $p \approx 0.840$) and $g = n$ dominates: $\Theta(n)$. For quicksort that always splits $3:1$, $T(n) = T(3n/4) + T(n/4) + \Theta(n)$ has $p = 1 = k$: $\Theta(n\lg n)$ — any constant split ratio keeps quicksort at $\Theta(n \lg n)$ (see [quicksort](#/quicksort)). Without Akra–Bazzi, the same results follow from a [recursion tree or substitution proof](#/master_theorem).

## Exam traps
* $p$ is found from $\sum a_i b_i^p = 1$, **not** from $\sum a_i b_i = 1$; the latter only tells you whether $p$ is above, at, or below 1.
* $b_i$ is the *fraction* of $n$ (so $T(n/3)$ has $b = 1/3$), not the divisor.
* Compare the exponent of $g$ with $p$, not with 1: in Example 4, $g = n$ is *not* dominant because $p > 1$.
* The method needs constant $a_i$, $b_i$ and a polynomially-growing $g$; $T(n) = T(n-1) + n$ or $T(n) = 2T(n/2) + 2^n$ are outside its scope.
* The formula gives a $\Theta$-bound, not an exact solution; numeric checks will show a slowly settling constant.

## Practice problems
1. Solve $T(n) = T(n/3) + T(2n/3) + n^2$.
   **Solution.** $\tfrac13 + \tfrac23 = 1$, so $p = 1$; $k = 2 > 1$: $T(n) = \Theta(n^2)$. (The integral is $\int_1^n u^2/u^2\,du = n - 1$, so $n^p(1 + n - 1) = n^2$.)
2. Solve $T(n) = T(n/2) + T(n/4) + 2T(n/8) + \lg n$.
   **Solution.** $\tfrac12 + \tfrac14 + 2\cdot\tfrac18 = 1$, so $p = 1$. $\int_1^n \frac{\lg u}{u^2}\,du = O(1)$ (it converges as $n \to \infty$), so $T(n) = \Theta(n)$ — the leaves dominate.
3. Solve $T(n) = 3T(n/3) + 2T(n/9) + n$, and decide whether the answer is linear.
   **Solution.** $\varphi(1) = 3\cdot\tfrac13 + 2\cdot\tfrac19 = \tfrac{11}9 > 1$, so $p > 1$ and the answer is superlinear: $T(n) = \Theta(n^p)$. To find $p$, let $y = (1/3)^p$: $3y + 2y^2 = 1$, $y = \frac{-3 + \sqrt{17}}{4} \approx 0.2808$, $p = \log_3(1/0.2808) \approx 1.156$. So $T(n) = \Theta(n^{1.156})$.
4. Show that Akra–Bazzi with a single term reproduces case 2 of the master theorem for $T(n) = aT(n/b) + n^{\log_b a}$.
   **Solution.** $a(1/b)^p = 1$ gives $p = \log_b a$. Then $\int_1^n u^{p}/u^{p+1}\,du = \ln n$, so $T(n) = \Theta(n^{\log_b a}(1 + \ln n)) = \Theta(n^{\log_b a}\lg n)$.
5. A recursive algorithm splits an input of size $n$ into pieces of sizes $n/2$, $n/4$ and $n/8$, and does $\Theta(n)$ extra work. Is it linear?
   **Solution.** $\tfrac12 + \tfrac14 + \tfrac18 = \tfrac78 < 1$, so $p < 1 = k$ and $T(n) = \Theta(n)$. (By the level-sum view, each level does at most $7/8$ of the previous level's work, a geometric series bounded by $8n$.)

## In this implementation
`find_p` bisects for `p`; `solve` reports the asymptotic class for `g(n) = n^k lg^q n`; `evaluate` computes the recurrence numerically so the claimed bound can be compared with reality.

Details verified by reading the Python mirror: `find_p` bisects on $[-50, 50]$ for 200 iterations; `solve` returns the exponent with `lg^(q+1)` when $k = p$ and $q > -1$, and notes the $q \le -1$ boundary rather than separating $\lg\lg n$ from $\Theta(n^p)$; `evaluate` always uses $g(n) = n$ with floors and $T(n) = 1$ for $n < 2$.
