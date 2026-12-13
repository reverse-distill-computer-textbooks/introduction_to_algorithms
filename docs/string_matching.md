# String Matching

## Introduction
Whenever you hit `Ctrl+F` in a browser, run `grep`, or align DNA sequences against a 3-billion-letter genome, you are solving **String Matching** (CLRS Ch. 32; `Ch. 34` in 1e). The naive loop works fine on small English text, **but** gets crushed into $O(nm)$ time by repetitive inputs like `"aaaaaa...ab"` and completely stalls if you have to search the *same* giant genome thousands of times.

## Learning Outcomes
After working through this page and the linked algorithm pages you should be able to:
- State the string-matching problem precisely (valid shifts, prefixes/suffixes, the overlapping-suffix lemma) and analyse the naive matcher.
- Run Rabin–Karp by hand, explain spurious hits, and derive its worst-case and expected running times.
- Build the string-matching automaton and the prefix function for a given pattern, prove why they are correct, and prove KMP's $\Theta(n + m)$ bound with a potential function.
- Apply Boyer–Moore's bad-character and good-suffix rules, and explain when right-to-left scanning is sublinear and when it is quadratic.
- Build a suffix array and LCP array, use them for pattern search and repeat problems, and explain the linear-time DC3 construction and the Burrows–Wheeler transform.
- Choose the right tool for a scenario (one-off search, streaming text, many patterns, fixed corpus, 2-D data, wildcard patterns).

