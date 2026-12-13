# Stable Matching (Gale-Shapley)

## What it is
In the **stable-marriage problem** there are `n` men and `n` women, each with a strict ranking of the other side. A matching is **stable** if there is no *blocking pair* — a man and a woman who each prefer the other to their assigned partners. The 4th edition's new Chapter 25 introduces the problem (Gale & Shapley, 1962; Nobel prize 2012 for the follow-up market-design work) and its famous solution.

**Definitions.** A **matching** pairs each man with at most one woman and vice versa; it is **perfect** if everyone is paired. For a matching $M$, a pair $(m, w)$ not in $M$ **blocks** $M$ if $m$ prefers $w$ to his partner in $M$ and $w$ prefers $m$ to hers. $M$ is **stable** if it is perfect and has no blocking pair. Woman $w$ is a **valid partner** of $m$ if some stable matching pairs them; $\text{best}(m)$ is his highest-ranked valid partner.

**Learning outcomes:** run deferred acceptance by hand; prove termination, perfection and stability; prove man-optimality and woman-pessimality; derive $\Theta(n^2)$; know the limits (roommates, incentives).

## How it works
**Deferred acceptance** (men propose):
1. While some man `m` is free, he proposes to the highest-ranked woman on his list he has not yet proposed to.
2. If she is free she becomes engaged to him. If she is engaged to `m'` she **trades up** only if she prefers `m`; the loser becomes free again.

Properties (each proved below):
* it terminates after at most `n²` proposals;
* the result is a **stable perfect matching** (a blocking pair would mean the man proposed to the woman earlier, and she then rejected him for someone better);
* it is **man-optimal** — every man gets the best partner he has in *any* stable matching — and **woman-pessimal**.

```mermaid
flowchart LR
  m1["free man"] -->|"proposes to next woman on list"| w["woman"]
  w -->|"free"| e["engaged"]
  w -->|"prefers him"| sw["dumps current fiancé"]
  w -->|"prefers current"| r["rejects"] --> m1
```

### Pseudocode
```text
GALE-SHAPLEY(men's lists, women's lists)
  for each woman w, man m:  rank[w][m] = position of m in w's list   // O(n²)
  next[m] = 1 for every man;  all people free;  F = set of free men
  while F ≠ ∅
      m = any man in F
      w = m's list[next[m]];  next[m] += 1          // propose
      if w is free:                         engage (m, w); remove m from F
      elif rank[w][m] < rank[w][husband(w)]:
          m' = husband(w); free m'; add m' to F
          engage (m, w); remove m from F
      else:                                 m stays in F        // rejected
  return the engagements
```

## Correctness
1. **Termination, ≤ n² proposals.** A man never proposes to the same woman twice (`next[m]` only increases), so there are at most $n \cdot n$ proposals.
2. **Perfect.** Once proposed to, a woman stays engaged for good (she only trades up). If some man $m$ ended free, he would have proposed to all $n$ women, so all $n$ women would be engaged — to only $n - 1$ other men. Contradiction.
3. **Stable.** Suppose $(m, w)$ blocks the result, where $m$ is married to $w'$. He prefers $w$, so he proposed to $w$ before $w'$. $w$ rejected him then or later dumped him, each time for a man she preferred, and her partner only improves afterwards — so she ends with someone she prefers to $m$. Then $(m, w)$ does not block.
4. **Man-optimal.** Claim: no man is ever rejected by a valid partner. Suppose the *first* such rejection is $w$ rejecting $m$ in favour of $m'$, and let $S$ be a stable matching with $(m, w) \in S$; say $(m', w'') \in S$. $m'$ has proposed to $w$, and every woman he ranks above $w$ rejected him earlier — none of them a valid partner, since this is the first such rejection. So $m'$ prefers $w$ to every other valid partner of his, in particular to $w''$. And $w$ prefers $m'$ to $m$. So $(m', w)$ blocks $S$, a contradiction. Hence each man ends with $\text{best}(m)$, whatever order proposals are made in.
5. **Woman-pessimal.** Let $(m, w)$ be in the result and let $S$ be stable with $w$ paired to $m''$. If $w$ preferred $m$ to $m''$: in $S$, $m$ has some $w' \ne w$, and since $w = \text{best}(m)$, $m$ prefers $w$ to $w'$ — so $(m, w)$ would block $S$. Thus every woman gets her worst valid partner.

## Worked example
Men A, B, C; women X, Y, Z (lists best first):

| person | list | | person | list |
|---|---|---|---|---|
| A | X Y Z | | X | B A C |
| B | Y X Z | | Y | A B C |
| C | X Z Y | | Z | A B C |

