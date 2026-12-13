# Self-Organizing Lists: Move-to-Front

## What it is
A **self-organizing list** stores `n` keys in a linked list; searching for the key at position `i` costs `i`. Because accesses are usually *skewed* (a few keys are hot), rearranging the list on the fly can reduce the average cost, even though future requests are unknown. The **move-to-front (MTF)** heuristic moves every accessed element to the head of the list. Section 27.2 of the 4th edition (Problem 17-5 in the 2nd and 3rd) analyses it with competitive analysis.

**Problem.** A list holds $n$ distinct keys; a request sequence $\sigma = \sigma_1 \ldots \sigma_m$ names keys. Serving a request for the key at position $i$ costs $i$. After an access the algorithm may rearrange the list; two cost conventions are common:
* **Free move model** (this module): moving the accessed key *forward* is free; any other adjacent swap ("paid exchange") costs 1.
* **Charged move model**: every adjacent transposition costs 1, so MTF pays $i - 1$ extra to bring the key at position $i$ to the front.
Other heuristics: **TRANSPOSE** (swap the accessed key with its predecessor) and **FREQUENCY-COUNT** (keep keys sorted by access count).

## How it works
Compare MTF with an arbitrary algorithm `A` (possibly an offline optimum) that serves the *same* request sequence starting from the same list, paying 1 for each transposition of adjacent items. Theorem: `cost_MTF ≤ 4·cost_A`.

Proof sketch with the **potential method**: let `Φ` = twice the number of **inversions** between MTF's list and `A`'s list (pairs in opposite relative order). Accessing a key `x` with `k` items in front of it in MTF's list, of which `r` also precede it in `A`'s list: MTF pays `k+1`; `A` pays `≥ r+1`. After MTF moves `x` to the front, the inversions change by at most `r − (k−r)`, and so the amortised cost of MTF is `≤ 4(r+1) − 1 ≤ 4·(cost of A on that access)`. Summing over all requests gives the 4-competitive bound (the sequence starts with `Φ = 0` since both lists are equal).

```mermaid
flowchart LR
  L1["[a b c d e]"] -- "access d (cost 4)" --> L2["[d a b c e]"] -- "access d (cost 1)" --> L3["[d a b c e]"] -- "access e (cost 5)" --> L4["[e d a b c]"]
```

### Pseudocode
```text
MTF-ACCESS(L, x)
  i = 1; p = head(L)
  while key(p) ≠ x: p = next(p); i = i + 1      // cost i
  unlink p and insert it at the head of L         // O(1) pointer changes
  return i
```

## Correctness: the full potential argument
Fix any algorithm $A$ (it may know the future) serving $\sigma$. An **inversion** is an unordered pair $\{y, z\}$ that appears in different orders in MTF's list and $A$'s list. Let $\mathrm{inv}_t$ be the number of inversions after request $t$; $\mathrm{inv} \ge 0$.

Consider request $\sigma_t = x$. In MTF's list $x$ is at position $k+1$. Split the $k$ keys in front of it:
* $r$ keys precede $x$ in **both** lists;
* $k - r$ keys precede $x$ in MTF's list but follow it in $A$'s list (each such pair is currently an inversion).

$A$'s list has at least the $r$ common predecessors before $x$, so $A$ pays $c_A \ge r + 1$ for the access, plus $t_A \ge 0$ for its paid exchanges. Moving $x$ to MTF's front makes $x$ precede everything: the $k - r$ inversions disappear and at most $r$ new ones appear (the common predecessors), so MTF's move changes $\mathrm{inv}$ by **at most** $r - (k - r) = 2r - k$. Each paid exchange by $A$ changes $\mathrm{inv}$ by at most 1; a free forward move of $x$ by $A$ can only remove inversions (MTF already has $x$ in front).

**Free move model, $\Phi = \mathrm{inv}$.** Amortised cost of MTF $= (k + 1) + \Delta\Phi \le k + 1 + (2r - k) + t_A = 2r + 1 + t_A \le 2(r + 1 + t_A) - 1 \le 2\,c_A - 1$.

**Charged move model, $\Phi = 2\,\mathrm{inv}$.** MTF pays $(k + 1) + k = 2k + 1$; amortised cost $\le 2k + 1 + 2(2r - k) + 2t_A = 4r + 1 + 2t_A \le 4(r + 1 + t_A) = 4\,c_A$.

Summing amortised costs over the sequence (telescoping): $\mathrm{cost}_{\text{MTF}} \le \rho \cdot \mathrm{cost}_A + \Phi_0 - \Phi_m \le \rho \cdot \mathrm{cost}_A + \Phi_0$, with $\rho = 2$ (free) or $4$ (charged). If both start from the same list, $\Phi_0 = 0$; otherwise $\Phi_0 \le 2\binom{n}{2} \le n^2$, a constant independent of $m$. Since the free-move cost of MTF is at most its charged cost, the $4$ bound holds in both models; the sharper factor 2 is the classical Sleator–Tarjan result.

**Matching lower bound.** For *any* deterministic online algorithm, an adversary can always request the key currently at the end of its list: cost $n$ per request, $mn$ in total. A static list sorted by request frequency serves the same sequence with average cost at most $(n+1)/2$ per request. So no deterministic algorithm beats ratio $2n/(n+1) \to 2$: MTF is optimal up to lower-order terms.

## Worked example
**Costs.** Start $[a\,b\,c\,d]$, requests $d, d, c, c, d, d$:

