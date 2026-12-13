# Weighted-Majority Algorithm

## What it is
In **online learning with expert advice**, in each round `n` experts predict a binary outcome (rain tomorrow? stock up?), the learner makes its own prediction, and then the truth is revealed. The learner has no model of the world — it only wants to make **not many more mistakes than the best expert in hindsight**. The 4th edition's second ML topic is the *weighted-majority* algorithm (Littlestone & Warmuth, 1994).

**Formal setting.** There are rounds $t = 1, \dots, T$ and experts $1..n$.
1. In round $t$, each expert $i$ announces a prediction $x_{t,i} \in \{0,1\}$.
2. The learner announces $\hat y_t$.
3. The outcome $y_t$ is revealed.

Let $m$ be the learner's number of mistakes ($\hat y_t \ne y_t$), $m_i$ the mistakes of expert $i$, and $m^\ast = \min_i m_i$. Nothing is assumed about how outcomes are generated: they may be chosen by an **adversary** who sees the algorithm. The quantity $m - m^\ast$ is the learner's **regret**.

## How it works
Keep a weight `wᵢ` per expert (initially 1). Each round:
1. Predict the outcome with the greater **total weight** of experts voting for it.
2. After seeing the outcome, multiply the weight of every expert that was **wrong** by `1 − ε` (`0 < ε ≤ ½`).

**Analysis (mistake bound).** Let `W` be the total weight, initially `n`. Each learner mistake means experts holding at least half of `W` were wrong, so `W` shrinks by a factor `≤ 1 − ε/2`. After `m` mistakes `W ≤ n(1 − ε/2)^m`. On the other side the best expert, with `m*` mistakes, retains weight `(1−ε)^{m*}`, so `(1−ε)^{m*} ≤ n(1 − ε/2)^m`. Taking logarithms:

`m ≤ 2(1+ε)·m* + (2 ln n)/ε`.

```mermaid
flowchart LR
  E["experts' predictions"] --> V["weighted vote → learner's guess"]
  V --> T["truth revealed"]
  T --> U["wrong experts: w ← (1−ε)·w"] --> E
```
The additive term grows only logarithmically in the number of experts — you can afford to consult thousands of them.

### Pseudocode
```text
WEIGHTED-MAJORITY(n, ε)                  // 0 < ε ≤ 1/2
  w[1..n] = 1
  for t = 1 to T
      receive predictions x[t][1..n]
      W1 = Σ_{i: x[t][i]=1} w[i];  W0 = Σ_{i: x[t][i]=0} w[i]
      predict ŷ = 1 if W1 ≥ W0 else 0
      receive outcome y[t]
      for each i with x[t][i] ≠ y[t]:  w[i] = (1 − ε)·w[i]
```

## Correctness: the mistake bound in full
Let $W_t$ be the total weight before round $t$, so $W_1 = n$.

1. **Every learner mistake shrinks $W$.** If the learner errs, the experts on the wrong side hold at least $W_t/2$ of the weight, and all of it is multiplied by $1-\varepsilon$. So $W_{t+1} \le W_t\big(\tfrac12 + \tfrac12(1-\varepsilon)\big) = W_t(1 - \varepsilon/2)$. In rounds without a learner mistake, $W$ still does not increase. Hence $W_{T+1} \le n(1-\varepsilon/2)^m$.
2. **The best expert keeps weight.** Its final weight is $(1-\varepsilon)^{m^\ast} \le W_{T+1}$.
3. **Take logarithms.** From $(1-\varepsilon)^{m^\ast} \le n(1-\varepsilon/2)^m$:
   $$m \le \frac{m^\ast\ln\frac1{1-\varepsilon} + \ln n}{\ln\frac1{1-\varepsilon/2}} .$$
   This exact form is the sharpest. For $\varepsilon = \tfrac12$ it is $\frac{m^\ast\ln2 + \ln n}{\ln(4/3)} \approx 2.41\,(m^\ast + \lg n)$.
4. **Simplify.** Use $\ln\frac1{1-x} \ge x$ for the denominator, and $\ln\frac1{1-x} \le x + x^2$ for $0 \le x \le \tfrac12$ in the numerator:
   $$m \le \frac{(\varepsilon+\varepsilon^2)m^\ast + \ln n}{\varepsilon/2} = 2(1+\varepsilon)m^\ast + \frac{2\ln n}{\varepsilon}.$$

**Choosing $\varepsilon$.** If $m^\ast$ is known, $\varepsilon = \sqrt{\ln n/m^\ast}$ (capped at $\tfrac12$) gives $m \le 2m^\ast + 4\sqrt{m^\ast\ln n}$.

**Special case: the halving algorithm.** If some expert is known to be perfect, set $\varepsilon = 1$ (discard wrong experts) and take the majority of the survivors. Each learner mistake at least halves the number of survivors, and the perfect expert always survives. So $m \le \lfloor\lg n\rfloor$.

**The factor 2 is unavoidable for deterministic learners.** Take two experts: one always says 0, the other always says 1. The adversary knows the deterministic rule and declares the outcome opposite to $\hat y_t$, so the learner errs in all $T$ rounds. In every round exactly one expert is wrong, so $m_1 + m_2 = T$ and $m^\ast \le T/2$. Hence $m \ge 2m^\ast$.

