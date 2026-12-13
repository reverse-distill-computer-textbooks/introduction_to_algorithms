# Gradient Descent

## What it is
**Gradient descent** is the workhorse of modern machine learning: to minimise a differentiable function `f`, repeatedly step in the direction of steepest descent, `−∇f`. The 4th edition's third ML topic analyses it for convex functions and shows how the choice of step size controls convergence.

**Problem.** Given $f:\mathbb{R}^d\to\mathbb{R}$ and access to its gradient $\nabla f$, find $x^\ast \in \arg\min f$, or a point whose value $f(x)$ is within $\varepsilon$ of $f(x^\ast)$. In the *constrained* version the minimum is taken over a closed convex set $K$.

**Definitions used in the analysis.**
- **Convex:** $f(\lambda x + (1-\lambda)y) \le \lambda f(x) + (1-\lambda)f(y)$ for $\lambda\in[0,1]$. For differentiable $f$ this is equivalent to the first-order condition $f(y) \ge f(x) + \nabla f(x)^T(y-x)$: the tangent plane lies below the graph. Consequently, $\nabla f(x) = 0$ means $x$ is a **global** minimum.
- **$L$-smooth:** $\lVert\nabla f(x) - \nabla f(y)\rVert \le L\lVert x-y\rVert$. This implies the quadratic upper bound $f(y) \le f(x) + \nabla f(x)^T(y-x) + \tfrac L2\lVert y-x\rVert^2$.
- **$\mu$-strongly convex:** $f(y) \ge f(x) + \nabla f(x)^T(y-x) + \tfrac\mu2\lVert y-x\rVert^2$.
- **$G$-Lipschitz (bounded gradient):** $\lVert\nabla f(x)\rVert \le G$ everywhere.

## How it works
`x_{t+1} = x_t − η·∇f(x_t)` with step size ("learning rate") `η > 0`.

For `f` convex and `L`-smooth (gradient Lipschitz with constant `L`) and `η ≤ 1/L`:
* the objective decreases at every step, and
* `f(x_T) − f(x*) ≤ ‖x₀ − x*‖² / (2ηT)` — an `O(1/T)` rate; with strong convexity the rate is **linear** (geometric).

Too small an `η` is slow; too large overshoots and **diverges** (for `f(x) = x²`, any `η > 1` blows up).