Men propose:

| # | proposal | woman's response | engaged after |
|---|---|---|---|
| 1 | A → X | free: accept | A–X |
| 2 | B → Y | free: accept | A–X, B–Y |
| 3 | C → X | holds A, ranks A above C: reject | A–X, B–Y |
| 4 | C → Z | free: accept | A–X, B–Y, C–Z |

Result $\{A\text{–}X, B\text{–}Y, C\text{–}Z\}$ after 4 proposals. Check for blocking pairs: A and B have their first choices; C prefers X, but X prefers her husband A to C. Stable ✓.

Women proposing instead: X → B (accept), Y → A (accept), Z → A (A keeps Y), Z → B (B keeps X), Z → C (accept): $\{A\text{–}Y, B\text{–}X, C\text{–}Z\}$, also stable. Checking all $3! = 6$ perfect matchings shows these are the **only** two stable ones; the men's version gives every man his better one (A: X over Y, B: Y over X), and each woman her worse one.

## Complexity
Θ(n²) time and space (with precomputed ranks).

**Derivation.** The rank table takes $\Theta(n^2)$ to build and makes each comparison $O(1)$; each proposal is $O(1)$ with a stack/queue of free men and the `next` pointers; at most $n^2$ proposals. The input itself has size $\Theta(n^2)$, so this is optimal up to constants. Without `rank`, scanning a woman's list per comparison costs $O(n)$ and the total becomes $O(n^3)$.

## When to use it
The National Resident Matching Program (doctors ↔ hospitals), school-choice mechanisms, kidney exchange, dating and roommate assignment. The proposing side is always at an advantage, a fact with design consequences.

**Incentives (companion material).** Proposer-side deferred acceptance is strategy-proof for the proposers — no man can get a better partner by lying (Dubins–Freedman, Roth) — but a woman can sometimes gain by misreporting her list.

## Exam traps
* Assuming the result depends on which free man proposes next: every execution yields the same man-optimal matching.
* Saying "man-optimal" means every man gets his *first choice* — it means his best partner among **stable** matchings.
* Comparing the woman's preferences with her **original** first proposer instead of her *current* fiancé.
* Generalising to roommates (one set of $2n$ people): a stable matching may not exist (problem 4).
* Quoting $n^2$ proposals exactly: the true maximum is $n(n - 1) + 1$ (problem 2).

## Practice problems
1. Give a 2×2 instance with two different stable matchings.
   **Solution.** A: X Y, B: Y X; X: B A, Y: A B. Men proposing: A–X, B–Y (everyone's man gets his first choice). Women proposing: X–B, Y–A (each woman gets her first choice). Both are stable: in each, one side has all first choices, so nobody on that side wants to deviate.
2. Prove that men-proposing Gale–Shapley makes at most $n(n-1) + 1$ proposals.
   **Solution.** The algorithm stops at the moment the last woman receives her first proposal (all women engaged ⇒ all men engaged). Before that final proposal some woman had never been proposed to, so no man had yet proposed to all $n$ women: each had made at most $n - 1$ proposals. That is $\le n(n-1)$ proposals, plus the final one.
3. If all men have the **same** preference list $w_1, w_2, \dots, w_n$, show the stable matching is unique.
   **Solution.** Let $m_1$ be $w_1$'s favourite. In any stable matching $w_1$ is with $m_1$: otherwise $m_1$ (who ranks $w_1$ first) and $w_1$ block. Remove them; among the rest, $w_2$ must get her favourite remaining man by the same argument, and so on. Each step is forced, so exactly one stable matching exists.
4. Four roommates with lists a: b c d, b: c a d, c: a b d, d: (anything). Show no stable pairing exists.
   **Solution.** Someone must room with $d$, who is last on everyone's list. Pairing $\{a,d\},\{b,c\}$: $c$ prefers $a$ to $b$ and $a$ prefers $c$ to $d$ — blocked. $\{b,d\},\{a,c\}$: $a$ prefers $b$ to $c$, $b$ prefers $a$ to $d$ — blocked. $\{c,d\},\{a,b\}$: $b$ prefers $c$ to $a$, $c$ prefers $b$ to $d$ — blocked. All three pairings are unstable.

## In this implementation
Tests enumerate *all* stable matchings of random instances (n ≤ 5) and verify that Gale–Shapley gives each man his best stable partner, plus a blocking-pair checker. `gale_shapley(men, women)` returns `wife[m]`; it precomputes `rank[w][m]` and keeps free men on a stack (so the most recently rejected man proposes next — any order gives the same answer). `blocking_pairs` lists every blocking pair of a given matching in $O(n^3)$ using `list.index`.
