# Searching a Sorted Compact List

## What it is
A **compact list** stores a sorted linked list in arrays `key[]` and `next[]` (as in [implementing pointers and objects](#/array_pointers_objects)), with the nodes in *arbitrary physical order* in the arrays. Binary search is impossible (we cannot jump to the middle of the *list*), so a plain search costs `Θ(n)`. Problem 10-3 shows that **randomisation** gives a sorted-list search with only `O(√n)` expected probes — without any extra storage.

"Compact" means the $n$ list nodes occupy exactly the array positions $1..n$ (no free cells in between), so picking a uniformly random array index picks a uniformly random *list node*. Keys are distinct. That is the one extra power we have over an ordinary linked list.

**Learning outcomes.**
- Explain why random array probes help even though they land at random list positions.
- Trace the randomized search on a small example.
- Prove $E[\text{walk length}] \le n/(t+1)$ and choose $t$ to minimise $t + n/(t+1)$.
- Relate the idea to skip lists and to the $\Omega(n)$ deterministic lower bound.

## How it works
`COMPACT-LIST-SEARCH′(L, k, t)`:
1. Start at the head `i`.
2. Repeat `t` times: pick a **random array slot** `j`; if `key[i] < key[j] ≤ k`, jump `i ← j` (we skip ahead in list order for free because `j` is a node of the list).
3. Finish with an ordinary walk from `i` following `next` until a key `≥ k`.

The `t` random samples cut the list into pieces; the best sample found sits within `≈ n/t` list positions of the target, so the walk takes `≈ n/t` steps. Expected total `O(t + n/t)`; with `t = √n` this is **`O(√n)`**.

```mermaid
flowchart LR
  H["head"] -->|"t random jumps to larger keys ≤ k"| J["close predecessor of k"] -->|"walk next ≈ n/t"| T(["k found"])
```

### Pseudocode (own notation)
```text
RANDOM-COMPACT-SEARCH(L, k, t)
  i = L.head
  repeat t times:
      j = RANDOM(1, n)                      // uniform array position = uniform list node
      if key[i] < key[j] ≤ k:
          i = j                             // jump forward in list order
          if key[i] == k: return i
  while i ≠ NIL and key[i] < k:             // ordinary walk
      i = next[i]
  if i ≠ NIL and key[i] == k: return i else return NIL
```
**Invariant:** `key[i] ≤ k` or `i` is the head, and every node before `i` in list order has a key smaller than `key[i]`. The jump test `key[i] < key[j]` guarantees that `i` only moves *forward* in the list, and `key[j] ≤ k` guarantees we never jump past the target. So the final walk is the usual sorted-list search started from a later node: the algorithm is always correct; only its running time is random (a Las Vegas algorithm).

## Analysis
Let the target position be the first list node whose key is $\ge k$, and let $X_t$ be the number of `next` steps from the node $i$ held after $t$ samples to that position.

*Claim:* $\Pr[X_t \ge r] \le (1 - r/n)^t$ for $1 \le r \le n$. If some sample hit one of the $r$ nodes at distance $0, 1, \dots, r-1$ before the target (all have keys $\le k$, and at least as large as anything sampled further back), $i$ would end at distance $< r$. Each sample independently misses those $r$ nodes with probability $1 - r/n$.

Then, since $X_t$ is a non-negative integer,
```text
E[X_t] = Σ_{r=1}^{n} Pr[X_t ≥ r] ≤ Σ_{r=1}^{n} (1 − r/n)^t ≤ ∫_0^n (1 − x/n)^t dx = n/(t + 1)
```
(the summand decreases in $r$, so the sum from $r = 1$ is at most the integral from 0). The total expected work is
$$O(t) + E[X_t] = O\!\left(t + \frac{n}{t+1}\right),$$
minimised when $t \approx \sqrt n$, giving $O(\sqrt n)$. The original version that interleaves one random probe with each walking step has the same $O(\sqrt n)$ expected bound, because, fed the same random choices, it never needs more iterations than the "sample $t$ times, then walk" version, whatever $t$ is.

## Worked example
Sorted list 3, 8, 11, 15, 20, 26, 31, 40 stored in arrays at shuffled positions 0–7:
```text
index : 0   1   2   3   4   5   6   7
key   : 20  3   31  11  40  8   26  15
next  : 6   5   4   7   NIL 3   2   0          head = 1   (3 → 8 → 11 → 15 → 20 → 26 → 31 → 40)
```
Search $k = 26$ with $t = 2$, random positions drawn: 3, then 2.
```text
start i = 1 (key 3)
sample j = 3: key 11, 3 < 11 ≤ 26 → jump, i = 3
sample j = 2: key 31 > 26        → ignore
walk: 11 → 15 → 20 → 26 (3 steps), key 26 == k → found at index 6
```
The plain walk from the head would have taken 5 steps. Now repeat with $n = 10\,000$ (simulated with the repository's implementation, 300 random queries each): average probes 864 for $t = 10$, 238 for $t = 50$, 199 for $t = 100$, 251 for $t = 200$, and 977 for $t = 1000$, against $t + n/(t+1) = 919, 246, 199, 250, 1010$ — and about 5 128 for the plain walk. The optimum sits at $t \approx \sqrt n = 100$ as predicted.

## Complexity
Deterministic scan `Θ(n)`; randomised `O(t + n/t)` expected, `O(√n)` for `t = √n`; with a worst-case input no deterministic algorithm can beat `Ω(n)` in this model.

Space: no extra storage beyond the two arrays and $O(1)$ variables. Each random sample costs $O(1)$ (one array access), the same as one walking step, which is why sampling and walking are traded one-for-one in $t + n/t$.

## When to use it
A neat illustration of how random sampling speeds up structures with sequential access (skip lists use the same intuition to reach `O(lg n)`).

Requirements: compactness (otherwise random indices may hit free cells — you would need to retry, costing a factor $n_{\text{cells}}/n$) and distinct keys (with duplicates the jump test can stall before the first copy of $k$). Without random access to the array — e.g. a true pointer-based linked list — the trick is unavailable.

## In this implementation
`CompactList::from_sorted` scatters nodes in a random permutation. Tests verify correctness for every query on small lists and that 40 000-element searches use under 900 probes with `t = 200` versus ~20 000 for the linear walk.

The probe counter charges one probe per random sample and one per walking step (plus the final comparison), so it measures exactly the $t + X_t$ quantity analysed above.

## Exam traps
- **Random positions in the array, not random list ranks.** Uniformity over list nodes holds only because the list is compact.
- **The jump condition has two parts:** `key[i] < key[j]` (only move forward) and `key[j] ≤ k` (never overshoot). Dropping the first can move $i$ backwards; dropping the second breaks correctness.
- **It is expected time, not worst case:** with bad luck every sample is useless and the walk is $\Theta(n)$; the answer is still correct.
- **$t + n/t$ is minimised at $t = \sqrt n$**, giving $2\sqrt n$, not $\sqrt n$; asymptotically both are $\Theta(\sqrt n)$.

## Practice problems
1. For $n = 1\,000\,000$, which $t$ minimises $t + n/(t+1)$ and what is the expected cost? Compare with the plain walk.

   **Solution.** $t \approx \sqrt{n} = 1000$ gives $1000 + 10^6/1001 \approx 1999$ expected probes, versus about $n/2 = 500\,000$ on average for a walk from the head to a random target.

2. In the worked example, search for $k = 17$ with random positions 7 then 4. Trace the run.

   **Solution.** Start at index 1 (key 3). $j = 7$: key 15, $3 < 15 \le 17$ → $i = 7$. $j = 4$: key 40 $> 17$ → ignore. Walk: 15 → 20; 20 $\ge 17$ and $\ne 17$ → return NIL (not found) after one step.

3. Show that for a target at the last list position $E[X_t] \ge \frac{n}{t+1} - 1$, so the bound $n/(t+1)$ is essentially tight.

   **Solution.** The nodes at distance $0..r-1$ are the last $r$ nodes, so $\Pr[X_t \ge r] = (1 - r/n)^t$ exactly for $1 \le r \le n$. Let $f(x) = (1 - x/n)^t$, which is decreasing on $[0, n]$, so $f(r) \ge \int_r^{r+1} f$. Then $E[X_t] = \sum_{r=1}^{n} f(r) \ge \int_1^{n} f(x)\,dx = \frac{n}{t+1} - \int_0^1 f(x)\,dx \ge \frac{n}{t+1} - 1$, because $f \le 1$.

4. If the arrays have $N = 2n$ cells (half of them free, marked by a flag), how does the expected cost change if free cells are simply skipped as samples?

   **Solution.** Each sample hits a list node only with probability $1/2$, so $t$ samples behave like about $t/2$ useful ones: $E[X_t] \le n/(t/2 + 1)$, i.e. about twice the walk for the same $t$. The optimum becomes $t \approx \sqrt{2n}$ with cost about $2\sqrt{2n}$ — still $O(\sqrt n)$.

5. Why can no deterministic algorithm search a compact sorted list in $o(n)$ probes in the worst case? (Sketch.)

   **Solution.** A deterministic algorithm's next probe depends only on what it has seen, so an adversary can build the layout while the algorithm runs: whenever an unseen cell is probed, it places there a node whose list position is far from the region around $k$ that is still unexplored, consistent with all keys and pointers revealed so far. Each probe then shrinks the set of list positions that could hold $k$ (or its predecessor) by $O(1)$, so $\Omega(n)$ probes are needed before the algorithm can answer. Randomisation escapes because the adversary must fix the layout before the coin flips.