**Linear regression** is the classic application: minimise `½m‖Xθ − y‖²`, whose gradient is `Xᵀ(Xθ − y)/m` — the iterate converges to the [normal-equation solution](#/least_squares). Stochastic gradient descent replaces the full gradient with that of a random mini-batch, enabling training of neural networks on huge datasets.

```mermaid
flowchart LR
  x0["x₀"] -- "−η∇f" --> x1["x₁"] -- "−η∇f" --> x2["x₂"] --> dots["…"] --> xs(["x* (minimum)"])
```

**Why $-\nabla f$?** By Taylor's theorem, $f(x + \delta) \approx f(x) + \nabla f(x)^T\delta$. Among directions $\delta$ of fixed length, $\nabla f(x)^T\delta$ is most negative when $\delta$ points along $-\nabla f(x)$ (Cauchy–Schwarz).

### Pseudocode
```text
GRADIENT-DESCENT(∇f, x0, η, T)
  x = x0
  for t = 0 to T-1
      x = x - η·∇f(x)
  return x                     // or the average of x_0..x_{T-1}, see Analysis 2

PROJECTED-GD(∇f, x0, η, T, K)  // constrained: minimise f over a convex set K
  for t = 0 to T-1
      x = Π_K(x - η·∇f(x))     // Π_K = closest point of K (e.g. clip to a box)
```
A practical variant, `gradient_descent_tol` in the repo, stops early once $\lVert\nabla f(x)\rVert$ falls below a tolerance.

## Convergence analysis
**Analysis 1: convex and $L$-smooth, $\eta \le 1/L$, last iterate.**
1. *Descent lemma.* Put $y = x - \eta\nabla f(x)$ into the smoothness bound: $f(x^+) \le f(x) - \eta(1 - \tfrac{L\eta}{2})\lVert\nabla f(x)\rVert^2 \le f(x) - \tfrac\eta2\lVert\nabla f(x)\rVert^2$. So $f$ never increases.
2. *Convexity.* $f(x) \le f^\ast + \nabla f(x)^T(x - x^\ast)$.
3. *Combine, then complete the square:*
   $$f(x^+) - f^\ast \le \nabla f(x)^T(x-x^\ast) - \tfrac\eta2\lVert\nabla f(x)\rVert^2 = \tfrac1{2\eta}\big(\lVert x-x^\ast\rVert^2 - \lVert x^+-x^\ast\rVert^2\big).$$
4. *Telescope* over $t = 0..T-1$: $\sum_{t=1}^{T}(f(x_t) - f^\ast) \le \lVert x_0 - x^\ast\rVert^2/(2\eta)$.
5. The terms are non-increasing, so $T\,(f(x_T) - f^\ast)$ is at most this sum, which gives the stated $O(1/T)$ bound.

**Analysis 2: convex and $G$-Lipschitz (possibly non-smooth), averaged iterate.** Assume $\lVert x_0 - x^\ast\rVert \le R$ and use a fixed step $\eta$.
1. Expand: $\lVert x_{t+1}-x^\ast\rVert^2 = \lVert x_t - x^\ast\rVert^2 - 2\eta\nabla f(x_t)^T(x_t - x^\ast) + \eta^2\lVert\nabla f(x_t)\rVert^2$.
2. Use convexity and $\lVert\nabla f\rVert \le G$, then sum and divide by $T$. Jensen's inequality for $\bar x = \frac1T\sum_{t<T}x_t$ gives
   $$f(\bar x) - f^\ast \le \frac{R^2}{2\eta T} + \frac{\eta G^2}{2}.$$
3. With $\eta = \frac{R}{G\sqrt T}$ this is $\frac{RG}{\sqrt T}$. Reaching accuracy $\varepsilon$ therefore needs $T = (RG/\varepsilon)^2$ steps.

The same proof works for **projected** GD, because projecting onto a convex set never increases the distance to $x^\ast \in K$.

**Analysis 3: quadratics and strong convexity.** For $f(x) = \tfrac12x^TQx - b^Tx$ with $Q$ SPD, the error $e_t = x_t - x^\ast$ satisfies $e_{t+1} = (I - \eta Q)e_t$. Each eigen-component is multiplied by $1 - \eta\lambda_i$ per step, so:
- GD converges **iff** $0 < \eta < 2/\lambda_{\max}$;
- the rate is $\max_i|1-\eta\lambda_i|$;
- the best fixed step $\eta = 2/(\lambda_{\min}+\lambda_{\max})$ gives rate $\frac{\kappa-1}{\kappa+1}$, where $\kappa = \lambda_{\max}/\lambda_{\min}$.

For general $\mu$-strongly convex, $L$-smooth $f$ with $\eta = 1/L$, $\lVert e_t\rVert^2 \le (1 - \mu/L)^t\lVert e_0\rVert^2$. This is **linear** convergence, needing $O(\kappa\ln(1/\varepsilon))$ steps.

## Worked examples
**Example 1: step size on an elongated bowl.** Take $f(x,y) = x^2 + 4y^2$, so $\nabla f = (2x, 8y)$, $L = 8$, $\mu = 2$. Start at $(4,1)$ with $\eta = 0.1$. Each step multiplies $x$ by $1 - 0.2 = 0.8$ and $y$ by $1 - 0.8 = 0.2$.

| $t$ | $(x_t, y_t)$ | $f$ |
|---|---|---|
| 0 | $(4, 1)$ | 20 |
| 1 | $(3.2, 0.2)$ | 10.4 |
| 2 | $(2.56, 0.04)$ | 6.56 |
| 3 | $(2.048, 0.008)$ | 4.19456 |

The steep direction $y$ converges fast and the flat direction $x$ slowly. To make $\lVert\nabla f\rVert < 10^{-6}$ takes 72 iterations. With $\eta = 0.2 = 2/(L+\mu)$, both factors become $\pm0.6$, and it takes 32 iterations.

With $\eta = 0.3$ the $y$-factor is $1 - 2.4 = -1.4$, so $y$ goes $1 \to -1.4 \to 1.96 \to -2.744$ and **diverges**. The threshold is $\eta < 2/L = 0.25$.

**Example 2: linear regression by GD.** Data $(0,1), (1,3), (2,4), (3,4)$, model $\theta_0 + \theta_1x$, $f(\theta) = \frac{1}{2m}\lVert X\theta - y\rVert^2$ with $m = 4$.
- From $\theta = (0,0)$ the residuals $X\theta - y$ are $(-1,-3,-4,-4)$, so $\nabla f = \tfrac14X^T r = \big(\tfrac{-12}{4}, \tfrac{0-3-8-12}{4}\big) = (-3, -5.75)$.
- With $\eta = 0.1$: $\theta_1 = (0.3, 0.575)$, then $\theta_2 = (0.48375, 0.90375)$.
- After 1000 steps $\theta \approx (1.5, 1.0)$, the least-squares answer $F(x) = 1.5 + x$.

The Hessian $X^TX/m = \begin{pmatrix}1&1.5\\1.5&3.5\end{pmatrix}$ has eigenvalues $\approx 4.203$ and $0.297$, so GD converges iff $\eta < 2/4.203 \approx 0.476$. Indeed $\eta = 0.5$ blows up to about $-10^8$ within 200 steps. All numbers were checked with the repo's `linear_regression`.

## Complexity
Cost per iteration is one gradient evaluation; iterations needed `O(L‖x₀−x*‖²/ε)` for accuracy `ε` (convex), `O((L/μ) ln(1/ε))` when `μ`-strongly convex.

For least-squares regression with $m$ examples and $d$ features, one gradient costs $\Theta(md)$ and the memory is $\Theta(d)$ beyond the data. Compare the closed form: $\Theta(md^2 + d^3)$ via the normal equations. Bounded-gradient (non-smooth) convex problems need $O(R^2G^2/\varepsilon^2)$ iterations.

## When to use it
Training neural networks, logistic regression, matrix factorisation, SVMs, or any large smooth optimisation where second-order methods ([Newton](#/lup_decomposition)-type solves) are too expensive.

Compare the alternatives in [Newton's method and SGD](#/newton_hedge_sgd). Newton converges in far fewer steps but each step costs $O(d^3)$. SGD makes each step cheap by using a random sample of the data.

## In this implementation
Generic over any gradient closure; tests show convergence on a convex quadratic, the stability threshold of the step size, and agreement of gradient-descent regression with the closed-form least-squares coefficients.

In the Python mirror:
- `gradient_descent(grad, x0, eta, iters)` runs a fixed number of steps.
- `gradient_descent_tol` returns `(x, iterations)` and stops when the gradient norm drops below `tol`.
- `linear_regression` starts from $\theta = 0$ and uses $\nabla f = X^T(X\theta - y)/m$.
- A private LUP solver computes the normal-equation reference.

## Exam traps
- The $O(1/T)$ last-iterate bound needs **smoothness** and $\eta \le 1/L$. The $O(1/\sqrt T)$ bound for non-smooth $f$ is for the **average** iterate, with $\eta \propto 1/\sqrt T$.
- The divergence threshold is $2/L$ (here $2/\lambda_{\max}$), not $1/L$. Steps in $(1/L, 2/L)$ still converge on quadratics, with oscillation.
- On a non-convex $f$, $\nabla f = 0$ can be a saddle point or a local minimum. The guarantees above are for convex $f$.
- Condition number: progress along flat directions is governed by $\kappa = L/\mu$. Rescaling features changes $\kappa$.
- Do not confuse **iterations** with **cost per iteration**. GD is cheap per step but may need many steps.

## Practice problems
1. For $f(x) = 3x^2$, find all step sizes for which GD converges, the step that converges in one iteration, and the behaviour at $\eta = 0.3$.
   **Solution.** The update is $x \leftarrow (1-6\eta)x$, which converges iff $|1-6\eta| < 1$, i.e. $0 < \eta < 1/3$. At $\eta = 1/6$ the factor is 0, so one step lands on $x^\ast = 0$. At $\eta = 0.3$ the factor is $-0.8$: GD converges while oscillating in sign ($1 \to -0.8 \to 0.64 \to \dots$, about $-0.328$ after 5 steps).
2. A convex $f$ is $L$-smooth with $L = 10$, and $\lVert x_0 - x^\ast\rVert = 5$. With $\eta = 1/L$, how many iterations guarantee $f(x_T) - f^\ast \le 0.01$?
   **Solution.** The bound is $\frac{L\lVert x_0-x^\ast\rVert^2}{2T} \le 0.01$, so $T \ge \frac{10\cdot25}{0.02} = 12\,500$.
3. Use projected GD with $\eta = 0.25$ to minimise $(x-3)^2$ over $K = [0,1]$, starting from $x_0 = 0$.
   **Solution.** The gradient step is $x - 0.5(x-3)$. From 0 this gives $1.5$, and clipping gives $1$. From 1 it gives $2$, clipped to $1$. So the iterates stay at $1 = \arg\min_K$, the boundary point closest to the unconstrained minimiser 3.
4. Prove that for $L$-smooth $f$ and $\eta \le 1/L$, GD never increases $f$.
   **Solution.** Smoothness with $y = x - \eta g$ (where $g = \nabla f(x)$) gives $f(y) \le f(x) - \eta\lVert g\rVert^2 + \tfrac{L\eta^2}{2}\lVert g\rVert^2 = f(x) - \eta(1 - \tfrac{L\eta}2)\lVert g\rVert^2$. For $\eta \le 1/L$ the bracket is at least $\tfrac12$, so $f(y) \le f(x) - \tfrac\eta2\lVert g\rVert^2 \le f(x)$.
5. Minimise $f(x) = |x|$ (convex, $G = 1$) from $x_0 = 1$ with $T = 100$ steps, using the step size from Analysis 2 with $R = 1$. What does the theory promise, and what happens?
   **Solution.** $\eta = R/(G\sqrt T) = 0.1$, and the promise is $f(\bar x) \le RG/\sqrt T = 0.1$. Running it, the iterates walk down $1, 0.9, \dots$, reach about 0, and then oscillate around 0 with amplitude $\le 0.1$. The average comes out at about $0.01$, well within the guarantee. The last iterate never settles exactly, which is why the theorem is stated for the average.
