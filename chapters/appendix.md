# Appendix: Mathematical Background

The tools every analysis in the book uses. Look here when a step in a proof is unclear.

## A Summations

- Arithmetic: `1 + 2 + … + n = n(n+1)/2`.
- Geometric: `1 + x + … + x^n = (x^(n+1) - 1)/(x - 1)`; if |x| < 1 the infinite sum is `1/(1-x)`.
- Harmonic: `H_n = ln n + O(1)`.
- Squares: `n(n+1)(2n+1)/6`.
- Telescoping: `Σ (a_k - a_{k-1}) = a_n - a_0`.

**Bounding:** replace terms by a maximum, compare with a geometric series, split the range, or use an integral.

```python
from fractions import Fraction
import math

n = 100
assert sum(range(1, n + 1)) == n * (n + 1) // 2
assert sum(k * k for k in range(1, n + 1)) == n * (n + 1) * (2 * n + 1) // 6
assert sum(Fraction(1, k * (k + 1)) for k in range(1, n)) == 1 - Fraction(1, n)
assert math.log(n + 1) <= sum(1 / k for k in range(1, n + 1)) <= math.log(n) + 1
assert sum(k / 2**k for k in range(200)) == 2
```

## B Sets, Etc.

**Sets** and their operations; `|A ∪ B| = |A| + |B| - |A ∩ B|`. **Relations:** reflexive, symmetric, transitive give an **equivalence**; reflexive, antisymmetric, transitive a **partial order** (a DAG's reachability). **Functions:** injective, surjective, bijective. **Pigeonhole:** more items than boxes forces a repeat. **Graphs:** the degrees sum to 2|E|. **Trees:** connected and acyclic, with |V| - 1 edges; a binary tree of height h has at most 2^h leaves.

```python
A, B = {1, 2, 3}, {3, 4}
assert len(A | B) == len(A) + len(B) - len(A & B)
edges = [(1, 2), (2, 3), (3, 1), (3, 4)]
degree = [sum(v in e for e in edges) for v in range(1, 5)]
assert sum(degree) == 2 * len(edges)
```

## C Counting and Probability

Sequences n^k; permutations n!; combinations `C(n,k) = n!/(k!(n-k)!)`, with `(n/k)^k ≤ C(n,k) ≤ (en/k)^k`.

**Probability:** independence means Pr{A∩B} = Pr{A}Pr{B}; **Bayes** reverses conditioning. **Expectation** is linear always; `E[XY] = E[X]E[Y]` needs independence. **Variance** adds for independent variables. **Geometric** (trials to first success): mean 1/p. **Binomial:** mean np, variance np(1-p).

**Tails:** Markov `Pr{X ≥ t} ≤ E[X]/t`; Chebyshev uses variance; **Chernoff** bounds sums of independent indicators exponentially.

```python
from math import comb

def pmf(n, p, k):
    return comb(n, k) * p**k * (1 - p)**(n - k)

n, p = 20, 0.3
mean = sum(k * pmf(n, p, k) for k in range(n + 1))
assert abs(mean - n * p) < 1e-9
assert sum(pmf(n, p, k) for k in range(12, n + 1)) <= mean / 12      # Markov, very loose

prior, hit, false = 0.01, 0.99, 0.05
assert round(prior * hit / (prior * hit + (1 - prior) * false), 3) == 0.167   # Bayes: rare events
```

## D Matrices

Product is associative, not commutative; `(AB)ᵀ = BᵀAᵀ`. A square matrix is invertible exactly when it has **full rank**, equivalently nonzero determinant. **Positive-definite:** `xᵀAx > 0` for every nonzero x; `AᵀA` is when A has full column rank.

```python
def mul(A, B):
    return [[sum(a * b for a, b in zip(r, c)) for c in zip(*B)] for r in A]

A, B = [[1, 2], [3, 4]], [[0, 1], [1, 0]]
transpose = lambda M: [list(r) for r in zip(*M)]
assert mul(A, B) != mul(B, A)
assert transpose(mul(A, B)) == mul(transpose(B), transpose(A))
```

## Exam practice and answers

**Q1. Σ 3^i for i = 0..n is Θ of what?**
3^n.

**Q2. Expected die rolls until a six?**
6.

**Q3. How many 5-bit strings have exactly two ones?**
10.

**Q4. Why can linearity be used on dependent variables but not the product rule?**
The first follows from the definition of expectation; the second needs the joint probability to factor.

### Experiments to run with your AI

*Prompt:* "Check this identity numerically for many n, then prove it." A numeric check catches wrong formulas before you spend time proving them.
