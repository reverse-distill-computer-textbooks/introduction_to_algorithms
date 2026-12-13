# Huffman Codes

## What it is
A **prefix code** assigns each character a bit string such that no codeword is a prefix of another, so an encoded message can be decoded unambiguously left to right. **Huffman's algorithm** constructs an *optimal* prefix code — the one minimising the total encoded length `B(T) = Σ f(c)·d_T(c)` — and typically saves 20–90 % over fixed-length codes.

**Definitions.** An alphabet $C$ with frequency $f(c) > 0$ for each character. A *binary code* maps each $c$ to a bit string; a *fixed-length* code uses $\lceil \lg |C| \rceil$ bits for every character, a *variable-length* code gives frequent characters shorter words. A prefix code corresponds to a binary tree $T$ whose leaves are the characters: the codeword of $c$ is the path from the root (0 = left, 1 = right), and its length is the depth $d_T(c)$. The cost of the tree is $B(T) = \sum_{c \in C} f(c)\, d_T(c)$, the number of bits needed to encode a file with these frequencies. An optimal code is always represented by a **full** binary tree (every internal node has two children): if a node had one child, contracting that edge would shorten every codeword below it.

## How it works
Treat the code as a binary tree whose leaves are characters (left edge = 0, right edge = 1). Start with `n` leaves in a min-priority queue keyed by frequency; repeat `n−1` times: extract the two lowest-frequency nodes `x, y`, create a parent with frequency `f(x)+f(y)` and put it back. The last remaining node is the root.

```mermaid
flowchart TB
  r["100"] -->|0| a["a:45"]
  r -->|1| n55["55"]
  n55 -->|0| n25["25"]
  n55 -->|1| n30["30"]
  n25 -->|0| c["c:12"]
  n25 -->|1| b["b:13"]
  n30 -->|0| n14["14"]
  n30 -->|1| d["d:16"]
  n14 -->|0| f["f:5"]
  n14 -->|1| e["e:9"]
```
**Correctness.** *Greedy choice* (Lemma 16.2): the two least frequent characters are siblings at maximum depth in some optimal tree (exchange argument). *Optimal substructure* (Lemma 16.3): merging them into a single symbol yields a problem whose optimal tree gives an optimal tree for the original.

### Pseudocode
```text
HUFFMAN(C)                         // C: characters with frequencies, n = |C|
  Q = min-priority queue of the n leaves, keyed by f
  for i = 1 to n - 1
      allocate a new node z
      z.left  = x = EXTRACT-MIN(Q)
      z.right = y = EXTRACT-MIN(Q)
      z.freq  = x.freq + y.freq
      INSERT(Q, z)
  return EXTRACT-MIN(Q)            // the root

DECODE(T, bits)
  v = T.root
  for each bit b
      v = (b == 0) ? v.left : v.right
      if v is a leaf:  output v.char;  v = T.root
```
Each merge adds one internal node, so after $n-1$ merges a single tree with $n$ leaves and $n-1$ internal nodes remains.

**A useful identity.** Every internal node's frequency is the total frequency of the leaves below it, and a leaf at depth $d$ lies below exactly $d$ internal nodes. Hence $B(T) = \sum_{\text{internal } z} z.\mathit{freq}$ — the sum of all merge costs.

## Correctness
**Greedy choice.** Let $x, y$ be the two least frequent characters. Take any optimal full tree $T$ and two sibling leaves $a, b$ at maximum depth (they exist because the tree is full). Swap $x$ with $a$: since $f(x) \le f(a)$ and $d_T(x) \le d_T(a)$, the cost changes by $(f(a) - f(x))(d_T(x) - d_T(a)) \le 0$. Then swap $y$ with $b$ in the same way. The new tree is still optimal and has $x, y$ as deepest siblings. ∎

**Optimal substructure.** Let $C' = C - \{x, y\} \cup \{z\}$ with $f(z) = f(x) + f(y)$. If $T'$ is a tree for $C'$, replacing the leaf $z$ by an internal node with children $x, y$ gives a tree $T$ for $C$ with $B(T) = B(T') + f(x) + f(y)$ (both $x$ and $y$ are one level deeper than $z$ was). Suppose $T'$ is optimal for $C'$ but $T$ is not optimal for $C$. By the greedy-choice lemma there is an optimal tree $T''$ for $C$ in which $x, y$ are siblings; merging them gives a tree for $C'$ of cost $B(T'') - f(x) - f(y) < B(T) - f(x) - f(y) = B(T')$, contradicting the optimality of $T'$. ∎

**Induction.** HUFFMAN first merges the two least frequent nodes and then (recursively) builds an optimal tree for the reduced alphabet; by the two lemmas the result is optimal. Note that the lemmas say *some* optimal tree has this shape: Huffman trees are not unique when frequencies tie, but they all have the same cost.

## Worked example
Frequencies (my own, per 100 characters): a 30, b 25, c 20, d 12, e 8, f 5.

