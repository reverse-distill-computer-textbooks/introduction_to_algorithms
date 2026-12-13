# Machine Learning

## Introduction
Introduced brand-new in the **4th edition of CLRS (2022, Ch. 33)**, Machine Learning bridges classical algorithm analysis with modern data science. Rather than treating ML as black-box library calls, CLRS focuses on the **algorithmic heart** of three foundational paradigms: **unsupervised clustering**, **online prediction from experts**, and **continuous optimization by gradient / Newton methods**—complete with explicit convergence and regret proofs!

## What Problem Is It Solving?
- **Group unlabeled points into $k$ clusters:** Partition $n$ vectors into $k$ cohesive groups minimizing squared distance to cluster centers ([k-Means / Lloyd's Algorithm](#/k_means)).
- **Learn online from competing advisors ("experts"):** Predict outcomes sequentially while making almost as few mistakes as the best single expert in hindsight ([Weighted-Majority Algorithm](#/weighted_majority), [Hedge Multiplicative Weights](#/newton_hedge_sgd)).
- **Minimize smooth loss functions $f(w)$:** Iteratively adjust model parameters $w$ toward a minimum when solving $\nabla f(w) = 0$ directly is too huge or non-linear ([Gradient Descent](#/gradient_descent), [Newton's Method & Stochastic Gradient Descent (SGD)](#/newton_hedge_sgd)).

```mermaid
flowchart TD
  ML{"ML Problem Type"} -->|Unlabeled data grouping| KM["k-Means (Lloyd): O(t·n·k·d)\nLocal minimum, depends on init"]
  ML -->|Sequential expert advice| WM["Weighted Majority / Hedge\nMultiplicative weights -> O(√(T ln N)) regret"]
  ML -->|Smooth optimization min f(w)| OPT{"Cost per step vs Steps?"}
  OPT -->|Cheap steps, huge data n| SGD["SGD: O(d) per batch step\nNoisy but scalable"]
  OPT -->|Moderate d, fast local polish| GD["Full Gradient Descent / Newton\nLinear vs Quadratic convergence"]
```

## Algorithms & Trade-Offs

| Algorithm | Cost per Iteration | Convergence / Guarantee | Key Trade-Off |
|---|---|---|---|
| [k-Means (Lloyd's Algorithm)](#/k_means) | $O(n \cdot k \cdot d)$ | Monotonically decreases SSE; finds a **local** minimum (exact k-means is NP-hard!) | Super fast and intuitive alternating assignment/centroid updates, **but** sensitive to initial centroids (`k-means++` helps) and assumes roughly spherical clusters of similar size. |
| [Weighted-Majority](#/weighted_majority) vs. [Hedge](#/newton_hedge_sgd) | $O(N)$ over $N$ experts | Mistake bound $2.41 \cdot (m^* + \lg N)$ vs. $(1+\varepsilon)\text{OPT} + \frac{\ln N}{\varepsilon}$ | Deterministic Weighted Majority predicts deterministically and can suffer $2\times$ mistakes on adversarial ties; **Hedge** maintains a probability distribution over experts and achieves $(1+\varepsilon)$ competitive regret against the best expert! |
| **Full-Batch** [Gradient Descent](#/gradient_descent) vs. [Stochastic GD (SGD)](#/newton_hedge_sgd) | $O(n \cdot d)$ vs. **$O(b \cdot d)$** (mini-batch $b \ll n$) | Deterministic decrease vs. noisy expected descent | Full GD computes the exact gradient over all $n$ training examples—smooth steps, **but** painfully slow when $n = 10^8$. SGD updates on tiny random batches, making massive early progress at the cost of variance near the optimum (needs decaying step size $\eta_t$). |
| [Gradient Descent](#/gradient_descent) vs. [Newton's Method](#/newton_hedge_sgd) | $O(d)$ (first-order) vs. $O(d^3)$ (Hessian inverse) | Linear ($O(\lg(1/\varepsilon))$) vs. **Quadratic** ($O(\lg\lg(1/\varepsilon))$) | Newton uses curvature ($f''(x)$ or Hessian $H^{-1}$) so error digits **double** each step near a strictly convex minimum, **but** building and inverting a $d \times d$ Hessian is impossible when $d = 10^6$ neural-net weights! |

## Quick Rules of Thumb for CS Students
- **Step size $\eta$ makes or breaks GD:** Too small $\implies$ crawls forever; too large $\implies$ overshoots the valley and diverges to $\infty$!
- **Why multiplicative weights beat additive updates:** Halving an expert's weight on every mistake (or multiplying by $e^{-\varepsilon \ell}$) means bad experts vanish exponentially fast (`2^{-m}`), giving $O(\lg N)$ dependence on the number of experts even when $N = 1,000,000$!
- **Look at dimension $d$ vs. sample count $n$:** Large $n$, moderate $d \implies$ **SGD**; huge $d$ $\implies$ first-order **GD/SGD** (never $O(d^3)$ Newton); tiny $d$ needing 15 digits of precision $\implies$ **Newton's Method**.

## Learning outcomes
After working through this chapter you should be able to:
- State the $k$-means objective, run Lloyd's algorithm by hand, prove that its cost never increases and that it terminates, and explain why it finds only a local optimum.
- Define the online experts setting, regret, and the adversary. Prove the weighted-majority mistake bound with the weight-potential argument, and explain why randomisation (Hedge) beats the deterministic factor 2.
- Define convexity, $L$-smoothness and strong convexity, and derive the $O(1/T)$, $O(1/\sqrt T)$ and linear convergence rates of gradient descent. Find the step-size threshold on a quadratic.
- Compare gradient descent, Newton's method and SGD by cost per step and by number of steps, and pick the right one for given $n$ and $d$.

## The unifying theory

### 1. Three learning settings
| Setting | Input | Goal | Guarantee type |
|---|---|---|---|
| Unsupervised clustering ([k-means](#/k_means)) | $n$ unlabeled points, $k$ | low within-cluster squared distance | monotone cost decrease; local optimum; seeding gives $O(\lg k)$ in expectation |
| Online prediction ([weighted majority](#/weighted_majority), [Hedge](#/newton_hedge_sgd)) | a stream of expert advice and outcomes, possibly **adversarial** | few mistakes / low loss relative to the best expert | worst-case **regret** bound, no statistical assumptions |
| Continuous optimisation ([GD](#/gradient_descent), [Newton, SGD](#/newton_hedge_sgd)) | a loss $f(\theta)$, usually an average over training data | find $\theta$ with $f(\theta) - f^\ast \le \varepsilon$ | convergence **rate** under convexity and smoothness |

All three are *iterative improvement* algorithms. Each analysis tracks one scalar quantity that moves monotonically:
- **k-means:** the cost.
- **Experts:** the total weight $W$, a potential.
- **Gradient descent:** $f(x_t)$ or $\lVert x_t - x^\ast\rVert^2$.

This is the same potential-function mindset as amortised analysis.

### 2. Clustering
- **Objective:** $\sum_j\sum_{p\in S_j}\lVert p - \mu_j\rVert^2$.
- **Centroid lemma:** $\sum_{p\in S}\lVert p - z\rVert^2 = \sum_{p\in S}\lVert p - \mu\rVert^2 + |S|\lVert\mu - z\rVert^2$, so the mean is the best center.
- **Lloyd is alternating (coordinate) minimisation.** Fix the centers and optimise the assignment, which is the nearest center. Fix the assignment and optimise the centers, which are the means. Neither step can increase the cost. The number of partitions is finite, so it terminates, at a fixed point that may be far from optimal.
- **Exact $k$-means is NP-hard,** so the guarantees are local, or come from approximation seeding (k-means++, $O(\lg k)$ in expectation).
- **Per iteration** $\Theta(nkd)$. The worst-case iteration count is exponential, but small in practice.

### 3. Online learning with experts
- **Regret** $= (\text{learner's loss}) - \min_i(\text{expert } i\text{'s loss})$. The comparison is with the best *fixed* expert chosen in hindsight.
- **Potential argument template:**
  - (i) the potential starts at $W_1 = n$;
  - (ii) every learner mistake (or unit of expected loss) multiplies it by at most a constant below 1;
  - (iii) it is always at least the best expert's weight;
  - (iv) take logarithms.
- **Weighted majority (deterministic):** $m \le 2(1+\varepsilon)m^\ast + \frac{2\ln n}{\varepsilon}$. The factor 2 is forced by a two-expert adversary.
- **Halving (a perfect expert exists, $\varepsilon = 1$):** $m \le \lg n$, and this is tight.
- **Hedge (randomised, losses in $[0,1]$):** $L_{\text{alg}} \le (1+\varepsilon)L^\ast + \frac{\ln n}{\varepsilon}$. Tuning $\varepsilon = \sqrt{\ln n/T}$ gives regret $\le 2\sqrt{T\ln n}$. The dependence on $n$ is only **logarithmic**.

### 4. Convex optimisation
- **Convex** means $f(y) \ge f(x) + \nabla f(x)^T(y-x)$, so every stationary point is a global minimum.
- **$L$-smooth** means $f(y) \le f(x) + \nabla f(x)^T(y-x) + \tfrac L2\lVert y-x\rVert^2$.
- **$\mu$-strongly convex** adds $+\tfrac\mu2\lVert y-x\rVert^2$ to the convex lower bound.

| Method | Step | Cost per step | Rate |
|---|---|---|---|
| GD, convex + $L$-smooth, $\eta = 1/L$ | $x - \eta\nabla f$ | one full gradient ($\Theta(md)$ for $m$ examples) | $f(x_T) - f^\ast \le \frac{L\lVert x_0-x^\ast\rVert^2}{2T}$ |
| GD, convex + $G$-Lipschitz, $\eta = \frac{R}{G\sqrt T}$ | same, average the iterates | same | $\frac{RG}{\sqrt T}$ |
| GD, $\mu$-strongly convex + $L$-smooth | same | same | $(1-\mu/L)^t$: linear, $O(\kappa\ln\frac1\varepsilon)$ steps |
| Projected GD | $\Pi_K(x - \eta\nabla f)$ | + a projection | same as unconstrained |
| Newton | $x - H^{-1}\nabla f$ | $O(d^3)$ + Hessian | quadratic **near** $x^\ast$: $O(\lg\lg\frac1\varepsilon)$ steps |
| SGD / mini-batch | $x - \eta_t\,\hat g$, with $\mathbb{E}\hat g = \nabla f$ | $O(bd)$ | $O(1/\sqrt T)$ in expectation with decaying $\eta_t$ |

**Quadratics explain the step size.** For $f = \tfrac12x^TQx - b^Tx$, the error component along eigenvalue $\lambda$ is multiplied by $1 - \eta\lambda$ each step. So GD converges iff $\eta < 2/\lambda_{\max}$. The best fixed $\eta$ is $2/(\lambda_{\min}+\lambda_{\max})$, giving rate $\frac{\kappa-1}{\kappa+1}$.

**Least squares** is the bridge to the [Matrix Operations](#/least_squares) chapter: GD on $\frac1{2m}\lVert X\theta - y\rVert^2$ converges to the normal-equation solution.

```mermaid
flowchart LR
  POT["Potential-function analysis"] --> KM["k-means: cost ↓ each half-step"]
  POT --> WM["Weighted majority: W shrinks on mistakes"]
  WM --> HD["Hedge: randomised, (1+ε) regret"]
  POT --> GD["Gradient descent: f(x_t) ↓, distance ↓"]
  GD --> PGD["Projected GD (constraints)"]
  GD --> SGD["SGD: unbiased noisy gradient"]
  GD --> NT["Newton: curvature, quadratic local rate"]
  GD --> LS["Least squares / normal equations"]
```

### 5. Two proofs side by side: why the potential method works
The experts proofs and the gradient-descent proofs have the same three-line skeleton. Learn it once.

```text
                     Weighted majority / Hedge                 Gradient descent (convex, L-smooth)
potential            Φ_t = ln W_t  (total weight)              Φ_t = ‖x_t − x*‖²  (distance to optimum)
per-step change      Φ_{t+1} ≤ Φ_t − ε·(loss paid in round t)  Φ_{t+1} ≤ Φ_t − 2η·(f(x_{t+1}) − f*)
                       (for WM: Φ drops by ≥ ln(1/(1−ε/2))
                        per learner mistake)
boundary facts       Φ_1 = ln n,  Φ_{T+1} ≥ L* ln(1−ε)          Φ_0 = ‖x0 − x*‖²,  Φ_T ≥ 0
telescope            ε·L_alg ≤ ln n + L*·ln(1/(1−ε))            2η·Σ_t (f(x_t) − f*) ≤ ‖x0 − x*‖²
conclusion           L_alg ≤ (1+ε)L* + ln n/ε                   f(x_T) − f* ≤ ‖x0 − x*‖²/(2ηT)
```
In both columns the algorithm pays for its loss (mistakes, or excess function value) out of a bounded budget of potential. The comparator (the best expert, or $x^\ast$) bounds how far the potential can fall.

Lloyd's algorithm uses the simplest version: the potential is the cost itself, which is bounded below by 0 and never increases. That proves termination, but because the potential can stall at any fixed point, it gives no approximation ratio.

### 6. Choosing a method
- **Unlabeled data, want groups:** k-means (Lloyd + k-means++). Run several seeds and keep the lowest cost.
- **Sequential decisions, no model of the data:**
  - you must commit to a definite answer each round: weighted majority, with factor $2(1+\varepsilon)$;
  - you may randomise, or losses are fractional: Hedge, with factor $(1+\varepsilon)$;
  - a perfect expert is known to exist: halving, with $\lg n$ mistakes.
- **Smooth loss, $d$ small (up to a few thousand), high accuracy:** Newton, with damping. The quadratic rate is worth the $O(d^3)$ steps.
- **Smooth loss, $d$ large, $m$ moderate:** full gradient descent with $\eta \approx 1/L$, or the closed form for least squares.
- **$m$ huge:** mini-batch SGD with a decaying step size.
- **Constraints (a box, a ball, a simplex):** projected GD. The rates are unchanged because projection onto a convex set is non-expansive.

## Common mistakes / exam traps
- **Claiming Lloyd's algorithm finds the optimal clustering.** It finds a local optimum, and the problem is NP-hard.
- **Picking $k$ by minimising the cost.** The optimal cost decreases in $k$ and reaches 0 at $k = n$.
- **Getting the shrink factor wrong in weighted majority.** It is $(1-\varepsilon/2)$ per **learner** mistake, not per expert mistake, and only the wrong experts are penalised.
- **Expecting a deterministic algorithm to beat $2m^\ast$** against an adversary. Hedge's $(1+\varepsilon)$ bound is for **expected** loss.
- **Mixing $\ln$ and $\lg$** in the bounds: $2\ln n/\varepsilon$ versus $2.41(m^\ast + \lg n)$.
- **Using the wrong GD threshold.** GD diverges for $\eta > 2/L$, not $\eta > 1/L$. The clean monotone-decrease proof uses $\eta \le 1/L$.
- **Quoting the $O(1/\sqrt T)$ rate for the last iterate** of non-smooth GD. It is proved for the average.
- **Treating Newton's quadratic convergence as global.** It is local, and Newton can diverge on a convex function.
- **Comparing algorithms by iteration count alone.** Cost per iteration matters too: Newton $O(d^3)$, GD $O(md)$, SGD $O(bd)$.

## Cheat sheet
```text
k-means cost      Σ_j Σ_{p∈S_j} ‖p − μ_j‖²;  Lloyd: assign → mean; Θ(nkd)/iter; local optimum
centroid lemma    Σ‖p − z‖² = Σ‖p − μ‖² + |S|·‖μ − z‖²
k-means++         next center ∝ D(p)²;  E[cost] = O(lg k)·OPT
weighted majority w_i ← (1−ε) w_i if wrong;  m ≤ 2(1+ε) m* + 2 ln n / ε
                  exact: m ≤ (m* ln(1/(1−ε)) + ln n) / ln(1/(1−ε/2));  ε=1/2: 2.41(m* + lg n)
halving           m ≤ lg n (perfect expert);  deterministic lower bound m ≥ 2 m*
Hedge             p_t = w/Σw;  w_i ← w_i (1−ε)^{ℓ_i};  L ≤ (1+ε) L* + ln n / ε;  regret ≤ 2√(T ln n)
GD                x ← x − η∇f;  η ≤ 1/L: f(x_T) − f* ≤ L‖x0 − x*‖²/(2T)
                  Lipschitz G, ‖x0 − x*‖ ≤ R, η = R/(G√T): f(avg) − f* ≤ RG/√T
                  strongly convex: error × (1 − μ/L) per step;  quadratic: converge iff η < 2/λmax
Newton            x ← x − f'(x)/f''(x)  (or H⁻¹∇f);  e_{t+1} ≈ (f'''/(2f'')) e_t²
SGD               E[∇f_j] = ∇f;  O(bd)/step;  decay η_t (e.g. ∝ 1/√t)
```

## Practice problems
1. **Lloyd by hand.** Cluster $(1,1), (2,1), (4,3), (5,4)$ with $k = 2$ and initial centers $(1,1)$ and $(2,1)$. Give each iteration's assignment and cost.
   **Solution.**
   - Iteration 0: $(1,1)$ goes to $c_0$; the other three go to $c_1 = (2,1)$. Cost: $0 + 0 + 8 + 18 = 26$. The new centers are $(1,1)$ and $(\tfrac{11}3, \tfrac83)$, giving cost $\tfrac{84}9 \approx 9.33$.
   - Iteration 1: $(2,1)$ moves to $c_0$, since $1 < \tfrac{50}9$. Cost: $1 + \tfrac29 + \tfrac{32}9 = \tfrac{43}9 \approx 4.78$. The new centers are $(1.5, 1)$ and $(4.5, 3.5)$, giving cost $1.5$.
   - Iteration 2: no change, so stop with cost $1.5$. The cost sequence $26, 9.33, 4.78, 1.5$ is non-increasing, as the theory requires.
2. **Centroid lemma.** A cluster of 50 points has squared-distance sum $120$ to its mean. A buggy update places its center $0.4$ away from the mean. What is the cluster's cost now?
   **Solution.** $120 + 50(0.4)^2 = 120 + 8 = 128$.
3. **A lower bound for learning with a perfect expert.** Show that with $n = 2^k$ experts, one of which is guaranteed perfect, any deterministic learner can be forced into $k = \lg n$ mistakes. So halving is optimal.
   **Solution.** Label the experts by the $k$-bit strings, and let expert $s$ predict bit $s_t$ in round $t \le k$ (and anything after). In each round $t \le k$ the adversary declares $y_t = 1 - \hat y_t$, so the learner errs $k$ times. The expert whose string equals $(y_1, \dots, y_k)$ is perfect, so the promise is kept.
4. **Comparing the WM bounds.** For $n = 64$, $m^\ast = 5$ and $\varepsilon = \tfrac12$, compute the simplified bound $2(1+\varepsilon)m^\ast + 2\ln n/\varepsilon$ and the exact bound $\frac{m^\ast\ln2 + \ln n}{\ln(4/3)}$.
   **Solution.** Simplified: $15 + 4\ln64 = 15 + 16.64 = 31.6$. Exact: $(5(0.6931) + 4.1589)/0.28768 = 7.6246/0.28768 \approx 26.5$. Equivalently, $2.41(5 + 6) = 26.5$. The exact form is tighter, so the learner errs at most 26 times.
5. **Tuning Hedge.** With $n = 10$ experts, losses in $[0,1]$ and $T = 1000$ rounds, choose $\varepsilon$ and bound the regret. What is the average regret per round?
   **Solution.** $\varepsilon = \sqrt{\ln10/1000} = \sqrt{0.0023026} \approx 0.048$. The regret is at most $2\sqrt{1000\ln10} \approx 96.0$, about $0.096$ per round. It shrinks like $1/\sqrt T$ as $T$ grows.
6. **Step size on a quadratic.** For $f(x,y) = \tfrac12(x^2 + 9y^2)$, find the divergence threshold, the best fixed step, its rate, and one step from $(1,1)$.
   **Solution.** The eigenvalues are $1$ and $9$.
   - GD converges iff $\eta < 2/9 \approx 0.222$.
   - The best step is $\eta = 2/(1+9) = 0.2$, with rate $(9-1)/(9+1) = 0.8$.
   - From $(1,1)$: $x \leftarrow (1 - 0.2)\cdot1 = 0.8$ and $y \leftarrow (1 - 1.8)\cdot1 = -0.8$. Both components shrink by a factor of $0.8$ in magnitude.
7. **Iterations under strong convexity.** For a $\mu$-strongly convex, $L$-smooth $f$ with $\kappa = L/\mu = 100$, GD with $\eta = 1/L$ satisfies $\lVert e_t\rVert^2 \le (1 - 1/\kappa)^t\lVert e_0\rVert^2$. How many steps reduce $\lVert e\rVert^2$ by a factor $10^6$?
   **Solution.** We need $(0.99)^t \le 10^{-6}$, i.e. $t \ge \ln(10^6)/(-\ln0.99) = 13.8155/0.01005 \approx 1374.6$, so $t = 1375$. This is roughly $\kappa\ln(10^6)$, in line with $O(\kappa\ln(1/\varepsilon))$.
8. **Newton as the Babylonian square root.** Apply Newton's method to minimise $f(x) = x^3/3 - 2x$ on $x > 0$, starting from $x_0 = 1$.
   **Solution.** $f' = x^2 - 2$ and $f'' = 2x$, so $x \leftarrow x - \frac{x^2-2}{2x} = \tfrac12(x + 2/x)$. The iterates are $1 \to 1.5 \to 1.416667 \to 1.414216$, against $\sqrt2 = 1.414214$. The errors are $0.086, 0.0025, 2.1\times10^{-6}$: quadratic convergence.
9. **SGD versus full GD cost.** You have $m = 10^7$ examples and $d = 100$ features. Compare the cost of one full-gradient step, one mini-batch step with $b = 100$, and one SGD epoch.
   **Solution.**
   - A full gradient costs $md = 10^9$ multiply–adds.
   - A mini-batch step costs $bd = 10^4$.
   - One epoch is $m/b = 10^5$ mini-batch steps, for $10^5\cdot10^4 = 10^9$ total, the same as one GD step.

   But the epoch makes $10^5$ parameter updates instead of 1. That is why SGD makes rapid early progress on large data.
10. **Which guarantee applies?** For each, name the algorithm and bound: (a) you must output a definite yes/no each day, and stock moves may be chosen adversarially; (b) you may randomise between 20 trading strategies with fractional losses; (c) you want 12-digit accuracy minimising a smooth, strictly convex 5-parameter function; (d) you are fitting a linear model to $10^9$ examples.
    **Solution.**
    - (a) Deterministic weighted majority, with $m \le 2(1+\varepsilon)m^\ast + 2\ln n/\varepsilon$. No deterministic method beats $2m^\ast$.
    - (b) Hedge, with $L \le (1+\varepsilon)L^\ast + \ln20/\varepsilon$, or regret $2\sqrt{T\ln20}$.
    - (c) Newton's method (with damping far from the optimum). $d = 5$ makes $O(d^3)$ trivial, and the quadratic rate gives 12 digits in a few steps.
    - (d) Mini-batch SGD with a decaying step, at $O(bd)$ per step. Full GD or the normal equations need $\Theta(md)$ or $\Theta(md^2)$ work per step or per solve.
