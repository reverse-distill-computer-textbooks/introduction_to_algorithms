# Data Structures

## Introduction
Algorithms tell you *what steps to take*; data structures decide *how information sits in memory* so those steps are fast. In Part III and Part V of CLRS, you move from basic arrays, stacks, and linked lists to hash tables ($O(1)$ expected lookup), balanced search trees ($O(\lg n)$ guaranteed sorted operations), disk-friendly B-trees, mergeable heaps, and union-find sets. Every choice here is an engineering trade-off among lookup speed, memory overhead, worst-case predictability, and supported queries.

**Learning outcomes.** After studying this part you should be able to
- name the dynamic-set operations each structure supports and state their worst-case, expected or amortized costs;
- derive the key bounds: $\Theta(1+\alpha)$ for chaining, $1/(1-\alpha)$ for open addressing, $O(h)$ for BSTs, $2\lg(n+1)$ for red-black trees, $\log_t\frac{n+1}{2}$ for B-trees, $O(\lg\lg u)$ for van Emde Boas trees, $O(m\,\alpha(n))$ for union–find;
- use the three analysis styles of this part — expected (probabilistic), worst-case via a height bound, and amortized via a potential function;
- augment a balanced tree with a new field and argue that it can be maintained;
- choose the right structure for a workload and defend the choice.

