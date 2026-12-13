# Online Caching: LRU, FIFO and Belady's Optimum

## What it is
A computer has a small fast **cache** holding `k` pages out of a large slow memory. When a requested page is missing (a **cache miss**) it must be brought in, evicting another page if the cache is full. Which page to evict? An *online* policy does not know future requests; the *offline optimum* does. Section 27.3 of the 4th edition (Problem 16-5 in the 3rd) compares them by **competitive ratio** on the number of misses.

**Problem.** Requests $\sigma = \sigma_1 \ldots \sigma_n$ name pages; the cache holds at most $k$ pages and starts empty. A request for a cached page is a **hit** (cost 0); otherwise a **miss** (cost 1) loads the page, evicting one page if the cache is full. Policies that load pages only on misses (*demand paging*) lose nothing: any schedule can be converted into a demand schedule with no more misses by postponing each load until the page is requested.

## How it works
* **Furthest-in-future (Belady, 1966)** — evict the page whose next request is farthest away (or never). It is **optimal** (greedy-choice proof by exchange: any other eviction can be swapped for Belady's without adding misses) but needs the future, so it serves as the benchmark.
* **LRU** — evict the least recently used page. **FIFO** — evict the oldest-loaded page. **FWF (flush when full)** — clear the whole cache when a miss finds it full.
* **All three are `k`-competitive**: split the request sequence into *phases* of `k` distinct pages; the policy misses at most `k` times per phase, while any algorithm (even OPT) misses at least once per phase (because a phase together with the first request of the next contains `k+1` distinct pages).
* **No deterministic online policy is better than `k`-competitive**: cycling through `k+1` pages makes LRU and FIFO miss on *every* request while OPT misses only once every `k` requests. (Randomised marking algorithms achieve `O(lg k)`.)

```mermaid
flowchart LR
  R["request p"] --> H{"p in cache?"}
  H -- yes --> HIT(["hit"])
  H -- no --> M["miss"] --> F{"cache full?"}
  F -- no --> A["load p"]
  F -- yes --> V["choose victim<br/>LRU: oldest use · FIFO: oldest load · OPT: furthest next use"] --> A
```

## Correctness and analysis
**Belady is optimal (exchange argument).** Let $S$ be an optimal schedule whose cache equals furthest-in-future's (FF's) after the first $j$ requests. If request $j+1$ is a miss on which FF evicts $e$ but $S$ evicts $f \ne e$, let $S'$ evict $e$ instead and then copy $S$; the caches differ only in $S'$ holding $f$ where $S$ holds $e$. By FF's rule $f$ is requested before $e$ (or $e$ never again). If $S$ evicts $e$ before that, $S'$ evicts $f$ at the same moment and the caches coincide. Otherwise, at the request for $f$, $S$ misses while $S'$ hits; $S'$ then loads $e$ in place of whatever $S$ evicts, and the caches coincide having spent no extra miss (the extra load can be postponed until $e$ is requested, as in demand paging). So $S'$ is optimal and agrees with FF on $j + 1$ requests; induction on $j$ gives FF itself.

**LRU is $k$-competitive.** Cut $\sigma$ into **phases**: each phase is a maximal block containing exactly $k$ distinct pages (the next request would be a $(k+1)$-st). Let there be $p$ phases.
* *LRU misses at most $k$ times per phase.* Suppose LRU evicted a page $q$ during a phase after $q$ was requested in that phase. At that eviction $q$ is the least recently used of $k$ cached pages, so the other $k - 1$ cached pages and the page now being loaded were all requested after $q$: with $q$, that is $k + 1$ distinct pages in one phase — impossible. So each of the phase's $k$ distinct pages misses at most once.
* *Every algorithm misses at least once per phase boundary.* Let $f$ be the first request of phase $i$ and look at the segment from the second request of phase $i$ through the first request of phase $i+1$. It contains at least $k$ distinct pages other than $f$ (the other $k - 1$ pages of phase $i$ and the new page that opens phase $i+1$). Right after serving $f$ the cache holds $f$ and only $k - 1$ others, so some page of the segment misses. These segments are disjoint for $i = 1, \ldots, p - 1$, and the very first request is a miss for everyone: $\mathrm{OPT} \ge p$.