**Randomisation beats it.** Predict 1 with probability $W_1/W$. The expected number of mistakes is then at most $(1+\varepsilon)m^\ast + \frac{\ln n}{\varepsilon}$. This is the 0/1-loss case of [Hedge](#/newton_hedge_sgd).

## Worked examples
**Example 1: three experts, $\varepsilon = \tfrac12$, six rounds.** Expert A always says 1. Expert B always says 0. Expert C alternates $0,1,0,1,0,1$. The outcomes are $1,0,1,1,0,1$. Ties go to 1.

```text
t  w(A,B,C)            weight for 1   weight for 0   guess  truth  learner
1  1     1     1       1    (A)       2    (B,C)     0      1      MISTAKE
2  1     .5    .5      1.5  (A,C)     .5   (B)       1      0      MISTAKE
3  .5    .5    .25     .5   (A)       .75  (B,C)     0      1      MISTAKE
4  .5    .25   .125    .625 (A,C)     .25  (B)       1      1      ok
5  .5    .125  .125    .5   (A)       .25  (B,C)     1      0      MISTAKE
6  .25   .125  .125    .375 (A,C)     .125 (B)       1      1      ok
final weights (.25, .0625, .125)
```
Expert mistakes: A wrong in rounds 2 and 5 ($m_A = 2$), B 4 times, C 3 times, so $m^\ast = 2$. The learner made $m = 4$ mistakes.
- Simplified bound: $2(1.5)(2) + 2\ln3/0.5 \approx 6 + 4.39 = 10.39$.
- Exact form: $(2\ln2 + \ln3)/\ln(4/3) \approx 8.64$.

Both hold. The run was reproduced with the repo's `weighted_majority`.

**Example 2: halving with a perfect expert.** Take 8 experts, one of them always right.
- At the first learner mistake, at least 4 experts were wrong and are discarded, leaving at most 4.
- The next mistake leaves at most 2, and the next at most 1, which must be the perfect expert.
- After that the learner copies the perfect expert and never errs again.

So $m \le 3 = \lg 8$, however long the sequence.

## Complexity
`O(n)` time per round.

Space is $O(n)$ for the weights. For very long sequences the weights can underflow; renormalise them occasionally, or store $\log w_i$. Because the bound depends on $n$ only through $\ln n$, consulting $10^6$ experts costs just $\ln 10^6 \approx 13.8$ in the additive term.

## When to use it
Ensemble prediction, boosting (AdaBoost is a multiplicative-weights relative), online portfolio selection, adaptive game playing, and algorithm selection. A randomised variant (follow an expert drawn ∝ weight) improves the factor 2 to `1+ε`.

The same multiplicative-weights idea solves zero-sum games approximately, approximates LP feasibility, and drives [Hedge](#/newton_hedge_sgd) for real-valued losses.

## In this implementation
The bound is asserted on 100 random experiment configurations for `ε ∈ {0.5, 0.25, 0.1}`, and a perfect expert is shown to dominate the weight vector almost immediately.

In the Python mirror:
- `weighted_majority(predictions, outcomes, eps)` returns `(learner_mistakes, best_expert_mistakes, final_weights)`.
- Ties are predicted as `True`.
- `mistake_bound` evaluates $2(1+\varepsilon)m^\ast + 2\ln n/\varepsilon$.

## Exam traps
- **Which experts are penalised:** only the wrong ones. The weight of the *learner's* side does not matter.
- **"$W$ shrinks by $1-\varepsilon/2$"** holds only in rounds where the **learner** errs. Other rounds may shrink it less.
- **Natural log versus $\lg$:** the $2\ln n/\varepsilon$ form uses $\ln$. The $2.41(m^\ast + \lg n)$ form uses $\lg$.
- **The deterministic factor 2 is tight** (two-expert adversary). Only randomised prediction reaches $1+\varepsilon$, and only **in expectation**.
- **No probabilistic assumptions on the data:** the guarantee is worst-case over every outcome sequence.

## Practice problems
1. With $n = 1000$ experts, $\varepsilon = 0.25$ and a best expert with $m^\ast = 10$ mistakes, bound the learner's mistakes.
   **Solution.** $2(1.25)(10) + 2\ln1000/0.25 = 25 + 8(6.908) \approx 80.3$.
2. Prove the halving algorithm's bound $m \le \lg n$ when a perfect expert exists.
   **Solution.** Let $N_t$ be the number of experts with no mistakes so far, so $N_1 = n$. Predict with their majority. On a learner mistake, at least half of them were wrong and are removed, so $N_{t+1} \le N_t/2$. The perfect expert is never removed, so $N_t \ge 1$. After $m$ mistakes, $1 \le n/2^m$, so $m \le \lg n$.
3. Show that every deterministic expert algorithm can be forced to make $m \ge 2m^\ast$ mistakes.
   **Solution.** Use two constant experts (always 0 and always 1), and let the adversary pick $y_t = 1 - \hat y_t$, which it can compute because the algorithm is deterministic. Then $m = T$. Exactly one expert errs per round, so $m_0 + m_1 = T$ and $m^\ast \le T/2 = m/2$.
4. Suppose $m^\ast = 100$ and $n = 1000$. Choose $\varepsilon$ to minimise $2(1+\varepsilon)m^\ast + 2\ln n/\varepsilon$, and give the resulting bound.
   **Solution.** Differentiate: $2m^\ast - 2\ln n/\varepsilon^2 = 0$, so $\varepsilon = \sqrt{\ln n/m^\ast} = \sqrt{6.908/100} \approx 0.263$, which is at most $\tfrac12$. The bound is $2m^\ast + 4\sqrt{m^\ast\ln n} \approx 200 + 105.1 = 305.1$, compared with $300 + 27.6 \approx 327.6$ at $\varepsilon = 0.5$.
5. In Example 1, what would the learner have predicted in round 3 if ties were broken toward 0 instead, and would the mistake count change?
   **Solution.** In round 3 the weights for 1 and 0 are $0.5$ and $0.75$, which is not a tie, so the guess is still 0. No round in the trace is an exact tie (round 1 is $1$ versus $2$). The run is identical, with $m = 4$.
