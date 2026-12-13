# NP Verification Algorithms

## What it is
Chapter 34 (Chapter 36 in the 1st edition) classifies problems by how hard they are to **solve** versus how easy they are to **check**.
* **P** — decision problems solvable in polynomial time.
* **NP** — problems whose "yes" instances have a **certificate** that a polynomial-time **verification algorithm** can check. (NP = *nondeterministic polynomial*, not "non-polynomial".)

`P ⊆ NP ⊆ EXP`; whether `P = NP` is the best-known open problem in computer science.

### The formal setting
* An **abstract problem** is a relation between instances and solutions. A **decision problem** has the answers yes/no only. Optimisation problems are turned into decision problems by adding a bound: "is there a clique of size **at least** $k$?", "is there a tour of cost **at most** $k$?". If the optimisation problem is easy, so is the decision version; so proving the decision version hard proves the optimisation problem hard.
* An instance is fed to an algorithm as a binary string through an **encoding**. Any "reasonable" encodings (adjacency matrix vs adjacency list, binary vs decimal) are polynomially related, so they agree on what is polynomial. **Unary** encoding of numbers is *not* reasonable: it is exponentially longer than binary, and it is exactly what makes pseudo-polynomial algorithms such as the [subset-sum DP](#/subset_sum_np) look polynomial.
* A decision problem is then a **language** $L \subseteq \{0,1\}^*$: the set of encodings of yes-instances. An algorithm $A$ **accepts** $x$ if $A(x)=1$; it **decides** $L$ if it accepts every $x \in L$ and rejects every $x \notin L$.
* $\mathrm{P} = \{L : L$ is decided by an algorithm running in time $O(n^c)$ for some constant $c\}$, where $n = |x|$.
* A **verification algorithm** is a two-argument algorithm $A(x, y)$; $y$ is the **certificate**. $A$ verifies $L$ when
  $$L = \{x \in \{0,1\}^* : \exists y,\ |y| = O(|x|^c) \text{ and } A(x,y)=1\}.$$
  Both directions matter: every yes-instance has *some* short certificate that is accepted (completeness), and **no** certificate makes $A$ accept a no-instance (soundness).
* $\mathrm{NP}$ is the class of languages verifiable by a polynomial-time $A$; $\mathrm{co\text{-}NP} = \{L : \overline{L} \in \mathrm{NP}\}$.

## How it works
A verifier `A(x, y)` takes an instance `x` and certificate `y` and answers in time polynomial in `|x|`:

| Problem | Certificate | Verification |
|---|---|---|
| [Hamiltonian cycle](#/hamiltonian_cycle) | a vertex permutation | each consecutive pair is an edge — O(n) |
| Clique of size k | k vertices | pairwise adjacent — O(k²) |
| Vertex cover of size k | k vertices | every edge covered — O(E) |
| [CNF-SAT](#/cnf_sat) | truth assignment | every clause has a true literal — O(size) |
| [Subset sum](#/subset_sum_np) | indices | add them up — O(n) |

Trying **all** certificates shows `NP ⊆ EXP`: exponentially many candidates, each checked in polynomial time.

```mermaid
flowchart LR
  I["instance x"] --> V{"verifier A(x, y)"}
  C["certificate y (guessed)"] --> V
  V -- accept --> Y(["x is a yes-instance"])
  P["P ⊆ NP ⊆ EXP"]
```

A verifier must check **everything** that defines a valid solution, including the "boring" structural conditions — this is where most buggy verifiers (and exam answers) fail:

```text
VERIFY-HAM-CYCLE(G = (V, E), y)          // y = sequence of vertices
  if length(y) ≠ |V|: return 0           // right length
  seen[1..|V|] = false
  for each v in y:
      if v ∉ V or seen[v]: return 0      // a permutation: no repeats, no junk
      seen[v] = true
  for i = 1 to |V|:
      if (y[i], y[(i mod |V|) + 1]) ∉ E: return 0   // consecutive pairs, including the wrap-around
  return 1
```

With an adjacency matrix this is $O(|V|)$ time; with adjacency lists $O(|V| + |E|)$. Either way it is polynomial in the input size.

## Why the class inclusions hold
* **P ⊆ NP.** If $A'$ decides $L$ in polynomial time, define $A(x, y) = A'(x)$ and ignore $y$ (use the empty certificate). It verifies $L$ in polynomial time.
* **NP ⊆ EXP.** If certificates have length at most $p(n) = O(n^c)$, run $A(x,y)$ on all $2^{p(n)+1} - 1$ strings of length $\le p(n)$: time $2^{O(n^c)} \cdot \mathrm{poly}(n)$. This is `decide_by_exhaustive_certificates`.
* **P ⊆ co-NP**, because P is closed under complement (swap the answer). Whether NP = co-NP is open; if P = NP then NP = co-NP, but not necessarily the converse.

## Worked example
Graph $G$ on vertices $0..5$ with edges $01, 12, 23, 34, 45, 50, 03, 14$ (a hexagon with two chords).

1. Certificate $y = (0,3,2,1,4,5)$. Length 6 ✓, a permutation ✓. Consecutive pairs $03, 32, 21, 14, 45$ and the wrap-around $50$ are all edges ✓ → **accept**: $G$ is Hamiltonian.
2. Certificate $y = (0,1,2,4,3,5)$. Permutation ✓, but the pair $24$ is not an edge → **reject**. This proves nothing about $G$: a rejected certificate never shows that $x \notin L$.
3. Certificate $y = (0,1,2,3,4,0)$. Length 6 but vertex 0 repeats and 5 is missing → reject at the permutation check. A verifier that only checked "consecutive pairs are edges" would accept this non-tour — a soundness bug.

Clique check on the same graph, $k=3$, $y = \{0,1,3\}$: pairs $01$ ✓, $03$ ✓, $13$ ✗ → reject, after $\binom{3}{2} = 3$ look-ups. (Running the verifier on all $\binom{6}{3}=20$ triples shows this graph has no triangle at all, so "no" is the right answer — but that took exhaustive search, not one verification.)

## Complexity
Each verifier is polynomial; exhaustive search over `b`-bit certificates is `O(2^b · poly)`.

| Verifier | Time | Certificate size |
|---|---|---|
| Hamiltonian cycle | $O(V)$ (matrix) | $V \lceil \lg V \rceil$ bits |
| $k$-clique | $O(k^2)$ | $k \lceil \lg V \rceil$ bits |
| vertex cover $\le k$ | $O(E + k)$ | $k \lceil \lg V \rceil$ bits |
| CNF-SAT | $O(\text{formula length})$ | $n$ bits |
| subset sum | $O(n \cdot \text{bit length})$ | at most $n$ indices |

## When to use it
Whenever you meet a hard-looking problem, ask whether its answer is *checkable*: that is the first step toward proving NP-completeness (see [reductions](#/np_reductions)) and deciding between exact, [approximate](#/approx_vertex_cover) and heuristic approaches. Cryptography relies on the opposite hope — that some NP problems are hard on average.

## In this implementation
Verifier functions for five canonical problems, each with accepting and rejecting tests (duplicates, wrong lengths, missing edges), plus `decide_by_exhaustive_certificates` illustrating the brute-force `NP ⊆ EXP` argument. The subset-sum verifier also rejects out-of-range and repeated indices, and the vertex-cover verifier accepts covers of size *at most* $k$ (padding a smaller cover is always possible).

## Exam traps
* "NP means not polynomial" — wrong. Every problem in P is in NP.
* The certificate must have length **polynomial in $|x|$** and the verifier must run in time polynomial in $|x|$, not in $|y|$ alone.
* NP is about **yes**-instances. "$G$ has *no* Hamiltonian cycle" (HAM-CYCLE complement) is in co-NP; no short certificate for it is known.
* Membership in NP is half of an NP-completeness proof and is usually expected as a written verifier with its running time — do not skip it.
* An optimisation problem ("find the largest clique") is not a language; state the decision version before talking about P or NP.

## Practice problems
1. Show that COMPOSITE = $\{n : n$ has a factor $1 < d < n\}$ is in NP. Is "try every $d \le \sqrt n$" a polynomial algorithm?
   **Solution.** Certificate: $d$. Check $1 < d < n$ and $n \bmod d = 0$ — division of $b$-bit numbers is $O(b^2)$, polynomial in the input length $b = \lceil \lg (n+1) \rceil$. Trial division tries up to $\sqrt n = 2^{b/2}$ divisors: exponential in $b$. (COMPOSITE is in fact in P, by the AKS algorithm, but trial division does not show it.)
2. Give a verifier for INDEPENDENT-SET = $\{\langle G,k\rangle : G$ has $k$ pairwise non-adjacent vertices$\}$ and its running time.
   **Solution.** Certificate: a list $S$ of $k$ vertex names. Check the entries are distinct, valid vertices ($O(k)$ with a boolean array), and that no pair in $S$ is an edge ($\binom{k}{2}$ matrix look-ups). Total $O(V + k^2)$, polynomial.
3. Why does the obvious "certificate" for TSP-OPT ("this tour is a shortest tour") not put the optimisation problem in NP?
   **Solution.** Checking that a tour is *shortest* requires comparing with all other tours; no polynomial check is known. The decision version "is there a tour of cost $\le k$?" is in NP (certificate: the tour; check it is a Hamiltonian cycle and add its weights). Its complement, "every tour costs $> k$", is in co-NP.
4. Prove that if $L_1, L_2 \in \mathrm{NP}$ then $L_1 \cup L_2$ and $L_1 \cap L_2$ are in NP.
   **Solution.** Union: certificate = (bit $b$, $y$); run the verifier of $L_b$ on $(x,y)$. Intersection: certificate = pair $(y_1, y_2)$; accept iff both verifiers accept. Lengths add and times add, so both stay polynomial.
