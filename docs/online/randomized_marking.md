# Randomized Marking for Online Paging

## What it is
Epoch-based paging policies from Section 27.3.2 of the 4th edition: deterministic `MARKING` ($k$-competitive) and `RANDOMIZED-MARKING` ($2 H_k = O(\lg k)$ expected competitive ratio against an oblivious adversary).

**Setting.** The [online caching](#/online_caching) problem: a cache of $k$ pages, cost = number of misses. $H_k = 1 + \tfrac12 + \cdots + \tfrac1k = \ln k + O(1)$ is the $k$-th harmonic number. A randomised online algorithm $R$ is **$c$-competitive against an oblivious adversary** if $\mathrm{E}[\mathrm{cost}_R(\sigma)] \le c \cdot \mathrm{OPT}(\sigma) + \alpha$ for every request sequence $\sigma$ fixed *in advance* (the adversary knows the algorithm but not its coin flips).

## How it works
Each cached page carries a 1-bit `marked` flag initialized to `false` on a cold cache:
1. On a **hit**, set the page's mark to `true`.
2. On a **miss** with a full cache, if every cached slot is already marked, reset all $k$ marks to `false` (beginning a new **epoch**).
3. Evict an **unmarked** page (`RANDOMIZED-MARKING` picks uniformly at random among unmarked slots) and insert the requested page marked.

```mermaid
flowchart TB
  Req["Page request p"] --> Hit{"p in cache?"}
  Hit -->|yes| Mark["mark(p) <- true"]
  Hit -->|no| Full{"all k marked?"}
  Full -->|yes| Reset["start new epoch: unmark all"]
  Full -->|no| Evict["evict random unmarked slot"]
  Reset --> Evict
```

### Pseudocode
```text
RANDOMIZED-MARKING(k, request p)
  if p is cached: mark p; return                      // hit
  miss = miss + 1
  if cache is full:
      if every cached page is marked: unmark all pages // a new epoch starts
      evict a page chosen uniformly at random among the unmarked ones
  load p and mark it
```
Deterministic MARKING is identical except that the victim is any fixed choice of unmarked page (the code takes the first unmarked slot).

## Epochs and why marking works
An **epoch** is a maximal run of requests containing exactly $k$ distinct pages; the marks implement this exactly. Within an epoch every requested page is marked and stays cached until the epoch ends, because only unmarked pages are evicted. So every marking algorithm (LRU and FWF included) misses at most once per distinct page per epoch: **at most $k$ misses per epoch**. The phase argument from [online caching](#/online_caching) shows OPT misses at least once per epoch, so deterministic MARKING is $k$-competitive — and, being deterministic, cannot beat $k$.

Call a page requested in epoch $i$ **old** if it was also requested in epoch $i-1$, and **new** otherwise; let $m_i$ be the number of new pages in epoch $i$ (with an empty start, all $k$ pages of epoch 1 are new).

**Lower bound on OPT.** Epochs $i-1$ and $i$ together request $k + m_i$ distinct pages, and OPT's cache holds at most $k$ of them when epoch $i-1$ starts, so OPT misses at least $m_i$ times during these two epochs. Each epoch belongs to two consecutive pairs, so summing gives $2\,\mathrm{OPT} \ge \sum_i m_i$ (epoch 1's $m_1 = k$ cold misses are counted directly).

**Upper bound on RANDOMIZED-MARKING.** In epoch $i$, each new page misses once: $m_i$ misses. Consider the $j$-th distinct old page to be requested, $j = 1, \ldots, k - m_i$. At that moment the cache holds the $\ell \le m_i$ new pages and $j - 1$ old pages requested so far (all marked), and the remaining $k - \ell - (j-1)$ slots hold some of the $k - j + 1$ old pages not yet requested. So exactly $\ell$ of those are missing, and since every eviction chose uniformly among unmarked pages, each is missing with the same probability:
$$\Pr[\text{miss}] = \frac{\ell}{k - j + 1} \le \frac{m_i}{k - j + 1}.$$
Summing, the expected misses in epoch $i$ are at most
$$m_i + \sum_{j=1}^{k - m_i} \frac{m_i}{k - j + 1} = m_i\,(1 + H_k - H_{m_i}) \le m_i H_k.$$
Over all epochs, $\mathrm{E}[\text{misses}] \le H_k \sum_i m_i \le 2H_k \cdot \mathrm{OPT}$. Since $H_k \le \ln k + 1$, this is $O(\lg k)$, exponentially better than $k$.

**Optimality and adversary model.** No randomised paging algorithm beats $H_k$ against an oblivious adversary (a classical lower bound via Yao's principle; companion material), so randomized marking is within a factor 2 of the best possible. Against an *adaptive* adversary, who sees which page was evicted before choosing the next request, it is again only $k$-competitive: the adversary simply requests the evicted page.

## Worked example
$k = 3$, $\sigma = 1\,2\,3\,4\,1\,2\,3$. Epochs: $[1\,2\,3]$, $[4\,1\,2]$, $[3]$.
* Epoch 1: three cold misses.
* Epoch 2 (new: 4; old: 1, 2; $m_2 = 1$). Request 4 misses; all three pages are marked, so they are unmarked and one of $\{1,2,3\}$ is evicted uniformly. Request 1 misses with probability $1/3$ (formula: $\ell/(k - j + 1) = 1/3$). Request 2: if 1 was evicted, the 1-miss then evicted 2 or 3 with probability $1/2$ each; if not, 2 was evicted with probability $1/2$. So $\Pr = \tfrac13 \cdot \tfrac12 + \tfrac23 \cdot \tfrac12 = \tfrac12$ (formula: $1/2$). Expected epoch cost $1 + \tfrac13 + \tfrac12 = \tfrac{11}{6} = H_3$, exactly the bound $m_2(1 + H_3 - H_1)$.
* Epoch 3: page 3 is not cached (the cache is $\{4,1,2\}$): one miss.

Expected total $3 + \tfrac{11}{6} + 1 = \tfrac{35}{6} \approx 5.83$; OPT (furthest-in-future) makes 5 misses. Exact enumeration of all random choices confirms $35/6$. For the longer $\sigma = 1\,2\,3\,4\,1\,2\,3\,4\,5\,1$ the exact expectation is $49/6 \approx 8.17$ (4000 simulated runs average 8.15), deterministic MARKING makes 9 and OPT 6.

**Cyclic adversary** (demo): cycling through $k + 1 = 7$ pages with $k = 6$ for 600 requests gives OPT 105, LRU 600, MARKING 400 and an average of 249.6 for RANDOMIZED-MARKING over 20 seeds: observed ratio 2.38, below $2H_6 = 4.90$.

## Complexity
$O(k)$ per page request in a simple slot array (or $O(1)$ expected with a hash map and unmarked list), strictly matching `belady_misses` offline bounds within $2 H_k$.
Space is $O(k)$ plus one mark bit per cached page. With a hash map from page to slot and an array of unmarked slots (swap-remove on marking), a hit, a miss and a uniform random eviction are all $O(1)$; the epoch reset is $O(k)$ but happens at most once per $k$ distinct requests.

## When to use it
Online caching and paging when deterministic policies like [LRU and FIFO](#/online_caching) hit their worst-case $\Theta(k)$ cycle-thrashing bound.

## In this implementation
`marking_misses` and `randomized_marking_misses` simulate deterministic and randomized epoch evictions using `crate::common::Rng`, verifying the $2 H_k$ expected bound against [Belady's optimum](#/online_caching). The cache is a list of `[page, marked]` slots with swap-remove eviction; a newly loaded page is inserted already marked, and `harmonic(k)` computes $H_k$ for the comparison.

## Exam traps
* The bound $2H_k$ is on the **expected** number of misses, for every fixed sequence; it says nothing about a single unlucky run.
* "Old" and "new" are relative to the *previous* epoch, not to the current cache contents.
* OPT $\ge \tfrac12 \sum m_i$ uses *pairs* of epochs; one epoch alone only guarantees OPT $\ge 1$.
* Randomisation helps only against an oblivious adversary; against an adaptive one, the ratio is back to $k$.
* $2H_k$, not $H_k$: $H_k$ is the lower bound for all randomised algorithms (achieved by more elaborate algorithms such as PARTITION/EQUITABLE).

## Practice problems
1. Compute $2H_k$ for $k = 2, 4, 8, 16$ and compare with $k$.
   **Solution.** $2H_2 = 3$, $2H_4 = 25/6 \approx 4.17$, $2H_8 \approx 5.44$, $2H_{16} \approx 6.76$. For $k = 2$ and $k = 4$ the deterministic $k$ is actually smaller; the advantage appears from $k \ge 5$ and grows like $k / (2\ln k)$.
2. An epoch has $k = 4$ and $m = 2$ new pages, requested first. What is the expected number of misses in the epoch?
   **Solution.** $m(1 + H_4 - H_2) = 2\,(1 + \tfrac{25}{12} - \tfrac32) = 2 \cdot \tfrac{19}{12} = \tfrac{19}{6} \approx 3.17$: the 2 new pages, then the first old page misses with probability $2/4$ and the second with $2/3$.
3. Why is LRU a marking algorithm, and what does that imply?
   **Solution.** In any epoch, LRU never evicts a page requested earlier in the same epoch (the phase argument on the [caching page](#/online_caching)), so marking it on access and never evicting marked pages describes LRU's behaviour. Hence LRU misses at most $k$ times per epoch and is $k$-competitive — but, being deterministic, it cannot match randomized marking's $O(\lg k)$.
4. An adaptive adversary watches RANDOMIZED-MARKING with $k + 1$ pages. Describe a sequence on which it misses every request.
   **Solution.** After the cache fills, always request the unique page not in the cache — which the adaptive adversary knows because it has seen the random eviction. Every request misses, while OPT misses once per $k$ requests: ratio $k$.
