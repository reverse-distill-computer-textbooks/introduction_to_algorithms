# FPTAS for Subset Sum

## What it is
Some NP-hard optimisation problems have approximation algorithms that get arbitrarily close to optimal. A **polynomial-time approximation scheme (PTAS)** gives a `(1+ε)`-approximation in time polynomial in the input size for every fixed `ε > 0`; if the time is polynomial in `1/ε` too it is a **fully polynomial-time approximation scheme (FPTAS)**. The optimisation version of [subset sum](#/subset_sum_np) — find a subset with the largest sum not exceeding `t` — has an FPTAS (Section 35.5).

**Precise problem.** Input: positive integers $S=\langle x_1,\dots,x_n\rangle$ and a target $t$. Output: a subset whose sum is as large as possible but $\le t$; call the optimum sum $y^*$. The algorithm takes $\varepsilon$ with $0<\varepsilon<1$ and must return a sum $z^*$ with $z^*\le t$ and $y^*/z^*\le1+\varepsilon$ (equivalently $z^*\ge y^*/(1+\varepsilon)\ge(1-\varepsilon)y^*$). A PTAS may run in time like $n^{1/\varepsilon}$; an FPTAS must be polynomial in $n$, $\lg t$ and $1/\varepsilon$ simultaneously.

## How it works
**Exact algorithm:** keep the list `Lᵢ` of all reachable sums ≤ `t`: `Lᵢ = Lᵢ₋₁ ∪ (Lᵢ₋₁ + xᵢ)`. The list can double each step — exponential.

**Trimming:** with a parameter `δ`, remove from the sorted list every element `y` that is within a factor `1+δ` of a smaller element `z` still in the list (`z ≤ y ≤ (1+δ)z`) — `z` is a good *representative* for `y`. Choose `δ = ε/2n`. After trimming, consecutive elements differ by more than a factor `1+δ`, so a list holds only `O(ln t / δ) = O(n ln t / ε)` elements.

**Error:** each of the `n` trimming steps loses at most a factor `1+ε/2n`, so the final answer `z*` satisfies `OPT/z* ≤ (1+ε/2n)ⁿ ≤ e^{ε/2} ≤ 1+ε`.

```mermaid
flowchart LR
  L["L = [0]"] --> A["for each xᵢ: L ∪ (L + xᵢ)"] --> T["drop sums > t"] --> TR["TRIM with δ = ε/2n"] --> L
  L --> R["answer = max(L)"]
```

```text
TRIM(L = ⟨y1 < y2 < … < ym⟩, δ):
  L′ = ⟨y1⟩;  last = y1
  for i = 2 to m:
      if yi > last · (1 + δ):      // yi has no representative yet
          append yi to L′;  last = yi
  return L′

APPROX-SUBSET-SUM(S, t, ε):
  n = |S|;  L0 = ⟨0⟩
  for i = 1 to n:
      Li = MERGE-LISTS(L(i-1), L(i-1) + xi)     // sorted union, duplicates removed
      Li = TRIM(Li, ε / 2n)
      remove from Li every element > t
  return the largest element of Ln
```
Removing elements above $t$ before or after trimming gives the same list of values $\le t$, because a representative is always *smaller* than what it replaces.

## Worked example
$S=\langle20,21,40,61\rangle$, $t=100$, $\varepsilon=0.4$, so $n=4$ and $\delta=\varepsilon/2n=0.05$.

| $i$ | $x_i$ | merged list | after TRIM ($\delta=0.05$) | after removing $>100$ |
|---|---|---|---|---|
| 1 | 20 | 0, 20 | 0, 20 | 0, 20 |
| 2 | 21 | 0, 20, 21, 41 | 0, 20, 41 ($21\le1.05\cdot20$) | 0, 20, 41 |
| 3 | 40 | 0, 20, 40, 41, 60, 81 | 0, 20, 40, 60, 81 ($41\le42$) | 0, 20, 40, 60, 81 |
| 4 | 61 | 0, 20, 40, 60, 61, 81, 101, 121, 142 | 0, 20, 40, 60, 81, 101, 121, 142 ($61\le63$) | 0, 20, 40, 60, 81 |

The answer is $z^*=81$ (e.g. $20+61$). The exact optimum is $y^*=82=21+61$, so $y^*/z^*=82/81\approx1.012\le1.4$. The representative guarantee is visible too: $82$ was trimmed away, but $81\in L_4$ and $82/1.05^4\approx67.5\le81\le82$. (Trace reproduced with the repository's `trim` and `approx_subset_sum`.)

## Correctness
Let $P_i$ be the set of all subset sums of $x_1..x_i$ that are $\le t$.

**Invariant:** every element of $L_i$ is in $P_i$ (it is a genuine subset sum $\le t$), and for every $y\in P_i$ there is $z\in L_i$ with
$$\frac{y}{(1+\delta)^i}\le z\le y .$$
*Initialization* ($i=0$): $P_0=L_0=\{0\}$. *Maintenance:* take $y\in P_i$. Either $y\in P_{i-1}$, or $y=y'+x_i$ with $y'\in P_{i-1}$. In the second case the induction hypothesis gives $z'\in L_{i-1}$ with $y'/(1+\delta)^{i-1}\le z'\le y'$, so the merged list contains $z'+x_i$, which satisfies $y/(1+\delta)^{i-1}\le z'+x_i\le y\le t$ (adding $x_i$ to both sides only helps the left inequality). The first case is identical without $x_i$. Trimming then keeps some $z\le z'+x_i$ with $z\ge(z'+x_i)/(1+\delta)$, which gives the invariant for $i$; and $z\le y\le t$ survives the removal step.
*Termination:* apply it to $y^*\in P_n$: the returned maximum satisfies $z^*\ge y^*/(1+\delta)^n$, i.e.
$$\frac{y^*}{z^*}\le\Bigl(1+\frac{\varepsilon}{2n}\Bigr)^n\le e^{\varepsilon/2}\le1+\frac{\varepsilon}2+\Bigl(\frac{\varepsilon}2\Bigr)^2\le1+\varepsilon,$$
using $(1+a/n)^n\le e^a$ and $e^x\le1+x+x^2$ for $0\le x\le1$.

## Complexity
`O(n² ln t / ε)` time — polynomial in `n`, `lg t` and `1/ε`.

**List length.** After trimming, the nonzero elements $z_1<z_2<\dots$ satisfy $z_{j+1}>(1+\delta)z_j$, all lie in $[1,t]$, so there are at most $\log_{1+\delta}t+1$ of them; with the 0 the length is at most
$$\log_{1+\delta}t+2=\frac{\ln t}{\ln(1+\delta)}+2\le\frac{(1+\delta)\ln t}{\delta}+2=\frac{2n(1+\delta)\ln t}{\varepsilon}+2<\frac{3n\ln t}{\varepsilon}+2,$$
using $\ln(1+\delta)\ge\delta/(1+\delta)$ and $\delta<\tfrac12$. Each of the $n$ iterations does linear work in the list length (merge, trim, filter), giving $O(n\cdot n\ln t/\varepsilon)$. Space $O(n\ln t/\varepsilon)$.

## When to use it
Packing and budget problems where an answer within 1 % is acceptable but instances are too big for exact methods; the same trimming idea underlies FPTASes for [knapsack](#/knapsack_01).

**Context.** Subset sum also has the pseudo-polynomial dynamic program $O(nt)$ (a boolean table over sums), which is exponential in the input length $\lg t$. Problems with such DPs are "weakly" NP-hard and are the typical candidates for an FPTAS. A *strongly* NP-hard problem (NP-hard even when numbers are polynomially bounded), such as bin packing, has no FPTAS unless P = NP.

## In this implementation
`exact_subset_sum`, `trim` and `approx_subset_sum` (also reporting the longest list encountered). Tests verify `(1−ε)·OPT ≤ z ≤ t` and the list-size bound on 100 random instances for three values of ε.

The implementation filters $L_{i-1}+x_i$ to values $\le t$ before merging, then trims with $\delta=\varepsilon/(2n)$ in floating point; it returns only the sum (not the subset). Keeping a back-pointer per list element would recover the subset.

## Exam traps
* The representative $z$ is the **smaller** element: trimming replaces $y$ by some $z\le y$, so it never creates sums above $t$.
* Errors compound over $n$ rounds: with $\delta=\varepsilon/n$ the bound is $(1+\varepsilon/n)^n\le e^{\varepsilon}$, which can exceed $1+\varepsilon$. Hence $\varepsilon/2n$.
* $O(nt)$ is *not* polynomial; $O(n^2\ln t/\varepsilon)$ is, because it involves $\lg t$, not $t$.
* PTAS vs. FPTAS: $O(n^{1/\varepsilon})$ is a PTAS but not an FPTAS.
* The list-length bound can exceed $2^n$ for small $n$ — the trimmed list is never longer than the exact one, so the true length is the minimum of the two.

## Practice problems
1. Trim $\langle10,11,12,15,20,21,22,23,24,29\rangle$ with $\delta=0.1$.
   **Solution.** Keep 10 (last $=10$, threshold 11). $11\le11$ drop; $12>11$ keep (threshold 13.2); $15$ keep (16.5); $20$ keep (22); $21,22\le22$ drop; $23$ keep (25.3); $24$ drop; $29$ keep. Result $\langle10,12,15,20,23,29\rangle$.
2. With $n=10$, $t=10^6$, $\varepsilon=0.1$, evaluate the list-length bound and compare with the exact list.
   **Solution.** $3n\ln t/\varepsilon+2=30\cdot13.816/0.1+2\approx4147$. The exact list has at most $2^{10}=1024$ elements, so for $n=10$ trimming offers no worst-case saving; for $n=100$ the bound is about $41{,}449$ versus up to $2^{100}$.
3. Show that $y^*/z^*\le1+\varepsilon$ implies $z^*\ge(1-\varepsilon)y^*$.
   **Solution.** $z^*\ge y^*/(1+\varepsilon)$ and $\frac1{1+\varepsilon}\ge1-\varepsilon$ because $(1-\varepsilon)(1+\varepsilon)=1-\varepsilon^2\le1$.
4. Run APPROX-SUBSET-SUM on $\langle30,32,45,53\rangle$, $t=100$, $\varepsilon=0.4$ and compare with the optimum.
   **Solution.** $\delta=0.05$. $L_1=\langle0,30\rangle$; $L_2$: merge $\langle0,30,32,62\rangle$, $32>31.5$ so nothing is trimmed. $L_3$: merge $\langle0,30,32,45,62,75,77,107\rangle$, $77\le1.05\cdot75=78.75$ is trimmed, 107 removed: $\langle0,30,32,45,62,75\rangle$. $L_4$: merge adds $53,83,85,98,115,128$; $85\le1.05\cdot83$ is trimmed; removing $>100$ leaves max $98=45+53$. The optimum is also 98 (no subset sums to 99 or 100), so the answer is exact here.
5. Why does the invariant use $(1+\delta)^i$ rather than $1+i\delta$?
   **Solution.** In round $i$ an element already off by a factor up to $(1+\delta)^{i-1}$ may be replaced again by a representative up to $1+\delta$ smaller; factors multiply. The final estimate $(1+\delta)^n\le e^{n\delta}=e^{\varepsilon/2}$ handles this compounding.
