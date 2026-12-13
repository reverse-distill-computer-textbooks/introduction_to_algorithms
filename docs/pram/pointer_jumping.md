# Pointer Jumping (Finding Roots in a Forest)

## What it is
In a forest represented by parent pointers, finding the root of every node sequentially takes time proportional to the tree height (or total `O(n)` with memoisation). **Pointer jumping** (a.k.a. *recursive doubling*) is the PRAM technique that does it in `O(lg h)` parallel time, `h` being the maximum height. It is the idea behind [list ranking](#/list_ranking) and the [Euler-tour technique](#/euler_tour_technique), which solve many tree problems in `O(lg n)` time on a PRAM.

**Problem.** A forest of $n$ nodes is given by an array $parent[\,]$, where $parent[v] = v$ marks a root. Compute $root[v]$ for every node. Let $depth(v)$ be the number of edges from $v$ to its root and $h = \max_v depth(v)$.

## How it works
Give every node `v` one processor and repeat synchronously: `parent[v] ← parent[parent[v]]` (each node "jumps" to its grandparent; roots point to themselves and stay fixed). After round `k` every node points to its `2ᵏ`-th ancestor (or its root if closer), so after `⌈lg h⌉` rounds all pointers address the root. All processors read the old array before any writes. Several nodes may read the same cell in one step (siblings share a parent), so the step needs **concurrent reads (CREW)**; writes are exclusive because each processor writes only its own node.

```mermaid
flowchart LR
  subgraph "round 0"
    a0((4)) --> a1((3)) --> a2((2)) --> a3((1)) --> a4((0))
  end
  subgraph "round 1"
    b0((4)) --> b2((2)) --> b4((0))
    b1((3)) --> b3((1))
  end
```

```text
FIND-ROOTS(parent, n)                   // CREW PRAM, one processor per node v
  for each node v, in parallel: p[v] = parent[v]
  repeat ceil(lg h) times               // or until no pointer changes
      for each node v, in parallel
          p[v] = p[p[v]]                // read old p, then write
  return p                              // p[v] = root of v
```

## Correctness
Write $anc_t(v)$ for the ancestor of $v$ at distance $\min(t, depth(v))$ (so $anc_t(v)$ is the root when $t \ge depth(v)$). **Invariant:** after $k$ rounds, $p[v] = anc_{2^k}(v)$ for every $v$.
* *Initialization* ($k = 0$): $p[v] = parent[v] = anc_1(v)$, and a root points to itself.
* *Maintenance:* $p[p[v]] = anc_{2^k}(anc_{2^k}(v)) = anc_{2^{k+1}}(v)$, because walking $2^k$ steps up twice is walking $2^{k+1}$ steps up, capped at the root (the root is a fixed point).
* *Termination:* once $2^k \ge h$, $anc_{2^k}(v)$ is the root of $v$ for every $v$. So $\lceil \lg h \rceil$ rounds suffice (0 rounds if $h \le 1$).

## Why concurrent reads matter: an EREW lower bound
On an EREW PRAM no cell is read by two processors in one step, so the number of cells that can contain a given value (say, the identity of the root) **at most doubles per step**: each step, every cell holding it can pass it to at most one more cell. If a single tree has $n$ nodes and each must end up knowing its root, at least $\lg n$ steps are needed, **even if the tree has height 2** (a root with $n - 1$ children). So finding roots takes $\Omega(\lg n)$ on an EREW PRAM but only $O(\lg h)$ on a CREW PRAM. This is the standard example that CREW is strictly more powerful than EREW. (The doubling argument is standard; compare the [PRAM overview](#/topic/pram).)

## Worked example
Forest `parent = [0, 0, 1, 2, 4, 4, 5, 6, 8]`: chain $3 \to 2 \to 1 \to 0$, chain $7 \to 6 \to 5 \to 4$, singleton root 8. Height $h = 3$.

| round | p[0..8] |
|---|---|
| 0 | 0 0 1 2 4 4 5 6 8 |
| 1 | 0 0 0 1 4 4 4 5 8 |
| 2 | 0 0 0 0 4 4 4 4 8 |
| 3 | unchanged (detected as the stopping round) |

Two jumping rounds $= \lceil \lg 3 \rceil$. Node 3 points at 2, then at its 2nd ancestor 1, then at its 4th ancestor capped at the root 0. In round 1, node $v$ reads cell `p[p[v]]`: nodes 0 and 1 both read `p[0]`, and nodes 4 and 5 both read `p[4]`, so concurrent reads occur even in this tiny example.

A chain of 16 nodes ($h = 15$) needs $\lceil \lg 15 \rceil = 4$ rounds; a chain of 65 nodes ($h = 64$) needs exactly 6.

## Complexity
`O(lg h)` time with `n` processors, `O(n lg h)` total work — not work-efficient compared to the `O(n)` sequential bound; work-optimal variants combine it with random mate or coin-tossing contraction.

* Model: CREW (concurrent reads needed); on EREW the problem needs $\Omega(\lg n)$.
* Serial alternative: $O(n)$ by memoised walking or by processing nodes in BFS order from the roots.
* Space: $\Theta(n)$ for the pointer array (plus the copy that simulates synchronous reads).

## When to use it
Parallel graph algorithms (connected components in the Shiloach–Vishkin algorithm uses pointer jumping), GPU union-find, computing depths in trees, prefix computations on linked lists.

Carrying a value along with each jump computes more than roots. With $dist[v]$ initialised to 1 (0 at roots) and updated as $dist[v] \leftarrow dist[v] + dist[p[v]]$ in the same synchronous step, $dist[v]$ ends as $depth(v)$. On a single list this is exactly [list ranking](#/list_ranking).

## In this implementation
Tests compare with walking each node to its root on 300 random forests (including many roots) and check the round count is at most `⌈lg height⌉ + 1`; a chain of 65 nodes needs exactly 6 rounds.

`find_roots` repeats the synchronous jump until a round changes nothing and returns the number of rounds that changed something (the final, unchanged check is not counted), which is why the forest above reports 2.

## Exam traps
* The number of rounds depends on the **height** $h$, not on $n$: a star with $10^6$ leaves needs only 0 or 1 round on a CREW PRAM.
* Siblings read the same parent cell: this is **CREW**, not EREW. (On a list, pointer jumping is EREW.)
* Each round must read the **old** array; in-place serial updates jump further than intended (still correct for roots, but the round count and the invariant no longer match the PRAM).
* Work is $\Theta(n\lg h)$, so the method is not work-efficient for deep trees.

## Practice problems
1. Run FIND-ROOTS on `parent = [0, 0, 0, 1, 3, 4, 5]` (root 0). Give $p$ after each round.
   **Solution.** Depths: 1, 2 have depth 1; 3 depth 2; 4 depth 3; 5 depth 4; 6 depth 5, so $h = 5$. Round 1: $[0,0,0,0,1,3,4]$. Round 2: $[0,0,0,0,0,0,1]$. Round 3: $[0,0,0,0,0,0,0]$. Three rounds $= \lceil \lg 5 \rceil$.

2. Prove that after $k$ rounds no pointer has moved more than $2^k$ levels.
   **Solution.** Immediate from the invariant $p[v] = anc_{2^k}(v)$, by induction on $k$.

3. Why does the EREW doubling argument not contradict $O(\lg n)$ EREW list ranking?
   **Solution.** In list ranking no single value has to reach all $n$ cells: each object learns a different number, and the reads are exclusive because every object has a distinct successor. The doubling bound only limits spreading **one** value to many cells.

4. Extend FIND-ROOTS to compute every node's depth. Trace it on the chain $3 \to 2 \to 1 \to 0$.
   **Solution.** Initialise $dist = [0,1,1,1]$; each round do $dist[v] \leftarrow dist[v] + dist[p[v]]$ and $p[v] \leftarrow p[p[v]]$ with old values. Round 1: $dist = [0,1,2,2]$, $p = [0,0,0,1]$. Round 2: $dist = [0,1,2,3]$, $p = [0,0,0,0]$. Depths $0,1,2,3$. (Roots keep $dist = 0$, so adding $dist[root]$ never overcounts.)
