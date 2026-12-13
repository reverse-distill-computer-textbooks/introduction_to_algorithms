# More DP: Company Party & Viterbi

## What it is
Two classic DP exercises from the problem sets of Chapter 15.

**Planning a company party (Problem 15-6).** The company hierarchy is a tree; each employee has a conviviality rating. Invite a set of employees with maximum total rating so that nobody is invited together with their **direct supervisor** — a maximum-weight *independent set in a tree*.

**Viterbi algorithm (Problem 15-7).** A speech-recognition system is a directed graph whose edges carry a sound `σ` and a probability `p`. Given a sequence of sounds, find the most probable path from the start vertex that spells it — the heart of hidden Markov model decoding.

(Problem numbers are those of the 3rd edition.)

**Party, precisely.** A rooted tree $T$ on $n$ employees, rating $r(v)$ for each. Find $S \subseteq V$ with no edge (supervisor, direct report) inside $S$, maximising $\sum_{v\in S} r(v)$. In a general graph this is the NP-hard maximum-weight independent set problem; the tree shape is what makes it easy.

**Viterbi, precisely.** A directed graph $G = (V,E)$, a start vertex $v_0$, and for each edge a label $\sigma(u,v)$ from a finite alphabet and a probability $p(u,v) \in [0,1]$ (the probabilities of the edges leaving a vertex sum to at most 1). The probability of a path is the product of its edge probabilities. Given $s = \langle \sigma_1, \dots, \sigma_k\rangle$, return a path from $v_0$ with $k$ edges whose labels spell $s$ and whose probability is maximum, or NO-SUCH-PATH.

## How it works
*Party.* For each vertex keep two numbers: `with[v] = rating[v] + Σ without[child]` and `without[v] = Σ max(with[child], without[child])`; the answer is `max(with[root], without[root])`. A top-down pass reconstructs the guest list.

*Viterbi.* `best[i][v]` is the maximum probability of a path of length `i` ending in `v` that spells `σ₁…σᵢ`:

`best[i][v] = max_{(u,v) with label σᵢ} best[i−1][u] · p(u,v)`.

Back-pointers recover the path; `O(k·E)` for a `k`-symbol observation.

```mermaid
flowchart LR
  s0((0)) -- "a 0.5" --> s1((1)) -- "b 0.9" --> s3((3))
  s0 -- "a 0.3" --> s2((2)) -- "b 1.0" --> s3
```

### Pseudocode
```text
PARTY(v)                                   // post-order: children first
  with[v] = r(v);  without[v] = 0
  for each child c of v
      PARTY(c)
      with[v]    = with[v] + without[c]    // v invited → c not invited
      without[v] = without[v] + max(with[c], without[c])
GUESTS(v, parent_invited)                  // top-down reconstruction
  invite = (not parent_invited) and with[v] ≥ without[v]
  if invite: output v
  for each child c: GUESTS(c, invite)
answer = max(with[root], without[root]);  GUESTS(root, false)

VITERBI(G, v0, σ[1..k])
  best[0][v] = 0 for all v;  best[0][v0] = 1
  for i = 1 to k
      best[i][v] = 0 for all v
      for each edge (u, v) with label σ[i]
          if best[i-1][u] · p(u,v) > best[i][v]
              best[i][v] = best[i-1][u] · p(u,v);  back[i][v] = u
  v* = argmax_v best[k][v]
  if best[k][v*] = 0: return NO-SUCH-PATH
  follow back[i][·] from (k, v*) down to i = 0;  return the reversed path
```
The tree can be stored with the left-child, right-sibling representation: then "for each child" walks a sibling list, and the whole computation is one traversal.

## Correctness
**Party.** Fix $v$ and the subtree $T_v$. In an optimal independent set of $T_v$, either $v$ is in or out.
* If $v$ is in, none of its children may be, and the subtrees of different children do not interact, so the best choice is $r(v)$ plus, for every child $c$, the best set of $T_c$ *that excludes $c$*: $\mathrm{with}[v] = r(v) + \sum_c \mathrm{without}[c]$.
* If $v$ is out, each child subtree is unconstrained: $\mathrm{without}[v] = \sum_c \max(\mathrm{with}[c], \mathrm{without}[c])$.

Each case uses optimal solutions of independent subproblems (cut-and-paste), and every independent set falls into one case, so the recurrences are exact. A leaf has with $= r(v)$, without $= 0$. Two values per vertex is the key idea: one number per vertex ("best in $T_v$") is not enough, because the parent needs to know whether the child was used.

**Viterbi.** A path of length $i$ ending at $v$ that spells $\sigma_1..\sigma_i$ ends with an edge $(u,v)$ labelled $\sigma_i$, preceded by a path of length $i-1$ to $u$ spelling $\sigma_1..\sigma_{i-1}$. Its probability is the product, and because $p(u,v) \ge 0$ the product is maximised by using the most probable prefix to $u$. So $\mathrm{best}[i][v]$ is the max over incoming $\sigma_i$-edges, by induction on $i$. Equivalently it is a longest path in the DAG of pairs $(i, v)$ — or a shortest path with weights $-\lg p$, which turns products into sums.

## Worked examples
**Party.** Tree (my own): A(3) supervises B(4) and C(2); B supervises D(5) and E(1); C supervises F(6); F supervises G(2).