| request | position | list after |
|---|---|---|
| d | 4 | d a b c |
| d | 1 | d a b c |
| c | 4 | c d a b |
| c | 1 | c d a b |
| d | 2 | d c a b |
| d | 1 | d c a b |

MTF total **13**. Keeping $[a\,b\,c\,d]$ fixed costs $4+4+3+3+4+4 = 22$. The best fixed order $[d\,c\,a\,b]$ would cost $1+1+2+2+1+1 = 8$, but reaching it from $[a\,b\,c\,d]$ needs 5 adjacent swaps (the inversions $ad, bd, cd, ac, bc$): $8 + 5 = 13$ — MTF matched the clairvoyant static strategy without knowing the future.

**One potential step.** MTF list $[a\,b\,c\,d\,e]$, $A$'s list $[b\,a\,d\,c\,e]$; inversions $\{a,b\}, \{c,d\}$: $\mathrm{inv} = 2$. Request $d$: $k = 3$ ($a, b, c$ in front), $r = 2$ ($a, b$ also before $d$ in $A$), $k - r = 1$ ($c$). After MTF's move $[d\,a\,b\,c\,e]$: inversions $\{a,b\}, \{d,a\}, \{d,b\}$, $\mathrm{inv} = 3$, so $\Delta\mathrm{inv} = +1 = 2r - k$ ✓. Free model: actual 4, amortised $4 + 1 = 5 \le 2 \cdot 3 - 1 = 5$ (tight). Charged model: actual $7$, amortised $7 + 2 = 9 \le 4 \cdot 3 = 12$.

**Skewed traffic.** In the module's demo (5000 Zipf-distributed requests over 30 keys) MTF costs 49 616, the best fixed order 37 644 (ratio 1.32, far below the worst-case 2 or 4), and a random fixed order 74 419.

## Complexity
Each access costs its position; the bound holds for every request sequence.
With a linked list, the search is $\Theta(i)$ and the move is $O(1)$. The module uses a Python list / `Vec`, where removal and insertion shift elements, which is also $O(i)$ and so does not change the access cost. Space $\Theta(n)$.

## When to use it
Caching of recent items in small memories, adaptive compression (the **MTF transform** in bzip2 follows a Burrows–Wheeler step), dictionary lookup in text compressors, and as the simplest example of a competitive online algorithm. See also [online caching](#/online_caching).

## In this implementation
`MtfList::access` returns the cost; tests verify the 4-competitive bound against the best *static* ordering (which an offline algorithm could reach with at most `n²` swaps), the speed-up on skewed streams, and the adversarial worst case. Costs follow the free move model (an access returns only the 1-based position), and `best_static_order` sorts keys by decreasing request frequency, which is the optimal fixed order.

## Exam traps
* The inversion change is **at most** $2r - k$ (new inversions are only possible with the $r$ common predecessors) — not "at least".
* $\Phi$ compares MTF with the competitor's list, so it changes on the competitor's moves too; forgetting $A$'s paid exchanges breaks the proof.
* State which cost model you use: 2-competitive (free moves) vs 4-competitive (MTF pays for its transpositions).
* TRANSPOSE is **not** competitive: alternating requests for the last two keys cost it $n$ each time, while MTF pays at most 2 after the first two requests.
* FREQUENCY-COUNT is optimal among *static* orders only after the fact; it is not competitive against dynamic algorithms.

## Practice problems
1. Start $[1\,2\,3\,4\,5]$ and serve $5, 4, 5, 4, 5, 4$ with MTF. Total cost?
   **Solution.** $5$ → $[5\,1\,2\,3\,4]$; $4$: position 5 → $[4\,5\,1\,2\,3]$; then each request finds its key at position 2: $5 + 5 + 2 + 2 + 2 + 2 = 18$.
2. With $n = 10$, requests alternate between the two keys initially at positions 9 and 10, 100 requests in total. Compare TRANSPOSE and MTF.
   **Solution.** TRANSPOSE: requesting position 10 swaps it to 9, and the other key drops to 10 — every request costs 10: total 1000. MTF: $10 + 10$ for the first two (the second key slid from 9 to 10 when the first moved to the front), then 2 each: $20 + 98 \cdot 2 = 216$. (Both values are what the scratch simulation gave.)
3. Show that in the free move model MTF's amortised cost per access is at most $2c_A - 1$, and conclude $\mathrm{cost}_{\text{MTF}} \le 2\,\mathrm{cost}_A - m$ when both lists start equal.
   **Solution.** From the derivation, amortised $\le 2r + 1 + t_A$ and $c_A \ge r + 1 + t_A$, so amortised $\le 2c_A - 1 - t_A \le 2c_A - 1$. Summing over $m$ requests with $\Phi_0 = 0$ and $\Phi_m \ge 0$: $\mathrm{cost}_{\text{MTF}} \le \sum (2c_A - 1) = 2\,\mathrm{cost}_A - m$.
4. Two lists over $\{a, b, c, d\}$: $[a\,b\,c\,d]$ and $[d\,c\,b\,a]$. What is $\Phi_0$ under $\Phi = 2\,\mathrm{inv}$, and what does it mean for the bound?
   **Solution.** Every pair is inverted: $\binom{4}{2} = 6$, $\Phi_0 = 12$. The bound becomes $\mathrm{cost}_{\text{MTF}} \le 4\,\mathrm{cost}_A + 12$: an additive constant that does not grow with the number of requests.
