# Natural Cubic Spline Interpolation

## What it is
Given $n+1$ strictly increasing knots $(x_0, y_0), \dots, (x_n, y_n)$, a **natural cubic spline** fits a piecewise degree-3 polynomial $S_i(x)$ on every interval $[x_i, x_{i+1}]$ so that $S$, its slope $S'$, and its curvature $S''$ are all **continuous** ($C^2$-smooth) across every interior knot, while imposing natural zero-curvature boundary conditions $S''(x_0) = S''(x_n) = 0$.

**Counting conditions.** There are $n$ cubic pieces, each with 4 coefficients, so $4n$ unknowns. The conditions are:
- **Interpolation at both ends of each piece:** $S_i(x_i) = y_i$ and $S_i(x_{i+1}) = y_{i+1}$, giving $2n$ equations. This also makes $S$ continuous.
- **Matching $S'$ at the interior knots:** $n-1$ equations.
- **Matching $S''$ at the interior knots:** $n-1$ equations.

That makes $4n-2$, so two more are needed. The **natural** spline uses $S''(x_0) = S''(x_n) = 0$. Other common choices are the *clamped* spline (prescribe $S'(x_0)$ and $S'(x_n)$) and the *not-a-knot* spline.

## How it works
Parameterize each cubic piece by its endpoint second derivatives $D_i = S''(x_i)$ and widths $h_i = x_{i+1} - x_i$:
$$S_i(x) = y_i + \left(\frac{y_{i+1}-y_i}{h_i} - \frac{h_i}{6}(2D_i + D_{i+1})\right)t + \frac{D_i}{2}t^2 + \frac{D_{i+1}-D_i}{6h_i}t^3, \quad t = x - x_i.$$
Matching left and right first derivatives $S'_{i-1}(x_i) = S'_i(x_i)$ at each interior knot $i = 1, \dots, n-1$ yields a symmetric, strictly diagonally dominant tridiagonal system in the unknowns $(D_1, \dots, D_{n-1})$:
$$h_{i-1} D_{i-1} + 2(h_{i-1} + h_i) D_i + h_i D_{i+1} = 6\left(\frac{y_{i+1}-y_i}{h_i} - \frac{y_i - y_{i-1}}{h_{i-1}}\right).$$
Solving this system via the [tridiagonal Thomas solver](#/tridiagonal_solver) takes $\Theta(n)$ time.

```mermaid
flowchart LR
  Knots["Knots (x_i, y_i)"] --> System["Build (n-1)x(n-1) tridiagonal curvature system"]
  System -->|"Thomas O(n)"| D["Second derivatives D_0..D_n"]
  D --> Eval["O(lg n) segment lookup + O(1) eval S, S', S''"]
```

### Deriving the segment formula
Write $\Delta_i = (y_{i+1}-y_i)/h_i$ for the slope of the chord over segment $i$.
1. $S_i$ is cubic, so $S_i''$ is linear. Given its endpoint values $D_i$ and $D_{i+1}$, it must be $S_i''(t) = D_i + (D_{i+1}-D_i)\,t/h_i$. Giving neighbouring pieces the **same** $D_i$ at their shared knot makes $S''$ continuous automatically.
2. Integrate twice: $S_i(t) = y_i + b_it + \tfrac{D_i}{2}t^2 + \tfrac{D_{i+1}-D_i}{6h_i}t^3$. The constant term $y_i$ already enforces $S_i(x_i) = y_i$.
3. Choose $b_i$ so that $S_i(h_i) = y_{i+1}$: $b_i = \Delta_i - \tfrac{h_i}{6}(2D_i + D_{i+1})$. Continuity of $S$ is now automatic too.
4. The only condition left is $C^1$. The slope at the left end of piece $i$ is $S_i'(0) = b_i = \Delta_i - \tfrac{h_i}{6}(2D_i + D_{i+1})$. The slope at the right end of piece $i-1$ is
   $$S_{i-1}'(h_{i-1}) = b_{i-1} + D_{i-1}h_{i-1} + \tfrac{D_i - D_{i-1}}{2}h_{i-1} = \Delta_{i-1} + \tfrac{h_{i-1}}{6}(D_{i-1} + 2D_i).$$
   Set the two equal and multiply by 6 to get exactly the tridiagonal equation above.

**Existence and uniqueness.** With $D_0 = D_n = 0$, each row has diagonal $2(h_{i-1}+h_i)$, which is greater than the sum of its off-diagonals, $h_{i-1}+h_i$. A strictly diagonally dominant matrix is nonsingular, so exactly one natural spline exists. The same dominance makes Thomas safe without pivoting.

### Pseudocode
```text
NATURAL-SPLINE-FIT(x[0..n], y[0..n])
  h[i] = x[i+1] - x[i]                                  for i = 0..n-1
  for i = 1 to n-1                                      // one row per interior knot
      sub = h[i-1]; diag = 2(h[i-1] + h[i]); sup = h[i]
      rhs = 6((y[i+1]-y[i])/h[i] - (y[i]-y[i-1])/h[i-1])
  (D[1..n-1]) = THOMAS(sub, diag, sup, rhs);  D[0] = D[n] = 0
SPLINE-EVAL(z)
  i = largest index with x[i] <= z (binary search, clamped to 0..n-1);  t = z - x[i]
  return segment formula S_i(t)  (Horner form)
```

**Optimality (companion fact).** Among all $C^2$ functions through the knots, the natural spline minimises the "bending energy" $\int_{x_0}^{x_n} S''(x)^2\,dx$. That is the mathematical reason it looks so smooth.

## Worked examples
**Example 1: equal spacing.** Knots $(0,0), (1,1), (2,0), (3,1)$, so $n = 3$ and $h_i = 1$. The unknowns are $D_1$ and $D_2$:
$$4D_1 + D_2 = 6\big((0-1) - (1-0)\big) = -12, \qquad D_1 + 4D_2 = 6\big((1-0) - (0-1)\big) = 12.$$
Solving gives $D_1 = -4$ and $D_2 = 4$. Check: $-16 + 4 = -12$ and $-4 + 16 = 12$. ✓ The pieces (with $t = x - x_i$) are:

| piece | $b_i = \Delta_i - (2D_i + D_{i+1})/6$ | $S_i(t)$ |
|---|---|---|
| 0 on $[0,1]$ | $1 - (0-4)/6 = 5/3$ | $\tfrac53 t - \tfrac23 t^3$ |
| 1 on $[1,2]$ | $-1 - (-8+4)/6 = -1/3$ | $1 - \tfrac13 t - 2t^2 + \tfrac43 t^3$ |
| 2 on $[2,3]$ | $1 - (8+0)/6 = -1/3$ | $-\tfrac13 t + 2t^2 - \tfrac23 t^3$ |

Checks:
- **Interpolation:** $S_0(1) = \tfrac53 - \tfrac23 = 1$, $S_1(1) = 1 - \tfrac13 - 2 + \tfrac43 = 0$, $S_2(1) = -\tfrac13 + 2 - \tfrac23 = 1$. ✓
- **Slopes at $x = 1$:** $S_0'(1) = \tfrac53 - 2 = -\tfrac13 = S_1'(0)$. ✓
- **Slopes at $x = 2$:** $S_1'(1) = -\tfrac13 - 4 + 4 = -\tfrac13 = S_2'(0)$. ✓
- **Curvature at $x = 1$:** $S_0''(1) = -4 = S_1''(0)$. ✓
- **Sample values:** $S(0.5) = 0.75$, $S(1.5) = 0.5$, $S(2.5) = 0.25$, which agree with the repo's `CubicSpline.eval`.

**Example 2: unequal spacing.** Knots $(0,0), (1,1), (3,1)$, so $h_0 = 1$ and $h_1 = 2$. The single equation is
$$2(1+2)D_1 = 6\big(\tfrac{1-1}{2} - \tfrac{1-0}{1}\big) = -6 \;\Rightarrow\; D_1 = -1.$$
On $[1,3]$: $b_1 = 0 - \tfrac{2}{6}(-2 + 0) = \tfrac23$, $c_1 = -\tfrac12$, and $e_1 = \tfrac{0-(-1)}{6\cdot2} = \tfrac1{12}$. So $S(2) = 1 + \tfrac23 - \tfrac12 + \tfrac1{12} = 1.25$. The slope at $x = 1$ from the left is $\Delta_0 + \tfrac{h_0}{6}(0 + 2D_1) = 1 - \tfrac13 = \tfrac23$, which matches $b_1$. ✓

## Complexity
* **Fitting (`CubicSpline::fit`)**: $\Theta(n)$ time and space (even for non-uniform knot spacings $h_i$).
* **Evaluation (`CubicSpline::eval`)**: $O(\lg n)$ binary search for interval $[x_i, x_{i+1}]$ plus $O(1)$ Horner evaluation of $S(x)$, $S'(x)$, and $S''(x)$.

Building the system is $\Theta(n)$ and Thomas is $\Theta(n)$. Treating the system as dense would cost $\Theta(n^3)$. Evaluating $q$ sorted query points can sweep the segments in $\Theta(n + q)$ total.

## When to use it
For smooth CAD/graphics curves, numerical differentiation/quadrature, and non-oscillatory interpolation where high-degree global polynomials suffer from Runge's phenomenon.

**Spline or polynomial interpolation?** One polynomial of degree $n$ through all the points (unique by the [Vandermonde determinant](#/vandermonde_gf2)) can oscillate wildly near the ends. A spline changes locally and smoothly. **Spline or least squares?** Use [least squares](#/least_squares) when the data are noisy and should not be hit exactly.

## In this implementation
`CubicSpline` supports non-uniform knot spacings, evaluates values and derivatives cleanly, reproduces linear functions with zero second derivatives, and verifies $C^0$, $C^1$, and $C^2$ continuity at every interior knot across randomized non-uniform meshes.

In the Python mirror:
- `fit` asserts strictly increasing knots and handles $n = 1$ directly as a straight line.
- It calls a private copy of the Thomas solver.
- `eval(x)` returns the triple $(S, S', S'')$ and extrapolates outside $[x_0, x_n]$ using the first or last piece.

## Exam traps
- The natural boundary condition does **not** reproduce quadratics. For $y = x^2$ at $x = 0,1,2$ it gives $D_1 = 3$, not $2$, and $S(0.5) = 0.3125$ instead of $0.25$. Linear data are reproduced exactly, because the right-hand side is zero.
- A spline is $C^2$, not $C^3$: $S'''$ jumps at the knots.
- The unknowns are second derivatives, here called "moments". Some texts use first derivatives instead, which gives a different but equivalent tridiagonal system. Know which one you are writing.
- The right-hand side uses differences of **chord slopes** $\Delta_i - \Delta_{i-1}$, multiplied by 6.
- There are $n-1$ unknowns for $n+1$ knots, because $D_0$ and $D_n$ are fixed at zero.

## Practice problems
1. How many unknowns and equations define a cubic spline through $n+1$ knots, and which extra conditions make it "natural"?
   **Solution.** There are $4n$ coefficients. Interpolation gives $2n$ equations, interior $C^1$ gives $n-1$, and interior $C^2$ gives $n-1$, for $4n-2$ in total. The natural spline adds $S''(x_0) = S''(x_n) = 0$.
2. For three equally spaced knots $(x_0,y_0), (x_0+h, y_1), (x_0+2h, y_2)$, find $D_1$ in closed form.
   **Solution.** The single row is $4hD_1 = 6\big(\tfrac{y_2 - y_1}{h} - \tfrac{y_1 - y_0}{h}\big)$, so $D_1 = \tfrac{3(y_0 - 2y_1 + y_2)}{2h^2}$. For $y = x^2$ at $0,1,2$ this gives $3$, as in the trap above.
3. Show that the natural spline through two knots is the straight line between them.
   **Solution.** There are no interior knots, so $D_0 = D_1 = 0$. The segment formula reduces to $y_0 + \Delta_0 t$.
4. Show that the spline system is strictly diagonally dominant, and conclude that the natural spline exists and is unique.
   **Solution.** Row $i$ has diagonal $2(h_{i-1}+h_i)$ and off-diagonals summing to at most $h_{i-1}+h_i$, which is strictly smaller because all $h > 0$. A strictly diagonally dominant matrix is nonsingular (and Thomas succeeds on it), so the $D_i$, and hence $S$, are unique.
5. If every $y_i$ is multiplied by 3 and shifted by 5 (that is, $y_i \mapsto 3y_i + 5$), what happens to the $D_i$ and to $S$?
   **Solution.** The right-hand side involves only differences of $y$, so it scales by 3 and the shift cancels. Hence every $D_i$ is multiplied by 3, and the new spline is $3S + 5$. Splines are linear in the data.