```text
leaves:  D: with 5, without 0    E: with 1, without 0    G: with 2, without 0
F: with = 6 + 0 = 6                 without = max(2,0) = 2
B: with = 4 + 0 + 0 = 4             without = max(5,0) + max(1,0) = 6
C: with = 2 + without[F] = 4        without = max(6,2) = 6
A: with = 3 + without[B] + without[C] = 3 + 6 + 6 = 15
   without = max(4,6) + max(4,6) = 12
answer 15; reconstruction: A invited (15 ≥ 12) → B, C not invited →
D (5 ≥ 0) and E (1 ≥ 0) invited; F invited (6 ≥ 2) → G not invited
guests {A, D, E, F}: 3 + 5 + 1 + 6 = 15
```

**Viterbi.** Graph (my own): 0→1 (x, 0.6), 0→2 (x, 0.4), 1→1 (y, 0.5), 1→3 (y, 0.5), 2→3 (y, 0.9), 2→2 (x, 0.1), 3→0 (x, 0.7), 3→3 (x, 0.3); start 0, input "xyx".

```text
i=1 (x): best[1] = (0, 0.6, 0.4, 0)                  from 0→1, 0→2
i=2 (y): best[2][1] = 0.6·0.5 = 0.30                 (1→1)
         best[2][3] = max(0.6·0.5, 0.4·0.9) = 0.36   (via 2)
i=3 (x): best[3][0] = 0.36·0.7 = 0.252               (3→0)
         best[3][3] = 0.36·0.3 = 0.108
answer 0.252, path 0 → 2 → 3 → 0
```
Note that the locally most likely first step (0→1, probability 0.6) is *not* on the best path: greedy decoding fails, which is why the DP keeps the best value for every vertex at every step. The input "yy" has no path from 0 (no y-edge leaves 0), so the answer is NO-SUCH-PATH.

## Complexity
Party: Θ(n). Viterbi: Θ(k·|E|) time, Θ(k·|V|) space.

Party: each vertex is visited once and each edge is used once from parent to child, so Θ(n) time and Θ(n) space (plus recursion depth up to the tree height; an explicit stack avoids overflow). Viterbi: each of the $k$ rounds scans all edges and initialises $|V|$ entries, so Θ(k(|V| + |E|)); the back-pointer table is Θ(k|V|). If only the probability is needed, two rows of length $|V|$ suffice.

## When to use it
Tree DP appears in network design and dependency resolution; Viterbi is used in speech recognition, part-of-speech tagging, convolutional-code decoding and gene finding.

Related pages: [DAG shortest paths](#/dag_shortest_paths) (Viterbi is one on the layered graph), [assembly-line scheduling](#/assembly_line_scheduling) (a two-state Viterbi-like DP), and [seam carving](#/seam_carving).

## In this implementation
Both are tested: the party DP against exhaustive subset enumeration on random trees, Viterbi on a small hand-checked graph (best path probability 0.45).

`company_party(children, rating, root)` takes child lists and returns `(best, sorted guest list)`; it recurses, so very deep trees hit Python's recursion limit. `viterbi(edges, n, start, sigma)` takes `(u, v, label, p)` tuples and returns `(probability, path)` or `None`; it multiplies raw probabilities (no logarithms), which is fine for short inputs.

## Exam traps
* One value per vertex is not enough for the party problem; you need both "with $v$" and "without $v$".
* "Without $v$" uses $\max(\mathrm{with}[c], \mathrm{without}[c])$ for each child — not automatically $\mathrm{with}[c]$; a child may be better left out.
* Ratings may be negative in some versions: then $\mathrm{with}[v]$ might be worse than $\mathrm{without}[v]$ even at a leaf, and the max handles it.
* Viterbi multiplies probabilities of *paths*; over long inputs the products underflow — use sums of $\log p$ in practice.
* The Viterbi answer is the most probable *single path*; the total probability of the string (summing over all paths) is a different computation (the forward algorithm, with + instead of max).

## Practice problems
1. The hierarchy is a chain 0 – 1 – 2 – 3 – 4 (0 supervises 1, and so on) with ratings 2, 7, 3, 4, 6. Find the best party.
   **Solution.** Bottom-up from 4: (with, without) = (6,0); 3: (4, 6); 2: (3+6, max(4,6)) = (9, 6); 1: (7+6, max(9,6)) = (13, 9); 0: (2+9, max(13,9)) = (11, 13). Answer 13. Reconstruction: 0 out (11 < 13); 1 is free and 13 ≥ 9, so in; 2 must be out (its supervisor is in); 3 is free but 4 < 6, so out; 4 is free and 6 ≥ 0, so in. Guests {1, 4}: 7 + 6 = 13.
2. A star: the president (rating 10) supervises 5 employees with ratings 3 each. What is the answer, and what if each has rating 2?
   **Solution.** with[root] = 10, without[root] = 5·3 = 15 → invite the five employees (15). With ratings 2: without = 10, tie with with = 10; either the president alone or the five employees gives 10.
3. Using the Viterbi graph above, compute the best path for "xyy".
   **Solution.** $i=1$: (0, 0.6, 0.4, 0). $i=2$ (y): best[2][1] = 0.3, best[2][3] = 0.36. $i=3$ (y): only 1→1 and 1→3 and 2→3 carry y; best[2][2] = 0, so best[3][1] = 0.3·0.5 = 0.15 and best[3][3] = 0.3·0.5 = 0.15. Answer 0.15 (a tie; the implementation reports 0 → 1 → 1 → 1). The vertex 3 reached at step 2 is useless because it has no y-edge.
4. Explain how to run Viterbi with additions instead of multiplications, and why the answer is unchanged.
   **Solution.** Replace each $p$ by $w = -\log p$ (and $p = 0$ by $+\infty$) and compute minimum sums. Since $\log$ is strictly increasing, maximising $\prod p$ equals minimising $\sum -\log p$; the same path wins and products no longer underflow.
