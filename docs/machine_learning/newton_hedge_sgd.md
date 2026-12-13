# Newton's Method, Hedge & Stochastic Gradient Descent

## What it is
Three key algorithmic extensions from the 4th edition's machine learning chapter (building on [weighted majority](#/weighted_majority) and [gradient descent](#/gradient_descent)):
1. **Newton's Method (`newton_minimize_1d`, `newton_minimize`)**: Second-order optimization using local quadratic curvature $x_{t+1} = x_t - H(x_t)^{-1} \nabla f(x_t)$ for quadratic convergence near optima.
2. **Continuous Hedge (`hedge`)**: Multiplicative-weights prediction over bounded losses $\ell_{t,i} \in [0, 1]$ generalizing binary weighted majority.
3. **Stochastic / Mini-Batch Gradient Descent (`sgd_linear_regression`)**: Shuffled mini-batch updates reducing per-step cost from $O(md)$ to $O(bd)$.

The results below are standard, and each comes with a proof sketch. Where the book treats a topic only in its end-of-chapter problems, treat this page as companion material.

**Definitions.**
- **Hessian.** $H(x)_{ij} = \partial^2 f/\partial x_i\partial x_j$. For convex, twice-differentiable $f$ it is positive semidefinite. Newton for *minimisation* is Newton root-finding applied to $g = \nabla f$.
- **Quadratic convergence.** The error obeys $e_{t+1} \le C\,e_t^2$ near the solution, so the number of correct digits roughly **doubles** every step. **Linear** convergence ($e_{t+1} \le \rho\,e_t$ with $\rho<1$) adds a constant number of digits per step.
- **Hedge setting.** There are $N$ experts and $T$ rounds, with loss vector $\ell_t \in [0,1]^N$. The learner picks a distribution $p_t$ *before* seeing $\ell_t$ and pays $\langle p_t,\ell_t\rangle$. Write $L_{\text{alg}} = \sum_t\langle p_t,\ell_t\rangle$ and $L_i = \sum_t\ell_{t,i}$. The regret is $L_{\text{alg}} - \min_i L_i$.
- **Stochastic gradient.** For $f(\theta) = \frac1m\sum_{j=1}^m f_j(\theta)$ (one term per training example), the gradient of a uniformly random term, or the average over a random mini-batch, is an **unbiased** estimate of $\nabla f$.

## How it works
* **Newton's method**: At each step, forms the local second-order Taylor approximation and jumps directly to its stationary point (solving $H \Delta x = -\nabla f$ via [LUP decomposition](#/lup_decomposition)). For strictly quadratic objectives, it reaches the exact global optimum in a single iteration.
* **Continuous Hedge**: Starts with uniform expert weights $w_i = 1$. In round $t$, plays mixed distribution $p_t = w / \sum w$, suffers expected loss $\langle p_t, \ell_t \rangle$, and updates $w_i \leftarrow w_i (1 - \varepsilon)^{\ell_{t,i}}$, bounding cumulative loss by $(1 + \varepsilon) \min_i L_i + \frac{\ln N}{\varepsilon}$.
* **Mini-batch SGD**: Deterministically shuffles samples with `crate::common::Rng` each epoch and steps opposite the mini-batch average gradient.

```mermaid
flowchart LR
  Init["Weights w_i = 1"] --> Play["Play p_t = w / sum(w)"]
  Play --> Loss["Observe bounded losses l_{t,i} in [0,1]"]
  Loss --> Update["w_i <- w_i * (1 - eps)^{l_{t,i}}"]
  Update --> Play
```

### Pseudocode
```text
NEWTON-MINIMIZE(∇f, H, x, tol)
  while ‖∇f(x)‖ ≥ tol
      solve H(x)·Δ = −∇f(x)          // LUP; error if H(x) singular
      x = x + Δ
  return x                           // 1-D: x = x − f'(x)/f''(x)

HEDGE(ε)                             // 0 < ε < 1, losses in [0,1]
  w[1..N] = 1
  for t = 1 to T
      p = w / Σ w;  play p;  observe ℓ_t;  pay ⟨p, ℓ_t⟩
      for i = 1..N:  w[i] = w[i]·(1 − ε)^{ℓ_t[i]}

MINIBATCH-SGD(data[1..m], η0, epochs, b)
  θ = 0
  for e = 0 to epochs-1
      shuffle data;  η = η0 / (1 + 0.005·e)          // decaying step, as in the repo
      for each consecutive chunk B of size b
          g = (1/|B|) Σ_{j∈B} ∇f_j(θ);  θ = θ − η·g
```

