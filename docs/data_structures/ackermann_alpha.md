# The Ackermann Function and its Inverse α(n)

## What it is
The analysis of [disjoint-set forests](#/disjoint_set) with union by rank and path compression (Section 21.4) shows that a sequence of `m` operations on `n` elements runs in `O(m α(n))` time, where `α` is the **inverse of the Ackermann function** — a function that grows more slowly than any reasonable iterated logarithm. CLRS defines it through the hierarchy

`A₀(j) = j + 1`,  `A_k(j) = A_{k−1}^{(j+1)}(j)` for `k ≥ 1`

(the function `A_{k−1}` applied `j + 1` times to `j`), and `α(n) = min { k : A_k(1) ≥ n }`.

Here $f^{(i)}$ denotes **functional iteration**: $f^{(0)}(x) = x$ and $f^{(i)}(x) = f(f^{(i-1)}(x))$. Each level of the hierarchy iterates the previous level, which is why the growth explodes.

**Learning outcomes.** After this page you should be able to
- evaluate $A_k(j)$ for small arguments and derive the closed forms of $A_1$ and $A_2$;
- explain why $A_k(j)$ is strictly increasing in $j$ and non-decreasing in $k$;
- compute $\alpha(n)$ for any concrete $n$ and justify "$\alpha(n) \le 4$ in practice";
- describe where $\alpha$ enters the union–find analysis (the *level* and *iter* of a node).

## How it works
The family climbs the hyperoperation ladder: `A₁(j) = 2j + 1` (doubling), `A₂(j) = 2^(j+1)(j + 1) − 1` (exponential), `A₃` is a tower of exponentials, `A₄` is beyond tower notation. The key values are

| k | A_k(1) |
|---|--------|
| 0 | 2 |
| 1 | 3 |
| 2 | 7 |
| 3 | 2047 |
| 4 | $A_3(2047)$ — vastly larger than $2^{2048}$, which is itself a 617-digit number (the observable universe has only about $10^{80}$ atoms) |

so `α(n) ≤ 4` for all practical `n` (indeed for every `n ≤ A₄(1)`), which is why union-find is "essentially constant time". It is *not* constant: Tarjan proved the `Ω(m α(n))` lower bound for the pointer-machine model, so the bound is tight.

```mermaid
flowchart LR
  A0["A₀(j)=j+1"] --> A1["A₁(j)=2j+1"] --> A2["A₂(j)=2^(j+1)(j+1)−1"] --> A3["A₃: tower"] --> A4["A₄: astronomical"]
```

### Deriving the closed forms
**$A_1$.** $A_0$ adds 1, so applying it $j+1$ times to $j$ adds $j+1$: $A_1(j) = j + (j+1) = 2j+1$.

**$A_2$.** First show by induction on $i$ that $A_1^{(i)}(j) = 2^i(j+1) - 1$:
```text
i = 0:     A1^(0)(j)   = j = 2^0 (j+1) − 1                                   ✓
i → i+1:   A1^(i+1)(j) = 2·A1^(i)(j) + 1 = 2(2^i(j+1) − 1) + 1 = 2^(i+1)(j+1) − 1   ✓
```
Then $A_2(j) = A_1^{(j+1)}(j) = 2^{j+1}(j+1) - 1$.

**$A_3(1)$ and $A_4(1)$.**
```text
A2(1) = 2^2 · 2 − 1 = 7
A3(1) = A2^(2)(1) = A2(A2(1)) = A2(7) = 2^8 · 8 − 1 = 2047
A4(1) = A3^(2)(1) = A3(A3(1)) = A3(2047)
      ≥ A2(2047)                     (monotone in k, see below)
      = 2^2048 · 2048 − 1  >  2^2048
```

### Monotonicity (needed for α to be well defined)
- **$A_k(j) > j$** for all $k, j$: true for $A_0$; an iterate of a function with $f(x) > x$ also exceeds its argument.
- **Strictly increasing in $j$:** $A_0$ is; if $A_{k-1}$ is, then $A_k(j+1) = A_{k-1}^{(j+2)}(j+1) > A_{k-1}^{(j+1)}(j+1) > A_{k-1}^{(j+1)}(j) = A_k(j)$ — the first step because one more application increases the value, the second because an iterate of a strictly increasing function is strictly increasing.
- **Non-decreasing in $k$:** $A_k(j) = A_{k-1}^{(j+1)}(j) \ge A_{k-1}(j)$ because at least one application is made and every further application only increases the value.

Hence $A_0(1) < A_1(1) < A_2(1) < \dots$, the set $\{k : A_k(1) \ge n\}$ is non-empty, and $\alpha$ is a non-decreasing function of $n$.

## Complexity
Computing `A_k(j)` is only feasible for tiny arguments (values blow up immediately); `α(n)` needs only the four thresholds above.

From the thresholds:

| range of $n$ | $\alpha(n)$ |
|---|---|
| $0 \le n \le 2$ | 0 |
| $n = 3$ | 1 |
| $4 \le n \le 7$ | 2 |
| $8 \le n \le 2047$ | 3 |
| $2048 \le n \le A_4(1)$ | 4 |

### Where α enters the union–find analysis
In a forest with union by rank, ranks strictly increase along every path towards a root and never exceed $\lfloor \lg n \rfloor$. For a non-root node $x$ with $\text{rank}(x) \ge 1$ the analysis defines
```text
level(x) = max { k : rank(x.p) ≥ A_k(rank(x)) }                 0 ≤ level(x) < α(n)
iter(x)  = max { i : rank(x.p) ≥ A_level(x)^(i)(rank(x)) }       1 ≤ iter(x) ≤ rank(x)
```
and the node potential $\phi(x) = (\alpha(n) - \text{level}(x))\cdot\text{rank}(x) - \text{iter}(x)$ (roots and rank-0 nodes get $\alpha(n)\cdot\text{rank}(x)$). A compression step that re-points $x$ to a root of higher rank raises iter$(x)$ or level$(x)$, so $\phi(x)$ drops by at least 1 — for every node on the find path except at most $\alpha(n) + 2$ of them. That pays for the path and leaves an amortized cost of $O(\alpha(n))$ per FIND-SET, LINK and UNION. The level stays below $\alpha(n)$ because $A_{\alpha(n)}(\text{rank}(x)) \ge A_{\alpha(n)}(1) \ge n > \text{rank}(x.p)$.

## When to use it
To understand the exact bound of union-find, and as the classic example of a total computable function that is not primitive recursive (Ackermann's original two-argument function).

**Comparison with lg\*.** The iterated logarithm $\lg^* n$ (how many times you apply $\lg$ before the value is $\le 1$) is also tiny: $\lg^* 16 = 3$, $\lg^* 65536 = 4$, $\lg^* 2^{65536} = 5$. But $\alpha$ grows even more slowly: $\alpha(n) \le 4$ for every $n$ up to $A_4(1)$, a number far beyond $2^{65536}$. The older $O(m \lg^* n)$ bound for union–find (Hopcroft–Ullman) is therefore weaker than $O(m\,\alpha(n))$.

## In this implementation
Values are computed with checked `u128` arithmetic — `None` means "exceeds 128 bits". Closed forms for `k = 1, 2` are verified against the literal iterated definition; `α` is tested at every threshold (`α(2)=0`, `α(3)=1`, `α(7)=2`, `α(2047)=3`, `α(2048)=4`, `α(u128::MAX)=4`).

## Exam traps
- **Off-by-one in the iteration count:** $A_k(j)$ applies $A_{k-1}$ exactly $j+1$ times. With $j$ applications you would get $A_1(j) = 2j$, which is wrong.
- **$A_4(1) \ne 2^{2048}$.** $A_4(1) = A_3(2047)$; $2^{2048}$ is only a (very weak) lower bound.
- **"α(n) is constant" is false.** It is unbounded, merely $\le 4$ for any input that could ever be stored. Union–find is $\Theta(m\,\alpha(n))$ in the worst case, not $\Theta(m)$.
- **Which argument?** $\alpha(n)$ is defined through $A_k(1)$, not $A_k(0)$ (which equals 1 for every $k \ge 1$).
- **The bound needs both heuristics.** Union by rank alone gives $\Theta(m \lg n)$ in the worst case; path compression alone gives $\Theta(n + f\,(1 + \log_{2+f/n} n))$ for $f$ finds. Only the combination yields $O(m\,\alpha(n))$.

## Practice problems
1. Compute $A_1(5)$, $A_2(2)$ and $A_2(3)$ both from the definition and from the closed forms.

   **Solution.** $A_1(5)$: six applications of "+1" to 5 give $11 = 2\cdot5+1$. $A_2(2) = A_1^{(3)}(2)$: $2 \to 5 \to 11 \to 23$; closed form $2^3\cdot 3 - 1 = 23$. $A_2(3) = A_1^{(4)}(3)$: $3 \to 7 \to 15 \to 31 \to 63$; closed form $2^4\cdot 4 - 1 = 63$.

2. Show that $A_k(0) = 1$ for every $k \ge 0$.

   **Solution.** $A_0(0) = 1$. For $k \ge 1$, $A_k(0) = A_{k-1}^{(1)}(0) = A_{k-1}(0)$, so by induction on $k$ every level equals $A_0(0) = 1$.

3. What is $\alpha(10^6)$? What is $\alpha(2^{100})$? What is $\alpha(1000)$?

   **Solution.** $A_3(1) = 2047 < 10^6 \le A_4(1)$, so $\alpha(10^6) = 4$. Likewise $2047 < 2^{100} < 2^{2048} < A_4(1)$, so $\alpha(2^{100}) = 4$. For $1000$: $A_2(1) = 7 < 1000 \le 2047 = A_3(1)$, so $\alpha(1000) = 3$.

4. Show that $A_3(j)$ is at least a tower of $j+1$ twos for $j \ge 1$ (define $T_1 = 2$, $T_{i+1} = 2^{T_i}$).

   **Solution.** From the closed form $A_2(x) = 2^{x+1}(x+1) - 1 \ge 2^x$. Let $x_0 = j \ge 1$ and $x_{i} = A_2(x_{i-1})$, so $A_3(j) = x_{j+1}$. Then $x_1 \ge 2^{j} \ge 2 = T_1$ and $x_{i+1} \ge 2^{x_i} \ge 2^{T_i} = T_{i+1}$ by induction, so $A_3(j) = x_{j+1} \ge T_{j+1}$.

5. A friend estimates that $10^9$ union–find operations on $10^9$ elements (both heuristics) cost about $10^9 \cdot \lg 10^9 \approx 3 \times 10^{10}$ pointer steps. Correct the estimate.

   **Solution.** The bound is $O(m\,\alpha(n))$ with $\alpha(10^9) = 4$, so the work is $O(4 \times 10^9)$ — linear up to a small constant. The $m \lg n$ estimate is the worst case of union by rank *without* path compression.
