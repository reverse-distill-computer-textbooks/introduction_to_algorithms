# Bin Packing: First Fit

## What it is
Given items with sizes `s₁,…,sₙ` and bins of capacity `C`, pack all items into as few bins as possible. The decision version is NP-complete (it contains [PARTITION / subset sum](#/subset_sum_np)), so Problem 35-1 studies approximation algorithms with provable guarantees.

**Precise problem.** Input: capacity $C$ and sizes $0<s_i\le C$. A packing partitions the items into bins whose loads (sum of sizes) are each $\le C$; minimise the number of bins $b$. Write $S=\sum_is_i$. Two **lower bounds** on OPT drive every analysis:
* $\mathrm{OPT}\ge\lceil S/C\rceil$ (total volume), and
* $\mathrm{OPT}\ge$ the number of items larger than $C/2$ (no two of them share a bin).

## How it works
* **Next Fit:** keep one open bin; if the next item does not fit, close it and start a new one.
* **First Fit:** place each item in the *first* bin with enough room (open a new one if none).
* **Best Fit:** use the *fullest* bin that still fits the item.
* **First Fit Decreasing (FFD):** sort items by decreasing size, then First Fit.

**Guarantees.** Any two consecutive bins of First Fit/Next Fit hold more than `C` in total (otherwise the later items would have gone in the earlier bin), so after pairing them off the algorithms use fewer than `2⌈Σsᵢ/C⌉ ≤ 2·OPT` bins — a **2-approximation** (Problem 35-1). A finer analysis gives First Fit ≤ `1.7·OPT` and **FFD ≤ (11/9)·OPT + 6/9** (Johnson 1973 proved the 11/9 ratio with a larger additive constant; the tight constant 6/9 is due to Dósa, 2007). Bin packing admits an asymptotic PTAS.

```mermaid
flowchart LR
  I["items 4 8 1 4 2 1 7 3 6 5"] --> S{"sort?"}
  S -- "FFD: yes" --> D["8 7 6 5 4 4 3 2 1 1"] --> F["first fit → bins ≤ 11/9 OPT + 6/9"]
  S -- "FF: no" --> F2["first fit → bins ≤ 1.7 OPT"]
```

```text
FIRST-FIT(s[1..n], C):
  bins = empty list of loads
  for i = 1 to n:
      j = smallest index with load[j] + s[i] ≤ C
      if no such j: append a new bin with load s[i]
      else:         load[j] = load[j] + s[i]
  return bins
NEXT-FIT: same, but only the last bin is ever checked.
BEST-FIT: j = index maximising load[j] among bins with load[j] + s[i] ≤ C.
FFD:      sort s decreasingly, then FIRST-FIT.
```

**The factor-2 argument, step by step.** For First Fit, take bins $i<j$. The first item placed in bin $j$ did not fit into bin $i$ at that moment, and bin $i$ only gets fuller later, so $\mathrm{load}(i)+\mathrm{load}(j)>C$. Next Fit gives the same for consecutive bins (the item that opened bin $i+1$ did not fit into bin $i$, which is then closed). Adding the inequality for the $b-1$ consecutive pairs $(1,2),(2,3),\dots,(b-1,b)$ counts every load at most twice:
$$2S\ \ge\ \sum_{i=1}^{b-1}\bigl(\mathrm{load}(i)+\mathrm{load}(i+1)\bigr)\ >\ (b-1)C\quad\Longrightarrow\quad b<\frac{2S}{C}+1\ \Longrightarrow\ b\le\Bigl\lceil\frac{2S}C\Bigr\rceil\le2\Bigl\lceil\frac SC\Bigr\rceil\le2\,\mathrm{OPT}.$$

**Why no algorithm beats 3/2 (unless P = NP).** Given numbers $a_1..a_n$ for PARTITION, use them as item sizes with $C=\tfrac12\sum a_i$. Two bins suffice iff the numbers split into two equal halves; otherwise three are needed. An algorithm with ratio $<3/2$ would have to answer 2 whenever OPT $=2$, so it would decide PARTITION. The asymptotic PTAS escapes this because it allows an additive constant: $(1+\varepsilon)\mathrm{OPT}+1$ bins.

## Worked example
Capacity 10, items in order $4,7,2,6,3,5,3,8,2$ ($S=40$, so $\mathrm{OPT}\ge4$).

* **Next Fit:** $[4]$, then 7 does not fit: $[7,2]$, $[6,3]$, $[5,3]$, $[8,2]$ — **5 bins**.
* **First Fit:** 4→B1; 7→B2; 2→B1 (6); 6→B3; 3→B1 (9); 5→B4; 3→B2 (10); 8→B5; 2→B3 (8). Bins $[4,2,3],[7,3],[6,2],[5],[8]$ — **5 bins**.
* **Best Fit:** 4→B1; 7→B2; 2→B2 (fullest that fits: 9); 6→B1 (10); 3→B3; 5→B3 (8); 3→B4; 8→B5; 2→B3 or B5 (both have load 8, a tie). Also **5 bins**.
* **FFD:** sorted $8,7,6,5,4,3,3,2,2$: 8→B1, 7→B2, 6→B3, 5→B4, 4→B3 (10), 3→B2 (10), 3→B4 (8), 2→B1 (10), 2→B4 (10). Bins $[8,2],[7,3],[6,4],[5,3,2]$ — **4 bins = OPT** (matches the volume bound).

Checks: First Fit's $5\le\lceil2\cdot40/10\rceil=8$; FFD's $4\le\tfrac{11}9\cdot4+\tfrac69\approx5.56$. (All five numbers agree with the repository's functions and its exact branch-and-bound.)

## Complexity
First Fit and Best Fit: `O(n lg n)` with a balanced tree over bin capacities (`O(n²)` here); Next Fit: `O(n)`.

For First Fit, a tournament (segment) tree over bins storing the maximum remaining room finds the leftmost bin with room $\ge s_i$ in $O(\lg n)$. For Best Fit, a balanced search tree keyed by remaining room answers "smallest room $\ge s_i$" in $O(\lg n)$. FFD adds an $O(n\lg n)$ sort. Next Fit, First Fit and Best Fit are **online** (each item is placed on arrival); FFD is offline.

## When to use it
Memory allocation and container loading, VM placement, file backup onto discs, cutting stock (1-D). In practice FFD is the default heuristic.

## In this implementation
Capacities and sizes are integers. Tests compare all four heuristics against a branch-and-bound **exact optimum** on 200 random instances: validity of each packing, the factor-2 guarantee, and `9·FFD ≤ 11·OPT + 6`.

`first_fit` and `first_fit_decreasing` return the bins' contents; `next_fit` and `best_fit` return only the number of bins. `optimal_bins` places items largest-first and prunes branches that already use as many bins as the best packing found.

## Exam traps
* The "two bins hold more than $C$" property holds for **every** pair of First Fit bins but only for **consecutive** Next Fit bins; the pairwise-consecutive sum is all the proof needs.
* $\lceil S/C\rceil$ can be far below OPT (three items of size 6 with $C=10$: bound 2, OPT 3) — use the "items $>C/2$" bound too.
* The 3/2 hardness is for the **absolute** ratio; it does not contradict the asymptotic PTAS.
* Bin packing is strongly NP-hard, so no FPTAS exists unless P = NP — unlike [subset sum](#/approx_subset_sum).
* Sorting helps: FFD ($\approx1.22$) beats FF ($1.7$) in the worst case, but FF can still be optimal on particular lists and FFD is not always optimal.

## Practice problems
1. Show that Next Fit can be close to twice optimal: give a family of inputs whose ratio tends to 2.
   **Solution.** Capacity $2k$, items $k,1,k,1,\dots$ ($n$ copies of each). Next Fit puts $k,1$ in a bin, then the next $k$ needs room $k$ but only $k-1$ is left: $n$ bins. Optimum: pair the $k$'s ($\lceil n/2\rceil$ bins) and pack the 1's $2k$ per bin ($\lceil n/2k\rceil$ bins). Ratio $n/(n/2+n/2k)=2k/(k+1)\to2$.
2. Capacity 10, items $5,6,5,4,3,7$ in this order. Compute Next Fit, First Fit and FFD.
   **Solution.** NF: $[5]$; 6 does not fit, $[6]$; 5 does not fit beside 6, $[5,4]$; 3 does not fit, $[3,7]$ — 4 bins. FF: 5→B1, 6→B2, 5→B1 (10), 4→B2 (10), 3→B3, 7→B3 (10) — 3 bins. FFD on $7,6,5,5,4,3$: $[7,3],[6,4],[5,5]$ — 3 bins. Since $S=30$, 3 is optimal; Next Fit loses a bin because it never returns to the half-empty first bin.
3. Prove that no polynomial algorithm has absolute ratio $3/2-\varepsilon$ unless P = NP.
   **Solution.** Use the PARTITION reduction above: with $C=\tfrac12\sum a_i$, OPT is 2 iff a perfect partition exists (and is $\ge3$ otherwise, since two bins hold at most $2C=\sum a_i$, with equality only for a partition). A ratio $<3/2$ algorithm outputs $<3$ bins when OPT $=2$, i.e. exactly 2, and $\ge3$ otherwise, deciding PARTITION in polynomial time.
4. Give an instance where the "items larger than $C/2$" bound is better than the volume bound, and one where the reverse holds.
   **Solution.** $C=10$, items $6,6,6$: volume bound $\lceil1.8\rceil=2$, large-item bound 3 (=OPT). Items ten copies of 3: volume bound $\lceil3\rceil=3$, large-item bound 0; OPT $=4$ (each bin holds at most three items of size 3), so neither bound is tight there.
5. Which of NF, FF, BF, FFD can be used when items arrive one by one and must be placed immediately? What is the running time of FF with a segment tree?
   **Solution.** NF, FF and BF are online; FFD needs all items first to sort them. With a segment tree over at most $n$ bin slots storing maximum remaining room, each placement descends to the leftmost leaf with room $\ge s_i$ and updates the path: $O(\lg n)$ per item, $O(n\lg n)$ total.
