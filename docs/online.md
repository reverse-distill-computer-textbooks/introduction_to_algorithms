# Online Algorithms

## Introduction
Most algorithms in CLRS get to inspect the *entire input* up front before making a single decision. **Online Algorithms**—newly elevated to **Chapter 27 in the 4th edition**—model real life when **you must make irrevocable choices right now without knowing the future**: Should I keep waiting for the elevator or take the stairs? Which page should the CPU cache evict when the next memory read hasn't happened yet? Instead of absolute runtime, you measure **competitive ratio**: how much worse your online strategy performs compared to an omniscient "offline" prophet (`OPT`) who saw the future in advance!

## Learning outcomes
After this chapter you should be able to:
- define online algorithms, the offline optimum OPT and the (strict) competitive ratio, for deterministic and randomised algorithms, and name the adversary model a bound refers to;
- derive the break-even threshold for rent-or-buy problems ([elevator](#/elevator)) and the doubling bound for search with an unknown target ([cow path](#/cow_path)), including matching deterministic lower bounds;
- prove move-to-front's competitiveness with an inversion potential ([MTF](#/move_to_front));
- prove that LRU, FIFO and every marking algorithm are $k$-competitive with the phase argument, that no deterministic paging algorithm does better, and that furthest-in-future is optimal offline ([caching](#/online_caching));
- derive the $2H_k$ bound for randomized marking from the old/new page analysis ([randomized marking](#/randomized_marking)).

## What Problem Is It Solving?
- **Rent-or-buy decisions under uncertainty:** Decide when to stop paying small recurring costs and commit to a fixed one-time cost ([Waiting for an Elevator / Ski Rental](#/elevator)).
- **Searching unknown unbounded directions:** Locate a hidden target along a line when you don't know left vs. right or how far away it is ([The Cow-Path Problem](#/cow_path)).
- **Adapting pointer lists to skewed access patterns:** Reorganize a linked list on the fly without knowing future lookups ([Self-Organizing Lists: Move-to-Front](#/move_to_front)).
- **Cache replacement (paging):** Evict one item from a size-$k$ cache on a miss so total misses stay close to Belady's offline optimum ([Online Caching: LRU, FIFO, Belady](#/online_caching), [Randomized Marking](#/randomized_marking)).

```mermaid
flowchart TD
  O{"Adversary Power vs Algorithm"} -->|Deterministic online paging| DET["LRU / FIFO / MARKING\nTight k-competitive lower bound!"]
  O -->|Randomized paging + oblivious adversary| RND["RANDOMIZED-MARKING\nBreaks k down to 2·H_k = O(lg k)!"]
  O -->|Rent-or-buy / 1D Search| GEO["Elevator (2-competitive)\nCow-Path doubling (9-competitive)"]
```

## Algorithms & Trade-Offs

| Problem / Policy | Competitive Ratio | Deterministic vs. Randomized | Key Trade-Off |
|---|---|---|---|
| [Waiting for an Elevator](#/elevator) (threshold $k$) | **$2$-competitive** at $k = \text{stairs\_time}$ | Deterministic (1.58 with randomization!) | Waiting forever risks infinite loss; walking immediately pays $\text{OPT}$ too early. Matching sunk cost to the one-time cost guarantees $\le 2\times \text{OPT}$ regardless of when the elevator arrives! |
| [Cow-Path Doubling Search](#/cow_path) ($r = 2$) | **$9$-competitive** ($1 + 2r^2/(r-1)$) | Deterministic | Expanding probes by fixed step $+1$ takes $O(d^2)$ steps! Doubling alternation (`1, 2, 4, 8, ...`) keeps distance linear in $|d|$ with tight optimal ratio $9$. |
| [Move-to-Front (MTF)](#/move_to_front) vs. Best Static List | **$4$-competitive** (against dynamic optimal!) | Deterministic | Moving each accessed node to the head beats *any* fixed list order within a constant factor (`2x` access-only, `4x` general) and adapts immediately when hot keys shift—unlike static frequency counts. |
| **Belady (`OPT`)** vs. [LRU / FIFO / LFU](#/online_caching) | Optimal (`1`) vs. **$k$-competitive** (LFU unbounded!) | Offline vs. Deterministic Online | Belady evicts the page needed *furthest in the future* (impossible online!). Any deterministic cache policy suffers ratio $\ge k$ on a cyclic $(k+1)$-page loop, **and** naive LFU can cling to stale pages forever (unbounded ratio!). |
| [Deterministic MARKING](#/randomized_marking) vs. [RANDOMIZED-MARKING](#/randomized_marking) | $k$ vs. **$2 H_k = O(\lg k)$** expected | Deterministic vs. Randomized | By choosing an *unmarked* cached page uniformly at random during each epoch, an oblivious adversary can no longer predict which slot you'll evict—slashing competitive ratio exponentially from $k$ to $O(\lg k)$! |

## Quick Rules of Thumb for CS Students
- **Why randomization beats determinism against an adversary:** In paging, any deterministic policy's next eviction can be read and immediately requested next by an adversary (`k` misses per `1` OPT miss); [RANDOMIZED-MARKING](#/randomized_marking) breaks that predictability down to $2 H_k \approx 2 \ln k$.
- **Balance the two bad outcomes (Break-Even Principle):** Notice the recurring pattern in [Elevator](#/elevator) and [Cow-Path](#/cow_path)—you switch strategies right when the cumulative cost you've paid equals the worst-case penalty of guessing wrong.
- **Sunk cost isn't wasted in competitive analysis—it bounds `OPT`:** Because the offline optimum *also* had to suffer costs up to the break-even point (or hold $k$ distinct pages in a size-$k$ cache), every phase where you pay $\le c$ forces `OPT` to pay $\ge 1$!

## 1. The framework: online, offline and the competitive ratio
An **online algorithm** receives its input as a sequence $\sigma = \sigma_1, \sigma_2, \ldots$ and must serve each request (and pay for it) before seeing the next. An **offline algorithm** sees all of $\sigma$ first; $\mathrm{OPT}(\sigma)$ denotes the cost of the best offline solution. Online algorithms are not slow — most do $O(1)$ work per request — they are *uninformed*, and the analysis measures the price of that ignorance.

**Competitive ratio (minimisation).** $A$ is **$c$-competitive** if there is a constant $\alpha$ such that
$$\mathrm{cost}_A(\sigma) \le c \cdot \mathrm{OPT}(\sigma) + \alpha \quad \text{for every } \sigma,$$
and **strictly** $c$-competitive if $\alpha = 0$. The competitive ratio is the smallest such $c$. For maximisation problems the inequality is reversed, $\mathrm{value}_A \ge \mathrm{OPT}/c - \alpha$, and $c \ge 1$ again. The additive constant absorbs start-up effects (a cold cache, a list that starts in a different order), so it must not depend on $\sigma$'s length.

**Adversaries.** The worst case is pictured as an adversary who builds $\sigma$ knowing the algorithm.
| Adversary | Knows | Ratio of randomized marking (paging) |
|---|---|---|
| deterministic algorithm, any adversary | everything (there are no coins) | — (every deterministic paging algorithm: $\ge k$) |
| **oblivious** | the algorithm, *not* its coin flips; fixes $\sigma$ in advance | $\le 2H_k$ (and nothing beats $H_k$) |
| **adaptive** | each random choice before picking the next request | $k$ (randomisation is useless) |

For randomised algorithms the definition uses expected cost: $\mathrm{E}[\mathrm{cost}_R(\sigma)] \le c \cdot \mathrm{OPT}(\sigma) + \alpha$ for every $\sigma$. **Yao's principle** (companion material) turns lower bounds for randomised algorithms into averages: if some probability distribution over inputs makes every *deterministic* algorithm pay expected cost $\ge c\cdot\mathrm{E}[\mathrm{OPT}]$, then no randomised algorithm is better than $c$-competitive against an oblivious adversary. This is how the $H_k$ paging and $e/(e-1)$ ski-rental lower bounds are proved.

## 2. The analysis toolbox
Five techniques cover the whole chapter; recognising which one a question needs is half the work.

1. **Break-even (rent or buy).** Pay the recurring cost until the total equals the one-time cost, then buy. Two bad events — buying too early, renting too long — are balanced, giving ratio 2 ([elevator](#/elevator), ski rental: $2 - 1/B$ in the discrete version).
2. **Geometric doubling.** When a scale is unknown, guess $1, r, r^2, \ldots$; the last guess dominates the sum of all earlier ones, so the total is a constant times the final scale ([cow path](#/cow_path): ratio $1 + 2r^2/(r-1)$, minimised to 9 at $r = 2$). Linear guessing would cost quadratically.
3. **Potential functions against OPT.** Define $\Phi \ge 0$ measuring how far the online state is from the optimum's state. Show, for every request, $\text{actual}_A + \Delta\Phi \le c \cdot \text{cost}_{\mathrm{OPT}}(\text{request})$. Summing telescopes to $\mathrm{cost}_A \le c\cdot\mathrm{OPT} + \Phi_0 - \Phi_{\text{end}} \le c\cdot\mathrm{OPT} + \Phi_0$. This is the potential method of amortised analysis (see the [dynamic table](#/dynamic_table) and [binary counter](#/binary_counter)) with OPT's list as the reference ([MTF](#/move_to_front): $\Phi$ = inversions).
4. **Phases / epochs.** Cut $\sigma$ into blocks on which (a) the online algorithm pays at most $X$ and (b) *any* algorithm, OPT included, pays at least $Y$; then the ratio is $\le X/Y$. For paging, a phase holds $k$ distinct pages: LRU pays $\le k$, OPT $\ge 1$ ([caching](#/online_caching)). Refining "at least 1" to "at least $m_i/2$ on average" gives the randomized bound ([randomized marking](#/randomized_marking)).
5. **Adversary lower bounds.** For a deterministic algorithm, simulate it and always issue the request that hurts most: the elevator arrives just after you leave; the requested page is the one just evicted; the requested key is the last in the list. Compare with what OPT pays on that same sequence.

```mermaid
flowchart LR
  Q{"What is unknown?"} -->|"how long a cost recurs"| BE["break-even threshold\nelevator / ski rental: 2"]
  Q -->|"a scale or distance"| GD["geometric doubling\ncow path: 9"]
  Q -->|"future requests to a data structure"| PF["potential vs OPT\nMTF: 2 or 4"]
  Q -->|"which items will be reused"| PH["phases + adversary\npaging: k, randomized 2H_k"]
```

## 3. How the problems relate
- **Elevator → paging.** Both have a "commit" decision whose regret an adversary maximises; paging repeats it on every miss, which is why the deterministic bound grows to $k$.
- **MTF ↔ LRU.** MTF on a list is LRU on a cache: the most recently used item is in front. Once every key has been requested, a cache of size $k$ "hits" exactly when MTF finds the key among the first $k$ positions. Both are optimal deterministic online policies in their models.
- **Furthest-in-future** is the offline benchmark for paging and a classic greedy algorithm with an exchange proof (the offline caching problem in the greedy chapter). Online, no policy can know the future; the ratio $k$ is the price.
- **Randomisation** helps exactly where a deterministic algorithm's choice is predictable: paging ($k \to 2H_k$), ski rental ($2 \to e/(e-1)$). It cannot help against an adaptive adversary.
- **Related material elsewhere:** the hiring problem and the secretary problem ([online hiring](#/online_hiring)) are online *maximisation* problems analysed probabilistically; the experts/weighted-majority framework ([weighted majority](#/weighted_majority)) measures *regret* against the best fixed expert, a close cousin of the competitive ratio.

## 4. Worked example: a competitive analysis from scratch
The toolbox works on problems outside the chapter too. *One-way trading* (companion material): you must sell one item on one of $n$ days; each morning you see the day's price, known to lie in $[m, M]$, and must decide at once. If you never sell, you get the last day's price (at least $m$). Maximise revenue.

1. **Algorithm family.** A deterministic algorithm that ignores the order of history can be described by a reservation price $p^*$: sell on the first day the price is $\ge p^*$.
2. **Upper bound.** If some price reaches $p^*$, you get $\ge p^*$ while OPT gets $\le M$: ratio $\le M/p^*$. Otherwise you get $\ge m$ while OPT (the best price) is $< p^*$: ratio $\le p^*/m$.
3. **Balance the two cases.** $M/p^* = p^*/m$ gives $p^* = \sqrt{mM}$ and ratio $\sqrt{M/m}$.
4. **Lower bound (adversary).** Against any deterministic seller, show price $\sqrt{mM}$ first. If it sells, the next price is $M$: ratio $\sqrt{M/m}$. If it refuses, all later prices are $m$: OPT $= \sqrt{mM}$, the seller gets $m$, ratio $\sqrt{M/m}$ again (this sketch covers sellers that decide on the first price; the full argument repeats it day by day).

With $m = 25$ and $M = 100$: reservation price 50, ratio 2. The same four steps — describe all strategies by a parameter, bound each bad case, balance, then let an adversary punish any other choice — are exactly the elevator and cow-path analyses.

## Common mistakes and exam traps
- **Comparing with the wrong benchmark.** The ratio is against the offline optimum *on the same input*, not against another online algorithm, an average case, or the best static solution (unless the question says so).
- **Ignoring the additive constant**, or letting it depend on $n$: an "$\alpha$" that grows with the sequence length makes every algorithm 1-competitive and the statement empty.
- **Proving the upper bound but not the lower bound** when asked "what is the competitive ratio?" — that requires both $\le c$ for the algorithm and an input forcing $\approx c$.
- **Elevator worst case:** the elevator comes *just after* you leave, not never.
- **Cow path worst case:** the target is just *past* a turning point and is found two sweeps later.
- **MTF potential:** inversions change by *at most* $2r - k$ per access; forgetting the competitor's own exchanges.
- **Phase argument:** OPT misses at least once per phase, using the segment from the second request of a phase to the first of the next — not "OPT misses $k$ times per phase".
- **Randomised bounds without an adversary model.** $2H_k$ is against an oblivious adversary only.
- **LFU** is not competitive; **FIFO** suffers Belady's anomaly; **TRANSPOSE** is not competitive — favourite true/false items.
- **Harmonic numbers:** $H_k = \sum_{i \le k} 1/i \approx \ln k + 0.577$, not $\lg k$ exactly; $2H_k < k$ only for $k \ge 5$.

## Cheat sheet
| Topic | Result | Key idea |
|---|---|---|
| Competitive ratio | $\mathrm{cost}_A \le c\cdot\mathrm{OPT} + \alpha$ for all $\sigma$ | worst case vs offline optimum |
| Elevator / ski rental | WAIT($k$): ratio 2, optimal deterministic; ratio of WAIT($\theta$) is $(\theta + k)/\min(\theta, k)$ | break-even |
| Discrete ski rental | rent $B-1$ days then buy: $2 - 1/B$ | break-even |
| Randomised ski rental | $e/(e-1) \approx 1.582$ (oblivious) | random threshold |
| Cow path | factor $r$: $1 + 2r^2/(r-1)$; $r = 2$ gives 9, optimal deterministic | doubling |
| MTF | free moves: $\le 2\,\mathrm{cost}_A$; charged moves: $\le 4\,\mathrm{cost}_A$; $+\Phi_0 \le n^2$ | $\Phi$ = (2×) inversions |
| List lower bound | any deterministic: $\ge 2n/(n+1)$ | request the last key |
| FF / Belady | optimal offline | exchange argument |
| LRU, FIFO, FWF, MARKING | $k$-competitive | phases of $k$ distinct pages |
| Deterministic paging lower bound | $\ge k$ | $k+1$ pages, request the missing one |
| LFU | not competitive | stale high counts |
| Randomized marking | $\mathrm{E} \le 2H_k\cdot\mathrm{OPT}$; per epoch $\le m_i(1 + H_k - H_{m_i})$ | old/new pages, symmetry |
| Randomised paging lower bound | $\ge H_k$ (oblivious) | Yao's principle |
| Values | $H_4 = 25/12$, $2H_6 = 4.9$, $2H_8 \approx 5.44$ | |

## Practice problems
**1.** An idle network card draws 1 unit of energy per second while on. Turning it off and later back on costs 5 units. Idle periods have unknown length. Give a 2-competitive policy and prove that no deterministic policy is better.

**Solution.** Policy: stay on for 5 seconds of idleness, then switch off. If the idle period lasts $t \le 5$, the policy pays $t$ and OPT pays $\min(t, 5) = t$. If $t > 5$, the policy pays $5 + 5 = 10$ and OPT pays 5 (switch off at once): ratio 2. Lower bound: a deterministic policy is "switch off after $\theta$"; the adversary ends the idle period just after $\theta$, giving $(\theta + 5)/\min(\theta, 5) \ge 2$. This is the elevator problem with $k = 5$.

**2.** $k = 3$, $\sigma = 1\,2\,3\,1\,4\,1\,2\,5\,3\,1\,2$. Split $\sigma$ into phases, give the resulting bounds, and compute LRU, FIFO and OPT.

**Solution.** Phases: $[1\,2\,3\,1]\,[4\,1\,2]\,[5\,3\,1]\,[2]$, so $p = 4$: LRU $\le 12$ and OPT $\ge 4$. LRU misses on $1,2,3,4,2,5,3,1,2$ = **9**. FIFO = **10**. OPT: at request 4 it evicts 3 (next uses: 1 soonest, then 2, then 3); at 5 it evicts 4 (never used again); at the second 3 it evicts 5; misses $1,2,3,4,5,3$ = **6**. Check: $9 \le 3 \cdot 6$ ✓.

**3.** Prove the "amortised comparison lemma": if $\Phi \ge 0$, $\Phi_0$ is a constant, and for every request $\text{actual}_A + \Delta\Phi \le c \cdot \text{cost}_B$ for an arbitrary algorithm $B$, then $A$ is $c$-competitive.

**Solution.** Summing over the $m$ requests, $\sum \text{actual}_A + (\Phi_m - \Phi_0) \le c \sum \text{cost}_B$. Since $\Phi_m \ge 0$, $\mathrm{cost}_A \le c \cdot \mathrm{cost}_B + \Phi_0$. Taking $B$ to be an optimal offline algorithm gives $\mathrm{cost}_A \le c \cdot \mathrm{OPT} + \alpha$ with $\alpha = \Phi_0$.

**4.** The cow knows the gate is exactly $d$ steps away but not in which direction. What is the best deterministic ratio? What if she knows the direction but not the distance?

**Solution.** Distance known: walk $d$ one way; if the gate is not there, walk $2d$ to the other side. Worst case $3d$, ratio 3, and no strategy does better (the adversary puts the gate on the side visited second). Direction known: walk straight, ratio 1. Both unknown: 9, and the doubling strategy achieves it.

**5.** Show that on the round-robin sequence $1, 2, \ldots, n, 1, 2, \ldots, n, \ldots$ ($m$ requests, list initially in order $1..n$) MTF pays about $n$ per request, and compare with the best fixed list.

**Solution.** After the first round MTF's list is $[n, n-1, \ldots, 1]$; each request is for the key at the end, which is then moved to the front, preserving the pattern: cost $n$ per request. Any fixed order pays $1 + 2 + \cdots + n$ per round, average $(n+1)/2$. Ratio $\to 2n/(n+1)$, the deterministic lower bound — MTF is not "bad" here; every online algorithm suffers on some sequence. For $n = 5$ and 100 requests the costs are 490 and 300.

**6.** Prove that FWF can be forced into $k$ misses per phase while LRU misses only once per phase on the same sequence.

**Solution.** Use pages $a_1, \ldots, a_{k-1}$ that are requested in every phase, plus a fresh page $b_i$ opening phase $i$: phase $i$ = $b_i, a_1, \ldots, a_{k-1}$. LRU keeps the $a$'s and evicts the previous $b$: 1 miss per phase. FWF flushes on each $b_i$ and then misses on all $k - 1$ $a$'s again: $k$ misses per phase. OPT pays 1 per phase as well, so FWF's ratio here is exactly $k$.

**7.** For randomized marking with $k = 5$, an epoch has $m = 1$ new page requested first, then the 4 old pages. Compute the expected number of misses and compare with the deterministic worst case.

**Solution.** $m(1 + H_5 - H_1) = H_5 = 1 + \tfrac12 + \tfrac13 + \tfrac14 + \tfrac15 = \tfrac{137}{60} \approx 2.28$: one certain miss, then the old pages miss with probabilities $\tfrac15, \tfrac14, \tfrac13, \tfrac12$. A deterministic marking algorithm facing an adversary who requests the evicted page next can be forced into $1 + 4 = 5$ misses in this epoch.

**8.** Why does a randomised algorithm's guarantee against an oblivious adversary not imply anything against an adaptive one? Illustrate with ski rental.

**Solution.** The adaptive adversary sees the realised random choice, so the algorithm is effectively deterministic from its point of view. In ski rental, once the algorithm's random buying day $b$ is revealed, the adversary stops the season right after day $b$; the ratio is then that of the deterministic strategy "buy on day $b$", at least $2 - 1/B$. The $e/(e-1)$ bound averages over choices the oblivious adversary cannot see.

**9.** Show that LRU never suffers Belady's anomaly.

**Solution.** After any prefix of $\sigma$, LRU's cache of size $k$ holds the $k$ most recently used distinct pages, which is a subset of the $k + 1$ most recently used — the contents of the size-$(k+1)$ cache. So whenever the larger cache misses, the page is not among the $k+1$ most recent, hence not among the $k$ most recent: the smaller cache misses too. Misses with $k + 1$ slots $\le$ misses with $k$ slots. FIFO lacks this *inclusion* property (on $1\,2\,3\,4\,1\,2\,5\,1\,2\,3\,4\,5$ it makes 9 misses with 3 slots and 10 with 4).

**10.** A cache of size $k = 2$ serves pages $a, b, c$. Give a request sequence of length 8 on which LRU misses every time, compute OPT on it, and state what this shows.

**Solution.** $\sigma = a\,b\,c\,a\,b\,c\,a\,b$: each request is for the page LRU evicted most recently (the least recent of the three), so LRU misses all 8. OPT: misses on $a, b$; at $c$ evict $b$ (next use later than $a$); hit $a$; at $b$ evict $a$; hit $c$; at $a$ evict $c$; hit $b$ — 5 misses ($a, b, c, b, a$). Ratio $8/5$ here, tending to $k = 2$ as the sequence grows: the cyclic adversary of the lower bound in miniature.