## What Problem Is It Solving?
- **Exact online pattern search (preprocess the pattern $P$ of length $m$, stream text $T$ of length $n$):** Find every shift where $P$ occurs inside $T$ without backing up or paying $O(nm)$ ([Naive](#/naive_string_matcher), [Rabin-Karp](#/rabin_karp), [Finite Automaton](#/finite_automaton_matcher), [Knuth-Morris-Pratt (KMP)](#/kmp), [Boyer-Moore](#/boyer_moore), [2D Pattern Matching](#/two_d_string_matching), [Gap Matching](#/gap_string_matching)).
- **Index the *text* $T$ once so queries take $O(m \lg n)$ (4th edition §32.5 + Problems 32-2/32-3):** Build a compact sorted suffix index and invertibly compress text ([Suffix Arrays & LCP](#/suffix_array), [Linear-Time DC3 Suffix Array & Burrows-Wheeler Transform](#/burrows_wheeler_linear_sa)).

```mermaid
flowchart TD
  Q{"Are you preprocessing the\npattern P or the giant text T?"} -->|Pattern P (stream text T once)| PAT["Online Matchers\nKMP: O(n+m) always · Rabin-Karp: rolling hash · Boyer-Moore: sublinear average"]
  Q -->|Giant Text T (many queries / compression)| TXT["Text Index\nSuffix Array + LCP · DC3 O(n) build · BWT"]
```

## Notation and Basic Facts
- Text $T[1..n]$ and pattern $P[1..m]$ over a finite alphabet $\Sigma$ ($m \le n$). $\Sigma^*$ is the set of finite strings, $\varepsilon$ the empty string.
- **Shift** $s$, $0 \le s \le n - m$, is **valid** if $T[s+1..s+m] = P$. The problem is to report *all* valid shifts (they may overlap).
- **Prefix / suffix:** $w \sqsubset x$ if $x = wy$; $w \sqsupset x$ if $x = yw$. $P_k = P[1..k]$, $T_k = T[1..k]$. So $s$ is valid iff $P \sqsupset T_{s+m}$.
- **Overlapping-suffix lemma.** If $x \sqsupset z$ and $y \sqsupset z$, then $|x| \le |y| \Rightarrow x \sqsupset y$, $|y| \le |x| \Rightarrow y \sqsupset x$, and $|x| = |y| \Rightarrow x = y$. (Both are the last few characters of the same string $z$.)
- **Border** of $x$: a string that is both a proper prefix and a proper suffix of $x$. **Period** $p$ of $x$: $x[i] = x[i+p]$ whenever both are defined. Duality: $x$ has period $p$ iff it has a border of length $|x| - p$.
- **Cost model:** comparing two strings costs one unit per character compared, stopping at the first mismatch; preprocessing time and matching time are reported separately.

## Algorithms & Trade-Offs

| Algorithm | Preprocessing | Search Time | Space | Key Trade-Off |
|---|---|---|---|---|
| [Naive Matcher](#/naive_string_matcher) | $0$ | $\Theta((n-m+1)m)$ worst; $O(n)$ on random English | $O(1)$ | Zero setup and great on short random text, **but** quadratic on repetitive strings (`P = "aa...ab"` in `T = "aa...a"`). |
| [Rabin-Karp](#/rabin_karp) | $\Theta(m)$ | $\Theta(n+m)$ expected / $O(nm)$ worst | $O(1)$ | Uses a rolling polynomial hash so it easily generalizes to searching for **multiple patterns at once** or [2D images](#/two_d_string_matching), **but** needs character-by-character verification on hash hits. |
| [Finite Automaton](#/finite_automaton_matcher) | $O(m \cdot |\Sigma|)$ | **$\Theta(n)$** (strictly 1 step per text char!) | $O(m \cdot |\Sigma|)$ | Fastest possible scan loop once built, **but** transition table explodes if alphabet $|\Sigma|$ is huge (Unicode!). |
| [Knuth-Morris-Pratt (KMP)](#/kmp) | $\Theta(m)$ | **$\Theta(n)$** worst case | $\Theta(m)$ | Compresses the automaton into a single `π` failure-function array independent of alphabet size $|\Sigma|$—rock-solid linear worst-case guarantees. |
| [Boyer-Moore](#/boyer_moore) | $\Theta(m + |\Sigma|)$ | **$O(n/m)$ best/typical**; $O(nm)$ worst (Galil variant $O(n)$) | $\Theta(m + |\Sigma|)$ | Matches *right-to-left* so mismatches near the end jump forward up to $m$ characters at a time—fastest in practice for long patterns in `grep` (`1e §34.5`), though slightly trickier to implement. |
| [Suffix Array & LCP](#/suffix_array) / [DC3 + BWT](#/burrows_wheeler_linear_sa) | $O(n \lg n)$ prefix-doubling or **$O(n)$** DC3 | $O(m \lg n)$ or $O(m)$ | $\Theta(n)$ | Builds an index over the *entire* text $T$, paying off massively when querying thousands of patterns against one fixed corpus or compressing via [Burrows-Wheeler Transform](#/burrows_wheeler_linear_sa) (`bzip2`). |

The three problem variants in this part each reuse one of the main matchers: [Gap Matching](#/gap_string_matching) (wildcards that match any string) runs [KMP](#/kmp) piece by piece in $O(n + m)$; [2D Pattern Matching](#/two_d_string_matching) nests two Rabin–Karp passes in $O(n^2 + m^2)$ expected time; the [Repetition Matcher](#/repetition_factor) uses the prefix function to compute $\rho^*(P)$ and then matches in $O(\rho^*(P)\,n + m)$ with $O(1)$ extra space during the scan.

## Unifying Theory

### 1. Online matching = tracking the longest pattern prefix that ends here
Define the **suffix function** $\sigma(x) = \max\{k : P_k \sqsupset x\}$. A shift ending at position $i$ is valid exactly when $\sigma(T_i) = m$. Every linear-time online matcher maintains $\sigma(T_i)$ as it reads $T[i]$:
- The key identity is the **recursion lemma**: if $q = \sigma(x)$ then $\sigma(xa) = \sigma(P_q a)$. Everything about the text that matters for the future is summarised by the single number $q$.
- The **finite automaton** stores $\delta(q, a) = \sigma(P_q a)$ for every state and letter, so each text character costs one table look-up ($\Theta(n)$ matching, $O(m|\Sigma|)$ preprocessing).
- **KMP** stores only the forward edge $q \to q+1$ and the prefix function $\pi$; on a mismatch it walks the candidate list $\pi^*[q] = \{\pi[q], \pi^{(2)}[q], \dots, 0\}$, which by the *prefix-function iteration lemma* is exactly the set of border lengths of $P_q$. The walk is the automaton's transition computed on demand.
- **Amortisation:** with potential $\Phi = q$, each text character raises $\Phi$ by at most 1 and each fall-back lowers it, so there are at most $n$ fall-backs in total (at most $2n$ distinct character comparisons). The same argument with $\Phi = k$ gives $\Theta(m)$ for computing $\pi$. Compare the stack argument for [MULTIPOP](#/multipop_stack).

### 2. Borders, periods and repetitions
- Smallest period of $P$: $m - \pi[m]$. All periods: $m - b$ for each border length $b \in \pi^*[m]$.
- **Periodicity lemma (Fine–Wilf), companion material:** if $x$ has periods $p$ and $q$ and $|x| \ge p + q - \gcd(p, q)$, then $\gcd(p, q)$ is also a period. The bound is tight.
- **Repetition factor** $\rho(y)$: with $p = |y| - \pi[|y|]$, $\rho(y) = |y|/p$ if $p$ divides $|y|$, otherwise 1. This powers the [repetition matcher](#/repetition_factor), whose jump $\lceil q/(\rho^* + 1)\rceil$ is safe because a smaller jump would create a prefix with repetition factor above $\rho^*$.
- After a full match, all good matchers move by the **period** (KMP: $q \leftarrow \pi[m]$; Boyer–Moore: $\gamma[0] = m - \pi[m]$), never by $m$, so overlapping occurrences survive.

### 3. Fingerprints (hashing)
Rabin–Karp maps each length-$m$ window to $t_s = \text{value}_d(\text{window}) \bmod q$, updated in $O(1)$:
$$t_{s+1} = \big(d\,(t_s - T[s+1]\,h) + T[s+m+1]\big) \bmod q, \qquad h = d^{m-1} \bmod q.$$
- **One-sided error filter:** $t_s \ne p$ proves a mismatch; $t_s = p$ must be verified (else it is a spurious hit). Correctness never depends on the hash.
- Expected cost $O(n) + O(m(v + n/q))$ for $v$ valid shifts under a random-hash assumption; worst case $\Theta((n-m+1)m)$. With a random base modulo a prime $q$, two different windows collide with probability at most $(m-1)/q$ (a nonzero polynomial of degree $\le m - 1$ has at most $m - 1$ roots mod $q$).
- Hashing composes: hash rows, then treat row hashes as digits of a column hash ([2-D matching](#/two_d_string_matching)), or put many pattern hashes in a set.

### 4. Skipping text, and lower bounds
- **Boyer–Moore** compares right to left. The bad-character rule $j - \lambda[c]$ and the good-suffix rule $\gamma[j]$ each give a shift that skips only invalid shifts, so their maximum is safe. On large alphabets a typical alignment costs one comparison and moves almost $m$.
- **Best possible (adversary argument):** any correct algorithm must read at least $\lfloor n/m \rfloor$ text characters on a text with no occurrence, because if some block of $m$ consecutive positions is never read, the adversary could have placed $P$ there. Boyer–Moore's best case $\approx n/m$ is therefore optimal.
- **Worst case:** for $P = a^m$ and $T = a^n$, an algorithm that never reads $T[i]$ cannot tell whether it is `a` or `b`, which changes the set of valid shifts; so every position must be read, $\Omega(n)$. KMP and the automaton meet this bound; the naive matcher and plain Boyer–Moore can take $\Theta(nm)$.

### 5. Indexing the text instead of the pattern
- All occurrences of $P$ are the suffixes that start with $P$, which form **one contiguous block of the suffix array**; two binary searches find it in $O(m \lg n)$.
- Construction: prefix doubling sorts by $1, 2, 4, \dots$ characters using rank pairs ($O(n \lg n)$ with radix sort); [DC3](#/burrows_wheeler_linear_sa) achieves $\Theta(n)$ via $T(n) = T(2n/3) + \Theta(n)$.
- **LCP array** (Kasai, $O(n)$ by the $h - 1$ lemma) answers repeat questions: longest repeated substring $= \max LCP$; distinct substrings $= n(n+1)/2 - \sum LCP$.
- **BWT** $L[r] = S[SA[r] - 1]$ for $S = T\$$; inverted by $LF(r) = C[L[r]] + \text{Occ}(L[r], r)$, which reads the text backwards. The same $C$/Occ tables count pattern occurrences by backward search in $O(m)$ steps (FM-index).

## How the Algorithms Relate

```mermaid
flowchart TD
  N["Naive: compare at every shift"] -->|"filter shifts with a hash"| RK["Rabin-Karp"]
  RK --> TWO["2-D matching (rows, then columns)"]
  N -->|"remember the longest prefix that matched"| FA["Finite automaton δ(q,a) = σ(P_q a)"]
  FA -->|"store only π, compute δ on demand"| KMP["KMP"]
  KMP --> GAP["Gap matching (pieces in order)"]
  KMP --> REP["Repetition factor ρ, ρ*"]
  N -->|"scan right to left, skip"| BM["Boyer-Moore"]
  KMP -->|"period m - π[m] after a match"| BM
  N -->|"preprocess the text instead"| SA["Suffix array + LCP"]
  SA --> DC3["DC3 linear construction"]
  SA --> BWT["Burrows-Wheeler transform"]
```

## Worked Comparison on Two Inputs
All counts below were produced by running the repo's Python implementations (character comparisons; for the automaton, table look-ups).

| Input | Naive | KMP | Boyer–Moore | Automaton | Rabin–Karp |
|---|---|---|---|---|---|
| $T =$ `a rose is a rose is a rose` ($n = 26$), $P =$ `rose` | 32 | 26 | 17 | 26 | 3 matches; 4 spurious hits with $q = 13$, 2 with $q = 101$ ($d = 256$) |
| $T = a^{20}$, $P =$ `aaaab` | 80 | 36 | 16 | 20 | no hits |

**Reading the second row.** Naive: 16 shifts × 5 comparisons $= (n-m+1)m = 80$. KMP: the first four `a`s cost one comparison each; afterwards every `a` compares with `b` (mismatch, fall back from $q = 4$ to $\pi[4] = 3$) and then with `a` (match back to 4), 2 comparisons × 16 characters, total $4 + 32 = 36 \le 2n$. Boyer–Moore: at each alignment the last pattern character `b` meets `a`; $\lambda[a] = 4$ gives bad-character shift $5 - 4 = 1$, but the good-suffix rule with an empty suffix allows 1 too, so it moves 1 each time with 1 comparison: 16 alignments, 16 comparisons. The automaton always makes exactly $n = 20$ look-ups. Rabin–Karp computes 16 window hashes and, with no hits, never verifies.

## Quick Rules of Thumb for CS Students
- **Pattern changes often vs. Text is static:** Use KMP / Boyer-Moore when the *text* changes each time (`grep` on a stream); build a [Suffix Array](#/suffix_array) when the *text* is fixed (DNA, code search) and queries arrive repeatedly.
- **Multiple patterns or 2D blocks?** [Rabin-Karp](#/rabin_karp) wins effortlessly because a rolling hash lets you check hundreds of patterns in a single `HashSet` lookup per position.
- **Why BWT compresses so well:** Sorting cyclic shifts groups identical contexts together, turning scattered repeats into long identical character runs (`"oooo"`), while [LF-mapping](#/burrows_wheeler_linear_sa) reverses it losslessly with no dictionary table!

## Common Mistakes / Exam Traps
- **Counting shifts:** there are $n - m + 1$ shifts ($0..n-m$), and overlapping occurrences all count.
- **Resetting after a match:** KMP continues with $q \leftarrow \pi[m]$, the automaton from state $m$, Boyer–Moore shifts by $\gamma[0] = m - \pi[m]$, and the repetition matcher by $\lceil m/(\rho^* + 1)\rceil$. Resetting to 0 or shifting by $m$ loses overlaps.
- **π uses proper prefixes:** $\pi[q] < q$, $\pi[1] = 0$, and $\pi[q] \le \pi[q-1] + 1$.
- **δ is not "back to 0 on mismatch":** $\delta(q, a) = \sigma(P_q a)$; e.g. for `abab`, $\delta(4, a) = 3$.
- **Rabin–Karp:** $h = d^{m-1}$ (not $d^m$); negative remainders in C/Rust; hits must be verified; $q$ must not divide $d$; expected-time claims need randomness *and* few valid shifts.
- **Amortised vs per-character:** KMP can spend $\Theta(m)$ fall-backs on a single character; only the total is $O(n)$.
- **Boyer–Moore:** compare right to left but slide left to right; bad-character shifts can be $\le 0$; weak and strong good-suffix rules differ (for `abab` and good suffix `b`: 2 vs 4); worst case is $\Theta(nm)$ without Galil's rule.
- **Suffix arrays:** a proper prefix sorts first; $LCP[r]$ compares sorted neighbours $SA[r-1], SA[r]$; search is $O(m \lg n)$, not $O(\lg n)$; Kasai visits suffixes in text order.
- **BWT:** needs a unique smallest sentinel; $L[r]$ is the character *before* suffix $SA[r]$; LF uses the rank of $L[r]$ among equal characters; decoding runs backwards.
- **Preprocessing is part of the cost:** "$\Theta(n)$ matching" for the automaton hides $O(m|\Sigma|)$; for indexes, building costs $\Theta(n)$ to $O(n \lg n)$ before the first query.

## Cheat Sheet

| Item | Formula / bound |
|---|---|
| Valid shift | $T[s+1..s+m] = P$, $0 \le s \le n - m$ |
| Naive | $\Theta((n-m+1)m)$ worst, $n - m + 1$ comparisons best, $O(1)$ space |
| Rabin–Karp update | $t_{s+1} = (d(t_s - T[s+1]h) + T[s+m+1]) \bmod q$, $h = d^{m-1} \bmod q$ |
| Rabin–Karp time | $\Theta(m)$ preprocessing; $O(n) + O(m(v + n/q))$ expected; $\Theta((n-m+1)m)$ worst |
| Suffix function | $\sigma(x) = \max\{k : P_k \sqsupset x\}$; $\sigma(xa) \le \sigma(x) + 1$; $q = \sigma(x) \Rightarrow \sigma(xa) = \sigma(P_q a)$ |
| Automaton | $\delta(q,a) = \sigma(P_q a)$; build $O(m^3|\Sigma|)$ naive / $O(m|\Sigma|)$ fast; match $\Theta(n)$ |
| Prefix function | $\pi[q] = \max\{k < q : P_k \sqsupset P_q\}$; $\pi^*[q] = \{\pi[q], \pi^{(2)}[q], \dots, 0\}$ |
| KMP | $\Theta(m)$ preprocessing, $\Theta(n)$ matching, $\le 2n$ comparisons, $\Theta(m)$ space |
| Smallest period | $m - \pi[m]$ |
| Repetition factor | $\rho(y) = |y|/p$ if $p = |y| - \pi[|y|]$ divides $|y|$, else 1; matcher $O(\rho^* n + m)$ |
| Boyer–Moore shift | $\max(\gamma[j],\ j - \lambda[T[s+j]])$; after match $\gamma[0]$; best $\approx n/m$, worst $\Theta(nm)$ |
| Lower bounds | $\Omega(n)$ worst case; $\ge \lfloor n/m \rfloor$ characters read even in the best case |
| Gap matching | leftmost greedy over pieces, $O(n + m)$ with KMP |
| 2-D Rabin–Karp | $O(n^2 + m^2)$ expected + $m^2$ per hit; column base $d^m$ |
| Suffix array | prefix doubling $O(n \lg n)$ (radix) / $O(n \lg^2 n)$ (comparison); DC3 $\Theta(n)$; search $O(m \lg n + \text{occ})$ |
| LCP (Kasai) | $O(n)$; LRS length $= \max LCP$; distinct substrings $= n(n+1)/2 - \sum LCP$ |
| DC3 recurrence | $T(n) = T(2n/3) + \Theta(n) = \Theta(n)$ (about $3\times$ the top level) |
| BWT | $L[r] = S[SA[r]-1]$, $LF(r) = C[L[r]] + \text{Occ}(L[r], r)$; encode/decode $\Theta(n)$ |

## Practice Problems

1. **Choosing a tool.** For each scenario name the best algorithm and justify it in one line: (a) search a 1 GB log stream once for a 40-character error string; (b) answer 10⁶ substring queries against a fixed 100 MB genome; (c) check a document against 5000 banned phrases of length 20; (d) find a 16×16 icon in a 4000×3000 screenshot; (e) find `ERROR*disk*full` in log lines.
   **Solution.** (a) Boyer–Moore (long pattern, large alphabet, single pass: typically about $n/40$ comparisons) or KMP if a worst-case guarantee is required. (b) Suffix array (built once in $O(n \lg n)$ or $\Theta(n)$, then $O(m \lg n)$ per query instead of $\Theta(n)$ per query). (c) Rabin–Karp with all 5000 pattern hashes in a hash set: one rolling hash per position, verify only on hits. (d) 2-D Rabin–Karp, $O(\text{pixels})$ expected. (e) Gap matching: KMP for `ERROR`, then `disk`, then `full`, each starting after the previous piece, $O(n + m)$.

2. **One pattern, every structure.** For $P =$ `abaab` compute (a) π and the smallest period, (b) the automaton row for state 5, (c) λ and the strong good-suffix table γ.
   **Solution.** (a) $\pi = \langle 0, 0, 1, 1, 2\rangle$ ($q = 4$: `abaa` ends in `a`; $q = 5$: `abaab` ends in `ab`); smallest period $5 - 2 = 3$. (b) Row 5 copies the row of state $\pi[5] = 2$: $\delta(5, a) = 3$ (`abaaba` ends in `aba`), $\delta(5, b) = 0$ (`abaabb` ends in no prefix of $P$). (c) λ: a→4, b→5. $\gamma[5] = 1$; $\gamma[4]$ (suffix `b`): the other `b` at $P[2]$ is preceded by `a` = $P[4]$, excluded, and no prefix of $P$ is a suffix of `b`, so 5; $\gamma[3]$ (suffix `ab`): reappears at $P[1..2]$, shift 3; $\gamma[0..2]$: longest border `ab`, shift 3. So $\gamma = \langle 3,3,3,3,5,1\rangle$ (the repo's `good_suffix_shift` agrees).

3. **Lower bounds.** (a) Show that every correct matcher reads at least $\lfloor n/m \rfloor$ text characters when $P$ does not occur. (b) Show that some inputs force every correct matcher to read all $n$ characters.
   **Solution.** (a) Split $T$ into $\lfloor n/m \rfloor$ disjoint blocks of $m$ consecutive positions. If the algorithm reads no character of some block, it answers the same for the text with $P$ written into that block (it cannot see the difference), and one of the two answers is wrong. So it reads at least one character per block. (b) Take $P = a^m$, $T = a^n$. If position $i$ is never read, replace $T[i]$ by `b`: every window containing $i$ stops being valid, yet the algorithm's behaviour is unchanged. So every position is read, $\Omega(n)$.

4. **Periodicity.** (a) The string `abaaaba` has periods 4 and 6. Check this and show it does not have period 2. (b) Explain why this does not contradict the periodicity lemma, and what it says for length 8.
   **Solution.** (a) Period 4: compare positions 1–3 with 5–7: `aba` = `aba`. Period 6: position 1 vs 7: `a` = `a`. Period 2 fails: position 2 is `b`, position 4 is `a`. (b) The lemma needs length $\ge 4 + 6 - \gcd(4, 6) = 8$; the string has length 7, so the lemma does not apply (and the example shows the bound is tight). Any string of length $\ge 8$ with periods 4 and 6 has period 2 (an exhaustive check over all binary strings of length 8 confirms it).

5. **Counting comparisons.** Explain the counts 80, 36 and 16 in the second row of the worked comparison without running code, and say which bound each algorithm attains.
   **Solution.** See the paragraph under the table: naive attains its worst case $(n-m+1)m$; KMP attains roughly its $2n$ bound (two comparisons per character after the start); Boyer–Moore makes one comparison per alignment and shifts by 1, so here it is linear but not sublinear — its skipping power comes from text characters that are rare in $P$, and `a` is in $P$.

6. **Rabin–Karp numbers.** A 10⁷-character text is searched for a pattern of length 50 with $q \approx 2^{31}$; the pattern occurs 3 times. (a) Estimate the expected number of spurious hits. (b) Estimate the expected verification cost. (c) What happens if an adversary chooses the text knowing $q$ and $d$?
   **Solution.** (a) About $(n - m + 1)/q \approx 10^7/2.1 \cdot 10^9 \approx 0.005$. (b) $m(v + n/q) \approx 50 \cdot 3.005 \approx 150$ comparisons. (c) The adversary can build windows with the same residue as $P$, forcing up to $n - m + 1$ verifications: $\Theta(nm)$. Picking $q$ or $d$ at random at run time defeats this.

7. **Index or not?** A text of length $n = 10^8$ receives $Q$ queries of length $m = 20$. Option A runs KMP per query ($\approx 2(n + m)$ steps each). Option B builds a suffix array once ($\approx 30n$ steps, say) and answers each query in $\approx m \lg n$ steps. For which $Q$ is B better?
   **Solution.** A costs $\approx 2 \cdot 10^8 Q$. B costs $\approx 3 \cdot 10^9 + Q \cdot 20 \cdot 27 \approx 3 \cdot 10^9 + 540Q$. B wins once $2 \cdot 10^8 Q > 3 \cdot 10^9 + 540Q$, i.e. $Q \ge 16$. Indexing pays off after a handful of queries; the price is $\Theta(n)$ extra memory.

8. **Overlapping-suffix lemma.** Prove: if $x \sqsupset z$, $y \sqsupset z$ and $|x| \le |y|$, then $x \sqsupset y$. Use it to show that the states of the string-matching automaton are well defined (the "longest prefix of $P$ that is a suffix of what was read" is unique).
   **Solution.** Write $z = ux = vy$. Then $x$ is the last $|x|$ characters of $z$ and $y$ the last $|y|$; since $|x| \le |y|$, the last $|x|$ characters of $y$ are the last $|x|$ characters of $z$, i.e. $x$. So $y = wx$ for some $w$, i.e. $x \sqsupset y$. For well-definedness: the prefixes $P_k$ that are suffixes of $T_i$ are totally ordered by the lemma (each is a suffix of the longer ones), and their lengths are distinct, so a unique longest one exists; it is non-empty or $P_0 = \varepsilon$.

9. **Repeats with the LCP array.** Show that the longest substring occurring at least $k$ times in $T$ has length $\max_r \min(LCP[r+1], \dots, LCP[r+k-1])$, and evaluate it for $T =$ `abaaba` and $k = 3$.
   **Solution.** A substring occurring at least $k$ times is a common prefix of at least $k$ suffixes, which are consecutive in $SA$ (they form one block); the longest common prefix of a block $SA[r..r+k-1]$ is the minimum of the LCP values inside it. Maximising over all blocks of $k$ consecutive suffixes gives the formula. For `abaaba`, $LCP = [0, 1, 1, 3, 0, 2]$; the windows of two consecutive values starting at index 1 give minima $\min(1,1) = 1$, $\min(1,3) = 1$, $\min(3,0) = 0$, $\min(0,2) = 0$. The answer is 1 (`a`, which occurs 4 times; every longer substring occurs at most twice — checked by brute force).

10. **BWT round trip.** For $T =$ `abab`, compute $L$, then decode it.
    **Solution.** Sorted suffixes of `abab$`: `$` (4), `ab$` (2), `abab$` (0), `b$` (3), `bab$` (1). Preceding characters: `b`, `b`, `$`, `a`, `a`, so $L$ = `bb$aa`. $C$: `$`→0, `a`→1, `b`→3. From row 0: `b` ($LF = 3 + 0 = 3$), `a` ($LF = 1 + 0 = 1$), `b` ($LF = 3 + 1 = 4$), `a` ($LF = 1 + 1 = 2$), then $L[2]$ = `$`, stop. Output `baba`, reversed `abab`. ✓