## Why they work
### Newton: quadratic convergence (1-D)
Let $g = f'$, with $g(x^\ast) = 0$ and $g'(x^\ast) = f''(x^\ast) > 0$. Taylor's theorem with remainder gives
$$0 = g(x^\ast) = g(x_t) + g'(x_t)(x^\ast - x_t) + \tfrac12g''(\xi)(x^\ast - x_t)^2 .$$
Divide by $g'(x_t)$ and rearrange. Using $x_{t+1} = x_t - g(x_t)/g'(x_t)$,
$$x_{t+1} - x^\ast = \frac{g''(\xi)}{2g'(x_t)}\,(x_t - x^\ast)^2 .$$
Near $x^\ast$ the fraction is about the constant $C = \frac{f'''(x^\ast)}{2f''(x^\ast)}$, so $e_{t+1} \approx C e_t^2$. Starting with $|Ce_0| < 1$, the error shrinks doubly exponentially. Reaching accuracy $\varepsilon$ takes $O(\lg\lg(1/\varepsilon))$ steps.

In $d$ dimensions the same argument uses the Hessian. For a quadratic $f(x) = \tfrac12x^TQx - b^Tx$ the model is exact, and one step gives $x_1 = x_0 - Q^{-1}(Qx_0 - b) = Q^{-1}b$.

**Caveat:** the guarantee is local. Far from $x^\ast$, Newton can diverge even on a convex function (Example 2). Practical codes add a line search or damping.

### Hedge: the loss bound
Let $W_t = \sum_iw_{t,i}$, with $W_1 = N$.
1. **Upper bound on $W$.** For $\ell\in[0,1]$, convexity of $a^\ell$ gives $(1-\varepsilon)^\ell \le 1 - \varepsilon\ell$. So $W_{t+1} \le \sum_iw_{t,i}(1-\varepsilon\ell_{t,i}) = W_t(1 - \varepsilon\langle p_t,\ell_t\rangle) \le W_t\,e^{-\varepsilon\langle p_t,\ell_t\rangle}$. Over all rounds, $W_{T+1} \le N e^{-\varepsilon L_{\text{alg}}}$.
2. **Lower bound on $W$.** For every expert $i$, $W_{T+1} \ge w_{T+1,i} = (1-\varepsilon)^{L_i}$.
3. **Combine and take logs:** $L_i\ln(1-\varepsilon) \le \ln N - \varepsilon L_{\text{alg}}$, so
   $$L_{\text{alg}} \le \frac{\ln\frac1{1-\varepsilon}}{\varepsilon}L_i + \frac{\ln N}{\varepsilon} \le (1+\varepsilon)L_i + \frac{\ln N}{\varepsilon}\quad(\varepsilon\le\tfrac12).$$
4. **Tune $\varepsilon$.** Since $L_i \le T$, the regret is at most $\varepsilon T + \ln N/\varepsilon$. The choice $\varepsilon = \sqrt{\ln N/T}$ gives regret $\le 2\sqrt{T\ln N}$. The average regret per round tends to 0.

With 0/1 losses, Hedge is exactly randomised [weighted majority](#/weighted_majority), and its expected mistakes are $(1+\varepsilon)m^\ast + \ln N/\varepsilon$, which beats the deterministic factor 2.

### SGD: unbiased but noisy steps
If $j$ is uniform on $\{1..m\}$, then $\mathbb{E}[\nabla f_j(\theta)] = \frac1m\sum_j\nabla f_j(\theta) = \nabla f(\theta)$. A mini-batch of size $b$ keeps the mean and divides the variance by about $b$.

The noise does not vanish at the optimum, so a fixed step leaves the iterate jittering in a ball around $\theta^\ast$, with size proportional to $\eta$. Decaying steps fix this. For convex, $G$-Lipschitz objectives, $\eta_t \propto 1/\sqrt t$ gives expected error $O(1/\sqrt T)$ on the averaged iterate, the same rate as Analysis 2 in [gradient descent](#/gradient_descent). The payoff is that each step costs $O(bd)$ instead of $O(md)$.

## Worked examples
**Example 1: Newton's digits double.** Minimise $f(x) = e^x - 2x$, so $f' = e^x - 2$, $f'' = e^x$, and $x^\ast = \ln2 \approx 0.693147$. Start at $x_0 = 0$.

| $t$ | $x_t$ | error $x_t - \ln 2$ |
|---|---|---|
| 0 | 0 | $-0.693$ |
| 1 | $0 - (1-2)/1 = 1$ | $3.07\times10^{-1}$ |
| 2 | $1 - (e-2)/e = 2/e \approx 0.735759$ | $4.26\times10^{-2}$ |
| 3 | $0.694042$ | $8.95\times10^{-4}$ |
| 4 | $0.6931476$ | $4.0\times10^{-7}$ |
| 5 | $0.69314718056003$ | $8.0\times10^{-14}$ |

Here $C = f'''/(2f'') = \tfrac12$. Check: $\tfrac12(4.26\times10^{-2})^2 = 9.1\times10^{-4}$, $\tfrac12(8.95\times10^{-4})^2 = 4.0\times10^{-7}$, and $\tfrac12(4.0\times10^{-7})^2 = 8\times10^{-14}$. ✓

**Example 2: Newton diverging on a convex function.** For $f(x) = \sqrt{1+x^2}$ (smooth and strictly convex, minimum at 0), $f'/f'' = x(1+x^2)$, so the Newton step is $x \mapsto -x^3$.
- From $x_0 = 0.5$: $-0.125$, $0.00195$, $-7.5\times10^{-9}$. That is convergence, even cubic here.
- From $x_0 = 2$: $-8$, $512$, $-1.3\times10^8$. That is divergence.

Gradient descent with $\eta \le 1/L = 1$ would converge from both.

**Example 3: Hedge, three experts, $\varepsilon = \tfrac12$.** The loss rows are $(0,1,0.5)$, $(1,0,0.5)$, $(0,1,0.5)$, $(0,1,0.5)$.

```text
t  p (A, B, C)               losses        expected loss
1  (.3333, .3333, .3333)     (0, 1, .5)    .5
2  (.4531, .2265, .3204)     (1, 0, .5)    .6133      // w = (1, .5, .7071)
3  (.3333, .3333, .3333)     (0, 1, .5)    .5         // w = (.5, .5, .5)
4  (.4531, .2265, .3204)     (0, 1, .5)    .3867
total L_alg = 2.0;  expert totals A = 1, B = 3, C = 2
```
The bound $(1+\varepsilon)\cdot1 + \ln3/\varepsilon = 1.5 + 2.197 = 3.697 \ge 2.0$ holds. The final distribution $(0.571, 0.143, 0.286)$ already favours expert A. These values match the repo's `hedge`.

**Example 4: one SGD step is right on average.** Data $(0,1), (1,3), (2,4), (3,4)$, model $\theta_0 + \theta_1x$, starting at $\theta = 0$. The per-example gradients $x_j\cdot(\theta^Tx_j - y_j)$, with $x_j = (1, x)$, are $(-1,0)$, $(-3,-3)$, $(-4,-8)$ and $(-4,-12)$. Their average, $(-3,-5.75)$, is exactly the full gradient. A single step on example 3 with $\eta = 0.1$ moves to $(0.4, 0.8)$; the full-gradient step moves to $(0.3, 0.575)$.

## Complexity
* **Newton step**: $O(d^3)$ per step in $d$ dimensions, with quadratic local convergence rate (far fewer iterations than first-order GD).
* **Hedge**: $O(N)$ per round, regret $O(\sqrt{T \ln N})$ with optimal $\varepsilon$.
* **Mini-batch SGD**: $O(b d)$ per update step for batch size $b$.

Newton also needs $O(d^2)$ memory for the Hessian, plus the cost of computing it. Hedge uses $O(N)$ memory. One SGD epoch costs $O(md)$, the same as one full-gradient step, but it makes $m/b$ updates.

## When to use it
Use Newton's method when Hessians are cheap and high accuracy is required quickly, Hedge for online portfolio/expert allocation over continuous losses, and SGD when datasets are too large for full-batch gradients.

## In this implementation
Verifies quadratic convergence of 1D/ND Newton, the exact $(1+\varepsilon) L^* + \frac{\ln N}{\varepsilon}$ Hedge loss bound across 40 randomized runs, and SGD convergence matching `gradient_descent::linear_regression`.

Details from the Python mirror:
- `newton_minimize_1d` raises `ValueError` on a (near-)zero second derivative.
- `newton_minimize` solves $H\Delta = -\nabla f$ with a private LUP routine and raises on a singular Hessian.
- `hedge(losses, eps)` requires $0<\varepsilon<1$ and returns `(learner_expected_loss, best_expert_loss, final_probs)`.
- `sgd_linear_regression` shuffles with `Rng(seed)` every epoch, uses $\eta_e = \eta/(1 + 0.005e)$, and clamps the batch size to $[1, m]$.

## Exam traps
- **Newton's quadratic convergence is local.** Example 2 diverges on a convex function. It also needs $f''(x^\ast) \ne 0$ (respectively $H$ nonsingular).
- **Newton for minimisation is not Newton for roots of $f$.** It finds roots of $f'$, i.e. stationary points, which may be maxima or saddles if $f$ is not convex.
- **Hedge's bound needs losses in $[0,1]$** and $\varepsilon \le \tfrac12$ for the $(1+\varepsilon)$ form. The regret is against the best *single* expert in hindsight.
- **Hedge plays a distribution.** Its guarantee is on *expected* loss.
- **A fixed SGD step size does not converge exactly.** Decay $\eta_t$ or average the iterates. An unbiased gradient does not mean low variance.

## Practice problems
1. Apply Newton's method to minimise $f(x) = x^4/4 - x$ from $x_0 = 2$. Give three iterates and identify the convergence rate.
   **Solution.** $f' = x^3 - 1$ and $f'' = 3x^2$, so $x \leftarrow x - (x^3-1)/(3x^2)$.
   - $x_1 = 2 - 7/12 \approx 1.41667$
   - $x_2 \approx 1.11053$
   - $x_3 \approx 1.01064$
   - $x_4 \approx 1.000112$

   The errors $0.417, 0.111, 0.0106, 0.000112$ roughly square each time. This is quadratic convergence, with $C = f'''(1)/(2f''(1)) = 6/6 = 1$: for example, $0.0106^2 \approx 0.000112$.
2. Show that one Newton step minimises $f(x) = \tfrac12x^TQx - b^Tx$ ($Q$ SPD) exactly from any start, and compare with gradient descent.
   **Solution.** $\nabla f = Qx - b$ and $H = Q$, so $x_1 = x_0 - Q^{-1}(Qx_0 - b) = Q^{-1}b = x^\ast$. Gradient descent needs $O(\kappa\ln(1/\varepsilon))$ steps, where $\kappa = \lambda_{\max}/\lambda_{\min}$. Newton pays $O(d^3)$ once.
3. With $N = 100$ experts and $T = 10\,000$ rounds, which $\varepsilon$ should Hedge use, and what regret is guaranteed?
   **Solution.** $\varepsilon = \sqrt{\ln N/T} = \sqrt{4.605/10^4} \approx 0.0215$. The regret is at most $2\sqrt{T\ln N} = 2\sqrt{46\,052} \approx 429$, which is about $0.043$ per round.
4. Prove that the mini-batch gradient $\frac1b\sum_{j\in B}\nabla f_j$ is unbiased when $B$ is a uniformly random size-$b$ subset.
   **Solution.** Each index lies in $B$ with probability $b/m$. By linearity of expectation, $\mathbb{E}\big[\frac1b\sum_{j\in B}\nabla f_j\big] = \frac1b\sum_{j=1}^m\frac bm\nabla f_j = \frac1m\sum_j\nabla f_j = \nabla f$.
5. In Hedge with $\varepsilon = 0.5$, the weights before a round are $(1, 1)$ and the losses are $(0.2, 1)$. Give the expected loss paid, and the next round's distribution.
   **Solution.** $p = (0.5, 0.5)$, so the learner pays $0.5(0.2) + 0.5(1) = 0.6$. The new weights are $(0.5^{0.2}, 0.5^{1}) = (0.8706, 0.5)$, so $p' = (0.8706, 0.5)/1.3706 = (0.635, 0.365)$.