Hence $\mathrm{LRU} \le k\,p \le k \cdot \mathrm{OPT}$. **FIFO**: if FIFO missed $k + 1$ times in one phase, some page $q$ would miss twice; between its load and its eviction FIFO loads $k$ other pages, all still distinct and all in the phase, again $k + 1$ distinct pages. **FWF** misses only on the first request of each distinct page after each flush, and its flushes align with phases, so it too is at most $k$ per phase. Any policy with "never evict a page requested in the current phase" — a **marking algorithm** — gets the same bound (see [randomized marking](#/randomized_marking)).

**Lower bound $k$.** Use $k + 1$ pages. After the cache fills, the adversary always requests the one page the deterministic algorithm does not hold: it misses on every request. FF, at a miss, evicts the page whose next request is furthest, so the other $k - 1$ pages it might have evicted are all requested first: consecutive FF misses are at least $k$ requests apart. Ratio $\to k$.

**LFU is not competitive.** With $k = 3$, request page 1 $M$ times, page 2 $M$ times, then alternate $3, 4$ $M$ times. LFU keeps the high-count pages 1, 2 and thrashes between 3 and 4: $2M + 2$ misses; OPT (and LRU) evict page 1 or 2 once: 4 misses. The ratio grows with $M$.

## Worked example
$k = 3$, $\sigma = 1\,2\,3\,4\,1\,2\,5\,1\,2\,3\,4\,5$ (M = miss, H = hit; cache contents after each request):

| | 1 | 2 | 3 | 4 | 1 | 2 | 5 | 1 | 2 | 3 | 4 | 5 | misses |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| LRU | M | M | M | M | M | M | M | H | H | M | M | M | **10** |
| FIFO | M | M | M | M | M | M | M | H | H | M | M | H | **9** |
| OPT | M | M | M | M | H | H | M | H | H | M | M | H | **7** |

OPT at request 4: cache $\{1,2,3\}$, next uses $1 \to 5$th, $2 \to 6$th, $3 \to 10$th request, so evict 3. At request 5: cache $\{1,2,4\}$, next uses at 8, 9, 11 → evict 4. At request 3 (10th): pages 1 and 2 are never used again, evict either. Phases for the bound: $[1\,2\,3]\,[4\,1\,2]\,[5\,1\,2]\,[3\,4\,5]$, so $p = 4$ and LRU $\le 12$ — consistent with 10.

**Belady's anomaly.** The same sequence with $k = 4$: FIFO makes **10** misses — more than with $k = 3$! LRU drops to 8 and OPT to 6. LRU and OPT are *stack algorithms* (the cache of size $k$ is always a subset of the cache of size $k + 1$), so more memory never hurts them; FIFO is not.

**Cyclic adversary.** The demo cycles through 5 pages with $k = 4$ for 200 requests: LRU, FIFO and FWF all miss 200 times, OPT 53 times ($4$ cold misses plus one per 4 later requests, $4 + 49$): ratio $3.77 \to 4$.

## Complexity
LRU/FIFO `O(1)` per request with hash maps and linked lists (this demo uses lists for clarity); Belady `O(n)` per miss with a naive search.
Belady can be made $O(\log k)$ per request by precomputing each request's next-use index in one backward pass and keeping the cache in a max-heap keyed by next use. The code's simple versions cost $O(k)$ per request for LRU/FIFO/FWF (membership test in a list) and $O(kn)$ per miss for Belady.

## When to use it
CPU caches, virtual-memory paging, web/CDN caches, database buffer pools. Real systems use LRU approximations (CLOCK) because LRU performs well on workloads with *locality*, where its real-world miss counts are close to optimal even though the worst-case ratio is `k`. Compare the list version in [move-to-front](#/move_to_front).

## In this implementation
All four policies count misses. Tests verify that Belady equals an exhaustive-search optimum on small instances, that every online policy satisfies `misses ≤ k·OPT`, and that the cyclic adversary forces the ratio toward `k`. `lru_misses` keeps a deque with the most recent page at the front, `fifo_misses` a deque in load order, and `belady_misses` scans forward for each cached page's next use, treating "never again" as farthest.

## Exam traps
* The competitive bound counts **misses**, including the $k$ cold misses; OPT's cold misses are why the bound is phrased per phase.
* The phase argument gives OPT $\ge 1$ per phase, not $\ge k$; the factor $k$ comes from the online side.
* "LRU is optimal" — only offline FF is optimal; LRU is optimal among deterministic online policies *in the worst-case ratio* (it attains the lower bound $k$).

## Practice problems
1. $k = 2$, $\sigma = a\,b\,c\,a\,b\,c$. Count misses for LRU, FIFO and OPT.
   **Solution.** LRU: every request misses (each needed page is the least recent) — 6. FIFO: also 6 (same evictions here). OPT: $a, b$ miss; $c$ misses and evicts $b$ (next use at 5, later than $a$ at 4); $a$ hits; $b$ misses evicting $a$ (never used again); $c$ hits — 4 misses.
2. Show that FWF is a marking algorithm and hence $k$-competitive, yet it can be much worse than LRU on a concrete sequence.
   **Solution.** FWF never evicts a page loaded in the current phase (it only flushes when a $(k+1)$-st distinct page arrives, i.e. at a phase boundary), so it misses at most $k$ times per phase. On $a\,b\,c\,a\,b\,d\,a\,b\,e\,a\,b\ldots$ with $k = 3$, LRU keeps $a, b$ forever and misses once per new page, while FWF flushes $a$ and $b$ at every new page and misses on them again: about 3 misses per block versus LRU's 1.
3. In the lower-bound construction with $k = 4$ and 5 pages, why does OPT miss at most once every 4 requests after the start?
   **Solution.** At an OPT miss, OPT evicts the cached page whose next request is furthest away. Of the 5 pages, one was just requested and the other three cached ones all have next requests before the evicted page's, so the next request for the evicted page — the next OPT miss — comes after at least those 3 plus one more request: at least 4 requests later.