```text
queue: 5 8 12 20 25 30
merge 5 (f) + 8 (e)    → 13      queue: 12 13 20 25 30
merge 12 (d) + 13      → 25      queue: 20 25 25 30
merge 20 (c) + 25 (b)  → 45      queue: 25 30 45      (tie: either 25 may be taken)
merge 25 (d,e,f) + 30 (a) → 55   queue: 45 55
merge 45 + 55          → 100     root
```
One resulting code (ties resolved as in the implementation): a = 11, b = 01, c = 00, d = 100, e = 1011, f = 1010. Cost:
$$B = 30\cdot2 + 25\cdot2 + 20\cdot2 + 12\cdot3 + 8\cdot4 + 5\cdot4 = 238 \text{ bits},$$
equal to the sum of the merge costs $13 + 25 + 45 + 55 + 100 = 238$. A fixed-length code needs 3 bits per character, 300 bits, so Huffman saves about 21%. The word "face" encodes as `1010 11 00 1011` = `101011001011` and decodes back by walking the tree.

## Complexity
`O(n lg n)` with a binary heap (`O(n lg lg n)` with a van Emde Boas tree; `O(n)` if frequencies are pre-sorted using two queues).

With a binary heap: BUILD-MIN-HEAP is $O(n)$, and the $n-1$ iterations do two EXTRACT-MINs and one INSERT, $O(\lg n)$ each. *Two-queue method:* keep the sorted leaves in queue 1 and the merged nodes in queue 2; merged frequencies are produced in non-decreasing order, so queue 2 stays sorted, and the two smallest nodes are always at the fronts of the queues — Θ(n) after sorting. Space: $2n - 1$ tree nodes.

## When to use it
DEFLATE/zip/gzip, JPEG and MP3 entropy coding stages, and any symbol-compression with known statistics. Arithmetic coding or ANS get closer to the entropy bound for skewed distributions.

*Companion material:* with probabilities $p_c = f(c)/\sum f$, the average codeword length $L$ of a Huffman code satisfies $H \le L < H + 1$ where $H = -\sum_c p_c \lg p_c$ is the entropy. For the example, $H \approx 2.360$ and $L = 2.38$ bits per character. Huffman is a classic member of the greedy family with [activity selection](#/activity_selection) and the [matroid](#/matroid_greedy) framework; merging adjacent pieces only gives the different [string-breaking](#/breaking_a_string) problem.

## In this implementation
Arena-based tree with a `BinaryHeap<Reverse<(freq, id)>>`; `encode`/`decode` round-trip messages, and the tests verify prefix-freeness and the book's example (224 bits for 100 symbols).

In Python, `huffman(freqs)` takes `(symbol, frequency)` pairs and uses `heapq` with `(freq, node index)` keys, so ties are broken by creation order; `HuffmanTree.codes()` gives a one-symbol alphabet the codeword `0`, and `cost()` returns $B(T)$ as the sum of internal-node frequencies.

## Exam traps
* Always merge the **two smallest** current nodes — including merged nodes, not only original characters.
* Huffman codes are not unique (ties, and swapping left/right children), so two different correct answers can have different codewords; the **cost** is what must match.
* $B(T)$ counts bits for the whole file; divide by the total frequency for bits per character.
* A prefix code is required for unambiguous left-to-right decoding; a code like {0, 01} is uniquely decodable only with look-ahead and is not a prefix code.
* $n$ characters need exactly $n - 1$ merges; a single character still needs a 1-bit codeword in practice.

## Practice problems
1. Build a Huffman code for w 1, x 1, y 2, z 4 and compute its cost.
   **Solution.** Merge 1 + 1 = 2; merge 2 (y) + 2 = 4; merge 4 (z) + 4 = 8. Codes: z = 0, y = 10, w = 110, x = 111 (up to 0/1 swaps). Cost $4\cdot1 + 2\cdot2 + 1\cdot3 + 1\cdot3 = 14$ = merge costs $2 + 4 + 8$.
2. Four characters all have frequency 3. What does Huffman produce?
   **Solution.** Merge 3 + 3 = 6, then 3 + 3 = 6, then 6 + 6 = 12: every codeword has 2 bits, cost 24 — the fixed-length code is optimal when all frequencies are equal and $n$ is a power of 2.
3. Frequencies 1, 1, 2, 3, 5, 8 (Fibonacci numbers). Describe the tree and its cost.
   **Solution.** Each merge combines the newest internal node with the next character (1+1 = 2, 2+2 = 4, 4+3 = 7, 7+5 = 12, 12+8 = 20), giving a "caterpillar" tree of depth 5: codeword lengths 1, 2, 3, 4, 5, 5 for 8, 5, 3, 2, 1, 1. Cost $8 + 10 + 9 + 8 + 5 + 5 = 45 = 2 + 4 + 7 + 12 + 20$.
4. Using the code from the worked example, decode `100011010`.
   **Solution.** `100` = d, `01` = b, `1010` = f: "dbf".
5. Prove that an optimal prefix-code tree must be full.
   **Solution.** If an internal node $u$ has only one child $v$, replace $u$ by $v$ (move the subtree of $v$ up one level). Every leaf under $v$ gets one bit shorter and all other codewords are unchanged, so $B$ strictly decreases (frequencies are positive) and the code stays prefix-free. Hence a tree with such a node is not optimal.