## What Problem Is It Solving?
- **Sequential & dynamic linear storage:** Push/pop/splice in $O(1)$ without contiguous resizing ([Stacks, Queues & Deques](#/stack_queue), [Linked Lists](#/linked_list), [Implementing Pointers](#/array_pointers_objects)).
- **Fast dictionary lookup (`insert`, `search`, `delete`):** Answer "is $x$ in the set?" in $O(1)$ expected time ([Hash Tables with Chaining](#/chained_hash_table), [Open Addressing](#/open_addressing), [Universal Hashing](#/hash_functions), [Perfect Hashing](#/perfect_hashing)).
- **Ordered dictionary & range queries (`min`, `successor`, `rank`, `overlap`):** Maintain dynamic sorted order in $O(\lg n)$ time ([BST](#/binary_search_tree), [Red-Black Trees](#/red_black_tree), [AVL Trees](#/avl_tree), [Treaps](#/treap), [Order-Statistic Trees](#/order_statistic_tree), [Interval Trees](#/interval_tree)).
- **Disk/SSD-blocked storage:** Minimize expensive disk reads when data doesn't fit in RAM ([B-Trees](#/b_tree), [2-3-4 Trees](#/two_three_four_tree)).
- **Fast priority queues & meld (`union`, `decrease-key`):** Speed up graph algorithms like Dijkstra ([Binomial Heaps](#/binomial_heap), [Fibonacci Heaps](#/fibonacci_heap), [2-3-4 Heaps](#/two_three_four_heap), [Pairing Heaps](#/pairing_heap)).
- **Integer universe & dynamic connectivity:** Beat $\Omega(\lg n)$ on small integers ([van Emde Boas Trees](#/van_emde_boas_tree)) or track connected components in nearly $O(1)$ ([Disjoint Sets](#/disjoint_set), [Ackermann $\alpha(n)$](#/ackermann_alpha)).

```mermaid
flowchart TD
  D{"What operations do you need?"} -->|Exact key lookup only| H["Hash Table: O(1) expected\nNo range/order queries"]
  D -->|Sorted order / range / predecessor| T{"Fits in RAM?"}
  T -->|Yes| BT["Red-Black / AVL / Treap\nO(lg n) guaranteed"]
  T -->|No: Disk/SSD pages| B["B-Tree: O(log_B n) disk I/Os"]
  D -->|Min + decrease-key + union| HP["Binary / Binomial / Fibonacci Heap"]
  D -->|Merge equivalence classes| UF["Union-Find: O(α(n)) amortized"]
```

## Algorithms & Trade-Offs

| Structure | Lookup / Search | Insert / Delete | Ordered? | Key Trade-Off |
|---|---|---|---|---|
| [Chained Hash Table](#/chained_hash_table) vs. [Open Addressing](#/open_addressing) | $O(1)$ expected | $O(1)$ expected | No | Chaining handles high load factors gracefully using extra pointers; open addressing packs keys into one contiguous cache-friendly array, **but** degrades sharply as load $\alpha \to 1$. |
| [Universal Hashing](#/hash_functions) / [Perfect Hashing](#/perfect_hashing) | $O(1)$ expected / $O(1)$ worst | $O(1)$ / Static | No | Randomizing hash functions defeats adversarial keys; two-level FKS [Perfect Hashing](#/perfect_hashing) guarantees $O(1)$ **worst-case** lookup for static sets (like compiler keyword tables). |
| [Plain BST](#/binary_search_tree) vs. [Red-Black Tree](#/red_black_tree) / [AVL Tree](#/avl_tree) | $O(h)$ vs. $O(\lg n)$ | $O(h)$ vs. $O(\lg n)$ | Yes | Unbalanced BSTs collapse to $\Theta(n)$ height on sorted inserts! [AVL Trees](#/avl_tree) balance more tightly (faster lookups), while [Red-Black Trees](#/red_black_tree) do at most 2 rotations on insert and 3 on delete (faster writes, standard in `std::map`/Linux kernel). |
| [Treaps](#/treap) | $O(\lg n)$ expected | $O(\lg n)$ expected | Yes | Combines BST keys with random heap priorities—much simpler to code than Red-Black rotations, **but** gives probabilistic rather than deterministic height guarantees. |
| [B-Trees](#/b_tree) | $O(\lg n)$ CPU, $O(\log_t n)$ disk | $O(\lg n)$ CPU | Yes | High branching factor $t$ matches OS page size, slashing disk seeks from ~30 to ~3–4 for millions of rows. |
| [Fibonacci Heaps](#/fibonacci_heap) vs. [Pairing](#/pairing_heap) / [2-3-4 Heaps](#/two_three_four_heap) | $O(1)$ min | $O(1)$–$O(\lg n)$ | Priority only | Fibonacci heaps give $O(1)$ amortized `decrease-key` (cutting Dijkstra to $O(E + V \lg V)$), **but** high pointer overhead means [Pairing Heaps](#/pairing_heap) or binary heaps often beat them in real RAM. |
| [van Emde Boas Tree](#/van_emde_boas_tree) | $O(\lg \lg u)$ | $O(\lg \lg u)$ | Yes (ints $0..u$) | Exponentially faster than BSTs when universe $u$ is small/moderate, **but** uses $\Theta(u)$ space and only stores integer keys. |

## Quick Rules of Thumb for CS Students
- **Hash table vs. Balanced BST:** Default to a hash table when you only need exact lookups (`get`/`put`); switch to a balanced BST when you need sorted iteration, `lower_bound`, range queries, or strict worst-case guarantees against hash-flooding attacks.
- **Augmenting trees is a superpower:** Adding one extra field (`size` in [Order-Statistic Trees](#/order_statistic_tree), `max_high` in [Interval Trees](#/interval_tree)) unlocks $O(\lg n)$ rank/select and interval-overlap queries if the field can be recomputed from children in $O(1)$.
- **Union-Find is effectively constant time:** With path compression + union by rank, [Disjoint Sets](#/disjoint_set) runs in $O(\alpha(n))$ amortized where $\alpha(n) \le 4$ for every input size in the physical universe.

## Dynamic sets: the common vocabulary
A **dynamic set** changes over time. Elements are objects with a **key** (and satellite data); operations split into **queries** and **modifying operations**:

| operation | meaning |
|---|---|
| SEARCH($S$, $k$) | pointer to an element with key $k$, or NIL |
| INSERT($S$, $x$), DELETE($S$, $x$) | add / remove the element $x$ (DELETE takes a *pointer*, not a key) |
| MINIMUM, MAXIMUM | element with smallest / largest key (totally ordered keys) |
| SUCCESSOR($S$, $x$), PREDECESSOR | next larger / smaller element |
| UNION($S_1$, $S_2$) | merge two sets (mergeable heaps, disjoint sets) |
| DECREASE-KEY($S$, $x$, $k$) | lower $x$'s key (priority queues) |

A **dictionary** supports SEARCH, INSERT, DELETE; a **priority queue** supports INSERT, MINIMUM, EXTRACT-MIN (and often DECREASE-KEY); an **ordered dictionary** adds MIN/MAX/SUCCESSOR/PREDECESSOR. Which subset you need decides which family of structures applies.

## Three kinds of guarantee
1. **Worst case per operation** — red-black, AVL and B-trees (via a height bound), direct addressing, binomial heaps.
2. **Expected** over random choices of the *algorithm* (universal hashing, treaps, randomised search) or over a probabilistic *input model* (simple uniform hashing, randomly built BSTs). Know which: only algorithmic randomness protects against an adversary.
3. **Amortized** over a sequence — dynamic tables, Fibonacci heaps, union–find, splay-like structures. A single operation may be expensive; any sequence of $m$ operations from an empty structure costs at most the sum of the amortized bounds. Potential method: $\hat c_i = c_i + \Phi(D_i) - \Phi(D_{i-1})$ with $\Phi \ge \Phi(D_0)$, so $\sum c_i \le \sum \hat c_i$.

## Elementary structures
- **Stacks** (LIFO) and **queues** (FIFO) on arrays: PUSH/POP/ENQUEUE/DEQUEUE in $O(1)$; a queue in an array of size $n$ wraps around and holds at most $n-1$ elements if `head == tail` means empty ([stacks and queues](#/stack_queue)).
- **Linked lists**: $O(1)$ insert/delete at a known position, $\Theta(n)$ search; a sentinel removes boundary cases ([linked lists](#/linked_list), [array implementation with a free list](#/array_pointers_objects)).
- **Rooted trees**: binary trees with `left`/`right`/`p`; trees with unbounded branching use the **left-child, right-sibling** representation in $O(n)$ space ([rooted trees](#/rooted_trees)).

## Hashing theory
**Direct addressing** gives worst-case $O(1)$ but needs $\Theta(|U|)$ space ([direct-address tables](#/direct_address_table)). Hashing reduces space to $\Theta(n + m)$ by mapping keys to $m$ slots with $h$.

| scheme | unsuccessful search | successful search | conditions |
|---|---|---|---|
| chaining | $\Theta(1+\alpha)$ | $1 + \frac{\alpha}{2} - \frac{\alpha}{2n}$ | simple uniform hashing (or universal $h$) |
| open addressing | $\le \frac{1}{1-\alpha}$ | $\le \frac{1}{\alpha}\ln\frac{1}{1-\alpha}$ | uniform hashing, $\alpha < 1$ |
| perfect hashing | $O(1)$ worst case | $O(1)$ worst case | static set, $O(n)$ expected space |

**Why $1/(1-\alpha)$:** an unsuccessful search probes an occupied slot with probability $\le \alpha$ at each step, so $\Pr[\ge i \text{ probes}] \le \alpha^{i-1}$ and $E[\text{probes}] \le \sum_{i \ge 1}\alpha^{i-1} = 1/(1-\alpha)$. Inserting is an unsuccessful search, and the successful-search bound averages the insertion costs of the keys present: $\frac1n\sum_{i=0}^{n-1}\frac{m}{m-i} \le \frac1\alpha\ln\frac1{1-\alpha}$. See [open addressing](#/open_addressing).

**Universal hashing.** A family $\mathcal H$ is universal if $\Pr_h[h(k) = h(l)] \le 1/m$ for all $k \ne l$. Then for *any* key set the expected chain length is $\le 1 + \alpha$; the family $((ak + b) \bmod p) \bmod m$ is universal ([hash functions](#/hash_functions)).

**Perfect hashing (FKS).** Level 1 hashes $n$ keys into $m = n$ slots with a universal $h$; slot $j$ with $n_j$ keys gets a secondary table of size $m_j = n_j^2$ and its own universal function, which is collision-free with probability $\ge 1/2$ (expected colliding pairs $\binom{n_j}{2}/n_j^2 < 1/2$). Total expected space $E[\sum n_j^2] < 2n$ ([perfect hashing](#/perfect_hashing)).

**Tails.** With $n$ keys in $n$ slots the *longest* chain is $\Theta(\lg n / \lg\lg n)$ w.h.p.; with open addressing at $\alpha \le 1/2$ the longest probe sequence is $O(\lg n)$ w.h.p. ([hashing bounds](#/hashing_bounds)).

## Search trees: everything is $O(h)$
A [BST](#/binary_search_tree) supports every ordered-dictionary operation in $O(h)$; the inorder walk sorts in $\Theta(n)$. Height ranges from $\lfloor \lg n \rfloor$ to $n - 1$. There are $\frac{1}{n+1}\binom{2n}{n}$ shapes ([Catalan numbers](#/binary_tree_counting)), and a tree built from a random permutation has expected height $O(\lg n)$ ([randomly built BSTs](#/randomly_built_bst)) — but an adversary can feed sorted input. Duplicates need a policy ([equal keys](#/equal_keys_bst)); strings fit [radix trees](#/radix_tree).

**Balanced trees bound $h$:**

| tree | invariant | height bound | rotations per update |
|---|---|---|---|
| [red-black](#/red_black_tree) | root and NIL leaves black; red nodes have black children; equal black-height on all paths | $h \le 2\lg(n+1)$ | insert $\le 2$, delete $\le 3$ |
| [AVL](#/avl_tree) | subtree heights differ by $\le 1$ | $h < 1.4405\lg(n+2)$ | insert $\le 1$ (single or double), delete $O(\lg n)$ |
| [treap](#/treap) | BST on keys, heap on random priorities | $O(\lg n)$ expected | expected $< 2$ per insert |
| [B-tree](#/b_tree), min degree $t$ | $t-1..2t-1$ keys per non-root node, leaves at equal depth | $h \le \log_t\frac{n+1}{2}$ | splits/merges, $O(h)$ |

**Red-black height proof.** By induction, the subtree rooted at $x$ contains at least $2^{bh(x)} - 1$ internal nodes ($bh$ = number of black nodes on any path from $x$ down to a leaf, not counting $x$). Since red nodes cannot be adjacent, at least half the nodes on any root–leaf path are black: $bh(\text{root}) \ge h/2$. So $n \ge 2^{h/2} - 1$, i.e. $h \le 2\lg(n+1)$. A **rotation** is a local $O(1)$ restructuring that preserves the inorder sequence; it is the only structural tool balanced binary trees need. 2-3-4 trees ($t = 2$) correspond to red-black trees: each B-tree node becomes a black node with 0–2 red children. [Joining and splitting](#/rb_join_split) red-black trees also takes $O(\lg n)$.

## Augmenting data structures
The four-step method: choose a base structure, choose additional information, verify it can be maintained, develop the new operations.

**Theorem (augmentation of red-black trees).** If field $f$ of node $x$ can be computed in $O(1)$ from $x$'s own data and the $f$-values of $x.\text{left}$ and $x.\text{right}$, then $f$ can be maintained in all nodes during INSERT and DELETE without affecting the $O(\lg n)$ bound. *Reason:* a change at $x$ propagates only to ancestors ($O(\lg n)$ of them), and each rotation changes $f$ at just the two rotated nodes.

| augmented tree | field | new queries |
|---|---|---|
| [order-statistic tree](#/order_statistic_tree) | `size` = subtree node count | OS-SELECT($i$), OS-RANK($x$) in $O(\lg n)$ |
| [interval tree](#/interval_tree) | `max` = largest high endpoint in subtree | overlap search in $O(\lg n)$ |
| [max-overlap tree](#/augmentation_problems) | subtree sum, max prefix sum | point of maximum overlap in $O(1)$ |

Counter-examples: "depth of $x$" or "rank of $x$" depend on ancestors or on the whole tree and change in $\Theta(n)$ nodes after one insertion — not maintainable this way.

## Mergeable heaps and amortization

| operation | binary heap | [binomial heap](#/binomial_heap) | [Fibonacci heap](#/fibonacci_heap) (amortized) | [linked lists](#/mergeable_heaps_lists) (sorted / unsorted) |
|---|---|---|---|---|
| INSERT | $\Theta(\lg n)$ | $O(\lg n)$, $O(1)$ amortized | $O(1)$ | $O(n)$ / $O(1)$ |
| MINIMUM | $\Theta(1)$ | $O(\lg n)$ | $O(1)$ | $O(1)$ / $O(n)$ |
| EXTRACT-MIN | $\Theta(\lg n)$ | $\Theta(\lg n)$ | $O(\lg n)$ | $O(1)$ / $O(n)$ |
| UNION | $\Theta(n)$ | $O(\lg n)$ | $O(1)$ | $O(n)$ / $O(1)$ |
| DECREASE-KEY | $\Theta(\lg n)$ | $\Theta(\lg n)$ | $O(1)$ | — |
| DELETE | $\Theta(\lg n)$ | $\Theta(\lg n)$ | $O(\lg n)$ | — |

Binomial heaps mirror binary addition (one $B_k$ per 1-bit of $n$); Fibonacci heaps are lazy binomial heaps analysed with $\Phi = t(H) + 2m(H)$ and the degree bound $D(n) \le \log_\varphi n$ from Fibonacci subtree sizes. [Pairing heaps](#/pairing_heap) and [2-3-4 heaps](#/two_three_four_heap) are alternatives. The payoff: Dijkstra and Prim in $O(E + V\lg V)$.

## Integer keys: van Emde Boas trees
When keys are integers in $\{0, \dots, u-1\}$, comparison lower bounds no longer apply. A [proto-vEB](#/proto_veb_tree) structure splits the universe into $\sqrt u$ clusters of size $\sqrt u$ plus a summary, giving recurrences like $T(u) = 2T(\sqrt u) + O(1)$ — only $\Theta(\lg u)$. The real [vEB tree](#/van_emde_boas_tree) stores `min` and `max` outside the clusters so each operation recurses only once: $T(u) = T(\sqrt u) + O(1)$. Substituting $m = \lg u$ and $S(m) = T(2^m)$ gives $S(m) = S(m/2) + O(1) = O(\lg m)$, so every operation (MEMBER, INSERT, DELETE, SUCCESSOR, PREDECESSOR) is $O(\lg\lg u)$; MIN/MAX are $O(1)$. Space $\Theta(u)$.

## Disjoint sets
Linked lists with weighted union: $O(m + n\lg n)$. Forests with union by rank and path compression: $O(m\,\alpha(n))$, tight; $\alpha(n) \le 4$ for $n \le A_4(1)$ ([disjoint sets](#/disjoint_set), [Ackermann and α](#/ackermann_alpha)). Applications: connected components, [Kruskal](#/mst_kruskal), [offline minimum and offline LCA](#/offline_disjoint_set_apps).

## Lower bounds that frame the chapter
- **Comparison-based search** in a set of $n$ keys needs $\Omega(\lg n)$ comparisons in the worst case (a decision tree with $\ge n+1$ outcomes has height $\ge \lg(n+1)$), so balanced trees are optimal among comparison structures; hashing escapes by computing addresses, vEB by using the bits of integer keys.
- **Priority queues:** a comparison-based structure cannot make both INSERT and EXTRACT-MIN cost $o(\lg n)$ amortized, or $n$ inserts followed by $n$ extract-mins would sort in $o(n\lg n)$ comparisons, contradicting the [sorting lower bound](#/decision_tree_lower_bound). Fibonacci heaps keep INSERT $O(1)$ and pay $O(\lg n)$ in EXTRACT-MIN.
- **Union–find:** $\Omega(m\,\alpha(n))$ in the pointer-machine model.

## Edition notes
Binomial heaps appear in the 1st–2nd editions, Fibonacci heaps in the 1st–3rd, perfect hashing in the 2nd–3rd, van Emde Boas trees in the 3rd, and the array implementation of pointers in the 1st–3rd. Chapter numbers move between editions (e.g. disjoint sets are Chapter 22 in the 1st and 2nd editions, 21 in the 3rd and 19 in the 4th); each algorithm page lists its own edition tags.

## Common mistakes / exam traps
- Quoting $O(1)$ for hashing without saying *expected* (and under which assumption); the worst case is $\Theta(n)$.
- Forgetting that DELETE takes an element pointer; delete-by-key includes a search.
- Writing $O(\lg n)$ for a plain BST; it is $O(h)$, up to $\Theta(n)$.
- Using $\alpha \ge 1$ with open addressing (impossible) or forgetting that its cost explodes as $\alpha \to 1$.
- Treating amortized bounds as per-operation worst-case bounds (a Fibonacci EXTRACT-MIN can cost $\Theta(n)$).
- Augmenting with fields that depend on ancestors (depth, global rank).
- Confusing B-tree minimum degree $t$ with "order"; forgetting that the root may have one key.
- Calling $\alpha(n)$ a constant, or claiming union by rank alone gives $O(m\,\alpha(n))$.
- Saying the inverse Ackermann function is $\lg^* n$ — it grows far more slowly.
- Comparing structures without matching the operation set (a binary heap has no fast UNION; a hash table has no SUCCESSOR).

## Cheat sheet

| structure | search | insert | delete | min | succ | union | space | type of bound |
|---|---|---|---|---|---|---|---|---|
| unsorted list | $n$ | $1$ | $1$* | $n$ | $n$ | $1$ | $n$ | worst |
| sorted list | $n$ | $n$ | $1$* | $1$ | $1$ | $n$ | $n$ | worst |
| direct address | $1$ | $1$ | $1$ | $u$ | $u$ | – | $u$ | worst |
| hash table (chaining) | $1+\alpha$ | $1$ | $1$* | $n+m$ | $n+m$ | – | $n+m$ | expected |
| BST | $h$ | $h$ | $h$ | $h$ | $h$ | – | $n$ | worst ($h \le n-1$) |
| red-black / AVL | $\lg n$ | $\lg n$ | $\lg n$ | $\lg n$ | $\lg n$ | – | $n$ | worst |
| B-tree (disk accesses) | $\log_t n$ | $\log_t n$ | $\log_t n$ | $\log_t n$ | $\log_t n$ | – | $n$ | worst |
| vEB | $\lg\lg u$ | $\lg\lg u$ | $\lg\lg u$ | $1$ | $\lg\lg u$ | – | $u$ | worst |
| binomial heap | – | $\lg n$ | $\lg n$ | $\lg n$ | – | $\lg n$ | $n$ | worst |
| Fibonacci heap | – | $1$ | $\lg n$ | $1$ | – | $1$ | $n$ | amortized |
| union–find forest | find $\alpha(n)$ | – | – | – | – | $\alpha(n)$ | $n$ | amortized |

(*given a pointer to the element and a doubly linked list.) All entries are $O(\cdot)$.

Key formulas: $\alpha = n/m$; chaining successful $1 + \alpha/2 - \alpha/(2n)$; open addressing $\frac{1}{1-\alpha}$ and $\frac1\alpha\ln\frac{1}{1-\alpha}$; red-black $h \le 2\lg(n+1)$; AVL $N(h) = N(h-1) + N(h-2) + 1$; B-tree $n \ge 2t^h - 1$; Catalan $b_n = \binom{2n}{n}/(n+1)$; binomial tree $B_k$: $2^k$ nodes, $\binom{k}{i}$ at depth $i$; Fibonacci heap $\text{size}(x) \ge F_{k+2} \ge \varphi^k$; vEB $T(u) = T(\sqrt u) + O(1)$; union–find $O(m\,\alpha(n))$.

## Practice problems
1. **Choosing a structure.** For each workload pick a structure and justify: (a) a spell-checker's fixed dictionary of 200 000 words; (b) a leaderboard that must report the $k$-th best score after every update; (c) a scheduler that repeatedly needs the earliest deadline, with deadlines lowered over time; (d) a filesystem index of $10^9$ file names on disk.

   **Solution.** (a) Static set, exact lookups: perfect hashing (worst-case $O(1)$, $O(n)$ space) or an ordinary hash table. (b) Order statistics under updates: an order-statistic red-black tree, $O(\lg n)$ per update and per OS-SELECT. (c) Priority queue with DECREASE-KEY: binary heap ($O(\lg n)$ each) or Fibonacci heap ($O(1)$ amortized decrease-key). (d) Disk-resident ordered data: a B-tree / B⁺-tree with large $t$, $O(\log_t n)$ disk accesses (3–4 for $t$ in the hundreds).

2. **Open addressing vs. chaining.** Compute the expected number of probes for unsuccessful and successful searches with open addressing at $\alpha = 0.5, 0.75, 0.9$, and compare with chaining's successful search at the same $\alpha$.

   **Solution.** Unsuccessful $1/(1-\alpha)$: 2, 4, 10. Successful $\frac1\alpha\ln\frac1{1-\alpha}$: 1.39, 1.85, 2.56. Chaining successful $\approx 1 + \alpha/2$: 1.25, 1.375, 1.45. Open addressing is competitive at moderate load but degrades rapidly near $\alpha = 1$.

3. **Height bounds.** What is the maximum possible height of a red-black tree and of an AVL tree with $10^6$ nodes? How does that compare with $\lg n$?

   **Solution.** Red-black: $2\lg(10^6 + 1) \approx 39.86$, so $h \le 39$. AVL: $1.4405\lg(10^6 + 2) \approx 28.7$, so $h \le 28$ (the exact maximum, from $N(h) = F_{h+3} - 1 \le 10^6$, is 27). $\lg 10^6 \approx 19.9$, so the minimum possible height is 19. Both are within a small constant factor of optimal.

4. **Red-black black-height.** Using the convention that $bh(x)$ counts the black nodes on a path from $x$ down to a NIL leaf, excluding $x$ but including the NIL, prove that a subtree whose root has black-height 3 contains at least 7 internal nodes, and give a tree achieving exactly 7.

   **Solution.** Induction: a node with $bh(x) = b$ has children of black-height $\ge b - 1$, each rooting $\ge 2^{b-1} - 1$ internal nodes, so $x$'s subtree has $\ge 2(2^{b-1} - 1) + 1 = 2^b - 1$; the base case is a NIL leaf ($b = 0$, 0 nodes). For $b = 3$ this gives $\ge 7$. Tight example: a perfect binary tree of 7 black nodes (height 2) — every path from the root meets a black child, a black grandchild and a black NIL: $bh = 3$ with exactly 7 internal nodes.

5. **Augmentation test.** Which of these fields can be maintained in a red-black tree in $O(\lg n)$ per update: (a) subtree size; (b) subtree height; (c) depth of the node; (d) the minimum key in the subtree; (e) the number of nodes with smaller keys?

   **Solution.** (a), (b), (d) yes: each is $O(1)$ from the node and its children ($1 + $ sizes; $1 + \max$ of heights; left child's min, or own key if no left child). (c) no: one rotation changes the depth of every node in two subtrees. (e) no: it is the global rank — inserting a small key changes it in $\Theta(n)$ nodes; compute it on demand with OS-RANK instead.

6. **vEB recurrence.** Solve $T(u) = T(\sqrt u) + 1$, $T(2) = 1$, exactly for $u = 2^{32}$, and contrast with $T'(u) = 2T'(\sqrt u) + 1$.

   **Solution.** With $u = 2^{2^k}$: $T(2^{32}) = T(2^{16}) + 1 = \dots = T(2) + 5 = 6 = \lg\lg u + 1$. For $T'$: $S'(m) = 2S'(m/2) + 1$ with $m = \lg u$ gives $\Theta(m) = \Theta(\lg u)$ — e.g. $T'(2^{32}) = 2^5 T'(2) + 31 = 63$. The single recursive call is what makes vEB doubly logarithmic.

7. **Graph algorithms and heaps.** Estimate the cost of Dijkstra on a graph with $V = 10^4$ and $E = 10^6$ using a binary heap and a Fibonacci heap.

   **Solution.** Binary heap: $O((V + E)\lg V) \approx 1.01 \times 10^6 \cdot 13.3 \approx 1.3 \times 10^7$. Fibonacci heap: $O(E + V\lg V) \approx 10^6 + 1.3 \times 10^5 \approx 1.1 \times 10^6$ — about 12× fewer basic steps, though constant factors narrow the gap in practice.

8. **B-tree capacity.** A B-tree has $t = 50$ and height 3. What is the minimum number of keys, and how many disk reads does a search need?

   **Solution.** $n \ge 2t^h - 1 = 2 \cdot 125\,000 - 1 = 249\,999$ keys. A search visits one node per level, 4 nodes (root to leaf), i.e. at most 4 disk reads (3 if the root is kept in memory).

9. **Priority-queue lower bound.** Show that no comparison-based priority queue supports INSERT in $O(1)$ worst case *and* EXTRACT-MIN in $O(1)$ amortized.

   **Solution.** Otherwise insert $n$ arbitrary keys ($O(n)$) and extract the minimum $n$ times ($O(n)$ amortized total): the extracted keys come out sorted, so we would sort with $O(n)$ comparisons, contradicting the $\Omega(n\lg n)$ comparison-sorting lower bound.

10. **Union–find vs. relabelling.** Maintaining an array `label[v]` and relabelling the smaller component on every union is the linked-list method. For $n = 10^6$ elements merged into one set, bound the total relabellings and compare with forests.

    **Solution.** Each element is relabelled at most $\lg 10^6 \approx 20$ times (its component doubles each time), so at most $2 \times 10^7$ relabellings in total, $O(m + n\lg n)$. Forests with both heuristics need $O(m\,\alpha(n))$ with $\alpha(10^6) = 4$ — about 5× fewer steps for $m \approx n$, and the gap grows with $n$.
